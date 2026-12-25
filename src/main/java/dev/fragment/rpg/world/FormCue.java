package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.asset.type.model.config.Model;
import com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.modules.entity.DespawnComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ActiveAnimationComponent;
import com.hypixel.hytale.server.core.modules.entity.component.EntityScaleComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.player.PlayerSkinComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.physics.util.PhysicsMath;
import com.hypixel.hytale.server.core.modules.time.TimeResource;
import com.hypixel.hytale.server.core.modules.time.WorldTimeResource;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Casts;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Extras;
import dev.fragment.rpg.stage.Forms;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Shows what the forms bring onto the stage (stage.Extras; Dec 22): SHOT, GUEST, LINK, BODY and SKY cues. What flies, stands beside the
 * band or hangs between two bodies is a display entity each, made as a worn thing is (WornCue.stand) and moved every tick to where
 * the state says it is. How a body looks is an entity effect of ours that is renewed for as long as the state holds it, and an entity's
 * scale. The sky is the player's own hour (Light), given back as it was.
 *
 * <p>Nothing of it outlives the fight: a stopped fight drops it with its runners, no entity is saved, each has a clock of its own that
 * is set forward here, a colour runs out by itself, and a body's size is given back.
 */
final class FormCue implements Runner {
    /** The entity effects that colour a body for as long as a state holds (assets/Server/Entity/Effects/FragmentRPG). */
    static final String LOOK = "FragmentRPG_Look_";
    /** A colour is put on for so long, seconds, and put on again so long after, ms: it runs out by itself should the fight die. */
    private static final float COLOUR = 3f;
    private static final int AGAIN = 2000;

    private static final class Thing {
        Ref<EntityStore> ref;
        boolean tried;
        String clip;
        long began, clock;
        double size = 1;
        final Vector3d at = new Vector3d();
        Rotation3f turn;
    }

    private record Colour(String id, long again) { }

    final Extras state;
    /** What is gathered in a hand and what flies from it: the same show, whether a form brings it or a plain move. */
    final Casts casts = new Casts();
    private final Battle b;
    private final Map<Object, Thing> things = new IdentityHashMap<>();
    /** The enemies' own bodies as they came in, by name: one of them may stand up again as a friend. */
    private final Map<String, Model> bodies = new HashMap<>();
    private final Map<Unit, Colour> colours = new IdentityHashMap<>();
    /** The hour the player was shown last, or NaN when it is the fight's own. */
    private double hour = Double.NaN;

    FormCue(Battle b) {
        this.b = b;
        this.state = new Extras(Forms.defaults(), b.options.reduced);
    }

    /** A player whom a crash left a giant is their own size again as they come back: the game saves an entity's scale with it. */
    static void mend(Store<EntityStore> store, Ref<EntityStore> player) {
        EntityScaleComponent c = store.getComponent(player, EntityScaleComponent.getComponentType());
        if (c == null || Math.abs(c.getScale() - 1) < 0.01) return;
        for (Forms.Row row : Forms.defaults().rows()) {
            for (Forms.Line l : row.holds()) if ("grow".equals(l.where()) && c.getScale() > 1 && c.getScale() < l.size() + 0.01) c.setScale(1);
        }
        clothes(store, player);
    }

    private final Extras.Where where = new Extras.Where() {
        private BattleUnit there(Unit u) {
            BattleUnit x = b.of(u);
            return x == null || !x.live() || b.arena == null ? null : x;
        }

        @Override
        public double[] feet(Unit u) {
            BattleUnit x = there(u);
            if (x == null) return null;
            double[] l = b.arena.lane(x.pos);
            return new double[]{l[0], l[1], x.pos.y - b.arena.middle.y};
        }

        @Override
        public double[] stands(Unit u) {
            BattleUnit x = there(u);
            return x == null || x.place == null ? feet(u) : new double[]{x.place.f(), x.place.r(), 0};
        }

        @Override
        public double[] middle(Unit u) {
            double[] at = feet(u);
            if (at == null) return null;
            Stage.Size box = box(u);
            return new double[]{at[0] + (u.side == Unit.ENEMIES ? -1 : 1) * Stage.middle(box), at[1], at[2] + Stage.want(box, b.look.hit())};
        }

        @Override
        public Stage.Size box(Unit u) {
            BattleUnit x = b.of(u);
            return x != null && x.place != null ? x.place.size() : x != null && x.look != null ? x.look.box() : Look.PERSON;
        }

        @Override
        public double[] eye() {
            if (b.overEye == null || b.arena == null) return null;
            double[] l = b.arena.lane(b.overEye);
            return new double[]{l[0], l[1], b.overEye.y - b.arena.middle.y};
        }

        @Override
        public List<Unit> side(int side) {
            List<Unit> out = new ArrayList<>();
            for (BattleUnit x : side == Unit.ENEMIES ? b.foes : b.party) if (x.live() && !x.down) out.add(x.unit);
            return out;
        }

        @Override
        public boolean back(Unit u) {
            BattleUnit x = b.of(u);
            return (x == null ? u.rank : x.row()) == UnitDef.Rank.BACK;
        }
    };

    /** A cue of one of its five kinds. */
    void play(Cue c, long now) {
        if (b.look.form("extras") <= 0) return;
        dev.fragment.rpg.stage.Forms.Shot shot = c.kind == Cue.Kind.SHOT ? Forms.defaults().shot(c.text) : null;
        Extras.Hand hand = shot == null || c.unit == null ? null : casts.lets(c.unit, shot.model(), now, where);      // what was drawn is what is shot
        if (!state.play(c, now, c.kind == Cue.Kind.SHOT ? b.look.flightLead() : 0, hand)) Quiet.note("a form's cue with nothing to show for it: " + c);
        else if (c.kind == Cue.Kind.SHOT) show(now);                    // it leaves with its cue, not a tick after
    }

    /** A wind-up brings a body of ours together in the hand of whoever makes it; false: it is none of ours. */
    boolean gathers(Unit u, String model, Unit to, boolean will, int ms, long now) {
        if (!casts.gather(u, model, to, will, ms, now)) return false;
        show(now);
        return true;
    }

    /** ... and leaves for its mark, there in so many ms; false: it is none of ours. */
    boolean flies(Unit u, Unit to, String model, int ms, long now) {
        if (b.arena == null || !casts.fly(u, to, model, ms, now, where)) return false;
        show(now);
        return true;
    }

    /** A move let go of over a whole side comes down on each of those it hits, as it lands on them; false: it is none of ours. */
    boolean falls(Cue travel, String model, long now) {
        if (Casts.look(model) == null) return false;
        for (Map.Entry<Unit, Integer> e : Casts.marks(b.segment(), travel).entrySet()) casts.falls(e.getKey(), model, now + e.getValue(), now);
        show(now);
        return true;
    }

    /** ... or is thrown into the middle of them. */
    boolean lobs(Cue travel, String model, int ms, long now) {
        if (b.arena == null || Casts.look(model) == null || !casts.lobs(travel.unit, Casts.marks(b.segment(), travel).keySet(), model, ms, now, where)) return false;
        show(now);
        return true;
    }

    /** Nobody and nothing that stands or hangs there is seen, though it is there (SceneCue.bare). */
    boolean hidden;

    @Override
    public boolean run(long now) {
        for (BattleUnit u : b.foes) {
            if (bodies.containsKey(u.unit.name) || !u.live()) continue;
            ModelComponent m = b.store().getComponent(u.ref, ModelComponent.getComponentType());
            if (m != null && m.getModel() != null) bodies.put(u.unit.name, m.getModel());
        }
        if (!hidden) show(now);
        else if (!things.isEmpty()) {
            for (Thing t : things.values()) take(t);
            things.clear();
        }
        try {
            looks(now);
        } catch (RuntimeException e) {
            Quiet.once("how a body looks", e);
        }
        try {
            sky(now);
        } catch (RuntimeException e) {
            Quiet.once("a form's hour", e);
        }
        return true;
    }

    @Override
    public void drop() {
        state.clear();
        casts.clear();
        for (Thing t : things.values()) take(t);
        things.clear();
        for (Map.Entry<Unit, Colour> e : colours.entrySet()) fade(b.of(e.getKey()), e.getValue());
        colours.clear();
        for (BattleUnit u : b.all()) if (u.grown != 1) grow(u, 1);
        if (!Double.isNaN(hour)) back();
    }

    // ---- what flies, stands beside them, hangs between two

    private void show(long now) {
        if (b.arena == null) return;
        Set<Object> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        List<Extras.Shown> all = new ArrayList<>(state.shown(now, where));
        all.addAll(casts.shown(now, where));
        for (Extras.Shown s : all) {
            seen.add(s.key());
            try {
                show(s, things.computeIfAbsent(s.key(), k -> new Thing()), now);
            } catch (RuntimeException e) {
                Quiet.once("showing " + s.model(), e);
            }
        }
        things.entrySet().removeIf(e -> {
            if (seen.contains(e.getKey())) return false;
            take(e.getValue());
            return true;
        });
    }

    private void show(Extras.Shown s, Thing t, long now) {
        Vector3d at = b.arena.at(s.at()[0], s.at()[1], s.at()[2]);
        Rotation3f turn = turn(s, at);
        Store<EntityStore> store = b.store();
        boolean set = s.clip() != null && s.clip().indexOf(':') > 0;        // a clip of one of the game's item sets, as a creature's bite is
        if (t.ref == null) {
            if (t.tried) return;                                            // it could not be stood: not every tick again
            t.tried = true;
            Model m = model(s.model(), s.size());
            if (m == null) return;
            t.ref = WornCue.stand(store, m, set ? null : s.clip(), at, turn);
            t.clip = set ? null : s.clip();
            t.began = s.began();
            t.size = s.size();
            t.clock = now + 5000;
            t.at.set(at);
            t.turn = turn;
            if (!set) return;
        }
        if (t.ref == null || !t.ref.isValid()) return;
        if (s.clip() != null && (!s.clip().equals(t.clip) || s.began() != t.began)) {
            t.clip = s.clip();
            t.began = s.began();
            if (set) {
                int i = s.clip().indexOf(':');
                AnimationUtils.playAnimation(t.ref, AnimationSlot.Action, s.clip().substring(0, i), s.clip().substring(i + 1), true, store);
            } else {
                ActiveAnimationComponent playing = store.getComponent(t.ref, ActiveAnimationComponent.getComponentType());
                if (playing != null) playing.setPlayingAnimation(AnimationSlot.Status, s.clip());
                AnimationUtils.playAnimation(t.ref, AnimationSlot.Status, null, s.clip(), true, store);
            }
        }
        TransformComponent tc = store.getComponent(t.ref, TransformComponent.getComponentType());
        if (tc != null && t.at.distanceSquared(at) > 1e-6) {
            t.at.set(at);
            tc.setPosition(at);
        }
        if (tc != null && !t.turn.equals(turn)) {
            t.turn = turn;
            tc.setRotation(new Rotation3f(turn));
        }
        if (Math.abs(s.size() - t.size) > 0.01) {                           // it is larger or smaller than it was made
            t.size = s.size();
            scale(store, t.ref, s.size());
        }
        if (now > t.clock) {
            t.clock = now + 5000;
            DespawnComponent d = store.getComponent(t.ref, DespawnComponent.getComponentType());
            if (d != null) d.setDespawn(DespawnComponent.despawnInSeconds(store.getResource(TimeResource.getResourceType()), 20f).getDespawn());
        }
    }

    /** Which way it is turned: to the eye, or along the way it goes or looks. */
    private Rotation3f turn(Extras.Shown s, Vector3d at) {
        float spin = (float) (2 * Math.PI * s.spin());
        if (s.to() == null) {
            Vector3d eye = b.overEye;
            return new Rotation3f(0f, (eye == null ? Prop.yaw(b.arena) : (float) Math.atan2(-(eye.x - at.x), -(eye.z - at.z))) + spin, 0f);
        }
        Vector3d d = b.arena.at(s.to()[0], s.to()[1], s.to()[2]).sub(b.arena.middle);
        if (d.lengthSquared() < 1e-12) d.set(b.arena.fx, 0, b.arena.fz);
        return new Rotation3f(PhysicsMath.pitchFromDirection(d.x, d.y, d.z), PhysicsMath.headingFromDirection(d.x, d.z) + spin, 0f);
    }

    /** A model of the pack or the game at a size, or an enemy's own body (= and its name). Null if there is none. */
    private Model model(String id, double size) {
        if (id.startsWith("=")) {
            Model m = bodies.get(id.substring(1));
            if (m == null) Quiet.note("no body of a " + id.substring(1) + " was seen in this fight");
            return m;
        }
        ModelAsset asset = ModelAsset.getAssetMap().getAsset(id);
        if (asset == null) {
            Quiet.note("no model named " + id + " for a form");
            return null;
        }
        Model m = Math.abs(size - 1) < 0.005 ? Model.createUnitScaleModel(asset) : Model.createScaledModel(asset, (float) size);
        return b.options.reduced && m.getLight() != null ? unlit(m) : m;
    }

    /** The same model without its lamp: with motion reduced nothing lights the stage. */
    static Model unlit(Model m) {
        return new Model(m.getModelAssetId(), m.getScale(), m.getRandomAttachmentIds(), m.getConditionalAttachmentIds(), m.getAttachments(), m.getBoundingBox(), m.getModel(), m.getTexture(), m.getGradientSet(), m.getGradientId(),
                m.getEyeHeight(), m.getCrouchOffset(), m.getSittingOffset(), m.getSleepingOffset(), m.getAnimationSetMap(), m.getCamera(), null, m.getParticles(), m.getTrails(), m.getBlockCollisionEffects(),
                m.getPhysicsValues(), m.getDetailBoxes(), m.getPhobia(), m.getPhobiaModelAssetId());
    }

    private void take(Thing t) {
        if (t.ref != null && t.ref.isValid()) b.store().removeEntity(t.ref, RemoveReason.REMOVE);
        t.ref = null;
    }

    /** The size an entity is drawn at, whatever its model's own is (EntityScaleBoundingBoxSystem: the entity's scale replaces the model's). */
    private static void scale(Store<EntityStore> store, Ref<EntityStore> ref, double size) {
        EntityScaleComponent c = store.getComponent(ref, EntityScaleComponent.getComponentType());
        if (c != null) c.setScale((float) size);
        else store.putComponent(ref, EntityScaleComponent.getComponentType(), new EntityScaleComponent((float) size));
    }

    // ---- how a body looks

    private void looks(long now) {
        int steps = (int) b.look.form("grow");
        for (Unit u : state.dressed()) {
            BattleUnit x = b.of(u);
            if (x == null || !x.live()) continue;
            String colour = state.tint(u), id = colour == null ? null : LOOK + Character.toUpperCase(colour.charAt(0)) + colour.substring(1);
            Colour has = colours.get(u);
            if (has != null && !has.id.equals(id)) {
                fade(x, has);
                colours.remove(u);
                has = null;
            }
            if (id != null && (has == null || now >= has.again)) {
                TintCue.effect(b.store(), x.ref, id, COLOUR);
                colours.put(u, new Colour(id, now + AGAIN));
            }
            double size = steps <= 0 ? 1 : state.size(u, now, steps);           // 0: nobody grows
            if (Math.abs(size - x.grown) > 0.004) grow(x, size);
        }
    }

    /** A colour ends now: the same effect again for one moment, in place of the rest of it. */
    private void fade(BattleUnit x, Colour c) {
        if (x != null && x.live()) TintCue.effect(b.store(), x.ref, c.id, 0.05f);
    }

    /** A body is so many times its own size: as it is drawn, and in what is worked out from its box. */
    private void grow(BattleUnit x, double size) {
        if (x.live()) {
            scale(b.store(), x.ref, Lineup.scale(b.store(), x.ref) * size);
            if (clothes(b.store(), x.ref)) {
                long at = System.currentTimeMillis();
                for (long in : CLOTHES) {
                    b.runners.add(now -> {
                        if (now < at + in) return true;
                        if (x.live()) clothes(b.store(), x.ref);
                        return false;
                    });
                }
            }
        }
        x.stands(x.elsewhere, size);
        if (x.unit.side == Unit.PARTY) b.reframe();
    }

    /** When a player's clothes are sent once more after his size changed, ms: the client may have built the body after they came. */
    private static final long[] CLOTHES = {70, 300};

    /**
     * A player's own hair and clothes are sent apart from his body, and the client leaves them off when it builds the body anew at another
     * size (seen in the game, Dec 24: from "Giant" on he stood there bare until the next world). So they are sent again with every change.
     */
    static boolean clothes(Store<EntityStore> store, Ref<EntityStore> ref) {
        PlayerSkinComponent skin = store.getComponent(ref, PlayerSkinComponent.getComponentType());
        if (skin == null) return false;
        skin.setNetworkOutdated();
        return true;
    }

    // ---- the hour

    /** The hour the player would see without a form: the fight's (stage.json light), the night a journey is in, or the world's clock. */
    private double own() {
        if (b.look.lightHour() > 0) return b.look.lightHour();
        double night = b.foot == null ? Double.NaN : b.foot.skyHour();
        if (!Double.isNaN(night)) return night;
        return b.store().getResource(WorldTimeResource.getResourceType()).getDayProgress() * WorldTimeResource.HOURS_PER_DAY;
    }

    private void sky(long now) {
        double h = state.hour(now, own());
        if (Double.isNaN(h)) {
            if (!Double.isNaN(hour)) back();
        } else if (Double.isNaN(hour) || Math.abs(h - hour) > 0.04) {
            hour = h;
            Light.hold(b.store(), b.player, h);
        }
    }

    /** The sky is the player's own again. */
    private void back() {
        hour = Double.NaN;
        if (b.look.lightHour() > 0) Light.hold(b.store(), b.player, b.look.lightHour());
        else if (b.foot != null) b.foot.sky(b.store());
        else Light.restore(b.store(), b.player);
    }
}
