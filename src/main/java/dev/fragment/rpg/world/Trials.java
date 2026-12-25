package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.util.ChunkUtil;
import com.hypixel.hytale.protocol.GameMode;
import com.hypixel.hytale.protocol.MovementStates;
import com.hypixel.hytale.protocol.packets.inventory.DropItemStack;
import com.hypixel.hytale.protocol.packets.inventory.MoveItemStack;
import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.command.system.CommandManager;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.event.events.player.PlayerReadyEvent;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.damage.Damage;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageCause;
import com.hypixel.hytale.server.core.modules.entity.damage.DeathComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Journey;
import org.joml.Vector3d;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.Random;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;

/**
 * A journey as people play one: who quit in the middle, whose game dies, who lose, stray, type the wrong word and press every key. In a
 * boot with no client: -Dfragment.rpg.trial=&lt;name&gt; (tools/boot/boot_here.py trial &lt;name&gt;). Each trial is a script on a
 * thread of its own that plays by the client's own packets and commands (Robot, JourneyCheck) and then looks at what must be true: his own things and
 * his own mode at home, a free screen, the journey where it was, nothing of ours left in a world. A line in the log for each thing that is not so, and
 * "TRIAL &lt;name&gt; DONE: n faults" at the end. Without the property nothing of this runs.
 */
final class Trials {
    static final String ASK = "fragment.rpg.trial", AGAIN = "fragment.rpg.again";

    /** What went wrong is said and the trial goes on; this ends it. */
    private static final class Ends extends RuntimeException {
        Ends(String why) {
            super(why, null, false, false);
        }
    }

    interface Script {
        void run(Trials t) throws Exception;
    }

    private static final Map<String, Script> TRIALS = new LinkedHashMap<>();

    static {
        TRIALS.put("quit", Trials::quits);
        TRIALS.put("crash", Trials::crashes);
        TRIALS.put("stop", Trials::stops);
        TRIALS.put("leave", Trials::leaves);
        TRIALS.put("lose", Trials::loses);
        TRIALS.put("won", Trials::wins);
        TRIALS.put("fire", Trials::firelit);
        TRIALS.put("bag", Trials::bag);
        TRIALS.put("still", Trials::still);
        TRIALS.put("back", Trials::back);
        TRIALS.put("hands", Trials::byHand);
        TRIALS.put("monkey", Trials::monkey);
        TRIALS.put("words", Trials::commands);
        TRIALS.put("pairs", Trials::pairs);
        TRIALS.put("meet", Trials::meets);
        TRIALS.put("games", Trials::games);
        TRIALS.put("two", Trials::two);
        TRIALS.put("onway", Trials::onTheWay);
        TRIALS.put("home", Trials::atHome);
        TRIALS.put("island", Trials::island);
        TRIALS.put("dies", Trials::dies);
        TRIALS.put("broken", Trials::broken);
        TRIALS.put("old", Trials::old);
        TRIALS.put("walk", Trials::walks);
        TRIALS.put("foes", Trials::foes);
        TRIALS.put("switch", Trials::switches);
        TRIALS.put("elsewhere", Trials::elsewhere);
        TRIALS.put("strangers", Trials::strangers);
        TRIALS.put("silent", Trials::silent);
    }

    private final RpgPlugin plugin;
    private String name;
    private final String[] words;
    /** How often this trial's server has been started again on the same world: 0 the first time. */
    private final int again = Integer.getInteger(AGAIN, 0);
    private int faults;
    private static final Map<UUID, Integer> READY = new ConcurrentHashMap<>();

    private Trials(RpgPlugin plugin, String[] all) {
        this.plugin = plugin;
        this.name = all[0];
        this.words = java.util.Arrays.copyOfRange(all, 1, all.length);
    }

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().registerGlobal(PlayerReadyEvent.class, e -> {
            PlayerRef p = e.getPlayerRef().isValid() ? e.getPlayerRef().getStore().getComponent(e.getPlayerRef(), PlayerRef.getComponentType()) : null;
            if (p != null) READY.merge(p.getUuid(), 1, Integer::sum);
        });
        if (Boolean.getBoolean(Slow.ASK)) Slow.start();
        Trials t = new Trials(plugin, System.getProperty(ASK).split("[ ,]+"));
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> {
            Thread script = new Thread(t::whole, "FragmentRPG trial");
            script.setDaemon(true);
            script.start();
        });
    }

    private void whole() {
        long began = System.currentTimeMillis();
        sleep(1500);
        String all = name;
        for (String one : all.split("\\+")) {               // home+bag+two: one after another on the same server
            name = one;
            try {
                Script s = TRIALS.get(name);
                if (s == null) throw new Ends("there is no trial of that name: " + TRIALS.keySet());
                say("begins%s", again == 0 ? "" : ", the server started again (" + again + ")");
                s.run(this);
                say("ends");
            } catch (Ends e) {
                fault("it cannot go on: %s", e.getMessage());
            } catch (Throwable e) {
                fault("it broke: %s", e);
                e.printStackTrace();
            }
            for (Guest g : guests) g.isGone();
            guests.clear();
        }
        name = all;
        say("quiet: %s", Quiet.report().replace('\n', ';'));
        for (String l : Slow.told(12)) say("slow: %s", l);
        say("DONE: %d faults, %.0f s", faults, (System.currentTimeMillis() - began) / 1000.0);
        sleep(300);
        HytaleServer.get().shutdownServer();
    }

    private void say(String f, Object... a) {
        plugin.info("TRIAL " + name + " " + f, a);
    }

    private void fault(String f, Object... a) {
        faults++;
        plugin.info("TRIAL " + name + " FAULT: " + f, a);
    }

    private static void sleep(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            throw new Ends("stopped");
        }
    }

    private static boolean waits(BooleanSupplier until, double seconds) {
        long end = System.currentTimeMillis() + (long) (seconds * 1000);
        while (!until.getAsBoolean()) {
            if (System.currentTimeMillis() > end) return false;
            sleep(25);
        }
        return true;
    }

    private final List<Guest> guests = new ArrayList<>();

    // ================================================================================= somebody who plays

    interface Look<T> {
        T at(Store<EntityStore> store, Ref<EntityStore> ref, World world);
    }

    interface Now {
        boolean is(OnFoot o, Battle b);
    }

    /** One player: his connection (a new one every time he comes), his hands on a journey, and what was his before it. */
    private final class Guest {
        final UUID id;
        final String called;
        Robot bot;
        JourneyCheck hands;
        Map<String, String> own;
        Map<String, Integer> others;
        String home;
        Vector3d stood;

        Guest(int n, String called) {
            this.id = new UUID(0x4652414752504700L, 100L + n);
            this.called = called;
            guests.add(this);
        }

        /** The trial is over: whoever is still there goes. */
        void isGone() {
            if (bot != null) goes();
        }

        /** He starts the game: a new connection, let in, his client ready. */
        void comes() {
            if (!waits(() -> Universe.get().getPlayer(id) == null, 10)) fault("%s cannot come back: the server still has him", called);
            brought = FootSaves.isOut(id) && FootSaves.any(id) && Homes.on();
            reminded = false;
            int before = READY.getOrDefault(id, 0);
            bot = new Robot(id, called);
            PlayerRef p;
            try {
                p = bot.join().get(30, TimeUnit.SECONDS);
            } catch (Exception e) {
                throw new Ends(called + " could not come in: " + e + " " + bot.closed);
            }
            if (p == null) throw new Ends(called + " was sent away: " + bot.closed);
            hands = new JourneyCheck(plugin, bot);
            hands.quick = true;
            plugin.speed(id, 2);
            ready(before);
            lands();
        }

        /** His client knows where he stands, and he stands on the ground there (a robot does not fall by itself). */
        void lands() {
            on((store, ref, w) -> {
                Vector3d at = new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition());
                double y = Feet.floor(w, at.x, at.y, at.z, 1, 4);
                synchronized (bot.at) {
                    bot.at.set(at.x, Double.isNaN(y) ? at.y : y, at.z);
                }
                bot.move(new MovementStates(), null);
                return null;
            });
            sleep(200);
        }

        /** Waits for his client to be ready in a world once more than before. */
        void ready(int before) {
            if (!waits(() -> READY.getOrDefault(id, 0) > before, 40)) throw new Ends(called + " was never ready in a world");
            sleep(400);
        }

        /** He closes the game. */
        void goes() {
            Robot was = bot;
            bot = null;
            was.leave();
        }

        World world() {
            Ref<EntityStore> r = bot.ref.getReference();
            return r == null || !r.isValid() ? null : r.getStore().getExternalData().getWorld();
        }

        /** Something looked at or done on the thread of the world he is in. */
        <T> T on(Look<T> what) {
            for (int tries = 0; tries < 200; tries++) {
                World w = world();
                if (w == null || !w.isAlive()) {        // on his way from one world into another
                    sleep(50);
                    continue;
                }
                CompletableFuture<T[]> f = new CompletableFuture<>();
                w.execute(() -> {
                    Ref<EntityStore> r = bot.ref.getReference();
                    try {
                        if (r == null || !r.isValid() || r.getStore() != w.getEntityStore().getStore()) f.complete(null);
                        else {
                            @SuppressWarnings("unchecked") T[] one = (T[]) new Object[]{what.at(r.getStore(), r, w)};
                            f.complete(one);
                        }
                    } catch (Throwable e) {
                        f.completeExceptionally(e);
                    }
                });
                try {
                    Object[] got = f.get(20, TimeUnit.SECONDS);
                    if (got != null) {
                        @SuppressWarnings("unchecked") T t = (T) got[0];
                        return t;
                    }
                } catch (java.util.concurrent.TimeoutException e) {
                    throw new Ends("the world " + w.getName() + " does not answer any more");
                } catch (java.util.concurrent.ExecutionException e) {
                    throw new RuntimeException(e.getCause());
                } catch (InterruptedException e) {
                    throw new Ends("stopped");
                }
                sleep(50);
            }
            throw new Ends(called + " is in no world");
        }

        /** He turns to the side of his world where the ground lies that the stand-in world has loaded round him: a fight wants 16 blocks of it ahead. */
        void turns() {
            bot.yaw = (float) Math.PI;
            bot.move(new MovementStates(), null);
            sleep(300);
        }

        /** What he has at home before anything: a hotbar with gaps, something in his bag and his off hand, a mode of his own. */
        void dresses() {
            on((store, ref, w) -> {
                var hb = Hotbars.hotbar(store, ref).getInventory();
                hb.clear();
                hb.setItemStackForSlot((short) 0, new ItemStack("Weapon_Sword_Iron", 1));
                hb.setItemStackForSlot((short) 2, new ItemStack("Weapon_Sword_Steel", 1));
                hb.setItemStackForSlot((short) 8, new ItemStack("Soil_Dirt", 7));
                store.getComponent(ref, InventoryComponent.Storage.getComponentType()).getInventory().setItemStackForSlot((short) 4, new ItemStack("Rock_Stone", 12));
                var off = store.getComponent(ref, InventoryComponent.Utility.getComponentType());
                if (off != null) off.getInventory().setItemStackForSlot((short) 1, new ItemStack("Soil_Dirt", 1), false);
                Player.setGameMode(ref, GameMode.Creative, store);
                return null;
            });
            turns();
            remembers();
            say("%s is at home in %s with %d things of his own", called, home, own.size());
        }

        void remembers() {
            on((store, ref, w) -> {
                own = Own.of(store, ref);
                others = Own.others(store);
                home = w.getName();
                stood = new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition());
                return null;
            });
        }

        /** At home again, whatever happened: everything of his is his, his screen is his own, he stands where he stood and nobody of ours stands about. */
        void isHome(String when) {
            if (brought) {                                              // he had quit in the middle of a journey: he is brought to the island, and from there his own world is one word away
                brought = false;
                if (!onIsland(when + ", brought home")) return;
                reminded = waits(() -> bot.chat.stream().anyMatch(s -> s.contains("saved")), 4);
                says("rpg home back");
            }
            if (!waits(() -> world() != null && world().getName().equals(home), 20)) {
                fault("%s: he is not at home but in %s", when, world() == null ? "no world" : world().getName());
                return;
            }
            if (!waits(() -> on((store, ref, w) -> Own.differs(own, Own.of(store, ref))).isEmpty(), 6)) {
                for (String s : on((store, ref, w) -> Own.differs(own, Own.of(store, ref)))) fault("%s: not as it was: %s", when, s);
            }
            for (String s : screen()) fault("%s: %s", when, s);
            Map<String, Integer> now = on((store, ref, w) -> Own.others(store));
            if (!waits(() -> on((store, ref, w) -> Own.others(store)).equals(others), 6)) fault("%s: others in his world: were %s, are %s", when, others, now);
            Vector3d at = on((store, ref, w) -> new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition()));
            if (OnFoot.flat(at, stood) > 1.5 || Math.abs(at.y - stood.y) > 2) fault("%s: he stands at %.1f %.1f %.1f, not where he stood (%.1f %.1f %.1f)", when, at.x, at.y, at.z, stood.x, stood.y, stood.z);
        }

        /** He came back into the game from the middle of a journey: he is going to be brought home. And whether he was told there that it is saved. */
        private boolean brought, reminded;

        /** Whether somebody has told him, since he came, that his journey is saved. */
        boolean reminded() {
            return reminded || bot.chat.stream().anyMatch(s -> s.contains("saved"));
        }

        /** On the island between two journeys: he has his own things there, and nothing of a fight's or a journey's on his screen. */
        boolean onIsland(String when) {
            if (!waits(() -> Homes.of(world()) != null && Homes.of(world()).has(id), 60)) {
                fault("%s: he does not come to the island: he is in %s and was told %s", when, world() == null ? "no world" : world().getName(), bot.chat);
                return false;
            }
            sleep(300);
            lands();
            if (!waits(() -> strange().isEmpty(), 6)) for (String s : strange()) fault("%s: on the island: %s", when, s);
            for (String s : screen()) fault("%s: on the island: %s", when, s);
            return true;
        }

        /** What of his is not his on the island; his mode is the island's (and a creative player's body, that nothing hurts, is of his mode). */
        private List<String> strange() {
            return on((store, ref, w) -> Own.differs(own, Own.of(store, ref))).stream().filter(s -> !s.startsWith("mode") && !s.startsWith("part Invulnerable")).toList();
        }

        /** /rpg home, until he is there. */
        boolean goesHome(String why) {
            List<String> told = says("rpg home");
            if (!told.isEmpty() && Homes.of(world()) == null && !waits(() -> Homes.of(world()) != null, 60)) say("/rpg home (%s): %s", why, told);
            return onIsland(why);
        }

        /** Out through the island's gate, on his feet. */
        boolean walksOut(String when) {
            for (int i = 0; i < 200 && steps(new Vector3d(0.5, 0, -22), 5, false, false); i++) sleep(50);
            if (waits(() -> Journeys.waits(id) || foot() != null, 6)) return true;
            fault("%s: he walked out through the gate and nothing began: %s", when, bot.chat);
            return false;
        }

        /** What is not free of his screen. */
        List<String> screen() {
            List<String> out = new ArrayList<>();
            if (bot.camera) out.add("his camera is still held by the server");
            if (bot.time != 1f) out.add("time runs at " + bot.time + " for him");
            if (bot.hour) out.add("he still sees an hour that is not the world's");
            for (String s : bot.screens) if (s.contains("ragment") || s.contains("rpg") || s.contains("Rpg")) out.add("a screen of ours is still up: " + s);
            return out;
        }

        /** Types a line into the chat, as his client sends it; the answers are what comes within the next moments. */
        List<String> says(String line) {
            int n = bot.chat.size();
            String last = bot.chat.peekLast();
            bot.chat.clear();
            try {
                CommandManager.get().handleCommand(bot.ref, line).get(20, TimeUnit.SECONDS);
            } catch (java.util.concurrent.TimeoutException e) {
                fault("/%s did not come back", line);
            } catch (Exception e) {
                fault("/%s broke: %s", line, e.getCause() != null ? e.getCause() : e);
            }
            sleep(150);
            return new ArrayList<>(bot.chat);
        }

        OnFoot foot() {
            return Journeys.get(id);
        }

        Battle fight() {
            return Battles.get(id);
        }

        /** One order as a player gives it, by keys and clicks alone: a cell's key, then a click on somebody it may be aimed at. False: the fight did not take it. */
        boolean orders(Random r) {
            Battle b = fight();
            if (b == null || b.state != Battle.State.CHOOSING) return false;
            int turn = b.segments, cell = r.nextInt(8) == 0 ? 5 + r.nextInt(4) : r.nextInt(5);
            if (!b.asking()) {
                bot.presses(RpgPlugin.INPUT + "Cell" + (cell + 1));
                sleep(60);
            }
            float[] at = on((store, ref, w) -> {
                if (b.state != Battle.State.CHOOSING || b.fight == null || b.fight.waiting() == null) return null;
                dev.fragment.rpg.rules.Skill s = Input.skillAt(b.fight.waiting(), cell);
                List<BattleUnit> all = new ArrayList<>(s != null && s.target == dev.fragment.rpg.rules.Skill.Target.ALLY ? b.party : b.foes);
                all.removeIf(u -> u.unit.hp <= 0 || !u.live() && !u.player);
                double[][] eye = Sight.eye(b, System.currentTimeMillis());
                double[] box = all.isEmpty() || eye == null ? null : Sight.box(b, all.get(r.nextInt(all.size())), eye);
                return box == null ? new float[]{0, 0} : new float[]{(float) ((box[0] + box[2]) / Sight.W - 1), (float) ((box[1] + box[3]) / Sight.H - 1)};
            });
            if (at == null) return false;
            bot.clicks(true, at[0], at[1], slot());
            sleep(60);
            return fight() != b || b.segments != turn || b.state != Battle.State.CHOOSING;
        }

        /** Asks for a journey and waits until he stands in its land. False: he was refused, or it never came. */
        boolean sets(String line) {
            List<String> told = says(line);
            if (!waits(() -> foot() != null && foot().state != OnFoot.State.DONE && foot().band.members.size() == 4, 90)) {
                fault("/%s led nowhere; he was told %s", line, told);
                return false;
            }
            sleep(300);
            return true;
        }

        /** Plays on, a look every 50 ms, until something is so (looked at on the land's thread). False: it never was, within the seconds. */
        boolean plays(double seconds, Now until) {
            long end = System.currentTimeMillis() + (long) (seconds * 1000);
            boolean[] is = {false};
            while (System.currentTimeMillis() < end) {
                if (bot.closed != null) throw new Ends(called + " was sent away: " + bot.closed);
                on((store, ref, w) -> {
                    OnFoot o = foot();
                    if (o != null && o.world != w) return null;
                    is[0] = until.is(o, fight());
                    if (!is[0] && o != null) hands.drive(o, store, ref, System.currentTimeMillis());
                    return null;
                });
                if (is[0]) return true;
                sleep(50);
            }
            return false;
        }

        /** His journey has ended, or he was taken home. Between two lands he is on none either for a moment, but it goes on: he is awaited there. */
        boolean home(OnFoot o) {
            return o == null && !Journeys.waits(id);
        }

        /** Goes on until the journey has got at least that many steps further (a stop, a pick, a night: any change of where it is). False, and a fault: it is stuck. */
        boolean goesOn(String when, int changes, double seconds) {
            String[] was = {null};
            int[] n = {0};
            boolean is = plays(seconds, (o, b) -> {
                String now = o == null ? "home" : o.where() + o.journey.step() + (o.journey.step() == Journey.Step.PICK ? o.journey.run().hashCode() : "");
                if (was[0] != null && !now.equals(was[0])) n[0]++;
                was[0] = now;
                return n[0] >= changes || home(o);
            });
            if (!is) fault("%s: the journey does not go on: %s", when, where());
            return is;
        }

        /** A step toward a point as his client reports one: legs, feet on the floor. False: he is there. */
        boolean steps(Vector3d to, double speed, boolean crouch, boolean sprint) {
            return on((store, ref, w) -> {
                Vector3d me = new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition());
                double dx = to.x - me.x, dz = to.z - me.z, d = Math.hypot(dx, dz), step = Math.min(d, speed * 0.05);
                if (d < 0.6) return false;
                double x = me.x + dx / d * step, z = me.z + dz / d * step, y = Feet.floor(w, x, me.y, z, 1.6, 4);
                synchronized (bot.at) {
                    bot.at.set(x, Double.isNaN(y) ? me.y : y, z);
                }
                bot.yaw = Realm.yaw(dx, dz);
                MovementStates legs = new MovementStates();
                legs.walking = !crouch;
                legs.running = !crouch;
                legs.crouching = crouch;
                legs.sprinting = sprint;
                bot.move(legs, null);
                return true;
            });
        }

        int slot() {
            return on((store, ref, w) -> Hotbars.activeSlot(store, ref));
        }

        /** On the road, a question on the screen, a fight: what he sees fits it. */
        void sane(String when) {
            OnFoot o = foot();
            if (o == null) {
                if (fight() == null) isHome(when);
                return;
            }
            if (o.state == OnFoot.State.WALK && !waits(() -> !bot.camera || o.state != OnFoot.State.WALK, 6)) fault("%s: he walks, but the server holds his camera", when);
            if (o.state == OnFoot.State.ASK && o.asking == null) fault("%s: something is asked and there is no question", when);
            if (o.state == OnFoot.State.FIGHT && fight() == null) fault("%s: a fight without a fight", when);
            if (o.state != OnFoot.State.FIGHT && fight() != null) fault("%s: a fight plays while the journey is at %s", when, where());
            int here = on((store, ref, w) -> {
                int n = 0;
                for (BattleUnit u : o.band.members) if (u.live()) n++;
                return n;
            });
            if (foot() == o && here < 4) fault("%s: only %d of the band are there", when, here);
        }

        String save() {
            Path f = Hotbars.dir.resolve("journeys").resolve(id + ".json");
            try {
                return Files.exists(f) ? Files.readString(f) : null;
            } catch (java.io.IOException e) {
                return "unreadable: " + e;
            }
        }

        String where() {
            OnFoot o = foot();
            if (o == null) return "at home";
            Battle b = fight();
            return o.where() + ", step " + o.journey.step() + ", " + o.state + (b == null ? "" : ", fight " + b.state);
        }
    }

    /** What a save says of the journey itself: not which version wrote it, nor the land it stood in as it was written (between two lands that is the old one). */
    private static String same(String save) {
        try {
            com.google.gson.JsonObject o = com.google.gson.JsonParser.parseString(save).getAsJsonObject();
            return o.get("seed") + " " + o.get("journey");
        } catch (RuntimeException e) {
            return save;
        }
    }

    private boolean landsGone(String when) {
        // (an empty home stays for some minutes: whoever comes back soon finds it standing)
        if (waits(() -> Realm.all().isEmpty() && Universe.get().getWorlds().entrySet().stream().noneMatch(e -> e.getKey().startsWith("instance-") && Homes.of(e.getValue()) == null), 20)) return true;
        fault("%s: a land still stands: %s", when, Universe.get().getWorlds().keySet());
        return false;
    }

    // ================================================================================= he quits in the middle

    /** Where one quits. */
    private enum Moment {
        GATE((o, b) -> o != null && o.state == OnFoot.State.WALK && o.journey.step() == Journey.Step.WALK && o.at() != null),
        FIGHT_BEGINS((o, b) -> b != null && b.state == Battle.State.PLAYING && b.segments <= 1),
        PICK((o, b) -> o != null && o.state == OnFoot.State.ASK && o.journey.step() == Journey.Step.PICK),
        FIGHT_TURN((o, b) -> b != null && b.state == Battle.State.CHOOSING),
        FIGHT_BLOW((o, b) -> b != null && b.state == Battle.State.PLAYING && b.segments > 2 && !b.runners.isEmpty()),
        FIGHT_OVER((o, b) -> b != null && b.state == Battle.State.ENDING),
        FORK((o, b) -> o != null && o.state == OnFoot.State.WALK && o.journey.step() == Journey.Step.FORK && o.at() != null),
        PLACE((o, b) -> o != null && o.state == OnFoot.State.WALK && o.journey.step() == Journey.Step.PLACE && o.at() != null),
        QUESTION((o, b) -> o != null && o.state == OnFoot.State.ASK && o.journey.step() == Journey.Step.EVENT),
        TOLD((o, b) -> o != null && o.state == OnFoot.State.TELL),
        EVENING((o, b) -> o != null && o.state == OnFoot.State.WALK && o.journey.step() == Journey.Step.NIGHT && !o.byFire()),
        FIRE((o, b) -> o != null && o.state == OnFoot.State.WALK && o.journey.step() == Journey.Step.NIGHT && o.byFire()),
        STATION((o, b) -> o != null && o.state == OnFoot.State.ASK && o.journey.step() == Journey.Step.NIGHT),
        /** (look.json walk.picks) Night falls with everything still to pick, and he is on his way to the fire; and: his own hero has picked, and he walks about among those who wait for him. */
        DUSK((o, b) -> o != null && o.learners.free() && o.learners.night() && !o.byFire()),
        FREE((o, b) -> o != null && o.learners.free() && (!o.learners.night() || o.byFire()) && !o.journey.waiting().contains(o.band.mine));

        final Now now;

        Moment(Now now) {
            this.now = now;
        }
    }

    /** At every kind of moment of a journey he quits, comes back, finds his own things, goes on with the journey where it was and plays on. */
    private void quits() {
        Guest a = new Guest(1, "Quitter");
        a.comes();
        a.dresses();
        String seed = words.length > 0 ? words[0] : "7";
        if (!a.sets("rpg journey new " + seed)) return;
        Set<Moment> left = EnumSet.allOf(Moment.class);
        if (!plugin.look().onFoot()) left.removeAll(EnumSet.of(Moment.DUSK, Moment.FREE));
        long end = System.currentTimeMillis() + 1000L * Integer.getInteger("fragment.rpg.limit.s", 900);
        while (!left.isEmpty() && System.currentTimeMillis() < end) {
            Moment[] at = {null};
            String[] where = {null};
            a.hands.quick = !left.contains(Moment.FIGHT_TURN) && !left.contains(Moment.FIGHT_BLOW);
            a.hands.pace = 2;
            boolean came = a.plays(300, (o, b) -> {
                for (Moment m : left) if (at[0] == null && m.now.is(o, b)) at[0] = m;
                if (at[0] != null) where[0] = a.where();
                return at[0] != null || o == null && !Journeys.waits(a.id);
            });
            if (!came) {
                fault("five minutes without anything new at %s", a.where());
                break;
            }
            if (at[0] == null) {
                say("the journey ended by itself; not seen: %s", left);
                break;
            }
            left.remove(at[0]);
            String when = "quit at " + at[0];
            say("quits at %s (%s)", at[0], where[0]);
            String before = a.save();
            a.goes();
            if (!waits(() -> Universe.get().getPlayer(a.id) == null, 10)) fault("%s: the server keeps him", when);
            if (!waits(() -> a.foot() == null && a.fight() == null, 5)) fault("%s: his %s goes on without him", when, a.fight() != null ? "fight" : "journey");
            landsGone(when);
            a.comes();
            a.isHome(when);
            if (before == null) fault("%s: no journey is saved", when);
            else {
                if (!a.reminded()) fault("%s: nobody tells him that his journey is saved: %s", when, a.bot.chat);
                if (!same(before).equals(same(a.save()))) fault("%s: the saved journey is another now", when);
            }
            if (!a.sets("rpg journey")) return;
            if (before != null && !waits(() -> same(before).equals(same(a.save())), 3)) {
                say("saved before: %s", before);
                say("saved after: %s", a.save());
                fault("%s: it does not go on where it was: now %s", when, a.where());
            }
        }
        for (Moment m : left) say("never came to %s", m);
        if (a.foot() != null) {
            a.says("rpg journey back");
            a.isHome("at the end");
        }
        landsGone("at the end");
    }

    // ================================================================================= a fight and a run in his own world

    /** /rpg fight and /rpg run where he stands: he quits in the middle of either, he stops them, he walks off; the run goes on where it was. */
    private void atHome() {
        Guest a = new Guest(18, "Homebody");
        a.comes();
        a.dresses();
        for (Battle.State at : new Battle.State[]{Battle.State.PLAYING, Battle.State.CHOOSING}) for (boolean quits : new boolean[]{true, false}) {
            String when = (quits ? "quit" : "stopped") + " in a fight at home, " + at;
            a.turns();
            List<String> told = a.says("rpg fight 7");
            for (int i = 0; i < 40 && a.fight() == null; i++) {          // the ground round him is still being made as he comes in: he tries again
                sleep(1500);
                told = a.says("rpg fight 7");
            }
            if (!waits(() -> a.fight() != null && a.fight().state == at, 30)) {
                fault("%s: it never came to that: %s", when, told);
                return;
            }
            sleep(300);
            if (quits) {
                a.goes();
                sleep(800);
                if (a.fight() != null) fault("%s: the fight goes on without him", when);
                a.comes();
            } else a.says("rpg stop");
            a.isHome(when);
        }
        a.turns();
        a.says("rpg run new coop 7");
        for (int turn = 0; turn < 4; turn++) {
            Battle.State at = turn % 2 == 0 ? Battle.State.ROAD : Battle.State.CHOOSING;
            String when = "quit in a run at home, " + at + " (" + (turn + 1) + ")";
            long end = System.currentTimeMillis() + 60_000;
            while (a.fight() != null && a.fight().state != at && System.currentTimeMillis() < end) {
                a.on((store, ref, w) -> {
                    runs(a.fight());
                    return null;
                });
                sleep(200);
            }
            if (a.fight() == null || a.fight().state != at) {
                fault("%s: it never came to that", when);
                return;
            }
            sleep(1200);
            if (at == Battle.State.ROAD && turn > 0) a.on((store, ref, w) -> {      // a door is taken, or whatever is asked
                runs(a.fight());
                return null;
            });
            int stage = RunSaves.stage(a.id);
            a.goes();
            sleep(800);
            if (a.fight() != null) fault("%s: the run goes on without him", when);
            a.comes();
            a.isHome(when);
            if (stage < 1) fault("%s: no run is saved", when);
            a.turns();
            List<String> told = a.says("rpg run");
            if (!waits(() -> a.fight() != null, 10)) {
                fault("%s: the run does not go on: %s", when, told);
                return;
            }
            sleep(1500);
            if (a.fight() != null && a.fight().road != null && a.fight().road.run().stage().stage != stage) fault("%s: it goes on at stage %d, not at %d", when, a.fight().road.run().stage().stage, stage);
        }
        a.says("rpg stop");
        a.isHome("at the end");
    }

    /** One step of a run at home: the first answer that may be taken, or the fight won. */
    private static void runs(Battle b) {
        if (b == null) return;
        if (b.state == Battle.State.CHOOSING) {
            if (b.flipDie >= 0) b.flip(false);
            else if (b.fight.asks() == dev.fragment.rpg.rules.Fight.Ask.CHOICE) b.choice(b.fight.choice().wise());
            else b.winNow();
        } else if (b.state == Battle.State.ROAD) {
            Input.key(b, JourneyCheck.first(b.road), b.store());
            if (b.state == Battle.State.ROAD && Roadside.page(b.look, b.road) == null) Input.click(b, true, null, b.store(), null);
        }
    }

    // ================================================================================= he quits on the way from one world into another

    private void onTheWay() {
        Guest a = new Guest(13, "Hurrier");
        a.comes();
        a.dresses();
        say("quits while his land is being made");
        a.says("rpg journey new 7");
        a.goes();
        sleep(1000);
        a.comes();
        a.isHome("quit while the land was made");
        waits(() -> !Journeys.waits(a.id), 60);
        landsGone("quit while the land was made");
        say("quits in the loading picture");
        a.bot.deaf = true;
        a.says("rpg journey new 7");
        waits(() -> a.world() == null || !a.world().getName().equals(a.home), 60);
        sleep(1500);
        a.goes();
        sleep(500);
        a.comes();
        a.isHome("quit in the loading picture");
        if (!waits(() -> !Journeys.waits(a.id), 10)) fault("quit in the loading picture: a land is being made for him for ever");
        landsGone("quit in the loading picture");
        for (boolean deaf : new boolean[]{false, true}) {
            String when = deaf ? "quit in the loading picture between two lands" : "quit between two lands";
            a.hands.quick = true;
            if (!a.sets("rpg journey jump 1 4 1 7")) return;
            a.hands.pace = 2;
            if (!a.plays(200, (o, b) -> Journeys.waits(a.id) || o == null)) {
                fault("%s: never came to the end of the first land: %s", when, a.where());
                return;
            }
            say("%s: %s", when, a.where());
            a.bot.deaf = deaf;
            if (deaf) {
                String old = a.world() == null ? "" : a.world().getName();
                waits(() -> a.world() != null && !a.world().getName().equals(old), 60);
                sleep(1500);
            }
            String before = a.save();
            a.goes();
            sleep(500);
            a.comes();
            a.isHome(when);
            if (!waits(() -> !Journeys.waits(a.id), 60)) fault("%s: a land is being made for him for ever", when);
            landsGone(when);
            if (!a.sets("rpg journey")) return;
            if (before == null || !same(before).equals(same(a.save()))) fault("%s: it does not go on where it was: %s", when, a.where());
            if (a.foot().journey.where().land() != 2) fault("%s: he should stand in the second land: %s", when, a.where());
            a.goesOn(when, 1, 90);
            a.says("rpg journey back");
            a.isHome(when + ", home again");
        }
        String when = "asks to go home between two lands";              // (he stands in the next land, and its journey has not begun yet: about a second)
        a.hands.quick = true;
        if (!a.sets("rpg journey jump 1 4 1 7")) return;
        a.hands.pace = 2;
        String old = a.world().getName();
        if (!a.plays(200, (o, b) -> Journeys.waits(a.id) || o == null)) {
            fault("%s: never came to the end of the first land: %s", when, a.where());
            return;
        }
        if (!waits(() -> a.foot() == null && Journeys.waits(a.id) && a.world() != null && !a.world().getName().equals(old), 60)) fault("%s: that moment never came", when);
        say("%s: %s", when, a.says("rpg journey back"));
        a.isHome(when);
        landsGone(when);
        if (!a.sets("rpg journey")) return;
        if (a.foot().journey.where().land() != 2) fault("%s: he should stand in the second land: %s", when, a.where());
        a.goesOn(when, 1, 90);
        a.says("rpg journey back");
        a.isHome(when + ", home again");
        landsGone("at the end");
    }

    // ================================================================================= he leaves by a door that is not ours

    /** The game itself takes him out of the land, as a command of its own or another mod would: his screen, camera, hotbar and mode are his where he turns up. */
    private void elsewhere() {
        Guest a = new Guest(22, "Strayer");
        a.comes();
        a.dresses();
        if (!a.sets("rpg journey new 7")) return;
        for (Moment m : new Moment[]{Moment.GATE, Moment.FIGHT_TURN, Moment.PICK, Moment.FREE, Moment.FIRE, Moment.STATION}) {
            String when = "taken out at " + m;
            a.hands.quick = m != Moment.FIGHT_TURN;
            a.hands.pace = 2;
            if (!a.plays(300, (o, b) -> a.home(o) || o != null && m.now.is(o, b)) || a.foot() == null) {
                fault("%s: never came there: %s", when, a.where());
                if (a.foot() == null && !a.sets("rpg journey")) return;
                continue;
            }
            say("%s: %s", when, a.where());
            a.on((store, ref, w) -> {
                com.hypixel.hytale.builtin.instances.InstancesPlugin.exitInstance(ref, store);
                return null;
            });
            a.isHome(when);
            landsGone(when);
            if (!a.sets("rpg journey")) return;
            if (!a.goesOn(when, 1, 240)) return;
        }
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    // ================================================================================= he dies in the world

    /** Something kills his character in the middle of a journey (a command, water, a block): he comes back to life, and the journey goes on. */
    private void dies() {
        Guest a = new Guest(14, "Mortal");
        a.comes();
        a.dresses();
        if (!a.sets("rpg journey new 7")) return;
        for (Moment m : new Moment[]{Moment.GATE, Moment.FIGHT_TURN, Moment.PLACE, Moment.FIRE, Moment.STATION, Moment.PICK, Moment.FREE}) {
            String when = "dead at " + m;
            a.hands.quick = m != Moment.FIGHT_TURN;
            if (!a.plays(200, m.now)) {
                fault("never came to %s: %s", m, a.where());
                break;
            }
            kills(a);
            sleep(2500);
            say("%s: %s, dead %s", when, a.where(), a.on((store, ref, w) -> store.getComponent(ref, DeathComponent.getComponentType()) != null));
            if (a.foot() == null) {
                fault("%s: his journey is gone", when);
                a.isHome(when);
                if (!a.sets("rpg journey")) return;
                continue;
            }
            revives(a);
            sleep(2500);
            a.sane(when);
            a.goesOn(when, 1, 240);
        }
        a.says("rpg journey back");
        a.isHome("at the end");
        say("dies in a fight at home");
        a.turns();
        a.says("rpg fight 7");
        waits(() -> a.fight() != null && a.fight().state == Battle.State.CHOOSING, 20);
        kills(a);
        sleep(1500);
        if (a.fight() != null) fault("he is dead, and his fight goes on");
        revives(a);
        sleep(1500);
        a.stood = a.on((store, ref, w) -> new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition()));
        a.isHome("after a death at home");
    }

    private static void kills(Guest a) {
        a.on((store, ref, w) -> {
            DeathComponent.tryAddComponent(store, ref, new Damage(Damage.NULL_SOURCE, DamageCause.PHYSICAL, 10_000f));
            return null;
        });
    }

    private static void revives(Guest a) {
        a.on((store, ref, w) -> {
            if (store.getComponent(ref, DeathComponent.getComponentType()) != null) DeathComponent.respawn(store, ref);
            return null;
        });
    }

    // ================================================================================= ground that does not live yet

    /**
     * What is asked to stand where the ground does not live yet is not there, and does not come by itself later either: the game keeps such a body with the ground and
     * gives it back with a mind of its own and nobody holding it (his game, Dec 24: three Warriors, an eye and a spectre too many beside the last boss).
     */
    private void strangers() {
        Guest a = new Guest(31, "Counter");
        a.comes();
        a.dresses();
        a.hands.quick = true;
        if (!a.sets("rpg journey new 7")) return;
        Vector3d far = a.on((store, ref, w) -> new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition()).add(700, 0, 0));
        int cx = ChunkUtil.chunkCoordinate(far.x), cy = ChunkUtil.chunkCoordinate(far.y), cz = ChunkUtil.chunkCoordinate(far.z);
        a.on((store, ref, w) -> w.getChunkStore().getChunkSectionReferenceAsync(cx, cy, cz));
        if (!waits(() -> Boolean.TRUE.equals(a.on((store, ref, w) -> w.getChunkStore().getChunkSectionReference(cx, cy, cz) != null)), 20)) {
            fault("the ground far off is never made: this trial proves nothing");
            return;
        }
        boolean lives = a.on((store, ref, w) -> Realm.lives(store, far));
        if (lives) fault("the ground 700 blocks off lives already: this trial proves nothing");
        boolean stood = a.on((store, ref, w) -> {
            Ref<EntityStore> r = Battle.spawnAs(store, "Trork_Warrior", null, new Vector3d(far), new com.hypixel.hytale.math.vector.Rotation3f());
            return r != null && r.isValid();
        });
        if (stood) fault("a body stands on ground that does not live");
        a.on((store, ref, w) -> {
            a.foot().realm.live(far);
            return null;
        });
        if (!waits(() -> Boolean.TRUE.equals(a.on((store, ref, w) -> Realm.lives(store, far))), 20)) fault("the ground far off never lives");
        sleep(1500);
        Map<String, Integer> there = a.on((store, ref, w) -> Own.others(store, far, 80));         // (only there: the first enemies of the road may be stood meanwhile, and are ours)
        if (!there.isEmpty()) fault("somebody stands far off once the ground there lives: %s", there);
        else say("nobody came by himself once the ground far off lived");
        for (String to : words.length > 0 ? List.of(String.join(" ", words)) : List.of("1 4 1", "2 4 1", "3 4 1", "3 1 1")) {
            a.says("rpg journey back");
            a.isHome("before " + to);
            if (!a.sets("rpg journey jump " + to)) return;
            if (!waits(() -> a.foot() != null && (a.foot().waits() || a.fight() != null), 40)) {
                fault("%s: nobody ever waits there: %s", to, a.where());
                continue;
            }
            for (int i = 0; i < 8 && a.fight() == null; i++) {
                sleep(500);
                int all = creatures(a), ours = a.on((store, ref, w) -> a.foot() == null ? -1 : a.foot().bodies());
                if (a.fight() != null || ours < 0 || all <= ours) continue;
                fault("%s: %d creatures stand there and %d are ours: %s", to, all, ours, a.on((store, ref, w) -> Own.others(store)));
                break;
            }
            say("%s: %d creatures", to, creatures(a));
        }
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    private static int creatures(Guest a) {
        return a.on((store, ref, w) -> Own.others(store).entrySet().stream().filter(e -> e.getKey().startsWith("creature ")).mapToInt(Map.Entry::getValue).sum());
    }

    // ================================================================================= something breaks

    /** What nobody has thought of breaks in a tick, in a fight, in the land itself, or a creature is not in the game: he is home with his things or plays on, and the journey is saved. */
    private void broken() {
        Guest a = new Guest(15, "Unlucky");
        a.comes();
        a.dresses();
        say("the ground at the gate takes nobody at all");
        Battle.refused = 100_000;
        a.says("rpg journey new 7");
        waits(() -> a.world() != null && !a.world().getName().equals(a.home), 60);
        a.isHome("nobody could be brought in");
        say("the ground at the gate takes nobody yet");
        Battle.refused = 8;
        if (!a.sets("rpg journey new 7")) return;
        if (a.on((store, ref, w) -> a.foot().band.members.stream().filter(BattleUnit::live).count()) != 4) fault("the band is not whole at the gate: %s", a.where());
        for (Moment m : new Moment[]{Moment.GATE, Moment.FIGHT_TURN, Moment.PICK}) {
            String when = "broken at " + m;
            a.hands.quick = m != Moment.FIGHT_TURN;
            if (!a.plays(200, m.now)) {
                fault("never came to %s: %s", m, a.where());
                break;
            }
            if (m == Moment.PICK) {
                a.on((store, ref, w) -> {               // the question is lost between two steps
                    a.foot().asking = null;
                    a.foot().state = OnFoot.State.WALK;
                    return null;
                });
                if (!waits(() -> a.foot() != null && a.foot().state == OnFoot.State.ASK && a.foot().asking != null, 12)) fault("a question that is lost is never asked again: %s", a.where());
            }
            String before = a.save();
            Runnable breaks = () -> {
                throw new IllegalStateException("(a trial)");
            };
            if (a.fight() != null) a.fight().trouble = breaks;
            else a.foot().trouble = breaks;
            if (!waits(() -> a.foot() == null && a.fight() == null, 12)) {
                fault("%s: he stands before it for ever: %s", when, a.where());
                return;
            }
            a.isHome(when);
            if (before == null || !same(before).equals(same(a.save()))) fault("%s: the journey is not saved as it was", when);
            if (!a.reminded()) fault("%s: nobody tells him: %s", when, a.bot.chat);
            if (!a.sets("rpg journey")) return;
        }
        a.hands.quick = false;
        if (a.plays(200, Moment.FIGHT_TURN.now)) {
            say("the rules of a fight break at his order");
            a.on((store, ref, w) -> {
                for (BattleUnit u : a.fight().all()) u.unit.kit = null;
                return null;
            });
            for (int i = 0; i < 60 && a.fight() != null; i++) {
                a.bot.presses(RpgPlugin.INPUT + "Cell" + (Deck.GUARD + 1));
                sleep(200);
                a.bot.clicks(true, 0f, 0f, a.slot());
                sleep(300);
            }
            if (!waits(() -> a.fight() == null && a.foot() == null, 5)) {
                fault("a fight whose rules are broken stands for ever: %s", a.where());
                return;
            }
            a.isHome("a fight whose rules broke");
            if (!a.sets("rpg journey")) return;
        }
        a.hands.quick = true;
        a.goesOn("after all that broke", 1, 200);
        a.says("rpg journey back");
        a.isHome("home after all that broke");
        a.turns();
        a.says("rpg fight 7");
        waits(() -> a.fight() != null && a.fight().state == Battle.State.CHOOSING, 20);
        if (a.fight() != null) a.fight().trouble = () -> {
            throw new IllegalStateException("(a trial)");
        };
        if (!waits(() -> a.fight() == null, 12)) fault("a broken fight at home stands for ever");
        a.isHome("after a broken fight at home");
        say("a land without a road");
        Realm.endless = false;
        a.says("rpg journey night 1 2 7");
        waits(() -> a.world() != null && !a.world().getName().equals(a.home), 60);
        a.isHome("a land without a road");
        Realm.endless = true;
        long was = a.save() == null ? -1 : landSeed(a.save());
        if (was < 0) fault("a land without a road: nothing is saved");
        else if (a.sets("rpg journey")) {
            say("the same journey in a land from seed %d", landSeed(a.save()));
            a.goesOn("in another land", 1, 90);
            a.says("rpg journey back");
            a.isHome("home from another land");
        }
        say("creatures the game does not know");
        nobodyKnows();
        if (!a.sets("rpg journey new 9")) return;
        a.hands.quick = false;
        for (int i = 0; i < 3; i++) a.goesOn("among creatures the game does not know", 1, 200);
        a.says("rpg journey back");
        a.isHome("at the end");
        landsGone("at the end");
    }

    /** From now on the game knows none of our enemies: half of them have no look, the others a role that is not there. */
    private void nobodyKnows() {
        dev.fragment.rpg.world.Look look = plugin.look();
        for (String n : new ArrayList<>(look.unitNames())) {
            dev.fragment.rpg.world.Look.UnitLook l = look.unit(n);
            if (n.hashCode() % 2 == 0) look.looks(n, null);
            else look.looks(n, new dev.fragment.rpg.world.Look.UnitLook("Nobody_Knows_This", null, l.clips(), l.sounds(), l.downMs(), l.box()));
        }
    }

    private static long landSeed(String save) {
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("\"landSeed\":\"(\\d+)\"").matcher(save);
        return m.find() ? Long.parseLong(m.group(1)) : -1;
    }

    // ================================================================================= a journey saved by an older version

    /** Every save in a folder (trial old /a/folder: journeys/&lt;player&gt;.json files, whatever their names) is gone on with: each stands where it was and leads on. */
    private void old() throws Exception {
        if (words.length == 0) throw new Ends("say where the old saves lie");
        List<Path> all;
        try (var in = Files.list(Path.of(words[0]))) {
            all = in.filter(f -> f.toString().endsWith(".json")).sorted().toList();
        }
        Guest a = new Guest(16, "Veteran");
        a.comes();
        a.dresses();
        a.hands.quick = true;
        a.hands.pace = 2;
        for (Path f : all) {
            String when = "the save " + f.getFileName();
            Path to = Hotbars.dir.resolve("journeys").resolve(a.id + ".json");
            Files.createDirectories(to.getParent());
            Files.copy(f, to, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            com.google.gson.JsonObject o = com.google.gson.JsonParser.parseString(Files.readString(f)).getAsJsonObject();
            String had = o.get("version").getAsString() + ", step " + (o.getAsJsonObject("journey").has("step") ? o.getAsJsonObject("journey").get("step") : "?") + ", at " + (o.getAsJsonObject("journey").has("at") ? o.getAsJsonObject("journey").get("at") : "?");
            if (!a.sets("rpg journey")) {
                fault("%s (%s) cannot be gone on with", when, had);
                Files.deleteIfExists(to);
                a.isHome(when);
                continue;
            }
            say("%s (%s): now %s", when, had, a.where());
            a.sane(when);
            a.goesOn(when, 1, 200);
            a.says("rpg journey back");
            a.isHome(when);
        }
        landsGone("at the end");
    }

    // ================================================================================= the server dies, or is stopped

    private Path notes() {
        return Hotbars.dir.resolve("trial.properties");
    }

    private void writes(Guest a, String... more) throws Exception {
        Properties p = new Properties();
        for (Map.Entry<String, String> e : a.own.entrySet()) p.setProperty("own." + e.getKey(), e.getValue());
        for (Map.Entry<String, Integer> e : a.others.entrySet()) p.setProperty("other." + e.getKey(), String.valueOf(e.getValue()));
        p.setProperty("home", a.home);
        p.setProperty("stood", a.stood.x + " " + a.stood.y + " " + a.stood.z);
        for (int i = 0; i + 1 < more.length; i += 2) if (more[i + 1] != null) p.setProperty(more[i], more[i + 1]);
        try (var out = Files.newBufferedWriter(notes())) {
            p.store(out, null);
        }
    }

    private Properties reads(Guest a) throws Exception {
        Properties p = new Properties();
        try (var in = Files.newBufferedReader(notes())) {
            p.load(in);
        }
        a.own = new TreeMap<>();
        a.others = new TreeMap<>();
        for (String k : p.stringPropertyNames()) {
            if (k.startsWith("own.")) a.own.put(k.substring(4), p.getProperty(k));
            if (k.startsWith("other.")) a.others.put(k.substring(6), Integer.valueOf(p.getProperty(k)));
        }
        a.home = p.getProperty("home");
        String[] at = p.getProperty("stood").split(" ");
        a.stood = new Vector3d(Double.parseDouble(at[0]), Double.parseDouble(at[1]), Double.parseDouble(at[2]));
        return p;
    }

    /** The moments a server dies at, one a start; then it starts again on the same world. The tool that started it does the killing (it reads this word in the log). */
    private void crashes() throws Exception {
        ends(End.DIES);
    }

    /** The same with a server that is stopped in good order, he still in it. */
    private void stops() throws Exception {
        ends(End.STOPS);
    }

    /** The same as the game's own menu does it: he leaves, and a server with nobody left in it stops at once. */
    private void leaves() throws Exception {
        ends(End.LEAVES);
    }

    private enum End {
        DIES("the server died"), STOPS("the server stopped"), LEAVES("he left the game");

        final String says;

        End(String says) {
            this.says = says;
        }
    }

    private static final Moment[] DEATHS = {Moment.GATE, Moment.FIGHT_BEGINS, Moment.FIGHT_TURN, Moment.PLACE, Moment.FIRE, Moment.PICK, Moment.FREE};

    private void ends(End how) throws Exception {
        Guest a = new Guest(2, how == End.DIES ? "Crasher" : how == End.STOPS ? "Stopper" : "Leaver");
        a.comes();
        if (again == 0) a.dresses();
        else {
            Properties p = reads(a);
            String when = p.getProperty("when"), before = p.getProperty("save");
            a.isHome(when);
            landsGone(when);
            if (p.getProperty("fight") == null) {
                if (before == null) fault("%s: no journey is saved", when);
                else if (!same(before).equals(same(a.save()))) fault("%s: the saved journey is another now", when);
                if (!a.reminded()) fault("%s: nobody tells him that his journey is saved: %s", when, a.bot.chat);
                if (a.sets("rpg journey") && before != null && !waits(() -> same(before).equals(same(a.save())), 3)) {
                    say("saved before: %s", before);
                    say("saved after: %s", a.save());
                    fault("%s: it does not go on where it was: now %s", when, a.where());
                }
            }
        }
        // trial crash 7 3: only the first three moments, then the two at home
        int moments = words.length > 1 ? Math.min(DEATHS.length, Integer.parseInt(words[1])) : DEATHS.length;
        if (again >= moments + 2) {
            a.says("rpg journey back");
            a.isHome("at the end");
            return;
        }
        if (again >= moments) {           // a fight that stands by itself, in his own world: in it, and just after it
            if (a.foot() != null) {
                a.says("rpg journey back");
                a.isHome("home before the fight");
            }
            a.turns();
            for (int i = 0; i < 40 && a.fight() == null; i++) {
                a.says("rpg fight 7");
                sleep(1500);
            }
            if (a.fight() == null) throw new Ends("no fight began");
            waits(() -> a.fight() == null || a.fight().state == Battle.State.CHOOSING, 30);
            boolean over = again > moments;
            if (over) a.says("rpg stop");
            writes(a, "fight", "yes", "when", how.says + (over ? " just after a fight at home" : " in a fight at home"));
            end(a, how);
            return;
        }
        Moment m = DEATHS[again];
        a.hands.quick = m != Moment.FIGHT_TURN;
        if (again == 0 && !a.sets("rpg journey new " + (words.length > 0 ? words[0] : "7"))) return;
        if (!a.plays(200, (o, b) -> m.now.is(o, b))) {
            fault("never came to %s: %s", m, a.where());
            return;
        }
        writes(a, "save", a.save(), "when", how.says + " at " + m);
        say("at %s: %s", m, a.where());
        end(a, how);
    }

    private void end(Guest a, End how) {
        if (how == End.DIES) say("KILL AND START AGAIN");
        else {
            say("STOP AND START AGAIN");
            if (how == End.LEAVES) {
                a.goes();
                waits(() -> Universe.get().getPlayer(a.id) == null, 5);
            }
            HytaleServer.get().shutdownServer();
        }
        sleep(120_000);
    }

    // ================================================================================= he loses, and he wins

    /** A fight lost: the band is up again at the gate or at last night's fire and he with it, and the same stop can be tried again. */
    private void lost(Guest a, String when) {
        a.hands.loses = true;
        int left = a.foot().journey.lossesLeft();
        boolean came = a.plays(240, (o, b) -> o == null || o.journey.step() == Journey.Step.OVER || o.journey.lossesLeft() < left && o.state != OnFoot.State.FIGHT);
        a.hands.loses = false;
        if (!came) {
            fault("%s: the fight never ended: %s", when, a.where());
            return;
        }
        OnFoot o = a.foot();
        if (o == null || o.journey.step() == Journey.Step.OVER) return;
        sleep(2500);
        a.sane(when);
        String is = a.on((store, ref, w) -> {
            Vector3d at = store.getComponent(ref, TransformComponent.getComponentType()).getPosition();
            Vector3d fire = o.realm.clearings().get(o.startClearing()).middle();
            StringBuilder b = new StringBuilder();
            if (OnFoot.flat(new Vector3d(at), fire) > 14) b.append(String.format("he stands %.0f blocks from where the band carried him; ", OnFoot.flat(new Vector3d(at), fire)));
            for (BattleUnit u : o.band.members) if (u.unit.hp <= 0) b.append(u.unit.name).append(" still lies there; ");
            return b.toString();
        });
        if (!is.isEmpty()) fault("%s: %s", when, is);
        say("%s: carried back, %s, %d losses left", when, a.where(), o.journey.lossesLeft());
    }

    private void loses() {
        Guest a = new Guest(3, "Loser");
        a.comes();
        a.dresses();
        a.hands.pace = 2;
        if (!a.sets("rpg journey new 7")) return;
        lost(a, "lost at the first stop");
        a.goesOn("after the first loss", 2, 120);
        a.says("rpg journey jump 1 2 3 7");         // far from the fire: the day's last fight
        sleep(500);
        lost(a, "lost far from the fire");
        a.goesOn("after a loss far away", 2, 200);
        lost(a, "lost for the second time");
        if (a.foot() == null || a.foot().journey.step() != Journey.Step.OVER) fault("two fights are lost and the journey is not over: %s", a.where());
        if (!waits(() -> a.foot() == null, 40)) fault("the page of the end never goes: %s", a.where());
        fromIsland(a, "home after the lost journey");
        a.isHome("home after the lost journey");
        if (a.save() != null) fault("a journey that is over is still saved");
        landsGone("home after the lost journey");
        if (a.sets("rpg journey")) {
            if (a.foot().journey.where().passed() != 0) fault("the next journey does not begin at its beginning: %s", a.where());
            a.goesOn("the journey after a lost one", 1, 90);
            a.says("rpg journey back");
            a.isHome("at the end");
        }
    }

    /** A band that has had its first night and loses the next day's first fight is carried back to that night's fire: it is found, and they get up round it (Between.carried). */
    private void firelit() {
        Guest a = new Guest(41, "Kneeler");
        a.comes();
        a.dresses();
        a.hands.pace = 2;
        if (!a.sets("rpg journey night 1 1 7")) return;
        lost(a, "lost the day after a night");
        OnFoot o = a.foot();
        if (o == null) return;
        Vector3d ember = o.between.ember;
        if (ember == null) fault("they are carried back to last night's camp, and no fire of it is found: %s", a.where());
        else {
            String is = a.on((store, ref, w) -> {
                StringBuilder b = new StringBuilder();
                for (int i = 0; i < o.band.members.size(); i++) {
                    double d = OnFoot.flat(o.band.members.get(i).pos, ember);
                    if (i != o.band.mine && d > 5) b.append(String.format("%s is %.0f blocks from it; ", o.name(i), d));
                }
                return b.toString();
            });
            if (!is.isEmpty()) fault("they are carried back to the fire: %s", is);
            say("they get up round the fire at %.0f %.0f", ember.x, ember.z);
        }
        a.goesOn("after they have got up", 1, 120);
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    /**
     * Nobody talks who was not asked (Angel, Dec 25). At the gate they stand with their names and what they are, he goes to them, they come along; from there over a fight to
     * the next stop not one line is said, and nothing waits for one. At the fire whoever he stands before says one line when he presses F, and nobody else says any. With
     * /rpg voice on the gate talks as it did.
     */
    private void silent() {
        Guest a = new Guest(43, "Listener");
        a.comes();
        a.dresses();
        a.hands.pace = 2;
        String seed = words.length > 0 ? words[0] : "7";
        List<String> heard = new ArrayList<>(), signs = new ArrayList<>();
        Runnable listens = () -> {
            Speech s = Speech.get(a.id);
            dev.fragment.rpg.stage.Voice.Said on = s == null ? null : s.speaks(System.currentTimeMillis());
            String line = on == null ? null : on.by() + ": " + on.text();
            if (line != null && !line.equals(heard.isEmpty() ? null : heard.getLast())) heard.add(line);
        };
        if (!a.sets("rpg journey new " + seed)) return;
        long began = System.currentTimeMillis();
        boolean met = a.plays(60, (o, b) -> {
            listens.run();
            if (o == null) return false;
            if (signs.isEmpty() && o.at() != null) for (BattleUnit u : o.band.members) if (!u.player) signs.add(String.valueOf(u.sign));
            return o.at() != null && o.ear.goal(o) == null;
        });
        if (!met) fault("the band never comes together at the gate: %s", a.where());
        say("together %.1f s after he stood there; over them stood %s", (System.currentTimeMillis() - began) / 1000.0, signs);
        for (String s : signs) if (!s.contains(", ")) fault("at the gate somebody has no more than \"%s\" over them", s);
        if (!a.plays(240, (o, b) -> {
            listens.run();
            return o == null || o.journey.where().passed() >= 2 && o.state == OnFoot.State.WALK;
        })) fault("two stops on foot are not passed: %s", a.where());
        if (!heard.isEmpty()) fault("somebody spoke unasked: %s", heard);
        else say("not a word up to %s", a.where());
        a.says("rpg journey back");
        a.isHome("after the silent road");
        if (!a.sets("rpg journey night 1 1 " + seed)) return;
        if (!a.plays(120, (o, b) -> {
            listens.run();
            return o != null && o.state == OnFoot.State.WALK && o.journey.step() == Journey.Step.NIGHT && o.byFire() && o.at() != null;
        })) {
            fault("he never comes to the fire: %s", a.where());
            return;
        }
        sleep(4000);                        // they find their seats
        a.on((store, ref, w) -> {
            listens.run();
            return null;
        });
        if (!heard.isEmpty()) fault("somebody spoke unasked before he said a word: %s", heard);
        OnFoot o = a.foot();
        Set<Integer> asked = new java.util.HashSet<>();
        for (int seat = 0; seat < o.band.members.size(); seat++) {
            if (seat == o.band.mine) continue;
            BattleUnit u = o.band.members.get(seat);
            for (int i = 0; i < 400 && a.on((store, ref, w) -> OnFoot.flat(o.band.members.get(o.band.mine).pos, u.pos)) > 1.4 && a.steps(new Vector3d(u.pos), 4, false, false); i++) sleep(50);
            sleep(150);
            int before = a.on((store, ref, w) -> o.friend(o.band.members.get(o.band.mine).pos));
            if (before < 0) {
                say("nobody to ask beside %s (something to do is nearer)", u.shown());
                continue;
            }
            heard.clear();
            a.bot.presses(RpgPlugin.INPUT + "Use");
            for (int i = 0; i < 60; i++) {
                sleep(50);
                a.on((store, ref, w) -> {
                    listens.run();
                    return null;
                });
            }
            String who = o.name(before);
            if (heard.size() != 1 || !heard.getFirst().startsWith(who + ": ")) fault("F before %s: heard %s", who, heard);
            else if (heard.getFirst().length() > who.length() + 2 + 60) fault("%s says more than a line: %s", who, heard);
            else say("F before %s: %s", who, heard.getFirst());
            asked.add(before);
            sleep(2500);
        }
        if (asked.isEmpty()) fault("nobody at the fire can be asked: %s", a.where());
        heard.clear();
        for (int i = 0; i < 160; i++) {     // and then nobody goes on by himself
            sleep(50);
            a.on((store, ref, w) -> {
                listens.run();
                return null;
            });
        }
        if (!heard.isEmpty()) fault("somebody goes on unasked: %s", heard);
        a.says("rpg journey back");
        a.isHome("after the fire");
        say("asks for the voices: %s", a.says("rpg voice on"));
        heard.clear();
        if (!a.sets("rpg journey new " + seed)) return;
        a.plays(40, (o2, b) -> {
            listens.run();
            return heard.size() >= 3;
        });
        if (heard.size() < 3) fault("with /rpg voice on the gate says only %s", heard);
        else say("with the voices on: %s", heard);
        say("and off again: %s", a.says("rpg voice off"));
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    private void wins() {
        Guest a = new Guest(4, "Winner");
        a.comes();
        a.dresses();
        a.hands.pace = 2;
        if (!a.sets("rpg journey jump 3 4 1 " + (words.length > 0 ? words[0] : "11"))) return;
        if (!a.plays(300, (o, b) -> o == null || o.journey.step() == Journey.Step.OVER)) fault("the last fight never ended the journey: %s", a.where());
        else if (a.foot() != null && !a.foot().journey.end().won()) fault("the last boss fell and the journey is not won");
        if (!waits(() -> a.foot() == null || a.foot().between.ending(), 30) || a.foot() == null) {
            fault("the last gate never stood: %s", a.where());
        } else {
            for (int i = 0; i < 6; i++) {                               // (the band stands before it, each in a place of their own, all the time it is looked at)
                sleep(700);
                String wrong = a.foot() == null ? null : a.on((store, ref, w) -> a.foot() == null ? null : a.foot().crowd());
                if (wrong == null) continue;
                fault("before the last gate: %s", wrong);
                break;
            }
        }
        if (!waits(() -> a.foot() == null, 60)) fault("the page of the end never goes: %s", a.where());
        fromIsland(a, "home after the won journey");
        a.isHome("home after the won journey");
        if (a.save() != null) fault("a journey that is won is still saved");
        landsGone("home after the won journey");
    }

    /** A journey that has come to its end leads to the island, where home is open; from there he asks his way back. */
    private void fromIsland(Guest a, String when) {
        if (!Homes.on() || !a.onIsland(when)) return;
        a.says("rpg home back");
    }

    /** The server lets him go, and the world he was in goes with him: nobody's client is back sooner, and the game sends away whoever comes while it shuts that world. */
    private void letGo(Guest a, String when) {
        if (!waits(() -> Universe.get().getPlayer(a.id) == null, 10)) fault("%s: the server keeps him", when);
        if (!waits(() -> Universe.get().getWorlds().keySet().stream().noneMatch(n -> n.startsWith("instance-")), 30)) say("%s: a world of ours still stands", when);
    }

    // ================================================================================= home, the island between two journeys

    /** He goes there and back, quits there, fights there, falls off it, asks for two things at once, walks out through its gate and comes back to it: each time everything is his again. */
    private void island() {
        Guest a = new Guest(21, "Islander");
        a.comes();
        a.dresses();
        com.hypixel.hytale.server.core.permissions.PermissionsModule.get().addUserPermission(a.id, Set.of("*"));
        a.hands.quick = true;
        a.hands.pace = 2;
        if (!a.goesHome("there")) return;
        a.says("rpg home back");
        a.isHome("back from the island");

        say("he quits there");
        for (int again = 0; again < 2; again++) {
            if (!a.goesHome("there to quit")) return;
            a.goes();
            letGo(a, "quit on the island");
            a.comes();
            a.isHome("quit on the island");
        }

        say("he falls off it, and presses everything there");
        if (!a.goesHome("there to fall")) return;
        synchronized (a.bot.at) {
            a.bot.at.set(40, HomeBlocks.GROUND - Home.DEEP - 10, 40);
        }
        a.bot.move(new MovementStates(), null);
        if (!waits(() -> a.on((store, ref, w) -> store.getComponent(ref, TransformComponent.getComponentType()).getPosition().y > HomeBlocks.GROUND - 2), 8)) fault("he fell off the island and falls for ever");
        for (String key : new String[]{"Use", "Cell1", "Cell6", "Skip"}) {
            a.bot.presses(RpgPlugin.INPUT + key);
            sleep(150);
        }
        a.bot.clicks(true, 0f, 0f, a.slot());
        sleep(500);
        a.onIsland("after a fall");

        say("a fight there: %s", a.says("rpg fight 7"));
        waits(() -> a.fight() != null && a.fight().state == Battle.State.CHOOSING, 15);
        say("he goes back in the middle of it (%s): %s", a.where(), a.says("rpg home back"));
        if (!waits(() -> a.fight() == null, 12)) fault("a fight begun on the island goes on without him: %s", a.where());
        a.isHome("left the island in the middle of a fight");

        say("out through its gate, and back");
        if (!a.goesHome("there to set off") || !a.walksOut("the gate")) return;
        if (!waits(() -> a.foot() != null && a.foot().band.members.size() == 4, 120)) {
            fault("out through the gate and no journey began: he is in %s and was told %s", a.world() == null ? "no world" : a.world().getName(), a.bot.chat);
            return;
        }
        a.goesOn("a journey begun at the gate", 1, 150);
        a.says("rpg journey back");
        a.onIsland("back from a journey begun at the gate");
        a.says("rpg home back");
        a.isHome("home from the island after a journey");

        say("he quits on a journey begun at the gate");
        if (!a.goesHome("there to go on") || !a.walksOut("the gate again")) return;
        waits(() -> a.foot() != null && a.foot().band.members.size() == 4, 120);
        String before = a.save();
        a.goes();
        letGo(a, "quit on a journey begun at the gate");
        a.comes();
        a.isHome("quit on a journey begun at the gate");
        if (before == null || !same(before).equals(same(a.save()))) fault("quit on a journey begun at the gate: it is not saved as it was");

        say("he quits on the island while the land is being made");
        if (!a.goesHome("there to quit while a land is made") || !a.walksOut("the gate a third time")) return;
        sleep(800);
        a.goes();
        letGo(a, "quit on the island while the land was being made");
        a.comes();
        a.isHome("quit on the island while the land was being made");
        waits(() -> !Journeys.waits(a.id), 60);
        landsGone("quit on the island while the land was being made");

        say("two things at once");
        String[][] two = {{"rpg home", "rpg home"}, {"rpg home", "rpg journey"}, {"rpg journey", "rpg home"}, {"rpg home", "rpg fight 7"}, {"rpg fight 7", "rpg home"}, {"rpg home", "rpg walk"}, {"rpg walk", "rpg home"}, {"rpg home", "rpg run new"}, {"rpg home", "rpg stop"}};
        for (String[] t : two) for (double after : new double[]{0, 2}) {
            String when = "/" + t[0] + ", then /" + t[1] + (after > 0 ? " " + after + " s later" : "");
            List<String> one = a.says(t[0]);
            sleep((long) (after * 1000));
            List<String> other = a.says(t[1]);
            waits(() -> !Journeys.waits(a.id), 60);
            sleep(5000);
            say("%s: %s | %s | then %s in %s", when, one, other, a.where(), a.world() == null ? "no world" : a.world().getName().replaceAll("-[0-9a-f-]{36}$", ""));
            if (a.foot() != null) a.sane(when);
            puts(a);
        }
        say("he thinks better of it, twice: %s | %s | %s", a.says("rpg journey"), a.says("rpg journey back"), a.says("rpg journey"));
        if (!waits(() -> a.foot() != null, 90)) fault("he goes after all, and no land comes");
        puts(a);
        landsGone("at the end");
    }

    /** The beginning of a journey from a seed (trial walk 33980 3: three steps of it), for a land somebody did not get on in: where he stood and where they waited. */
    private void walks() {
        Guest a = new Guest(22, "Walker");
        a.comes();
        a.dresses();
        a.hands.pace = 2;
        long seed = words.length > 0 ? Long.parseLong(words[0]) : 7;
        if (words.length > 2) {                         // trial walk 33980 3 eating bold: the same land (its seed is the low 16 bits), and the first ones are found at just that
            long from = seed;
            for (int k = 0; k < 4000 && !words[2].equals(Journeys.fresh(seed).ahead().doing()); k++) seed = from + 65536L * k;
        }
        if (words.length > 3 && words[3].equals("bold")) a.hands.meets = 1;
        if (!a.sets("rpg journey new " + seed)) return;
        for (int i = 1, n = words.length > 1 ? Integer.parseInt(words[1]) : 3; i <= n && a.foot() != null; i++) {
            if (a.goesOn("step " + i, 1, 90)) say("step %d: %s", i, a.where());
            else {
                say("%s", a.<String>on((store, ref, w) -> {
                    OnFoot o = a.foot();
                    Site s = o.at();
                    StringBuilder b = new StringBuilder((o.waits() ? "they stand; " : "nobody stands there; ") + (o.cursor() ? "a page is open; " : "") + "he stands at " + store.getComponent(ref, TransformComponent.getComponentType()).getPosition());
                    if (s != null) b.append(", the fight's middle ").append(s.fightAt());
                    if (s != null) for (Spot f : s.foes()) b.append(", one waits at ").append(f.at());
                    return b.toString();
                }));
                break;
            }
        }
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    // ================================================================================= he looks into his bag

    /** In the middle of a journey and of a fight he moves his own things into the hotbar that is not his, and ours into his bag, and throws some away. */
    private void bag() {
        Guest a = new Guest(5, "Packer");
        a.comes();
        a.dresses();
        a.bot.sends(new MoveItemStack(InventoryComponent.STORAGE_SECTION_ID, 4, 12, InventoryComponent.HOTBAR_SECTION_ID, 4));
        sleep(400);
        if (a.on((store, ref, w) -> Own.differs(a.own, Own.of(store, ref))).isEmpty()) fault("this trial cannot move an item even at home: it proves nothing");
        a.bot.sends(new MoveItemStack(InventoryComponent.HOTBAR_SECTION_ID, 4, 12, InventoryComponent.STORAGE_SECTION_ID, 4));
        sleep(400);
        a.isHome("before the journey");
        if (!a.sets("rpg journey new 7")) return;
        for (Moment m : new Moment[]{Moment.GATE, Moment.FIGHT_TURN, Moment.PICK, Moment.FORK}) {
            a.hands.quick = m != Moment.FIGHT_TURN;
            if (!a.plays(120, m.now)) {
                fault("never came to %s: %s", m, a.where());
                break;
            }
            a.bot.sends(new MoveItemStack(InventoryComponent.STORAGE_SECTION_ID, 4, 12, InventoryComponent.HOTBAR_SECTION_ID, 4));
            a.bot.sends(new MoveItemStack(InventoryComponent.HOTBAR_SECTION_ID, 0, 1, InventoryComponent.STORAGE_SECTION_ID, 9));
            a.bot.sends(new DropItemStack(InventoryComponent.HOTBAR_SECTION_ID, 1, 1));
            a.bot.sends(new MoveItemStack(InventoryComponent.UTILITY_SECTION_ID, 1, 1, InventoryComponent.HOTBAR_SECTION_ID, 6));
            sleep(500);
            say("at %s he digs in his bag: %s", m, a.on((store, ref, w) -> Own.of(store, ref).entrySet().stream().filter(e -> e.getKey().startsWith("storage") || e.getKey().startsWith("utility")).map(e -> e.getKey() + " " + e.getValue()).toList()));
        }
        a.says("rpg journey back");
        a.isHome("home with his bag");
        a.bot.sends(new MoveItemStack(InventoryComponent.STORAGE_SECTION_ID, 4, 12, InventoryComponent.HOTBAR_SECTION_ID, 4));
        sleep(400);
        if (a.on((store, ref, w) -> Own.differs(a.own, Own.of(store, ref))).isEmpty()) fault("home again he cannot move his own things any more");
        a.bot.sends(new MoveItemStack(InventoryComponent.HOTBAR_SECTION_ID, 4, 12, InventoryComponent.STORAGE_SECTION_ID, 4));
        sleep(400);
        say("the same with the bag left open (look.json walk.bag false)");
        plugin.look().walk("bag", false);
        try {
            if (!a.sets("rpg journey new 7")) return;
            for (Moment m : new Moment[]{Moment.GATE, Moment.FIGHT_TURN, Moment.PICK}) {
                a.hands.quick = m != Moment.FIGHT_TURN;
                if (!a.plays(120, m.now)) break;
                a.bot.sends(new MoveItemStack(InventoryComponent.STORAGE_SECTION_ID, 4, 5, InventoryComponent.HOTBAR_SECTION_ID, 4));
                a.bot.sends(new MoveItemStack(InventoryComponent.HOTBAR_SECTION_ID, 0, 1, InventoryComponent.STORAGE_SECTION_ID, 9));
                sleep(500);
            }
            a.says("rpg journey back");
            waits(() -> a.world() != null && a.world().getName().equals(a.home), 20);
            sleep(1500);
            int[] stones = {0};
            boolean kept = a.on((store, ref, w) -> {
                Map<String, String> is = Own.of(store, ref);
                for (Map.Entry<String, String> e : is.entrySet()) if (e.getValue().contains("Rock_Stone")) stones[0] += org.bson.BsonDocument.parse(e.getValue()).getInt32("Quantity").getValue();
                return a.own.entrySet().stream().filter(e -> e.getKey().startsWith("hotbar")).allMatch(e -> e.getValue().equals(is.get(e.getKey())));
            });
            if (!kept) fault("with the bag open his hotbar is not as it was");
            if (stones[0] != 12) fault("with the bag open he had 12 stones and has %d", stones[0]);
        } finally {
            plugin.look().walk("bag", true);
        }
    }

    // ================================================================================= he stands still, he walks back

    /** At every kind of moment he does nothing at all for a while (40 s, or as many as the first word says). */
    private void still() {
        Guest a = new Guest(6, "Dreamer");
        a.comes();
        a.dresses();
        if (!a.sets("rpg journey new " + (words.length > 1 ? words[1] : "7"))) return;
        int seconds = words.length > 0 ? Integer.parseInt(words[0]) : 40;
        Set<Moment> left = EnumSet.of(Moment.GATE, Moment.FIGHT_TURN, Moment.PICK, Moment.FREE, Moment.FORK, Moment.PLACE, Moment.QUESTION, Moment.EVENING, Moment.FIRE, Moment.STATION);
        while (!left.isEmpty()) {
            Moment[] at = {null};
            a.hands.quick = !left.contains(Moment.FIGHT_TURN);
            if (!a.plays(150, (o, b) -> {
                for (Moment m : left) if (at[0] == null && m.now.is(o, b)) at[0] = m;
                return at[0] != null || o == null;
            }) || at[0] == null) break;
            left.remove(at[0]);
            String was = a.where();
            int chat = a.bot.chat.size();
            long packets = a.bot.packets();
            sleep(1000L * seconds);
            say("stood still %d s at %s (%s): %d lines in the chat, %d packets a second", seconds, at[0], was, a.bot.chat.size() - chat, (a.bot.packets() - packets) / seconds);
            if (!a.where().equals(was) && at[0] != Moment.FIGHT_TURN) fault("nobody did anything, and it went from %s to %s", was, a.where());
            if (a.bot.chat.size() - chat > 3) fault("standing still at %s fills the chat: %s", at[0], a.bot.chat);
            a.sane("after standing still at " + at[0]);
        }
        for (Moment m : left) say("never came to %s", m);
        a.goesOn("after all that standing", 2, 150);
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    /** From every stop of a day he walks all the way back to the gate and beyond, and off into the wood; then on again. */
    private void back() {
        Guest a = new Guest(7, "Wanderer");
        a.comes();
        a.dresses();
        a.hands.pace = 2;
        if (!a.sets("rpg journey new 7")) return;
        for (int stop = 0; stop < 5; stop++) {
            int to = stop;
            if (!a.plays(200, (o, b) -> a.home(o) || o != null && o.state == OnFoot.State.WALK && o.journey.where().passed() >= to && o.at() != null)) {
                fault("never came to stop %d: %s", stop, a.where());
                break;
            }
            OnFoot o = a.foot();
            if (o == null) break;
            String when = "walking back from stop " + (stop + 1);
            List<Vector3d> path = new ArrayList<>();
            int here = a.on((store, ref, w) -> {
                Vector3d me = store.getComponent(ref, TransformComponent.getComponentType()).getPosition();
                int best = 0;
                for (int i = 0; i < o.realm.clearings().size(); i++) if (OnFoot.flat(new Vector3d(me), o.realm.clearings().get(i).middle()) < OnFoot.flat(new Vector3d(me), o.realm.clearings().get(best).middle())) best = i;
                return best;
            });
            for (int i = here - 1; i >= 0; i--) {
                List<Vector3d> leg = new ArrayList<>(o.realm.leg(i));
                java.util.Collections.reverse(leg);
                path.addAll(leg);
            }
            Clearing gate = o.realm.clearings().getFirst();
            path.add(gate.middle());
            path.add(new Vector3d(gate.middle().x + Math.sin(gate.yawOut()) * 60, gate.middle().y, gate.middle().z + Math.cos(gate.yawOut()) * 60));
            path.add(new Vector3d(gate.middle().x + Math.cos(gate.yawOut()) * 70, gate.middle().y, gate.middle().z - Math.sin(gate.yawOut()) * 70));
            long end = System.currentTimeMillis() + 60_000;
            for (Vector3d p : path) {
                long stuck = System.currentTimeMillis() + 6000;
                while (a.foot() == o && o.state == OnFoot.State.WALK && System.currentTimeMillis() < Math.min(end, stuck) && a.steps(p, 14, false, true)) sleep(40);
            }
            Vector3d at = a.on((store, ref, w) -> new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition()));
            say("%s: he got to %.0f %.0f %.0f, %.0f blocks from the gate, %s", when, at.x, at.y, at.z, OnFoot.flat(at, gate.middle()), a.where());
            sleep(1500);
            a.sane(when);
            if (!a.goesOn(when, 1, 240)) break;
        }
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    // ================================================================================= fights played by keys and clicks alone

    /** Three fights of a journey, every order a key and a click on a body as the picture shows it: each order is taken, and the fights end. */
    private void byHand() {
        Guest a = new Guest(21, "Player");
        Random r = new Random(words.length > 0 ? Long.parseLong(words[0]) : 3);
        a.comes();
        a.dresses();
        if (!a.sets("rpg journey new 7")) return;
        a.hands.pace = 2;
        a.hands.quick = true;
        for (int n = 1; n <= 3; n++) {
            if (!a.plays(200, (o, b) -> b != null && b.state == Battle.State.CHOOSING)) {
                fault("fight %d never asked him: %s", n, a.where());
                break;
            }
            Battle b = a.fight();
            int taken = 0, refused = 0, inARow = 0;
            long end = System.currentTimeMillis() + 420_000;
            while (a.fight() == b && System.currentTimeMillis() < end) {
                if (b.state != Battle.State.CHOOSING) {
                    sleep(50);
                    continue;
                }
                if (a.orders(r)) {
                    taken++;
                    inARow = 0;
                } else {
                    refused++;
                    if (++inARow == 40) fault("fight %d: forty orders in a row were not taken: %s", n, a.where());
                }
            }
            if (a.fight() == b) {
                fault("fight %d does not end by his orders: %d taken, %d not, round %d", n, taken, refused, b.roundNo);
                break;
            }
            say("fight %d: %d orders taken, %d not, %s in %d rounds", n, taken, refused, b.fight.result != null && b.fight.result.win ? "won" : "lost", b.fight.result == null ? -1 : b.fight.result.rounds);
        }
        a.goesOn("after fights by hand", 1, 200);
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    // ================================================================================= every key, everywhere

    /** Somebody who presses anything at any time, from a seed: trial monkey [seed] [minutes]. Every minute a good player takes over for a moment: the journey must still go on. */
    private void monkey() {
        long seed = words.length > 0 ? Long.parseLong(words[0]) : 1;
        double minutes = words.length > 1 ? Double.parseDouble(words[1]) : 10;
        Random r = new Random(seed);
        Guest a = new Guest(8, "Monkey");
        a.comes();
        a.dresses();
        if (!a.sets("rpg journey new " + seed)) return;
        long end = System.currentTimeMillis() + (long) (minutes * 60_000), good = System.currentTimeMillis() + 60_000;
        Vector3d to = null;
        int quits = 0, homes = 0, turns = 0, fights = 0;
        Battle last = null;
        String[] chatter = {"rpg speed 2", "rpg calm on", "rpg calm off", "rpg voice on", "rpg voice off", "rpg quiet", "rpg fight", "rpg run", "rpg walk", "rpg walk back", "rpg journey", "rpg stop hit", "rpg win", "rpg rules", "rpg check 5", "rpg stop", "rpg journey back"};
        while (System.currentTimeMillis() < end) {
            if (a.bot.closed != null) throw new Ends("sent away: " + a.bot.closed);
            OnFoot o = a.foot();
            if (o == null) {
                if (Journeys.waits(a.id)) {
                    sleep(200);
                    continue;
                }
                homes++;
                if (Checks.running(a.id) || a.fight() != null) a.says("rpg stop");
                waits(() -> a.world() != null, 15);
                if (a.world() != null && !a.world().getName().equals(a.home)) a.says("rpg walk back");
                a.isHome("home for the " + homes + ". time");
                if (!a.sets("rpg journey")) return;
                continue;
            }
            if (a.fight() != null && a.fight() != last) {
                last = a.fight();
                fights++;
            }
            if (System.currentTimeMillis() > good) {
                turns++;
                a.hands.quick = true;
                a.sane("after a minute of anything");
                if (!a.goesOn("after a minute of anything", 1, 200)) return;
                good = System.currentTimeMillis() + 60_000;
                continue;
            }
            int what = r.nextInt(1000);
            if (what < 380) {
                if (to == null || r.nextInt(25) == 0) {
                    Vector3d me = a.on((store, ref, w) -> new Vector3d(store.getComponent(ref, TransformComponent.getComponentType()).getPosition()));
                    double way = r.nextDouble() * Math.PI * 2, far = 5 + r.nextInt(50);
                    to = r.nextInt(3) == 0 && o.at() != null ? new Vector3d(o.at().fightAt()) : new Vector3d(me.x + Math.cos(way) * far, me.y, me.z + Math.sin(way) * far);
                }
                if (!a.steps(to, 3 + r.nextInt(8), r.nextInt(4) == 0, r.nextInt(3) == 0)) to = null;
            } else if (what < 600) a.bot.presses(RpgPlugin.INPUT + "Cell" + (1 + r.nextInt(9)));
            else if (what < 700) a.bot.presses(RpgPlugin.INPUT + "Use");
            else if (what < 800 && a.fight() != null) a.orders(r);
            else if (what < 880) a.bot.clicks(true, r.nextFloat() * 2 - 1, r.nextFloat() * 2 - 1, a.slot());
            else if (what < 930) a.bot.clicks(false, r.nextFloat() * 2 - 1, r.nextFloat() * 2 - 1, a.slot());
            else if (what < 965) a.on((store, ref, w) -> {        // (his client changes the slot by an interaction of its own, not by a packet of the inventory's)
                Hotbars.hotbar(store, ref).setActiveSlot((byte) r.nextInt(9), ref, store);
                return null;
            });
            else if (what < 985) a.bot.sends(new MoveItemStack(r.nextBoolean() ? InventoryComponent.STORAGE_SECTION_ID : InventoryComponent.HOTBAR_SECTION_ID, r.nextInt(9), 1 + r.nextInt(12), r.nextBoolean() ? InventoryComponent.STORAGE_SECTION_ID : InventoryComponent.HOTBAR_SECTION_ID, r.nextInt(9)));
            else if (what < 992) a.bot.sends(new DropItemStack(InventoryComponent.HOTBAR_SECTION_ID, r.nextInt(9), 1));
            else if (what < 998) {
                String line = chatter[r.nextInt(chatter.length)];
                say("types /%s at %s", line, a.where());
                a.says(line);
            } else {
                quits++;
                say("quits at %s", a.where());
                a.goes();
                sleep(r.nextInt(3000));
                a.comes();
                a.isHome("back after quitting");
                if (!a.sets("rpg journey")) return;
            }
            sleep(20 + r.nextInt(60));
        }
        say("%.0f minutes: %d quits, %d times home, %d fights begun, %d times it went on; at %s", minutes, quits, homes, fights, turns, a.where());
        if (a.foot() != null) a.says("rpg journey back");
        a.isHome("at the end");
        landsGone("at the end");
    }

    // ================================================================================= every word in the wrong place

    private static final String[] WORDS = {"rpg", "rpg fight", "rpg run", "rpg voice", "rpg win", "rpg skip 3", "rpg stop hit", "rpg check", "rpg check 5", "rpg check 7", "rpg check forms Fire Hawk", "rpg check 26 Fire Hawk", "rpg stage", "rpg stage solo",
            "rpg look", "rpg walk", "rpg walk nowhere", "rpg speed 3", "rpg speed 2", "rpg calm", "rpg calm off", "rpg rules", "rpg quiet", "rpg journey", "rpg journey jump 9 9 9", "rpg journey jump 2 1 1", "rpg journey nonsense", "rpg walk back", "rpg home", "rpg home back", "rpg home nonsense", "rpg stop", "rpg journey back"};

    /** Every word of /rpg, twice in a row, at home, on the road, in a question, in a fight and at the fire; by a player who is no tester, or (trial words admin) by one. */
    private void commands() {
        Guest a = new Guest(9, "Talker");
        a.comes();
        a.dresses();
        boolean admin = words.length > 0 && words[0].equals("admin");
        if (admin) com.hypixel.hytale.server.core.permissions.PermissionsModule.get().addUserPermission(a.id, Set.of("*"));
        int most = words.length > 1 ? Integer.parseInt(words[1]) : 99;           // trial words admin 5: only at home and at the first four moments
        for (Moment m : !admin ? new Moment[]{null, Moment.GATE, Moment.FIGHT_TURN}
                : new Moment[]{null, Moment.GATE, Moment.FIGHT_TURN, Moment.PICK, Moment.FREE, Moment.FIRE, Moment.FIGHT_BEGINS, Moment.PLACE, Moment.FORK, Moment.STATION}) {
            if (--most < 0) break;
            for (String line : WORDS) {
                if (m != null) {
                    if (a.foot() == null && !reaches(a, m)) return;
                    boolean there = a.plays(5, m.now);
                    if (!there && !reaches(a, m)) return;
                }
                String when = "/" + line + " " + (m == null ? "at home" : "at " + m);
                List<String> one = a.says(line), two = a.says(line);
                sleep(m == null ? 700 : 250);
                if (one.stream().anyMatch(s -> s.startsWith("{") && s.contains("rror"))) fault("%s: %s", when, one);
                if (m == null && a.fight() == null && !Checks.running(a.id) && !Journeys.waits(a.id) && a.foot() == null) {
                    waits(() -> a.world() != null && a.world().getName().equals(a.home), 3);
                    if (a.world() != null && a.world().getName().equals(a.home)) a.isHome(when);
                }
                say("%s: %s | %s | then %s", when, one, two, a.where());
                if (m == null) puts(a);
                else {
                    if (Checks.running(a.id)) {
                        fault("%s: a check runs in the middle of a journey", when);
                        a.says("rpg stop");
                    }
                    a.sane(when);
                }
            }
            if (m != null && a.foot() != null) a.goesOn("after every word at " + m, 1, 200);
        }
        if (a.foot() != null) a.says("rpg journey back");
        a.isHome("at the end");
        landsGone("at the end");
    }

    /** One word on the heels of another, while the first is still at work: whatever comes of it, he can walk, or he is at home with his things. */
    private void pairs() {
        Guest a = new Guest(20, "Hasty");
        a.comes();
        a.dresses();
        com.hypixel.hytale.server.core.permissions.PermissionsModule.get().addUserPermission(a.id, Set.of("*"));
        a.hands.quick = true;
        a.hands.pace = 2;
        String[][] all = {{"rpg journey", "rpg walk"}, {"rpg walk", "rpg journey"}, {"rpg journey", "rpg fight"}, {"rpg fight", "rpg journey"}, {"rpg journey", "rpg run new"}, {"rpg run new", "rpg journey"}, {"rpg journey", "rpg check 5"},
                {"rpg journey", "rpg stage solo"}, {"rpg journey", "rpg check 26 Fire Hawk"}, {"rpg journey", "rpg stop"}, {"rpg journey", "rpg journey back"}, {"rpg journey new 5", "rpg journey jump 2 1 1 5"}, {"rpg walk", "rpg walk back"}, {"rpg walk", "rpg fight"}, {"rpg walk", "rpg stop"}};
        for (String[] two : all) for (double after : new double[]{0, 4}) {
            String when = "/" + two[0] + ", then /" + two[1] + (after > 0 ? " " + after + " s later" : "");
            List<String> one = a.says(two[0]);
            sleep((long) (after * 1000));
            if (a.foot() != null && after > 0) say("%s: the first is done already", when);
            List<String> other = a.says(two[1]);
            waits(() -> !Journeys.waits(a.id), 60);
            sleep(6000);
            say("%s: %s | %s | then %s in %s", when, one, other, a.where(), a.world() == null ? "no world" : a.world().getName().replaceAll("-[0-9a-f-]{36}$", ""));
            if (a.foot() != null) {
                a.sane(when);
                a.goesOn(when, 1, 150);
            }
            if (Checks.running(a.id) && a.foot() != null) fault("%s: a check runs in the middle of a journey", when);
            puts(a);
            landsGone(when);
        }
    }

    /** Whatever a word at home began is ended again, as a player would. */
    private void puts(Guest a) {
        for (int i = 0; i < 3; i++) {
            waits(() -> !Journeys.waits(a.id), 60);
            sleep(300);
            if (a.foot() != null) a.says("rpg journey back");
            if (a.fight() != null || Checks.running(a.id)) a.says("rpg stop");
            if (a.world() != null && !a.world().getName().equals(a.home)) {
                a.says(Homes.of(a.world()) != null ? "rpg home back" : "rpg walk back");
                waits(() -> a.world() != null && a.world().getName().equals(a.home), 10);
            }
        }
        a.isHome("after it was ended");
    }

    private boolean reaches(Guest a, Moment m) {
        a.hands.quick = m != Moment.FIGHT_TURN;
        a.hands.pace = 2;
        if (a.foot() == null && !a.sets(m == Moment.EVENING || m == Moment.FIRE || m == Moment.STATION ? "rpg journey night 1 1 7" : m == Moment.PLACE ? "rpg journey jump 1 1 3 7" : m == Moment.FORK ? "rpg journey jump 1 1 2 7" : "rpg journey new 7")) return false;
        if (a.plays(150, m.now)) return true;
        fault("never came to %s: %s", m, a.where());
        return false;
    }

    // ================================================================================= everybody one can meet

    /** Every event with every answer, and every place both ways: a journey from a seed that has it there, to the end of that stop. trial meet [event or place]. */
    private void meets() {
        Guest a = new Guest(10, "Meeter");
        a.comes();
        a.dresses();
        a.hands.pace = 3;
        Map<String, long[]> where = new TreeMap<>();
        for (long seed = 1; seed < 400 && where.size() < 18; seed++) for (int land = 1; land <= 3; land++) for (int[] at : new int[][]{{3, 1}, {1, 3}}) {       // fifteen events, three places
            try {
                Journey j = Journeys.fresh(seed);
                j.jump(land, at[0], at[1]);
                if (j.step() != Journey.Step.WALK || j.ahead().id() == null) continue;
                where.putIfAbsent(j.ahead().kind().word + " " + j.ahead().id(), new long[]{land, at[0], at[1], seed});
            } catch (RuntimeException e) {
                fault("a jump to %d %d %d by seed %d breaks: %s", land, at[0], at[1], seed, e);
                return;
            }
        }
        say("met somewhere: %s", where.keySet());
        for (Map.Entry<String, long[]> e : where.entrySet()) {
            if (words.length > 0 && !e.getKey().contains(words[0])) continue;
            long[] w = e.getValue();
            int answers = 1;
            for (int i = 0; i < answers; i++) {
                String when = e.getKey() + ", answer " + (i + 1);
                a.hands.answer = i;
                String line = "rpg journey jump " + w[0] + " " + w[1] + " " + w[2] + " " + w[3];
                if (a.foot() != null && !a.foot().realm.land().equals(Lands.keys().get((int) w[0] - 1))) {
                    a.says("rpg journey back");
                    a.isHome(when);
                }
                if (a.foot() == null ? !a.sets(line) : a.says(line) == null) return;
                sleep(600);
                int[] n = {1};
                boolean event = e.getKey().startsWith("event");
                boolean is = a.plays(event ? 120 : 300, (o, b) -> {         // (four tunes sung back take a robot two minutes)
                    if (o == null) return true;
                    if (o.game() != null) n[0] = JourneyCheck.HOW.size();
                    if (event && o.state == OnFoot.State.ASK && o.journey.step() == Journey.Step.EVENT) n[0] = o.journey.event().answers().size();
                    return o.journey.where().passed() > (w[0] - 1) * 10 + stops(w[1]) + w[2] - 1 && o.state == OnFoot.State.WALK && o.at() != null;
                });
                answers = Math.max(answers, event ? n[0] : Math.max(2, n[0]));
                if (!is) {
                    fault("%s (/%s): it does not go on: %s", when, line, a.where());
                    a.says("rpg journey back");
                    a.isHome(when);
                    continue;
                }
                a.sane(when);
                say("%s: went on, %s", when, a.where());
            }
        }
        if (a.foot() != null) a.says("rpg journey back");
        a.isHome("at the end");
    }

    // ================================================================================= a place with a game of its own, left in the middle

    /**
     * The Singing Stones and the Lantern Fox: when the first tune is sung back, or the first gift dug up, and the next has begun, he quits, or goes home by
     * the command. He finds his own things, comes back to the same place with the first thing open, and plays it to its end.
     */
    private void games() {
        Guest a = new Guest(22, "Listener");
        a.comes();
        a.dresses();
        for (String seed : new String[]{"16", "10"}) for (boolean quits : new boolean[]{true, false}) {
            a.hands.answer = 0;
            a.hands.quick = true;
            a.hands.pace = 1;
            if (!a.sets("rpg journey jump 1 1 3 " + seed)) return;
            String[] what = {"?"};
            boolean came = a.plays(200, (o, b) -> {
                if (o == null || o.game() == null || o.state != OnFoot.State.WALK || o.journey.step() != Journey.Step.PLACE) return false;
                what[0] = o.journey.place().id();
                return o.journey.place().things().get(0).open();
            });
            String when = (quits ? "quit" : "home by the command") + " in the middle of " + what[0];
            if (!came) {
                fault("%s: it never came to that: %s", when, a.where());
                return;
            }
            sleep(1700);
            say("%s: %s", when, a.where());
            String before = a.save();
            if (quits) {
                a.goes();
                if (!waits(() -> Universe.get().getPlayer(a.id) == null, 10)) fault("%s: the server keeps him", when);
                if (!waits(() -> a.foot() == null, 5)) fault("%s: his journey goes on without him", when);
                landsGone(when);
                a.comes();
            } else a.says("rpg journey back");
            a.isHome(when);
            if (!a.sets("rpg journey")) return;
            if (before == null || !waits(() -> same(before).equals(same(a.save())), 3)) fault("%s: it does not go on where it was: %s, now %s", when, before, a.save());
            boolean[] open = {false};
            if (!a.plays(240, (o, b) -> {
                if (o != null && o.game() != null && o.journey.step() == Journey.Step.PLACE) open[0] |= o.journey.place().things().get(0).open() && !o.journey.place().things().get(2).open();
                return o != null && o.journey.where().passed() > 2 && o.state == OnFoot.State.WALK && o.at() != null;
            })) fault("%s: it does not go on to its end: %s", when, a.where());
            if (!open[0]) fault("%s: what was open is shut again", when);
            a.sane(when);
            say("%s: played on, now %s", when, a.where());
            a.says("rpg journey back");
            a.isHome(when + ", done");
        }
        landsGone("at the end");
    }

    private static long stops(long day) {
        return day == 1 ? 0 : day == 2 ? 3 : day == 3 ? 6 : 9;
    }

    // ================================================================================= every enemy

    /**
     * Every enemy of the three lands in a fight played to its end by all the band can do: trial foes (the new ones, /rpg rules foes on), trial foes off
     * (today's), trial foes unknown 6 (six fights in a game that knows none of them: every one, and whoever joins them, wears a stand-in's body).
     */
    private void foes() {
        boolean on = words.length == 0 || !words[0].equals("off");
        int most = words.length > 1 ? Integer.parseInt(words[1]) : 1000;
        if (words.length > 0 && words[0].equals("unknown")) nobodyKnows();
        String why = Switches.set("foes", on);
        if (why != null) throw new Ends(why);
        Guest a = new Guest(17, "Fighter");
        a.comes();
        a.dresses();
        a.hands.pace = 3;
        a.hands.quick = false;
        a.hands.whole = true;
        Map<Set<String>, long[]> packs = new LinkedHashMap<>();
        Set<String> all = new java.util.TreeSet<>();
        int[][] at = {{1, 1}, {2, 1}, {2, 3}, {3, 2}, {4, 1}};
        for (int land = 1; land <= 3; land++) for (long seed = 1; seed <= 120; seed++) for (int[] d : at) {
            Journey j = Journeys.fresh(seed);
            j.jump(land, d[0], d[1]);
            if (j.step() != Journey.Step.WALK || !j.ahead().kind().pack() || j.ahead().foes().isEmpty()) continue;
            Set<String> names = new java.util.TreeSet<>();
            for (dev.fragment.rpg.rules.Unit u : j.ahead().foes()) names.add(land + " " + u.name + (u.affix == null ? "" : ", " + u.affix.word));
            packs.putIfAbsent(names, new long[]{land, d[0], d[1], seed});
            all.addAll(names);
        }
        say("%d enemies to meet (rules foes %s): %s", all.size(), on ? "on" : "off", all);
        Set<String> left = new java.util.TreeSet<>(all);
        int won = 0, lost = 0;
        for (int land = 1; land <= 3; land++) while (true) {
            int in = land;
            Map.Entry<Set<String>, long[]> best = packs.entrySet().stream().filter(e -> e.getValue()[0] == in)
                    .max(java.util.Comparator.comparingLong(e -> e.getKey().stream().filter(left::contains).count())).orElse(null);
            if (best == null || best.getKey().stream().noneMatch(left::contains) || won + lost >= most) break;
            left.removeAll(best.getKey());
            long[] w = best.getValue();
            String line = "rpg journey jump " + w[0] + " " + w[1] + " " + w[2] + " " + w[3], when = best.getKey() + " (/" + line + ")";
            if (a.foot() != null && !a.foot().realm.land().equals(Lands.keys().get(land - 1))) {
                a.says("rpg journey back");
                a.isHome(when);
            }
            if (a.foot() == null ? !a.sets(line) : a.says(line) == null) return;
            sleep(500);
            if (!a.plays(90, (o, b) -> b != null && b.fight != null)) {
                fault("%s: the fight never begins: %s", when, a.where());
                continue;
            }
            Battle b = a.fight();
            long from = System.currentTimeMillis();
            if (!a.plays(600, (o, f) -> f != b)) {
                fault("%s: the fight does not end within ten minutes: %s, round %d", when, a.where(), b.roundNo);
                a.says("rpg journey back");
                a.isHome(when);
                continue;
            }
            boolean win = b.fight.over() && b.fight.result != null && b.fight.result.win;
            if (!b.fight.over()) fault("%s: the fight went away before it was over", when);
            if (win) won++;
            else lost++;
            say("%s: %s in %d rounds, %d s", best.getKey(), win ? "won" : "lost", b.fight.result == null ? -1 : b.fight.result.rounds, (System.currentTimeMillis() - from) / 1000);
            sleep(300);
            a.sane(when);
        }
        say("%d won, %d lost", won, lost);
        if (a.foot() != null) a.says("rpg journey back");
        a.isHome("at the end");
    }

    // ================================================================================= a part of the rules is turned on or off in the middle

    /** /rpg rules foes on (off), growth off (on) typed on a journey, at a question, in a fight, at the fire: he goes home, comes back, and it goes on. */
    private void switches() {
        Guest a = new Guest(19, "Switcher");
        a.comes();
        a.dresses();
        com.hypixel.hytale.server.core.permissions.PermissionsModule.get().addUserPermission(a.id, Set.of("*"));
        a.hands.pace = 2;
        String[] lines = {"rpg rules foes on", "rpg rules growth off", "rpg rules growth on", "rpg rules foes off", "rpg rules growth off", "rpg rules foes on", "rpg rules growth on", "rpg rules foes off"};
        Moment[] at = {Moment.GATE, Moment.PICK, Moment.FIGHT_TURN, Moment.FREE, Moment.FIRE};
        if (!a.sets("rpg journey new 7")) return;
        for (int i = 0; i < lines.length; i++) {
            Moment m = at[i % at.length];
            String when = "/" + lines[i] + " at " + m;
            a.hands.quick = m != Moment.FIGHT_TURN;
            if (!a.plays(240, (o, b) -> a.home(o) || o != null && m.now.is(o, b)) || a.foot() == null) {
                fault("%s: never came there: %s", when, a.where());
                if (a.foot() == null && !a.sets("rpg journey")) return;
                continue;
            }
            say("%s: %s", when, a.says(lines[i]));
            sleep(500);
            a.sane(when + ", staying");
            if (i % 2 == 1 && !a.goesOn(when + ", staying", 1, 240)) return;
            a.says("rpg journey back");
            a.isHome(when);
            if (!a.sets("rpg journey")) return;
            say("%s, home and back: %s", when, a.where());
            a.sane(when + ", home and back");
            if (!a.goesOn(when + ", home and back", 2, 240)) return;
        }
        a.says("rpg journey back");
        a.isHome("at the end");
    }

    // ================================================================================= two at once

    private void two() {
        Guest a = new Guest(11, "First"), b = new Guest(12, "Second");
        a.comes();
        a.dresses();
        b.comes();
        b.dresses();
        a.remembers();
        a.says("rpg journey new 7");
        if (!b.sets("rpg journey new 8") || !waits(() -> a.foot() != null, 60)) return;
        sleep(1000);
        long end = System.currentTimeMillis() + 60_000L * 4;
        boolean quit = false;
        while (System.currentTimeMillis() < end) {
            a.plays(1, (o, f) -> false);
            b.plays(1, (o, f) -> false);
            if (!quit && b.foot() != null && b.foot().journey.where().passed() >= 2) {
                quit = true;
                say("the second quits at %s, the first is at %s", b.where(), a.where());
                b.goes();
                sleep(500);
                if (a.foot() == null) fault("one quits, and the other's journey is gone");
                a.sane("while the other quits");
                b.comes();
                if (!b.sets("rpg journey")) return;
            }
        }
        say("after four minutes the first is at %s, the second at %s", a.where(), b.where());
        a.goesOn("the first of two", 1, 150);
        b.goesOn("the second of two", 1, 150);
        a.says("rpg journey back");
        b.sane("while the other goes home");
        b.says("rpg journey back");
        sleep(1500);
        a.isHome("the first at the end");
        b.isHome("the second at the end");
        landsGone("at the end");
    }
}
