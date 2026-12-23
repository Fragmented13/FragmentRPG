package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Takes;

import org.joml.Vector3d;

import java.util.List;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

/**
 * The film of the lands' creatures' tricks (/rpg check 21 foes) in a boot with nobody looking: a {@link Robot} joins and is shown the takes one
 * after another, so that every body, every worn model, line, colour and ground of theirs is made by the server's own code. What was noted
 * on the way ({@link Quiet}) is said at the end, and the server stops. {@code -Dfragment.rpg.film=all}, or a land, or a creature. Without the
 * property nothing of this runs.
 */
final class FilmCheck {
    static final String ASK = "fragment.rpg.film";
    private static final long LIMIT_MS = Long.getLong("fragment.rpg.limit", 600_000);
    private static final long GROUND_MS = 60_000;

    private final RpgPlugin plugin;
    private final Robot bot = new Robot(new UUID(0x4652414752504700L, 9L), "Robot");
    private final long began = System.currentTimeMillis();
    private boolean asked, done;
    private int takes;

    private FilmCheck(RpgPlugin plugin) {
        this.plugin = plugin;
    }

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("FILMCHECK " + f, a);
    }

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> plugin.getTaskRegistry().schedule(() -> new FilmCheck(plugin).run(), 2, TimeUnit.SECONDS));
    }

    private void run() {
        plugin.getEventRegistry().registerGlobal(com.hypixel.hytale.event.EventPriority.LAST, com.hypixel.hytale.server.core.event.events.player.PlayerConnectEvent.class,
                e -> e.setWorld(com.hypixel.hytale.server.core.universe.Universe.get().getDefaultWorld()));
        bot.join().whenComplete((p, ex) -> {
            if (ex != null || p == null) {
                say("FAILED: the robot could not join: %s %s", ex, bot.closed);
                finish();
                return;
            }
            plugin.getTaskRegistry().scheduleAtFixedRate(this::turn, 1500, 200, TimeUnit.MILLISECONDS);
        });
    }

    private void finish() {
        if (done) return;
        done = true;
        synchronized (bot.sent) {
            say("packets it was sent: %s", bot.sent);
        }
        say("quiet: %s", Quiet.report().replace('\n', ';'));
        plugin.getTaskRegistry().schedule(() -> HytaleServer.get().shutdownServer(), 1500, TimeUnit.MILLISECONDS);
    }

    private void turn() {
        if (done) return;
        if (bot.closed != null || System.currentTimeMillis() - began > LIMIT_MS) {
            say("FAILED: %s", bot.closed != null ? "the robot was sent away: " + bot.closed : "the time is up");
            finish();
            return;
        }
        Ref<EntityStore> ref = bot.ref.getReference();
        if (ref == null || !ref.isValid()) return;
        World w = ref.getStore().getExternalData().getWorld();
        w.execute(() -> {
            try {
                if (!done && ref.isValid()) act(ref.getStore(), ref, w);
            } catch (RuntimeException e) {
                say("FAILED: %s", e);
                e.printStackTrace();
                finish();
            }
        });
    }

    /** No client falls for it: it is put on the ground under it before anything else. */
    private boolean fell(Store<EntityStore> store, Ref<EntityStore> ref, World w) {
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return true;
        Vector3d from = new Vector3d(tc.getPosition()), to = Arena.around(from, bot.yaw, plugin.look(), w).grounded(from);
        if (Math.abs(to.y - from.y) < 0.01) return false;
        Wander.stand(store, ref, to, bot.yaw);
        return true;
    }

    private void act(Store<EntityStore> store, Ref<EntityStore> ref, World w) {
        if (!asked) {
            if (fell(store, ref, w)) return;
            List<Takes.Take> which = Takes.load(Takes.FOES).find(System.getProperty(ASK));
            takes = which.size();
            String why = which.isEmpty() ? "nothing on film is called " + System.getProperty(ASK) : Battle.film(plugin, store, ref, bot.ref, w, which);
            asked = why == null || which.isEmpty() || System.currentTimeMillis() - began > GROUND_MS;
            if (!asked || why == null) return;          // the ground about it may not be there yet: asked again next turn
            say("FAILED: refused: %s", why);
            finish();
            return;
        }
        if (Battles.get(bot.id) != null) return;
        say("DONE: %d takes in %.1f s", takes, (System.currentTimeMillis() - began) / 1000.0);
        finish();
    }
}
