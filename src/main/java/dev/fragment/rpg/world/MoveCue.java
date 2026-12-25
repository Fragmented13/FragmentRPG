package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Going;
import dev.fragment.rpg.stage.Paths;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * MOVE cues: the fight moves its held NPCs itself, a little every tick, as the lane engine moves its zombies. A dash
 * crosses to a stance beside the target (Stage.stance: further in along the lane and no nearer the camera, so the
 * attacker never covers what it hits), and whoever of the target's side stands there steps back for it; home takes
 * the attacker back to its seat and them to theirs; a knock-back and a sidestep go out and come back.
 *
 * <p>The hero is the player's own character, and the server does not move a player as it moves an NPC. Since 0.1.25
 * a knock-back and a sidestep move it too, a step a tick, each step a Teleport (Battle.place): check 18 hero showed
 * it out and back in 0.3 s, exact, its hurt clip playing through (Dec 5). The game's own shove, a velocity, threw it
 * six blocks where a third of one was meant, and is not used. A run to a target (a dash, its way home) is still not
 * made with the player: a hero that fights hand to hand is P3.4's.
 *
 * <p>The forms' ways (Dec 22; stage.Paths, stage.Going): thrown, dragged, lifted, behind the enemies and the rest, each a runner
 * that asks where the body is now ({@link Way}). What changes a body's rank has its side stand again (Battle.regroup): the body
 * goes to its new seat its own way, the others walk. The player's own character goes them too, a step a tick as a shove is, unless
 * stage.json's forms.hero is 0; forms.ways 0 has every body stay or slide.
 */
final class MoveCue {
    private MoveCue() { }

    /** Whoever stepped aside for one who ran goes back to its own seat. */
    private static void waysMade(Battle b, long now, int ms) {
        for (BattleUnit o : b.all()) {
            if (!o.madeWay) continue;
            o.madeWay = false;
            if (o.live() && !o.player) slide(b, new Slide(b, o, new Vector3d(o.pos), new Vector3d(o.seat), now, ms, false, false, null));
        }
    }

    static void play(Battle b, Cue c, long now) {
        if (c.what.equals("arrive")) {          // what a splitting elite left: it is not in the fight's picture yet
            b.arrive(c.unit, c.other, c.lasts, now, c.text);
            return;
        }
        if (c.what.equals("regroup")) {         // one of theirs has changed its row: the whole side stands as its rows are now
            b.regroup(Math.max(1, c.lasts), now);
            return;
        }
        if (c.what.equals("closeUp")) {         // fewer of them stand than a round ago
            b.closeUp(Math.max(1, c.lasts), now);
            return;
        }
        BattleUnit u = b.of(c.unit);
        if (u == null || !u.live()) return;
        if (c.what.equals("comes")) {           // a boss walks into its scene (moments.json)
            b.runners.add(new SceneCue.Comes(b, u, now, c.lasts));
            return;
        }
        boolean way = Paths.WAYS.contains(c.what) && !c.what.equals("knockback");
        if (u.player && !c.what.equals("knockback") && !c.what.equals("sidestep")
                && !(b.look.form("hero") > 0 && (way || c.what.equals("home") && u.struckOut))) {
            if (!c.what.equals("home")) Quiet.note("the player's character is not moved: " + c.what);
            return;
        }
        int ms = Math.max(1, c.lasts);
        Vector3d from = new Vector3d(u.pos);
        if (way && b.look.form("ways") <= 0) {      // switched off: a rank is changed by a slide, and everything else is left out
            if (rank(c.text) != null) {
                u.row = rank(c.text);
                b.regroup(Math.max(400, ms), now);
            } else if (Paths.leaps(c.what) && !u.player) {
                dash(b, u, b.of(c.other), ms, now);
            } else if ((c.what.equals("thrown") || c.what.equals("steps")) && !u.player && from.distanceSquared(u.seat) > 0.04) {     // (FOES) what was to stay among us goes home
                Battle.pose(b.store(), u.ref, true);
                slide(b, new Slide(b, u, from, new Vector3d(u.seat), now, ms, false, true, null));
            }
            return;
        }
        if (c.what.equals("spins")) {
            if (u.spin == null) {
                u.spin = new Spin(b, u);
                b.runners.add(u.spin);
            }
            u.spin.more(ms, now);
            return;
        }
        if (way) {
            goes(b, u, c, ms, now);
            return;
        }
        switch (c.what) {
            case "dash" -> dash(b, u, b.of(c.other), ms, now);
            case "home" -> {
                if (u.way != null && Paths.returns(u.way.going.way)) {      // it slipped there: it gets up first
                    u.way.home = ms;
                    return;
                }
                Vector3d home = u.way != null && u.way.elsewhere() ? u.way.place() : new Vector3d(u.seat);     // home for now may be behind the enemies
                if (!u.struckOut && u.slide == null && from.distanceSquared(home) < 0.0025) {                 // it is home already: a boss that fell sent it there (SceneCue.seated)
                    waysMade(b, now, ms);
                    return;
                }
                if (!u.player) {
                    if (from.distanceSquared(home) > 0.04) Battle.turn(b.store(), u.ref, Battle.yawToward(from, home));
                    Battle.pose(b.store(), u.ref, true);
                }
                slide(b, new Slide(b, u, from, home, now, ms, false, true, null));
                waysMade(b, now, ms);
            }
            case "knockback" -> {
                // how far: the stage's full shove times the hit's weight (a light hit a little, a critical further), less for a heavy body
                double d = b.look.num("knockback", 0.55) * (Double.isNaN(c.to) ? 1.0 : Math.max(0, c.to)) * u.look.shove();
                double s = u.unit.side == 0 ? -1 : 1;           // the party is knocked back toward its own side
                if (u.way != null) {                            // it swings where it hangs, or is held, or is on its way
                    u.way.going.shove(d * s, now, ms);
                    return;
                }
                if (u.slide != null && u.slide.home()) return;  // on its way home: it is not thrown to its seat to be shoved there
                Vector3d at = u.struckOut ? from : new Vector3d(u.seat);        // one who is answered is shoved where it stands, before its target
                Vector3d to = new Vector3d(at).add(b.arena.fx * d * s, 0, b.arena.fz * d * s);
                slide(b, new Slide(b, u, at, to, now, ms, true, false, null));
            }
            case "sidestep" -> {
                if (u.way != null || u.slide != null && u.slide.home()) return;
                double d = b.look.num("sidestep", 0.6);
                Vector3d at = u.struckOut ? from : new Vector3d(u.seat), to = new Vector3d(at).add(b.arena.rx * d, 0, b.arena.rz * d);
                slide(b, new Slide(b, u, at, to, now, ms, true, false, null));
            }
            // (FOES) out of the ground before whom it strikes: where it went while it was under it nobody saw
            case "erupts" -> {
                BattleUnit t = b.of(c.other);
                if (t == null || t.place == null || u.place == null || u.player) return;
                double[] st = stance(b, u, t);
                Vector3d to = b.arena.at(st[0], st[1], 0), below = new Vector3d(to.x, to.y - u.place.size().tall() - 0.2, to.z);
                u.under = false;
                u.struckOut = true;
                u.pos.set(below);
                Battle.turn(b.store(), u.ref, Battle.yawToward(to, t.pos));
                slide(b, new Slide(b, u, below, to, now, ms, false, false, new Vector3d(t.pos)));
            }
            // it digs in, body and all, or comes out again: what is under the floor is not seen
            case "under", "up" -> {
                if (u.under == c.what.equals("under")) return;
                u.under = !u.under;
                slide(b, new Slide(b, u, from, u.feet(u.pos, b.arena.middle.y), now, ms, false, true, null));
            }
            // it runs off behind its own side and is gone: no fall, nothing left lying
            case "leave" -> {
                double s = u.unit.side == 0 ? -1 : 1;
                Vector3d to = new Vector3d(u.pos).add(b.arena.fx * AWAY * s, 0, b.arena.fz * AWAY * s);
                Battle.turn(b.store(), u.ref, Battle.yawToward(from, to));
                Battle.pose(b.store(), u.ref, true);
                slide(b, new Slide(b, u, from, to, now, ms, false, false, null));
                u.removeAt = now + ms;
            }
            default -> Quiet.note("a move cue with no move: " + c.what);
        }
    }

    /** It runs to a stance beside its target, and whoever of the target's side stands there steps back for it. */
    private static void dash(Battle b, BattleUnit u, BattleUnit t, int ms, long now) {
        Vector3d from = new Vector3d(u.pos);
        if (t == null || u.place == null || t.place == null) return;
        if (u.way != null && !u.way.going.stays()) u.way = u.way.then;
        double[] st = stance(b, u, t);
        Stage.Seat stand = u.place.at(st[0], st[1]);
        Vector3d to = b.arena.at(st[0], st[1], 0);
        u.struckOut = true;
        List<BattleUnit> who = new ArrayList<>();
        List<Stage.Seat> seats = new ArrayList<>();
        for (BattleUnit o : b.all()) {
            if (o == u || !o.live() || o.down || o.unit.hp <= 0) continue;
            who.add(o);
            seats.add(o.place);
        }
        dev.fragment.rpg.stage.Crowd.Numbers close = b.look.rankNumbers().close();
        double[] step = close != null ? dev.fragment.rpg.stage.Crowd.makeWay(stand, t.place, seats, b.eyeLane, close) : Stage.makeWay(stand, t.place, seats, b.eyeLane);
        for (int i = 0; i < who.size(); i++) {
            BattleUnit o = who.get(i);
            if (Double.isNaN(step[i]) || o.player || o.way != null) continue;
            o.madeWay = true;
            slide(b, new Slide(b, o, new Vector3d(o.pos), b.arena.at(o.place.f(), step[i], 0), now, ms, false, false, null));
        }
        Battle.turn(b.store(), u.ref, Battle.yawToward(from, to));
        Battle.pose(b.store(), u.ref, true);
        slide(b, new Slide(b, u, from, to, now, ms, false, false, new Vector3d(t.pos)));
    }

    /** Where one strikes another from: before it, as the stage has it; whoever stands behind the enemies strikes from there. */
    private static double[] stance(Battle b, BattleUnit u, BattleUnit t) {
        if (t.way != null && t.way.elsewhere() && t.way.going.way.equals("among")) return Paths.atAmong(u.place, t.place, b.look.clear());
        dev.fragment.rpg.stage.Crowd.Numbers close = b.look.rankNumbers().close();
        List<Stage.Seat> rest = new ArrayList<>();
        for (BattleUnit o : b.all()) if (o != u && o != t && o.live() && !o.down && o.unit.hp > 0 && o.place != null && (o.way == null || !o.way.elsewhere())) rest.add(o.place);
        double[] st = close != null ? dev.fragment.rpg.stage.Crowd.stance(u.place, t.place, rest, b.eyeLane, b.look.clear(), close) : Stage.stance(u.place, t.place, b.eyeLane, b.look.clear());
        if (u.way != null && u.way.elsewhere() && !u.way.going.way.equals("pulled")) st[0] = t.place.f0() + t.place.f1() - st[0];       // one who is pulled forward is still on his own side
        return st;
    }

    /** A body turns about itself once for every cue of it, one running into the next, whatever else moves it meanwhile. */
    static final class Spin implements Runner {
        private final Battle b;
        private final BattleUnit u;
        private final float yaw;
        private double from, to;
        private long start;
        private int ms = 1;

        Spin(Battle b, BattleUnit u) {
            this.b = b;
            this.u = u;
            TransformComponent tc = b.store().getComponent(u.ref, TransformComponent.getComponentType());
            this.yaw = tc == null ? u.yaw : tc.getRotation().yaw();
        }

        private double at(long now) {
            return from + (to - from) * Math.max(0, Math.min(1, (now - start) / (double) ms));
        }

        void more(int ms, long now) {
            from = at(now);
            to += 1;
            start = now;
            this.ms = Math.max(1, ms);
        }

        @Override
        public boolean run(long now) {
            if (!u.live() || u.spin != this) return false;
            boolean more = now < start + ms;
            float turn = yaw + (float) (2 * Math.PI * (more ? at(now) : 0));
            if (u.player) Battle.placeFacing(b.store(), u.ref, u.pos, turn);
            else Battle.turn(b.store(), u.ref, turn);
            if (!more) u.spin = null;
            return more;
        }

        @Override
        public void drop() {
            u.spin = null;
        }
    }

    /** Begins a slide: the one its body is on, if any, is over. */
    static void slide(Battle b, Slide s) {
        s.u.slide = s;
        b.runners.add(s);
    }

    // ---- the ways of the forms

    /** A MOVE cue whose way is a form's: into another rank, out of reach and home, up and down again, or round where it stands. */
    private static void goes(Battle b, BattleUnit u, Cue c, int ms, long now) {
        if (b.arena == null || u.place == null) return;
        BattleUnit t = b.of(c.other);
        if (Paths.leaps(c.what) && u.way != null && u.way.elsewhere()) {      // from behind them it runs, and goes back there
            if (!u.player) dash(b, u, t, ms, now);
            return;
        }
        UnitDef.Rank to = rank(c.text);
        if (to != null) {                                       // its side stands again with it in another rank; whoever changes rank with it is given a seat now
            u.row = to;
            Set<BattleUnit> own = new HashSet<>(Set.of(u));
            for (Cue o : b.soon(c, 700)) {
                BattleUnit w = o.kind == Cue.Kind.MOVE && rank(o.text) != null ? b.of(o.unit) : null;
                if (w == null || w == u) continue;
                w.row = rank(o.text);
                own.add(w);
            }
            b.regroup(Math.max(400, ms), now, own);
        }
        double[] stand = null;
        if (Paths.leaps(c.what)) {
            if (t == null || t.place == null) return;
            stand = stance(b, u, t);
            u.struckOut = true;
        } else if (c.what.equals("swallowed") && t == null) {   // toward the middle of its side, where the hole is
            double f = 0, r = 0;
            int n = 0;
            for (BattleUnit o : b.foes) {
                if (!o.live() || o.place == null) continue;
                f += o.place.f();
                r += o.place.r();
                n++;
            }
            if (n > 0) stand = new double[]{f / n, r / n};
        } else if (c.what.equals("charges") || c.what.equals("pit")) {
            stand = before(b, u, c.what.equals("pit"));
        } else if (c.what.equals("tossed")) {
            if (t == null || t.place == null) return;
            stand = stance(b, u, t);
        } else if (c.what.equals("among") || c.what.equals("pulled") || c.what.equals("crosses")) {
            stand = spot(b, u, t, c.what);
            if (stand == null) return;
            for (BattleUnit o : b.all()) {                      // whoever stood back for its leap stands again
                if (!o.madeWay || c.what.equals("crosses")) continue;
                o.madeWay = false;
                if (o.live() && !o.player) slide(b, new Slide(b, o, new Vector3d(o.pos), new Vector3d(o.seat), now, ms, false, false, null));
            }
        }
        Way was = u.way;
        Way w = new Way(b, u, t, c, stand, ms, now);
        if (was != null && was.going.stays() && Paths.returns(c.what)) w.then = was;        // it hung there before, and does again
        if (was != null && was.elsewhere() && !w.elsewhere() && w.then == null) {       // from here on it is where it belongs again
            u.stands(null, u.grown);
            if (u.unit.side == Unit.PARTY || was.going.way.equals("among")) b.reframe();
        }
        if (was != null && was.going.way.equals("behind") && w.then == null) b.turnFoes(null);
        u.way = w;
        if (!Paths.leaps(c.what) && !Paths.returns(c.what)) u.struckOut = false;
        if (u.slide != null) b.runners.remove(u.slide);
        u.slide = null;
        b.runners.add(w);
    }

    /** Where a trick of the lands' creatures leaves a body standing: one of theirs at the band's backs, a hero in the front line, a giant on our side. */
    private static double[] spot(Battle b, BattleUnit u, BattleUnit t, String way) {
        double edge = 0;
        List<double[]> near = new ArrayList<>();
        for (BattleUnit o : b.party) {
            if (o == u || !o.live() || o.place == null || o.way != null && o.way.elsewhere()) continue;
            Stage.Seat s = o.laid != null ? o.laid : o.place;
            edge = Math.max(edge, s.outer());
            if (!o.down && o.row() == UnitDef.Rank.FRONT) near.add(new double[]{s.f(), s.r()});
        }
        return switch (way) {
            case "among" -> {
                List<double[]> taken = new ArrayList<>();
                for (BattleUnit o : b.foes) if (o != u && o.way != null && o.way.going.way.equals("among") && o.place != null) taken.add(new double[]{o.place.f(), o.place.r()});
                yield Paths.among(t == null || t.place == null ? 0 : t.place.r(), edge, u.place.size().nose(), taken);
            }
            case "pulled" -> Paths.pulled(u.place.f(), u.place.r(), near);
            default -> Paths.crosses(edge, u.place.size().nose());
        };
    }

    /** Where one of theirs that charges the band is stopped: at the wall before it, or in the pit there. */
    private static double[] before(Battle b, BattleUnit u, boolean pit) {
        double nose = Double.NEGATIVE_INFINITY, r0 = Double.POSITIVE_INFINITY, r1 = Double.NEGATIVE_INFINITY;
        for (BattleUnit o : b.party) {
            if (!o.live() || o.down || o.place == null || o.way != null && o.way.elsewhere()) continue;
            nose = Math.max(nose, o.place.f1());
            r0 = Math.min(r0, o.place.r());
            r1 = Math.max(r1, o.place.r());
        }
        return r0 > r1 ? null : Paths.before(nose, r0, r1, u.place.r(), pit ? 0 : 0.6 + u.place.size().nose());
    }

    private static UnitDef.Rank rank(String word) {
        return "front".equals(word) ? UnitDef.Rank.FRONT : "back".equals(word) ? UnitDef.Rank.BACK : null;
    }

    /**
     * A body on a form's way (stage.Going), or at the end of one it stays at: hanging in the air, held before somebody, out behind the
     * enemies. While it stays it can be run from and come back to (a dash, home), and a blow shoves it. Another way takes it on from
     * wherever it is.
     */
    static final class Way implements Runner {
        final Going going;
        /** Where it hung or stood before this way, which ends where it began; null for a body that stood in its seat. */
        Way then;
        /** How long it takes home when it is over, for one that slipped before its target; 0: it stays where it is. */
        int home;
        private final Battle b;
        private final BattleUnit u, other;
        private final double[] stand;
        /** Where on the body it leapt onto it is, from that body's feet, {ahead, to the eye, up}: it goes where that one goes. Null: it stands on the ground. */
        private final double[] perch;
        private final double edge;
        private final float yaw;
        private boolean there;
        private double[] at;

        Way(Battle b, BattleUnit u, BattleUnit other, Cue c, double[] stand, int ms, long now) {
            this.b = b;
            this.u = u;
            this.other = other;
            this.stand = stand;
            double[] l = b.arena.lane(u.pos);
            this.perch = c.what.equals("mounts") && other != null && other.place != null ? dev.fragment.rpg.stage.Forms.defaults().perch(other.unit.name, other.place.size()) : null;
            double size = perch != null ? perch[2] : c.what.equals("aloft") && other != null && other.place != null ? other.place.size().tall() + 0.05 : c.to;
            this.going = new Going(c.what, new double[]{l[0], l[1], u.pos.y - b.arena.middle.y}, size, u.unit.side == Unit.ENEMIES, now, ms);
            double far = 0;
            for (BattleUnit o : b.all()) if (o.unit.side != u.unit.side && o.live() && o.place != null) far = Math.max(far, o.place.outer());
            this.edge = far;
            this.yaw = u.yaw;
            boolean runs = Set.of("steps", "walks", "back", "free", "flees", "crosses").contains(c.what);
            if (!u.player) Battle.pose(b.store(), u.ref, runs);
        }

        /** Whether it stands somewhere else than in its seat, or is on its way there: out of reach, or held before another. */
        boolean elsewhere() {
            return going.stays() && !going.way.equals("lifted");
        }

        /** Where it stands for now, for one that comes back to it. */
        Vector3d place() {
            return at == null ? new Vector3d(u.pos) : b.arena.at(at[0], at[1], at[2]);
        }

        @Override
        public boolean run(long now) {
            if (u.way != this) return false;
            if (!u.live()) {
                u.way = null;
                return false;
            }
            if (going.stays() && (u.slide != null || u.struckOut)) return true;                      // it has run to somebody, or is on its way back
            if (perch != null && going.over(now) && (u.slide != null || !u.struckOut)) {             // it jumps off
                u.way = null;
                return false;
            }
            if (u.down && going.way.equals("lifted")) return falls();
            double[] seat = Paths.returns(going.way) && (u.struckOut || then != null) ? null : b.arena.lane(u.seat);
            double[] to = stand != null ? stand : other == null || !other.live() ? null : b.arena.lane(other.pos);
            if (perch != null && other.live()) {
                double[] feet = b.arena.lane(other.pos);
                stand[0] = feet[0] + (other.unit.side == Unit.ENEMIES ? -1 : 1) * perch[0];
                stand[1] = feet[1] + perch[1];
            }
            double[] p = going.at(now, seat, to, edge);
            boolean over = going.over(now);
            if (!over || !going.stays()) at = null;
            else at = p;
            Vector3d where = b.arena.at(p[0], p[1], p[2]);
            boolean moved = where.distanceSquared(u.pos) > 1e-6;
            u.pos.set(where);
            float turn = yaw + (float) (2 * Math.PI * p[3]);
            if (Paths.turned(going.way) && going.over(now)) turn = (float) (yaw + Math.PI);         // it faces their backs, or those it has left
            boolean turns = p[3] != 0 || over && !there;
            if (u.player) {
                if (turns) Battle.placeFacing(b.store(), u.ref, u.pos, turn);
                else if (moved) Battle.place(b.store(), u.ref, u.pos);
            } else {
                TransformComponent tc = b.store().getComponent(u.ref, TransformComponent.getComponentType());
                if (tc != null && moved) tc.setPosition(u.origin(u.pos));
                if (turns) Battle.turn(b.store(), u.ref, turn);
            }
            if (!over) return true;
            if (!there) {
                there = true;
                if (!u.player) Battle.pose(b.store(), u.ref, false);
                if (going.way.equals("behind")) b.turnFoes(u);
                if (elsewhere()) {
                    u.stands(new double[]{p[0], p[1]}, u.grown);
                    if (u.unit.side == Unit.PARTY || Paths.turned(going.way)) b.reframe();
                    String why = b.arena.floor(b.arena.at(p[0], p[1], 0));
                    if (why != null) Quiet.note("where the " + u.unit.name + " went (" + going.way + ") " + why);
                }
            }
            if (going.stays() || perch != null) return true;
            u.way = null;
            if (going.way.equals("leap")) {                     // it stands before its target until home
                if (other != null && other.live() && !u.player) Battle.turn(b.store(), u.ref, Battle.yawToward(u.pos, other.pos));
                return false;
            }
            if (Paths.leaves(going.way)) {                      // gone, without a fall
                u.down = true;
                u.fallen = true;
                u.removeAt = now;
                return false;
            }
            if (then != null) {
                u.way = then;
                b.runners.add(then);
            }
            if (home > 0) {
                Vector3d back = then != null && then.elsewhere() ? then.place() : new Vector3d(u.seat);
                if (!u.player) Battle.pose(b.store(), u.ref, true);
                slide(b, new Slide(b, u, new Vector3d(u.pos), back, now, home, false, true, null));
            } else if (!u.player && !u.struckOut && then == null) {
                Battle.face(b.store(), u);
            }
            return false;
        }

        /** What dies in the air comes down. */
        private boolean falls() {
            u.pos.y = Math.max(b.arena.middle.y, u.pos.y - 0.4);
            TransformComponent tc = b.store().getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.pos));
            if (u.pos.y > b.arena.middle.y + 1e-3) return true;
            u.way = null;
            return false;
        }

        @Override
        public void drop() {
            if (u.way != this) return;
            u.stands(null, u.grown);
            u.way = null;
        }
    }

    /** How far one that leaves the fight runs before it is gone, blocks. */
    private static final double AWAY = 6;

    /**
     * Moves a unit from one point to another over a time, eased; out and back for a knock-back. A dash or a walk home
     * runs (Battle.pose) and stands again at the end; a knock-back or a sidestep keeps its legs still under its clip.
     * When it arrives it turns to face then (its target, after a dash), if that is given.
     */
    record Slide(Battle b, BattleUnit u, Vector3d from, Vector3d to, long start, int ms, boolean outAndBack, boolean home, Vector3d then) implements Runner {
        @Override
        public boolean run(long now) {
            if (!u.live() || u.slide != null && u.slide != this) return false;     // another way has begun meanwhile
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            if (p >= 1) {
                if (u.slide == this) u.slide = null;
                if (home) u.struckOut = false;
            }
            double w = outAndBack ? Math.sin(Math.PI * p) : 1 - (1 - p) * (1 - p);
            u.pos.set(from).lerp(to, w);
            if (outAndBack && p >= 1) u.pos.set(from);
            if (u.player) {
                Battle.place(b.store(), u.ref, u.pos);          // the player's own character: a teleport a tick
                return p < 1;
            }
            TransformComponent tc = b.store().getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.pos));
            if (p >= 1 && !outAndBack) Battle.pose(b.store(), u.ref, false);
            if (p >= 1 && home) Battle.face(b.store(), u);
            if (p >= 1 && then != null && then.distanceSquared(u.pos) > 0.01) Battle.turn(b.store(), u.ref, Battle.yawToward(u.pos, then));
            return p < 1;
        }
    }
}
