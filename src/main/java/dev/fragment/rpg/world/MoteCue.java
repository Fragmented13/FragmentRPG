package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Motes;
import org.joml.Vector3d;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;

/**
 * Shows what flies from body to body (stage.Motes): one display entity for each thing and each piece of its tail, moved every tick
 * to where the state says it is, as a bolt is (EffectCue.Flight); one that lands plays its going and is taken away. Nothing of it
 * is saved, and a stopped fight takes it all with it.
 */
final class MoteCue implements Runner {
    private record Key(Motes.Mote mote, int behind) { }

    private static final class Thing {
        Ref<EntityStore> ref;
        boolean landed, tried;
    }

    final Motes state;
    private final Supplier<Store<EntityStore>> store;
    private final Supplier<Arena> arena;
    private final Supplier<Vector3d> eye;
    private final Motes.Where where;
    private final Map<Key, Thing> things = new HashMap<>();

    /** where: a body's middle in the lane, {f, r, u} from the arena's middle. */
    MoteCue(Motes state, Supplier<Store<EntityStore>> store, Supplier<Arena> arena, Supplier<Vector3d> eye, Motes.Where where) {
        this.state = state;
        this.store = store;
        this.arena = arena;
        this.eye = eye;
        this.where = where;
    }

    @Override
    public boolean run(long now) {
        Arena a = arena.get();
        if (a == null || !state.any() && things.isEmpty()) return true;
        List<Motes.Spot> spots = state.at(now, where);
        Set<Key> seen = new HashSet<>();
        for (Motes.Spot s : spots) {
            Key k = new Key(s.mote(), s.behind());
            seen.add(k);
            Thing t = things.computeIfAbsent(k, x -> new Thing());
            Vector3d at = a.at(s.at()[0], s.at()[1], s.at()[2]);
            try {
                if (t.ref == null) {
                    if (t.tried) continue;
                    t.tried = true;
                    Vector3d e = eye.get();
                    float yaw = e == null ? Prop.yaw(a) : (float) Math.atan2(-(e.x - at.x), -(e.z - at.z));
                    t.ref = WornCue.stand(store.get(), s.mote().look.model(), "Loop", new WornCue.Placed(at, yaw, s.size()));
                } else if (t.ref.isValid()) {
                    TransformComponent tc = store.get().getComponent(t.ref, TransformComponent.getComponentType());
                    if (tc != null) tc.setPosition(at);
                    if (s.landed() && !t.landed) AnimationUtils.playAnimation(t.ref, AnimationSlot.Status, null, "Off", true, store.get());
                }
                t.landed = s.landed();
            } catch (RuntimeException e) {
                Quiet.once("flying " + s.mote().look.word(), e);
            }
        }
        things.entrySet().removeIf(e -> {
            if (seen.contains(e.getKey())) return false;
            take(e.getValue());
            return true;
        });
        return true;
    }

    @Override
    public void drop() {
        state.clear();
        for (Thing t : things.values()) take(t);
        things.clear();
    }

    private void take(Thing t) {
        if (t.ref != null && t.ref.isValid()) store.get().removeEntity(t.ref, RemoveReason.REMOVE);
        t.ref = null;
    }
}
