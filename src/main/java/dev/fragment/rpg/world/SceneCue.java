package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.packets.interface_.EventTitleStyle;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.core.util.EventTitleUtil;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Held;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Shots;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * SCENE cues: what the moments round a fight do besides clips and sounds (rpg/moments.json): the player's sky runs to an
 * hour, the camera stands under a boss's chin, behind a shoulder or goes round the band, the boss walks to its seat and the
 * ground breaks where it treads, its name stands on the screen in the game's own title, time runs slowly, the fight's panels
 * make room. All of it is the player's alone, and all of it is given back: by the scene's own last beats; by the fight's own
 * clock when one of those was lost ({@link #due}); by {@link #cut} when a click ends the scene early; by {@link #leave} when the
 * player goes, dies or the plugin stops. What is out is kept by stage.Held, which has no game in it and is tested.
 */
final class SceneCue {
    private SceneCue() { }

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        switch (c.what) {
            case "light" -> b.runners.add(new Sky(b, Moments.hour(c.to, b.hourNow()), now, c.lasts));
            case "light-back" -> b.runners.add(new Sky(b, Double.NaN, now, c.lasts));
            case "panels" -> panels(b, c.to > 0);
            case "shot" -> shot(b, u, b.of(c.other), c.text, (float) c.to);
            case "creep" -> {
                Vector3d eye = b.camera.eye(), at = b.camera.at();
                if (eye != null && at != null) b.camera.shot(eye.lerp(at, c.from), at, (float) c.to);
            }
            case "overview" -> {
                // a fight won on a journey ends behind the band, looking on along the road, and there his own eyes are: one look back at the
                // empty lane between the two was a step in the dark (Angel's play of Dec 23)
                if (!("last".equals(c.text) && b.foot != null)) CameraCue.overview(b, (float) c.to);
                looks(b, false, now);
            }
            case "orbit" -> b.runners.add(new Orbit(b, c.to, Double.isNaN(c.from) ? Orbit.RADIUS : c.from, now, c.lasts));
            case "title" -> {                                       // the coming in is counted into its time, so that it is gone when Held says
                // what to know about it stands large and its name small over that: the game writes the second line so small that nobody read it (his game, Dec 24)
                String tells = c.text == null || c.text.isBlank() ? null : c.text;
                if (u != null) EventTitleUtil.showEventTitleToPlayer(b.player, Message.raw(tells != null ? tells : u.shown()), tells != null ? Message.raw(u.shown()) : Message.empty(), c.to > 0 ? EventTitleStyle.Default : EventTitleStyle.Major, null,
                        Math.max(0, c.lasts - Held.TITLE_IN) / 1000f, Held.TITLE_IN / 1000f, Held.TITLE_OUT / 1000f);
            }
            case "step" -> {
                if (u == null || b.arena == null || c.text == null) return;
                double[] at = b.arena.lane(u.pos);
                b.ground().lay(Moments.OURS + "step" + (int) c.to, c.text, new Grounds.Place(at[0], at[1], at[0], at[1], 1.1, 1.1), 0, GroundCue.feet(b), now);
            }
            case "slow" -> b.runners.add(new Slow(b, (float) c.to, now, c.lasts));
            case "piece" -> piece(b, u, c, now);
            case "gone" -> gone(u, now);                            // what the scene stands there has it now (a bud that shut, a hole that closed)
            case "lies" -> {                                        // what it was before lies there in its place, and sleeps (the bear, when the Void has let go of it)
                if (u == null || u.player || !u.live() || b.arena == null) return;
                dev.fragment.rpg.stage.Pieces.Look was = new dev.fragment.rpg.stage.Pieces.Look(c.asset, c.asset, 0, 2000, 0, 0, 1, 1, c.text, c.text);
                PieceCue s = PieceCue.stand(b.store(), was, new Vector3d(u.pos), Battle.yawToward(u.pos, b.arena.middle), c.to * (c.from > 0 && u.place != null ? u.place.size().tall() / c.from : 1), c.lasts, true, now);
                if (s == null) return;                              // (there is no such creature in this game: then it lies there as it is)
                b.runners.add(s);
                gone(u, now);
            }
            case "arc" -> {
                end(b, Slow.class);
                b.timeRuns(now);                // (the last blow's slow time: the client's lens goes by it too, and the cut to the band was a swing of five pictures; his game, Dec 24)
                b.held.back(Held.Thing.TIME);
                clean(b);
                arc(b, c.text);
            }
            case "clean" -> {
                UICommandBuilder cmd = new UICommandBuilder();
                b.dice.away();
                b.bannerUntil = 0;
                BattleHud.ribbon(cmd, b.kit, null, null, null);         // the blow is told: its name, its dice and its number go
                b.pops.quiet(cmd, now, c.lasts);
                b.hud.send(cmd);
                if (c.to > 0) clean(b);
                else bare(b, true);
                seated(b, c.to > 0);
            }
            case "lift" -> lift(b, now);
            default -> Quiet.note("a scene cue with nothing to do: " + c.what);
        }
    }

    /** An enemy that fell lies nowhere any more, and nothing of it breaks up. */
    private static void gone(BattleUnit u, long now) {
        if (u == null || u.player || !u.live()) return;
        u.dies = false;
        u.down = true;
        u.removeAt = now;
    }

    /**
     * A won scene begins clean: what the fight has left on the bodies (a block of ice, stones, wards, statuses, dice), on the ground (frost, fire, craters) and in the air
     * is gone before its first picture (he saw the band stand in it twice, Dec 24). Whoever is still on the way home from a blow is where he is to stand (arc).
     */
    static void clean(Battle b) {
        for (int i = b.runners.size() - 1; i >= 0; i--) {
            Runner r = b.runners.get(i);
            if (!(r instanceof WornCue || r instanceof FormCue || r instanceof MoteCue || r instanceof WaveCue || r instanceof GroundCue || r instanceof Prop.Standing || r instanceof EffectCue.Flight || r instanceof EffectCue.Trail
                    || r instanceof EffectCue.Wave || r instanceof MoveCue.Spin || r instanceof MoveCue.Way || r instanceof MoveCue.Slide)) continue;
            b.runners.remove(i);
            try {
                r.drop();
            } catch (RuntimeException e) {
                Quiet.once("clearing what a fight left", e);
            }
        }
        for (BattleUnit u : b.party) {
            u.way = null;
            u.spin = null;
            u.slide = null;
            u.struckOut = false;                // nobody is out among them any more: the picture gives everybody a place
        }
        seated(b, true);
    }

    /**
     * Whoever has run to the one they struck, or is on the way home, stands in their seat at once: a boss falls with nobody's back before it. all: also who hangs, rides or
     * stands somewhere else for a while (the fight is won).
     */
    private static void seated(Battle b, boolean all) {
        Store<EntityStore> store = b.store();
        for (BattleUnit u : b.party) {
            if (!u.live() || u.down || !all && (u.way != null || u.slide == null && !u.struckOut)) continue;
            for (int i = b.runners.size() - 1; i >= 0; i--) if (b.runners.get(i) instanceof MoveCue.Slide s && s.u() == u) b.runners.remove(i);
            u.slide = null;
            u.struckOut = false;
            u.madeWay = false;
            if (u.pos.distanceSquared(u.seat) < 0.01) continue;
            u.pos.set(u.seat);
            if (u.player) {
                Battle.place(store, u.ref, u.seat);
                continue;
            }
            TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.seat));
            Battle.pose(store, u.ref, false);
            Battle.face(store, u);
        }
    }

    /**
     * A boss falls and the fight goes on after it (Dec 24: he saw one fall behind the rim of a crater another move had left): what the fight has put on bodies, on the ground
     * and beside the band is not seen until the camera is the fight's again, and then it is there as it was. What is over in a second (a hit's picture, a flight) is gone.
     */
    private static void bare(Battle b, boolean on) {
        b.bare = on;
        if (on) passing(b);
        if (b.arena == null) return;
        b.worn().hidden = on;
        b.forms().hidden = on;
        b.ground().hides(on);
    }

    /** Pictures of blows, what flies, what runs over the ground: none of them is there any more. */
    private static void passing(Battle b) {
        for (int i = b.runners.size() - 1; i >= 0; i--) {
            Runner r = b.runners.get(i);
            if (!(r instanceof MoteCue || r instanceof WaveCue || r instanceof Prop.Standing || r instanceof EffectCue.Flight || r instanceof EffectCue.Trail || r instanceof EffectCue.Wave)) continue;
            b.runners.remove(i);
            try {
                r.drop();
            } catch (RuntimeException e) {
                Quiet.once("clearing what is over before a boss falls", e);
            }
        }
    }

    /** Those of the band who stand take their places for the picture (stage.Shots.arc), each looking into the lens. Where one of the places has no ground they stay as they stood. */
    private static void arc(Battle b, String shot) {
        Moments.Shot s = Moments.defaults().shot(shot);
        if (s == null || b.arena == null || b.eyeLane == null) return;
        List<BattleUnit> who = new ArrayList<>();
        List<Stage.Seat> seats = new ArrayList<>();
        int mine = 0;
        for (BattleUnit u : b.party) {
            if (u.place == null || !u.live() || u.down) continue;
            if (u.player) mine = who.size();
            who.add(u);
            seats.add(u.place);
        }
        List<double[]> to = Shots.arc(s, seats, mine, b.eyeLane[1]);
        List<Vector3d> at = new ArrayList<>();
        for (int i = 0; i < who.size(); i++) {
            Vector3d p = b.arena.at(to.get(i)[0], to.get(i)[1], 0);
            double y = Feet.floor(b.world, p.x, who.get(i).seat.y, p.z, 1.3, 1.6);
            if (Double.isNaN(y)) {
                Quiet.note("no ground for a place in the band's picture: they stay where they stood");
                return;
            }
            p.y = y;
            at.add(p);
        }
        double f = 0, r = 0;
        for (Stage.Seat x : seats) {
            f += x.f() / seats.size();
            r += x.r() / seats.size();
        }
        Vector3d eye = b.arena.at(f + s.ahead(), r + (b.eyeLane[1] >= r ? 1 : -1) * s.side(), 0);
        Store<EntityStore> store = b.store();
        for (int i = 0; i < who.size(); i++) {
            BattleUnit u = who.get(i);
            Vector3d p = at.get(i);
            float yaw = Battle.yawToward(p, eye);
            u.place = u.place.at(to.get(i)[0], to.get(i)[1]);
            u.pos.set(p);
            u.yaw = yaw;
            if (u.player) {
                Battle.placeFacing(store, u.ref, p, yaw);
                continue;
            }
            TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(p));
            Battle.turn(store, u.ref, yaw);
            Battle.pose(store, u.ref, false);
        }
    }

    // ---- giving back

    /** One thing goes back to the player. A switch over all of them that yields: a new one cannot be forgotten here. */
    private static void give(Battle b, Held.Thing t) {
        Runnable gives = switch (t) {
            case SKY -> () -> {
                end(b, Sky.class);
                b.worldsHour();
            };
            case CAMERA -> () -> {
                end(b, Orbit.class);
                CameraCue.overview(b, 0.16f);
                looks(b, false, System.currentTimeMillis());
            };
            case TIME -> () -> {
                end(b, Slow.class);
                b.timeRuns(System.currentTimeMillis());
            };
            case TITLE -> () -> EventTitleUtil.hideEventTitleFromPlayer(b.player, 0.1f);
            case PANELS -> () -> panels(b, true);
            case GROUND -> () -> lift(b, System.currentTimeMillis());
            case BODY -> () -> {
                end(b, Comes.class);
                for (BattleUnit u : b.foes) if (Moments.star(u.unit)) Comes.arrive(b, u);
            };
        };
        try {
            gives.run();
        } catch (RuntimeException e) {
            Quiet.once("giving back what a scene held: " + t, e);
        }
    }

    /** Every tick: what a scene should have given back by now and did not. A title runs out by itself, so it is no fault. */
    static void due(Battle b, long now) {
        if (b.bare && !b.held.has(Held.Thing.CAMERA)) bare(b, false);            // whichever way the camera came back
        for (Held.Thing t : b.held.due(now)) {
            if (t != Held.Thing.TITLE) Quiet.note("a scene did not give back the player's " + t.name().toLowerCase(java.util.Locale.ROOT) + ": it was given back by the clock");
            give(b, t);
        }
    }

    /** A thing of the scene's (rpg/pieces.json) is stood where the lane has it, on the ground that is there, its painted side to the eye that sees the scene. */
    private static void piece(Battle b, BattleUnit u, Cue c, long now) {
        if (b.arena == null || u == null || u.place == null) return;
        List<Stage.Seat> band = new ArrayList<>();
        for (BattleUnit o : b.party) if (o.place != null && o.live() && !o.down) band.add(o.place);
        Vector3d eye = b.camera.eye() != null ? b.camera.eye() : b.overEye;
        dev.fragment.rpg.stage.Pieces.How how = dev.fragment.rpg.stage.Pieces.How.read(c.word);
        double by = how.by(u.place.size().tall());              // what stands on a boss's body is as large as that body is drawn
        double[] at = dev.fragment.rpg.stage.Pieces.place(c.text, b.arena.lane(u.pos), u.unit.side == dev.fragment.rpg.rules.Unit.ENEMIES, band, c.from * by, c.to * by, eye == null ? new double[]{0, 9} : b.arena.lane(eye));
        Vector3d p = b.arena.at(at[0], at[1], 0);
        double y = Feet.floor(b.world, p.x, u.pos.y, p.z, 1.3, 1.6);
        p.y = (Double.isNaN(y) ? u.pos.y : y) + how.up() * by;
        PieceCue s = PieceCue.stand(b.store(), c.asset, p, eye == null ? Prop.yaw(b.arena) : PieceCue.toward(p, eye), how.size() * by, c.lasts, how.keep(), now);
        if (s != null) b.runners.add(s);
    }

    /** A scene is cut short: all it had taken is back at once, and what it stood that was not to stay is gone. */
    static void cut(Battle b) {
        cut(b, false);
    }

    /** won: it was the fall that won the fight, and the band's picture begins with the next tick: the eye, the sky and the panels are left to that. */
    static void cut(Battle b, boolean won) {
        for (int i = b.runners.size() - 1; i >= 0; i--) {
            if (!(b.runners.get(i) instanceof PieceCue s) || s.keep) continue;
            s.drop();
            b.runners.remove(i);
        }
        long now = System.currentTimeMillis();
        for (Held.Thing t : b.held.all()) {
            if (won && (t == Held.Thing.CAMERA || t == Held.Thing.SKY || t == Held.Thing.PANELS)) b.held.take(t, now);
            else give(b, t);
        }
    }

    /** The fight is over and what comes after goes on with the player's camera (a journey): all but the camera, and what goes with the enemies' bodies. */
    static void handOver(Battle b) {
        for (Held.Thing t : b.held.all()) if (t != Held.Thing.CAMERA && t != Held.Thing.BODY && t != Held.Thing.GROUND) give(b, t);
    }

    /**
     * The player goes, or the fight with them in it does: what lives on their own machine is given back, whether or not the
     * fight, its world or its interface are still there. The camera is the caller's: a journey goes on with it.
     */
    static void leave(Battle b) {
        for (Held.Thing t : b.held.all()) {
            try {
                switch (t) {
                    case SKY -> Light.clear(b.player);
                    case TITLE -> EventTitleUtil.hideEventTitleFromPlayer(b.player, 0.1f);
                    default -> { }                      // time is given back by every end of a fight; the rest goes with the fight
                }
            } catch (RuntimeException e) {
                Quiet.once("giving back a leaving player's " + t, e);
            }
        }
    }

    /** What still runs of one kind stops where it is. */
    private static void end(Battle b, Class<? extends Runner> kind) {
        for (int i = b.runners.size() - 1; i >= 0; i--) {
            Runner r = b.runners.get(i);
            if (!kind.isInstance(r)) continue;
            r.drop();
            b.runners.remove(i);
        }
    }

    /** The ground a scene broke goes back; what it laid to be kept stays until the fight is over. */
    private static void lift(Battle b, long now) {
        for (Grounds.Standing s : b.ground().state.standing(now)) if (s.key().startsWith(Moments.OURS) && !s.leaving()) b.ground().lift(s.key(), now);
    }

    /** The fight's own panels that make room for a scene (Hud/FragmentRPG). The bar, the card, the ribbon and the marks come and go by themselves. */
    static final List<String> PANELS = List.of("#RpgRail", "#RpgParty", "#RpgFoes");

    static void panels(Battle b, boolean shown) {
        if (shown && b.parting) return;                 // (seen in his game, Dec 24: the band's plates stood in the last of the victory's picture)
        UICommandBuilder cmd = new UICommandBuilder();
        for (String panel : PANELS) BattleHud.show(cmd, panel, shown);
        if (!shown) {                                   // (they come and go by themselves with the turns; but a fight won out of a turn, /rpg win, left them standing before a boss's fall)
            BattleHud.barShown(cmd, false);
            BattleHud.cardShown(cmd, false);
        }
        b.hud.send(cmd);
    }

    // ---- the camera

    /**
     * A scene's own eye looks at somebody, or the fight is watched again (Dec 24: Angel saw a boss fall behind the rim of a crater another move had left). What stands
     * up from the ground is down meanwhile, what crowds a body and the shields are folded, and what hangs or stands beside the band is not there.
     */
    private static void looks(Battle b, boolean on, long now) {
        if (b.arena == null) return;
        b.ground().scene(on, now);
        b.worn().state.scene(on);
        b.forms().state.scene(on);
    }

    /** A share of the line from what is looked at to the eye that has to be free of trees and rises: with less, the shot is left out. */
    private static final double FREE = 0.55;

    /** Where stage.Shots has the camera stand for a shot, in the world; nearer where something solid stands behind it. It stays where it is if there is no such place. */
    private static void shot(Battle b, BattleUnit u, BattleUnit him, String name, float speed) {
        Moments.Shot s = Moments.defaults().shot(name);
        if (s == null || u == null || u.place == null || b.arena == null || b.eyeLane == null) return;
        List<Stage.Seat> all = new ArrayList<>();
        for (BattleUnit o : b.all()) if (o.place != null && o.live() && (!o.down || o == u)) all.add(o.place);
        double fov = b.camera.lens() != null ? b.camera.lens() : b.look.fov();
        List<Stage.Seat> band = new ArrayList<>();
        if (s.band()) for (BattleUnit o : b.party) if (o.place != null && o.live() && !o.down) band.add(o.place);
        if (s.band() && band.isEmpty()) return;
        Shots.View v = s.band() ? Shots.band(s, band, b.eyeLane[1], fov, Lineup.ASPECT) : !s.over() ? Shots.body(s, u.place, all, b.eyeLane[1], fov, Lineup.ASPECT)
                : him == null || him.place == null ? null : Shots.shoulder(u.place, him.place, all, b.eyeLane[1], fov, Lineup.ASPECT);
        if (v == null) {
            Quiet.note("no place for the shot " + name + " in this formation: the camera stays");
            if (s.band()) CameraCue.overview(b, 0.12f);
            return;
        }
        Vector3d at = b.arena.at(v.at()[0], v.at()[1], v.at()[2]), eye = b.arena.at(v.eye()[0], v.eye()[1], v.eye()[2]);
        double free = Feet.free(b.world, at, eye);
        if (free < FREE) {
            if (s.band()) CameraCue.overview(b, 0.12f);         // (a won scene without room for its own eye: seen from the fight's, not from where the last boss fell)
            return;
        }
        if (free < 1) eye = new Vector3d(at).lerp(eye, free);
        eye.y += Shots.rise(new double[]{eye.x, eye.y, eye.z}, new double[]{at.x, at.y, at.z}, feet(b, s.band() ? null : u, eye),
                (p, q) -> Feet.free(b.world, new Vector3d(p[0], p[1], p[2]), new Vector3d(q[0], q[1], q[2])) >= 1);
        b.camera.shot(eye, at, speed);
        looks(b, true, System.currentTimeMillis());
    }

    /** What has to be seen of one body, or of the whole band (null), down at the ground: its middle and both its sides, across the way it is looked at. */
    private static List<double[]> feet(Battle b, BattleUnit u, Vector3d eye) {
        List<double[]> out = new ArrayList<>();
        for (BattleUnit o : u == null ? b.party : List.of(u)) {
            if (o.place == null || !o.live() || u == null && o.down) continue;
            double dx = o.pos.x - eye.x, dz = o.pos.z - eye.z, d = Math.max(1e-6, Math.hypot(dx, dz)), half = 0.7 * o.place.size().halfWide();
            for (int k = -1; k <= 1; k++) out.add(new double[]{o.pos.x - dz / d * half * k, o.pos.y + 0.4, o.pos.z + dx / d * half * k});
        }
        return out;
    }

    // ---- what runs

    /** The player's sky on its way to an hour, the short way round the clock; the world's own is given back, not only shown. */
    static final class Sky implements Runner {
        private final Battle b;
        private final double from, to;
        private final long start;
        private final int ms;

        /** to: an hour of the day, or NaN for the world's own (or the one the fight or the journey holds). */
        Sky(Battle b, double to, long start, int ms) {
            end(b, Sky.class);                          // the one before it, if it is still on its way
            this.b = b;
            this.from = b.hourNow();
            this.to = to;
            this.start = start;
            this.ms = ms;
        }

        @Override
        public boolean run(long now) {
            double p = ms <= 0 ? 1 : Math.max(0, Math.min(1, (now - start) / (double) ms));
            if (p < 1) {
                double goal = Double.isNaN(to) ? b.ownHour() : to;
                b.showHour(((from + Moments.way(from, goal) * p * p * (3 - 2 * p)) % 24 + 24) % 24);
                return true;
            }
            if (Double.isNaN(to)) {
                b.worldsHour();
                b.held.back(Held.Thing.SKY);
            } else {
                b.showHour(to);
            }
            return false;
        }
    }

    /** Time runs slowly for the player until its time is up. */
    static final class Slow implements Runner {
        private final Battle b;
        private final long until;
        private final double speed;
        private long last;
        private double lost;

        Slow(Battle b, float speed, long now, int ms) {
            this.b = b;
            this.until = now + ms;
            this.speed = speed;
            this.last = now;
            b.slower(this, speed, now);
        }

        /** What a scene stands plays its clips on the player's machine, slower too: the server's count of them goes along, else it would be taken away before its end. */
        private void waits(long now) {
            long to = Math.min(now, until);
            lost += Math.max(0, to - last) * (1 - speed);
            last = Math.max(last, to);
            int whole = (int) lost;
            if (whole < 1) return;
            lost -= whole;
            for (Runner r : b.runners) if (r instanceof PieceCue p) p.held(whole);
        }

        @Override
        public boolean run(long now) {
            waits(now);
            if (now < until) return true;
            b.faster(this, now);
            b.held.back(Held.Thing.TIME);
            return false;
        }

        @Override
        public void drop() {
            b.faster(this, System.currentTimeMillis());
        }
    }

    /** A boss walks into its scene: from where it stands to its seat, at one pace, its legs under it. */
    static final class Comes implements Runner {
        private final Battle b;
        private final BattleUnit u;
        private final Vector3d from;
        private final long start;
        private final int ms;

        Comes(Battle b, BattleUnit u, long start, int ms) {
            this.b = b;
            this.u = u;
            this.from = new Vector3d(u.pos);
            if (from.y < u.seat.y - 1) from.y = u.seat.y;           // it was nowhere to be seen (Battle.hides)
            this.start = start;
            this.ms = Math.max(1, ms);
            if (from.distanceSquared(u.seat) < 0.01) return;
            Battle.turn(b.store(), u.ref, Battle.yawToward(from, u.seat));
            Battle.pose(b.store(), u.ref, true);
        }

        @Override
        public boolean run(long now) {
            if (!u.live()) return false;
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            if (p >= 1) {
                arrive(b, u);
                b.held.back(Held.Thing.BODY);
                return false;
            }
            u.pos.set(from).lerp(u.seat, p);
            TransformComponent tc = b.store().getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.pos));        // (an eye hangs over its place: without this it sank into the ground as it came, and stayed there)
            return true;
        }

        /** It stands in its seat and faces the band. */
        static void arrive(Battle b, BattleUnit u) {
            if (!u.live() || u.down) return;
            Store<EntityStore> store = b.store();
            u.pos.set(u.seat);
            TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(u.origin(u.seat));
            Battle.pose(store, u.ref, false);
            Battle.face(store, u);
        }
    }

    /** The camera goes round those of the party who stand: from where it is, in and down to their height, round, and there it stays. */
    static final class Orbit implements Runner {
        private static final double RADIUS = 5.0, UP = 1.9, LOOK = 1.15;
        private final Battle b;
        private final double turns, radius, a0, r0, h0;
        private final Vector3d middle = new Vector3d();
        private final long start;
        private final int ms;

        Orbit(Battle b, double turns, double radius, long start, int ms) {
            this.b = b;
            this.radius = radius;
            this.turns = turns;
            this.start = start;
            this.ms = Math.max(1, ms);
            int n = 0;
            for (BattleUnit u : b.party) {
                if (!u.live() || u.down) continue;
                middle.add(u.pos);
                n++;
            }
            if (n > 0) middle.div(n);
            else middle.set(b.arena.middle);
            Vector3d eye = b.camera.eye() != null ? b.camera.eye() : new Vector3d(b.overEye);
            a0 = Math.atan2(eye.z - middle.z, eye.x - middle.x);
            r0 = Math.hypot(eye.x - middle.x, eye.z - middle.z);
            h0 = eye.y - middle.y;
        }

        @Override
        public boolean run(long now) {
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            double in = Math.min(1, p / 0.35), near = in * in * (3 - 2 * in), round = p * p * (3 - 2 * p);
            double a = a0 + turns * 2 * Math.PI * round, r = r0 + (radius - r0) * near, h = h0 + (UP - h0) * near;
            Vector3d at = new Vector3d(middle).add(0, LOOK, 0), eye = new Vector3d(middle.x + Math.cos(a) * r, middle.y + h, middle.z + Math.sin(a) * r);
            b.camera.shot(new Vector3d(at).lerp(eye, Math.max(0.4, Feet.free(b.world, at, eye))), at, 0.5f);
            return p < 1;
        }
    }
}
