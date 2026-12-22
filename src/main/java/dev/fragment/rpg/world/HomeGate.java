package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

/**
 * Home's gate: whoever walks out through it sets off, on the journey they have saved or on another. The road behind it hangs in the
 * air for some seventy blocks, which is about as long as a land takes to be made: the walk is the wait.
 */
final class HomeGate {
    private HomeGate() { }

    static void through(Home home, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        RpgPlugin plugin = RpgPlugin.get();
        plugin.info("home: %s goes out through the gate", player.getUsername());
        String why = Journeys.go(plugin, store, ref, player, home.world, new String[0]);
        if (why != null) player.sendMessage(Message.raw(why).color("#ff8a7a"));
        else Homes.out(player.getUuid());
    }
}
