package dev.fragment.rpg.stage;

import java.util.Set;

/**
 * The ways things and bodies go when a form sends them (Dec 22): an arrow out of the sky, a shield that swings round, a body that
 * is thrown over its friends' heads, dragged along the floor, lifted, swallowed. Plain maths with no game in it: places are
 * {f, r, u} in the lane (along it toward the enemies, across it, up), a share of the time goes in, a place comes out.
 * {@link Extras} and {@link Going} take what is there along them; world/FormCue and world/MoveCue show it.
 */
public final class Paths {
    private Paths() { }

    /**
     * How something shot goes (Cue SHOT). straight; arc: lobbed; low: a flat hop; curve: swung out to a side; sky: down onto it;
     * up: away over whoever sent it; through: on past the one it hits; over: past its head and into the ground behind; back: on
     * round behind the one it comes from and home.
     * <p>(Dec 24) slants: down out of the far sky across the whole picture, as a meteor comes; weaves: as a wasp flies, every one of a swarm its
     * own way; bounds: along the ground, as a boulder rolls.
     */
    public static final Set<String> SHOTS = Set.of("straight", "arc", "low", "curve", "sky", "up", "through", "over", "back", "slants", "weaves", "bounds");

    /**
     * How a body goes (Cue MOVE), beside the runs and shoves of old. thrown: high over its side, turning; dragged: along the floor;
     * steps, walks: on its feet; leap: a high arc to one side of whom it strikes; behind: over the enemies to their far side;
     * lifted: up, and there until it drops; sinks: into the ground and out again; slips: its feet go from under it; out, back: out
     * of reach and home; flees: off, for good; swallowed: down a hole, for good; held: before another; free: home from there; spins:
     * round where it stands; knockback: a shove. charges: it runs at the band, meets a wall before it (or nobody) and goes home; pit: it
     * runs, falls into the ground before the band, climbs out and goes home.
     * <p>The lands' creatures (Dec 22): among: a hop over the band's heads to their backs, and there until it is thrown out; pulled: a hero is
     * dragged into the front line, and there until he may go; aloft: up over another's head and held there; tossed: from there in an arc at
     * somebody, turning; crosses: over to the other side on its feet, and there from now on.
     */
    public static final Set<String> WAYS = Set.of("thrown", "dragged", "steps", "walks", "leap", "behind", "lifted", "drops", "sinks", "slips", "out", "back", "flees",
            "swallowed", "held", "free", "spins", "knockback", "charges", "pit", "among", "pulled", "aloft", "tossed", "crosses", "mounts");

    /** Whether it leaps at whom it strikes: down before them, or (mounts, Dec 24: the Rodeo) onto their shoulders, and there until it goes home. */
    public static boolean leaps(String way) {
        return way.equals("leap") || way.equals("mounts");
    }

    /** Whether whoever stands at the end of this way looks back the way it came: at the backs it leapt over, or at those it has left. */
    public static boolean turned(String way) {
        return way.equals("behind") || way.equals("among") || way.equals("crosses");
    }

    /**
     * Where one of theirs stands among the band: at the back of the one it struck, clear of any other that is there already (taken: {f, r}).
     * edge: how far out the band's last one reaches; nose: how far its own body reaches ahead.
     */
    public static double[] among(double r, double edge, double nose, java.util.List<double[]> taken) {
        double at = r;
        for (int k = 0; k < 6; k++) {
            at = r + (k % 2 == 1 ? -1.4 : 1.4) * ((k + 1) / 2);
            boolean free = true;
            for (double[] t : taken) free &= Math.abs(t[1] - at) >= 1.3;
            if (free) break;
        }
        return new double[]{-(Math.abs(edge) + 0.5 + nose), at};
    }

    /** Where a hero strikes one of theirs that stands among the band: between it and the backs it looks at. */
    public static double[] atAmong(Stage.Seat attacker, Stage.Seat target, double clear) {
        return new double[]{target.f() + target.size().nose() + clear + attacker.size().nose(), target.r() - 0.35};
    }

    /**
     * Where a hero who is pulled out of the back row stands: a step before the line of those in front ({f, r} of each), at the free place
     * nearest to its middle, where the eye has nobody before him; f, r: his own.
     */
    public static double[] pulled(double f, double r, java.util.List<double[]> front) {
        if (front.isEmpty()) return new double[]{f / 2, r / 2};
        double line = 0, middle = 0;
        for (double[] x : front) {
            line += x[0] / front.size();
            middle += x[1] / front.size();
        }
        if (front.size() == 1) middle = -middle;                // beside the one who stands there, toward the other half of the lane
        for (int k = 0; k < 120; k++) {
            double at = middle + (k % 2 == 1 ? 0.1 : -0.1) * ((k + 1) / 2);      // toward the eye first
            boolean free = true;
            for (double[] x : front) free &= Math.abs(x[1] - at) >= 1.2;
            if (free) return new double[]{line + 0.45, at};
        }
        return new double[]{line + 1.0, r};
    }

    /** Where a giant that changes sides stands: behind the band, on the side away from the camera, so that it covers none of them. */
    public static double[] crosses(double edge, double nose) {
        return new double[]{-(Math.abs(edge) + 1.0 + nose), -2.4};
    }

    /** How high over the ground the sky is, for what falls out of it, blocks. */
    static final double SKY = 9;

    private static double ease(double p) {
        return p * p * (3 - 2 * p);
    }

    private static double[] along(double[] a, double[] b, double p) {
        return new double[]{a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p};
    }

    /** For how many times the way to its mark something flies: what goes on past it does. */
    public static double flies(String way) {
        return switch (way) {
            case "through" -> 1.5;
            case "over" -> 1.35;
            default -> 1;
        };
    }

    /**
     * Where something shot from a to b is, at a share of the time it has to get there (past 1 for what goes on, up to
     * {@link #flies}). nth: which of several sent together, so that they do not fly in each other.
     */
    public static double[] shot(String way, double[] a, double[] b, double p, int nth) {
        double df = b[0] - a[0], dr = b[1] - a[1], far = Math.hypot(df, dr);
        double nf = far < 1e-9 ? 0 : -dr / far, nr = far < 1e-9 ? 1 : df / far;            // to its side
        double ff = far < 1e-9 ? 1 : df / far, fr = far < 1e-9 ? 0 : dr / far;              // ahead
        double fan = nth == 0 ? 0 : (nth % 2 == 1 ? 1 : -1) * 0.34 * ((nth + 1) / 2);
        switch (way) {
            case "arc", "low" -> {
                double[] at = along(a, b, p);
                double bow = Math.sin(Math.PI * Math.min(1, p));
                at[2] += bow * (way.equals("arc") ? 0.6 + 0.22 * far : 0.5);
                at[0] += nf * fan * bow;
                at[1] += nr * fan * bow;
                return at;
            }
            case "curve" -> {
                double[] at = along(a, b, p);
                double bow = Math.sin(Math.PI * Math.min(1, p)), out = (0.5 + 0.2 * far) * (nth % 2 == 0 ? 1 : -1);
                return new double[]{at[0] + nf * out * bow, at[1] + nr * out * bow, at[2] + 0.35 * bow};
            }
            case "sky" -> {                         // out of the sky a little on the sender's side, faster and faster
                double q = Math.pow(p, 1.7);
                double[] from = {b[0] - ff * 2.2 + nf * fan, b[1] - fr * 2.2 + nr * fan, SKY + 0.4 * nth};
                return along(from, new double[]{b[0] + nf * fan, b[1] + nr * fan, b[2]}, q);
            }
            case "slants" -> {                      // from high behind whoever sends it, on the far side from the eye: the picture sees it come for as long as it may
                double[] from = {b[0] - ff * 8.5, b[1] - 3.2, SKY - 1.6};
                return along(from, b, Math.pow(p, 1.2));
            }
            case "weaves" -> {
                double[] at = along(a, b, p);
                double bow = Math.sin(Math.PI * Math.min(1, p)), turn = 2 * Math.PI * (1.4 * p + 0.38 * nth);
                double wide = (0.75 + 0.12 * (nth % 3)) * bow, lies = (nth % 5 - 2) * 0.34 * bow;
                return new double[]{at[0] + nf * (lies + wide * Math.sin(turn)), at[1] + nr * (lies + wide * Math.sin(turn)), at[2] + bow * (0.75 + 0.35 * Math.cos(turn) + 0.12 * (nth % 2))};
            }
            case "bounds" -> {
                double[] at = along(a, b, p);
                double low = Math.min(0.55, Math.min(a[2], b[2])), bow = Math.sin(Math.PI * Math.min(1, p)), x;
                if (p < 0.24) at[2] = low + (a[2] - low) * (1 - (p / 0.24) * (p / 0.24));
                else if (p < 0.64) {
                    x = (p - 0.24) / 0.40;
                    at[2] = low + (0.85 - 0.12 * (nth % 3)) * 4 * x * (1 - x);
                } else at[2] = low + (b[2] - low) * Math.sin(Math.PI / 2 * Math.min(1, (p - 0.64) / 0.36));
                return new double[]{at[0] + nf * 1.6 * fan * bow, at[1] + nr * 1.6 * fan * bow, at[2]};
            }
            case "up" -> {
                double q = 1 - (1 - p) * (1 - p);
                return new double[]{a[0] + 0.6 * ff * q, a[1] + 0.6 * fr * q, a[2] + (SKY - a[2]) * q};
            }
            case "over" -> {                        // a hand over its head, then down into the ground behind it
                double[] top = {b[0], b[1], b[2] + 1.0};
                if (p <= 1) return along(a, top, p);
                double q = (p - 1) / (flies(way) - 1);
                return new double[]{b[0] + ff * 2.6 * q, b[1] + fr * 2.6 * q, top[2] * (1 - q * q) + 0.15 * q * q};
            }
            case "through" -> {
                return along(a, b, p);
            }
            case "back" -> {                        // on behind the last one, round, and home past the side they do not stand on
                double[] far1 = {a[0] + (a[0] >= b[0] ? 4.2 : -4.2), a[1] + 1.4, a[2] + 0.5}, side = {(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 2.2, a[2] + 0.6};
                double x = 1 - p;                   // a curve through both, from a to b
                double w0 = x * x * x, w1 = 3 * x * x * p, w2 = 3 * x * p * p, w3 = p * p * p;
                double[] at = new double[3];
                for (int i = 0; i < 3; i++) at[i] = w0 * a[i] + w1 * far1[i] + w2 * side[i] + w3 * b[i];
                return at;
            }
            default -> {
                double[] at = along(a, b, p);
                double bow = Math.sin(Math.PI * Math.min(1, p));
                return new double[]{at[0] + nf * fan * bow, at[1] + nr * fan * bow, at[2] + 0.12 * nth * bow};
            }
        }
    }

    /** Whether a way ends where it began, or stays where it ends. */
    public static boolean returns(String way) {
        return way.equals("sinks") || way.equals("slips") || way.equals("spins") || way.equals("knockback") || way.equals("charges") || way.equals("pit");
    }

    /**
     * Where one that charges the band is stopped: nose, how far out along the lane the band's front reaches; r0, r1: its ends across the lane;
     * r: where the other comes from; clear: how far from what stands or opens there (a block and a half before the front:
     * GroundCue's before) its feet stay.
     */
    public static double[] before(double nose, double r0, double r1, double r, double clear) {
        return new double[]{nose + 1.5 + clear, Math.max(r0, Math.min(r1, r))};
    }

    /** Whether whoever goes this way is gone at its end. */
    public static boolean leaves(String way) {
        return way.equals("flees") || way.equals("swallowed");
    }

    /**
     * Where a body goes to on its way: from its place now, its own seat as it stands, the place of the other body (or null), whether it is
     * an enemy, what its way is told (how high it is lifted), how far out along the lane the last body of the other side reaches. Its
     * feet, {f, r, u}. seat null: it is not in it now (it stands before its target, or hangs somewhere), and what ends where it began ends there.
     */
    public static double[] end(String way, double[] now, double[] seat, double[] other, boolean enemy, double size, double edge) {
        double ahead = enemy ? -1 : 1;              // the way it faces
        double[] own = seat == null ? new double[]{now[0], now[1], 0} : new double[]{seat[0], seat[1], 0};
        return switch (way) {
            case "lifted" -> new double[]{own[0], own[1], size};
            case "behind" -> new double[]{ahead * (Math.abs(edge) + 1.4), Math.max(0.3, own[1]), 0};
            case "out" -> new double[]{own[0] - ahead * 4.5, own[1], 0};
            case "flees" -> new double[]{now[0] - ahead * 9, now[1] + 1.5, 0};
            case "swallowed" -> other == null ? new double[]{now[0], now[1], -2.4} : new double[]{other[0], other[1], -2.4};
            case "held" -> other == null ? own : new double[]{other[0] - ahead * 1.35, other[1], 0};
            case "leap", "charges", "pit", "among", "pulled", "tossed", "crosses" -> other == null ? own : new double[]{other[0], other[1], 0};
            case "aloft", "mounts" -> other == null ? own : new double[]{other[0], other[1], size};
            case "sinks", "slips", "spins" -> seat == null ? now.clone() : new double[]{seat[0], seat[1], now[2]};
            default -> own;                         // thrown, dragged, on its feet: into its seat as the rules have it now
        };
    }

    /**
     * Where a body is on its way from a to b at a share of the time, and how far it has turned about itself: {f, r, u, turns}.
     * size: what its way is told (how high it is lifted), else 1.
     */
    public static double[] body(String way, double[] a, double[] b, double p, double size) {
        p = Math.max(0, Math.min(1, p));
        double far = Math.hypot(b[0] - a[0], b[1] - a[1]);
        switch (way) {
            case "thrown" -> {                      // up over their heads, turning over, and down hard
                double[] at = along(a, b, p);
                at[2] = Math.max(0, at[2]) + 2.4 * Math.sin(Math.PI * Math.pow(p, 0.9));
                return new double[]{at[0], at[1], at[2], p < 1 ? 1.5 * p : 0};
            }
            case "leap", "mounts", "behind" -> {
                double[] at = along(a, b, ease(p));
                at[2] += (leaps(way) ? 1.7 + 0.12 * far : 2.6 + 0.1 * far) * Math.sin(Math.PI * p);
                return new double[]{at[0], at[1], at[2], 0};
            }
            case "among" -> {                       // a hop over their shoulders
                double[] at = along(a, b, ease(p));
                at[2] += (1.5 + 0.1 * far) * Math.sin(Math.PI * p);
                return new double[]{at[0], at[1], at[2], 0};
            }
            case "aloft" -> {
                double[] at = along(a, b, ease(p));
                return new double[]{at[0], at[1], at[2], 0};
            }
            case "tossed" -> {                      // from over his head in an arc, head over heels, and down before whom it hits
                double[] at = along(a, b, p);
                at[2] = Math.max(0, a[2] * (1 - p * p) + (0.3 + 0.05 * far) * Math.sin(Math.PI * p));
                return new double[]{at[0], at[1], at[2], p < 1 ? 2 * p : 0};
            }
            case "dragged", "held", "pulled" -> {   // a jerk, then along the floor
                double[] at = along(a, b, 1 - Math.pow(1 - p, 2.4));
                return new double[]{at[0], at[1], at[2], 0};
            }
            case "lifted" -> {
                double[] at = along(a, b, ease(p));
                return new double[]{at[0], at[1], at[2], 0.12 * ease(p)};
            }
            case "drops" -> {
                double[] at = along(a, b, p * p);
                return new double[]{at[0], at[1], at[2], 0};
            }
            case "sinks" -> {                       // gone to the shoulders, a while, and climbs out
                double u = p < 0.16 ? -1.35 * ease(p / 0.16) : p < 0.66 ? -1.35 : -1.35 * (1 - ease((p - 0.66) / 0.34));
                double[] at = along(a, b, ease(Math.min(1, p / 0.3)));
                return new double[]{at[0], at[1], at[2] + u, 0};
            }
            case "slips" -> {                       // its feet shoot forward, it lies, it gets up where it stood
                double out = p < 0.2 ? ease(p / 0.2) : p < 0.7 ? 1 : 1 - ease((p - 0.7) / 0.3);
                double[] at = along(a, b, ease(Math.min(1, p / 0.3)));
                return new double[]{at[0], at[1] + 0.35 * out, at[2], 0.18 * out};
            }
            case "charges" -> {                     // there in 0.26 of its time, held up, and home
                double q = p < 0.26 ? ease(p / 0.26) : p < 0.52 ? 1 : 1 - ease((p - 0.52) / 0.48), jar = p > 0.26 && p < 0.36 ? 0.35 * Math.sin(Math.PI * (p - 0.26) / 0.10) : 0;
                double[] at = along(a, b, q);
                return new double[]{at[0] + (a[0] > b[0] ? jar : -jar), at[1], a[2], 0};
            }
            case "pit" -> {                         // it runs, drops to the shoulders, stays, climbs out, goes home
                double q = p < 0.19 ? ease(p / 0.19) : p < 0.80 ? 1 : 1 - ease((p - 0.80) / 0.20);
                double u = p < 0.19 ? 0 : p < 0.27 ? -1.45 * ease((p - 0.19) / 0.08) : p < 0.66 ? -1.45 : p < 0.80 ? -1.45 * (1 - ease((p - 0.66) / 0.14)) : 0;
                double[] at = along(a, b, q);
                return new double[]{at[0], at[1], a[2] + u, 0};
            }
            case "swallowed" -> {                   // drawn in slowly, then down
                double[] at = along(a, b, Math.pow(p, 1.4));
                double u = p < 0.45 ? 0 : -2.4 * Math.pow((p - 0.45) / 0.55, 1.5);
                return new double[]{at[0], at[1], u, 1.6 * p * p};
            }
            case "spins" -> {
                return new double[]{a[0], a[1], a[2], ease(p)};
            }
            case "knockback" -> {
                double out = Math.sin(Math.PI * p);
                return new double[]{a[0] + (b[0] - a[0]) * out, a[1] + (b[1] - a[1]) * out, a[2], 0};
            }
            default -> {                            // on its feet
                double[] at = along(a, b, 1 - (1 - p) * (1 - p));
                return new double[]{at[0], at[1], Math.max(0, at[2]), 0};
            }
        }
    }

    /** What floats is never quite still: how far over its height it is, so many ms after it came there. */
    public static double bob(long ms) {
        return 0.12 * Math.sin(ms / 1000.0 * 2.1);
    }
}
