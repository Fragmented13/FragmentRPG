package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.GameMode;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;

/**
 * A player keeps their game mode from world to world, and a land of ours is walked in Adventure: a creative player flies,
 * and no creature sees them. The mode they came with is kept on disk beside the hotbars ({@code <data folder>/modes/<uuid>.txt})
 * and given back at home, after a crash too.
 */
final class Modes {
    private Modes() { }

    static Path dir;

    private static Path file(UUID id) {
        return dir.resolve("modes").resolve(id + ".txt");
    }

    /** Puts a player who has just come into a land into Adventure, their own mode safe on disk first. */
    static void adventure(Store<EntityStore> store, Ref<EntityStore> ref, UUID id) {
        Player p = store.getComponent(ref, Player.getComponentType());
        if (p == null || p.getGameMode() == GameMode.Adventure) return;
        try {
            if (!Files.exists(file(id))) {
                Files.createDirectories(file(id).getParent());
                Files.writeString(file(id), p.getGameMode().name(), StandardCharsets.UTF_8);
            }
            Player.setGameMode(ref, GameMode.Adventure, store);
        } catch (Exception e) {
            Quiet.once("keeping the game mode of " + id, e);      // not kept: then it is not changed either
        }
    }

    /** Gives the mode on disk back and forgets it. False if there was none. */
    static boolean giveBack(Store<EntityStore> store, Ref<EntityStore> ref, UUID id) {
        Path f = dir == null ? null : Owed.due(file(id));
        if (f == null) return false;
        try {
            GameMode old = GameMode.valueOf(Files.readString(f, StandardCharsets.UTF_8).trim());
            Player.setGameMode(ref, old, store);
            Owed.given(file(id), store, ref);
            return true;
        } catch (Exception e) {
            Quiet.once("giving back the game mode of " + id, e);
            return false;
        }
    }
}
