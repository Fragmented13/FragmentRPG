package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.packets.interface_.HudComponent;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Whose screen it is. A fight or a journey that takes a player's screen says here what of the game's own was shown before, and gives it back itself when it
 * ends. But he can leave by a door that is not ours (a command of the game's, another mod's): then his screen, his camera and the light of his sky are given
 * back where he turns up without us.
 */
final class Screens {
    /** What of the game's own screen was shown before something of ours took it, by player. */
    private static final Map<UUID, Set<HudComponent>> BEFORE = new ConcurrentHashMap<>();

    private Screens() { }

    /** Something of ours takes his screen. Only the first taker counts: a later one finds it taken already. */
    static void taken(UUID player, Set<HudComponent> shown) {
        BEFORE.putIfAbsent(player, EnumSet.copyOf(shown));
    }

    /** His screen is his own again, or he is gone. */
    static void free(UUID player) {
        BEFORE.remove(player);
    }

    /** He stands in a world, and nothing of ours runs for him there: what of it is still about him goes. False if there was nothing. */
    static boolean tidy(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        Set<HudComponent> shown = BEFORE.remove(player.getUuid());
        if (shown == null) return false;
        OnFoot.piece("giving the screen back elsewhere", () -> {
            Player p = store.getComponent(ref, Player.getComponentType());
            if (p == null) return;
            for (String key : List.of(BattleHud.KEY, WayHud.KEY, MapHud.KEY, SpeechHud.KEY)) p.getHudManager().removeCustomHud(player, key);
            p.getHudManager().setVisibleHudComponents(player, shown);
        });
        OnFoot.piece("giving the camera back elsewhere", () -> BattleCamera.free(player));
        OnFoot.piece("giving the light back elsewhere", () -> Light.clear(player));
        OnFoot.piece("letting his body go elsewhere", () -> ClipCue.release(store, ref));
        return true;
    }
}
