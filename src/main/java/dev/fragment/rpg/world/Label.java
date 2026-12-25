package dev.fragment.rpg.world;

import com.hypixel.hytale.component.AddReason;
import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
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
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

/**
 * A word that hangs in the world: over a station, a chest, a way's mouth. A display entity whose one box is hidden, so only
 * its nameplate shows (the fishing plugin's FloatLabel, seen there in the game). Never saved.
 */
final class Label {
    private Label() { }

    static final String MODEL = "Rpg_Label";

    static Ref<EntityStore> hang(Store<EntityStore> store, Vector3d at, String text) {
        try {
            ModelAsset asset = ModelAsset.getAssetMap().getAsset(MODEL);
            if (asset == null) {
                Quiet.note("no model named " + MODEL + ": the words over things do not show");
                return null;
            }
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
            Quiet.once("hanging a word", e);
            return null;
        }
    }

    static void say(Store<EntityStore> store, Ref<EntityStore> label, String text) {
        if (label == null || !label.isValid()) return;
        Nameplate n = store.getComponent(label, Nameplate.getComponentType());
        if (n != null) n.setText(text);
    }

    static void take(Store<EntityStore> store, Ref<EntityStore> label) {
        if (label == null || !label.isValid()) return;
        try {
            store.removeEntity(label, RemoveReason.REMOVE);
        } catch (RuntimeException e) {
            Quiet.once("taking a word down", e);
        }
    }
}
