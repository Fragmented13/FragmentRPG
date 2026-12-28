package dev.fragment.rpg.world;

import java.util.Collection;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/** The fights running now, one a player. */
final class Battles {
    private Battles() { }

    private static final Map<UUID, Battle> ACTIVE = new ConcurrentHashMap<>();

    static Battle get(UUID player) {
        return player == null ? null : ACTIVE.get(player);
    }

    static void put(Battle b) {
        ACTIVE.put(b.id, b);
    }

    static void remove(Battle b) {
        ACTIVE.remove(b.id, b);
    }

    /** A player's pointer moved over their window: screen, x and y from -1 to +1, and the block of the world that lies under it (null: none). */
    static void moved(com.hypixel.hytale.component.Ref<com.hypixel.hytale.server.core.universe.world.storage.EntityStore> player, org.joml.Vector2fc screen, org.joml.Vector3i block) {
        if (player == null || screen == null) return;
        for (Battle b : ACTIVE.values()) {
            if (player.equals(b.player.getReference())) b.points(screen.x(), screen.y(), block == null ? null : new int[]{block.x, block.y, block.z});
        }
    }

    static Collection<Battle> all() {
        return ACTIVE.values();
    }
}
