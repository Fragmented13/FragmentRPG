package dev.fragment.rpg.world;

import com.hypixel.hytale.component.AddReason;
import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.server.core.asset.type.model.config.Model;
import com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset;
import com.hypixel.hytale.server.core.entity.UUIDComponent;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.tracker.NetworkId;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

/** A word standing in the world: an entity whose one box is hidden, so only its nameplate shows (the fishing plugin's FloatLabel). */
final class Caption {
    private Caption() { }

    static final String MODEL = "Rpg_Label";

    /** On the world's own thread. Null when it could not be made. */
    static Ref<EntityStore> set(World w, Vector3d at, String text) {
        try {
            ModelAsset asset = ModelAsset.getAssetMap().getAsset(MODEL);
            if (asset == null || text == null || text.isBlank()) return null;
            Store<EntityStore> store = w.getEntityStore().getStore();
            if (!Realm.lives(store, at)) return null;
            Holder<EntityStore> h = EntityStore.REGISTRY.newHolder();
            h.addComponent(TransformComponent.getComponentType(), new TransformComponent(new Vector3d(at), new Rotation3f()));
            h.addComponent(NetworkId.getComponentType(), new NetworkId(store.getExternalData().takeNextNetworkId()));
            h.addComponent(ModelComponent.getComponentType(), new ModelComponent(Model.createUnitScaleModel(asset)));
            h.ensureComponent(UUIDComponent.getComponentType());
            h.ensureComponent(Intangible.getComponentType());
            h.ensureComponent(EntityStore.REGISTRY.getNonSerializedComponentType());
            h.addComponent(Nameplate.getComponentType(), new Nameplate(text));
            return store.addEntity(h, AddReason.SPAWN);
        } catch (RuntimeException e) {
            Quiet.once("a caption", e);
            return null;
        }
    }
}
