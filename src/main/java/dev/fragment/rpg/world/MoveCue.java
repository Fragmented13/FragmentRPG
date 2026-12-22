package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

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
 */
final class MoveCue {
    private MoveCue() { }

    static void play(Battle b, Cue c, long now) {
        if (c.what.equals("arrive")) {          // what a splitting elite left: it is not in the fight's picture yet
            b.arrive(c.unit, c.other, c.lasts, now);
            return;
        }
        if (c.what.equals("regroup")) {         // one of theirs has changed its row: the whole side stands as its rows are now
            b.regroup(Math.max(1, c.lasts), now);
            return;
        }
        BattleUnit u = b.of(c.unit);
        if (u == null || !u.live()) return;
        if (c.what.equals("comes")) {           // a boss walks into its scene (moments.json)
            b.runners.add(new SceneCue.Comes(b, u, now, c.lasts));
            return;
        }
        if (u.player && !c.what.equals("knockback") && !c.what.equals("sidestep")) {
            Quiet.note("the player's character is not moved: " + c.what);
            return;
        }
        int ms = Math.max(1, c.lasts);
        Vector3d from = new Vector3d(u.pos);
        switch (c.what) {
            case "dash" -> {
                BattleUnit t = b.of(c.other);
                if (t == null || u.place == null || t.place == null) return;
                double[] st = Stage.stance(u.place, t.place, b.eyeLane, b.look.clear());
                Stage.Seat stand = u.place.at(st[0], st[1]);
                Vector3d to = b.arena.at(st[0], st[1], 0);
                List<BattleUnit> who = new ArrayList<>();
                List<Stage.Seat> seats = new ArrayList<>();
                for (BattleUnit o : b.all()) {
                    if (o == u || !o.live() || o.down || o.unit.hp <= 0) continue;
                    who.add(o);
                    seats.add(o.place);
                }
                double[] way = Stage.makeWay(stand, t.place, seats, b.eyeLane);
                for (int i = 0; i < who.size(); i++) {
                    BattleUnit o = who.get(i);
                    if (Double.isNaN(way[i]) || o.player) continue;
                    o.madeWay = true;
                    b.runners.add(new Slide(b, o, new Vector3d(o.pos), b.arena.at(o.place.f(), way[i], 0), now, ms, false, false, null));
                }
                Battle.turn(b.store(), u.ref, Battle.yawToward(from, to));
                Battle.pose(b.store(), u.ref, true);
                b.runners.add(new Slide(b, u, from, to, now, ms, false, false, new Vector3d(t.seat)));
            }
            case "home" -> {
                if (from.distanceSquared(u.seat) > 0.04) Battle.turn(b.store(), u.ref, Battle.yawToward(from, u.seat));
                Battle.pose(b.store(), u.ref, true);
                b.runners.add(new Slide(b, u, from, new Vector3d(u.seat), now, ms, false, true, null));
                for (BattleUnit o : b.all()) {
                    if (!o.madeWay) continue;
                    o.madeWay = false;
                    if (o.live() && !o.player) b.runners.add(new Slide(b, o, new Vector3d(o.pos), new Vector3d(o.seat), now, ms, false, false, null));
                }
            }
            case "knockback" -> {
                // how far: the stage's full shove times the hit's weight (a light hit a little, a critical further), less for a heavy body
                double d = b.look.num("knockback", 0.55) * (Double.isNaN(c.to) ? 1.0 : Math.max(0, c.to)) * u.look.shove();
                double s = u.unit.side == 0 ? -1 : 1;           // the party is knocked back toward its own side
                Vector3d to = new Vector3d(u.seat).add(b.arena.fx * d * s, 0, b.arena.fz * d * s);
                b.runners.add(new Slide(b, u, new Vector3d(u.seat), to, now, ms, true, false, null));
            }
            case "sidestep" -> {
                double d = b.look.num("sidestep", 0.6);
                Vector3d to = new Vector3d(u.seat).add(b.arena.rx * d, 0, b.arena.rz * d);
                b.runners.add(new Slide(b, u, new Vector3d(u.seat), to, now, ms, true, false, null));
            }
            // it digs in, body and all, or comes out again: what is under the floor is not seen
            case "under", "up" -> {
                if (u.under == c.what.equals("under")) return;
                u.under = !u.under;
                b.runners.add(new Slide(b, u, from, u.feet(u.pos, b.arena.middle.y), now, ms, false, true, null));
            }
            // it runs off behind its own side and is gone: no fall, nothing left lying
            case "leave" -> {
                double s = u.unit.side == 0 ? -1 : 1;
                Vector3d to = new Vector3d(u.pos).add(b.arena.fx * AWAY * s, 0, b.arena.fz * AWAY * s);
                Battle.turn(b.store(), u.ref, Battle.yawToward(from, to));
                Battle.pose(b.store(), u.ref, true);
                b.runners.add(new Slide(b, u, from, to, now, ms, false, false, null));
                u.removeAt = now + ms;
            }
            default -> Quiet.note("a move cue with no move: " + c.what);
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
            if (!u.live()) return false;
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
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
