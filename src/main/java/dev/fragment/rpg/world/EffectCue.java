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
import com.hypixel.hytale.server.core.modules.entity.DespawnComponent;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.tracker.NetworkId;
import com.hypixel.hytale.server.core.modules.physics.util.PhysicsMath;
import com.hypixel.hytale.server.core.modules.time.TimeResource;
import com.hypixel.hytale.server.core.universe.world.ParticleUtil;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Casts;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * EFFECT cues: Hytale's own particle systems for now (look.json), at the unit, along a bolt's path, or rolling along the
 * side an area skill hits. Our own systems (gather, travel, land, stay) are P3's work; the roles are already the ones
 * they will play. The first of ours are where a hit lands: a name that is a prop's (props.json) is stood as a model
 * instead of played as particles (0.1.17: ice lands as the ice impact, a wolf's and a bear's blows as the claw swipe).
 */
final class EffectCue {
    private EffectCue() { }

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        String role = c.what;
        String key = c.text;
        switch (role) {
            case "gather" -> {                      // a body of ours that comes together in the hand, or one of the game's systems at the chest
                if (u == null) return;
                Casts.Held held = Casts.held(b.segment(), c, b.look.gathers(c.asset, b.action(c), key), b.look.flies(b.action(c), key), b.look.lobs(b.action(c), key), dev.fragment.rpg.stage.Forms.defaults());
                if (Casts.NONE.equals(held.model()) || b.forms().gathers(c.unit, held.model(), held.to(), held.will(), Math.max(1, c.lasts), now)) return;
                particle(b, held.model(), chest(u), b.look.seconds("gather"));
            }
            case "travel" -> {
                if (u == null) return;
                BattleUnit to = b.of(c.other);
                int ms = Math.max(1, c.lasts);
                // a bolt at one target flies: the game's own projectile for the element, if look.json names one. The
                // client shows a moving model late (SHOWN_LATE), so it flies its way in less than the travel, to be
                // seen arriving as its hit lands (0.1.18 in the game: an ice hit showed two frames before its bolt)
                String model = to != null && c.asset == null ? b.look.flies(b.action(c), key) : null;
                if (Casts.NONE.equals(model)) return;                                           // it is a line, or armour that closes round a friend: nothing is thrown
                if (model != null && b.forms().flies(c.unit, c.other, model, flightMs(ms, b.look.flightLead()), now)) return;      // (Dec 24) what was gathered leaves
                if (model != null && fly(b, model, way(b, u, to), now, flightMs(ms, b.look.flightLead()))) return;
                if (to == null && b.forms().falls(c, b.look.falls(b.action(c), key), now)) return;                  // arrows out of the sky, on each of them
                if (to == null && b.forms().lobs(c, b.look.lobs(b.action(c), key), flightMs(ms, b.look.flightLead()), now)) return;      // a bomb, into the middle of them
                if (to == null && WaveCue.send(b, c, now)) return;           // at a whole rank or side: a wave along the ground (stage.Waves)
                String id = to != null ? pick(b, c, "travel", key) : null;
                if (id != null) b.runners.add(new Trail(b, id, chest(u), chest(to), now, ms, 0));
            }
            case "land" -> {
                if (u == null) return;
                // the action in play says whose blow it is: a wolf's Bite and a bear's Maul are claws (look.json lands)
                dev.fragment.rpg.stage.Beat act = b.action(c);
                boolean aid = act != null && act.unit != null && act.unit.side == u.unit.side;
                String landing = b.look.landing(c.asset, act, key, aid, u.unit.side != Unit.ENEMIES && now - u.rose < 120);
                land(b, landing, u, now);
                if (aid && b.gave != act) {             // the first of those a move helps: the one who gives is seen too
                    b.gave = act;
                    BattleUnit by = b.of(act.unit);
                    String gives = b.look.gives(act);
                    if (gives != null && by != null && by.live() && !by.down) land(b, gives, by, now);
                }
                String under = aid || b.options.reduced || b.segment() == null ? null : b.look.under(landing, dev.fragment.rpg.stage.Blow.at(b.segment(), c.at));
                if (under != null) land(b, under, u, now);          // a heavy one, to the ground beneath him
            }
            case "scene" -> {                       // a piece of a great move: it lies on the ground, where its word says; a calm fight has none
                if (u != null && !b.options.reduced) scene(b, c, u, now);
            }
            // laid over a blow's own landing (a critical, the blow that ends a life), or in its place (a miss, a guard)
            case "crit", "kill", "miss", "guard" -> {
                if (u != null) land(b, b.look.effect(role, null), u, now);
            }
            case "shield" -> b.worn().struck(u, now);          // worn: its PLATE cue, in the same instant, has the plates come, or answer the blow (Wear)
            case "stay-unit" -> {                   // worn; what has nothing to wear stands at it for a moment (one cell of a wave: look.json stay-unit)
                if (u != null && b.worn().state.of(key) == null) WaveCue.stands(b, u, b.look.effect("stay-unit", key), now);
            }
            case "stay-ground" -> {                 // for as long as the status is worn (its PLATE keyword-off lifts it)
                if (u != null) b.ground().left(b, u, key, now);
            }
            default -> Quiet.note("an effect cue with no system: " + role);
        }
    }

    /** What a name of look.json plays on a unit: a prop is stood for it, anything else is a particle system at its chest. */
    static void land(Battle b, String id, BattleUnit u, long now) {
        if (Look.NOTHING.equals(id)) return;            // what comes of it shows by itself (a wall, a shield of slabs)
        Prop.Def prop = Prop.def(id);
        if (prop == null) particle(b, id, chest(u), b.look.seconds("land"));
        else if (prop.round() <= 0) stand(b, prop, u, now);
        else if (now - u.given >= Look.APART) {         // what he is given: one thing at a time
            u.given = now;
            stand(b, prop, u, now);
        }
    }

    /** A piece of a great move (rpg/tricks.json, great): square to the lane, at the unit's feet or in the middle of its rank or its side as they stand now. */
    private static void scene(Battle b, Cue c, BattleUnit u, long now) {
        Prop.Def def = Prop.def(c.asset);
        dev.fragment.rpg.stage.Grounds.Place at = b.arena == null ? null : GroundCue.place(b, c);
        if (def == null || at == null) {
            if (def == null) Quiet.note("no prop named " + c.asset + " for a great move");
            return;
        }
        Vector3d floor = b.arena.at(at.f(), at.r(), 0);
        Prop.Placed p = Prop.place(def, b.arena, new Vector3d(floor.x, u.pos.y, floor.z), u.place.size(), u.unit.side == Unit.ENEMIES, false, null, b.look.hit());
        Prop.Standing s = Prop.stand(b.store(), def, p.floor(), p.yaw(), gathers(c, u.unit), true, now);
        if (s != null) b.runners.add(s);
    }

    /** How large a piece of a great move is: what gathers round a mini-boss or a boss is larger, as they are; what lies among those it struck is as it was built. */
    static double gathers(Cue c, Unit u) {
        return "it".equals(c.word) && dev.fragment.rpg.stage.Moments.star(u) ? 1.3 : 1;
    }

    /** The system the cue names (actions.json's asset), or look.json's stand-in for its role and element. */
    private static String pick(Battle b, Cue c, String role, String key) {
        return c.asset != null ? c.asset : b.look.effect(role, key);
    }

    /**
     * A hit that is a prop (P3 rule 9): the model stood for the unit and for the eye that sees it (Stage.hit: on the
     * line from the middle of its box to the eye and clear of its box that way, its painted side turned to the eye,
     * the middle of its ink on the unit), its clip on it from its first frame. The eye is the shot in use, else the overview's: the
     * overview sees the units at the ends of the line from up to 37 degrees off, and a hit hung toward the lane's
     * side lay beside a Trork Warrior (0.1.17 in the game). The fight runs the prop, and a fight that is stopped takes
     * it away.
     *
     * <p>Since 0.1.19 (Angel, Dec 5) the picture is one size on every ordinary unit and larger only on a special
     * enemy (a mini-boss, a boss: the rules' role); the model is lifted until its middle is where the unit is hit; and
     * it has no lamp. A prop that still carries a lamp (a trial) loses it with motion reduced. A blow that comes from
     * one side has a model for each (Def.from): what lands on one of the party was struck by an enemy.
     */
    static void stand(Battle b, Prop.Def def, BattleUnit u, long now) {
        Stage.Size box = u.place != null ? u.place.size() : u.look != null ? u.look.box() : Look.PERSON;
        boolean special = dev.fragment.rpg.stage.Moments.star(u.unit);
        Prop.Def own = def.from(u.unit.side != Unit.ENEMIES);
        Prop.Def lit = b.options.reduced ? own.withLamp(List.of()) : own;
        Prop.Standing s;
        if (b.arena == null) {
            s = Prop.stand(b.store(), lit, new Vector3d(u.pos), 0f, own.fit(box, special, b.look.hit()).scale(), true, now);
        } else {
            Vector3d eye = b.camera.eye() != null ? b.camera.eye() : b.overEye;
            Prop.Placed p = Prop.place(own, b.arena, u.pos, box, u.unit.side == Unit.ENEMIES, special, eye, b.look.hit());
            // what lies on the ground round two who stand close lies one a hair over the other, not in one plane
            if (own.round() > 0) p.floor().add(0, 0.012 * b.all().indexOf(u), 0);
            s = Prop.stand(b.store(), lit, p.floor(), p.yaw(), p.scale(), true, now);
        }
        if (s != null) {
            b.runners.add(s);
            b.hitStood(now);
        }
    }

    static Vector3d chest(BattleUnit u) {
        return new Vector3d(u.pos).add(0, u.player ? 1.1 : 0.9, 0);
    }

    /** Where a bolt leaves its caster: chest high, half a block toward the target, so it does not start inside the model. */
    static Vector3d hand(Battle b, BattleUnit u, BattleUnit to) {
        Vector3d from = chest(u);
        Vector3d d = new Vector3d(to.pos).sub(u.pos);
        d.y = 0;
        if (d.lengthSquared() > 1e-6) from.add(d.normalize().mul(0.5));
        return from;
    }

    /**
     * Flies one of the game's own projectile models from one point to another over ms, then takes it away: an arrow
     * that flies (fault 1), an ice bolt that travels instead of a row of puffs that stands (fault 7). The model is a
     * name, and it brings its own trail and particles (Server/Models/Projectiles: Arrow_Crude has its ribbons, Ice_Bolt
     * the IceBall mist). The carrier is a bare display entity, as the fishing plugin's float label is: a transform, a
     * network id, the model; intangible, never saved, with a despawn timer of its own should the fight forget it. It
     * turns as the game turns its own projectiles (PhysicsMath.headingFromDirection and pitchFromDirection, 0.7.7).
     * False if the model is not in the game (the caller falls back to a particle trail).
     */
    static boolean fly(Battle b, String model, Stage.Path way, long now, int ms) {
        if (model == null) return false;
        Ref<EntityStore> ref = carrier(b.store(), model, point(way.from), point(way.from).add(point(way.heading(0))), ms / 1000.0 + 1.5);
        if (ref == null) return false;
        b.runners.add(new Flight(b.store(), ref, way, now, ms));
        return true;
    }

    /**
     * A bolt's way from u's hand to its target's chest, in the world. Stage.path finds it in the lane, past the units
     * that stand between the two (a unit that is down lies low and is flown over); a unit with no seat (a check's)
     * gets the straight line.
     */
    static Stage.Path way(Battle b, BattleUnit u, BattleUnit to) {
        Vector3d h = hand(b, u, to), c = chest(to);
        if (b.arena == null || u.place == null || to.place == null) return straight(h, c);
        List<Stage.Seat> other = new ArrayList<>();
        for (BattleUnit o : b.all()) {
            if (o != u && o != to && o.live() && !o.down && o.place != null) other.add(o.place);
        }
        double[] hl = b.arena.lane(h), cl = b.arena.lane(c);
        double ground = b.arena.middle.y;
        Stage.Path lane = Stage.path(new double[]{hl[0], hl[1], h.y - ground}, new double[]{cl[0], cl[1], c.y - ground}, other, BOLT_CLEAR,
                u.place.size().halfWide() + 0.1, to.place.size().halfWide() * 0.9);
        return new Stage.Path(world(b, lane.from), lane.via == null ? null : world(b, lane.via), world(b, lane.to));
    }

    /** How long a flying model takes for a travel of ms when the client shows it lead ms late: never under half the travel. */
    static int flightMs(int ms, int lead) {
        return Math.max(1, Math.max(ms / 2, ms - Math.max(0, lead)));
    }

    /** How near a bolt may pass a unit's box, in blocks. */
    static final double BOLT_CLEAR = 0.15;
    /**
     * How long a bolt that has arrived is still kept, ms: the client's picture of a moving entity runs some 60 to 130
     * ms behind the server (read off a 15 frames a second strip of a 160 ms flight), so this lets it be seen to arrive.
     */
    static final long SHOWN_LATE = 180;

    static Stage.Path straight(Vector3d from, Vector3d to) {
        return new Stage.Path(new double[]{from.x, from.y, from.z}, null, new double[]{to.x, to.y, to.z});
    }

    private static double[] world(Battle b, double[] fru) {
        Vector3d p = b.arena.at(fru[0], fru[1], fru[2]);
        return new double[]{p.x, p.y, p.z};
    }

    private static Vector3d point(double[] p) {
        return new Vector3d(p[0], p[1], p[2]);
    }

    /** The entity that carries a projectile's model, at from and turned toward to; null if the model is not loaded. */
    static Ref<EntityStore> carrier(Store<EntityStore> store, String model, Vector3d from, Vector3d to, double seconds) {
        try {
            ModelAsset asset = ModelAsset.getAssetMap().getAsset(model);
            if (asset == null) {
                Quiet.note("no model named " + model + " to fly");
                return null;
            }
            double dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
            Rotation3f turn = new Rotation3f(PhysicsMath.pitchFromDirection(dx, dy, dz), PhysicsMath.headingFromDirection(dx, dz), 0f);
            if (!Realm.lives(store, from)) return null;
            Holder<EntityStore> h = EntityStore.REGISTRY.newHolder();
            h.addComponent(TransformComponent.getComponentType(), new TransformComponent(new Vector3d(from), turn));
            h.addComponent(NetworkId.getComponentType(), new NetworkId(store.getExternalData().takeNextNetworkId()));
            h.addComponent(ModelComponent.getComponentType(), new ModelComponent(Model.createUnitScaleModel(asset)));
            h.ensureComponent(UUIDComponent.getComponentType());
            h.ensureComponent(Intangible.getComponentType());
            h.ensureComponent(EntityStore.REGISTRY.getNonSerializedComponentType());
            TimeResource time = store.getResource(TimeResource.getResourceType());
            h.addComponent(DespawnComponent.getComponentType(), DespawnComponent.despawnInSeconds(time, (float) Math.max(0.5, seconds)));
            return store.addEntity(h, AddReason.SPAWN);
        } catch (RuntimeException e) {
            Quiet.once("flying " + model, e);
            return null;
        }
    }

    /**
     * A projectile on its way (the world's x, y, z): moved a little every tick, at one speed, and turned along its
     * way when that is a curve. It is taken away a moment after it has arrived (SHOWN_LATE): the client shows an
     * entity behind where the server has it, and a Frost Bolt of 160 ms was taken away while it still showed at half
     * its way, in front of a wolf that was already hit (0.1.8, Dec 4).
     */
    record Flight(Store<EntityStore> store, Ref<EntityStore> ref, Stage.Path way, long start, int ms) implements Runner {
        @Override
        public void drop() {
            if (ref.isValid()) store.removeEntity(ref, RemoveReason.REMOVE);
        }

        @Override
        public boolean run(long now) {
            if (!ref.isValid()) return false;
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            if (p >= 1 && now - start < ms + SHOWN_LATE) {
                TransformComponent end = store.getComponent(ref, TransformComponent.getComponentType());
                if (end != null) end.setPosition(point(way.at(1)));
                return true;
            }
            if (p >= 1) {
                try {
                    store.removeEntity(ref, RemoveReason.REMOVE);
                } catch (RuntimeException e) {
                    Quiet.once("taking a bolt away", e);
                }
                return false;
            }
            TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
            if (tc == null) return true;
            tc.setPosition(point(way.at(p)));
            if (!way.straight()) {
                // along the curve's own direction, as the game turns its projectiles
                double[] d = way.heading(p);
                tc.setRotation(new Rotation3f(PhysicsMath.pitchFromDirection(d[0], d[1], d[2]), PhysicsMath.headingFromDirection(d[0], d[2]), 0f));
            }
            return true;
        }
    }

    /**
     * So long a system plays that is given no time of its own, s. Many of the game's never end by themselves: a Mend's crosses
     * (Effect_Heal) stood on the road for good, and in his eyes when he was given them back (Angel's play of Dec 23).
     */
    static final float MOST = 2.5f;

    /** One system at a point, for so many seconds (0: as authored, but never longer than MOST). */
    static void particle(Battle b, String id, Vector3d at, float seconds) {
        if (id == null) return;
        if (Prop.def(id) != null) {                     // a prop is a body that is stood up (land), and the client knows no system by its name
            Quiet.note("a prop asked for as a particle system: " + id);
            return;
        }
        try {
            ParticleUtil.spawnParticleEffect(id, at, 0f, 0f, 0f, 1f, seconds > 0 ? seconds : MOST, b.store());
        } catch (RuntimeException e) {
            Quiet.once("particle " + id, e);
        }
    }

    /** A bolt: the system laid down along the path, a little further every other tick, so it reads as one thing flying. */
    record Trail(Battle b, String id, Vector3d from, Vector3d to, long start, int ms, int unused) implements Runner {
        @Override
        public boolean run(long now) {
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            particle(b, id, new Vector3d(from).lerp(to, p), 0.35f);
            return p < 1;
        }
    }

    /** An area skill's wave: the system rolls along the side it hits, front seat to back. */
    record Wave(Battle b, String id, boolean atEnemies, long start, int ms) implements Runner {
        @Override
        public boolean run(long now) {
            var seats = atEnemies ? b.arena.enemySeats : b.arena.partySeats;
            int n = Math.min(seats.size(), atEnemies ? b.foes.size() : b.party.size());
            if (n == 0) return false;
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            int i = Math.min(n - 1, (int) (p * n));
            particle(b, id, new Vector3d(seats.get(i)).add(0, 0.1, 0), 0.6f);
            return p < 1;
        }
    }
}
