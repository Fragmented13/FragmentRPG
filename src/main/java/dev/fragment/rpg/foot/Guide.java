package dev.fragment.rpg.foot;

import java.util.ArrayList;
import java.util.List;

/**
 * What leads the player from step to step, worked out every tick from where he stands and where he looks: the line that says
 * what to do now, the mark on the screen, how far the road is open, the way of a fork he has gone into, whether he has come to
 * what waits, and when he has lost it. No Hytale in it: OnFoot plays what it says, and a test walks whole days on it.
 *
 * <p>The rule it holds: at every moment of a step there is a line, and a mark or the thing itself before his eyes; and nobody
 * can go ten blocks past a step that waits (Dec 21: Angel went through five clearings with a night open behind him).
 */
public final class Guide {
    // ---- the screen
    /** The lens of the player's own eyes, the picture's height in degrees (measured on Angel's PC, check 10), and the interface's own size. */
    public static final double LENS = 96, WIDE = 1920, HIGH = 1080;
    /** The height of the marks' row on the screen, and how near its sides a mark comes. */
    public static final double ROW = 50, EDGE = 190;
    private static final double HALF = Math.tan(Math.toRadians(LENS / 2)), UNIT = HIGH / 2 / HALF, UP = Math.atan((HIGH / 2 - ROW) / UNIT);

    // ---- the road's ends
    /** Open beyond a clearing's edge; from here on a hand turns him round; from here on he is set back. All less than ten blocks past the edge. */
    static final double OPEN = 2, SOFT = 0.8, FIRM = 6.5;
    /**
     * Round the clearing a step began at he goes where he likes, so far from its middle: a place's and a camp's own ground reaches this far
     * (rpg/sites), and the road he came by may run past it (Dec 23: beside the Singing Stones Angel was turned round seven times on
     * his way to their plates, and once in every camp as he came to the fire).
     */
    static final double ROUND = 35;
    /** So far from the stretch of road a step is on, he was taken there by something else (a death, a command): the band finds him. */
    static final double AWAY = 60;
    /** Past the middle of a parting by so much, he has chosen the way he is on. */
    static final double CHOSEN = 10;

    // ---- losing it
    /** Seconds without coming nearer until the band calls, and the least between two calls. Inside a place or the camp he may take his time. */
    public static final double LOST = 20, AGAIN = 60, IDLE = 45;
    /** So many blocks nearer count as coming nearer. */
    private static final double NEARER = 2, OFFWARD = 6;

    /**
     * The mark: where it stands on the screen (its middle), at which side's end (-1, 0, 1), how far he would have to turn to walk straight at it
     * (degrees, right above 0), how many steps to go, its words and its picture.
     */
    public record Mark(double x, int side, double turn, int steps, String text, String picture) { }

    /** He is turned round: a push along (dx, dz), or, set back, a place to stand at looking along (dx, dz). why: said now, or null as it was just said. */
    public record Turn(boolean back, double x, double y, double z, double dx, double dz, String why) { }

    /**
     * One tick's word. there: he has come to it (walked up to it, into an ambush, to the fire, out of the camp at dawn, out of a
     * place). way: the mouth of the fork he has gone into, or -1. carried: he is far from everything of this step. call: what the
     * nearest of the band says now, or null. chime: how loud the call of what waits sounds now, or 0. wisp: where on the road a
     * small light wakes now, or null. light: whether the tall light stands over it. ways: before a fork, a mark over the mouth of
     * each of its ways, in their order; one over each of the band who waits for him ({@link #people}); else empty.
     */
    public record Out(String line, Mark mark, Turn turn, boolean there, int way, boolean carried, String call, double chime, Trailing.Point wisp, boolean light, List<Mark> ways) { }

    private Route route;
    private Next next;
    private int way;
    private Trailing.Point aim;
    private boolean told;
    private double aimSteps, lo, hi;
    /** The clearings between which he is looked for on the road, and the one a step began at. */
    private int from, to, began;
    private boolean unknown;
    private List<Trailing.Point> mouths = List.of();
    private final List<Integer> mouthWays = new ArrayList<>();
    private Route.On at;

    /** Whether a spot is a clearing's own ground beyond its level floor: the glade behind a camp, a ring of stones at the side. */
    public interface Ground {
        boolean own(int clearing, double x, double z);
    }

    private Ground ground = (c, x, z) -> false;

    private double best, idle, pushed, saidWhy, chimeIn, wispIn, wispAt;
    /** Seconds since the band last called, through all steps. */
    private double since = AGAIN;
    private boolean wispLeft, alarmed;
    private int side;
    private String why;

    /** The road as it is known now: it may grow while a step waits. */
    public void road(Route r) {
        route = r;
        if (next != null) lay();
    }

    public Route road() {
        return route;
    }

    /** The journey is at a new step, or the same one has something new to say. way: the way of the leg that leads there, as the route counts them (0 the main one). */
    public void step(Next n, int way) {
        boolean same = next != null && n != null && next.kind() == n.kind() && next.clearing() == n.clearing();
        next = n;
        this.way = way;
        if (n == null || same) return;
        aim = null;
        told = false;
        alarmed = false;
        mouths = List.of();
        signs = List.of();
        best = Double.NaN;
        idle = 0;
        why = null;
        side = 0;
        pushed = saidWhy = 99;
        chimeIn = 3;
        wispIn = 0.4;
        wispAt = Double.NaN;
        lay();
    }

    public Next next() {
        return next;
    }

    /** Where what waits really stands, once its clearing is dressed: the fire, the pack, the signpost. */
    public void aim(double x, double y, double z) {
        aim = new Trailing.Point(x, y, z);
        told = true;
        lay();
    }

    /** What ground each clearing has of its own, as it was dressed. */
    public void ground(Ground g) {
        ground = g;
    }

    /** The mouths of a fork's ways, left to right. */
    public void mouths(List<Trailing.Point> m) {
        mouths = List.copyOf(m);
        lay();
    }

    /** The same, and what each way is called and what waits there (foot.Next's pictures): marks stand over them as he comes near. */
    public void mouths(List<Trailing.Point> m, List<String> signs, List<String> pictures) {
        this.signs = List.copyOf(signs);
        this.pictures = List.copyOf(pictures);
        mouths(m);
    }

    /** Those of the band who wait for him now, and what they are called: a mark stands over each while he is near them (Next's LEARN). */
    public void people(List<Trailing.Point> at, List<String> names) {
        mouths = List.copyOf(at);
        signs = List.copyOf(names);
        pictures = java.util.Collections.nCopies(names.size(), "band");
    }

    private List<String> signs = List.of(), pictures = List.of();
    /** So near a fork its ways have a mark each, and the fork itself none; and so far apart two marks stand at least, px. */
    static final double SPLIT = 20, ROOM = 270;

    /** A mark over each mouth, by where he looks; those that would stand on one another, or at the same end of the row, stand side by side. */
    private List<Mark> ways(double x, double z, double yaw, double pitch) {
        int n = Math.min(3, Math.min(mouths.size(), Math.min(signs.size(), pictures.size())));
        double[] b = new double[n], px = new double[n];
        List<Integer> row = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            b[i] = bearing(x, z, yaw, mouths.get(i).x(), mouths.get(i).z());
            px[i] = across(b[i], pitch);
            row.add(i);
        }
        row.sort(java.util.Comparator.comparingDouble(i -> b[i]));
        double[] at = new double[n];
        for (int k = 0; k < n; k++) at[k] = k == 0 ? px[row.get(k)] : Math.max(px[row.get(k)], at[k - 1] + ROOM);
        for (int k = n - 1; k >= 0; k--) at[k] = Math.min(at[k], (k == n - 1 ? WIDE - EDGE : at[k + 1] - ROOM));
        Mark[] out = new Mark[n];
        for (int k = 0; k < n; k++) {
            int i = row.get(k), side = px[i] <= EDGE + 0.5 ? -1 : px[i] >= WIDE - EDGE - 0.5 ? 1 : 0;
            out[i] = new Mark(at[k], side, Math.toDegrees(b[i]), (int) Math.round(Math.hypot(mouths.get(i).x() - x, mouths.get(i).z() - z)), signs.get(i), pictures.get(i));
        }
        return List.of(out);
    }

    public List<Trailing.Point> mouths() {
        return mouths;
    }

    /** They have seen him: the line says so until they are met. */
    public void alarm(boolean on) {
        alarmed = on;
    }

    /** Where what waits stands. */
    public Trailing.Point aim() {
        return aim;
    }

    /** The way of the route a fork's mouth opens to. */
    public int routeWay(int mouth) {
        return mouth < 0 || mouth >= mouthWays.size() ? 0 : mouthWays.get(mouth);
    }

    /** How many steps from the gate what waits is, and which way leads there. */
    public double aimSteps() {
        return aimSteps;
    }

    public int way() {
        return way;
    }

    /** Where he is by the road, as the last tick saw him. */
    public Route.On at() {
        return at;
    }

    /** Where the step is on the road and how far the road is open. */
    private void lay() {
        if (route == null || next == null) return;
        int c = next.clearing(), last = route.size() - 1;
        unknown = c > last || (next.kind() == Next.Kind.FORK || next.kind().out()) && c >= last && last < Stops.WHOLE - 1;
        if (unknown) c = last;
        Next.Kind k = next.kind();
        boolean inside = !unknown && (k.ground() || k.out() || k == Next.Kind.FORK || k == Next.Kind.LEARN);
        began = inside ? c : Math.max(0, c - 1);
        from = Math.max(0, began - 1);
        to = Math.min(last, c + 1);
        Route.Stop s = route.stop(c);
        double edge = route.steps(c) + s.half();
        lo = began == 0 ? Double.NEGATIVE_INFINITY : route.steps(began) - ROUND;
        hi = !unknown && (k == Next.Kind.INSIDE || k == Next.Kind.FORK || k == Next.Kind.LEARN || k.out()) ? Double.POSITIVE_INFINITY : edge + OPEN;
        mouthWays.clear();
        if (k == Next.Kind.FORK && !unknown) {
            if (mouths.isEmpty()) {
                List<Trailing.Point> m = new ArrayList<>();
                for (int w = 0; w < Math.max(1, route.ways(c)); w++) {
                    Route.Pose p = route.at(route.parting(c) + 8, w);
                    m.add(new Trailing.Point(p.x(), p.y(), p.z()));
                }
                mouths = m;
            }
            for (Trailing.Point m : mouths) mouthWays.add(route.way(c, m.x(), m.z()));
        }
        if (!told || unknown) {
            // the way out is shown from beyond the mouth, so that who walks at the mark goes through it
            Route.Pose p = unknown ? route.at(edge + 1, 0) : k.out() ? route.at(edge + 7, 0) : k == Next.Kind.FORK ? route.at(route.parting(c), 0) : null;
            aim = p == null ? new Trailing.Point(s.x(), s.y(), s.z()) : new Trailing.Point(p.x(), p.y(), p.z());
        }
        aimSteps = route.on(aim.x(), aim.z(), from, Math.max(from + 1, to)).steps();
    }

    /** The angle between where one looks and a place, right above 0, in radians. yaw as the game counts it: 0 looks north (-z), a quarter turn more looks west. */
    public static double bearing(double x, double z, double yaw, double px, double pz) {
        double fx = -Math.sin(yaw), fz = -Math.cos(yaw), dx = px - x, dz = pz - z;
        return Math.atan2(dx * -fz + dz * fx, dx * fx + dz * fz);
    }

    /** Where on the marks' row a place at this angle stands, seen with this pitch (up above 0): right over the thing itself; past either end, that end. */
    static double across(double bearing, double pitch) {
        double p = Math.max(-1.2, Math.min(0.55, pitch));
        if (Math.abs(bearing) > 1.53) return bearing > 0 ? WIDE - EDGE : EDGE;
        double x = WIDE / 2 + UNIT * Math.tan(bearing) * Math.cos(p + UP) / Math.cos(UP);
        return Math.max(EDGE, Math.min(WIDE - EDGE, x));
    }

    private Mark mark(double x, double z, double yaw, double pitch, double dist) {
        double b = bearing(x, z, yaw, aim.x(), aim.z()), px = across(b, pitch);
        int now = px <= EDGE + 0.5 ? -1 : px >= WIDE - EDGE - 0.5 ? 1 : 0;
        // right behind him the two ends are equally far: it stays at the one it is at until the other is clearly the shorter turn
        if (now != 0 && side == -now && Math.abs(b) > Math.toRadians(160)) now = side;
        side = now;
        if (now != 0) px = now < 0 ? EDGE : WIDE - EDGE;
        int n = Math.max(1, (int) Math.round(dist));
        String what = unknown ? "The road" : next.what();
        return new Mark(px, now, Math.toDegrees(b), n, what + ": " + n + (n == 1 ? " step" : " steps"), unknown ? "road" : next.picture());
    }

    /**
     * One tick: where he stands, where he looks (radians), whether he moves, how long since the last. The line is never null
     * while there is a step.
     */
    public Out tick(double x, double y, double z, double yaw, double pitch, boolean moving, double dt) {
        if (route == null || next == null) return new Out(null, null, null, false, -1, false, null, 0, null, false, List.of());
        since += dt;
        pushed += dt;
        saidWhy += dt;
        Route.On on = route.on(x, z, from, Math.max(from + 1, to));
        at = on;
        Route.Stop stop = route.stop(Math.min(next.clearing(), route.size() - 1)), first = route.stop(began);
        double straight = Math.hypot(aim.x() - x, aim.z() - z), middle = Math.hypot(stop.x() - x, stop.z() - z);
        boolean own = !unknown && middle > stop.half() && ground.own(next.clearing(), x, z);
        double dist = straight < 14 ? straight : Math.max(straight, Math.abs(aimSteps - on.steps()) + on.off());
        Next.Kind k = next.kind();
        // a place and the camp are where they are for all their ground; those who wait for him are round where he left them; everything else is one spot
        boolean ground = k.ground(), people = k == Next.Kind.LEARN, in = ground ? middle <= next.close() : (people ? straight : dist) <= next.close();

        double gone = Math.hypot(first.x() - x, first.z() - z);
        if (on.off() > AWAY || on.steps() < lo - AWAY && gone > ROUND + 2 * FIRM || on.steps() > hi + AWAY) {
            return new Out(line(in), mark(x, z, yaw, pitch, dist), null, false, -1, true, null, 0, null, true, List.of());
        }
        boolean there = false;
        int into = -1;
        if (!unknown) switch (k) {
            case MEET -> there = straight < 7.5 || on.steps() >= aimSteps - 1 && straight < 16;
            case QUIET -> there = straight < 6.5 || on.steps() >= aimSteps - 1;
            case FIRE -> there = straight < 9 || on.steps() >= aimSteps - 1 && straight < 16;
            // out by the road alone: a place's own ground reaches farther than its clearing (a mine, a tower at the side)
            case INSIDE, OUT, DAWN -> there = !own && out(on, stop, middle);
            // he goes on without them: out by the road, or so far away; not back along it. Beyond the last clearing no road is laid: any other way than back
            case LEARN -> there = straight > SOME && !own && out(on, stop, middle) || straight > next.close() && (on.steps() > aimSteps + SOME || next.clearing() >= route.size() - 1 && on.off() > SOME);
            case FORK -> into = into(x, z, on);
            default -> { }
        }
        Turn turn = there || into >= 0 ? null : turn(x, y, z, on, own || middle <= stop.half() + OPEN, gone);
        if (turn != null && turn.why() != null) why = turn.why();
        if (saidWhy > 3) why = null;
        String call = lost(dist, next.patient() && (in || !ground), moving, x, z, yaw, dt);
        if (call != null) {                                     // what the band says stands on the line too, a little longer
            why = call;
            saidWhy = -1.2;
        }
        boolean shown = !in || !ground && straight > 4 && k != Next.Kind.FORK && !people;
        boolean lit = !unknown && (!ground && !people || !in), calls = lit && !next.patient();
        boolean split = !unknown && !signs.isEmpty() && !mouths.isEmpty() && (k == Next.Kind.FORK && straight <= SPLIT || people && in);
        return new Out(why != null ? why : line(in || split), !split && (shown || unknown) ? mark(x, z, yaw, pitch, dist) : null, turn, there, into, false, call,
                chime(dist, calls && !in, moving, dt), wisp(on, calls, dt), lit, split ? ways(x, z, yaw, pitch) : List.of());
    }

    /** So many blocks from where those who wait for him stand are no more than a few steps about. */
    private static final double SOME = 9;

    /** Past the edge of the clearing by the road that goes on. */
    private boolean out(Route.On on, Route.Stop stop, double middle) {
        return middle > stop.half() + 1.5 && on.steps() > route.steps(next.clearing()) + stop.half() + 1.5 && (on.off() < 4 || middle > Next.PLACE + 4);
    }

    private String line(boolean in) {
        if (unknown) return "Wait here. The road is still growing.";
        if (alarmed && next.kind() == Next.Kind.FOES) return "They have seen you! Meet them.";
        return in ? next.near() : next.far();
    }

    /** The mouth he has gone into: he stands in it, or he is well down the way it opens to. */
    private int into(double x, double z, Route.On on) {
        for (int i = 0; i < mouths.size(); i++) if (Math.hypot(mouths.get(i).x() - x, mouths.get(i).z() - z) <= 2.5) return i;
        if (on.leg() != next.clearing() || on.steps() < route.parting(on.leg()) + CHOSEN || on.off() > 6) return -1;
        return mouthWays.indexOf(on.way());
    }

    /** What holds him: beyond the open stretch of road he is pushed back, and soon set back, looking at what waits. in: he is on the ground of what waits; off: how far from the middle of the clearing the step began at. */
    private Turn turn(double x, double y, double z, Route.On on, boolean in, double off) {
        double end = hi;
        String not = null;
        if (next.kind() == Next.Kind.FORK && !unknown && on.leg() == next.clearing()) {       // a way that is none of this fork's
            end = route.parting(on.leg()) + CHOSEN;
            not = "No way through there. Choose another.";
        }
        double beyond = in ? 0 : on.steps() - end;
        double behind = Math.min(lo - on.steps(), off - ROUND);          // the road he came by may bend round the clearing: only who is really away from it is behind it
        double d = Math.max(beyond, behind);
        if (d <= 0) return null;
        boolean past = beyond > 0;
        String said = null;
        if (saidWhy > 5) {
            saidWhy = 0;
            said = unknown ? "Wait here. The road is still growing." : not != null ? not : next.shut(past);
        }
        double open = past ? end : lo;
        if (d > FIRM) {
            Route.Pose p = route.at(past ? open - 1.5 : open + 1.5, past && not != null ? on.way() : 0);
            double dx = aim.x() - p.x(), dz = aim.z() - p.z(), l = Math.max(1e-6, Math.hypot(dx, dz));
            pushed = 0;
            return new Turn(true, p.x(), p.y(), p.z(), dx / l, dz / l, said);
        }
        if (d < SOFT || pushed < 0.45) return said == null ? null : new Turn(false, x, y, z, 0, 0, said);
        pushed = 0;
        // behind, along the road from where he is; beyond, to the end of what is open
        Route.Pose p = past ? route.at(open - 4, not != null ? on.way() : 0) : route.at(on.steps() + 4, on.way());
        double dx = p.x() - x, dz = p.z() - z, l = Math.max(1e-6, Math.hypot(dx, dz));
        return new Turn(false, x, y, z, dx / l, dz / l, said);
    }

    /** Twenty seconds without coming nearer, and one of the band says where it is; not more than once a minute. */
    private String lost(double dist, boolean patient, boolean moving, double x, double z, double yaw, double dt) {
        if (Double.isNaN(best)) best = dist;
        idle += dt;
        if (patient) {
            if (moving && idle > IDLE / 2) idle -= dt / 2;      // he looks about: he has more time
            best = dist;
        } else if (dist < best - NEARER) {
            best = dist;
            idle = 0;
        } else if (dist > best + OFFWARD) {                     // he goes away from it: coming back counts as coming nearer
            best = dist;
        }
        if (idle < (patient ? IDLE : LOST) || since < AGAIN) return null;
        idle = 0;
        since = 0;
        double b = bearing(x, z, yaw, aim.x(), aim.z());
        return unknown ? null : next.call(Math.abs(b) < Math.toRadians(35) ? 0 : b < 0 ? -1 : 1, Math.abs(b) > Math.toRadians(130));
    }

    /** How loud what waits is heard at a distance: hardly at sixty steps, fully beside it. */
    public static double loud(double dist) {
        double near = Math.max(0, Math.min(1, 1 - (dist - 8) / 60));
        return 0.15 + 0.85 * near * Math.sqrt(near);
    }

    private double chime(double dist, boolean lit, boolean moving, double dt) {
        chimeIn -= dt;
        if (!lit || chimeIn > 0 || idle > 9 && !moving) return 0;
        double v = loud(dist);
        chimeIn = 6.8 - 3.8 * v;
        return v;
    }

    /** Small lights run along the road from his feet toward what waits, one after another, then rest and run again. */
    private Trailing.Point wisp(Route.On on, boolean lit, double dt) {
        wispIn -= dt;
        if (!lit || wispIn > 0) return null;
        double sign = aimSteps >= on.steps() ? 1 : -1;
        if (Double.isNaN(wispAt)) wispAt = on.steps() + sign * 3;
        double gone = (wispAt - on.steps()) * sign, left = (aimSteps - wispAt) * sign;
        if (gone > 34 || left < 2 || gone < 0) {
            wispAt = Double.NaN;
            wispIn = 1.5;
            return null;
        }
        Route.Pose p = route.at(wispAt, way);
        wispLeft = !wispLeft;
        wispAt += sign * 4;
        wispIn = 0.16;
        double s = wispLeft ? -1.7 : 1.7;
        return new Trailing.Point(p.x() - p.dz() * s, p.y(), p.z() + p.dx() * s);
    }
}
