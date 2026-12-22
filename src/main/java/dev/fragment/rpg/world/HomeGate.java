package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

/**
 * Home's gate: whoever walks out through it sets off. The road behind it hangs in the air for some sixty blocks, which is
 * about as long as a land takes to be made: the walk is the wait. What setting off means is `road`: a walk through the
 * first land here, a journey (Journeys::go) once that is in the build.
 */
final class HomeGate {
    private HomeGate() { }

    /** Starts a journey for a player from the world they are in; gives why not, or null. */
    interface Road {
        String go(RpgPlugin plugin, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player, World world, String[] words);
    }

    static Road road = (plugin, store, ref, player, world, words) -> Walk.go(store, ref, player, world, words);

    static void through(Home home, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        RpgPlugin plugin = RpgPlugin.get();
        plugin.info("home: %s goes out through the gate", player.getUsername());
        String why = road.go(plugin, store, ref, player, home.world, new String[0]);
        if (why != null) player.sendMessage(Message.raw(why).color("#ff8a7a"));
    }
}
