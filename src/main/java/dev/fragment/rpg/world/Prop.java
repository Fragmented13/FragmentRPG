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
import com.hypixel.hytale.protocol.ColorLight;
import com.hypixel.hytale.server.core.asset.type.model.config.Model;
import com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.entity.UUIDComponent;
import com.hypixel.hytale.server.core.modules.entity.DespawnComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ActiveAnimationComponent;
import com.hypixel.hytale.server.core.modules.entity.component.DynamicLight;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.tracker.NetworkId;
import com.hypixel.hytale.server.core.modules.time.TimeResource;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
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
 * <p>A prop's lamp is the server's: a DynamicLight on the entity (the component a dropped torch lights the ground
 * with; 0.7.7, read with javap: EntitySystems.DynamicLightTracker sends a changed light to whoever sees the entity),
 * changed in the steps props.json gives while the clip plays, and taken off before the clip ends. A light in the
 * model asset is on for as long as the entity is there, which for a hit of half a second read as a floodlight
 * switched on and off (0.1.14, Dec 4).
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
     * One step of a prop's lamp: from this long after the clip's start the prop gives this light (three levels of 0
     * to 15 and a radius in blocks), or, with a radius under 0, none.
     */
    record Lamp(int ms, int red, int green, int blue, int radius) {
        static Lamp out(int ms) {
            return new Lamp(ms, 0, 0, 0, -1);
        }

        boolean lit() {
            return radius >= 0;
        }

        ColorLight light() {
            return new ColorLight((byte) radius, (byte) red, (byte) green, (byte) blue);
        }

        @Override
        public String toString() {
            return ms + " ms " + (lit() ? "#" + Integer.toHexString(red) + Integer.toHexString(green) + Integer.toHexString(blue) + " radius " + radius : "out");
        }
    }

    /**
     * One prop as props.json has it: its clip, how long that is, when it breaks (a flat prop's: when its drawing
     * ends), its size in blocks when it is out, whether it stands on the floor (a flat prop hangs at a chest's
     * height above the floor it is stood on), what it is fitted to a unit by (fits: the height of the unit it was
     * drawn for; front: how far toward the camera its drawing hangs from its place; lean: where the middle of its
     * ink lies to one side of its place; all 0 for a prop that is stood as it is), how high its middle hangs (chest;
     * 0 for a prop on the floor), the prop it is a higher copy of (of; null for a prop of its own), and its lamp's
     * steps (none: no lamp, which is every prop of a fight since Dec 5).
     */
    record Def(String id, String clip, int ms, int breakMs, double wide, double deep, double tall, boolean ground, double fits, double front,
               double lean, double chest, String of, Beat erupt, Beat broke, List<Lamp> lamp) {
        boolean trial() {
            return id.startsWith("Rpg_Trial_");
        }

        /** The same prop with another lamp: a check tries lamps without a new build, and the calm setting has none. */
        Def withLamp(List<Lamp> other) {
            return new Def(id, clip, ms, breakMs, wide, deep, tall, ground, fits, front, lean, chest, of, erupt, broke, List.copyOf(other));
        }

        /** How this prop is stood for a unit with this box seen side on: its size for it and clear of its near side (Stage.hit); as it is if it has no fit. */
        Stage.Hit fit(Stage.Size box, boolean special, Stage.HitNumbers n) {
            return fits > 0 ? Stage.hit(box, special, fits, front, n) : new Stage.Hit(1, 0);
        }

        /**
         * How this prop is stood for a unit as one eye sees it (Stage.hit's other form; 0.1.18): its size for the
         * unit, on the line from its box's middle to the eye (0.1.27) and clear of its box that way, facing the eye,
         * its ink's middle on the unit. feet, eye: {f, r} in the lane; no eye: square on. No fit: at the feet, square.
         */
        Stage.HitPlace place(Stage.Size box, boolean enemy, boolean special, double[] feet, double[] eye, Stage.HitNumbers n) {
            return fits > 0 ? Stage.hit(box, enemy, special, feet, eye, fits, front, lean, n) : new Stage.HitPlace(1, feet[0], feet[1], 0, 1);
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

    /** A prop and its higher copies, the lowest first: the prop alone if it has none. */
    static List<Def> copies(Def def) {
        String own = def.of() != null ? def.of() : def.id();
        List<Def> out = new ArrayList<>();
        for (Def d : all().values()) if (d.id().equals(own) || own.equals(d.of())) out.add(d);
        out.sort(java.util.Comparator.comparingDouble(Def::chest));
        return out;
    }

    /**
     * The copy of a hit's prop that is stood for a unit (0.1.19): a hit is one size on every ordinary unit, so a
     * taller unit is reached by a copy hung higher, not by scaling. Of the prop's copies the one whose middle, at the
     * unit's scale, is nearest the unit's chest (an upright unit's) or flank (a beast's): Stage.level. A prop with no
     * fit, or with no copies, is itself.
     */
    static Def level(Def def, Stage.Size box, boolean special, Stage.HitNumbers n) {
        if (!(def.fits() > 0)) return def;
        List<Def> all = copies(def);
        if (all.size() < 2) return def;
        double[] chests = new double[all.size()];
        for (int i = 0; i < chests.length; i++) chests[i] = all.get(i).chest();
        return all.get(Stage.level(chests, Stage.scale(box, special, def.fits(), n), Stage.want(box, n)));
    }

    private static Beat beat(JsonObject o, String key) {
        if (!o.has(key)) return new Beat(null, null);
        JsonObject b = o.getAsJsonObject(key);
        return new Beat(b.has("system") ? b.get("system").getAsString() : null, b.has("sound") ? b.get("sound").getAsString() : null);
    }

    private static final java.util.regex.Pattern LAMP_WORD =
            java.util.regex.Pattern.compile("\\d+\\.(?:[0-9a-f]{3}\\.\\d+|off)(?:_\\d+\\.(?:[0-9a-f]{3}\\.\\d+|off))*");

    /** A colour of three levels, "#39f", and a radius as one step of a lamp; null if it is not such a colour. */
    static Lamp lamp(int ms, String color, int radius) {
        String c = color == null ? "" : color.startsWith("#") ? color.substring(1) : color;
        if (!c.matches("[0-9a-fA-F]{3}") || radius < 0 || radius > 30) return null;
        return new Lamp(ms, Character.digit(c.charAt(0), 16), Character.digit(c.charAt(1), 16), Character.digit(c.charAt(2), 16), radius);
    }

    /**
     * A lamp as one word of a command: steps joined by "_", each "ms.rgb.radius" or "ms.off", as
     * "0.39f.3_83.28c.3_183.146.2_417.off". Null if the word is not a lamp.
     */
    static List<Lamp> lamp(String word) {
        if (word == null || !LAMP_WORD.matcher(word.toLowerCase(java.util.Locale.ROOT)).matches()) return null;
        List<Lamp> out = new ArrayList<>();
        for (String step : word.toLowerCase(java.util.Locale.ROOT).split("_")) {
            String[] w = step.split("\\.");
            int ms = Integer.parseInt(w[0]);
            Lamp l = w[1].equals("off") ? Lamp.out(ms) : lamp(ms, w[1], Integer.parseInt(w[2]));
            if (l == null || (!out.isEmpty() && ms <= out.get(out.size() - 1).ms())) return null;
            out.add(l);
        }
        return out;
    }

    private static List<Lamp> lamp(JsonObject o) {
        List<Lamp> out = new ArrayList<>();
        if (!o.has("lamp")) return out;
        for (JsonElement e : o.getAsJsonArray("lamp")) {
            JsonObject s = e.getAsJsonObject();
            int ms = s.get("ms").getAsInt();
            Lamp l = s.has("color") ? lamp(ms, s.get("color").getAsString(), s.get("radius").getAsInt()) : Lamp.out(ms);
            if (l == null) throw new IllegalStateException("rpg/props.json: a lamp's step is no light: " + s);
            out.add(l);
        }
        return out;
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
                        !o.has("ground") || o.get("ground").getAsBoolean(), o.has("fits") ? o.get("fits").getAsDouble() : 0,
                        o.has("front") ? o.get("front").getAsDouble() : 0, o.has("lean") ? o.get("lean").getAsDouble() : 0,
                        o.has("chest") ? o.get("chest").getAsDouble() : 0, o.has("of") ? o.get("of").getAsString() : null,
                        beat(o, "erupt"), beat(o, "break"), List.copyOf(lamp(o))));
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

    /** The yaw that turns a prop's painted side along a direction of the lane, {toF, toR} (0, 1: the camera's side, as yaw(a)). */
    static float yaw(Arena a, double toF, double toR) {
        double x = a.fx * toF + a.rx * toR, z = a.fz * toF + a.rz * toR;
        return (float) Math.atan2(-x, -z);
    }

    /**
     * Where a hit's prop stands in the world for a unit and an eye, and how it is turned: the place Stage.hit gives
     * in the lane, at the height of the unit's feet. eye: where the camera is, in the world; null stands the prop for
     * an eye square on to the unit (Stage's own rule since 0.1.27: the world passes no eye of its making).
     */
    record Placed(Vector3d floor, float yaw, double scale) { }

    static Placed place(Def def, Arena a, Vector3d feet, Stage.Size box, boolean enemy, boolean special, Vector3d eye, Stage.HitNumbers n) {
        double[] at = a.lane(feet);
        Stage.HitPlace p = def.place(box, enemy, special, at, eye == null ? null : a.lane(eye), n);
        Vector3d w = a.at(p.f(), p.r(), 0);
        return new Placed(new Vector3d(w.x, feet.y, w.z), yaw(a, p.toF(), p.toR()), p.scale());
    }

    /**
     * Stands a prop on the floor at a point and starts its life. With atSpawn its clip is on the entity when it is
     * added; without, the clip is sent once the client has the entity. scale: 1 for the prop as it was built; any
     * other makes the model with Model.createScaledModel (0.7.7, read with javap: any scale above 0, with no regard
     * to the asset's MinScale and MaxScale, which only bound a random scale; it scales the model about its feet, as
     * the game scales a creature it spawns larger or smaller). Null if the pack's model is not loaded.
     */
    static Standing stand(Store<EntityStore> store, Def def, Vector3d floor, float yaw, double scale, boolean atSpawn, long now) {
        try {
            ModelAsset asset = ModelAsset.getAssetMap().getAsset(def.id());
            if (asset == null) {
                Quiet.note("no model named " + def.id() + " to stand");
                return null;
            }
            Model model = Math.abs(scale - 1) < 0.005 || !(scale > 0) ? Model.createUnitScaleModel(asset) : Model.createScaledModel(asset, (float) scale);
            if (!model.getAnimationSetMap().containsKey(def.clip())) {
                Quiet.note("the model " + def.id() + " has no animation set named " + def.clip());
                return null;
            }
            Holder<EntityStore> h = EntityStore.REGISTRY.newHolder();
            h.addComponent(TransformComponent.getComponentType(), new TransformComponent(new Vector3d(floor).add(0, LIFT, 0), new Rotation3f(0f, yaw, 0f)));
            h.addComponent(NetworkId.getComponentType(), new NetworkId(store.getExternalData().takeNextNetworkId()));
            h.addComponent(ModelComponent.getComponentType(), new ModelComponent(model));
            // a lamp that is lit from the clip's first frame is on the entity when it is added, as the clip is
            boolean lit = atSpawn && !def.lamp().isEmpty() && def.lamp().get(0).ms() == 0 && def.lamp().get(0).lit();
            if (atSpawn) {
                ActiveAnimationComponent playing = new ActiveAnimationComponent();
                playing.setPlayingAnimation(AnimationSlot.Status, def.clip());
                h.addComponent(ActiveAnimationComponent.getComponentType(), playing);
            }
            if (lit) h.addComponent(DynamicLight.getComponentType(), new DynamicLight(def.lamp().get(0).light()));
            h.ensureComponent(UUIDComponent.getComponentType());
            h.ensureComponent(Intangible.getComponentType());
            h.ensureComponent(EntityStore.REGISTRY.getNonSerializedComponentType());
            // should a run end without its tick, the world takes the prop away by itself
            TimeResource time = store.getResource(TimeResource.getResourceType());
            h.addComponent(DespawnComponent.getComponentType(), DespawnComponent.despawnInSeconds(time, (def.ms() + SEEN_AFTER + GONE_AFTER) / 1000f + 2f));
            Ref<EntityStore> ref = store.addEntity(h, AddReason.SPAWN);
            return ref == null ? null : new Standing(store, ref, def, new Vector3d(floor), atSpawn, now, lit ? 1 : 0);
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
        /** The lamp's next step. */
        private int step;

        Standing(Store<EntityStore> store, Ref<EntityStore> ref, Def def, Vector3d floor, boolean atSpawn, long now, int step) {
            this.store = store;
            this.ref = ref;
            this.def = def;
            this.floor = floor;
            this.atSpawn = atSpawn;
            this.start = now;
            this.step = step;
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
            while (step < def.lamp().size() && now - clip >= def.lamp().get(step).ms()) lamp(def.lamp().get(step++));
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

        /** Sets the prop's light to a step of its lamp: changed if it has one, added if not, taken off for "out". */
        private void lamp(Lamp l) {
            try {
                if (!l.lit()) {
                    store.removeComponentIfExists(ref, DynamicLight.getComponentType());
                    return;
                }
                DynamicLight have = store.getComponent(ref, DynamicLight.getComponentType());
                if (have != null) have.setColorLight(l.light());
                else store.addComponent(ref, DynamicLight.getComponentType(), new DynamicLight(l.light()));
            } catch (RuntimeException e) {
                Quiet.once("the lamp of " + def.id(), e);
            }
        }

        /** Takes the prop away at once (a run that is stopped). */
        void remove() {
            if (ref.isValid()) store.removeEntity(ref, RemoveReason.REMOVE);
        }

        /** A fight that is stopped takes its props with it: a lamp left lit would light an empty lawn until the world took the prop away. */
        @Override
        public void drop() {
            remove();
        }

        /**
         * The clip plays on the player's machine and stands still while time is stopped there: its beats (the
         * break, a lamp's steps) and its end come as much later here, or the prop would be taken away before its
         * clip had hidden it.
         */
        @Override
        public void held(int ms) {
            if (clip >= 0) clip += Math.max(0, ms);
        }
    }
}
