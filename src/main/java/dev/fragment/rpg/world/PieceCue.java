package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.modules.entity.DespawnComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ActiveAnimationComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.time.TimeResource;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Pieces;
import org.joml.Vector3d;

/**
 * One thing of the moments between the blows as it stands in the world (stage.Pieces, rpg/pieces.json): a display entity of the pack's model that comes, stays and goes,
 * or happens once, its clip on it from its first frame (as a prop's is: Prop). It lives by the server's clock and is taken away when it is over; a fight or a journey that
 * is stopped takes it along (drop), and should nobody run it any more it goes by itself after twenty seconds.
 */
final class PieceCue implements Runner {
    private final Store<EntityStore> store;
    final Pieces.Look look;
    /** It outlives the scene that stood it, and the fight: a journey keeps it (Battle.letGo). */
    final boolean keep;
    final Vector3d at;
    private Ref<EntityStore> ref;
    private final long start;
    /** How long it stays, ms; it may be told to go sooner ({@link #goes}). */
    private int stays;
    private String clip;
    private long clock, held;

    private PieceCue(Store<EntityStore> store, Pieces.Look look, Ref<EntityStore> ref, Vector3d at, int stays, boolean keep, String clip, long now) {
        this.store = store;
        this.look = look;
        this.ref = ref;
        this.at = at;
        this.stays = stays;
        this.keep = keep;
        this.clip = clip;
        this.start = now;
        this.clock = now + 5000;
    }

    /** Stands one: at its floor, turned by yaw; stays: how long, ms (one that happens once has its own length). Null if the pack has none of that name. */
    static PieceCue stand(Store<EntityStore> store, String word, Vector3d at, float yaw, double size, int stays, boolean keep, long now) {
        Pieces.Look look = Pieces.defaults().look(word);
        if (look == null) {
            Quiet.note("no piece named " + word);
            return null;
        }
        return stand(store, look, at, yaw, size, stays, keep, now);
    }

    static PieceCue stand(Store<EntityStore> store, Pieces.Look look, Vector3d at, float yaw, double size, int stays, boolean keep, long now) {
        try {
            Vector3d p = new Vector3d(at).add(0, Prop.LIFT, 0);
            String clip = look.clip(0, stays);
            Ref<EntityStore> ref = WornCue.stand(store, look.model(), clip, new WornCue.Placed(p, yaw, size));
            return ref == null ? null : new PieceCue(store, look, ref, p, stays, keep, clip, now);
        } catch (RuntimeException e) {
            Quiet.once("standing " + look.word(), e);
            return null;
        }
    }

    /** A thing of ours, and not a creature of the game's that lies there (SceneCue, "lies"). */
    boolean ours() {
        return look.model().startsWith("Rpg_");
    }

    /** The yaw that turns a thing's painted side from one place toward another. */
    static float toward(Vector3d from, Vector3d to) {
        return (float) Math.atan2(-(to.x - from.x), -(to.z - from.z));
    }

    @Override
    public boolean run(long now) {
        if (ref == null || !ref.isValid()) return false;
        long age = now - start - held;
        if (age >= look.lasts(stays) + Prop.GONE_AFTER) {
            drop();
            return false;
        }
        String is = look.clip(age, stays);
        if (is != null && !is.equals(clip)) {
            clip = is;
            ActiveAnimationComponent playing = store.getComponent(ref, ActiveAnimationComponent.getComponentType());
            if (playing != null) playing.setPlayingAnimation(AnimationSlot.Status, clip);       // for whoever sees it from now on
            AnimationUtils.playAnimation(ref, AnimationSlot.Status, null, clip, true, store);   // and for whoever sees it already
        }
        if (now > clock) {
            clock = now + 5000;
            DespawnComponent d = store.getComponent(ref, DespawnComponent.getComponentType());
            if (d != null) d.setDespawn(DespawnComponent.despawnInSeconds(store.getResource(TimeResource.getResourceType()), 20f).getDespawn());
        }
        return true;
    }

    /** It goes now, by its own way of going. */
    void goes(long now) {
        long age = now - start - held;
        if (look.stays() && age < Math.max(look.on(), stays)) stays = (int) Math.max(look.on(), age);
    }

    /** Whether it still stands. */
    boolean there() {
        return ref != null && ref.isValid();
    }

    /** It is somewhere else from now on. */
    void moves(Vector3d to, float yaw) {
        if (!there()) return;
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return;
        at.set(to);
        tc.setPosition(new Vector3d(to));
        if (!Float.isNaN(yaw)) tc.setRotation(new Rotation3f(0f, yaw, 0f));
    }

    @Override
    public void drop() {
        if (ref != null && ref.isValid()) store.removeEntity(ref, RemoveReason.REMOVE);
        ref = null;
    }

    @Override
    public void held(int ms) {
        held += Math.max(0, ms);
    }
}
