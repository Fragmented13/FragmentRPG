package dev.fragment.rpg.stage;

import java.util.List;

/**
 * Where the camera stands in the moments round a fight (rpg/moments.json shots), worked out in the lane from the seats that
 * are there: low before one body, or over the shoulder of one of the band with its enemy beyond. Plain maths, as every seat
 * and shot of a fight is (Stage): nobody stands in the picture between the eye and the one it is about, its head is in the
 * picture, the eye is inside nobody and over what grows on the ground, and it stays on the side the fight is watched from, so
 * that left stays left. ShotsTest looks through each of them over many formations.
 */
public final class Shots {
    private Shots() { }

    /** Where an eye stands and what it looks at, in the lane: f, r and up each. */
    public record View(double[] eye, double[] at) { }

    /** The eye is no lower than this over the floor, blocks: grass and flowers are a block tall. */
    public static final double LOWEST = 1.35;
    /** How far the eye keeps from every body, blocks. */
    public static final double ROOM = 0.8;
    /** How much of the picture's half angle what must be seen may use. */
    private static final double INSIDE = 0.94;

    /**
     * A shot of one body: ahead of its face and to a side, in shares of its height. The side is the one the fight is watched
     * from (watchR: its eye's place across the lane), wider or narrower where somebody stands in the way, and the other only where no place on this one is clear (Dec 24: the ranks stand close). For one of the back
     * row, with others of its side close before it, the eye goes higher and farther to look over them; as asked if there is no clear one.
     */
    public static View body(Moments.Shot s, Stage.Seat star, List<Stage.Seat> all, double watchR, double fov, double aspect) {
        double tall = star.size().tall(), toward = star.enemy() ? -1 : 1, watch = watchR >= star.r() ? 1 : -1;
        double ahead = Math.max(s.ahead() * tall, star.size().nose() + 1.9), up = Math.max(LOWEST, s.up() * tall);
        double[] at = {star.f(), star.r(), s.look() * tall};
        View asked = null, seen = null;
        // on the side the fight is watched from first, from as low as was asked, then over their heads; the other side of the lane only where nothing else is clear
        for (int side = 1; side >= -1; side -= 2) for (double over : new double[]{0, 0.5, 1, 1.6, 2.3}) {
            for (double far : s.alone() ? new double[]{1, 0.86, 0.74, 1.25} : over == 0 ? new double[]{1, 0.85} : new double[]{1, 0.85, 1.25, 1.6}) {
                for (double k : new double[]{1, 1.7, 0.5, 2.4, 0.15}) {
                    View v = new View(new double[]{star.f() + toward * ahead * far, star.r() + side * watch * k * s.side() * tall, up + over}, at);
                    if (asked == null) asked = v;
                    if (!free(v.eye, all) || !sees(v, star, all, fov, aspect)) continue;
                    if (far < 1 && Math.abs(above(v, new double[]{star.f(), star.r(), tall})) > 0.88 * Math.toRadians(fov) / 2) continue;       // nearer than asked only with a little air over its head
                    if (!s.alone() || alone(v, star, all, fov, aspect)) return v;
                    if (seen == null) seen = v;
                }
            }
        }
        return seen != null ? seen : asked;
    }

    /** Whether nothing solid stands between two points of the world, {x, y, z} each. */
    public interface Clear {
        boolean between(double[] a, double[] b);
    }

    private static final double[] RISES = {0, 0.35, 0.7, 1.05, 1.4, 1.75, 2.1};

    /**
     * By how much an eye has to rise to see whom its picture is about down to their feet: a block that stands right before the lens fills the foot of the picture (a ruin's before
     * the Void Guardian's legs, in his game, Dec 24). The least rise that hides nobody's feet, or the fewest; what it looks at must stay in sight. 0 where rising does not help.
     */
    public static double rise(double[] eye, double[] at, List<double[]> feet, Clear c) {
        double best = 0;
        int fewest = Integer.MAX_VALUE;
        for (double up : RISES) {
            double[] e = {eye[0], eye[1] + up, eye[2]};
            if (up > 0 && !c.between(at, e)) continue;
            int hidden = 0;
            for (double[] f : feet) if (!c.between(f, e)) hidden++;
            if (hidden < fewest) {
                fewest = hidden;
                best = up;
            }
            if (hidden == 0) break;
        }
        return best;
    }

    /** Whether nobody of the other side stands in the picture between the eye and the one it is about: no back, and no head at its lower edge. */
    private static boolean alone(View v, Stage.Seat star, List<Stage.Seat> all, double fov, double aspect) {
        for (Stage.Seat o : all) {
            if (o.enemy() == star.enemy()) continue;
            double off = Math.abs(aside(v, o.f(), o.r())), d = Math.hypot(o.f() - v.eye[0], o.r() - v.eye[1]);
            if (off > Math.PI / 2 || off - Math.atan2(o.size().halfWide() + 1.1, d) > across(fov, aspect)) continue;          // behind it, or beside the picture (with what they hold: an axe stands a block out)
            if (above(v, new double[]{o.f(), o.r(), o.size().tall() + 0.9}) > -Math.toRadians(fov) / 2) return false;            // (a hat, a staff that is lifted)
        }
        return true;
    }

    /**
     * Over the shoulder of one of the band: his back stands at the side of the picture, the enemy beyond in the middle. Of the
     * places behind him on the side the fight is watched from, the one that shows him best at the picture's third; null if none
     * shows the enemy whole.
     */
    public static View shoulder(Stage.Seat star, Stage.Seat him, List<Stage.Seat> all, double watchR, double fov, double aspect) {
        double tall = star.size().tall(), back = him.enemy() ? 1 : -1, watch = watchR >= him.r() ? 1 : -1;
        double[] at = {star.f(), star.r(), 0.55 * tall}, shoulders = {him.f(), him.r(), 0.8 * him.size().tall()};
        View best = null;
        double least = Double.MAX_VALUE;
        for (double b = 2.0; b <= 7.01; b += 0.5) {
            for (double side = 0.6; side <= 3.41; side += 0.4) {
                for (double up = 1.9; up <= 3.41; up += 0.5) {
                    View v = new View(new double[]{him.f() + back * b, him.r() + watch * side, up}, at);
                    if (!free(v.eye, all) || !sees(v, star, all, fov, aspect)) continue;
                    double off = Math.abs(aside(v, him.f(), him.r()));
                    if (off > INSIDE * across(fov, aspect) || above(v, shoulders) < -INSIDE * Math.toRadians(fov) / 2) continue;      // he is not in the picture
                    double cost = Math.abs(Math.toDegrees(off) - 19) / 4 + Math.abs(b - 3) + 1.5 * Math.abs(up - 2.4);
                    if (cost < least) {
                        least = cost;
                        best = v;
                    }
                }
            }
        }
        return best;
    }

    /**
     * The band as one picture: the eye before them, ahead and to the side the fight is watched from, so many blocks from their middle; of a few places round there the one
     * from which most of them is seen, and most of what stands between them (their standard, as wide as a cloth). A band that takes more room than four people (a bear, a wolf)
     * is seen from farther off, until all of it is in the picture. What a fight leaves standing beside them is no hindrance.
     */
    public static View band(Moments.Shot s, List<Stage.Seat> band, double watchR, double fov, double aspect) {
        View last = null;
        for (double away : AWAY) {
            View v = band(s, away, band, watchR, fov, aspect);
            if (v != null && whole(v, band, fov, aspect)) return v;
            if (v != null) last = v;
        }
        return last;
    }

    /** How much room is left between two who stand side by side for a picture, and how much nearer to the eye an outer one stands (times how far out they are, twice), blocks. */
    private static final double APART = 0.46, BOWS = 0.09;

    /**
     * Where each of a band stands for a picture of all of them (Dec 24: in their seats of the fight the two in front hid the two behind, in every won scene he saw): side by
     * side in one open arc before the eye of this shot, the outer ones a little nearer to it, so that every face is seen. They keep their order from left to right, but the
     * player's own hero stands in the middle (of four in one of the two middle places). A long body, a wolf's, is set back by its nose. By seat: f, r.
     */
    public static List<double[]> arc(Moments.Shot s, List<Stage.Seat> band, int hero, double watchR) {
        int n = band.size();
        List<double[]> out = new java.util.ArrayList<>();
        if (n == 0) return out;
        double f = 0, r = 0;
        for (Stage.Seat b : band) {
            f += b.f() / n;
            r += b.r() / n;
        }
        double df = s.ahead(), dr = (watchR >= r ? 1 : -1) * s.side(), d = Math.max(1e-6, Math.hypot(df, dr));
        df /= d;
        dr /= d;                                                    // toward the eye; the picture's right is (dr, -df)
        double mf = f, mr = r, rf = dr, rr = -df;
        List<Integer> order = new java.util.ArrayList<>();
        for (int i = 0; i < n; i++) order.add(i);
        order.sort(java.util.Comparator.comparingDouble(i -> (band.get(i).f() - mf) * rf + (band.get(i).r() - mr) * rr));
        int at = order.indexOf(hero);
        if (n > 2 && at >= 0) {
            order.remove(at);
            order.add(n == 4 ? (at <= 1 ? 1 : 2) : n / 2, hero);
        }
        double[] x = new double[n];
        for (int k = 1; k < n; k++) x[k] = x[k - 1] + wide(band.get(order.get(k - 1))) + APART + wide(band.get(order.get(k)));
        double half = x[n - 1] / 2;
        for (int i = 0; i < n; i++) out.add(null);
        for (int k = 0; k < n; k++) {
            double side = x[k] - half, near = BOWS * side * side - Math.max(0, band.get(order.get(k)).size().nose() - 0.6);
            out.set(order.get(k), new double[]{f + df * near + dr * side, r + dr * near - df * side});
        }
        return out;
    }

    /** Half the room one takes who looks at the eye. */
    private static double wide(Stage.Seat s) {
        return Math.max(0.39, s.size().halfWide());
    }

    /** How much farther than it says a picture of the band is taken from, until all of them are in it; and how far the eye may creep in from there. */
    private static final double[] AWAY = {1, 1.15, 1.32, 1.52, 1.75};
    private static final double CREEPS = 0.1;

    /** Whether all of the band is in the picture from side to side, and their feet, also when the eye has crept in. */
    private static boolean whole(View v, List<Stage.Seat> band, double fov, double aspect) {
        double[] e = new double[3];
        for (int i = 0; i < 3; i++) e[i] = v.eye[i] + (v.at[i] - v.eye[i]) * CREEPS;
        View near = new View(e, v.at);
        for (Stage.Seat b : band) {
            if (Math.abs(aside(near, b.f(), b.r())) > INSIDE * across(fov, aspect)) return false;
            if (above(near, new double[]{b.f(), b.r(), 0}) < -INSIDE * Math.toRadians(fov) / 2) return false;
        }
        return true;
    }

    private static View band(Moments.Shot s, double away, List<Stage.Seat> band, double watchR, double fov, double aspect) {
        double f = 0, r = 0;
        for (Stage.Seat b : band) {
            f += b.f() / band.size();
            r += b.r() / band.size();
        }
        double watch = watchR >= r ? 1 : -1, most = -1;
        View best = null;
        for (double k : new double[]{1, 0.7, 1.3, 0.4, 0.1, 1.6, -0.3, -0.7, -1}) {
            View v = new View(new double[]{f + away * s.ahead(), r + away * watch * k * s.side(), Math.max(LOWEST, s.up())}, new double[]{f, r, s.look()});
            if (!free(v.eye, band)) continue;
            double sees = 0;
            for (Stage.Seat b : band) sees += shown(v, b, band, fov, aspect) / band.size();
            int open = 0, of = 0;
            double ax = f - v.eye[0], ay = r - v.eye[1], d = Math.max(1e-6, Math.hypot(ax, ay));
            for (int i = -2; i <= 2; i++) for (int j = 0; j < 4; j++) {
                double[] p = {f - ay / d * 0.2 * i, r + ax / d * 0.2 * i, 1.4 + 0.35 * j};
                boolean hidden = false;
                for (Stage.Seat o : band) hidden |= crosses(v.eye, p, o);
                of++;
                if (!hidden) open++;
            }
            double worth = sees + 0.9 * open / of - 0.02 * Math.abs(k - 1);
            if (worth > most + 1e-9) {
                most = worth;
                best = v;
            }
        }
        return best;
    }

    /** Whether the one a shot is about is seen from its eye: head, chest and belly in the picture with nobody before them. */
    public static boolean sees(View v, Stage.Seat star, List<Stage.Seat> all, double fov, double aspect) {
        for (double share : new double[]{0.97, 0.6, 0.45}) {
            double[] p = {star.f(), star.r(), share * star.size().tall()};
            if (Math.abs(aside(v, p[0], p[1])) > INSIDE * across(fov, aspect) || Math.abs(above(v, p)) > INSIDE * Math.toRadians(fov) / 2) return false;
            for (Stage.Seat o : all) if (o != star && crosses(v.eye, p, o)) return false;
        }
        return true;
    }

    /** How much of a body a picture shows, 0 to 1: of a grid of points over its upright middle, those in the picture with nobody before them. */
    public static double shown(View v, Stage.Seat star, List<Stage.Seat> all, double fov, double aspect) {
        double ax = star.f() - v.eye[0], ay = star.r() - v.eye[1], d = Math.max(1e-6, Math.hypot(ax, ay));
        int in = 0, points = 0;
        for (int i = -4; i <= 4; i++) {
            double w = 0.9 * star.size().body().halfWide() * i / 4;
            for (int k = 0; k <= 12; k++) {
                double[] p = {star.f() - ay / d * w, star.r() + ax / d * w, (0.04 + 0.92 * k / 12) * star.size().tall()};
                points++;
                if (Math.abs(aside(v, p[0], p[1])) > across(fov, aspect) || Math.abs(above(v, p)) > Math.toRadians(fov) / 2) continue;
                boolean hidden = false;
                for (Stage.Seat o : all) hidden |= o != star && crosses(v.eye, p, o);
                if (!hidden) in++;
            }
        }
        return in / (double) points;
    }

    /** Whether an eye keeps its room from every body. */
    static boolean free(double[] eye, List<Stage.Seat> all) {
        for (Stage.Seat o : all) {
            if (eye[2] > o.size().tall() + 0.3) continue;
            double df = Math.max(0, Math.max(o.f0() - eye[0], eye[0] - o.f1())), dr = Math.max(0, Math.max(o.r0() - eye[1], eye[1] - o.r1()));
            if (Math.hypot(df, dr) < ROOM) return false;
        }
        return true;
    }

    /** Half the picture's angle across. */
    private static double across(double fov, double aspect) {
        return Math.atan(Math.tan(Math.toRadians(fov) / 2) * aspect);
    }

    /** How far to a side of the way the eye looks a place lies, as an angle; more than a quarter turn is behind it. */
    private static double aside(View v, double f, double r) {
        double ax = v.at[0] - v.eye[0], ay = v.at[1] - v.eye[1], bx = f - v.eye[0], by = r - v.eye[1];
        return Math.atan2(ax * by - ay * bx, ax * bx + ay * by);
    }

    /** How far above or under the way the eye looks a point lies, as an angle. */
    private static double above(View v, double[] p) {
        return Math.atan2(p[2] - v.eye[2], Math.hypot(p[0] - v.eye[0], p[1] - v.eye[1]))
                - Math.atan2(v.at[2] - v.eye[2], Math.hypot(v.at[0] - v.eye[0], v.at[1] - v.eye[1]));
    }

    /** Whether the line between two points goes through a body: through the box of its trunk (what stands out from it, a tentacle or a claw, hides nobody). */
    static boolean crosses(double[] a, double[] b, Stage.Seat s) {
        Stage.Seat t = s.body();
        return crosses(a, b, new double[]{t.f0(), t.r0(), 0}, new double[]{t.f1(), t.r1(), t.size().tall()});
    }

    /** ... or through any box, given by two of its corners. */
    public static boolean crosses(double[] a, double[] b, double[] low, double[] high) {
        double t0 = 0, t1 = 1;
        for (int i = 0; i < 3; i++) {
            double d = b[i] - a[i];
            if (Math.abs(d) < 1e-9) {
                if (a[i] < low[i] || a[i] > high[i]) return false;
                continue;
            }
            double x = (low[i] - a[i]) / d, y = (high[i] - a[i]) / d;
            t0 = Math.max(t0, Math.min(x, y));
            t1 = Math.min(t1, Math.max(x, y));
            if (t0 > t1) return false;
        }
        return true;
    }
}
