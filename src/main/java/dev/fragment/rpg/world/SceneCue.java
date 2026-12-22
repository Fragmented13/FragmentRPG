package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.modules.time.WorldTimeResource;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.util.EventTitleUtil;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

/**
 * SCENE cues: what the moments round a fight do besides clips and sounds (rpg/moments.json): the player's sky runs to an
 * hour, the camera stands under a boss's chin or goes round the band, the boss's name stands on the screen in the game's own
 * title, time runs slowly, the fight's panels make room. All of it is the player's alone, and all of it is put back: by the
 * scene's own last beats, by {@link #cut} when a click ends it early, by the fight's end.
 */
final class SceneCue {
    private SceneCue() { }

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        switch (c.what) {
            case "light" -> b.runners.add(new Sky(b, c.to, now, c.lasts));
            case "light-back" -> b.runners.add(new Sky(b, Double.NaN, now, c.lasts));
            case "panels" -> panels(b, c.to > 0);
            case "shot" -> {
                Moments.Shot s = Moments.defaults().shot(c.text);
                if (u == null || s == null || b.arena == null) return;
                Vector3d[] shot = at(b, u, s);
                b.camera.shot(shot[0], shot[1], (float) c.to);
            }
            case "creep" -> {           // on toward what it looks at, two fifths of the way, as slowly as the scene says
                Vector3d eye = b.camera.eye(), at = b.camera.at();
                if (eye != null && at != null) b.camera.shot(eye.lerp(at, 0.4), at, (float) c.to);
            }
            case "overview" -> CameraCue.overview(b, (float) c.to);
            case "title" -> {
                if (u != null) b.meets(u);
                if (u != null) EventTitleUtil.showEventTitleToPlayer(b.player, Message.raw(u.shown()), c.text == null ? null : Message.raw(c.text), true, null, c.lasts / 1000f, 0.25f, 0.5f);
            }
            case "ground" -> {
                if (u != null) EffectCue.particle(b, c.text, new Vector3d(u.pos).add(0, 0.05, 0), 0f);
            }
            case "slow" -> b.runners.add(new Slow(b, (float) c.to, now + c.lasts));
            case "orbit" -> b.runners.add(new Orbit(b, c.to, now, c.lasts));
            case "stays" -> {
                if (u == null) return;
                u.epithet = c.text;
                UICommandBuilder cmd = new UICommandBuilder();
                b.drawFoes(cmd);
                b.hud.send(cmd);
            }
            default -> Quiet.note("a scene cue with nothing to do: " + c.what);
        }
    }

    /** Is this a cue whose doing outlasts its scene, so that a scene cut short still has to do it? */
    static boolean leaves(Cue c) {
        return switch (c.kind) {
            case PLATE, PANEL, MARK -> true;
            case SCENE -> switch (c.what) {
                case "light", "light-back", "panels", "overview", "stays" -> true;
                default -> false;
            };
            default -> false;
        };
    }

    /** A scene is cut short: what still runs of it stops, and its title goes. */
    static void cut(Battle b) {
        for (int i = b.runners.size() - 1; i >= 0; i--) {
            Runner r = b.runners.get(i);
            if (r instanceof Slow || r instanceof Orbit) {
                r.drop();
                b.runners.remove(i);
            } else if (r instanceof Sky s) {
                s.finish();
                b.runners.remove(i);
            }
        }
        EventTitleUtil.hideEventTitleFromPlayer(b.player, 0.1f);
        CameraCue.overview(b, 0.2f);
    }

    /** The fight's own panels (Hud/FragmentRPG): each file's piece is named after it. The bar, the card and the ribbon come and go by themselves. */
    static void panels(Battle b, boolean shown) {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String f : new String[]{"Rail", "Party", "Foes"}) BattleHud.show(cmd, "#Rpg" + f, shown);
        b.hud.send(cmd);
    }

    /**
     * Where the camera stands and what it looks at for a shot of one body: ahead of the face it turns to the other side, to
     * the side the fight is watched from (so the picture never crosses the lane), all in shares of its height.
     */
    static Vector3d[] at(Battle b, BattleUnit u, Moments.Shot s) {
        double tall = Math.max(1.2, u.place != null ? u.place.size().tall() : u.look.box().tall());
        Stage.Seat stands = u.place;
        double ahead = u.unit.side == dev.fragment.rpg.rules.Unit.ENEMIES ? -1 : 1, side = b.eyeLane != null && stands != null && b.eyeLane[1] < stands.r() ? -1 : 1;
        Vector3d eye = new Vector3d(u.pos).add(b.arena.fx * ahead * s.ahead() * tall + b.arena.rx * side * s.side() * tall, s.up() * tall,
                b.arena.fz * ahead * s.ahead() * tall + b.arena.rz * side * s.side() * tall);
        return new Vector3d[]{eye, new Vector3d(u.pos).add(0, s.look() * tall, 0)};
    }

    /** The player's sky on its way to an hour, the short way round the clock; the world's own is given back, not only shown. */
    static final class Sky implements Runner {
        private final Battle b;
        private final double from, to;
        private final long start;
        private final int ms;

        /** to: an hour of the day, or NaN for the world's own (or the one the fight is held at: stage.json light). */
        Sky(Battle b, double to, long start, int ms) {
            this.b = b;
            this.from = Double.isNaN(b.sky) ? world(b) : b.sky;
            this.to = to;
            this.start = start;
            this.ms = ms;
        }

        private static double world(Battle b) {
            if (b.look.lightHour() > 0) return b.look.lightHour();
            WorldTimeResource t = b.store().getResource(WorldTimeResource.getResourceType());
            return t.getDayProgress() * WorldTimeResource.HOURS_PER_DAY;
        }

        /** An hour p of the way from one to another, over midnight where that is nearer. */
        static double between(double from, double to, double p) {
            double d = to - from;
            if (d > 12) d -= 24;
            if (d < -12) d += 24;
            double h = (from + d * p) % 24;
            return h < 0 ? h + 24 : h;
        }

        @Override
        public boolean run(long now) {
            double p = ms <= 0 ? 1 : Math.max(0, Math.min(1, (now - start) / (double) ms));
            if (p >= 1) {
                finish();
                return false;
            }
            double goal = Double.isNaN(to) ? world(b) : to, eased = p * p * (3 - 2 * p);
            b.showHour(between(from, goal, eased));
            return true;
        }

        void finish() {
            if (Double.isNaN(to)) b.worldsHour();
            else b.showHour(to);
        }
    }

    /** Time runs slowly for the player until its time is up. */
    static final class Slow implements Runner {
        private final Battle b;
        private final long until;

        Slow(Battle b, float speed, long until) {
            this.b = b;
            this.until = until;
            Tempo.client(b.player, speed);
        }

        @Override
        public boolean run(long now) {
            if (now < until) return true;
            drop();
            return false;
        }

        @Override
        public void drop() {
            Tempo.client(b.player, 1f);
        }
    }

    /** The camera goes round those of the party who stand: from where it is, in and down to their height, round, and there it stays. */
    static final class Orbit implements Runner {
        private static final double RADIUS = 5.0, UP = 1.9, LOOK = 1.15;
        private final Battle b;
        private final double turns, a0, r0, h0;
        private final Vector3d middle = new Vector3d();
        private final long start;
        private final int ms;

        Orbit(Battle b, double turns, long start, int ms) {
            this.b = b;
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
            double a = a0 + turns * 2 * Math.PI * round, r = r0 + (RADIUS - r0) * near, h = h0 + (UP - h0) * near;
            b.camera.shot(new Vector3d(middle.x + Math.cos(a) * r, middle.y + h, middle.z + Math.sin(a) * r), new Vector3d(middle).add(0, LOOK, 0), 0.5f);
            return p < 1;
        }
    }
}
