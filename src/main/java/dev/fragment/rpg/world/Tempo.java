package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.packets.setup.SetTimeDilation;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

/**
 * How fast time runs: the lever a hit stop would pull. A TRIAL (check 18 "stop"): no fight uses it yet.
 *
 * <p>The game's own "/time dilation" calls World.setTimeDilation (0.7.7): it sets the world's time modifier on the
 * server and sends every player in that world the packet SetTimeDilation; it takes more than 0.01 and at most 4. Two
 * ways follow from that. {@link #client}: the packet to one player alone. That player's picture slows, the server's
 * world runs on, and nobody else is touched: what a fight for one player among others would need. {@link #world}: the
 * game's own way, server and every player in the world together.
 *
 * <p>Whoever slows time gives it back: a check does in its clear, whatever ends it. Should a world ever be left slow
 * (a server that dies inside a stop), "/time dilation 1" is the game's own way back.
 */
final class Tempo {
    private Tempo() { }

    /** A stop: the slowest the game's own command would take is just over 0.01, and nothing here goes under it. */
    static final float STOPPED = 0.02f;

    /** One player's client alone. False if the packet could not be sent. */
    static boolean client(PlayerRef player, float speed) {
        try {
            player.getPacketHandler().writeNoCache(new SetTimeDilation(clamp(speed)));
            return true;
        } catch (RuntimeException e) {
            Quiet.once("slowing a player's time", e);
            return false;
        }
    }

    /** The world's time, and with it every player's in that world. False if the game refused. */
    static boolean world(Store<EntityStore> store, float speed) {
        try {
            World.setTimeDilation(clamp(speed), store);
            return true;
        } catch (RuntimeException e) {
            Quiet.once("slowing a world's time", e);
            return false;
        }
    }

    static float clamp(float speed) {
        return Float.isNaN(speed) ? 1f : Math.max(STOPPED, Math.min(1f, speed));
    }
}
