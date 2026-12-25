package dev.fragment.rpg.world;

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
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Glows;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.Wear;
import org.joml.Vector3d;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;

/**
 * Shows what each body wears (stage.Wear): one display entity a thing, a model of ours that goes where its body goes and plays
 * the clip the state says. The clip is on the entity as an ActiveAnimationComponent, which the game sends to every client the
 * entity becomes visible to, and a change of clip is sent to those who see it already (AnimationUtils.playAnimation; 0.8.3: the
 * component alone no longer tells them): so a player who joins late, or walks back, sees what everybody does.
 *
 * <p>None of them outlives the fight: a stopped fight takes them away with its runners, they are never saved with the world, and
 * each has a clock of its own that this class sets forward; should the fight's tick die, they go by themselves.
 *
 * <p>It is told by the cues the plates are told by: a keyword that goes on, comes again or goes off (PLATE keyword-on ...), a
 * shield (PLATE shield), and, for what a form puts on a body, the WORN cues.
 */
final class WornCue implements Runner {
    /** A body as this class needs it: where it stands now, which way it faces, its box, its name in the rules. */
    interface Body {
        Vector3d feet();

        boolean enemy();

        Stage.Size box();

        String name();

        /** Whether it is still there to be dressed. */
        boolean there();
    }

    private static final class Thing {
        Ref<EntityStore> ref;
        String clip;
        long began;
        long clock;
        final Vector3d at = new Vector3d();
    }

    /** How long a thing outlives the last tick of its fight, seconds. */
    private static final float ALONE = 20f;

    final Wear state;
    private final Supplier<Store<EntityStore>> store;
    private final Supplier<Arena> arena;
    private final Supplier<Vector3d> eye;
    private final Stage.HitNumbers hit;
    private final Map<Object, Body> bodies = new HashMap<>();
    private final Map<Wear.Worn, Thing> things = new HashMap<>();
    /** The tick it was run at last. */
    private long last;

    WornCue(Wear state, Supplier<Store<EntityStore>> store, Supplier<Arena> arena, Supplier<Vector3d> eye, Stage.HitNumbers hit) {
        this.state = state;
        this.store = store;
        this.arena = arena;
        this.eye = eye;
        this.hit = hit;
    }

    /** A fighter as a body: it is dressed while it stands. */
    private static Body body(BattleUnit u) {
        return new Body() {
            @Override
            public Vector3d feet() {
                return u.pos;
            }

            @Override
            public boolean enemy() {
                return u.unit.side == Unit.ENEMIES;
            }

            @Override
            public Stage.Size box() {
                return u.place != null ? u.place.size() : u.look != null ? u.look.box() : Look.PERSON;
            }

            @Override
            public String name() {
                return u.unit.name;
            }

            @Override
            public boolean there() {
                return u.live() && !u.down;
            }
        };
    }

    /** A place on the ground as a body: what lives over it stands there (stage.Glows). */
    private Body body(Glows.Spot s) {
        return new Body() {
            @Override
            public Vector3d feet() {
                return arena.get().at(s.f(), s.r(), s.up());
            }

            @Override
            public boolean enemy() {
                return false;
            }

            @Override
            public Stage.Size box() {
                return s.box();
            }

            @Override
            public String name() {
                return "the ground";
            }

            @Override
            public boolean there() {
                return arena.get() != null;
            }
        };
    }

    // ---- told by the fight

    /** A plate's cue: a word that is worn, or a shield. */
    void plate(BattleUnit u, Cue c, Beat act, long now) {
        if (u == null) return;
        bodies.computeIfAbsent(u, k -> body(u));
        state.plate(u, c, act == null ? null : act.move, now);
    }

    /** A blow has met its shield: what is left of it is told by the next cue. */
    void struck(BattleUnit u, long now) {
        if (u != null) state.struck(u, now);
    }

    /** Time stops for the player: a clip that is on its way stands still with everything else, and has as much longer to play. */
    @Override
    public void held(int ms) {
        state.held(Math.max(0, ms), last);
    }

    /** A WORN cue: what a form puts on a body. */
    void play(BattleUnit u, Cue c, long now) {
        if (c.what.equals("over")) state.over(now);                 // the last enemy has fallen: nobody's in particular
        if (u == null) return;
        bodies.computeIfAbsent(u, k -> body(u));
        if (!state.cue(u, c, now)) Quiet.note("a worn cue nobody knows: " + c);
    }

    /** A fighter this class may be told to dress by others (stage.Marked); as itself. */
    BattleUnit known(BattleUnit u) {
        if (u != null) bodies.computeIfAbsent(u, k -> body(u));
        return u;
    }

    /** A check dresses a creature of its own. */
    void dress(Object who, Body body) {
        bodies.put(who, body);
    }

    // ---- shown

    /** Nothing of it is seen, though it is still worn (SceneCue.bare). */
    boolean hidden;

    @Override
    public boolean run(long now) {
        last = now;
        List<Wear.Worn> worn = hidden ? List.of() : state.worn(now);
        Set<Wear.Worn> seen = new HashSet<>(worn);
        things.entrySet().removeIf(e -> {
            if (seen.contains(e.getKey())) return false;
            take(e.getValue());
            if (e.getKey().who instanceof Glows.Spot) bodies.remove(e.getKey().who);
            return true;
        });
        for (Wear.Worn w : worn) {
            if (w.who instanceof Glows.Spot s) bodies.computeIfAbsent(s, k -> body(s));
            Body b = bodies.get(w.who);
            if (b == null || !b.there() && !w.leaving()) {
                state.off(w.who, w.key, now);
                continue;
            }
            Thing t = things.computeIfAbsent(w, k -> new Thing());
            try {
                show(w, t, b, now);
            } catch (RuntimeException e) {
                Quiet.once("showing what is worn: " + w.look.word(), e);
            }
        }
        return true;
    }

    @Override
    public void drop() {
        state.clear();
        for (Thing t : things.values()) take(t);
        things.clear();
        bodies.clear();
    }

    private void take(Thing t) {
        if (t.ref != null && t.ref.isValid()) store.get().removeEntity(t.ref, RemoveReason.REMOVE);
        t.ref = null;
    }

    /** Where a worn thing stands in the world, how it is turned, how large it is. */
    record Placed(Vector3d at, float yaw, double scale) { }

    static Placed place(Wear state, Wear.Look look, Body b, Arena a, Vector3d eye, Stage.HitNumbers hit) {
        Vector3d feet = b.feet();
        Stage.Size box = b.box();
        double[] lane = a.lane(feet);
        double[] from = eye == null ? null : new double[]{a.lane(eye)[0], a.lane(eye)[1], eye.y - feet.y};
        Wear.Anchor on = state.anchor(look, b.name(), box);
        if (on == null) {                               // on its near side, on the line from there to the eye
            Stage.HitPlace p = Stage.hit(box, b.enemy(), false, lane, from, new Stage.Picture(box.tall(), 0, 0, 0), hit);
            Vector3d w = a.at(p.f(), p.r(), 0);
            return new Placed(new Vector3d(w.x, feet.y + p.up(), w.z), Prop.yaw(a, p.toF(), p.toR()), Wear.side(box));
        }
        double f = lane[0] + (b.enemy() ? -1 : 1) * on.ahead(), r = lane[1];
        Vector3d w = a.at(f, r, 0);
        // round a long body it lies along the lane, as the body does; anything else is turned to the eye
        boolean along = look.at().equals("feet") && look.beast() && !Stage.upright(box);
        if (look.whole()) from = new double[]{f + (b.enemy() ? -1 : 1), r};             // a boss's own thing looks where the boss looks: at the others
        double df = from == null || along ? 0 : from[0] - f, dr = from == null || along ? 1 : from[1] - r, far = Math.hypot(df, dr);
        return new Placed(new Vector3d(w.x, feet.y + on.up(), w.z), far < 1e-9 ? Prop.yaw(a) : Prop.yaw(a, df / far, dr / far), on.scale());
    }

    private void show(Wear.Worn w, Thing t, Body b, long now) {
        Arena a = arena.get();
        if (a == null) return;
        Placed p = place(state, w.look, b, a, eye.get(), hit);
        String clip = state.clip(w, now);
        long began = state.began(w, now);
        Store<EntityStore> s = store.get();
        if (t.ref == null || !t.ref.isValid()) {
            if (t.clock != 0 && now < t.clock) return;          // it could not be stood: not every tick again
            t.clock = now + 2000;
            t.ref = stand(s, w.look.model(b.box()), clip, p);
            t.clip = clip;
            t.began = began;
            t.at.set(p.at());
            return;
        }
        if (!clip.equals(t.clip) || began != t.began) {
            t.clip = clip;
            t.began = began;
            ActiveAnimationComponent playing = s.getComponent(t.ref, ActiveAnimationComponent.getComponentType());
            if (playing != null) playing.setPlayingAnimation(AnimationSlot.Status, clip);       // for whoever sees it from now on
            AnimationUtils.playAnimation(t.ref, AnimationSlot.Status, null, clip, true, s);     // and for whoever sees it already
        }
        if (t.at.distanceSquared(p.at()) > 1e-6) {
            t.at.set(p.at());
            TransformComponent tc = s.getComponent(t.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(new Vector3d(p.at()));
        }
        if (now > t.clock) {
            t.clock = now + 5000;
            DespawnComponent d = s.getComponent(t.ref, DespawnComponent.getComponentType());
            if (d != null) d.setDespawn(DespawnComponent.despawnInSeconds(s.getResource(TimeResource.getResourceType()), ALONE).getDespawn());
        }
    }

    /** The entity that shows a model at a place with a clip on it from its first frame; null if the pack has no such model. */
    static Ref<EntityStore> stand(Store<EntityStore> store, String id, String clip, Placed p) {
        ModelAsset asset = ModelAsset.getAssetMap().getAsset(id);
        if (asset == null) {
            Quiet.note("no model named " + id + " to wear");
            return null;
        }
        Model model = Math.abs(p.scale() - 1) < 0.005 ? Model.createUnitScaleModel(asset) : Model.createScaledModel(asset, (float) p.scale());
        return stand(store, model, clip, p.at(), new Rotation3f(0f, p.yaw(), 0f));
    }

    /** ... for a model as it is, turned as it is to be; clip null: it plays by itself. */
    static Ref<EntityStore> stand(Store<EntityStore> store, Model model, String clip, Vector3d at, Rotation3f turn) {
        if (!Realm.lives(store, at)) return null;
        Holder<EntityStore> h = EntityStore.REGISTRY.newHolder();
        h.addComponent(TransformComponent.getComponentType(), new TransformComponent(new Vector3d(at), turn));
        h.addComponent(NetworkId.getComponentType(), new NetworkId(store.getExternalData().takeNextNetworkId()));
        h.addComponent(ModelComponent.getComponentType(), new ModelComponent(model));
        if (clip != null) {
            ActiveAnimationComponent playing = new ActiveAnimationComponent();
            playing.setPlayingAnimation(AnimationSlot.Status, clip);
            h.addComponent(ActiveAnimationComponent.getComponentType(), playing);
        }
        h.ensureComponent(UUIDComponent.getComponentType());
        h.ensureComponent(Intangible.getComponentType());
        h.ensureComponent(EntityStore.REGISTRY.getNonSerializedComponentType());
        h.addComponent(DespawnComponent.getComponentType(), DespawnComponent.despawnInSeconds(store.getResource(TimeResource.getResourceType()), ALONE));
        return store.addEntity(h, AddReason.SPAWN);
    }
}
