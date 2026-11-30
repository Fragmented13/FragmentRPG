package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.ChangeVelocityType;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.asset.type.itemanimation.config.ItemPlayerAnimations;
import com.hypixel.hytale.server.core.entity.Frozen;
import com.hypixel.hytale.server.core.entity.knockback.KnockbackComponent;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.damage.Damage;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageCause;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageSystems;
import com.hypixel.hytale.server.core.modules.entity.damage.DeathComponent;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.npc.NPCPlugin;
import it.unimi.dsi.fastutil.Pair;
import org.joml.Vector2fc;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The Motion tab's eight checks (prompt P2, point 6), each a command that tries one engine route the design depends on
 * and writes what happened to the server log as lines starting "[FragmentRPG check N]". Some answers can only be seen:
 * those lines say what to look at, and the player reports it. A check runs on a timeline of steps on the world thread,
 * one check a player at a time; /rpg stop ends it and removes what it spawned.
 */
final class Checks {
    private Checks() { }

    /** One running check: steps at times, and what it spawned. */
    static final class Run {
        final int n;
        final World world;
        final PlayerRef player;
        final long start = System.currentTimeMillis();
        final TreeMap<Long, List<Runnable>> steps = new TreeMap<>();
        final List<Ref<EntityStore>> spawned = new ArrayList<>();
        Runnable everyTick;
        long until;
        boolean clicks;
        Arena arena;
        CheckHud hud;
        Vector3d eye, at;

        Run(int n, World world, PlayerRef player) {
            this.n = n;
            this.world = world;
            this.player = player;
        }

        void at(long ms, Runnable r) {
            steps.computeIfAbsent(ms, k -> new ArrayList<>()).add(r);
            until = Math.max(until, ms);
        }

        Store<EntityStore> store() {
            return world.getEntityStore().getStore();
        }
    }

    private static final Map<UUID, Run> RUNNING = new ConcurrentHashMap<>();

    static void log(int n, String fmt, Object... args) {
        RpgPlugin.get().info("[FragmentRPG check %d] %s", n, String.format(fmt, args));
    }

    static boolean running(UUID player) {
        return RUNNING.containsKey(player);
    }

    /** Starts check n for the player. Returns why it could not, or null. */
    static String start(int n, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String arg) {
        if (Battles.get(player.getUuid()) != null) return "Stop the fight first (/rpg stop).";
        if (RUNNING.containsKey(player.getUuid())) return "A check is running already (/rpg stop ends it).";
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return "Could not find where you stand.";
        Vector3d feet = new Vector3d(tc.getPosition());
        double yaw = Math.round(tc.getRotation().yaw() / (Math.PI / 4)) * (Math.PI / 4);
        Run r = new Run(n, world, player);
        r.arena = Arena.around(feet, yaw, RpgPlugin.get().look(), world);
        String why = switch (n) {
            case 1 -> one(r);
            case 2 -> two(r);
            case 3 -> three(r);
            case 4 -> four(r, store, ref);
            case 5 -> five(r);
            case 6 -> six(r, ref, arg);
            case 7 -> seven(r, store, ref);
            case 8 -> eight(r, store, ref);
            default -> "The checks are 1 to 8.";
        };
        if (why != null) {
            clear(r);
            return why;
        }
        RUNNING.put(player.getUuid(), r);
        log(n, "started by %s at %.1f %.1f %.1f facing %.0f deg", player.getUsername(), feet.x, feet.y, feet.z, Math.toDegrees(yaw));
        return null;
    }

    static void stop(UUID player) {
        Run r = RUNNING.remove(player);
        if (r != null) r.world.execute(() -> clear(r));
    }

    /** Every tick: the steps whose time has come, then the check's per-tick work. */
    static void tickAll() {
        long now = System.currentTimeMillis();
        for (Run r : RUNNING.values()) {
            if (!r.world.isAlive()) {
                RUNNING.remove(r.player.getUuid());
                continue;
            }
            r.world.execute(() -> {
                try {
                    long t = now - r.start;
                    while (!r.steps.isEmpty() && r.steps.firstKey() <= t) {
                        for (Runnable s : r.steps.pollFirstEntry().getValue()) s.run();
                    }
                    if (r.everyTick != null) r.everyTick.run();
                    if (t > r.until + 500) {
                        log(r.n, "done");
                        RUNNING.remove(r.player.getUuid());
                        clear(r);
                    }
                } catch (RuntimeException e) {
                    Quiet.once("check " + r.n, e);
                    log(r.n, "stopped: %s", e);
                    RUNNING.remove(r.player.getUuid());
                    clear(r);
                }
            });
        }
    }

    /** A click while a check listens for them (4 and 7): where on the screen, and on what. */
    static boolean click(UUID player, boolean left, Ref<EntityStore> target, Vector2fc screen, long clientTime) {
        Run r = RUNNING.get(player);
        if (r == null || !r.clicks) return false;
        long t = System.currentTimeMillis() - r.start;
        r.world.execute(() -> {
            int seat = r.spawned.indexOf(target);
            String what = seat >= 0 ? "unit " + (seat + 1) : target == null ? "nothing" : "something else";
            String predicted = "";
            if (seat >= 0 && r.hud != null) predicted = String.format(" (the HUD box was put at %d, %d)", r.hud.x[seat], r.hud.y[seat]);
            log(r.n, "%s click at %d ms on %s, screen point %s, client time %d%s", left ? "left" : "right", t, what,
                    screen == null ? "none" : String.format("%.3f, %.3f", screen.x(), screen.y()), clientTime, predicted);
        });
        return true;
    }

    private static void clear(Run r) {
        Store<EntityStore> store = r.store();
        for (Ref<EntityStore> ref : r.spawned) {
            if (ref != null && ref.isValid()) store.removeEntity(ref, RemoveReason.REMOVE);
        }
        r.spawned.clear();
        if (r.hud != null) r.hud.remove(store);
        if (r.eye != null) new BattleCamera(r.player).reset();
    }

    /** A held NPC with a label over it. */
    private static Ref<EntityStore> spawn(Run r, String role, Vector3d at, float yaw, String label) {
        Store<EntityStore> store = r.store();
        Pair<Ref<EntityStore>, ?> res = NPCPlugin.get().spawnNPC(store, role, null, new Vector3d(at), new Rotation3f(0f, yaw, 0f));
        if (res == null || res.first() == null) {
            log(r.n, "could not spawn %s", role);
            return null;
        }
        Ref<EntityStore> ref = res.first();
        Battle.hold(store, ref);
        if (label != null) store.ensureAndGetComponent(ref, Nameplate.getComponentType()).setText(label);
        r.spawned.add(ref);
        return ref;
    }

    private static void play(Run r, Ref<EntityStore> ref, String clip, String what) {
        if (ref == null || !ref.isValid()) return;
        boolean ok = ClipCue.play(r.store(), ref, Look.Clip.parse(clip));
        log(r.n, "%s: %s %s", what, clip, ok ? "sent" : "NOT sent (its set is not loaded)");
    }

    private static Vector3d front(Run r, double ahead, double right) {
        Vector3d s = r.arena.partySeats.get(0);
        return new Vector3d(s.x + r.arena.fx * ahead + r.arena.rx * right, s.y, s.z + r.arena.fz * ahead + r.arena.rz * right);
    }

    // ---- 1. the clips of the 16 creatures, then Attack, Hurt and Death on a held one

    private static String one(Run r) {
        Look look = RpgPlugin.get().look();
        List<String> roles = look.check1;
        for (int i = 0; i < roles.size(); i++) {
            String role = roles.get(i);
            r.at(i * 250L, () -> {
                Ref<EntityStore> ref = spawn(r, role, front(r, 12, 0), r.arena.enemyYaw, null);
                if (ref == null) return;
                ModelComponent mc = r.store().getComponent(ref, ModelComponent.getComponentType());
                String sets = mc == null || mc.getModel() == null ? "no model" : String.join(" ", new TreeMap<>(mc.getModel().getAnimationSetMap()).keySet());
                log(1, "%s: %s", role, sets);
                r.store().removeEntity(ref, RemoveReason.REMOVE);
                r.spawned.remove(ref);
            });
        }
        long t = roles.size() * 250L + 500;
        r.at(t, () -> {
            Ref<EntityStore> wolf = spawn(r, "Wolf_Black", front(r, 4, 0), r.arena.enemyYaw, "check 1: watch me");
            if (wolf == null) return;
            log(1, "a held wolf 4 blocks in front of you: Alerted, then the attack, Hurt and Death, 2 s apart. Say which played.");
            Compat.after(r.world, () -> play(r, wolf, "Alerted", "wind-up"), 1000);
            Compat.after(r.world, () -> play(r, wolf, "Wolf_Black_Default:Bite", "attack"), 3000);
            Compat.after(r.world, () -> play(r, wolf, "Hurt", "hurt"), 5000);
            Compat.after(r.world, () -> play(r, wolf, "Death", "death"), 7000);
        });
        r.at(t + 10000, () -> log(1, "Did each play on cue? Did Death stay down, or stand back up?"));
        return null;
    }

    // ---- 2. three ways to kill a held creature

    private static String two(Run r) {
        r.at(0, () -> {
            Ref<EntityStore> a = spawn(r, "Wolf_Black", front(r, 4, -2.5), r.arena.enemyYaw, "1: killed while held");
            Ref<EntityStore> b = spawn(r, "Wolf_Black", front(r, 4, 0), r.arena.enemyYaw, "2: let go, killed a tick later");
            Ref<EntityStore> c = spawn(r, "Wolf_Black", front(r, 4, 2.5), r.arena.enemyYaw, "3: our own Death clip");
            log(2, "three held wolves, left to right; each dies in 2 s");
            Compat.after(r.world, () -> {
                if (a != null && a.isValid()) DeathComponent.tryAddComponent(r.store(), a, new Damage(Damage.NULL_SOURCE, DamageCause.COMMAND, 1e7f));
                log(2, "1: a death given while still Frozen");
                if (b != null && b.isValid()) r.store().tryRemoveComponent(b, Frozen.getComponentType());
                log(2, "2: let go");
                play(r, c, "Death", "3: the Death clip, still held");
            }, 2000);
            Compat.after(r.world, () -> {
                if (b != null && b.isValid()) DeathComponent.tryAddComponent(r.store(), b, new Damage(Damage.NULL_SOURCE, DamageCause.COMMAND, 1e7f));
                log(2, "2: a death given a tick after letting go");
            }, 2050);
            Compat.after(r.world, () -> log(2, "Which fell cleanly? Did any drop loot, slide, or stand back up? Wolf 3 is removed at 8 s."), 6000);
        });
        r.until = 8000;
        return null;
    }

    // ---- 3. a held creature moved 4 blocks in 5 ticks, three ways

    private static String three(Run r) {
        r.at(0, () -> {
            Ref<EntityStore> a = spawn(r, "Wolf_Black", front(r, 3, -2.5), r.arena.enemyYaw, "straight");
            Ref<EntityStore> b = spawn(r, "Wolf_Black", front(r, 3, 0), r.arena.enemyYaw, "arc");
            Ref<EntityStore> c = spawn(r, "Wolf_Black", front(r, 3, 2.5), r.arena.enemyYaw, "knockback");
            log(3, "three held wolves: in 2 s each moves 4 blocks forward in 5 ticks (165 ms), one after another, then back");
            Vector3d fwd = new Vector3d(r.arena.fx, 0, r.arena.fz);
            Compat.after(r.world, () -> slide(r, a, fwd, 0), 2000);
            Compat.after(r.world, () -> slide(r, b, fwd, 1.2), 4000);
            Compat.after(r.world, () -> {
                if (c == null || !c.isValid()) return;
                r.store().tryRemoveComponent(c, Frozen.getComponentType());
                KnockbackComponent kb = r.store().ensureAndGetComponent(c, KnockbackComponent.getComponentType());
                kb.setVelocity(new Vector3d(fwd).mul(14).add(0, 4, 0));
                kb.setVelocityType(ChangeVelocityType.Set);
                kb.setVelocityConfig(null);
                kb.setDuration(0f);
                kb.setTimer(0f);
                log(3, "knockback: let go and given a velocity of 14 blocks a second forward and 4 up");
                Compat.after(r.world, () -> {
                    TransformComponent tc = r.store().getComponent(c, TransformComponent.getComponentType());
                    if (tc != null) log(3, "knockback: 1 s later it stands %.2f blocks from where it started", tc.getPosition().distance(front(r, 3, 2.5)));
                }, 1000);
            }, 6000);
            Compat.after(r.world, () -> log(3, "Which moves looked smooth? Did the arc rise? How far did the knockback go?"), 8000);
        });
        r.until = 9000;
        return null;
    }

    private static void slide(Run r, Ref<EntityStore> ref, Vector3d fwd, double rise) {
        if (ref == null || !ref.isValid()) return;
        TransformComponent tc = r.store().getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return;
        Vector3d from = new Vector3d(tc.getPosition());
        log(3, "%s: 4 blocks in 5 ticks", rise > 0 ? "arc" : "straight");
        for (int i = 1; i <= 5; i++) {
            double p = i / 5.0;
            int step = i;
            Compat.after(r.world, () -> {
                if (!ref.isValid()) return;
                Vector3d at = new Vector3d(from).add(new Vector3d(fwd).mul(4 * p)).add(0, rise * Math.sin(Math.PI * p), 0);
                TransformComponent t = r.store().getComponent(ref, TransformComponent.getComponentType());
                if (t != null) t.setPosition(at);
                if (step == 5) log(3, "%s: there", rise > 0 ? "arc" : "straight");
            }, 33L * i);
        }
        Compat.after(r.world, () -> {
            TransformComponent t = r.store().getComponent(ref, TransformComponent.getComponentType());
            if (t != null && ref.isValid()) t.setPosition(from);
        }, 1200);
    }

    // ---- 4. plates two ways, and where a click lands on the screen

    private static String four(Run r, Store<EntityStore> store, Ref<EntityStore> ref) {
        Look look = RpgPlugin.get().look();
        if (r.arena.problem != null) return "This spot will not hold the seats: " + r.arena.problem + ".";
        r.at(0, () -> {
            List<Vector3d> seats = new ArrayList<>();
            seats.addAll(r.arena.partySeats.subList(1, r.arena.partySeats.size()));
            seats.addAll(r.arena.enemySeats);
            seats = seats.subList(0, Math.min(7, seats.size()));
            for (int i = 0; i < seats.size(); i++) {
                spawn(r, i < 3 ? "Bear_Grizzly" : "Wolf_Black", seats.get(i), i < 3 ? r.arena.partyYaw : r.arena.enemyYaw, "Unit " + (i + 1) + "  42/60  [Bite > You]");
            }
            Vector3d[] o = CameraCue.overviewShot(r.arena, look);
            r.eye = o[0];
            r.at = o[1];
            new BattleCamera(r.player).shot(o[0], o[1], 1f);
            r.hud = CheckHud.show(store, ref, r.player, o[0], o[1], seats);
            r.clicks = true;
            log(4, "seven units at the seats, each with its nameplate, and a HUD box placed where the battle camera should show it "
                    + "(a guess: 70 degree field of view on a 1920x1080 screen). Click each unit once, left to right; each click logs its screen point.");
        });
        r.until = 60000;
        return null;
    }

    // ---- 5. a tint for 2, 4 and 8 ticks, and the damage numbers' colours

    private static String five(Run r) {
        r.at(0, () -> {
            Ref<EntityStore> wolf = spawn(r, "Wolf_Black", front(r, 3.5, 0), r.arena.enemyYaw, "check 5");
            if (wolf == null) return;
            int[] ticks = {2, 4, 8};
            for (int i = 0; i < ticks.length; i++) {
                int t = ticks[i];
                Compat.after(r.world, () -> {
                    boolean ok = TintCue.tint(r.store(), wolf, "fire", t / 30f);
                    log(5, "a fire tint for %d ticks (%d ms): %s", t, Math.round(t * 1000 / 30.0), ok ? "added" : "NOT added");
                }, 1500L + 1500L * i);
            }
            String[] causes = {"Physical", "Fire", "Ice", "Earth", "Wind", "Elemental", "Lightning", "Poison"};
            for (int i = 0; i < causes.length; i++) {
                String cause = causes[i];
                int amount = 10 + i;
                Compat.after(r.world, () -> {
                    DamageCause dc = DamageCause.getAssetMap().getAsset(cause);
                    if (dc == null) {
                        log(5, "no damage cause %s", cause);
                        return;
                    }
                    DamageSystems.executeDamage(wolf, r.store(), new Damage(Damage.NULL_SOURCE, dc, amount));
                    log(5, "a %s hit of %d: what colour was its number?", cause, amount);
                }, 7000L + 900L * i);
            }
        });
        r.until = 15000;
        return null;
    }

    // ---- 6. the item-animation sets, and one played on the player

    private static String six(Run r, Ref<EntityStore> ref, String clip) {
        var map = ItemPlayerAnimations.getAssetMap().getAssetMap();
        List<String> keys = new ArrayList<>(map.keySet());
        java.util.Collections.sort(keys);
        log(6, "%d item-animation sets are loaded", keys.size());
        for (String key : keys) {
            ItemPlayerAnimations a = map.get(key);
            String names = a == null || a.getAnimations() == null ? "" : String.join(" ", new TreeMap<>(a.getAnimations()).keySet());
            if (!key.contains("/NPC/") && !key.startsWith("NPC/")) log(6, "%s: %s", key, names);
        }
        String play = clip == null ? "Staff:CastSummon" : clip;
        r.at(1000, () -> {
            boolean ok = ClipCue.play(r.store(), ref, Look.Clip.parse(play));
            log(6, "played %s on you: %s. Did your character move?", play, ok ? "sent" : "NOT sent");
        });
        r.until = 3000;
        return null;
    }

    // ---- 7. how fast the server learns the hotbar slot

    private static String seven(Run r, Store<EntityStore> store, Ref<EntityStore> ref) {
        InventoryComponent.Hotbar hb = Hotbars.hotbar(store, ref);
        if (hb == null) return "Could not read your hotbar.";
        int[] last = {hb.getActiveSlot()};
        long[] lastAt = {0};
        r.clicks = true;
        r.everyTick = () -> {
            InventoryComponent.Hotbar h = Hotbars.hotbar(r.store(), r.player.getReference());
            if (h == null) return;
            int s = h.getActiveSlot();
            if (s == last[0]) return;
            long t = System.currentTimeMillis() - r.start;
            log(7, "slot %d -> %d seen at %d ms (%d ms after the last change)", last[0] + 1, s + 1, t, t - lastAt[0]);
            last[0] = s;
            lastAt[0] = t;
        };
        log(7, "for 20 s: press 1 to 9 and click; each slot change and click is logged as the server sees it (ticks are about 33 ms)");
        r.until = 20000;
        return null;
    }

    // ---- 8. seven plates, the bar and the strip updated every tick for 30 s

    private static String eight(Run r, Store<EntityStore> store, Ref<EntityStore> ref) {
        if (r.arena.problem != null) return "This spot will not hold the seats: " + r.arena.problem + ".";
        com.hypixel.hytale.server.core.entity.entities.Player p = store.getComponent(ref, com.hypixel.hytale.server.core.entity.entities.Player.getComponentType());
        if (p == null) return "Could not find you as a player.";
        List<Ref<EntityStore>> units = new ArrayList<>();
        List<Vector3d> seats = new ArrayList<>(r.arena.partySeats.subList(1, r.arena.partySeats.size()));
        seats.addAll(r.arena.enemySeats);
        for (int i = 0; i < Math.min(7, seats.size()); i++) {
            Ref<EntityStore> u = spawn(r, "Wolf_Black", seats.get(i), r.arena.enemyYaw, "unit " + (i + 1));
            if (u != null) units.add(u);
        }
        BattleHud hud = new BattleHud(r.player);
        p.getHudManager().addCustomHud(r.player, hud);
        r.hud = CheckHud.wrap(hud);
        long[] stats = {0, Long.MAX_VALUE, 0, 0, 0};       // ticks, min gap, max gap, sum of gaps, sum of work ns
        long[] prev = {0};
        long[] lastReport = {0};
        r.everyTick = () -> {
            long t0 = System.nanoTime();
            long now = System.currentTimeMillis();
            int tick = (int) stats[0];
            for (int i = 0; i < units.size(); i++) {
                Ref<EntityStore> u = units.get(i);
                if (u.isValid()) r.store().ensureAndGetComponent(u, Nameplate.getComponentType()).setText("unit " + (i + 1) + "  " + ((tick + i * 7) % 60) + "/60");
            }
            UICommandBuilder cmd = new UICommandBuilder();
            for (int i = 0; i < BattleHud.STRIP_CELLS; i++) BattleHud.stripCell(cmd, i, "unit " + (i + 1), i >= 3, (tick / 10) % 8 == i);
            BattleHud.partyRow(cmd, 0, "check 8", true);
            BattleHud.fill(cmd, 0, "Hp", tick % 60, 60, 10);
            BattleHud.barShown(cmd, true);
            BattleHud.barAt(cmd, BattleHud.BAR_IN);
            BattleHud.key(cmd, tick % BattleHud.KEYS, "tick " + tick, null, true, true);
            hud.send(cmd);
            long work = System.nanoTime() - t0;
            if (prev[0] > 0) {
                long gap = now - prev[0];
                stats[1] = Math.min(stats[1], gap);
                stats[2] = Math.max(stats[2], gap);
                stats[3] += gap;
            }
            prev[0] = now;
            stats[0]++;
            stats[4] += work;
            if (now - lastReport[0] >= 5000) {
                lastReport[0] = now;
                long n = Math.max(1, stats[0] - 1);
                log(8, "%d ticks, %d players in the world: gaps between ticks %d to %d ms, %.1f on average; our work %.3f ms a tick",
                        stats[0], r.world.getPlayerRefs().size(), stats[1] == Long.MAX_VALUE ? 0 : stats[1], stats[2],
                        stats[3] / (double) n, stats[4] / 1e6 / Math.max(1, stats[0]));
            }
        };
        log(8, "for 30 s: seven nameplates, a bar and the strip change every tick; look for stutter (run it with two players)");
        r.until = 30000;
        return null;
    }

    /** A HUD for checks 4 and 8: the battle HUD (8), or seven boxes placed where the camera should show the seats (4). */
    static final class CheckHud {
        final int[] x = new int[7], y = new int[7];
        BattleHud hud;
        PlateHud plates;

        static CheckHud wrap(BattleHud hud) {
            CheckHud c = new CheckHud();
            c.hud = hud;
            return c;
        }

        static CheckHud show(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, Vector3d eye, Vector3d at, List<Vector3d> seats) {
            CheckHud c = new CheckHud();
            com.hypixel.hytale.server.core.entity.entities.Player p = store.getComponent(ref, com.hypixel.hytale.server.core.entity.entities.Player.getComponentType());
            if (p == null) return c;
            double fov = Math.toRadians(70), w = 1920, h = 1080;
            Vector3d f = new Vector3d(at).sub(eye).normalize();
            Vector3d right = new Vector3d(f).cross(0, 1, 0).normalize();
            Vector3d up = new Vector3d(right).cross(f).normalize();
            double scale = (h / 2) / Math.tan(fov / 2);
            for (int i = 0; i < seats.size() && i < 7; i++) {
                Vector3d d = new Vector3d(seats.get(i)).add(0, 2.2, 0).sub(eye);
                double z = d.dot(f);
                c.x[i] = (int) Math.round(w / 2 + d.dot(right) / Math.max(0.1, z) * scale) - 60;
                c.y[i] = (int) Math.round(h / 2 - d.dot(up) / Math.max(0.1, z) * scale) - 12;
            }
            c.plates = new PlateHud(player, c.x, c.y, seats.size());
            p.getHudManager().addCustomHud(player, c.plates);
            return c;
        }

        void remove(Store<EntityStore> store) {
            String key = hud != null ? BattleHud.KEY : plates != null ? PlateHud.KEY : null;
            PlayerRef pr = hud != null ? hud.getPlayerRef() : plates != null ? plates.getPlayerRef() : null;
            if (key == null || pr == null) return;
            Ref<EntityStore> ref = pr.getReference();
            if (ref == null || !ref.isValid()) return;
            var p = store.getComponent(ref, com.hypixel.hytale.server.core.entity.entities.Player.getComponentType());
            if (p != null) p.getHudManager().removeCustomHud(pr, key);
        }
    }

    /** Check 4's seven boxes, each at the screen point worked out for a seat. */
    static final class PlateHud extends com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud {
        static final String KEY = "FragmentRPG:Plates";
        private final int[] x, y;
        private final int n;

        PlateHud(PlayerRef player, int[] x, int[] y, int n) {
            super(player, KEY);
            this.x = x;
            this.y = y;
            this.n = n;
        }

        @Override
        protected void build(UICommandBuilder cmd) {
            cmd.append(BattleHud.DIR + "Plates.ui");
            for (int i = 0; i < 7; i++) {
                cmd.set("#RpgQ" + i + ".Visible", i < n);
                if (i >= n) continue;
                com.hypixel.hytale.server.core.ui.Anchor a = new com.hypixel.hytale.server.core.ui.Anchor();
                a.setLeft(com.hypixel.hytale.server.core.ui.Value.of(x[i]));
                a.setTop(com.hypixel.hytale.server.core.ui.Value.of(y[i]));
                a.setWidth(com.hypixel.hytale.server.core.ui.Value.of(120));
                a.setHeight(com.hypixel.hytale.server.core.ui.Value.of(24));
                cmd.setObject("#RpgQ" + i + ".Anchor", a);
                cmd.set("#RpgQ" + i + "Text.Text", "Unit " + (i + 1) + "  42/60");
            }
        }
    }

    static String list() {
        return "1 clips of the 16 creatures, then Attack, Hurt and Death; 2 three ways to kill a held creature; 3 moving a held creature; "
                + "4 plates two ways and where clicks land; 5 tints of 2, 4 and 8 ticks and the damage numbers' colours; "
                + "6 the item-animation sets and one played on you; 7 how fast the hotbar slot arrives; 8 seven plates and the panels every tick for 30 s";
    }

    static void tell(PlayerRef p, String s) {
        p.sendMessage(Message.raw(s).color("#9fc4ff"));
    }
}
