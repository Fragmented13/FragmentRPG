package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Archetype;
import com.hypixel.hytale.component.Component;
import com.hypixel.hytale.component.ComponentType;
import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.TimeUnit;

/**
 * What lies on disk for a player while a fight or a journey has its place: his hotbar (Hotbars), his off hand (Hands), his game mode (Modes), a
 * file each. When it is given back the file only steps aside (".given") and goes once the game has written the player down with it: the
 * game writes him down every ten seconds, and one that died in between would have had neither the file nor his things. What still lies aside at
 * his next login is given back again.
 */
final class Kept {
    private Kept() { }

    private static Path aside(Path f) {
        return f.resolveSibling(f.getFileName() + ".given");
    }

    /** The file to give back from: the one kept, or the one given back that he may never have been written down with; null for none. */
    static Path due(Path f) {
        return Files.exists(f) ? f : Files.exists(aside(f)) ? aside(f) : null;
    }

    /** It has been given back to a player who is here: he is written down now, and then the file goes. */
    static void given(Path f, Store<EntityStore> store, Ref<EntityStore> ref) {
        stepAside(f);
        try {
            Player p = store.getComponent(ref, Player.getComponentType());
            p.saveConfig(store.getExternalData().getWorld(), asHeIs(store, ref), true).whenComplete((v, ex) -> {
                if (ex == null) forget(f);
                else {
                    Quiet.once("writing a player down with his own things", ex);
                    later(f);
                }
            });
        } catch (RuntimeException e) {
            Quiet.once("writing a player down with his own things", e);
            later(f);
        }
    }

    /** The player as the game writes him down every ten seconds: his own parts, no copies (0.8.3: PlayerSavingSystems; a Player cannot be copied). */
    @SuppressWarnings({"unchecked", "rawtypes"})
    private static Holder<EntityStore> asHeIs(Store<EntityStore> store, Ref<EntityStore> ref) {
        Archetype<EntityStore> a = store.getArchetype(ref);
        Component[] parts = new Component[a.length()];
        for (int i = a.getMinIndex(); i < a.length(); i++) if (a.get(i) != null) parts[i] = store.getComponent(ref, (ComponentType) a.get(i));
        return EntityStore.REGISTRY.newHolder(a, parts);
    }

    /** It has been given back to a player on his way out of the world: the game writes him down right after this. */
    static void given(Path f) {
        stepAside(f);
        later(f);
    }

    private static void stepAside(Path f) {
        try {
            if (Files.exists(f)) Files.move(f, aside(f), StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            Quiet.once("putting " + f.getFileName() + " aside", e);
            try {
                Files.deleteIfExists(f);            // never kept as if it were still owed: what he does with his things from here on is his
            } catch (IOException ignored) {
                // the disk refuses both: his next login says so again
            }
        }
    }

    static void forget(Path f) {
        try {
            Files.deleteIfExists(aside(f));
        } catch (IOException e) {
            Quiet.once("deleting " + f.getFileName(), e);
        }
    }

    private static void later(Path f) {
        if (RpgPlugin.get() == null) return;            // (a test: no server)
        try {
            RpgPlugin.get().getTaskRegistry().schedule(() -> forget(f), 15, TimeUnit.SECONDS);
        } catch (RejectedExecutionException ignored) {
            // the server is stopping: his next login gives him the same once more
        }
    }
}
