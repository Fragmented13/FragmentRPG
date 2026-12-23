package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.util.List;

/**
 * Home's gate: whoever walks out through it sets off, on the journey they have saved or on another, with whoever was asked along. The road behind it hangs in the
 * air for some seventy blocks, which is about as long as a land takes to be made: the walk is the wait.
 */
final class HomeGate {
    private HomeGate() { }

    static void through(Home home, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        RpgPlugin plugin = RpgPlugin.get();
        plugin.info("home: %s goes out through the gate", player.getUsername());
        List<String> asked = home.owner.equals(player.getUuid()) ? home.book.asked() : List.of();
        boolean goesOn = FootSaves.any(player.getUuid());                 // a saved journey keeps its band
        String why = Journeys.go(plugin, store, ref, player, home.world, goesOn || asked.isEmpty() ? new String[0] : new String[]{"new", Long.toString(Journeys.seedWith(plugin.look().heroes, asked))});
        if (why != null) player.sendMessage(Message.raw(why).color("#ff8a7a"));
        else Homes.out(player.getUuid());
    }
}
