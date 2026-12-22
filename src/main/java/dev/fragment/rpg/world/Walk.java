package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/** /rpg walk: into one of our lands and back out, nothing else, to see it on foot. */
final class Walk {
    private Walk() { }

    private static final Set<UUID> WAITING = ConcurrentHashMap.newKeySet();

    /** Starts what the words ask for: nothing, a land, a land and a seed, or back. Gives why not, or null. */
    static String go(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] w) {
        Realm in = Realm.of(world);
        if (w.length > 0 && (w[0].equalsIgnoreCase("back") || w[0].equalsIgnoreCase("home"))) {
            if (in == null) return "You are not in one of our lands.";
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
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        String name = Lands.get(land).name();
        long asked = System.nanoTime(), of = seed;
        tell(player, name + " is being made (seed " + of + "): some ten seconds. /rpg walk back brings you home again.", false);
        Realm.make(land, seed, world, new Transform(tc.getTransform()), s -> tell(player, s, false)).thenCompose(r -> {
            RpgPlugin.get().info("land: made for %s in %.1f s", player.getUsername(), (System.nanoTime() - asked) / 1e9);
            return r.enter(player);
        }).whenComplete((v, ex) -> {
            WAITING.remove(player.getUuid());
            if (ex == null) return;
            Quiet.once("a walk in " + name, ex);
            tell(player, "That land could not be made; another seed may do. The server's log says why.", true);
        });
        return null;
    }

    private static void tell(PlayerRef player, String s, boolean bad) {
        player.sendMessage(Message.raw(s).color(bad ? "#ff8a7a" : "#9fe39a"));
    }
}
