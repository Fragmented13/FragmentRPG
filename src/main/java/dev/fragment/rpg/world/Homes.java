package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonParser;
import com.hypixel.hytale.builtin.instances.config.InstanceEntityConfig;
import com.hypixel.hytale.builtin.instances.config.InstanceWorldConfig;
import com.hypixel.hytale.builtin.instances.config.WorldReturnPoint;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.Base;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomePlan;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The homes that stand now, every player's record of runs on disk ({@code <data folder>/home/<uuid>.json}), and /rpg home. While it
 * is open (look.json, home.on; or what /rpg home on|off wrote down), a journey that ends leads here, and so does one that is put away
 * after it began at the gate. Shut, nothing of it is met but by a tester's /rpg home.
 */
final class Homes {
    private Homes() { }

    static Path dir;

    /** By the name of their world. */
    private static final Map<String, Home> OPEN = new ConcurrentHashMap<>();
    /** For whom one is being put up. */
    private static final Set<UUID> WAITING = ConcurrentHashMap.newKeySet();
    /** Whose home is made ahead of them, while the last page of their journey is read. */
    private static final Map<UUID, CompletableFuture<Home>> COMING = new ConcurrentHashMap<>();
    /** Who set off through the gate: they come back to it. */
    private static final Set<UUID> OUT = ConcurrentHashMap.newKeySet();
    private static volatile Boolean open;
    private static volatile HomePlan plan;

    // ------------------------------------------------------------------------------------------ open or shut

    private static Path key() {
        return dir.resolve("home").resolve("open.txt");
    }

    /** Whether journeys lead here: what /rpg home on or off wrote down, else look.json. */
    static boolean on() {
        Boolean o = open;
        if (o != null) return o;
        boolean b = RpgPlugin.get() != null && RpgPlugin.get().look().home();
        try {
            if (dir != null && Files.exists(key())) b = Files.readString(key(), StandardCharsets.UTF_8).trim().equals("on");
        } catch (Exception e) {
            Quiet.once("reading whether home is open", e);
        }
        open = b;
        return b;
    }

    private static void on(boolean b) {
        open = b;
        try {
            Files.createDirectories(key().getParent());
            Files.writeString(key(), b ? "on" : "off", StandardCharsets.UTF_8);
        } catch (Exception e) {
            Quiet.once("keeping whether home is open", e);
        }
    }

    // ------------------------------------------------------------------------------------------ where one came from

    /** The world and the place somebody goes back to from everything of ours. */
    record Outside(World world, Transform at) { }

    /** Where a player came from before any land or home of ours; where they stand, if they are in neither. */
    static Outside outside(Store<EntityStore> store, Ref<EntityStore> ref) {
        World w = store.getExternalData().getWorld();
        if (Realm.of(w) == null && of(w) == null) return new Outside(w, new Transform(store.getComponent(ref, TransformComponent.getComponentType()).getTransform()));
        InstanceEntityConfig c = store.getComponent(ref, InstanceEntityConfig.getComponentType());
        WorldReturnPoint r = c == null ? null : c.getReturnPoint();
        if (r == null || Universe.get().getWorld(r.getWorld()) == null) {
            InstanceWorldConfig i = InstanceWorldConfig.get(w.getWorldConfig());
            r = i == null ? null : i.getReturnPoint();
        }
        World back = r == null ? null : Universe.get().getWorld(r.getWorld());
        if (back != null && r.getReturnPoint() != null) return new Outside(back, r.getReturnPoint());
        return own();
    }

    /** The world that is there without us, where one begins in it. */
    private static Outside own() {
        World d = Universe.get().getDefaultWorld();
        Transform at = null;
        try {
            at = d.getWorldConfig().getSpawnProvider().getSpawnPointAsync(d, new UUID(0x4652414752504731L, 1L)).getNow(null);
        } catch (RuntimeException e) {
            Quiet.once("the way back out of a home", e);
        }
        return new Outside(d, at == null ? new Transform(0.5, 120, 0.5) : at);
    }

    static HomePlan plan() {
        HomePlan p = plan;
        if (p == null) plan = p = HomePlan.load();
        return p;
    }

    static Home of(World w) {
        return w == null ? null : OPEN.get(w.getName());
    }

    static Home ownedBy(UUID player) {
        for (Home h : OPEN.values()) if (h.owner.equals(player) && h.world.isAlive()) return h;
        return null;
    }

    static java.util.Collection<Home> all() {
        return OPEN.values();
    }

    static void open(Home h) {
        OPEN.put(h.world.getName(), h);
    }

    static void close(Home h) {
        OPEN.remove(h.world.getName());
        h.remove();
    }

    // ------------------------------------------------------------------------------------------ the record

    private static Path file(UUID id) {
        return dir.resolve("home").resolve(id + ".json");
    }

    /** A player's record; an empty one if there is none, or if it cannot be read (then the old file is kept beside it). */
    static HomeBook book(UUID id) {
        if (dir == null || !Files.exists(file(id))) return new HomeBook();
        try {
            return HomeBook.read(JsonParser.parseString(Files.readString(file(id), StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (Exception e) {
            Quiet.once("reading the home of " + id, e);
            try {
                Files.move(file(id), file(id).resolveSibling(id + ".unreadable.json"), StandardCopyOption.REPLACE_EXISTING);
            } catch (Exception f) {
                Quiet.once("keeping an unreadable home of " + id, f);
            }
            return new HomeBook();
        }
    }

    static void keep(UUID id, HomeBook b) {
        if (dir == null) return;
        try {
            Files.createDirectories(file(id).getParent());
            Path t = file(id).resolveSibling(id + ".json.part");
            Files.writeString(t, new GsonBuilder().setPrettyPrinting().create().toJson(b.write()), StandardCharsets.UTF_8);
            Files.move(t, file(id), StandardCopyOption.REPLACE_EXISTING);
        } catch (Exception e) {
            Quiet.once("keeping the home of " + id, e);
        }
    }

    /**
     * A run of a player's has ended: it is laid on their path, and the next place comes nearer. Called once for everyone who
     * walked it (a second call for the same run does nothing). Shown the next time they are home, or at once if they are.
     */
    static void ran(UUID player, HomeBook.Walked w) {
        Home h = ownedBy(player);
        HomeBook b = h != null ? h.book : book(player);
        if (!b.add(w)) return;
        keep(player, b);
        RpgPlugin.get().info("home: a %s run of %s%s: %d in all, %d steps", w.won() ? "won" : "lost", player, w.brought().isEmpty() ? "" : " brings " + w.brought() + "'s", b.runs().size(), b.steps());
        if (h != null && h.world.isAlive()) h.world.execute(() -> h.hour(w.won() ? Home.WON_HOUR : Home.LOST_HOUR));
    }

    /** A journey of a player's is over, on his land's thread: its stone is laid in his book, and his home is put up while he reads the last page. */
    /** Whose lost thing a run that is won by these brings home, as {@link #over} will write it down; "" for none: the shelf is full, or no home is open. */
    static String brings(UUID id, List<String> band) {
        if (!on()) return "";
        Home h = ownedBy(id);
        return (h != null ? h.book : book(id)).brings(band, plan().everybody());
    }

    static void over(PlayerRef player, Store<EntityStore> store, boolean won, int stops, long run, List<String> band) {
        if (!on()) return;
        UUID id = player.getUuid();
        Home h = ownedBy(id);
        HomeBook b = h != null ? h.book : book(id);
        ran(id, new HomeBook.Walked(won, false, won ? b.brings(band, plan().everybody()) : "", band, stops, run));
        Homecoming.after(id, won, true);
        ahead(player, store);
    }

    /** His home is put up before he needs it, if it does not stand already. */
    static void ahead(PlayerRef player, Store<EntityStore> store) {
        UUID id = player.getUuid();
        Home h = ownedBy(id);
        Ref<EntityStore> ref = player.getReference();
        if (!on() || ref == null || !ref.isValid() || ref.getStore() != store || h != null && h.expect() || comes(id)) return;
        COMING.put(id, make(id, 0, outside(store, ref)).thenApply(x -> {
            x.expect();
            return x;
        }));
    }

    /** Whether somebody's home is being put up ahead of them, or stands ready for them. */
    static boolean comes(UUID id) {
        return COMING.containsKey(id);
    }

    /** His home as it stands, kept for him, or another one put up. */
    private static CompletableFuture<Home> home(UUID id, Outside from) {
        Home there = ownedBy(id);
        return there != null && there.expect() ? CompletableFuture.completedFuture(there) : make(id, 0, from);
    }

    private static CompletableFuture<Home> make(UUID id, int stage, Outside from) {
        HomeBook b = book(id);
        List<HomeBook.Walked> runs = b.runs();
        double hour = runs.isEmpty() || runs.getLast().won() ? Home.WON_HOUR : Home.LOST_HOUR;
        return Home.make(id, b, plan(), RpgPlugin.get().look(), stage, hour, from.world(), from.at()).thenApply(h -> {
            open(h);
            return h;
        });
    }

    /** Whether the way home is opening for somebody. */
    static boolean waits(UUID id) {
        return WAITING.contains(id);
    }

    /** They have left the game: whoever comes back stands in their own world, and what they begin there ends there. */
    static void left(UUID id) {
        OUT.remove(id);
        COMING.remove(id);
    }

    /** They walked out through the gate. */
    static void out(UUID id) {
        OUT.add(id);
    }

    /**
     * Whoever leaves a land goes home, if home is open and their journey is over or began at its gate; back to where they came from
     * otherwise, and also when home could not be put up. On the land's thread.
     */
    static void leave(PlayerRef player, Realm land, boolean over) {
        UUID id = player.getUuid();
        boolean gate = OUT.remove(id);
        CompletableFuture<Home> coming = COMING.remove(id);
        Ref<EntityStore> ref = player.getReference();
        World w = land.world();
        if (!on() || !(over || gate) || ref == null || !ref.isValid() || of(w) != null || ref.getStore() != w.getEntityStore().getStore()) {
            back(player, land);
            return;
        }
        Outside from = outside(ref.getStore(), ref);
        WAITING.add(id);
        (coming == null ? home(id, from) : coming.thenCompose(h -> h.expect() ? CompletableFuture.completedFuture(h) : make(id, 0, from))).thenCompose(h -> h.enter(player)).whenComplete((v, ex) -> {
            WAITING.remove(id);
            if (ex == null) return;
            Quiet.once("coming home from a journey", ex);
            w.execute(() -> back(player, land));
        });
    }

    private static void back(PlayerRef player, Realm land) {
        land.leave(player).whenComplete((v, ex) -> {
            if (ex != null) Quiet.once("going home from a journey", ex);
        });
    }

    // ------------------------------------------------------------------------------------------ coming back into the game

    /** So long after he sees a world again he is brought home, ms: what a fight or a land had of his is given back first. */
    private static final long RETURNS = 1200;

    /**
     * Whoever quit in the middle of a journey: the land is gone, and the game puts him down where nothing speaks of it (0.8.3, a creative world: in a hall of portals of its own; his
     * game, Dec 24). He is brought home, and walks out through its gate to go on. From there /rpg home back leads to his own world, not into that hall. False: home is shut.
     */
    static boolean returns(PlayerRef player, World world) {
        UUID id = player.getUuid();
        if (!on() || Realm.of(world) != null || of(world) != null) return false;
        Compat.after(world, () -> {
            Ref<EntityStore> ref = player.getReference();
            if (ref == null || !ref.isValid() || ref.getStore() != world.getEntityStore().getStore() || Battles.get(id) != null || Journeys.get(id) != null || Journeys.waits(id) || Checks.running(id) || !WAITING.add(id)) return;
            home(id, before(ref.getStore(), ref, world)).thenCompose(h -> h.enter(player)).whenComplete((v, ex) -> {
                WAITING.remove(id);
                if (ex == null) return;
                Quiet.once("bringing home who had quit on a journey", ex);
                Journeys.remind(player, world);
            });
        }, RETURNS);
        return true;
    }

    /** Where he was before the journey he quit on: where he stands, if that is his own world; else what the game has kept of the way back; else where his own world begins. */
    private static Outside before(Store<EntityStore> store, Ref<EntityStore> ref, World world) {
        if (world == Universe.get().getDefaultWorld()) return outside(store, ref);
        InstanceEntityConfig c = store.getComponent(ref, InstanceEntityConfig.getComponentType());
        WorldReturnPoint r = c == null ? null : c.getReturnPoint();
        World back = r == null ? null : Universe.get().getWorld(r.getWorld());
        RpgPlugin.get().info("home: %s quit on a journey and is brought home out of %s; the game's way back leads to %s", id(store, ref), world.getName(), back == null ? "nowhere" : back.getName());
        return back != null && back != world && r.getReturnPoint() != null ? new Outside(back, r.getReturnPoint()) : own();
    }

    private static String id(Store<EntityStore> store, Ref<EntityStore> ref) {
        PlayerRef p = store.getComponent(ref, PlayerRef.getComponentType());
        return p == null ? "somebody" : p.getUsername();
    }

    // ------------------------------------------------------------------------------------------ going there

    static final String USAGE = "/rpg home, /rpg home back.";
    private static final String TESTS = "/rpg home [back | on | off | stage <n> [now] | place <name> <0-3> | places <0-3> | arrow <name | all | none> | stock <timber> <stone> <crystal> | practice [enemy, enemy] | scene <name> | turn | found | day | dusk | night | won | lost | forget].";

    /** /rpg home: there, or back. For testers: open or shut, a stage, an hour, a run won or lost, everything forgotten. Gives why not, or null. */
    static String go(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] w, boolean tester) {
        UUID id = player.getUuid();
        String word = w.length == 0 ? "" : w[0].toLowerCase(Locale.ROOT);
        Home in = of(world);
        if (word.equals("back")) {
            if (in == null) return "You are not at home.";
            OUT.remove(id);
            Journeys.stays(id);                                     // (walked out through the gate, and thought better of it: no land is entered)
            in.leave(player).whenComplete((v, ex) -> {
                if (ex == null) return;
                Quiet.once("leaving home", ex);
                tell(player, "The way back did not open; the server's log says why.", true);
            });
            return null;
        }
        if (!word.isEmpty() && !tester) return USAGE;
        if (!tester && !on()) return "Home is not open yet.";
        int stage = 0;
        switch (word) {
            case "" -> { }
            case "stage" -> {
                try {
                    stage = Integer.parseInt(w[1]);
                } catch (RuntimeException e) {
                    return "/rpg home stage 1 to " + plan().stages().size() + ".";
                }
                if (stage < 1 || stage > plan().stages().size()) return "Home has stages 1 to " + plan().stages().size() + ".";
                if (in != null) {
                    if (in.building()) return "Something is being put up: a moment.";
                    in.become(stage, stage == plan().stages().size() ? 0 : 1, in.book.runs(), w.length < 3);
                    return null;
                }
            }
            case "on", "off" -> {
                on(word.equals("on"));
                tell(player, on() ? "Home is open: a journey that ends brings you here, and its gate begins the next." : "Home is shut: journeys end where they began, as before.", false);
                return null;
            }
            case "day", "dusk", "night" -> {
                if (in == null) return "You are not at home.";
                in.hour(word.equals("day") ? 11 : word.equals("dusk") ? Home.WON_HOUR : Home.LOST_HOUR);
                return null;
            }
            case "won", "lost" -> {
                boolean won = word.equals("won");
                HomeBook b = in != null && in.owner.equals(id) ? in.book : book(id);
                ran(id, new HomeBook.Walked(won, w.length > 1 && w[1].equals("burden"), won ? b.brings(plan().band(), plan().everybody()) : "", plan().band(), won ? 27 : 9, 0));
                if (in != null && in.owner.equals(id) && !in.building()) in.settle(true);
                else tell(player, "A " + word + " run is laid down: " + book(id).runs().size() + " in all.", false);
                return null;
            }
            case "place", "places" -> {                             // a level of one place, or of all, put up in front of him; "now" as the last word: at once
                if (in == null) return "Go home first: /rpg home.";
                if (in.building()) return "Something is being put up: a moment.";
                List<String> which = word.equals("places") ? Base.PLACES : w.length > 1 && Base.PLACES.contains(w[1].toLowerCase(Locale.ROOT)) ? List.of(w[1].toLowerCase(Locale.ROOT)) : List.of();
                int level;
                try {
                    level = Integer.parseInt(w[word.equals("places") ? 1 : 2]);
                } catch (RuntimeException e) {
                    level = -1;
                }
                if (which.isEmpty() || level < 0 || level > Base.TOP) return "/rpg home place <" + String.join(" | ", Base.PLACES) + "> <0 to 3>, or /rpg home places <0 to 3>.";
                Map<String, Integer> to = new java.util.LinkedHashMap<>();
                for (String p : which) to.put(p, level);
                in.raise(to, !w[w.length - 1].equalsIgnoreCase("now"));
                return null;
            }
            case "arrow" -> {
                if (in == null) return "Go home first: /rpg home.";
                String key = w.length < 2 ? "all" : w[1];
                for (String k : Base.PLACES) in.base.point(k, key.equals("all") || key.equalsIgnoreCase(k));
                for (String k : Base.STATIONS) in.base.point(k, key.equals("all") || key.equalsIgnoreCase(k));
                for (String k : Journeys.BAND) in.base.point(k, key.equals("all") || key.equalsIgnoreCase(k));
                return null;
            }
            case "stock" -> {
                if (in == null) return "Go home first: /rpg home.";
                String[] kinds = {"timber", "stone", "crystal"};
                try {
                    for (int i = 0; i < kinds.length; i++) in.base.heap(kinds[i], Integer.parseInt(w[Math.min(w.length - 1, i + 1)]));
                } catch (RuntimeException e) {
                    return "/rpg home stock <timber> <stone> <crystal>: whole numbers.";
                }
                in.raise(Map.of("yard", in.base.level("yard")), false);
                return null;
            }
            case "practice" -> {
                if (in == null) return "Go home first: /rpg home.";
                List<String> foes = new ArrayList<>();
                for (String s : String.join(" ", List.of(w).subList(1, w.length)).split(",")) if (!s.isBlank()) foes.add(s.trim());
                String no = HomePractice.wrong(foes);
                return no != null ? no : HomePractice.start(in, player, foes);
            }
            case "scene" -> {                                       // one of the silent scenes, by its name or the next after won, lost, any or first: walk down from the gate to see it
                if (in == null) return "Go home first: /rpg home.";
                String key = w.length < 2 ? "any" : w[1].toLowerCase(Locale.ROOT);
                boolean known = HomeScenes.scenes().stream().anyMatch(s -> s.key().equals(key));
                if (!known && !List.of("won", "lost", "any", "first").contains(key)) return "/rpg home scene <won | lost | any | first | " + String.join(" | ", HomeScenes.scenes().stream().map(dev.fragment.rpg.home.HomeScene::key).toList()) + ">.";
                return in.sets(known ? "any" : key, known ? key : null) ? null : "Not everybody who is in it lives here yet, or something is being put up.";
            }
            case "turn" -> {                                        // somebody turns to something else now
                if (in == null) return "Go home first: /rpg home.";
                in.turns();
                return null;
            }
            case "found" -> {                                       // the whole shelf, to look at: the record is not touched, the next visit has its own again
                if (in == null) return "Go home first: /rpg home.";
                if (in.building()) return "Something is being put up: a moment.";
                List<HomeBook.Walked> runs = new ArrayList<>(in.book.runs());
                for (String who : plan().everybody()) if (!in.book.brought().contains(who)) runs.add(new HomeBook.Walked(true, false, who));
                in.become(in.stage(), in.left(), runs, true);
                return null;
            }
            case "forget" -> {
                Home h = ownedBy(id);
                if (h != null) return "Leave home first (/rpg home back), and wait until it is gone.";
                keep(id, new HomeBook());
                tell(player, "Your home is as it was on the first day.", false);
                return null;
            }
            default -> {
                return TESTS;
            }
        }
        if (in != null) return "You are home already: /rpg home back.";
        if (Journeys.get(id) != null) return "You are on a journey: /rpg journey back first.";
        if (Realm.of(world) != null) return "You are on the road: /rpg walk back first.";
        if (Battles.get(id) != null) return "Stop the fight first (/rpg stop).";
        if (Checks.running(id)) return "A check is running: /rpg stop ends it first.";
        String away = Journeys.away(id);
        if (away != null) return away;
        if (!WAITING.add(id)) return "The way home is opening already.";
        Home there = ownedBy(id);
        if (there != null && stage > 0) close(there);           // a tester wants another stage: this one goes
        Outside from = outside(store, ref);
        (stage > 0 ? make(id, stage, from) : home(id, from)).thenCompose(h -> h.enter(player)).whenComplete((v, ex) -> {
            WAITING.remove(id);
            if (ex == null) return;
            Quiet.once("going home", ex);
            tell(player, "The way home did not open; the server's log says why.", true);
        });
        return null;
    }

    private static void tell(PlayerRef player, String s, boolean bad) {
        player.sendMessage(Message.raw(s).color(bad ? "#ff8a7a" : "#9fe39a"));
    }

    // ------------------------------------------------------------------------------------------ from the plugin

    /** A player's game is ready in a world: true if that world is a home. */
    static boolean ready(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        Home h = of(store.getExternalData().getWorld());
        if (h == null) return false;
        h.ready(store, ref, player);
        return true;
    }

    /** F: at home, whoever stands before the player is asked along. */
    static void use(PlayerRef player) {
        Ref<EntityStore> ref = player.getReference();
        Home h = ref == null || !ref.isValid() ? null : of(ref.getStore().getExternalData().getWorld());
        if (h != null) h.world.execute(() -> h.use(player));
    }

    /** From the plugin's ticker: a look at every home with somebody in it. */
    static void tickAll() {
        long now = System.currentTimeMillis();
        for (Home h : OPEN.values()) {
            if (!h.world.isAlive() || h.world.getPlayerCount() == 0 || !h.busy.compareAndSet(false, true)) continue;
            h.world.execute(() -> {
                try {
                    h.tick(now);
                } catch (RuntimeException e) {
                    Quiet.once("a look at home", e);
                } finally {
                    h.busy.set(false);
                }
            });
        }
    }

    /** Takes away the homes nobody has been in for a while, and forgets those whose worlds are gone. */
    static void sweep() {
        long now = System.currentTimeMillis();
        for (Home h : List.copyOf(OPEN.values())) if (h.spent(now)) close(h);
        OPEN.values().removeIf(h -> !h.world.isAlive() || Universe.get().getWorld(h.world.getName()) == null);
    }
}
