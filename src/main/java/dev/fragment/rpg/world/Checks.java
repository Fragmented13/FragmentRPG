package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.asset.type.itemanimation.config.ItemPlayerAnimations;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.entity.Frozen;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.damage.Damage;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageCause;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageSystems;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.npc.NPCPlugin;
import it.unimi.dsi.fastutil.Pair;
import org.joml.Vector2fc;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;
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
        /** Check 19 counts the pointer's moves the client sends, for the player whose entity this is. */
        Ref<EntityStore> self;
        final int[] moves = new int[1];
        /** Check 20: presses and releases of our key bindings, and slot changes, seen so far. */
        final int[] inputs = new int[3];
        final float[] pointer = new float[2];
        Arena arena;
        CheckHud hud;
        Vector3d eye, at;
        /** The run gave the player an hour of its own (the stage's light): the one they had before comes back with it. */
        boolean lit;
        /** The run slowed time (check 18 stop), for the player alone or for the world: it runs at 1 again when the run ends. */
        boolean slowed, slowedWorld;
        /** What gives back what the run shows by itself (check 23: the ground), as it ends or is stopped. */
        Runnable end;
        /** The run moved the player's own character (check 18 hero): where it stood, to be put back there. */
        Vector3d home;

        Run(int n, World world, PlayerRef player) {
            this.n = n;
            this.world = world;
            this.player = player;
        }

        void at(long ms, Runnable r) {
            steps.computeIfAbsent(ms, k -> new ArrayList<>()).add(r);
            until = Math.max(until, ms);
        }

        /**
         * A step ms from now. Steps run from the check's own clock, so /rpg stop or the next check drops them with the
         * run: the first build used the world's scheduler, whose tasks outlived the run and struck wolves that were
         * gone (eight "Failed to run task" errors after a stop in the first play session).
         */
        void after(long ms, Runnable r) {
            at(System.currentTimeMillis() - start + ms, r);
        }

        Store<EntityStore> store() {
            return world.getEntityStore().getStore();
        }
    }

    private static final Map<UUID, Run> RUNNING = new ConcurrentHashMap<>();

    static void log(int n, String fmt, Object... args) {
        RpgPlugin.get().info("[FragmentRPG check %d] %s", n, String.format(fmt, args));
    }

    /** A check's instruction or question: in the log, and in the player's chat (the first build only logged them). */
    static void ask(Run r, String line) {
        log(r.n, "%s", line);
        tell(r.player, "check " + r.n + ": " + line);
    }

    static boolean running(UUID player) {
        return RUNNING.containsKey(player);
    }

    /** Starts check n for the player. Returns why it could not, or null. */
    static String start(int n, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String arg, String more) {
        if (Battles.get(player.getUuid()) != null) return "Stop the fight first (/rpg stop).";
        if (Journeys.get(player.getUuid()) != null) return "You are on a journey: /rpg journey back goes home first.";
        String away = Journeys.away(player.getUuid());
        if (away != null) return away;
        if (RUNNING.containsKey(player.getUuid())) return "A check is running already (/rpg stop ends it).";
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return "Could not find where you stand.";
        Vector3d feet = new Vector3d(tc.getPosition());
        double yaw = Math.round(tc.getRotation().yaw() / (Math.PI / 4)) * (Math.PI / 4);
        Run r = new Run(n, world, player);
        r.arena = Arena.around(feet, yaw, RpgPlugin.get().look(), world);
        String why;
        try {
            why = begin(n, r, store, ref, arg, more);
        } catch (RuntimeException e) {
            // nothing a check or the stage spawned stays behind when it fails to start
            log(n, "could not start: %s", e);
            Quiet.once("starting check " + n, e);
            why = "It could not start (" + e.getClass().getSimpleName() + "). The server log says more; nothing was left behind.";
        }
        if (why != null) {
            clear(r);
            return why;
        }
        RUNNING.put(player.getUuid(), r);
        log(n, "started by %s at %.1f %.1f %.1f facing %.0f deg", player.getUsername(), feet.x, feet.y, feet.z,
                Math.toDegrees(Math.atan2(Math.sin(yaw), Math.cos(yaw))));
        return null;
    }

    private static String begin(int n, Run r, Store<EntityStore> store, Ref<EntityStore> ref, String arg, String more) {
        return switch (n) {
            case 1 -> one(r);
            case 2 -> two(r);
            case 3 -> three(r);
            case 4 -> four(r, store, ref);
            case 5 -> five(r);
            case 6 -> six(r, ref, arg);
            case 7 -> seven(r, store, ref);
            case 8 -> eight(r, store, ref);
            case 9 -> nine(r, arg, more);
            case 10 -> ten(r, store, ref, arg);
            case 11 -> eleven(r, store, ref, arg);
            case 14 -> fourteen(r, store, arg);
            case 16 -> sixteen(r, arg, more);
            case 17 -> seventeen(r, arg, more);
            case 18 -> eighteen(r, arg, more);
            case 19 -> nineteen(r, store, ref);
            case 20 -> twenty(r, store, ref);
            case 21 -> twentyOne(r, arg, more);
            case 22 -> twentyTwo(r, arg);
            case 24 -> SoundCheck.start(r, store, ref, arg);
            case StageCheck.N -> StageCheck.run(r, arg, more);
            case 27 -> twentySeven(r);
            case PageCheck.N -> PageCheck.run(r, store, ref);
            case STAGE -> stage(r, store, ref, arg, more);
            default -> "The checks are 1 to 11 (12 and 13 are not built), 14, 16 to 27 and 30.";
        };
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
            if ((r.n == 19 || r.n == STAGE) && screen != null) predicted = reading(screen.x(), screen.y());
            log(r.n, "%s click at %d ms on %s, screen point %s, client time %d%s", left ? "left" : "right", t, what,
                    screen == null ? "none" : String.format("%.4f, %.4f", screen.x(), screen.y()), clientTime, predicted);
        });
        return true;
    }

    /**
     * Check 19: a screen point read two ways as a place on the interface's screen (in units of ours: Zoom), its y growing downward or upward
     * (check 4 showed the point runs about a middle of 0, 0; which way y grows it did not), and the cell of the bar
     * that place is on, by the markup's own numbers. One of the two readings names the cells as they are clicked.
     */
    static String reading(double x, double y) {
        double px = (x + 1) / 2 * Sight.W, down = (y + 1) / 2 * Sight.H, up = (1 - y) / 2 * Sight.H;
        return String.format("; in the interface's units that is %.0f, %.0f if y grows downward (%s) and %.0f, %.0f if upward (%s)",
                px, down, cellAt(px, down), px, up, cellAt(px, up));
    }

    /** The bar's cell a place of that screen is on, as the markup lays the bar: "cell 3", or "no cell". */
    static String cellAt(double px, double py) {
        Kit kit = Kit.load();
        for (int i = 0; i < BattleHud.KEYS; i++) if (Input.in(kit.places.screen("RpgK" + i), px, py)) return "cell " + (i + 1);
        return "no cell";
    }

    private static void clear(Run r) {
        Store<EntityStore> store = r.store();
        for (Ref<EntityStore> ref : r.spawned) {
            if (ref != null && ref.isValid()) store.removeEntity(ref, RemoveReason.REMOVE);
        }
        r.spawned.clear();
        if (r.end != null) {
            Runnable end = r.end;
            r.end = null;
            end.run();
        }
        if (r.hud != null) r.hud.remove(store);
        if (r.eye != null) new BattleCamera(r.player).reset();
        if (r.slowed) {
            r.slowed = false;
            if (r.slowedWorld) Tempo.world(store, 1f);
            Tempo.client(r.player, 1f);
        }
        if (r.home != null) {
            Vector3d home = r.home;
            r.home = null;
            Ref<EntityStore> me = r.player.getReference();
            TransformComponent tc = me != null && me.isValid() ? store.getComponent(me, TransformComponent.getComponentType()) : null;
            if (tc != null && tc.getPosition().distanceSquared(home) > 1e-4) move(store, me, home);
        }
        if (r.lit) {
            r.lit = false;
            try {
                Light.restore(store, r.player);
            } catch (RuntimeException e) {
                Quiet.once("giving the light back", e);
            }
        }
    }

    /** The server is stopping: every check ends and gives back what it took (a world left slow would stay slow). */
    static void stopAll() {
        for (UUID id : new ArrayList<>(RUNNING.keySet())) {
            Run r = RUNNING.remove(id);
            if (r != null && r.world.isAlive()) r.world.execute(() -> clear(r));
        }
    }

    /** Ends a player's check at once, on the world's thread the caller is on (the stage is stood again right after). */
    static void stopNow(UUID player) {
        Run r = RUNNING.remove(player);
        if (r != null) clear(r);
    }

    /** A held NPC with a label over it. */
    static Ref<EntityStore> spawn(Run r, String role, Vector3d at, float yaw, String label) {
        Store<EntityStore> store = r.store();
        // dressed as a fight dresses it (Battle.spawnAs: the Ghoul in its stand)
        Look.UnitLook worn = RpgPlugin.get().look().dressed(role);
        Ref<EntityStore> ref = Battle.spawnAs(store, role, worn == null ? null : worn.model(), worn == null ? 0 : worn.scale(),
                new Vector3d(at).add(0, worn == null ? 0 : worn.lift(), 0), new Rotation3f(0f, yaw, 0f));
        if (ref == null) {
            log(r.n, "could not spawn %s", role);
            return null;
        }
        Battle.hold(store, ref);
        long since = System.currentTimeMillis() - r.start;
        for (long after : new long[]{Battle.SETTLE_MS, 1000}) r.at(since + after, () -> Battle.settle(r.store(), ref));      // as a fight does
        if (label != null) store.ensureAndGetComponent(ref, Nameplate.getComponentType()).setText(label);
        r.spawned.add(ref);
        return ref;
    }

    private static void play(Run r, Ref<EntityStore> ref, String clip, String what) {
        if (ref == null || !ref.isValid()) return;
        boolean ok = ClipCue.play(r.store(), ref, Look.Clip.parse(clip));
        log(r.n, "%s: %s %s", what, clip, ok ? "sent" : "NOT sent (its set is not loaded)");
    }

    /** A point ahead of and to the right of the player, put on the ground under it (check 2's wolves floated). */
    static Vector3d front(Run r, double ahead, double right) {
        Vector3d s = r.arena.partySeats.get(0);
        return r.arena.grounded(new Vector3d(s.x + r.arena.fx * ahead + r.arena.rx * right, s.y, s.z + r.arena.fz * ahead + r.arena.rz * right));
    }

    // ---- 1. the clips of the 16 creatures, then Attack, Hurt and Death on a held one

    private static boolean creaturesListed;

    private static String one(Run r) {
        Look look = RpgPlugin.get().look();
        List<String> roles = creaturesListed ? List.of() : look.check1;
        creaturesListed = true;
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
            ask(r, "a held wolf 4 blocks in front of you: it should stand still, then play Alerted, the attack, Hurt and Death, 2 s apart");
            r.after(1000, () -> play(r, wolf, "Alerted", "wind-up"));
            r.after(3000, () -> play(r, wolf, "Wolf_Black_Default:Bite", "attack"));
            r.after(5000, () -> play(r, wolf, "Hurt", "hurt"));
            r.after(7000, () -> play(r, wolf, "Death", "death"));
        });
        r.at(t + 10000, () -> ask(r, "Did it stand still before? Did each clip play on cue? Did Death stay down, or stand back up?"));
        return null;
    }

    // ---- 21. any role's clips by name (the art pass, Dec 17: which of the game's own clips a unit could play)

    /**
     * /rpg check 21 <role> <clip> [clip ...]: a held creature of that role, 4 blocks ahead, plays each clip named,
     * 2.5 s apart, with the clip's name over it. A clip is a set of the role's model (Threaten, HurtHeavy) or
     * Set:Clip of an item animation set (Skeleton_Bow:ShootCharging). The log names the model's sets first, and for
     * each clip whether its set was loaded: a clip that was sent and did not show is one the role cannot play.
     */
    private static String twentyOne(Run r, String role, String more) {
        Look look = RpgPlugin.get().look();
        String usage = "/rpg check 21 <role> <clip> [clip ...] (up to nine clips), as: 21 Wolf_Black Threaten Howl; or 21 reel fights [names], every beat of a fight as the stage times it; or 21 reel <" + String.join(" | ", look.check21.keySet())
                + ">: a list of creatures and clips from clips.json, one after another";
        if (role == null || role.isBlank()) return usage;
        List<String> lines;
        if (role.equalsIgnoreCase("reel") && more != null && more.trim().toLowerCase(java.util.Locale.ROOT).startsWith("fights")) {
            return FightsReel.play(r, more.trim().substring("fights".length()).trim());
        }
        if (role.equalsIgnoreCase("reel")) {
            lines = more == null ? null : look.check21.get(more.trim());
            if (lines == null || lines.isEmpty()) return usage;
        } else {
            if (more == null || more.isBlank()) return usage;
            lines = List.of(role + " " + more.trim());
        }
        // A creature shows no clip sent in its first second (seen Dec 21: 13 first clips of 13 stood still, the same
        // clip played when it came later), so the first clip waits SETTLE ms after the spawn.
        final long SETTLE = 3000;
        long t = 0;
        for (String line : lines) {
            String[] w = line.trim().split("\\s+");
            if (w.length < 2) continue;
            String who = w[0];
            String[] clips = java.util.Arrays.copyOfRange(w, 1, w.length);
            long at = t;
            Ref<?>[] held = new Ref<?>[1];
            r.at(at, () -> {
                Ref<EntityStore> u = spawn(r, who, front(r, 4, 0), r.arena.enemyYaw, "check 21: " + who);
                held[0] = u;
                if (u == null) {
                    ask(r, "no creature of the role " + who + " could be spawned: the log says why");
                    return;
                }
                ModelComponent mc = r.store().getComponent(u, ModelComponent.getComponentType());
                log(21, "%s: %s", who, mc == null || mc.getModel() == null ? "no model"
                        : String.join(" ", new TreeMap<>(mc.getModel().getAnimationSetMap()).keySet()));
                ask(r, who + ", 4 blocks in front of you, plays " + clips.length + " clip" + (clips.length == 1 ? "" : "s")
                        + ", 2.5 s apart from 3 s after it stands; each one's name shows over it");
            });
            for (int i = 0; i < clips.length; i++) {
                String clip = clips[i];
                r.at(at + SETTLE + i * 2500L, () -> {
                    @SuppressWarnings("unchecked") Ref<EntityStore> u = (Ref<EntityStore>) held[0];
                    if (u == null || !u.isValid()) return;
                    Nameplate n = r.store().getComponent(u, Nameplate.getComponentType());
                    if (n != null) n.setText(clip);
                    play(r, u, clip, who + " clip");
                });
            }
            t = at + SETTLE + clips.length * 2500L + 1000;
            if (lines.size() > 1) r.at(t - 200, () -> {      // a reel: this one leaves before the next stands in its place
                @SuppressWarnings("unchecked") Ref<EntityStore> u = (Ref<EntityStore>) held[0];
                if (u != null && u.isValid()) {
                    r.store().removeEntity(u, RemoveReason.REMOVE);
                    r.spawned.remove(u);
                }
            });
        }
        r.at(t + 500, () -> ask(r, "Which of them showed, and which reads as the move it would stand for?"));
        return null;
    }

    // ---- 22. the band's people in their looks (Dec 21): each beat of a fight in turn, all at once

    /** The beats check 22 goes through, in the order a fight might have them; a person's clip for each is heroes.json's. */
    static final List<String> BEATS = List.of("windup", "attack", "cast", "release", "hurt", "hurt-heavy", "hurt-burn", "guard", "victory", "low", "sit", "down", "lie", "up");

    /**
     * Who check 22 stands up for a word: nobody named: one of each class; a class: its people; a name: that one; band: everyone. A number behind
     * it is the step of what they hold and wear ("band 3", "3": one of each class); without one they have their first; 0: the game's own things.
     */
    static List<Heroes.Person> called(Heroes h, String word) {
        String[] w = word == null ? new String[]{""} : word.trim().split("\\s+");
        boolean told = w[w.length - 1].matches("[0-9]");
        int step = told ? Integer.parseInt(w[w.length - 1]) : h.step(1);
        return who(h, told ? String.join(" ", java.util.Arrays.copyOf(w, w.length - 1)) : word).stream().map(p -> h.in(p, step)).toList();
    }

    private static List<Heroes.Person> who(Heroes h, String word) {
        if (word == null || word.isBlank()) {
            List<Heroes.Person> out = new ArrayList<>();
            for (String c : h.classes()) out.add(h.of(c).get(0));
            return out;
        }
        if (word.equalsIgnoreCase("band")) return h.all();
        for (String c : h.classes()) if (c.equalsIgnoreCase(word)) return h.of(c);
        Heroes.Person one = h.named(word);
        return one == null ? List.of() : List.of(one);
    }

    /**
     * /rpg check 22 [class | name | band] [step]: the band's people side by side in front of the player, as a fight spawns and holds
     * them. They stand in their weapon's idle for 3 s, then play each beat together, 2.5 s apart, its role and clip over
     * their heads. What to see: the clothes and capes sit on the body, the weapon is in the hand, the fall ends where the
     * lying pose begins.
     */
    private static String twentyTwo(Run r, String word) {
        Look look = RpgPlugin.get().look();
        List<Heroes.Person> who = called(look.heroes, word);
        if (who.isEmpty()) return "/rpg check 22 [" + String.join(" | ", look.heroes.classes()) + " | a name | band] [1 | 2 | 3]: one of each class, the people of one, one of them, or everyone; the number is the step of what they hold and wear.";
        final long SETTLE = 3000, STEP = 2500;      // no clip shows in a creature's first second (check 21)
        List<Ref<EntityStore>> refs = new ArrayList<>();
        r.at(0, () -> {
            double apart = 1.7, ahead = who.size() == 1 ? 4 : who.size() == 2 ? 5 : who.size() < 6 ? 6.5 : 11;
            for (int i = 0; i < who.size(); i++) {
                Heroes.Person p = who.get(i);
                Ref<EntityStore> u = spawn(r, p.look().role(), front(r, ahead, (i - (who.size() - 1) / 2.0) * apart), r.arena.enemyYaw, p.name());
                refs.add(u);
                if (u == null) {
                    ask(r, p.name() + " did not come in (role " + p.look().role() + "): the log says why");
                    continue;
                }
                ModelComponent mc = r.store().getComponent(u, ModelComponent.getComponentType());
                log(22, "%s, %s: role %s, model %s, %s pieces worn", p.name(), p.cls(), p.look().role(), mc == null || mc.getModel() == null ? "none" : mc.getModel().getModelAssetId(),
                        mc == null || mc.getModel() == null || mc.getModel().getAttachments() == null ? "no" : String.valueOf(mc.getModel().getAttachments().length));
            }
            ask(r, who.size() + " of the band stand in front of you; from 3 s on they play the beats of a fight together, 2.5 s apart, each one's name over their heads");
        });
        for (int i = 0; i < BEATS.size(); i++) {
            String role = BEATS.get(i);
            r.at(SETTLE + i * STEP, () -> {
                for (int k = 0; k < who.size(); k++) {
                    Heroes.Person p = who.get(k);
                    Ref<EntityStore> u = k < refs.size() ? refs.get(k) : null;
                    Look.Clip clip = p.look().clips().get(role);
                    if (u == null || !u.isValid() || clip == null) continue;
                    label(r, u, p.name() + "  " + role + "  " + clip);
                    if (clip.set() == null && !ClipCue.worn(r.store(), u, clip.name())) log(22, "%s: their model has no set %s", p.name(), clip.name());
                    play(r, u, clip.toString(), p.name() + " " + role);
                }
            });
        }
        r.at(SETTLE + BEATS.size() * STEP + 500, () -> ask(r, "Does each read as its class and as itself? Does anything stick out of a body, hang in the air, or stand up after the fall before 'up'?"));
        return null;
    }

    // ---- 2. how a unit falls: an enemy dies, an ally lies down and is revived

    private static String two(Run r) {
        r.at(0, () -> {
            Ref<EntityStore> a = spawn(r, "Wolf_Black", front(r, 4, -1.5), r.arena.enemyYaw, "1: an enemy dies");
            Ref<EntityStore> b = spawn(r, "Wolf_Black", front(r, 4, 1.5), r.arena.enemyYaw, "2: an ally falls, revived at 6 s");
            ask(r, "two wolves: 1 dies as an enemy does in a fight, 2 falls as an ally does and gets up again");
            r.after(2000, () -> {
                if (a != null && a.isValid()) {
                    r.store().tryRemoveComponent(a, Frozen.getComponentType());
                    Nameplate n = r.store().getComponent(a, Nameplate.getComponentType());
                    if (n != null) n.setText("");
                }
                play(r, b, "Death", "2: the ally's Death clip");
            });
            r.after(2050, () -> {
                if (a != null && a.isValid()) Battle.kill(r.store(), a);
                log(2, "1: killed a tick after it was let go, with no loot");
            });
            r.after(2000 + 667, () -> play(r, b, "Sleep", "2: lies down (Sleep)"));
            r.after(6000, () -> {
                if (b == null || !b.isValid()) return;
                AnimationUtils.stopAnimation(b, AnimationSlot.Action, true, r.store());
                Battle.pose(r.store(), b, false);
                log(2, "2: revived: stands again");
            });
            r.after(8000, () -> ask(r, "Did 1 drop any loot? Did 2 stay down after its fall, and stand at 6 s?"));
        });
        r.until = 9000;
        return null;
    }

    // ---- 27. how high a push throws the player's own character

    /**
     * What a place with spouts of wind stands on, and nothing here has shown yet: the road's soft hand pushes a player back with 3 up beside it (Wander.push), and how
     * high a stronger one throws him, how smoothly, and whether the fall costs him anything is only seen in the game.
     */
    private static String twentySeven(Run r) {
        double[] up = {8, 12, 16, 22};
        for (int i = 0; i < up.length; i++) {
            double v = up[i];
            r.at(500 + i * 5000L, () -> {
                double from = height(r);
                double[] top = {from, 0};
                Wander.push(r.store(), r.player.getReference(), 0, v, 0);
                for (int k = 1; k <= 90; k++) {
                    int ms = 50 * k;
                    r.after(ms, () -> {
                        double y = height(r);
                        if (y > top[0]) {
                            top[0] = y;
                            top[1] = ms;
                        }
                    });
                }
                r.after(4600, () -> ask(r, String.format("a push of %.0f blocks a second threw you %.1f blocks high, the top after %.1f s", v, top[0] - from, top[1] / 1000)));
            });
        }
        r.at(21_000, () -> ask(r, "Was each throw smooth? Did a landing cost you health?"));
        return null;
    }

    private static double height(Run r) {
        Ref<EntityStore> me = r.player.getReference();
        TransformComponent t = me == null || !me.isValid() ? null : r.store().getComponent(me, TransformComponent.getComponentType());
        return t == null ? 0 : t.getPosition().y;
    }

    // ---- 3. the same run at three speeds, side by side

    private static String three(Run r) {
        int[] ticks = {5, 10, 15};
        r.at(0, () -> {
            Vector3d toYou = new Vector3d(-r.arena.fx, 0, -r.arena.fz);
            List<Ref<EntityStore>> wolves = new ArrayList<>();
            for (int i = 0; i < ticks.length; i++) {
                wolves.add(spawn(r, "Wolf_Black", front(r, 7, -2.5 + 2.5 * i), r.arena.enemyYaw,
                        String.format("%d ticks (%d ms)", ticks[i], Math.round(ticks[i] * 1000 / 30.0))));
            }
            ask(r, "three wolves, left to right: each runs 4 blocks toward you in 5, 10 and 15 ticks, all at once, then runs back; twice");
            for (int round = 0; round < 2; round++) {
                long t0 = 2000L + round * 5000L;
                for (int i = 0; i < ticks.length; i++) {
                    Ref<EntityStore> w = wolves.get(i);
                    int n = ticks[i];
                    r.after(t0, () -> run(r, w, toYou, 4, n, r.arena.enemyYaw));
                    r.after(t0 + 2000, () -> run(r, w, toYou, -4, n, r.arena.enemyYaw));
                }
            }
            r.after(12500, () -> ask(r, "Which speed looked smooth: 5, 10 or 15 ticks? Did they run while moving and stand still between?"));
        });
        r.until = 13500;
        return null;
    }

    /**
     * Moves a held unit dist blocks along dir over n ticks, eased, as a fight moves one (MoveCue.Slide): it turns to
     * the way it goes and runs, then stands and turns to faceAfter.
     */
    private static void run(Run r, Ref<EntityStore> ref, Vector3d dir, double dist, int n, float faceAfter) {
        if (ref == null || !ref.isValid()) return;
        TransformComponent tc = r.store().getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return;
        Vector3d from = new Vector3d(tc.getPosition());
        Vector3d to = r.arena.grounded(new Vector3d(from).add(new Vector3d(dir).mul(dist)));
        Battle.turn(r.store(), ref, Battle.yawToward(from, to));
        Battle.pose(r.store(), ref, true);
        for (int i = 1; i <= n; i++) {
            double p = i / (double) n, w = 1 - (1 - p) * (1 - p);
            boolean last = i == n;
            r.after(33L * i, () -> {
                if (!ref.isValid()) return;
                TransformComponent t = r.store().getComponent(ref, TransformComponent.getComponentType());
                if (t != null) t.setPosition(new Vector3d(from).lerp(to, w));
                if (last) {
                    Battle.pose(r.store(), ref, false);
                    Battle.turn(r.store(), ref, faceAfter);
                }
            });
        }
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
            ask(r, "seven units with nameplates, and a HUD box where the battle camera should show each (a guess: 70 degree field of view, "
                    + "1920x1080). Click each unit once, left to right; each click logs where it landed. A click here does no damage.");
        });
        r.until = 60000;
        return null;
    }

    // ---- 5. a tint for 2, 4 and 8 ticks, and the damage numbers' colours

    private static String five(Run r) {
        r.at(0, () -> {
            Ref<EntityStore> wolf = spawn(r, "Wolf_Black", front(r, 3.5, 0), r.arena.enemyYaw, "check 5");
            if (wolf == null) return;
            int[] ticks = {4, 8, 16};
            for (int i = 0; i < ticks.length; i++) {
                int t = ticks[i];
                r.after(1500L + 1500L * i, () -> {
                    boolean ok = TintCue.tint(r.store(), wolf, "fire", t / 30f);
                    ask(r, String.format("a fire tint for %d ticks (%d ms): %s", t, Math.round(t * 1000 / 30.0), ok ? "can you see it?" : "NOT added"));
                });
            }
            String[] causes = {"Physical", "Fire", "Ice", "Earth", "Wind", "Elemental", "Lightning", "Poison"};
            for (int i = 0; i < causes.length; i++) {
                String cause = causes[i];
                int amount = 10 + i;
                r.after(7000L + 900L * i, () -> {
                    DamageCause dc = DamageCause.getAssetMap().getAsset(cause);
                    if (dc == null) {
                        log(5, "no damage cause %s", cause);
                        return;
                    }
                    DamageSystems.executeDamage(wolf, r.store(), new Damage(NumberCue.source(r.player.getReference()), dc, amount));
                    ask(r, String.format("a %s hit of %d: what colour was its number?", cause, amount));
                });
            }
        });
        r.until = 15000;
        return null;
    }

    // ---- 6. the item-animation sets, and the hero's clips played on the player

    private static boolean setsListed;

    private static String six(Run r, Ref<EntityStore> ref, String clip) {
        if (!setsListed) {
            setsListed = true;
            var map = ItemPlayerAnimations.getAssetMap().getAssetMap();
            List<String> keys = new ArrayList<>(map.keySet());
            java.util.Collections.sort(keys);
            log(6, "%d item-animation sets are loaded", keys.size());
            for (String key : keys) {
                ItemPlayerAnimations a = map.get(key);
                String names = a == null || a.getAnimations() == null ? "" : String.join(" ", new TreeMap<>(a.getAnimations()).keySet());
                if (!key.contains("/NPC/") && !key.startsWith("NPC/")) log(6, "%s: %s", key, names);
            }
        }
        // seen from in front, at the fight's lens: the game's own view is first person, where your character does not show
        TransformComponent tc = r.store().getComponent(ref, TransformComponent.getComponentType());
        if (tc != null) {
            Arena a = r.arena;
            Vector3d feet = new Vector3d(tc.getPosition());
            Vector3d eye = new Vector3d(feet).add(a.fx * 4.2 + a.rx * 2.2, 1.7, a.fz * 4.2 + a.rz * 2.2);
            BattleCamera cam = new BattleCamera(r.player);
            cam.lens((float) RpgPlugin.get().look().fov());
            cam.shot(eye, new Vector3d(feet).add(0, 0.9, 0), 1f);
            r.eye = eye;
        }
        if ("fall".equalsIgnoreCase(clip)) {
            // the hero's fall as a fight plays it (ClipCue.lieDown): its down clip, then its lying pose, held; then it stands
            Look.UnitLook me = RpgPlugin.get().look().player;
            Look.Clip down = me.clips().get("down"), lie = me.clips().get("lie");
            if (down == null || lie == null) return "clips.json gives the player no down or no lie clip.";
            r.after(1000, () -> ask(r, "down: " + down + (ClipCue.play(r.store(), ref, down) ? "" : " (NOT sent)")));
            r.after(1000L + Math.max(0, me.downMs() - 60), () -> ask(r, "lie: " + lie + (ClipCue.play(r.store(), ref, lie) ? "" : " (NOT sent)")));
            r.after(4000, () -> ask(r, "press a number key now: does your character stay down? (a fight plays the pose again when the slot changes; this check does not)"));
            r.after(9000, () -> {
                ClipCue.release(r.store(), ref);
                ask(r, "let go: your character stands up");
            });
            r.until = 10500;
            return null;
        }
        List<String[]> plays = new ArrayList<>();
        if (clip != null) {
            plays.add(new String[] {"your clip", clip});
        } else {
            for (String role : List.of("windup", "attack", "cast", "release", "guard", "hurt", "drink")) {
                Look.Clip c = RpgPlugin.get().look().player.clips().get(role);
                if (c != null) plays.add(new String[] {role, c.toString()});
            }
        }
        ask(r, "watch your character: the hero's clips, one every 1.5 s (" + plays.size() + ")");
        for (int i = 0; i < plays.size(); i++) {
            String[] pl = plays.get(i);
            r.after(1000L + 1500L * i, () -> {
                boolean ok = ClipCue.play(r.store(), ref, Look.Clip.parse(pl[1]));
                ask(r, String.format("%s: %s %s", pl[0], pl[1], ok ? "" : "(NOT sent: its set is not loaded)"));
            });
        }
        r.after(1500L + 1500L * plays.size(), () -> ask(r, "Which of them played on your character?"));
        r.until = 2500L + 1500L * plays.size();
        return null;
    }

    // ---- 7. how fast the server learns the hotbar slot

    private static String seven(Run r, Store<EntityStore> store, Ref<EntityStore> ref) {
        int[] last = {Hotbars.activeSlot(store, ref), Hotbars.componentSlot(store, ref)};
        if (last[0] < 0 && last[1] < 0) return "Could not read your hotbar.";
        long[] lastAt = {0};
        int[] changes = {0};
        r.clicks = true;
        r.everyTick = () -> {
            Ref<EntityStore> me = r.player.getReference();
            int a = Hotbars.activeSlot(r.store(), me), c = Hotbars.componentSlot(r.store(), me);
            if (a == last[0] && c == last[1]) return;
            long t = System.currentTimeMillis() - r.start;
            changes[0]++;
            ask(r, String.format("slot %d seen at %d ms (%d ms after the last change); inventory %d, hotbar component %d",
                    a + 1, t, t - lastAt[0], a + 1, c + 1));
            last[0] = a;
            last[1] = c;
            lastAt[0] = t;
        };
        ask(r, "for 20 s: press 1 to 9 now and then; each change the server sees is shown here");
        r.at(20000, () -> ask(r, changes[0] + " slot changes seen. Did any key you pressed not show up?"));
        r.until = 20000;
        return null;
    }

    // ---- 8. seven nameplates, the turn rail, a party plate and the skill bar updated every tick for 30 s

    // ---- 19. where a click lands on the bar: a numbered move is to be clicked as well as pressed (Angel, Dec 11)

    /**
     * The fight's bar under the fight's camera, which frees the pointer, and every click logged with its screen point.
     * A HUD has no events of its own, so a cell can only be clicked by that point: this shows the point's units,
     * whether a click over a piece of the HUD is sent at all, and how the bar lies in the player's window. It also
     * counts the pointer's moves the client sends (the fight's camera asks for them).
     */
    private static String nineteen(Run r, Store<EntityStore> store, Ref<EntityStore> ref) {
        com.hypixel.hytale.server.core.entity.entities.Player p = store.getComponent(ref, com.hypixel.hytale.server.core.entity.entities.Player.getComponentType());
        if (p == null) return "Could not find you as a player.";
        Look look = RpgPlugin.get().look();
        Kit kit = RpgPlugin.get().kit();
        BattleHud hud = new BattleHud(r.player, kit, false);
        r.hud = CheckHud.battle(p, r.player, hud);
        Vector3d[] o = CameraCue.overviewShot(r.arena, look);
        r.eye = o[0];
        r.at = o[1];
        new BattleCamera(r.player).shot(o[0], o[1], 1f);
        UICommandBuilder cmd = new UICommandBuilder();
        List<BattleHud.Pennant> order = new ArrayList<>();
        for (String mark : new String[]{"Face_Mage", "Mark_Bear", "Mark_Wolf", "Mark_Skull"}) order.add(new BattleHud.Pennant(BattleHud.Face.piece(mark), !mark.equals("Face_Mage") && !mark.equals("Mark_Bear"), false));
        BattleHud.rail(cmd, kit, 1, order, 0, "check 19", BattleHud.Pics.NONE);
        BattleHud.partyRow(cmd, kit, 0, 1, true, true, "check 19", "", BattleHud.Face.piece("Face_Mage"), true, BattleHud.Pics.NONE);
        BattleHud.partyHp(cmd, kit, 0, 54, 54);
        BattleHud.partyMana(cmd, kit, 0, 64, 64);
        BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
        BattleHud.barShown(cmd, true);
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, CHECK8[i], false);
        hud.send(cmd);
        r.clicks = true;
        r.self = ref;
        StringBuilder lefts = new StringBuilder();
        for (int i = 0; i < BattleHud.KEYS; i++) lefts.append(i == 0 ? "" : ", ").append(kit.places.screen("RpgK" + i)[0]);
        log(19, "the bar as the markup lays it, in the interface's units: nine cells %d square, their tops at row %d, their lefts at columns %s",
                kit.places.at("RpgK0").w(), kit.places.screen("RpgK0")[1], lefts);
        long[] last = {0};
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            if (now - last[0] < 5000) return;
            if (last[0] > 0) log(19, "%d moves of the pointer sent in 5 s; the last at screen point %.4f, %.4f", r.moves[0], r.pointer[0], r.pointer[1]);
            last[0] = now;
            r.moves[0] = 0;
        };
        ask(r, "the skill bar is up for 90 s. Click each of its nine cells once, left to right; then the first face of the turn order at the top; "
                + "then the grass in the middle of the picture; then as near the picture's lower right corner as you can. Each click logs where it landed.");
        r.until = 90000;
        return null;
    }

    // ---- 20. key bindings of our own (0.8.1's input actions): does every press of a number key reach the server?

    /**
     * For 40 s every key binding of ours the client sends (FragmentRPG_Cell1 to 9 on the number row: Started on a
     * press, Completed on its release) is logged with the hotbar slot then in hand, and so is every change of that
     * slot the server sees. What it is to show: whether a press of the key of the slot already in hand is sent (the
     * game sends nothing for it as a slot change), whether the hotbar still changes slot under our bindings, and how
     * soon each arrives. The bindings are listed in the game's Controls settings under the pack's name.
     */
    private static String twenty(Run r, Store<EntityStore> store, Ref<EntityStore> ref) {
        var map = com.hypixel.hytale.server.core.asset.type.inputaction.InputActionDefinition.getAssetMap();
        StringBuilder ours = new StringBuilder();
        int found = 0;
        for (int n = 1; n <= BattleHud.KEYS; n++) {
            var a = map.getAsset(RpgPlugin.INPUT + "Cell" + n);
            if (a == null || a.isUnknown()) continue;
            found++;
            ours.append(n == 1 ? "" : ", ").append(a.getId()).append(" on ").append(a.getScancode() != null ? a.getScancode() : a.getKeycode());
        }
        log(20, "%d of our key bindings are loaded: %s", found, ours);
        if (found == 0) return "None of FragmentRPG's key bindings is loaded (Server/InputActions): see the server log.";
        r.self = ref;
        int[] last = {Hotbars.activeSlot(store, ref)};
        long[] lastAt = {0};
        r.everyTick = () -> {
            Ref<EntityStore> me = r.player.getReference();
            int a = Hotbars.activeSlot(r.store(), me);
            if (a == last[0]) return;
            long t = System.currentTimeMillis() - r.start;
            r.inputs[2]++;
            log(20, "slot %d in hand at %d ms (%d ms after the last change)", a + 1, t, t - lastAt[0]);
            last[0] = a;
            lastAt[0] = t;
        };
        ask(r, "for 40 s: press each number key twice in a row (1 1 2 2 ... 9 9), then hold 5 down for a second. "
                + "Every key binding of FragmentRPG and every slot change the server sees is logged.");
        r.at(40000, () -> ask(r, String.format("%d presses and %d releases of our bindings, %d slot changes seen.", r.inputs[0], r.inputs[1], r.inputs[2])));
        r.until = 40000;
        return null;
    }

    /** One of our key bindings, as the server hands it over: logged while check 20 listens for that player. */
    static void inputAction(UUID player, String id, String trigger) {
        Run r = RUNNING.get(player);
        if (r == null || r.n != 20) return;
        long t = System.currentTimeMillis() - r.start;
        if (trigger.equals("Started")) r.inputs[0]++;
        else r.inputs[1]++;
        int slot = r.self == null ? -1 : Hotbars.activeSlot(r.store(), r.self);
        log(20, "%s %s at %d ms, slot %d in hand", id, trigger, t, slot + 1);
    }

    /** A move of the pointer, as the client sends them under the fight's camera: counted while check 19 listens. */
    static void moved(Ref<EntityStore> player, Vector2fc screen) {
        if (RUNNING.isEmpty() || player == null || screen == null) return;
        for (Run r : RUNNING.values()) {
            if (r.self != null && r.self.equals(player)) {
                r.moves[0]++;
                r.pointer[0] = screen.x();
                r.pointer[1] = screen.y();
            }
        }
    }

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
        Kit kit = RpgPlugin.get().kit();
        BattleHud hud = new BattleHud(r.player, kit, false);
        p.getHudManager().addCustomHud(r.player, hud);
        r.hud = CheckHud.wrap(hud);
        // the pennants the rail turns over every tick: the Mage's mark and seven plain marks (no AssetImage here, so a
        // stutter is the panels' own and not a picture's loading)
        String[] marks = {"Face_Mage", "Mark_Bear", "Mark_Wolf", "Mark_Skull", "Mark_Trork", "Mark_Wolf", "Mark_Skull", "Mark_Trork"};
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
            List<BattleHud.Pennant> order = new ArrayList<>();
            for (int i = 0; i < marks.length; i++) order.add(new BattleHud.Pennant(BattleHud.Face.piece(marks[i]), i >= 2, i < (tick / 10) % 8));
            BattleHud.rail(cmd, kit, 1 + tick / 80, order, (tick / 10) % 8, "ACTING", BattleHud.Pics.NONE);
            BattleHud.partyRow(cmd, kit, 0, 1, true, tick % 20 < 10, "check 8", "", BattleHud.Face.piece("Face_Mage"), true, BattleHud.Pics.NONE);
            BattleHud.partyLoss(cmd, kit, 0, 60, 60);
            BattleHud.partyHp(cmd, kit, 0, tick % 60, 60);
            BattleHud.partyMana(cmd, kit, 0, (tick * 3) % 64, 64);
            BattleHud.partyCharge(cmd, 0, (tick * 2) % 100);
            if (tick == 0) {
                BattleHud.barAt(cmd, kit, BattleHud.BAR_IN);
                BattleHud.barShown(cmd, true);
                for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, kit, i, CHECK8[i], false);
            }
            int k = tick % BattleHud.KEYS, was = (tick + BattleHud.KEYS - 1) % BattleHud.KEYS;
            if (tick > 0) BattleHud.cell(cmd, kit, was, CHECK8[was], false);
            BattleHud.cell(cmd, kit, k, CHECK8[k], true);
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
        ask(r, "for 30 s: seven nameplates, the turn rail, a party plate and the skill bar change every tick; look for stutter");
        r.until = 30000;
        return null;
    }

    // ---- 9. a named particle system at a held wolf, or one of the game's projectile models flown to it (P3.0)

    /**
     * /rpg check 9 <name> [number]. A name that is a model asset is flown from where you stand to the wolf, as a bolt
     * flies in a fight (number: the flight in milliseconds, 400 if none); any other name is played as a particle system
     * at the wolf's chest (number: its scale, 1 if none; the word feet instead: at its feet, for an effect that stands
     * on the ground). Ten times, two seconds apart: what stands in for an effect is looked at here before look.json
     * names it, and so is a particle system of our own (tools/fx_rpg.py) before any move plays it.
     */
    private static String nine(Run r, String name, String more) {
        if (name == null || name.isBlank()) {
            return "Name a particle system or a projectile model: /rpg check 9 Ability_Ice_Impact, or /rpg check 9 Ice_Bolt 400.";
        }
        if (r.arena.enemySeats.isEmpty() || r.arena.partySeats.isEmpty()) return "stage.json has no seats.";
        Vector3d seat = r.arena.enemySeats.get(0);
        if (spawn(r, "Wolf_Black", seat, r.arena.enemyYaw, "check 9") == null) return "Could not bring in the wolf.";
        Vector3d chest = new Vector3d(seat).add(0, 0.9, 0);
        Vector3d hand = new Vector3d(r.arena.partySeats.get(0)).add(0, 1.1, 0);
        // seen from the side at the fight's lens, as a fight shows it (0.1.5 left the game's own first-person view,
        // with the wolf at the picture's edge)
        Arena a = r.arena;
        Vector3d mid = new Vector3d(hand).add(chest).mul(0.5);
        Vector3d eye = new Vector3d(mid).add(a.rx * 7.5 - a.fx * 0.8, 1.6, a.rz * 7.5 - a.fz * 0.8);
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) RpgPlugin.get().look().fov());
        cam.shot(eye, mid, 1f);
        r.eye = eye;
        boolean model = com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset.getAssetMap().getAsset(name) != null;
        boolean feet = more != null && more.trim().equalsIgnoreCase("feet");
        Vector3d at = feet ? new Vector3d(seat).add(0, 0.05, 0) : chest;
        double number = feet ? 0 : RpgCommand.parse(more == null ? "" : more);
        int ms = (int) (number > 0 ? number : 400);
        float scale = (float) (number > 0 ? number : 1);
        List<EffectCue.Flight> flying = new ArrayList<>();
        for (int i = 0; i < 10; i++) {
            int shot = i + 1;
            r.after(1000L + 2000L * i, () -> {
                long now = System.currentTimeMillis();
                if (model) {
                    Ref<EntityStore> bolt = EffectCue.carrier(r.store(), name, hand, chest, ms / 1000.0 + 1.5);
                    if (bolt != null) flying.add(new EffectCue.Flight(r.store(), bolt, EffectCue.straight(hand, chest), now, ms));
                    log(9, "%d: the model %s flies %.1f blocks in %d ms%s", shot, name, hand.distance(chest), ms, bolt == null ? " (NOT made)" : "");
                } else {
                    try {
                        com.hypixel.hytale.server.core.universe.world.ParticleUtil.spawnParticleEffect(name, at, 0f, 0f, 0f, scale, 0f, r.store());
                        log(9, "%d: the particle system %s at scale %.2f, at the wolf's %s", shot, name, scale, feet ? "feet" : "chest");
                    } catch (RuntimeException e) {
                        log(9, "%d: the particle system %s could not be played: %s", shot, name, e);
                    }
                }
            });
        }
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            flying.removeIf(f -> !f.run(now));
        };
        ask(r, (model ? "the model " + name + " flies from you to the wolf in " + ms + " ms" : "the particle system " + name + " plays at the wolf's " + (feet ? "feet" : "chest") + ", scale " + scale)
                + ", ten times, two seconds apart");
        r.until = 22000;
        return null;
    }

    // ---- 16. a thing that stands on the ground, built in blocks, beside the same thing as a flat picture

    /**
     * /rpg check 16 [glow] [full] [packet]. Two held wolves six blocks apart, seen from the side at the fight's lens.
     * Under the near one (its plate says "blocks") the ice spikes come up as a prop: a model of ours with a clip
     * (Prop). At the far one ("flat") the same moment plays as the trial flipbook, one picture that faces the camera.
     * Eight times, four seconds apart. glow: the prop that makes its own light. full: the prop dressed as a move
     * would dress it, with its two beats' particles and sounds (props.json). packet: the clip is sent after the prop
     * was added, not put on it before (0.1.10 showed both ways play it from its first frame; a fight uses the first).
     */
    private static String sixteen(Run r, String arg, String more) {
        String words = ((arg == null ? "" : arg) + " " + (more == null ? "" : more)).toLowerCase(java.util.Locale.ROOT);
        boolean glow = words.contains("glow"), atSpawn = !words.contains("packet"), full = words.contains("full");
        Prop.Def def = Prop.def(glow ? "Rpg_Trial_Spikes_Glow" : "Rpg_Trial_Spikes");
        if (def == null) return "props.json has no such prop.";
        if (com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset.getAssetMap().getAsset(def.id()) == null) {
            return "The pack's model " + def.id() + " is not loaded (the server log says why).";
        }
        Arena a = r.arena;
        Vector3d near = front(r, 5, 0), far = front(r, 11, 0);
        if (spawn(r, "Wolf_Black", near, a.enemyYaw, "blocks") == null || spawn(r, "Wolf_Black", far, a.enemyYaw, "flat") == null) {
            return "Could not bring in the wolves.";
        }
        Vector3d mid = new Vector3d(near).add(far).mul(0.5).add(0, 0.9, 0);
        Vector3d eye = new Vector3d(mid).add(a.rx * 8.2, 1.3, a.rz * 8.2);
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) RpgPlugin.get().look().fov());
        cam.shot(eye, mid, 1f);
        r.eye = eye;
        String flat = "Rpg_Trial_IceSpikes";
        float yaw = Prop.yaw(a);
        List<Prop.Standing> standing = new ArrayList<>();
        int rounds = 8;
        for (int i = 0; i < rounds; i++) {
            int round = i + 1;
            r.after(1500L + 4000L * i, () -> {
                long now = System.currentTimeMillis();
                Prop.Standing p = Prop.stand(r.store(), def, near, yaw, 1, atSpawn, now);
                if (p == null) {
                    log(16, "%d: the prop %s could NOT be stood", round, def.id());
                    return;
                }
                r.spawned.add(p.ref);
                p.beats = beat -> {
                    long t = System.currentTimeMillis() - now;
                    Prop.Beat dress = beat.equals("erupt") ? def.erupt() : def.broke();
                    if (beat.equals("erupt")) {
                        // the flat picture starts with the prop's clip, so the two can be told apart frame by frame
                        particle(r, flat, new Vector3d(far).add(0, 0.05, 0));
                    }
                    if (full) {
                        if (dress.system() != null) particle(r, dress.system(), new Vector3d(near).add(0, 0.05, 0));
                        if (dress.sound() != null) sound(r, dress.sound());
                    }
                    log(16, "%d: %s at %d ms%s", round, beat.equals("erupt") ? "the clip " + def.clip() + (atSpawn ? " was on the prop when it was added" : " was sent")
                            + ", and " + flat + " plays at the other wolf" : "the prop breaks", t, full ? " (dressed: " + dress.system() + ", " + dress.sound() + ")" : "");
                };
                standing.add(p);
            });
        }
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            standing.removeIf(p -> !p.run(now));
        };
        ask(r, "under the wolf called blocks the ice spikes come up as a model of ours (" + def.id() + (atSpawn ? ", its clip on it when it is added" : ", its clip sent "
                + Prop.SEEN_AFTER + " ms after it") + (full ? ", dressed with its beats' particles and sounds" : "") + "); at the wolf called flat the same moment is one flat picture ("
                + flat + "). " + rounds + " times, four seconds apart. Which of the two stands in the world, and what does the frost on the ground leave behind?");
        r.until = 1500L + 4000L * (rounds - 1) + def.ms() + 700;
        return null;
    }

    // ---- 17. a flat effect as a prop (it glows, it has a back and a front) beside the same as particles

    /**
     * /rpg check 17 [slash | bite] [a creature] [special] [packet | dark | a lamp]. The two wolves of check 16. At the
     * near one ("new") a flat effect plays as a prop: its drawings on quads in a model of ours, fullbright, a flash
     * behind the wolf and blocks that fly. At the far one ("old") the same drawings play as the trial flipbook, a
     * particle. The ice impact, or with slash the claw swipe. Ten times, three seconds apart.
     *
     * <p>A hit in a fight has no lamp since Dec 5 (Angel: "no lamp"). One is still tried without a new build as one
     * word, its steps joined by "_", each ms.rgb.radius or ms.off; the two the hits had:
     * /rpg check 17 0.39f.3_83.28c.3_183.146.2_300.023.2_417.off and /rpg check 17 slash 0.f83.3_133.c52.3_267.831.2_400.410.2_533.off
     *
     * <p>With a creature's name (bear, archer, warrior, zombie, ghoul, brute, owl ...) the two are of that kind, and
     * the prop is fitted to the near one as a fight fits it (Stage.hit: one size, the copy of the prop that hangs
     * nearest its chest, stood clear of its near side; with the word special, the size a mini-boss or a boss gets);
     * the log names the copy, the scale and the height. The numbers it is fitted by are stage.json's "hit":
     * /rpg stage set hit.chest 0.7 changes one until the server stops.
     *
     * <p>bite: what a wolf's Bite lands as since Angel took it (Dec 5: "either claws or a bite would be better", and
     * of the trial beside the claws: "its good").
     */
    /**
     * The four hits of Dec 6 (step 2 of the order of Dec 5: the hits that landed as one of the game's particle
     * systems): the word a check takes, the prop, the element a whole hit takes its colour and sound from, what it
     * is called, and the game's system a fight played for that hit until 0.1.26, which a check plays at the far
     * creature. Trials in 0.1.26 (Rpg_Trial_ in place of Rpg_Prop_); in the fight since 0.1.27, after Angel's
     * "alright next" (look.json effects.land.fire and lands).
     */
    static final String[][] DRAWN = {{"fire", "Rpg_Prop_Fire_Burst", "fire", "a fire burst", "Impact_Fire"},
            {"blade", "Rpg_Prop_Blade_Slash", "plain", "a blade's slash", "Impact_Mace_Basic"},
            {"arrow", "Rpg_Prop_Arrow_Hit", "plain", "an arrow's hit", "Impact_Mace_Basic"},
            {"arcane", "Rpg_Prop_Arcane_Hit", "arcane", "an arcane hit", "Magic_Hit"},
            // Dec 21, the art pass's landings: the element a fight lands them with, and what it played until 0.5.7
            {"blunt", "Rpg_Prop_Blunt_Blow", "plain", "a blunt blow", "Impact_Mace_Basic"},
            {"earth", "Rpg_Prop_Earth_Hit", "earth", "an earth bolt's hit", "Impact_Battleaxe_Bash"},
            {"storm", "Rpg_Prop_Storm_Hit", "wind", "the storm's hit", "Ability_Windstrikes"},
            {"light", "Rpg_Prop_Light_Hit", "light", "a blow of light", "Effect_Heal"},
            {"crit", "Rpg_Prop_Crit", "plain", "a critical's star", "Impact_Critical"},
            {"kill", "Rpg_Prop_Kill", "plain", "the blow that ends a life", "Effect_Death"},
            {"swish", "Rpg_Prop_Swish", "plain", "a miss", null},
            {"guard", "Rpg_Prop_Guard", "plain", "a guard", "Void_Shield"}};

    /** The hit of DRAWN a check's words name (the words with a space at each end), or null. */
    private static String[] trial(String words) {
        for (String[] t : DRAWN) if (words.contains(" " + t[0] + " ")) return t;
        return null;
    }

    private static String seventeen(Run r, String arg, String more) {
        String words = ((arg == null ? "" : arg) + " " + (more == null ? "" : more)).toLowerCase(java.util.Locale.ROOT);
        boolean bite = words.contains("bite");
        boolean slash = !bite && (words.contains("slash") || words.contains("claw"));
        boolean atSpawn = !words.contains("packet"), special = words.contains("special");
        // one of the four hits of Dec 6 (DRAWN): at the far one plays the game's system a fight used for it before
        String[] trial = trial(" " + words + " ");
        Prop.Def own = Prop.def(trial != null ? trial[1] : bite ? "Rpg_Prop_Bite" : slash ? "Rpg_Prop_Claw_Swipe" : "Rpg_Prop_Ice_Impact");
        // what plays at the far one: the same drawings as particles, or what a fight played for that hit before
        String old = trial != null ? trial[4] : bite ? "Rpg_Trial_Bite" : slash ? "Rpg_Trial_Claw" : "Rpg_Trial_FrostBurst";
        if (own == null) return "props.json has no such prop.";
        List<Prop.Lamp> tried = null;
        for (String w : words.trim().split("\\s+")) if (tried == null) tried = Prop.lamp(w);
        if (tried == null && words.matches(".*\\d\\..*")) {
            return "A lamp is one word, its steps joined by _, each ms.rgb.radius or ms.off, later and later: 0.39f.3_83.28c.3_417.off";
        }
        if (com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset.getAssetMap().getAsset(own.id()) == null) {
            return "The pack's model " + own.id() + " is not loaded (the server log says why).";
        }
        Arena a = r.arena;
        Look look = RpgPlugin.get().look();
        // whom it lands on: a wolf, or the kind whose name's last word is among the words (bear, archer, warrior ...)
        String kind = "Wolf";
        for (String name : look.unitNames()) {
            String last = name.substring(name.lastIndexOf(' ') + 1).toLowerCase(java.util.Locale.ROOT);
            if ((" " + words + " ").contains(" " + last + " ")) kind = name;
        }
        Look.UnitLook target = look.unit(kind);
        if (target == null || target.role() == null) return "clips.json has no creature for " + kind + ".";
        Vector3d near = front(r, 5, 0), far = front(r, 11, 0);
        Ref<EntityStore> hit = spawn(r, target.role(), near, a.enemyYaw, "new");
        Ref<EntityStore> other = hit == null ? null : spawn(r, target.role(), far, a.enemyYaw, "old");
        if (hit == null || other == null) {
            return "Could not bring in the two of " + target.role() + ".";
        }
        Vector3d mid = new Vector3d(near).add(far).mul(0.5).add(0, 0.9, 0);
        // from above, as a fight's eye looks (since Dec 21; until then this check looked nearly level)
        Vector3d eye = new Vector3d(mid).add(a.rx * 8.2, 8.2 * look.hit().slope(), a.rz * 8.2);
        // fitted as a fight fits it: to the creature's box at the scale the game gave it, and for the eye that sees it
        // (this check's stands three blocks along the lane from each of the two: 20 degrees off)
        Stage.Size box = target.box().scaled(Lineup.scale(r.store(), hit));
        Prop.Def def = tried != null ? own.withLamp(tried) : words.contains("dark") ? own.withLamp(List.of()) : own;
        Prop.Placed fit = Prop.place(def, a, near, box, true, special, eye, look.hit());
        Vector3d floor = fit.floor();
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) look.fov());
        cam.shot(eye, mid, 1f);
        r.eye = eye;
        float yaw = fit.yaw();
        List<Prop.Standing> standing = new ArrayList<>();
        int rounds = 10;
        double up = floor.y - near.y + def.chest() * fit.scale();
        log(17, "%s at a %s%s: scale %.2f, its middle %.2f up, stood %.2f blocks from its feet, turned %.0f degrees from square to the lane", def.id(), kind,
                special ? " (as a special enemy)" : "", fit.scale(), up,
                Math.hypot(floor.x - near.x, floor.z - near.z), Math.toDegrees(Math.atan2(Math.sin(yaw - Prop.yaw(a)), Math.cos(yaw - Prop.yaw(a)))));
        for (int i = 0; i < rounds; i++) {
            int round = i + 1;
            r.after(1500L + 3000L * i, () -> {
                long now = System.currentTimeMillis();
                Prop.Standing p = Prop.stand(r.store(), def, floor, yaw, fit.scale(), atSpawn, now);
                if (p == null) {
                    log(17, "%d: the prop %s could NOT be stood", round, def.id());
                    return;
                }
                r.spawned.add(p.ref);
                p.beats = beat -> {
                    if (!beat.equals("erupt")) return;
                    if (old != null) particle(r, old, new Vector3d(far).add(0, 0.9, 0));
                    log(17, "%d: the prop %s (its clip %s; lamp %s) at the near one and %s at the far one, %d ms after the stand", round, def.id(),
                            atSpawn ? "on it when it was added" : "sent", def.lamp().isEmpty() ? "none" : def.lamp(),
                            old != null ? "the particle system " + old : "nothing", System.currentTimeMillis() - now);
                };
                standing.add(p);
            });
        }
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            standing.removeIf(p -> !p.run(now));
        };
        String it = kind.equals("Wolf") ? "wolf" : "one";
        String fitted = String.format("on a %s it is %s: scale %.2f, its middle %.2f up", kind, def.id(), fit.scale(), up);
        if (trial != null) {
            ask(r, "at the " + it + " called new " + trial[3] + " as a model of ours (" + fitted + "); at the " + it + " called old "
                    + (old == null ? "nothing: a fight had no picture for it" : "what a fight played for it before (the game's " + old + ")") + ". " + rounds + " times, three seconds apart. Does the new one read as "
                    + trial[3] + ", and is it the better of the two?");
        } else {
            ask(r, "at the " + it + " called new the " + (bite ? "bite" : slash ? "claw swipe" : "ice impact") + " plays as a model of ours (its drawings on quads, "
                    + (def.lamp().isEmpty() ? "no lamp" : "a lamp that flares and dies" + (tried != null ? " (the one you gave)" : "")) + ", a flash "
                    + "behind it, blocks that fly; " + fitted + "); at the " + it + " called old the same drawings play as particles (" + old + "). " + rounds
                    + " times, three seconds apart. Does it sit on the creature as a hit should, at its size and at its height?");
        }
        r.until = 1500L + 3000L * (rounds - 1) + def.ms() + 700;
        return null;
    }

    // ---- 18. how a hit feels: the flash, the four weights, and a shake on a glide (P3.3)

    /**
     * /rpg check 18 [flash | weights | glide | stop | hero] [slash | bite | ice | fire | blade | arrow | arcane] [a creature]
     * (the last four are the hits of Dec 6: DRAWN). One creature under a
     * battle camera, what is tried named over it. stop and hero are trials of their own: {@link #stops}, {@link #hero}.
     *
     * <p>The flash, six ways, twice over. Until 0.1.21 a hit laid one flat colour over the whole model for 0.27 s
     * (rule 2 of the P3 tab: a quarter second of flat colour hides the model). The trials of Dec 5 (0.1.21, 0.1.22)
     * showed what a ModelVFX of the pack's can do as the flash: a wash that comes in through noise breaks up in
     * speckles and a band reads as lightning; the whole model white at once is the flash of a fight now. Here: the
     * colour alone as it was; the fight's flash with the colour; two trials that lay white over the model at seven
     * tenths and at a half, so that its own shading shows through, each with the colour; then the fight's flash and
     * the seven-tenths one alone, which is a plain blow.
     *
     * <p>The four weights, each a whole hit as a fight plays it (the stage's own numbers: actions.json weights; the
     * world's own sounds and prop: look.json), twice over: light, heavy, critical and a kill (the creature falls and
     * stands again here). Each has the hit's picture, the flash, the camera's throw and swing, the hit's sound with
     * the weight's layers under it, then the creature's answer: its hurt clip and voice and its shove.
     *
     * <p>glide: the camera sets off on a glide along the lane, and a fifth of a second later a heavy hit's shake, then
     * a kill's, comes while it is still on its way: as a bolt's hit does in a fight. Until 0.1.22 the shake snapped
     * the rest of the glide in one frame; it should ride on it.
     *
     * <p>What the trials showed of the shake is in the tech notes: the game's own camera shakes, sent by packet at
     * any strength, do not move a server camera's picture, and a throw of one tick is cancelled by the next.
     */
    private static String eighteen(Run r, String arg, String more) {
        String words = " " + ((arg == null ? "" : arg) + " " + (more == null ? "" : more)).toLowerCase(java.util.Locale.ROOT) + " ";
        if (words.contains(" stop ")) return stops(r, words);
        if (words.contains(" hero ")) return hero(r, words);
        boolean glide = words.contains(" glide ");
        boolean flashes = !glide && !words.contains(" weights "), weights = !glide && !words.contains(" flash ");
        boolean bite = words.contains(" bite "), ice = !bite && words.contains(" ice ");
        Arena a = r.arena;
        Look look = RpgPlugin.get().look();
        dev.fragment.rpg.stage.Actions actions = dev.fragment.rpg.stage.Actions.defaults();
        String kind = "Wolf";
        for (String name : look.unitNames()) {
            String last = name.substring(name.lastIndexOf(' ') + 1).toLowerCase(java.util.Locale.ROOT);
            if (words.contains(" " + last + " ")) kind = name;
        }
        Look.UnitLook target = look.unit(kind);
        if (target == null || target.role() == null) return "clips.json has no creature for " + kind + ".";
        String flash = look.flash();
        if (flash == null) return "look.json names no flash.";
        String[] trial = trial(words);
        Prop.Def own = Prop.def(trial != null ? trial[1] : bite ? "Rpg_Prop_Bite" : ice ? "Rpg_Prop_Ice_Impact" : "Rpg_Prop_Claw_Swipe");
        if (own == null) return "props.json has no such prop.";
        String element = trial != null ? trial[2] : ice ? "ice" : "plain";
        Vector3d feet = front(r, 6, 0);
        Ref<EntityStore> unit = spawn(r, target.role(), feet, a.enemyYaw, "check 18");
        if (unit == null) return "Could not bring in a " + target.role() + ".";
        Stage.Size box = target.box().scaled(Lineup.scale(r.store(), unit));
        Vector3d mid = new Vector3d(feet).add(0, Math.min(1.2, box.tall() * 0.55), 0);
        Vector3d eye = new Vector3d(mid).add(a.rx * 7.5, 1.2, a.rz * 7.5);
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) look.fov());
        cam.shot(eye, mid, 1f);
        r.eye = eye;
        Prop.Def copy = own.withLamp(List.of());
        Prop.Placed fit = Prop.place(copy, a, feet, box, true, false, eye, look.hit());
        List<Prop.Standing> standing = new ArrayList<>();
        // a shove: the creature out along the lane and back, as MoveCue's knock-back {from the start, ms, how far}
        long[] shoveAt = {-1};
        double[] shove = {0};
        int shoveMs = Math.max(actions.knockback, 300);
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            cam.tick(now);
            standing.removeIf(p -> !p.run(now));
            if (shoveAt[0] >= 0 && unit.isValid()) {
                double p = Math.max(0, Math.min(1, (now - shoveAt[0]) / (double) shoveMs));
                double w = p >= 1 ? 0 : Math.sin(Math.PI * p) * shove[0];
                TransformComponent tc = r.store().getComponent(unit, TransformComponent.getComponentType());
                if (tc != null) tc.setPosition(new Vector3d(feet).add(a.fx * w, 0, a.fz * w));
                if (p >= 1) shoveAt[0] = -1;
            }
        };
        double scale = look.camera().get("jolt").getAsDouble() * look.angleScale();
        float flashS = actions.flash / 1000f, tintS = actions.tint / 1000f;
        long t = 1500;
        if (glide) {
            float speed = look.camera().get("glide").getAsFloat();
            Vector3d along = new Vector3d(a.fx, 0, a.fz).mul(3.0);
            Vector3d eyeB = new Vector3d(eye).add(along), midB = new Vector3d(mid).add(new Vector3d(along).mul(0.4));
            dev.fragment.rpg.stage.Actions.Weight[] ws = {actions.heavy, actions.kill, actions.heavy, actions.kill};
            for (int i = 0; i < ws.length; i++) {
                dev.fragment.rpg.stage.Actions.Weight w = ws[i];
                boolean out = i % 2 == 0;
                String label = "a glide, and " + (w == actions.kill ? "a kill's" : "a heavy hit's") + " shake a fifth of a second into it";
                r.after(t, () -> {
                    label(r, unit, label);
                    cam.shot(out ? eyeB : eye, out ? midB : mid, speed);
                });
                r.after(t + 200, () -> {
                    cam.shake(w.jolt(), scale, BattleCamera.beats(w.shake()));
                    TintCue.effect(r.store(), unit, flash, flashS);
                    log(18, "%s: thrown %.1f for %d ms, the glide at speed %.2f", label, w.jolt(), w.shake(), speed);
                });
                t += 2600;
            }
            ask(r, "the camera glides along the lane and back, four times, and a shake comes a fifth of a second into each glide. "
                    + "Does the picture jump sideways when the shake comes, or does it only dip and swing while it glides on?");
            r.until = t + 800;
            return null;
        }
        if (flashes) {
            String hot70 = "FragmentRPG_Trial_Flash_Hot70";
            // Dec 21: the length is what is tried, 33 and 50 ms beside the 100 a hit had until then (actions.json flash has the pick)
            String[] ways = {"white for 33 ms, with the colour", "white for 50 ms, with the colour", "white for 100 ms, with the colour",
                    "white for 50 ms alone (a plain blow)", "white for 100 ms alone", "white at seven tenths for 50 ms, with the colour"};
            String[] fx = {flash, flash, flash, flash, flash, hot70};
            float[] lasts = {0.033f, 0.05f, 0.1f, 0.05f, 0.1f, 0.05f};
            boolean[] coloured = {true, true, true, false, false, true};
            for (int round = 0; round < 2; round++) {
                for (int i = 0; i < ways.length; i++) {
                    int way = i;
                    String label = ways[i];
                    r.after(t, () -> {
                        label(r, unit, label);
                        boolean ok = fx[way] == null || TintCue.effect(r.store(), unit, fx[way], lasts[way]);
                        if (coloured[way]) ok &= TintCue.tint(r.store(), unit, "ice", tintS);
                        log(18, "flash, %s: %s", label, ok ? "added" : "NOT added");
                    });
                    t += 1500;
                }
            }
            t += 600;
        }
        if (weights) {
            dev.fragment.rpg.stage.Actions.Weight[] ws = {actions.light, actions.heavy, actions.crit, actions.kill};
            String[] names = {"a light hit", "a heavy hit", "a critical", "a kill"};
            Hit18 hit = new Hit18(look, actions, kind, target, own, element, flash, null);
            Look.Clip hurt = target.clips().get("hurt"), down = target.clips().get("down"), hard = target.clips().getOrDefault("hurt-heavy", hurt);
            String hurtVoice = target.sounds().get("hurt"), downVoice = target.sounds().get("down");
            for (int round = 0; round < 2; round++) {
                for (int i = 0; i < ws.length; i++) {
                    dev.fragment.rpg.stage.Actions.Weight w = ws[i];
                    String label = names[i];
                    boolean kill = w == actions.kill;
                    int answer = actions.answer(100, w, Integer.MAX_VALUE);
                    r.after(t, () -> {
                        label(r, unit, label);
                        boolean ok = strike(r, hit, unit, copy, fit, cam, w, standing);
                        log(18, "%s: the camera thrown %.1f for %d ms, the answer %d ms after the hit, a shove of %.2f blocks; the flash and the picture %s %s",
                                label, w.jolt(), w.shake(), answer, look.num("knockback", 0.55) * w.shove(), copy.id(), ok ? "added" : "NOT both added");
                    });
                    r.after(t + answer, () -> {
                        Look.Clip clip = kill && down != null ? down : w == actions.crit ? hard : hurt;
                        if (clip != null) ClipCue.play(r.store(), unit, clip);
                        String voice = kill && downVoice != null ? downVoice : hurtVoice;
                        if (voice != null) SoundCue.sound(r.player, voice, 1f, 1f);
                        if (!kill) {
                            shove[0] = look.num("knockback", 0.55) * w.shove();
                            shoveAt[0] = System.currentTimeMillis();
                        }
                    });
                    t += 2300;
                }
            }
        }
        ask(r, "one " + kind + ", what is tried named over it" + (trial != null ? " (the hit's picture is " + trial[3] + ")" : "") + ". "
                + (flashes ? "The flash, six ways, twice over: which shows it struck and still shows the creature? " : "")
                + (weights ? "Then a whole hit in four weights, twice over (light, heavy, critical, a kill): can you tell them apart with your eyes, and with your ears?" : ""));
        r.until = t + 800;
        return null;
    }

    /** What a trial of check 18 hits and with what, read from the check's words. why: the reason it cannot, or null. */
    private record Hit18(Look look, dev.fragment.rpg.stage.Actions actions, String kind, Look.UnitLook target, Prop.Def own, String element, String flash, String why) {
        static Hit18 of(String words) {
            Look look = RpgPlugin.get().look();
            boolean bite = words.contains(" bite "), ice = !bite && words.contains(" ice ");
            String kind = "Wolf";
            for (String name : look.unitNames()) {
                String last = name.substring(name.lastIndexOf(' ') + 1).toLowerCase(java.util.Locale.ROOT);
                if (words.contains(" " + last + " ")) kind = name;
            }
            Look.UnitLook target = look.unit(kind);
            String why = target == null || target.role() == null ? "clips.json has no creature for " + kind + "." : null;
            String flash = look.flash();
            if (why == null && flash == null) why = "look.json names no flash.";
            String[] trial = trial(words);
            Prop.Def own = Prop.def(trial != null ? trial[1] : bite ? "Rpg_Prop_Bite" : ice ? "Rpg_Prop_Ice_Impact" : "Rpg_Prop_Claw_Swipe");
            if (why == null && own == null) why = "props.json has no such prop.";
            return new Hit18(look, dev.fragment.rpg.stage.Actions.defaults(), kind, target, own, trial != null ? trial[2] : ice ? "ice" : "plain", flash, why);
        }
    }

    /**
     * A whole hit as a fight plays it, short of the unit's answer: its picture, the flash and the element's colour,
     * the camera's throw (cam null: the picture holds still), the hit's sound and the weight's layers under it.
     * False if the picture or the flash could not be added.
     */
    private static boolean strike(Run r, Hit18 h, Ref<EntityStore> unit, Prop.Def copy, Prop.Placed fit, BattleCamera cam,
                                  dev.fragment.rpg.stage.Actions.Weight w, List<Prop.Standing> standing) {
        long now = System.currentTimeMillis();
        Look look = h.look();
        Prop.Standing p = Prop.stand(r.store(), copy, fit.floor(), fit.yaw(), fit.scale(), true, now);
        if (p != null) {
            r.spawned.add(p.ref);
            standing.add(p);
        }
        boolean ok = TintCue.effect(r.store(), unit, h.flash(), h.actions().flash / 1000f);
        if (!look.bare(h.element())) TintCue.tint(r.store(), unit, h.element(), h.actions().tint / 1000f);
        if (cam != null) cam.shake(w.jolt(), look.camera().get("jolt").getAsDouble() * look.angleScale(), BattleCamera.beats(w.shake()));
        String base = look.landSound(h.own().id()) != null ? look.landSound(h.own().id()) : look.sound("hit", h.element());
        if (base != null) SoundCue.sound(r.player, base, look.ours() ? look.book().role(base, "hit", 1f).volume() : look.volume("hit"), 1f);
        if (w != h.actions().light) layer(r, look, "hit-heavy");
        if (w == h.actions().crit) layer(r, look, "hit-crit");
        if (w == h.actions().kill) layer(r, look, "hit-kill");
        return ok && p != null;
    }

    /** How long after an attack clip starts its hit lands in these trials: an enemy's run to its target in a fight. */
    private static final int STRIKE_LEAD = 500;

    /** One way of stopping time on a hit: so long after it, at this speed for so long, then at another for so long. */
    private record Stop(String label, boolean kill, int after, float speed, int hold, float then, int thenMs) { }

    /**
     * /rpg check 18 stop [world] [still] [slash | bite | ice] [a creature]: a hit stop, tried (P3.3, step 1's tail).
     * Two of the creature stand nose to nose. One strikes, and half a second into its clip the hit lands on the other
     * as a fight plays a heavy hit; then time is slowed for the player, seven ways, twice over: not at all; stopped
     * for 66 ms, for 133 ms and for 200 ms a tick after the hit; stopped for 133 ms a tenth of a second after it (as
     * the flash ends); a quarter speed for 400 ms; and a kill stopped for 133 ms that then runs at a quarter speed for
     * 266 ms.
     *
     * <p>Time is slowed for the one player (Tempo.client: the packet alone, the server's world runs on); with the
     * word world it is the game's own way, server and all (Tempo.world). still: no camera throw, so that a recording
     * shows nothing moving but the units, and a stop can be measured frame by frame.
     *
     * <p>What to look at: do both creatures hold still for the stop, and the hit's picture with them; does the camera
     * still throw; does the creature answer (its hurt clip, its shove) when time runs again, or was that lost; and is
     * anything left wrong after it (a clip out of step, a picture that hangs).
     */
    private static String stops(Run r, String words) {
        boolean world = words.contains(" world "), still = words.contains(" still ");
        Hit18 h = Hit18.of(words);
        if (h.why() != null) return h.why();
        Arena a = r.arena;
        Look look = h.look();
        dev.fragment.rpg.stage.Actions actions = h.actions();
        Look.UnitLook target = h.target();
        Vector3d feet = front(r, 7, 0);
        Ref<EntityStore> unit = spawn(r, target.role(), feet, a.enemyYaw, "check 18");
        if (unit == null) return "Could not bring in a " + target.role() + ".";
        Stage.Size box = target.box().scaled(Lineup.scale(r.store(), unit));
        double gap = Math.min(4.5, 2 * box.nose() + 0.35);
        Vector3d from = front(r, 7 - gap, 0);
        Ref<EntityStore> striker = spawn(r, target.role(), from, a.partyYaw, null);
        if (striker == null) return "Could not bring in a second " + target.role() + ".";
        Vector3d mid = new Vector3d(feet).add(from).mul(0.5).add(0, Math.min(1.2, box.tall() * 0.55), 0);
        double away = 7.5 + gap * 0.6;
        Vector3d eye = new Vector3d(mid).add(a.rx * away, 1.2, a.rz * away);
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) look.fov());
        cam.shot(eye, mid, 1f);
        r.eye = eye;
        Prop.Def copy = h.own().withLamp(List.of());
        Prop.Placed fit = Prop.place(copy, a, feet, box, true, false, eye, look.hit());
        List<Prop.Standing> standing = new ArrayList<>();
        long[] shoveAt = {-1};
        double[] shove = {0};
        int shoveMs = Math.max(actions.knockback, 300);
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            cam.tick(now);
            standing.removeIf(p -> !p.run(now));
            if (shoveAt[0] >= 0 && unit.isValid()) {
                double p = Math.max(0, Math.min(1, (now - shoveAt[0]) / (double) shoveMs));
                double w = p >= 1 ? 0 : Math.sin(Math.PI * p) * shove[0];
                TransformComponent tc = r.store().getComponent(unit, TransformComponent.getComponentType());
                if (tc != null) tc.setPosition(new Vector3d(feet).add(a.fx * w, 0, a.fz * w));
                if (p >= 1) shoveAt[0] = -1;
            }
        };
        float stopped = Tempo.STOPPED;
        Stop[] ways = {
                new Stop("no stop: a heavy hit as a fight plays it today", false, 0, 1f, 0, 1f, 0),
                new Stop("stopped for 66 ms, a tick after the hit", false, 33, stopped, 66, 1f, 0),
                new Stop("stopped for 133 ms, a tick after the hit", false, 33, stopped, 133, 1f, 0),
                new Stop("stopped for 133 ms, a tenth of a second after the hit", false, 100, stopped, 133, 1f, 0),
                new Stop("stopped for 200 ms, a tick after the hit", false, 33, stopped, 200, 1f, 0),
                new Stop("a quarter speed for 400 ms", false, 33, 0.25f, 400, 1f, 0),
                new Stop("a kill: stopped for 133 ms, then a quarter speed for 266 ms", true, 33, stopped, 133, 0.25f, 266),
        };
        Look.Clip attack = target.clips().get("attack"), hurt = target.clips().get("hurt"), down = target.clips().get("down");
        String hurtVoice = target.sounds().get("hurt"), downVoice = target.sounds().get("down");
        long[] hitAt = {0};
        long t = 1500;
        for (int round = 0; round < 2; round++) {
            for (Stop way : ways) {
                dev.fragment.rpg.stage.Actions.Weight w = way.kill() ? actions.kill : actions.heavy;
                int answer = actions.answer(100, w, Integer.MAX_VALUE);
                long hit = t + STRIKE_LEAD;
                r.after(t, () -> {
                    label(r, unit, way.label());
                    if (attack != null) ClipCue.play(r.store(), striker, attack);
                });
                r.after(hit, () -> {
                    hitAt[0] = System.currentTimeMillis();
                    boolean ok = strike(r, h, unit, copy, fit, still ? null : cam, w, standing);
                    log(18, "stop, %s: the hit%s", way.label(), ok ? "" : " (its flash or its picture NOT added)");
                });
                if (way.hold() > 0) {
                    r.after(hit + way.after(), () -> tempo(r, way.speed(), world, hitAt[0]));
                    r.after(hit + way.after() + way.hold(), () -> tempo(r, way.thenMs() > 0 ? way.then() : 1f, world, hitAt[0]));
                    if (way.thenMs() > 0) r.after(hit + way.after() + way.hold() + way.thenMs(), () -> tempo(r, 1f, world, hitAt[0]));
                }
                r.after(hit + answer, () -> {
                    Look.Clip clip = way.kill() && down != null ? down : hurt;
                    if (clip != null) ClipCue.play(r.store(), unit, clip);
                    String voice = way.kill() && downVoice != null ? downVoice : hurtVoice;
                    if (voice != null) SoundCue.sound(r.player, voice, 1f, 1f);
                    if (!way.kill()) {
                        shove[0] = look.num("knockback", 0.55) * w.shove();
                        shoveAt[0] = System.currentTimeMillis();
                    }
                });
                t += 3200;
            }
        }
        ask(r, "two of the " + h.kind() + ", one strikes the other, and time is slowed on the hit " + (world ? "for the whole world" : "for you alone")
                + ", seven ways, twice over; what is tried is named over the one that is hit" + (still ? " (the camera holds still)" : "")
                + ". Do both hold still for the stop, and the hit's picture with them? Does the struck one still answer when time runs again?");
        r.until = t + 800;
        return null;
    }

    /** Sets how fast time runs for this run's player (or the world), and says in the log when, counted from the hit. */
    private static void tempo(Run r, float speed, boolean world, long hitAt) {
        r.slowed = true;
        r.slowedWorld |= world;
        boolean ok = world ? Tempo.world(r.store(), speed) : Tempo.client(r.player, speed);
        log(18, "time at %.2f %s, %d ms after the hit%s", Tempo.clamp(speed), world ? "for the world" : "for the player", System.currentTimeMillis() - hitAt, ok ? "" : " (NOT set)");
    }

    /** One way the hero's body answers a hit: 0 the clip alone, 1 moved a step a tick, 2 pushed (a velocity) out and home. */
    private record Shove(String label, int way, double far, double speed, double hop) { }

    /**
     * /rpg check 18 hero [slash | bite | ice] [a creature]: the hero's body answering a hit (P3.3, step 1's tail). In a
     * fight an NPC that is hit is shoved along the lane and comes back (MoveCue), and the hero, the player's own
     * character, is not: the server does not move a player as it moves an NPC. A creature stands before you and
     * strikes; its hit lands on you as a fight plays a heavy hit, and your character answers six ways, twice over:
     * its hurt clip alone (today); moved out and back a step a tick, a light hit's distance and a critical's (a
     * Teleport every tick, 0.7.7: the client takes each at once); and pushed back and home again by a velocity, at 3
     * and at 6 blocks a second and at 4 with a hop (a KnockbackComponent, as the game shoves a player: the client's own
     * physics moves the body, and the log says how far the server then saw it go).
     *
     * <p>The run puts you back where you stood when it ends, however it ends.
     */
    private static String hero(Run r, String words) {
        Hit18 h = Hit18.of(words);
        if (h.why() != null) return h.why();
        Arena a = r.arena;
        Look look = h.look();
        dev.fragment.rpg.stage.Actions actions = h.actions();
        Store<EntityStore> store = r.store();
        Ref<EntityStore> me = r.player.getReference();
        if (me == null || !me.isValid()) return "Could not find you as a player.";
        TransformComponent mine = store.getComponent(me, TransformComponent.getComponentType());
        if (mine == null) return "Could not find where you stand.";
        Vector3d home = new Vector3d(mine.getPosition());
        Stage.Size hero = look.player.box();
        Ref<EntityStore> striker = spawn(r, h.target().role(), front(r, 4, 0), a.enemyYaw, "check 18");
        if (striker == null) return "Could not bring in a " + h.target().role() + ".";
        Stage.Size box = h.target().box().scaled(Lineup.scale(store, striker));
        double gap = Math.min(4.5, box.nose() + hero.nose() + 0.35);
        Vector3d feet = front(r, gap, 0);
        TransformComponent its = store.getComponent(striker, TransformComponent.getComponentType());
        if (its != null) its.setPosition(new Vector3d(feet));
        Vector3d mid = new Vector3d(home).add(a.fx * gap * 0.4, 1.0, a.fz * gap * 0.4);
        double away = 7.0 + gap * 0.4;
        Vector3d eye = new Vector3d(mid).add(a.rx * away, 1.2, a.rz * away);
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) look.fov());
        cam.shot(eye, mid, 1f);
        r.eye = eye;
        r.home = home;
        Prop.Def copy = h.own().from(true).withLamp(List.of());        // struck by an enemy: from the picture's right
        Prop.Placed fit = Prop.place(copy, a, home, hero, false, false, eye, look.hit());
        List<Prop.Standing> standing = new ArrayList<>();
        double full = look.num("knockback", 0.55);
        Shove[] ways = {
                new Shove("today: the hurt clip alone, the body stays", 0, 0, 0, 0),
                new Shove(String.format("moved %.2f blocks out and back, a step a tick (a light hit's shove)", full * actions.light.shove()), 1, full * actions.light.shove(), 0, 0),
                new Shove(String.format("moved %.2f blocks out and back, a step a tick (a critical's shove)", full * actions.crit.shove()), 1, full * actions.crit.shove(), 0, 0),
                new Shove("pushed back at 3 blocks a second, then pushed home", 2, 0, 3, 0),
                new Shove("pushed back at 6 blocks a second, then pushed home", 2, 0, 6, 0),
                new Shove("pushed back at 4 blocks a second with a hop of 3, then pushed home", 2, 0, 4, 3),
        };
        int shoveMs = Math.max(actions.knockback, 300);
        long[] shoveAt = {-1};
        Shove[] now1 = {null};
        boolean[] back = {false};
        double[] far = {0};
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            cam.tick(now);
            standing.removeIf(p -> !p.run(now));
            if (!me.isValid()) return;
            TransformComponent tc = store.getComponent(me, TransformComponent.getComponentType());
            if (tc == null) return;
            // how far behind its place the server has the body: the party is shoved against the lane's way
            double off = -((tc.getPosition().x - home.x) * a.fx + (tc.getPosition().z - home.z) * a.fz);
            far[0] = Math.max(far[0], Math.abs(off));
            Shove s = now1[0];
            if (shoveAt[0] < 0 || s == null) return;
            long gone = now - shoveAt[0];
            if (s.way() == 1) {
                double p = Math.max(0, Math.min(1, gone / (double) shoveMs));
                double w = p >= 1 ? 0 : Math.sin(Math.PI * p) * s.far();
                move(store, me, new Vector3d(home).sub(a.fx * w, 0, a.fz * w));
                if (p >= 1) {
                    shoveAt[0] = -1;
                    log(18, "hero, %s: the server set it %.2f blocks out at the furthest, %d teleports' worth over %d ms", s.label(), far[0], Math.max(1, shoveMs / (int) RpgPlugin.TICK_MS), shoveMs);
                }
            } else if (s.way() == 2) {
                if (!back[0] && gone >= shoveMs / 2) {
                    back[0] = true;
                    push(store, me, a.fx * s.speed(), 0, a.fz * s.speed());
                }
                if (gone >= shoveMs + 400) {
                    shoveAt[0] = -1;
                    log(18, "hero, %s: the server saw it %.2f blocks from its place at the furthest, and %.2f from it at the end%s", s.label(), far[0], Math.abs(off),
                            Math.abs(off) > 0.03 ? " (put back by a teleport)" : "");
                    if (Math.abs(off) > 0.03) move(store, me, home);
                }
            } else {
                shoveAt[0] = -1;
            }
        };
        Look.Clip attack = h.target().clips().get("attack"), hurt = look.player.clips().get("hurt");
        int answer = actions.answer(100, actions.heavy, Integer.MAX_VALUE);
        long t = 1500;
        for (int round = 0; round < 2; round++) {
            for (Shove way : ways) {
                long hit = t + STRIKE_LEAD;
                r.after(t, () -> {
                    label(r, striker, way.label());
                    if (attack != null) ClipCue.play(store, striker, attack);
                });
                r.after(hit, () -> {
                    boolean ok = strike(r, h, me, copy, fit, cam, actions.heavy, standing);
                    log(18, "hero, %s: the hit%s", way.label(), ok ? "" : " (its flash or its picture NOT added)");
                });
                r.after(hit + answer, () -> {
                    if (hurt != null) ClipCue.play(store, me, hurt);
                    far[0] = 0;
                    back[0] = false;
                    now1[0] = way;
                    shoveAt[0] = System.currentTimeMillis();
                    if (way.way() == 2) push(store, me, -a.fx * way.speed(), way.hop(), -a.fz * way.speed());
                });
                t += 3000;
            }
        }
        ask(r, "a " + h.kind() + " strikes you, and your character answers six ways, twice over; what is tried is named over the " + h.kind()
                + ". Which of them reads as a body that was hit: does a step a tick glide or stutter, and does a push carry you too far or not at all?");
        r.until = t + 800;
        return null;
    }

    /** Puts a player's own character at a point, turned as it is (Battle.place: a Teleport). */
    private static void move(Store<EntityStore> store, Ref<EntityStore> me, Vector3d to) {
        Battle.place(store, me, to);
    }

    /** A velocity on a player's own character, as the game shoves one: a KnockbackComponent that sets it once (0.7.7, the server's /knockback apply). */
    private static void push(Store<EntityStore> store, Ref<EntityStore> me, double vx, double vy, double vz) {
        try {
            com.hypixel.hytale.server.core.entity.knockback.KnockbackComponent k = store.ensureAndGetComponent(me, com.hypixel.hytale.server.core.entity.knockback.KnockbackComponent.getComponentType());
            k.setVelocity(new Vector3d(vx, vy, vz));
            k.setVelocityType(com.hypixel.hytale.protocol.ChangeVelocityType.Set);
            k.setVelocityConfig(null);
            k.setDuration(0);
            k.setTimer(0);
        } catch (RuntimeException e) {
            Quiet.once("pushing the player's character", e);
        }
    }

    /** One of the layers under a hit's sound, at its own volume. */
    private static void layer(Run r, Look look, String role) {
        SoundCue.role(r.player, look, role, null, 1f);
    }

    static void label(Run r, Ref<EntityStore> ref, String text) {
        if (ref.isValid()) r.store().ensureAndGetComponent(ref, Nameplate.getComponentType()).setText(text);
    }

    private static void particle(Run r, String system, Vector3d at) {
        try {
            com.hypixel.hytale.server.core.universe.world.ParticleUtil.spawnParticleEffect(system, at, 0f, 0f, 0f, 1f, 0f, r.store());
        } catch (RuntimeException e) {
            log(r.n, "the particle system %s could not be played: %s", system, e);
        }
    }

    private static void sound(Run r, String id) {
        try {
            int idx = com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent.getAssetMap().getIndex(id);
            if (idx == Integer.MIN_VALUE || idx == 0) {
                log(r.n, "no sound named %s", id);
                return;
            }
            com.hypixel.hytale.server.core.universe.world.SoundUtil.playSoundEvent2dToPlayer(r.player, idx, com.hypixel.hytale.protocol.SoundCategory.SFX, 1f, 1f);
        } catch (RuntimeException e) {
            log(r.n, "the sound %s could not be played: %s", id, e);
        }
    }

    // ---- 10. what the camera's baseFov measures (P3.1, step 1)

    /** The lenses check 10 tries in turn, 7 s each; 0 stands for none sent (the client's own). */
    private static final float[] LENSES = {0, 96, 58, 44};

    /**
     * Two markers 4 blocks apart stand 10 blocks in front of a camera at the height of your eyes, looking level along
     * the way you face. The camera is given no lens, then 96, 58 and 44 in turn. For each the log says how far apart
     * the two markers should stand, as a share of the picture's height if the number is the vertical angle and of its
     * width if the horizontal: a screenshot of each says which is true. /rpg check 10 <degrees> holds one lens instead.
     */
    private static String ten(Run r, Store<EntityStore> store, Ref<EntityStore> ref, String arg) {
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return "Could not find where you stand.";
        Vector3d feet = new Vector3d(tc.getPosition());
        Arena a = r.arena;
        // the camera stands a block in front of you, so that you are behind it and out of the picture
        Vector3d eye = new Vector3d(feet).add(a.fx, 1.6, a.fz);
        Vector3d at = new Vector3d(eye).add(a.fx * 10, 0, a.fz * 10);
        for (int side = -1; side <= 1; side += 2) {
            Vector3d p = new Vector3d(feet).add(a.fx * 11 + a.rx * 2 * side, 0, a.fz * 11 + a.rz * 2 * side);
            if (spawn(r, "Skeleton_Archer", p, a.enemyYaw, side < 0 ? "left" : "right") == null) return "Could not bring in a marker.";
        }
        BattleCamera cam = new BattleCamera(r.player);
        r.eye = eye;                                    // clear() gives the game's own camera back
        float[] lenses = LENSES;
        double one = RpgCommand.parse(arg == null ? "" : arg);
        if (one > 0) lenses = new float[]{(float) one};
        for (int i = 0; i < lenses.length; i++) {
            float lens = lenses[i];
            r.after(500L + 7000L * i, () -> {
                cam.lens(lens > 0 ? lens : null);
                cam.shot(eye, at, 1f);
                if (lens <= 0) {
                    ask(r, "no lens sent (your own field of view): the two markers stand 4 blocks apart, 10 blocks away");
                    return;
                }
                // at distance 1 the markers are 0.4 apart, and the picture is 2 tan(angle / 2) across along the angle's own
                // side: so one number serves both readings, as a share of the picture's height or of its width
                double share = 100 * 0.4 / (2 * Math.tan(Math.toRadians(lens / 2.0)));
                ask(r, String.format("lens %.0f: the markers stand %.1f%% of the picture's HEIGHT apart if the number is the vertical angle, "
                        + "%.1f%% of its WIDTH if the horizontal", lens, share, share));
            });
        }
        r.until = 500L + 7000L * lenses.length;
        return null;
    }

    // ---- 14. an hour of the day for you alone, held still (P3.1, step 6)

    /**
     * /rpg check 14 <hour> shows you alone that hour of the day, held still, as the game's own trigger volumes do it
     * (builtin.triggervolumes.effect.builtin.TimeEffect in its player-only mode, 0.7.7: an UpdateEditorTimeOverride of
     * WorldTimeResource.dayProgressToInstant(hour / HOURS_PER_DAY), paused). The world's clock is not touched.
     * /rpg check 14 off gives you the world's own time back (ClearEditorTimeOverride). It stays until then, so a fight
     * can be started under it to look at the hour's light.
     */
    private static String fourteen(Run r, Store<EntityStore> store, String arg) {
        if (arg == null) return "Say an hour (0 to 24), or off: /rpg check 14 17.5";
        boolean off = arg.equalsIgnoreCase("off");
        double hour = RpgCommand.parse(arg);
        if (!off && (hour < 0 || hour > 24)) return "An hour is 0 to 24, or off.";
        try {
            if (off) {
                Light.forget(r.player);
                ask(r, "the world's own time of day is back");
            } else {
                Light.ask(store, r.player, hour);
                ask(r, String.format("you alone see %.1f h, held still; /rpg check 14 off gives the world's time back", hour));
            }
        } catch (RuntimeException e) {
            return "The hour could not be set: " + e;
        }
        r.until = 500;
        return null;
    }

    // ---- /rpg stage: a formation stood without a fight (P3.1, step 3)

    /** The stage is run as a check of its own number, so it is ended, ticked and cleared as the checks are. */
    static final int STAGE = 15;
    /** The formation each player last asked to see, to stand it again when a number of the stage changes. */
    private static final Map<UUID, String[]> LAST_STAGE = new ConcurrentHashMap<>();
    private static final Map<String, String[]> STAGES = Map.of(
            "test", new String[]{"Mage+Bear", "Wolf+Skeleton_Archer+Trork_Warrior"},
            "solo", new String[]{"Mage+Bear+Wolf+Owl", "Wolf+Ghoul+Trork_Warrior+Skeleton_Archer"},
            "coop", new String[]{"Tank+Warrior+Mage+Healer", "Zombie+Ghoul+Trork_Warrior+Skeleton_Archer"},
            "boss", new String[]{"Mage+Bear+Wolf+Owl", "Trork_Chieftain+Trork_Warrior+Ghoul"},
            "wolves", new String[]{"Mage+Bear+Wolf+Wolf", "Wolf+Wolf+Wolf+Wolf"},
            "duel", new String[]{"Mage", "Wolf"});

    static String[] lastStage(UUID player) {
        return LAST_STAGE.get(player);
    }

    static String stages() {
        return String.join(", ", new java.util.TreeSet<>(STAGES.keySet()));
    }

    /**
     * Stands a fight's units at their seats under the fight's camera, without a fight: the party (the first hero named
     * is you; another hero is shown by a stand-in), then the enemies, names joined by + with _ for a space, or one of
     * the named formations. It says for each unit where it stands, how much of it shows and how tall it is in a
     * 1920 by 1080 picture (Stage.covered: the same maths the tests hold). It stays until /rpg stop.
     */
    private static String stage(Run r, Store<EntityStore> store, Ref<EntityStore> ref, String partySpec, String enemySpec) {
        Look look = RpgPlugin.get().look();
        if (partySpec == null) partySpec = "test";
        String[] preset = STAGES.get(partySpec.toLowerCase());
        if (preset != null) {
            partySpec = preset[0];
            enemySpec = preset[1];
        }
        if (enemySpec == null) return "Name the party and the enemies (Mage+Bear Wolf+Skeleton_Archer), or one of: " + stages() + ".";
        RulesData data = RulesData.defaults();
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return "Could not find where you stand.";
        Vector3d feet = new Vector3d(tc.getPosition());
        double yaw = r.arena.partyYaw;
        List<String> names = new ArrayList<>();
        List<Ref<EntityStore>> refs = new ArrayList<>();
        List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
        List<Double> threat = new ArrayList<>();
        // which way the two ranks stand (a trial: stage.json seats.ranks), and each unit's rank by the d20 rules
        Stage.Ranks ranks = look.ranks();
        dev.fragment.rpg.rules.RulesData d20 = dev.fragment.rpg.rules.RulesData.defaults();
        List<Boolean> mineBack = new ArrayList<>(), theirsBack = new ArrayList<>(), classes = new ArrayList<>();
        int hero = -1;
        Vector3d wait = new Vector3d(feet).add(r.arena.fx * 3, 0, r.arena.fz * 3);       // where a creature is spawned, to learn its size
        for (String raw : partySpec.split("[+,]")) {
            String name = raw.replace('_', ' ').trim();
            if (name.isEmpty()) continue;
            if (mine.size() == 4) return "A party is four at most.";
            UnitDef def;
            boolean isHero = true;
            Heroes.Person who = look.heroes.named(name);        // one of the band may be asked for by name
            if (who != null) name = who.cls();
            try {
                def = data.hero(name);
            } catch (IllegalArgumentException e) {
                isHero = false;
                try {
                    def = data.ally(name);
                } catch (IllegalArgumentException e2) {
                    return "The rules have no class and no ally named " + name + ".";
                }
            }
            Ref<EntityStore> npc = null;
            Stage.Size box = Look.PERSON;
            if (isHero && hero < 0 && who == null) {
                hero = mine.size();
            } else {
                Look.UnitLook l = isHero ? null : look.unit(name);
                if (!isHero && l == null) return "clips.json has no look for " + name + ".";
                if (isHero && who == null) who = look.heroes.pick(name, 0);
                who = look.heroes.in(who, look.heroes.step(1));
                npc = who == null ? null : spawn(r, who.look().role(), wait, (float) yaw, who.name());
                if (npc == null) npc = spawn(r, isHero ? look.standIn(name) : l.role(), wait, (float) yaw, name);
                if (npc == null) return "Could not bring in " + name + ".";
                box = (isHero ? Look.PERSON : l.box()).scaled(Lineup.scale(store, npc));
            }
            names.add(name);
            refs.add(npc);
            mine.add(box);
            mineBack.add(Ranked.back(d20, name, isHero ? Ranked.HERO : Ranked.ALLY));
            classes.add(isHero);
            threat.add(def.threat);
        }
        if (hero < 0) return "The party needs a hero for you to stand as (Mage, Warrior, Healer or Tank).";
        for (String raw : enemySpec.split("[+,]")) {
            String name = raw.replace('_', ' ').trim();
            if (name.isEmpty()) continue;
            if (theirs.size() == 5) return "Five enemies at most.";
            Look.UnitLook l = look.unit(name);
            if (l == null) return "clips.json has no look for " + name + ".";
            Ref<EntityStore> npc = spawn(r, l.role(), wait, (float) (yaw + Math.PI), name);
            if (npc == null) return "Could not bring in " + name + ".";
            names.add(name);
            refs.add(npc);
            theirs.add(l.box().scaled(Lineup.scale(store, npc)));
            theirsBack.add(Ranked.back(d20, name, Ranked.ENEMY));
        }
        if (theirs.isEmpty()) return "Name at least one enemy.";
        Lineup l = Lineup.lay(look, r.world, feet, yaw, mine, mineBack, threat, hero, theirs, theirsBack, ranks);
        List<Stage.Seat> seats = l.all();
        List<Stage.Seen> seen = Stage.covered(seats, l.shot, look.fov(), 1920, 1080, 4);
        StringBuilder floor = new StringBuilder();
        String way = ranks == Stage.Ranks.COLUMNS ? String.format("two columns (rows %.1f blocks apart on your side, %.1f on theirs)", l.partySpread, l.enemySpread)
                : ranks == Stage.Ranks.LINE ? "one line, two groups" : "the echelon";
        ask(r, String.format("the stage, %s: lens %.0f, eye %.1f along, %.1f out, %.1f up, %.2f times its nearest", way, look.fov(), l.shot.eye()[0], l.shot.eye()[1], l.shot.eye()[2], l.shot.back()));
        for (int i = 0; i < seats.size(); i++) {
            Stage.Seat s = seats.get(i);
            Vector3d at = l.arena.at(s.f(), s.r(), 0);
            if (refs.get(i) != null) {
                TransformComponent t = store.getComponent(refs.get(i), TransformComponent.getComponentType());
                if (t != null) t.setPosition(at);
            }
            String why = l.arena.floor(at);
            if (why != null) floor.append(' ').append(names.get(i)).append("'s seat ").append(why).append(';');
            Stage.Seen v = seen.get(i);
            boolean isBack = i < mine.size() ? mineBack.get(i) : theirsBack.get(i - mine.size());
            log(STAGE, "%-18s %-5s f %6.2f r %5.2f  %3.0f%% shown  %3.0f px tall  x %4.0f..%4.0f  y %4.0f..%4.0f", names.get(i), isBack ? "back" : "front", s.f(), s.r(), 100 * v.shown(), v.tallPx(), v.x0(), v.x1(), v.y0(), v.y1());
        }
        StringBuilder line = new StringBuilder();
        for (int i = 0; i < seats.size(); i++) line.append(String.format("%s%s %.0f%% %.0f px", i == 0 ? "" : ", ", names.get(i), 100 * seen.get(i).shown(), seen.get(i).tallPx()));
        ask(r, "shown and height at 1080p: " + line);
        if (floor.length() > 0) ask(r, "a fight would not start here:" + floor);
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) look.fov());
        cam.shot(l.eye, l.at, 1f);
        r.eye = l.eye;
        if (look.lightHour() > 0) {
            try {
                Light.hold(store, r.player, look.lightHour());
                r.lit = true;
                ask(r, String.format("lit by %.1f h (stage.json light.hour)", look.lightHour()));
            } catch (RuntimeException e) {
                Quiet.once("lighting the stage", e);
            }
        }
        // the fight's interface as a turn of the hero's shows it, so that the formation is seen among its panels; a click
        // logs where it landed, read as a place on the bar (a numbered move is to be clicked too: Angel, Dec 11)
        try {
            com.hypixel.hytale.server.core.entity.entities.Player p = store.getComponent(ref, com.hypixel.hytale.server.core.entity.entities.Player.getComponentType());
            if (p != null) {
                BattleHud hud = new BattleHud(r.player, RpgPlugin.get().kit(), false);
                r.hud = CheckHud.battle(p, r.player, hud);
                UICommandBuilder cmd = new UICommandBuilder();
                StagePicture.turn(cmd, RpgPlugin.get().kit(), look, names, classes, hero);
                hud.send(cmd);
                r.clicks = true;
            }
        } catch (RuntimeException e) {
            Quiet.once("the stage's interface", e);
        }
        LAST_STAGE.put(r.player.getUuid(), new String[]{partySpec, enemySpec});
        r.until = 20 * 60_000L;
        return null;
    }

    /** Check 8's skill bar: nine cells as a Mage's turn would show them (the stage's picture has the same). */
    private static final BattleHud.Cell[] CHECK8 = StagePicture.CELLS;

    // ---- 11. what the interface of look A is built from, each construct tried once (prompt P3.2, step 1)

    /** The pictures check 11 swaps one texture between, a second apart. */
    private static final String[] SWAP = {"Skill_Strike", "Skill_Fireball", "Skill_FrostBolt", "Skill_Guard", "Skill_Inferno", "Skill_Potion"};

    private static String eleven(Run r, Store<EntityStore> store, Ref<EntityStore> ref, String arg) {
        com.hypixel.hytale.server.core.entity.entities.Player p = store.getComponent(ref, com.hypixel.hytale.server.core.entity.entities.Player.getComponentType());
        if (p == null) return "Could not find you as a player.";
        String role = "Wolf_Black";
        String risky = null;
        if (arg != null && !arg.isBlank()) {
            if (arg.equalsIgnoreCase("mask") || arg.equalsIgnoreCase("head")) risky = arg.toLowerCase(java.util.Locale.ROOT);
            else role = arg;                                    // any role's picture: /rpg check 11 Bear_Grizzly
        }
        int[] head = RpgPlugin.get().look().head(role);
        ConstructHud hud = new ConstructHud(r.player, "Icons/ModelsGenerated/" + role + ".png", risky, head == null ? new int[]{0, 34, 62} : head);
        p.getHudManager().addCustomHud(r.player, hud);
        r.hud = CheckHud.wrap(hud);
        int[] shown = {0};
        r.everyTick = () -> {
            int want = (int) ((System.currentTimeMillis() - r.start) / 1000);
            if (want == shown[0]) return;
            shown[0] = want;
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.tex(cmd, "#RpgXSwap", SWAP[want % SWAP.length]);
            BattleHud.text(cmd, "#RpgXLine", "second " + want + ": box 3 shows " + SWAP[want % SWAP.length]);
            try {
                hud.update(false, cmd);
            } catch (RuntimeException e) {
                Quiet.once("check 11's panel", e);
            }
        };
        ask(r, "for 60 s: nine numbered boxes at the top left. Screenshot it. Its picture is " + role
                + (risky == null ? "" : "; and one untried construct added from the code: " + risky));
        log(11, "1 the 9-slice frame at three sizes; 2 a whole panel with its shadow; 3 a texture swapped a second; 4 which file the "
                + "client draws, 1x or 2x; 5 baked words; 6 an AssetImage in a HUD (%s); 7 the same in a pennant; 8 whether a Group "
                + "cuts what sticks out; 9 the Mage's two marks and a plain mark", "Icons/ModelsGenerated/" + role + ".png");
        r.until = 60000;
        return null;
    }

    /** A HUD for checks 4, 8 and 11: the battle HUD (8), the constructs (11), or seven boxes where the camera should show the seats (4). */
    static final class CheckHud {
        final int[] x = new int[7], y = new int[7];
        com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud hud;
        String key;
        PlateHud plates;

        /** The game's own HUD parts that were showing when a check hid them as a fight does: remove() shows them again. */
        java.util.Set<com.hypixel.hytale.protocol.packets.interface_.HudComponent> saved;

        static CheckHud wrap(com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud hud) {
            CheckHud c = new CheckHud();
            c.hud = hud;
            c.key = hud instanceof ConstructHud ? ConstructHud.KEY : BattleHud.KEY;
            return c;
        }

        /** The fight's interface for a check or the stage, the game's own hotbar and bars hidden under it as a fight hides them. */
        static CheckHud battle(com.hypixel.hytale.server.core.entity.entities.Player p, PlayerRef player, BattleHud hud) {
            var hm = p.getHudManager();
            CheckHud c = wrap(hud);
            c.saved = java.util.EnumSet.noneOf(com.hypixel.hytale.protocol.packets.interface_.HudComponent.class);
            c.saved.addAll(hm.getVisibleHudComponents());
            hm.hideHudComponents(player, Battle.HIDDEN);
            hm.addCustomHud(player, hud);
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
            String key = hud != null ? this.key : plates != null ? PlateHud.KEY : null;
            PlayerRef pr = hud != null ? hud.getPlayerRef() : plates != null ? plates.getPlayerRef() : null;
            if (key == null || pr == null) return;
            Ref<EntityStore> ref = pr.getReference();
            if (ref == null || !ref.isValid()) return;
            var p = store.getComponent(ref, com.hypixel.hytale.server.core.entity.entities.Player.getComponentType());
            if (p == null) return;
            p.getHudManager().removeCustomHud(pr, key);
            if (saved != null) p.getHudManager().setVisibleHudComponents(pr, saved);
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

    /**
     * Check 11's panel: Check11.ui, with the three pictures given the game's own picture of a creature. A construct no
     * file of the game's uses is never written into a .ui file (a file the client cannot read can refuse a join): it is
     * added here from the code, and only when asked for by name, because the client answers one it will not take by
     * dropping the player from the world ("Failed to apply CustomUI HUD commands": seen with ContentMaskTexturePath on a
     * Group, 0.1.3).
     *   mask: MaskTexturePath on an AssetImage, in markup added from the code (0.1.3: the client takes it, and draws the
     *         picture times the mask).
     *   head: the same mask set from the code on a picture that is in the file, and the picture drawn larger so that
     *         its head's square fills its place: what the turn rail does when look.json names a head (kit.heads).
     */
    static final class ConstructHud extends com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud {
        static final String KEY = "FragmentRPG:Constructs";
        static final String FALLBACK = "UI/Custom/Hud/FragmentRPG/Kit/Mark_Skull.png";
        private final String picture, risky;
        private final int[] head;

        ConstructHud(PlayerRef player, String picture, String risky, int[] head) {
            super(player, KEY);
            this.picture = picture;
            this.risky = risky;
            this.head = head;
        }

        @Override
        protected void build(UICommandBuilder cmd) {
            commands(cmd, picture, risky, head);
        }

        /** Everything the panel is made of, so the markup test can run it. */
        static void commands(UICommandBuilder cmd, String picture, String risky, int[] head) {
            cmd.append(BattleHud.DIR + "Check11.ui");
            for (String id : new String[]{"#RpgXPic", "#RpgXPenPic", "#RpgXCutPic"}) cmd.set(id + ".AssetPath", picture);
            BattleHud.text(cmd, "#RpgXLine", "the pictures are " + picture);
            if (risky == null) return;
            if (risky.equals("mask")) {
                // (a path in markup added from the code has no file to be relative to: it is written from Common/UI/Custom,
                // as a texture set from the code is)
                cmd.appendInline("#RpgX", "AssetImage #RpgXTry { Anchor: (Left: 440, Top: 300, Width: 96, Height: 96); FallbackTexturePath: \""
                        + FALLBACK + "\"; MaskTexturePath: \"" + Kit.path(BattleHud.headMask(head)) + "\"; }");
                cmd.set("#RpgXTry.AssetPath", picture);
                return;
            }
            // head: the pennant's picture (its face is a square of 74 at 9, 11) and the 64 px box's, each drawn larger and cut
            String mask = Kit.path(BattleHud.headMask(head));
            for (int[] at : new int[][]{{9, 11, 74}, {0, 0, 64}}) {
                String id = at[2] == 74 ? "#RpgXPenPic" : "#RpgXCutPic";
                double zoom = at[2] / (double) head[2];
                int size = (int) Math.round(BattleHud.PICTURE * zoom);
                BattleHud.place(cmd, id, at[0] - (int) Math.round(head[0] * zoom), at[1] - (int) Math.round(head[1] * zoom), size, size);
                cmd.set(id + ".MaskTexturePath", mask);
            }
            BattleHud.text(cmd, "#RpgXLine", "boxes 7 and 8: the head's square " + head[0] + ", " + head[1] + ", " + head[2] + " of " + picture
                    + ", cut by a mask set from the code");
        }
    }

    static String list() {
        return "1 a held creature stands, then Alerted, Attack, Hurt and Death; 2 three ways to kill a held creature; "
                + "3 the same run at three speeds; 4 plates two ways and where clicks land; 5 tints of 4, 8 and 16 ticks and the "
                + "damage numbers' colours; 6 the hero's clips played on you; 7 the hotbar slot as the server sees it; "
                + "8 seven plates and the panels every tick for 30 s; 9 <name> [number]: a particle system played at a wolf (number: "
                + "scale) or a projectile model flown to it (number: milliseconds); 10 [degrees]: what the camera's lens number measures, on "
                + "two markers; 14 <hour|off>: an hour of the day for you alone; 11 what the interface is built from: a 9-slice frame, a whole "
                + "panel, a swapped texture, 1x or 2x, baked words, the game's own picture of a creature (11 <role> for another's; "
                + "11 head: its head alone, cut by a mask); 16 [glow] [full] [packet]: ice spikes as a model of ours in blocks beside the "
                + "same as a flat picture (glow: it makes its own light; full: with its beats' particles and sounds; packet: its clip "
                + "is sent after it, not put on it); 17 [slash | bite | fire | blade | arrow | arcane] [a creature] [dark | a lamp]: a hit as a model of ours (it glows, has a lamp "
                + "that flares and dies, a flash behind the wolf and blocks that fly) beside the same drawings as particles: the ice impact, "
                + "or the claw swipe or the bite; fire, blade, arrow and arcane are the fire burst, the blade's slash, the arrow's hit and the arcane hit, each beside the game's own system it took the place of; a creature's name (bear, archer, warrior, zombie ...) fits it to that kind as a fight does; dark: no "
                + "lamp; a lamp to try is one word, as 0.39f.3_83.28c.3_417.off (ms.rgb.radius, joined by _); 18 [flash | weights | glide | stop | hero] [slash | bite | ice | fire | blade | arrow | arcane] [a "
                + "creature]: how a hit feels: its flash six ways, then a whole hit in four weights (light, heavy, critical, a kill); glide: a shake "
                + "that comes while the camera is on a glide; stop [world] [still]: time stopped or slowed on a hit, seven ways (world: for the whole "
                + "world, not you alone; still: no camera throw); hero: your own character's body answering a hit, six ways; 19 where a click lands on the skill bar (a numbered move is to be clicked as well as pressed): click its nine cells; "
                + "20 FragmentRPG's own key bindings (0.8.1): press the number keys, each twice, and every press the server sees is logged; "
                + "21 <role> <clip> [clip ...]: a held creature of that role plays each of the game's clips named, 2.5 s apart, its name over it "
                + "(a set of the model, as Threaten or HurtHeavy, or Set:Clip of an item set, as Skeleton_Bow:ShootCharging); "
                + "22 [a class | a name | band] [1 | 2 | 3]: the band's people side by side in what they have in that land, each beat of a fight in turn, its clip over their heads; 23 ground [word] | worn [word] | mote [word]: the stage's parts without a fight, each named: what the ground can be shown as, what a body can wear, what flies from body to body; "
                + "24 [hits | die | interface | another group; none: all of them]: the fight's sounds one after another, each one's name on the ribbon; "
                + "25 [brute | chieftain] [enters | meets | told | half | falls | won | lost | opens ...]: a boss's moments one after another, nothing fought; "
                + "26 <an evolution | a spell | a class | all>: the evolutions one after another, each in a short take on enemies that stand there for it; "
                + "27 four pushes straight up, each stronger than the last: how high they throw you (under an open sky)"
                + PageCheck.ABOUT;
    }

    static void tell(PlayerRef p, String s) {
        p.sendMessage(Message.raw(s).color("#9fc4ff"));
    }
}
