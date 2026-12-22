package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonParser;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomePlan;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/** The homes that stand now, every player's record of runs on disk ({@code <data folder>/home/<uuid>.json}), and /rpg home. */
final class Homes {
    private Homes() { }

    static Path dir;

    /** By the name of their world. */
    private static final Map<String, Home> OPEN = new ConcurrentHashMap<>();
    /** For whom one is being put up. */
    private static final Set<UUID> WAITING = ConcurrentHashMap.newKeySet();
    private static volatile HomePlan plan;
    private static final long EVERY = 200;
    private static long next;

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
     * walked it. Shown the next time they are home, or at once if they are.
     */
    static void ran(UUID player, boolean won, boolean burden, String brought) {
        Home h = ownedBy(player);
        HomeBook b = h != null ? h.book : book(player);
        b.add(new HomeBook.Walked(won, burden, brought == null ? "" : brought));
        keep(player, b);
        if (h != null) h.world.execute(() -> h.hour(won ? Home.WON_HOUR : Home.LOST_HOUR));
        RpgPlugin.get().info("home: a %s run of %s: %d in all, %d steps", won ? "won" : "lost", player, b.runs().size(), b.steps());
    }

    // ------------------------------------------------------------------------------------------ going there

    static final String USAGE = "/rpg home, /rpg home back.";

    /** /rpg home: there, or back. For testers: a stage, an hour, a run won or lost, everything forgotten. Gives why not, or null. */
    static String go(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] w, boolean tester) {
        UUID id = player.getUuid();
        String word = w.length == 0 ? "" : w[0].toLowerCase(Locale.ROOT);
        Home in = of(world);
        if (word.equals("back")) {
            if (in == null) return "You are not at home.";
            in.leave(player).whenComplete((v, ex) -> {
                if (ex == null) return;
                Quiet.once("leaving home", ex);
                tell(player, "The way back did not open; the server's log says why.", true);
            });
            return null;
        }
        if (!word.isEmpty() && !tester) return USAGE;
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
            case "day", "dusk", "night" -> {
                if (in == null) return "You are not at home.";
                in.hour(word.equals("day") ? 11 : word.equals("dusk") ? Home.WON_HOUR : Home.LOST_HOUR);
                return null;
            }
            case "won", "lost" -> {
                ran(id, word.equals("won"), false, "");
                if (in != null && in.owner.equals(id) && !in.building()) in.settle(true);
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
                return "/rpg home [back | stage <n> [now] | day | dusk | night | won | lost | forget].";
            }
        }
        if (in != null) return "You are home already: /rpg home back.";
        if (Realm.of(world) != null) return "You are on the road: /rpg walk back first.";
        if (Battles.get(id) != null) return "Stop the fight first (/rpg stop).";
        if (Checks.running(id)) return "A check is running: /rpg stop ends it first.";
        if (!WAITING.add(id)) return "The way home is opening already.";
        Home there = ownedBy(id);
        if (there != null && stage == 0) {                       // it still stands from the last visit
            there.enter(player).whenComplete((v, ex) -> WAITING.remove(id));
            return null;
        }
        if (there != null) close(there);
        HomeBook b = book(id);
        List<HomeBook.Walked> runs = b.runs();
        double hour = runs.isEmpty() || runs.getLast().won() ? Home.WON_HOUR : Home.LOST_HOUR;
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        Home.make(id, b, plan(), plugin.look(), stage, hour, world, new Transform(tc.getTransform())).thenCompose(h -> {
            open(h);
            return h.enter(player);
        }).whenComplete((v, ex) -> {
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

    /** From the plugin's ticker: a look at every home with somebody in it. */
    static void tickAll() {
        long now = System.currentTimeMillis();
        if (now < next) return;
        next = now + EVERY;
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

    /** Forgets the homes whose worlds are gone. */
    static void sweep() {
        OPEN.values().removeIf(h -> !h.world.isAlive() || Universe.get().getWorld(h.world.getName()) == null);
    }
}
