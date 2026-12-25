package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;

/** /rpg walk: into one of our lands and back out, nothing else, to see it on foot. */
final class Walk {
    private Walk() { }

    private static final Set<UUID> WAITING = ConcurrentHashMap.newKeySet();

    /** Whether a land is being made for him to walk in. */
    static boolean waits(UUID player) {
        return WAITING.contains(player);
    }

    /** Starts what the words ask for: nothing, a land, a land and a seed, or back. Gives why not, or null. */
    static String go(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] w) {
        Realm in = Realm.of(world);
        if (w.length > 0 && (w[0].equalsIgnoreCase("back") || w[0].equalsIgnoreCase("home"))) {
            OnFoot on = Journeys.get(player.getUuid());
            if (on != null) {                       // a journey goes home by its own door: his screen, his hotbar and his camera go through it with him
                on.stop(store, "The journey is saved: /rpg journey goes on with it.");
                return null;
            }
            String over = Journeys.turnsBack(player.getUuid());
            if (over != null) return over;
            if (in == null) return "You are not in one of our lands.";
            Battle b = Battles.get(player.getUuid());
            if (b != null) b.stop(store, "The fight is stopped.");
            in.leave(player).whenComplete((v, ex) -> {
                if (ex != null) {
                    Quiet.once("going home", ex);
                    tell(player, "The way home did not open; the server's log says why.", true);
                }
            });
            return null;
        }
        if (in != null) return "You are in " + in.def.name() + ": /rpg walk back goes home first.";
        if (Battles.get(player.getUuid()) != null || Journeys.get(player.getUuid()) != null) return "Stop the fight or the journey first (/rpg stop).";
        String away = Journeys.away(player.getUuid());
        if (away != null) return away;
        if (Checks.running(player.getUuid())) return "A check is running: /rpg stop ends it first.";
        String land = w.length > 0 ? w[0] : Lands.keys().getFirst();
        long seed = System.nanoTime() & 0xffff;
        if (w.length > 0 && land.matches("-?\\d+")) {                 // a seed alone: the first land
            seed = Long.parseLong(land);
            land = Lands.keys().getFirst();
        } else if (w.length > 1) {
            try {
                seed = Long.parseLong(w[1]);
            } catch (NumberFormatException e) {
                return "/rpg walk [land] [seed]: a seed is a whole number.";
            }
        }
        if (Lands.get(land) == null) return "The lands are " + String.join(", ", Lands.keys()) + ". /rpg walk back goes home.";
        if (!WAITING.add(player.getUuid())) return "A land is being made for you already.";
        Homes.Outside out = Homes.outside(store, ref);              // where he stands; from home, where he came home from (an empty home does not stay)
        String name = Lands.get(land).name();
        long asked = System.nanoTime(), of = seed;
        tell(player, name + " is being made (seed " + of + "): some ten seconds. /rpg walk back brings you home again.", false);
        Realm.make(land, seed, out.world(), out.at(), s -> tell(player, s, false)).thenCompose(r -> {
            RpgPlugin.get().info("land: made for %s in %.1f s", player.getUsername(), (System.nanoTime() - asked) / 1e9);
            show(r);
            return r.enter(player).whenComplete((v, ex) -> {
                if (ex != null) r.remove();             // he is elsewhere by now: nobody will ever walk in it
            });
        }).whenComplete((v, ex) -> {
            WAITING.remove(player.getUuid());
            if (ex == null) return;
            Quiet.once("a walk in " + name, ex);
            tell(player, "That land could not be made; another seed may do. The server's log says why.", true);
        });
        return null;
    }

    /** What /rpg walk shows, stop by stop: every kind once, in the order a land has them. {kind, id, what the enemies are at}. */
    static String[][] stops(long seed) {
        String[] events = {"cart", "toll", "shrine", "dicers", "owl", "forge", "bones", "hermit", "tunnel", "den", "spring", "runaway", "pot", "keeper", "climber"}, places = {"camp", "seam", "ruin", "stones", "fox"};
        String event = events[(int) Math.floorMod(seed, (long) events.length)], place = places[(int) Math.floorMod(seed, (long) places.length)], other = places[(int) Math.floorMod(seed + 1, (long) places.length)];
        return new String[][]{{"fight", null, "eating"}, {"elite", null, "asleep"}, {"place", place, null}, {"camp", null, null}, {"event", event, null}, {"trader", null, null}, {"mini", null, null}, {"camp", null, null},
                {"place", other, null}, {"fight", null, "sharpening"}, {"shrine", null, null}, {"camp", null, null}, {"boss", null, null}};
    }

    /** A walk has no journey behind it: every kind of stop is shown once, and the way to the next opens and is lit when one is reached (entered). */
    static CompletableFuture<Void> show(Realm r) {
        r.shown = true;
        CompletableFuture<Void> all = Sites.next(r, 1, -1).thenCompose(v -> Sites.dress(r, 0, "gate", null, null, List.of())).thenAccept(s -> { });
        String[][] stops = stops(r.seed());
        for (int k = 0; k < stops.length; k++) {
            String[] s = stops[k];
            int i = k + 1;
            all = all.thenCompose(v -> Sites.dress(r, i, s[0], s[1], s[2], List.of()).thenAccept(q -> {
                if (s[0].equals("camp")) Sites.furnish(r, q, Camp.furnish(q, List.of("Mage", "Warrior", "Healer", "Tank"), Camp.example(Lands.keys().indexOf(r.land()) + 1, i)));
            }));
            if (!dev.fragment.rpg.land.Trail.FORKS.contains(i + 1)) continue;
            String next = stops[k + 1][0];
            boolean two = i == 1;
            all = all.thenCompose(v -> Sites.dress(r, i, "fork", two ? "2" : "3", null, List.of())).thenAccept(f -> {
                Sites.way(r, f, 0, two ? "Red Hollow" : "Peddler's Loop", "", next);
                Sites.way(r, f, 1, two ? "Stony Ford" : "Lantern Bend", "", two ? "fight" : "event");
                if (!two) Sites.way(r, f, 2, "Quiet Spring", "", "shrine");
            });
        }
        return all.whenComplete((v, ex) -> {
            if (ex != null) Quiet.once("showing a land", ex);
        });
    }

    /** A walker has come to clearing i of a land that is only shown: what lies beyond is next. */
    static void entered(Realm r, int i) {
        if (r.shown && i + 1 > r.lights.next() && i + 1 < r.size()) Sites.next(r, i + 1, -1);
    }

    private static void tell(PlayerRef player, String s, boolean bad) {
        player.sendMessage(Message.raw(s).color(bad ? "#ff8a7a" : "#9fe39a"));
    }
}
