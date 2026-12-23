package dev.fragment.rpg.world;

import com.hypixel.hytale.component.ArchetypeChunk;
import com.hypixel.hytale.component.CommandBuffer;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.component.query.Query;
import com.hypixel.hytale.component.system.EntityEventSystem;
import com.hypixel.hytale.server.core.event.events.ecs.UseBlockEvent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3i;

/**
 * F on a block of a journey's site (a chest, an anvil, the pot): what the game would do with it does not happen, and the journey answers.
 * At home it is so with everything but seats and doors: a home is put up anew each time, so nothing may be laid into a chest there.
 */
final class UseSpot extends EntityEventSystem<EntityStore, UseBlockEvent.Pre> {
    UseSpot() {
        super(UseBlockEvent.Pre.class);
    }

    @Override
    public Query<EntityStore> getQuery() {
        return PlayerRef.getComponentType();
    }

    @Override
    public void handle(int index, ArchetypeChunk<EntityStore> chunk, Store<EntityStore> store, CommandBuffer<EntityStore> buffer, UseBlockEvent.Pre event) {
        PlayerRef p = chunk.getComponent(index, PlayerRef.getComponentType());
        Home h = Homes.of(store.getExternalData().getWorld());
        if (h != null && p != null) {
            Vector3i at = new Vector3i(event.getTargetBlock());
            if (h.leaves(at)) return;                       // a chair, a door
            event.setCancelled(true);
            h.world.execute(() -> h.used(p, at));
            return;
        }
        OnFoot o = p == null ? null : Journeys.get(p.getUuid());
        Vector3i at = new Vector3i(event.getTargetBlock());
        if (o == null || !o.owns(at)) return;       // a stool, a door: the game's own use of it
        event.setCancelled(true);
        o.world.execute(() -> o.hands(() -> o.used(at)));
    }
}
