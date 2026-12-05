package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.component.AddReason;
import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.asset.type.model.config.Model;
import com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.entity.UUIDComponent;
import com.hypixel.hytale.server.core.modules.entity.DespawnComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ActiveAnimationComponent;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.tracker.NetworkId;
import com.hypixel.hytale.server.core.modules.time.TimeResource;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.Consumer;

/**
 * Effect props: what has a body and stands on the ground is a model of ours, not a flat picture (Angel, Dec 4: the
 * flat ice spikes "really dont match with 2dness with the 3dness"). A prop is a bare display entity with a model
 * asset of the pack and one clip that is its whole life: its rest pose is under the ground, the clip brings it out,
 * breaks it and ends with nothing showing, and then the entity is taken away. design/render/prop3.py writes the
 * model, the clip, the model asset and {@code rpg/props.json}, which says what this class needs to know of each.
 *
 * <p>A flat effect can be a prop too (Angel, the same evening: "makes me think if we could improve the 'flats'"):
 * its drawings on quads in a model, because a particle can neither glow nor light anything and a model can do both
 * (tech notes, "What a particle cannot do", "Flats as props").
 *
 * <p>The model's +Z is the side it is painted to be seen from, and its +X runs along the lane toward the enemies: a
 * model's +Z is the way its entity faces, which is (-sin yaw, -cos yaw), so a prop is stood at the arena's yaw less a
 * quarter turn ({@link #yaw}).
 *
 * <p>A clip reaches the client in one of two ways, and both were seen to play it from its first frame (check 16,
 * 0.1.10, Dec 4). The one a fight uses puts the clip on the entity before it is added, as an
 * ActiveAnimationComponent: the server sends an entity's active animations to every client the entity becomes
 * visible to (0.7.7: ModelSystems.AnimationEntityTrackerUpdate, read with javap), so the clip starts with the prop's
 * first frame and no wait. The other is the packet the fishing plugin's float is played with,
 * AnimationUtils.playAnimation, which goes to whoever can see the entity and so is sent a few ticks after the entity
 * was added ({@link #SEEN_AFTER}): a prop with a light of its own lights the ground for those ticks before anything
 * of it shows.
 */
final class Prop {
    private Prop() { }

    /** A beat's dress: a particle system of ours at the prop's feet and one of the game's sounds; either may be null. */
    record Beat(String system, String sound) { }

    /**
     * One prop as props.json has it: its clip, how long that is, when it breaks (a flat prop's: when its drawing
     * ends), its size in blocks when it is out, and whether it stands on the floor (a flat prop hangs at a chest's
     * height above the floor it is stood on).
     */
    record Def(String id, String clip, int ms, int breakMs, double wide, double deep, double tall, boolean ground, Beat erupt, Beat broke) {
        boolean trial() {
            return id.startsWith("Rpg_Trial_");
        }
    }

    /** How long after an entity was added a packet for it is sure to find it at the client: five ticks. */
    static final long SEEN_AFTER = 150;
    /**
     * How long after its clip's end a prop is kept. The client shows an entity a little behind the server, and a
     * clip's last frames show nothing; but a prop with a light of its own lights the ground for as long as it is
     * there, and 250 ms of that after everything was gone were seen by night (0.1.10, Dec 4).
     */
    static final long GONE_AFTER = 100;
    /** A prop stands this far above the floor it is given, so that it is lit as what stands on that floor is. */
    static final double LIFT = 0.02;

    private static Map<String, Def> defs;

    static synchronized Map<String, Def> all() {
        if (defs == null) defs = read();
        return defs;
    }

    static Def def(String id) {
        return id == null ? null : all().get(id);
    }

    private static Beat beat(JsonObject o, String key) {
        if (!o.has(key)) return new Beat(null, null);
        JsonObject b = o.getAsJsonObject(key);
        return new Beat(b.has("system") ? b.get("system").getAsString() : null, b.has("sound") ? b.get("sound").getAsString() : null);
    }

    private static Map<String, Def> read() {
        Map<String, Def> out = new LinkedHashMap<>();
        try (InputStream in = Prop.class.getClassLoader().getResourceAsStream("rpg/props.json")) {
            if (in == null) throw new IllegalStateException("rpg/props.json is not in the jar");
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (Map.Entry<String, JsonElement> e : root.entrySet()) {
                if (!e.getValue().isJsonObject()) continue;                 // "about"
                JsonObject o = e.getValue().getAsJsonObject();
                out.put(e.getKey(), new Def(e.getKey(), o.get("clip").getAsString(), o.get("ms").getAsInt(), o.get("breakMs").getAsInt(),
                        o.get("wide").getAsDouble(), o.get("deep").getAsDouble(), o.get("tall").getAsDouble(),
                        !o.has("ground") || o.get("ground").getAsBoolean(), beat(o, "erupt"), beat(o, "break")));
            }
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read rpg/props.json", e);
        }
        return out;
    }

    /** The yaw a prop is stood with in an arena: its painted side toward the camera's side of the lane. */
    static float yaw(Arena a) {
        return (float) (a.partyYaw - Math.PI / 2);
    }

    /**
     * Stands a prop on the floor at a point and starts its life. With atSpawn its clip is on the entity when it is
     * added; without, the clip is sent once the client has the entity. Null if the pack's model is not loaded.
     */
    static Standing stand(Store<EntityStore> store, Def def, Vector3d floor, float yaw, boolean atSpawn, long now) {
        try {
            ModelAsset asset = ModelAsset.getAssetMap().getAsset(def.id());
            if (asset == null) {
                Quiet.note("no model named " + def.id() + " to stand");
                return null;
            }
            Model model = Model.createUnitScaleModel(asset);
            if (!model.getAnimationSetMap().containsKey(def.clip())) {
                Quiet.note("the model " + def.id() + " has no animation set named " + def.clip());
                return null;
            }
            Holder<EntityStore> h = EntityStore.REGISTRY.newHolder();
            h.addComponent(TransformComponent.getComponentType(), new TransformComponent(new Vector3d(floor).add(0, LIFT, 0), new Rotation3f(0f, yaw, 0f)));
            h.addComponent(NetworkId.getComponentType(), new NetworkId(store.getExternalData().takeNextNetworkId()));
            h.addComponent(ModelComponent.getComponentType(), new ModelComponent(model));
            if (atSpawn) {
                ActiveAnimationComponent playing = new ActiveAnimationComponent();
                playing.setPlayingAnimation(AnimationSlot.Status, def.clip());
                h.addComponent(ActiveAnimationComponent.getComponentType(), playing);
            }
            h.ensureComponent(UUIDComponent.getComponentType());
            h.ensureComponent(Intangible.getComponentType());
            h.ensureComponent(EntityStore.REGISTRY.getNonSerializedComponentType());
            // should a run end without its tick, the world takes the prop away by itself
            TimeResource time = store.getResource(TimeResource.getResourceType());
            h.addComponent(DespawnComponent.getComponentType(), DespawnComponent.despawnInSeconds(time, (def.ms() + SEEN_AFTER + GONE_AFTER) / 1000f + 2f));
            Ref<EntityStore> ref = store.addEntity(h, AddReason.SPAWN);
            return ref == null ? null : new Standing(store, ref, def, new Vector3d(floor), atSpawn, now);
        } catch (RuntimeException e) {
            Quiet.once("standing " + def.id(), e);
            return null;
        }
    }

    /** A prop on its way through its life: run every tick until it says false. */
    static final class Standing implements Runner {
        final Store<EntityStore> store;
        final Ref<EntityStore> ref;
        final Def def;
        final Vector3d floor;
        final boolean atSpawn;
        final long start;
        /** Told "erupt" when the clip starts and "break" when the prop breaks: whoever stood it dresses those beats. */
        Consumer<String> beats;
        private long clip = -1;
        private boolean broke;

        Standing(Store<EntityStore> store, Ref<EntityStore> ref, Def def, Vector3d floor, boolean atSpawn, long now) {
            this.store = store;
            this.ref = ref;
            this.def = def;
            this.floor = floor;
            this.atSpawn = atSpawn;
            this.start = now;
        }

        /** When the clip started at the server, or -1 while it has not. */
        long clipStart() {
            return clip;
        }

        @Override
        public boolean run(long now) {
            if (!ref.isValid()) return false;
            if (clip < 0) {
                if (!atSpawn && now - start < SEEN_AFTER) return true;
                clip = now;
                if (!atSpawn) {
                    try {
                        AnimationUtils.playAnimation(ref, AnimationSlot.Status, null, def.clip(), true, store);
                    } catch (RuntimeException e) {
                        Quiet.once("the clip of " + def.id(), e);
                    }
                }
                if (beats != null) beats.accept("erupt");
            }
            if (!broke && now - clip >= def.breakMs()) {
                broke = true;
                if (beats != null) beats.accept("break");
            }
            if (now - clip >= def.ms() + GONE_AFTER) {
                store.removeEntity(ref, RemoveReason.REMOVE);
                return false;
            }
            return true;
        }

        /** Takes the prop away at once (a run that is stopped). */
        void remove() {
            if (ref.isValid()) store.removeEntity(ref, RemoveReason.REMOVE);
        }
    }
}
