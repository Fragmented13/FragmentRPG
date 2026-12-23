package dev.fragment.rpg.world;

import com.hypixel.hytale.component.AddReason;
import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.component.dependency.Dependency;
import com.hypixel.hytale.component.dependency.Order;
import com.hypixel.hytale.component.dependency.SystemDependency;
import com.hypixel.hytale.component.query.Query;
import com.hypixel.hytale.component.system.HolderSystem;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.modules.entity.player.PlayerSavingSystems;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import java.util.Set;

/**
 * Runs when a player entity leaves a world (quitting, disconnecting, changing worlds), before Hytale saves that player:
 * someone who leaves in the middle of a fight is saved with their own hotbar. The lane engine's PlayerGuard.
 */
final class PlayerGuard extends HolderSystem<EntityStore> {
    @Override
    public Query<EntityStore> getQuery() {
        return Query.and(PlayerRef.getComponentType(), Player.getComponentType());
    }

    @Override
    public Set<Dependency<EntityStore>> getDependencies() {
        return Set.<Dependency<EntityStore>>of(new SystemDependency<EntityStore, PlayerSavingSystems.EntityRemovedSystem>(
                Order.BEFORE, PlayerSavingSystems.EntityRemovedSystem.class));
    }

    @Override
    public void onEntityAdd(Holder<EntityStore> holder, AddReason reason, Store<EntityStore> store) {
    }

    @Override
    public void onEntityRemoved(Holder<EntityStore> holder, RemoveReason reason, Store<EntityStore> store) {
        try {
            PlayerRef pref = holder.getComponent(PlayerRef.getComponentType());
            if (pref == null) return;
            OnFoot o = Journeys.get(pref.getUuid());
            if (o != null && o.player == pref && store == o.world.getEntityStore().getStore()) o.leftWorld(holder);
            Battle b = Battles.get(pref.getUuid());
            if (b != null && b.player == pref && store == b.world.getEntityStore().getStore()) b.leftWorld(holder);       // (an older connection's body may go while he plays again)
        } catch (RuntimeException e) {
            Quiet.once("a player leaving during a fight", e);
        }
    }
}
