package dev.fragment.rpg.world;

import com.hypixel.hytale.component.ArchetypeChunk;
import com.hypixel.hytale.component.CommandBuffer;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.component.SystemGroup;
import com.hypixel.hytale.component.query.Query;
import com.hypixel.hytale.server.core.modules.entity.damage.Damage;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageEventSystem;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageModule;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.npc.components.NPCComponent;

/** A blow on a body of a journey takes nothing; the first on a waiting enemy, by hand or by arrow, opens the fight (the walk proof's FirstStrike). */
final class FirstStrike extends DamageEventSystem {
    @Override
    public SystemGroup<EntityStore> getGroup() {
        return DamageModule.get().getFilterDamageGroup();
    }

    @Override
    public Query<EntityStore> getQuery() {
        return Query.and(NPCComponent.getComponentType());
    }

    @Override
    public void handle(int index, ArchetypeChunk<EntityStore> chunk, Store<EntityStore> store, CommandBuffer<EntityStore> buffer, Damage damage) {
        Ref<EntityStore> target = chunk.getReferenceTo(index);
        OnFoot o = Waiting.BODIES.get(target);
        if (o == null) return;
        damage.setCancelled(true);
        if (damage.getSource() instanceof Damage.EntitySource) o.world.execute(() -> o.hands(() -> o.struck(target)));
    }
}
