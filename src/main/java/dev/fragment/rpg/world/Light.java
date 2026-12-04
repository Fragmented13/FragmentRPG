package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.InstantData;
import com.hypixel.hytale.protocol.packets.world.ClearEditorTimeOverride;
import com.hypixel.hytale.protocol.packets.world.UpdateEditorTimeOverride;
import com.hypixel.hytale.server.core.modules.time.WorldTimeResource;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.time.Instant;

/**
 * The light a player sees: an hour of the day of their own, held still, with the world's clock untouched. The game's
 * trigger volumes do the same (builtin.triggervolumes.effect.builtin.TimeEffect, player-only: read in the 0.7.7 jar on
 * Nov 30): the packet UpdateEditorTimeOverride(InstantData gameTime, boolean paused) with the instant
 * WorldTimeResource.dayProgressToInstant(hour / HOURS_PER_DAY), and ClearEditorTimeOverride to give the world's time back.
 */
final class Light {
    private Light() { }

    /** The hour a player asked to see with /rpg check 14, to give back when a fight that lit itself ends. */
    private static final java.util.Map<java.util.UUID, Double> ASKED = new java.util.concurrent.ConcurrentHashMap<>();

    /** The player's own choice of hour (check 14): kept, so a fight's light gives way to it again afterwards. */
    static void ask(Store<EntityStore> store, PlayerRef player, double hour) {
        ASKED.put(player.getUuid(), hour);
        hold(store, player, hour);
    }

    /** The player's own choice is gone: the world's hour again. */
    static void forget(PlayerRef player) {
        ASKED.remove(player.getUuid());
        clear(player);
    }

    /** After a fight that lit itself: the hour the player had asked for before it, or the world's own. */
    static void restore(Store<EntityStore> store, PlayerRef player) {
        Double hour = ASKED.get(player.getUuid());
        if (hour != null) hold(store, player, hour);
        else clear(player);
    }

    static void left(java.util.UUID player) {
        ASKED.remove(player);
    }

    /** The player alone sees this hour (0 to 24), and it does not move. */
    static void hold(Store<EntityStore> store, PlayerRef player, double hour) {
        WorldTimeResource time = store.getResource(WorldTimeResource.getResourceType());
        double progress = Math.max(0, Math.min(WorldTimeResource.HOURS_PER_DAY, hour)) / WorldTimeResource.HOURS_PER_DAY;
        Instant t = time.dayProgressToInstant(progress);
        player.getPacketHandler().write(new UpdateEditorTimeOverride(new InstantData(t.getEpochSecond(), t.getNano()), true));
    }

    /** The world's own time of day again. */
    static void clear(PlayerRef player) {
        player.getPacketHandler().write(new ClearEditorTimeOverride());
    }
}
