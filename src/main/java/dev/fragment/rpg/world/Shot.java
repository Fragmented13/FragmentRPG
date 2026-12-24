package dev.fragment.rpg.world;

import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * The picture of a question: where the camera stands while the journey asks him something, and which way it looks. A ring of eyes
 * is tried round what is asked about, near and far, low and high, and the best is taken: it is seen whole beside the question's
 * tablet with nothing before it, nothing solid stands at the lens and no wall over the picture, nobody's head is near the lens,
 * and his own body is out of it. Where no eye is good the best of the bad ones is taken, and what is wrong with it is said.
 *
 * <p>Plain: the land is asked cell by cell ({@link Land}), what the picture is of comes from {@link Motif}, and the camera is
 * OnFoot's. ShotTest looks through what is chosen, ShotOnPaperTest at every kind of stop in every land.
 */
final class Shot {
    private Shot() { }

    // ================================================================================= what it is asked with

    /** The land, cell by cell. */
    interface Land {
        /** Nothing. What is seen past, but not from within it: grass, a rope. What hides what is behind it: also water, and what nobody has loaded. */
        int CLEAR = 0, THIN = 1, SOLID = 2;

        int fill(int x, int y, int z);

        /** How high what fills it stands up in it, 0 to 1. */
        default double high(int x, int y, int z) {
            return 1;
        }

        /** A cell by its block's id and bits (Blocks): leaves hide as a wall does. */
        static int fill(int id, int kind, boolean wet) {
            if (id < 0 || wet) return SOLID;
            if (id == 0) return CLEAR;
            return (kind & Blocks.BODY) != 0 || (kind & Blocks.CROWN) != 0 && (kind & Blocks.LOW) == 0 ? SOLID : THIN;
        }
    }

    /** An upright box in the world: a body, a thing, all of a group. */
    record Box(double x0, double y0, double z0, double x1, double y1, double z1) {
        static Box body(Vector3d feet, double half, double tall) {
            return new Box(feet.x - half, feet.y, feet.z - half, feet.x + half, feet.y + tall, feet.z + half);
        }

        Box with(Box o) {
            return o == null ? this : new Box(Math.min(x0, o.x0), Math.min(y0, o.y0), Math.min(z0, o.z0), Math.max(x1, o.x1), Math.max(y1, o.y1), Math.max(z1, o.z1));
        }

        /** As much wider on every side. */
        Box wider(double by) {
            return new Box(x0 - by, y0, z0 - by, x1 + by, y1, z1 + by);
        }

        double tall() {
            return y1 - y0;
        }

        /** Half its width, over the corners. */
        double half() {
            return Math.max(x1 - x0, z1 - z0) / 2;
        }

        double[] mid() {
            return new double[]{(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2};
        }

        /** Where a body's head is. */
        double[] head() {
            return new double[]{(x0 + x1) / 2, y0 + 0.88 * tall(), (z0 + z1) / 2};
        }

        double[] corner(int i) {
            return new double[]{(i & 1) == 0 ? x0 : x1, (i & 2) == 0 ? y0 : y1, (i & 4) == 0 ? z0 : z1};
        }

        /** How far a point is from it, 0 inside. */
        double off(double[] p) {
            double x = Math.max(0, Math.max(x0 - p[0], p[0] - x1)), y = Math.max(0, Math.max(y0 - p[1], p[1] - y1)), z = Math.max(0, Math.max(z0 - p[2], p[2] - z1));
            return Math.sqrt(x * x + y * y + z * z);
        }

        boolean holdsCell(int x, int y, int z) {
            return x + 0.5 >= x0 && x + 0.5 <= x1 && y + 0.5 >= y0 - 0.5 && y + 0.5 <= y1 + 0.5 && z + 0.5 >= z0 && z + 0.5 <= z1;
        }

        /** Whether the line between two points goes through it. */
        boolean crosses(double[] a, double[] b) {
            double in = 0, out = 1;
            double[] lo = {x0, y0, z0}, hi = {x1, y1, z1};
            for (int i = 0; i < 3; i++) {
                double v = b[i] - a[i];
                if (Math.abs(v) < 1e-9) {
                    if (a[i] < lo[i] || a[i] > hi[i]) return false;
                    continue;
                }
                double p = (lo[i] - a[i]) / v, q = (hi[i] - a[i]) / v;
                in = Math.max(in, Math.min(p, q));
                out = Math.min(out, Math.max(p, q));
            }
            return in <= out;
        }
    }

    /** Somebody or something that belongs into a picture, and how much worse it is without them. */
    record Part(Box box, double worth) { }

    /**
     * What a picture is of. main: what is asked about; own: what may stand round it and is a part of it (a cage, a stool), never in
     * its way; also: who and what belongs to it, as much of it as can be seen; near: everybody else who stands there or comes by;
     * him: his own body, or null where he belongs into the picture; face: which way what is asked about looks, as the game counts a
     * yaw, or NaN where it has no front; from: where he looks at it from; out: a place to look out from, not a thing: main is then only
     * where the picture's middle lies.
     */
    record Scene(String what, Box main, Box own, List<Part> also, List<Box> near, Box him, double face, double[] from, boolean out) {
        /** The same, looking somewhere else. */
        Scene toward(Box there) {
            return new Scene(what, there, there, also, near, him, face, from, out);
        }
    }

    /**
     * The picture: its lens, the degrees from top to bottom; how wide it is for its height; and what of it is free, in halves of its
     * height from its middle, right and up above 0. best: where in it what is asked about stands best, from left to right.
     */
    record Frame(double fov, double aspect, double left, double right, double low, double high, double best) {
        /** Beside a tablet whose left edge is so far from the left, on the interface's screen of 1920 by 1080. */
        static Frame beside(double fov, double tablet) {
            return new Frame(fov, 16 / 9.0, -1.55, (tablet - 960) / 540 - 0.03, -0.94, 0.94, -0.3);
        }

        /** All of it free. */
        static Frame open(double fov) {
            return new Frame(fov, 16 / 9.0, -1.55, 1.55, -0.94, 0.94, 0);
        }

        /** Beside a row of large cards whose right edge is so far from the left on that screen: whoever they are for stands in the strip that is left there. */
        static Frame aside(double fov, double cards) {
            return new Frame(fov, 16 / 9.0, (cards - 960) / 540 + 0.01, 1.775, -0.94, 0.94, ((cards - 960) / 540 + 16 / 9.0) / 2);
        }
    }

    /** What was chosen. from: where the camera's last half step begins; wrong: what is wrong with it in words, empty for a good one; seen: how many of what belongs to it are seen; of: the scene as it is seen. */
    record View(Vector3d eye, Vector3d at, Vector3d from, double cost, List<String> wrong, int seen, Scene of) {
        boolean good() {
            return wrong.isEmpty();
        }
    }

    // ================================================================================= the numbers

    /** Nothing solid is so near the lens; and nobody's head so near it. */
    static final double ROOM = 1.5, HEAD = 2.5;
    /** No more of the picture than this is a wall before what is asked about. */
    static final double WALL = 0.1;
    /** What stands up no higher than this over the floor is no wall: a crate, a counter. */
    static final double TABLE = 1.1;
    /** Left of this his own body stands at the picture's edge. */
    static final double EDGE = -1.1;
    /** The last half step the camera glides, blocks. */
    static final double STEP = 0.7;

    /** How far off the eyes are tried, as shares of the distance at which it is as large as it should be; how high over its floor; how many round it. */
    private static final double[] FAR = {1, 0.85, 1.2, 1.45, 1.8, 2.25}, UP = {1.65, 2.05, 2.6, 3.3, 4.2, 5.2};
    /** In a narrow place: nearer, and lower. */
    private static final double[] TIGHT = {1.4, 1.8, 2.2, 2.6}, LOW = {1.2, 1.65, 2.05, 2.6};
    private static final int ROUND = 36;
    /** The wide net: fewer of each, and every second eye round it. */
    private static final double[] WIDE = {1, 1.35, 1.9}, STEPS = {1.65, 2.3, 3.3, 4.6};

    /** What can be wrong with a picture, and the words for it. */
    private static final int LENS = 1, SOMEBODY = 2, MIDDLE = 4, TOP = 8, SIDE = 16, CUT = 32, HIM = 64, WALLED = 128;
    private static final String[] WORDS = {"something solid at the lens", "a head at the lens", "its middle is hidden", "its head is hidden", "a side of it is hidden", "it is not whole beside the tablet",
            "his own body stands in it", "a wall over the picture"};

    // ================================================================================= choosing

    /** One eye as it is weighed. */
    private static final class Try {
        final Scene of;
        final double[] eye;
        double[] way;
        double cost;
        int wrong, seen;

        Try(Scene of, double[] eye) {
            this.of = of;
            this.eye = eye;
        }

        /** Something that must not be: worth more than everything that is only better or worse. */
        void bad(int what, double much) {
            wrong |= what;
            cost += 12 + 12 * much;
        }
    }

    /** The best picture of a scene. */
    static View best(Land land, Scene s, Frame f) {
        Near n = new Near(land, s.main);
        Try best = s.out ? out(n, s, f) : one(n, s, f);
        return view(n, best != null ? best : weigh(n, s, f, s.from.clone(), 0, Double.MAX_VALUE, true));
    }

    private static Try one(Near n, Scene s, Frame f) {
        double t = Math.tan(Math.toRadians(f.fov) / 2);
        // as large as it should be: two thirds of the height for somebody, no nearer than three blocks to a small thing
        double ideal = Math.max(3.0, Math.max(s.main.tall() / 2 / (0.66 * t), s.main.half() * 1.15 / (0.72 * (f.right - f.left) / 2 * t)));
        if (group(s)) ideal = Math.max(ideal, 5.2);
        // a wide net first, then closer round the best it caught; every eye there is only where the net caught nothing good
        Try found = pick(n, s, f, ring(s, WIDE, ideal, STEPS, ROUND / 2), null);
        if (found != null && found.wrong == 0) return pick(n, s, f, round(s, found.eye), found);
        found = pick(n, s, f, ring(s, FAR, ideal, UP, ROUND), found);
        return found == null || found.wrong != 0 ? pick(n, s, f, ring(s, TIGHT, 1, LOW, ROUND), found) : found;
    }

    /** A place to look out from: an eye over him or beside him, and any way to look that is open and has the land in it; the way that place looks, if that is as good. */
    private static Try out(Near n, Scene s, Frame f) {
        Try best = out(n, s, f, new double[]{0, 1.6, 3.2}, new double[]{1.65, 2.6, 4.2}, null);
        return best != null && best.wrong == 0 ? best : out(n, s, f, new double[]{2.4, 4.4}, new double[]{2.05, 3.4, 5.4}, best);
    }

    private static Try out(Near n, Scene s, Frame f, double[] off, double[] up, Try best) {
        double[] m = s.main.mid();
        double way = Math.atan2(m[0] - s.from[0], s.from[2] - m[2]);
        for (double h : up) for (double r : off) for (int a = 0; a < (r == 0 ? 1 : 8); a++) {
            double w = way + a * Math.PI / 4;
            double[] eye = {s.from[0] + r * Math.sin(w), s.main.y0 + h, s.from[2] - r * Math.cos(w)};
            if (room(n, eye, ROOM) < 0.3) continue;
            for (int d = 0; d < 12; d++) for (double drop : new double[]{0.9, 2.3}) {
                int side = (d + 1) / 2 * (d % 2 == 0 ? 1 : -1);
                double c = way + side * Math.PI / 6, most = best == null ? Double.MAX_VALUE : best.cost, least = 0.45 * Math.abs(side) + 0.15 * Math.abs(h - 2.3);
                if (least >= most) continue;
                Vector3d there = new Vector3d(eye[0] + OUT * Math.sin(c), eye[1] - drop - 0.95, eye[2] - OUT * Math.cos(c));
                Try t = weigh(n, s.toward(Box.body(there, 0.5, 1.9)), f, eye, least, most, false);
                if (t == null) continue;
                double[] far = far(n, f, t.eye, t.way);
                t.cost += 3.5 * far[0] + 2.5 * Math.max(0, far[1] - 0.45);
                if (t.cost >= most) continue;
                double wall = walls(n, t.of, f, t.eye, t.way, 32, 18);
                if (wall > WALL - 0.005) t.bad(WALLED, 3 * (wall - WALL + 0.005));
                if (t.cost < most) best = t;
            }
        }
        return best;
    }

    /** How far before an eye that looks out the middle of its picture is taken to be. */
    private static final double OUT = 4.5;

    /** Whether as many as can be seen of those who belong to it matter as much as what it is about: the fire at night. */
    private static boolean group(Scene s) {
        for (Part p : s.also) if (p.worth >= 2) return true;
        return false;
    }

    private static List<double[]> ring(Scene s, double[] far, double by, double[] up, int round) {
        List<double[]> out = new ArrayList<>();
        double[] m = s.main.mid();
        for (double k : far) for (double h : up) for (int a = 0; a < round; a++) {
            double r = Math.max(k * by, by == 1 ? 0 : s.main.half() + 1.6), w = 2 * Math.PI * a / round;
            out.add(new double[]{m[0] + r * Math.sin(w), s.main.y0 + h, m[2] - r * Math.cos(w)});
        }
        return out;
    }

    /** Eyes close round one: half a step to either side, nearer and farther, lower and higher. */
    private static List<double[]> round(Scene s, double[] eye) {
        List<double[]> out = new ArrayList<>();
        double[] m = s.main.mid();
        double w = Math.atan2(eye[0] - m[0], m[2] - eye[2]), r = Math.hypot(eye[0] - m[0], eye[2] - m[2]);
        for (int a = -1; a <= 1; a++) for (double k : new double[]{0.88, 1, 1.12}) for (double h : new double[]{-0.4, 0, 0.45}) {
            if (a == 0 && k == 1 && h == 0) continue;
            out.add(new double[]{m[0] + r * k * Math.sin(w + a * 2 * Math.PI / ROUND), eye[1] + h, m[2] - r * k * Math.cos(w + a * 2 * Math.PI / ROUND)});
        }
        return out;
    }

    /** The best of some eyes, or of them and the one there is already. They are weighed in the order of what each costs at the least, and no further than one can still be better. */
    private static Try pick(Near n, Scene s, Frame f, List<double[]> eyes, Try best) {
        double[] least = new double[eyes.size()];
        Integer[] order = new Integer[least.length];
        for (int i = 0; i < least.length; i++) {
            least[i] = stands(s, eyes.get(i));
            order[i] = i;
        }
        java.util.Arrays.sort(order, Comparator.comparingDouble(i -> least[i]));
        for (int i : order) {
            double most = best == null ? Double.MAX_VALUE : best.cost;
            if (least[i] >= most) break;
            Try t = weigh(n, s, f, eyes.get(i), least[i], most, false);
            if (t == null) continue;
            // the walls are looked for last, first with few rays: it is the most work
            if (t.cost + 14 * (walls(n, s, f, t.eye, t.way, 12, 7) - 0.03) >= most) continue;
            double w = walls(n, s, f, t.eye, t.way, 32, 18);
            t.cost += 14 * w;
            if (w > WALL - 0.005) t.bad(WALLED, 3 * (w - WALL + 0.005));
            if (t.cost < most) best = t;
        }
        return best;
    }

    /** What an eye costs by where it stands alone: from its front and a little aside, not far round from the way he looks at it himself, and as high as looks well. */
    private static double stands(Scene s, double[] eye) {
        double[] m = s.main.mid();
        double dx = m[0] - eye[0], dz = m[2] - eye[2], cost = 0;
        if (!Double.isNaN(s.face)) {
            double a = Math.toDegrees(Math.abs(turn(s.face, Math.atan2(dx, dz))));        // (a yaw looks along (-sin, -cos))
            cost += a < 12 ? 0.35 : a <= 48 ? 0 : (a - 48) / 26 + (a > 100 ? 1.5 : 0);
        }
        double bx = m[0] - s.from[0], bz = m[2] - s.from[2];
        if (Math.hypot(bx, bz) > 0.8) cost += 0.7 * Math.abs(turn(Math.atan2(bx, bz), Math.atan2(dx, dz))) / (Math.PI / 2);
        cost += 0.04 * Math.max(0, Math.toDegrees(Math.atan2(eye[1] - m[1], Math.hypot(dx, dz))) - 22);            // (nobody likes to look at the top of a thing)
        return cost + 0.35 * Math.abs(eye[1] - s.main.y0 - (s.also.isEmpty() ? 2.05 : 2.5));
    }

    /** Where an eye stands, in words for the log: how far off, how high over its floor, how far round from the way he looked at it. */
    static String words(Scene s, View v) {
        double[] m = s.main.mid(), e = {v.eye.x, v.eye.y, v.eye.z};
        double round = Math.toDegrees(turn(Math.atan2(m[0] - s.from[0], m[2] - s.from[2]), Math.atan2(m[0] - e[0], m[2] - e[2])));
        return String.format(java.util.Locale.ROOT, "%.1f %.1f %.1f, %.1f off, %.1f up, %.0f round", e[0], e[1], e[2], Math.hypot(m[0] - e[0], m[2] - e[2]), e[1] - s.main.y0, round);
    }

    private static View view(Near n, Try t) {
        List<String> wrong = new ArrayList<>();
        for (int i = 0; i < WORDS.length; i++) if ((t.wrong & 1 << i) != 0) wrong.add(WORDS[i]);
        Vector3d eye = new Vector3d(t.eye[0], t.eye[1], t.eye[2]), way = new Vector3d(t.way[0], t.way[1], t.way[2]);
        double back = Math.max(0, Math.min(STEP, room(n, t.eye, ROOM) - 0.7));
        return new View(eye, new Vector3d(way).mul(4).add(eye), new Vector3d(way).mul(-back).add(eye), t.cost, List.copyOf(wrong), t.seen, t.of);
    }

    // ================================================================================= one eye

    /** One eye: what it costs, the best way it can look; null if it stands in a wall, or cannot cost less than most. */
    private static Try weigh(Near n, Scene s, Frame f, double[] eye, double least, double most, boolean any) {
        double room = room(n, eye, ROOM);
        if (room < 0.3 && !any) return null;
        Try t = new Try(s, eye);
        t.cost = least;
        if (room < ROOM - 1e-6) t.bad(LENS, 2.2 * (ROOM - room));
        double head = Double.MAX_VALUE;
        for (Box b : s.near) head = Math.min(head, dist(eye, b.head()));
        for (Part p : s.also) if (p.worth >= 1) head = Math.min(head, dist(eye, p.box.head()));
        if (s.him != null) head = Math.min(head, dist(eye, s.him.head()));
        if (head < HEAD) t.bad(SOMEBODY, 1.6 * (HEAD - head));
        if (t.cost >= most) return null;

        // the four lines to it: its middle, its head, both its sides as they are seen from here
        double[] m = s.main.mid(), h = s.main.head();
        double dx = m[0] - eye[0], dz = m[2] - eye[2], far = Math.max(1e-6, Math.hypot(dx, dz)), side = 0.85 * Math.min(s.main.half(), across(s.main, dx / far, dz / far));
        int[] thin = {0};
        if (!free(n, s, eye, m, null, thin)) t.bad(MIDDLE, 2.2);
        if (!free(n, s, eye, h, null, thin)) t.bad(TOP, 1.8);
        for (int k = -1; k <= 1; k += 2) if (!free(n, s, eye, new double[]{m[0] - dz / far * side * k, m[1], m[2] + dx / far * side * k}, null, thin)) t.bad(SIDE, 0.6);
        t.cost += Math.min(1.8, 0.3 * thin[0]);
        for (int y = 0; y <= 1; y++) if (n.fill((int) Math.floor(eye[0]), (int) Math.floor(eye[1]) - y, (int) Math.floor(eye[2])) == Land.THIN) t.cost += y == 0 ? 6 : 0.8;

        if (t.cost >= most) return null;

        // which way it looks: what is asked about where it stands best, a little to either side, or with all that belongs to it
        Try best = null;
        List<Box> all = new ArrayList<>(List.of(s.main));
        for (Part p : s.also) if (p.worth >= 1) all.add(p.box);
        for (int k = 0; k <= ASIDE.length; k++) {
            boolean whole = k == ASIDE.length;
            if (whole && all.size() == 1) break;
            double more = whole ? 0 : 0.7 * Math.abs(ASIDE[k]), less = best == null ? most : Math.min(most, best.cost);
            if (t.cost + more >= less) continue;
            double[] way = aim(f, eye, whole ? all : List.of(s.main), whole ? (f.left + f.right) / 2 : f.best + ASIDE[k]);
            if (way == null) continue;
            Try q = new Try(s, eye);
            q.way = way;
            q.cost = t.cost + more;
            q.wrong = t.wrong;
            double others = seen(n, s, f, q, less);
            if (q.cost < less) best = q;
            if (k == 0 && others < 0.35) k = ASIDE.length - 1;        // nobody it would have to be turned away from
        }
        if (best == null && any) {
            t.way = new double[]{dx / far, 0, dz / far};
            return t;
        }
        return best;
    }

    /** How far to either side of its best place in the picture it may stand, to keep somebody out of it. */
    private static final double[] ASIDE = {0, -0.15, 0.15, -0.35, 0.3, -0.6};

    /** What of the scene stands where in the picture an eye has this way. Gives what the others in it cost, and what is cut: turned a little it might cost less. */
    private static double seen(Near n, Scene s, Frame f, Try t, double most) {
        double[][] b = basis(t.way);
        double[] r = span(f, t.eye, b, s.main);
        if (r == null) {
            t.bad(CUT, 3);
            return 9;
        }
        double over = Math.max(Math.max(f.left - r[0], r[1] - f.right), Math.max(f.low - r[2], r[3] - f.high));
        if (over > 1e-6) t.bad(CUT, 1.5 * Math.min(2, over));
        double before = t.cost;
        if (over > 1e-6) before = 0;
        // as large as it should be: somebody two thirds of the height, a small thing half of it, all within what is free
        double share = Math.max((r[3] - r[2]) / 2 / (s.main.tall() > 1.5 ? 0.66 : 0.45), (r[1] - r[0]) / (0.72 * (f.right - f.left)));
        double size = 2.6 * Math.abs(Math.log(Math.max(0.05, share)));
        t.cost += size;
        if (group(s)) t.cost += 1.6 * Math.max(0, Math.abs((r[0] + r[1]) / 2 - (f.left + f.right) / 2) - 0.2);                 // a fire has everyone round it
        if (r[0] < -0.95 && r[2] < -0.43) t.cost += 0.8 * Math.min(1, (-0.95 - r[0]) + (-0.43 - r[2]));                  // behind the band's plates
        double[] h = s.him == null ? null : span(f, t.eye, b, s.him);
        if (h != null && h[1] > -f.aspect && h[0] < f.aspect && h[3] > -1 && h[2] < 1) {
            double shows = Math.min(f.right, h[1]) - Math.max(EDGE, h[0]);          // how much of him stands in what is free
            if (aside(f, h, r)) t.cost += 0.5 + 2.5 * Math.max(0, shows);
            else t.bad(HIM, 0.5 + 0.5 * Math.min(1, shows));
        }
        double depth = dist(t.eye, s.main.mid());
        for (Box o : s.near) {
            double[] q = span(f, t.eye, b, o);
            if (q == null || q[1] < -f.aspect || q[0] > f.right || q[3] < -1 || q[2] > 1) continue;
            t.cost += dist(t.eye, o.mid()) < depth - 0.5 ? 1.2 : 0.15;
        }
        if (t.cost >= most) return t.cost - before - size;
        for (Part p : s.also) {
            double[] q = span(f, t.eye, b, p.box);
            boolean in = q != null && (q[0] + q[1]) / 2 > f.left && (q[0] + q[1]) / 2 < f.right && q[3] < f.high + 0.1 && (q[2] + q[3]) / 2 > f.low;
            if (in && free(n, s, t.eye, p.box.head(), p.box, null) && (p.worth < 1 || free(n, s, t.eye, p.box.mid(), p.box, null))) {
                t.seen++;
                t.cost += 0.8 * p.worth * Math.min(1, Math.max(0, Math.max(q[1] - f.right, f.left - q[0])) / Math.max(0.05, q[1] - q[0]));      // cut by the tablet, or by the edge
            } else t.cost += p.worth;
        }
        return t.cost - before - size;
    }

    /** Whether his own body, covering this much of the picture from left to right, is at its edge: more than half of him behind the tablet or left of the picture's free part, and beside what is asked about. */
    static boolean aside(Frame f, double[] him, double[] main) {
        double mid = (him[0] + him[1]) / 2;
        if (f.left > 0) return him[1] <= f.left;                // (large cards stand over all the rest of the picture, and he behind them)
        return him[0] >= f.right || him[1] <= EDGE || mid > f.right + 0.03 && him[0] > main[1] || mid < EDGE - 0.1 && him[1] < Math.min(main[0], EDGE + 0.2);
    }

    /** How much of the picture is a wall before what is asked about: rays that meet something solid well before it, higher over its floor than a table. */
    static double walls(Land n, Scene s, Frame f, double[] eye, double[] way, int w, int h) {
        double[][] b = basis(way);
        double t = Math.tan(Math.toRadians(f.fov) / 2), far = 0.75 * dist(eye, s.main.mid());
        int hit = 0;
        for (int i = 0; i < w; i++) for (int k = 0; k < h; k++) {
            double u = f.aspect * (2 * (i + 0.5) / w - 1) * t, v = (1 - 2 * (k + 0.5) / h) * t, l = Math.sqrt(1 + u * u + v * v);
            double[] to = new double[3];
            for (int a = 0; a < 3; a++) to[a] = eye[a] + (b[0][a] + b[1][a] * u + b[2][a] * v) / l * far;
            int[] c = meets(n, eye, to, s.own, null);
            if (c != null && c[1] + n.high(c[0], c[1], c[2]) > s.main.y0 + TABLE) hit++;
        }
        return hit / (double) (w * h);
    }

    /** From a place to look out from: how much of the picture ends within ten blocks, and how much of it is sky. */
    private static double[] far(Land n, Frame f, double[] eye, double[] way) {
        double[][] b = basis(way);
        double t = Math.tan(Math.toRadians(f.fov) / 2), near = 0, sky = 0;
        for (int i = 0; i < 16; i++) for (int k = 0; k < 9; k++) {
            double u = f.aspect * (2 * (i + 0.5) / 16 - 1) * t, v = (1 - 2 * (k + 0.5) / 9) * t, l = Math.sqrt(1 + u * u + v * v);
            double[] to = new double[3];
            for (int a = 0; a < 3; a++) to[a] = eye[a] + (b[0][a] + b[1][a] * u + b[2][a] * v) / l * 30;
            int[] c = meets(n, eye, to, null, null);
            if (c == null) sky++;
            else if (Math.hypot(Math.hypot(c[0] + 0.5 - eye[0], c[1] + 0.5 - eye[1]), c[2] + 0.5 - eye[2]) < 10) near++;
        }
        return new double[]{near / 144, sky / 144};
    }

    // ================================================================================= lines and pictures

    /** Whether nothing stands between the eye and a point: nothing of the land but what belongs to it, and nobody but whose it is. */
    private static boolean free(Near n, Scene s, double[] eye, double[] to, Box whose, int[] thin) {
        for (Box o : s.near) if (o.crosses(eye, to)) return false;
        if (s.him != null && s.him.crosses(eye, to)) return false;
        for (Part p : s.also) if (p.worth >= 1 && p.box != whose && p.box.crosses(eye, to)) return false;
        return meets(n, eye, to, whose == null ? s.own : whose.wider(0.2), thin) == null;
    }

    /** The first solid cell of the land on a line, or null; not: cells that are never in the way; thin: counts what is seen past. */
    static int[] meets(Land n, double[] a, double[] b, Box not, int[] thin) {
        int[] c = new int[3], step = new int[3];
        double[] v = new double[3], next = new double[3], one = new double[3];
        for (int i = 0; i < 3; i++) {
            c[i] = (int) Math.floor(a[i]);
            v[i] = b[i] - a[i];
            step[i] = v[i] > 0 ? 1 : -1;
            one[i] = Math.abs(v[i]) < 1e-12 ? Double.POSITIVE_INFINITY : 1 / Math.abs(v[i]);
            next[i] = Math.abs(v[i]) < 1e-12 ? Double.POSITIVE_INFINITY : (v[i] > 0 ? c[i] + 1 - a[i] : a[i] - c[i]) * one[i];
        }
        double in = 0;
        for (int k = 0; k < 200; k++) {
            int i = next[0] < next[1] ? next[0] < next[2] ? 0 : 2 : next[1] < next[2] ? 1 : 2;
            double out = Math.min(1, next[i]);
            int fill = n.fill(c[0], c[1], c[2]);
            if (fill != Land.CLEAR && (not == null || !not.holdsCell(c[0], c[1], c[2]))) {
                if (Math.min(a[1] + v[1] * in, a[1] + v[1] * out) < c[1] + n.high(c[0], c[1], c[2])) {
                    if (fill == Land.SOLID) return c;
                    if (thin != null) thin[0]++;
                }
            }
            if (next[i] >= 1) return null;
            in = next[i];
            c[i] += step[i];
            next[i] += one[i];
        }
        return null;
    }

    /** How near something solid stands to a point, no more than most. */
    static double room(Land n, double[] p, double most) {
        double best = most * most;
        for (int y = (int) Math.floor(p[1] - most); y <= (int) Math.floor(p[1] + most); y++) for (int x = (int) Math.floor(p[0] - most); x <= (int) Math.floor(p[0] + most); x++)
            for (int z = (int) Math.floor(p[2] - most); z <= (int) Math.floor(p[2] + most); z++) {
                if (n.fill(x, y, z) != Land.SOLID) continue;
                double a = Math.max(0, Math.max(x - p[0], p[0] - x - 1)), b = Math.max(0, Math.max(y - p[1], p[1] - y - n.high(x, y, z))), c = Math.max(0, Math.max(z - p[2], p[2] - z - 1));
                best = Math.min(best, a * a + b * b + c * c);
            }
        return Math.sqrt(best);
    }

    /** The way an eye looks, one long, that has the middle of all these boxes at so far from the picture's middle, and half way up; null if one of them is not before it. */
    private static double[] aim(Frame f, double[] eye, List<Box> all, double at) {
        double t = Math.tan(Math.toRadians(f.fov) / 2);
        double[] m = {0, 0, 0};
        for (Box b : all) for (int i = 0; i < 3; i++) m[i] += b.mid()[i] / all.size();
        double u = at, v = 0;
        double[] way = null;
        for (int k = 0; k < 3; k++) {
            way = toward(new double[]{m[0] - eye[0], m[1] - eye[1], m[2] - eye[2]}, u * t, v * t);
            double[][] b = basis(way);
            double[] r = {9, -9, 9, -9};
            for (Box x : all) {
                double[] q = span(f, eye, b, x);
                if (q == null) return null;
                r = new double[]{Math.min(r[0], q[0]), Math.max(r[1], q[1]), Math.min(r[2], q[2]), Math.max(r[3], q[3])};
            }
            u += at - (r[0] + r[1]) / 2;
            v += (f.low + f.high) / 2 - (r[2] + r[3]) / 2;
        }
        return way;
    }

    /** The way to look, one long, that has a direction so far right and up in the picture, for a depth of one. */
    private static double[] toward(double[] d, double right, double up) {
        double l = Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]), k = Math.sqrt(1 + right * right + up * up);
        double u = up / k, f = 1 / k, r = right / k, y = Math.max(-1, Math.min(1, d[1] / l / Math.hypot(u, f)));
        double pitch = Math.max(-1.3, Math.min(1.3, Math.asin(y) - Math.atan2(u, f))), on = f * Math.cos(pitch) - u * Math.sin(pitch);
        double w = Math.atan2(d[0], -d[2]) - Math.atan2(r, on);             // the compass: north 0, east a quarter turn
        return new double[]{Math.sin(w) * Math.cos(pitch), Math.sin(pitch), -Math.cos(w) * Math.cos(pitch)};
    }

    /** {ahead, right, up} of a picture that looks this way and is level. */
    static double[][] basis(double[] way) {
        double h = Math.max(1e-9, Math.hypot(way[0], way[2]));
        double[] r = {-way[2] / h, 0, way[0] / h};
        return new double[][]{way, r, {r[1] * way[2] - r[2] * way[1], r[2] * way[0] - r[0] * way[2], r[0] * way[1] - r[1] * way[0]}};
    }

    /** A point in the picture: {right, up} in halves of its height, and how deep it lies. */
    static double[] point(Frame f, double[] eye, double[][] b, double[] p) {
        double x = 0, y = 0, z = 0;
        for (int i = 0; i < 3; i++) {
            double d = p[i] - eye[i];
            z += d * b[0][i];
            x += d * b[1][i];
            y += d * b[2][i];
        }
        double t = Math.tan(Math.toRadians(f.fov) / 2) * Math.max(1e-9, z);
        return new double[]{x / t, y / t, z};
    }

    /** What a box covers of the picture: {left, right, low, high}; null if any of it is behind the eye or at it. */
    static double[] span(Frame f, double[] eye, double[][] b, Box o) {
        double[] r = {Double.MAX_VALUE, -Double.MAX_VALUE, Double.MAX_VALUE, -Double.MAX_VALUE};
        int behind = 0;
        for (int i = 0; i < 8; i++) {
            double[] p = point(f, eye, b, o.corner(i));
            if (p[2] < 0.15) {
                behind++;
                continue;
            }
            r[0] = Math.min(r[0], p[0]);
            r[1] = Math.max(r[1], p[0]);
            r[2] = Math.min(r[2], p[1]);
            r[3] = Math.max(r[3], p[1]);
        }
        return behind > 0 ? null : r;
    }

    /** Half of what a box is wide across a way of looking. */
    private static double across(Box b, double dx, double dz) {
        return ((b.x1 - b.x0) * Math.abs(dz) + (b.z1 - b.z0) * Math.abs(dx)) / 2;
    }

    /** From one angle to another the short way round. */
    static double turn(double from, double to) {
        return Math.atan2(Math.sin(to - from), Math.cos(to - from));
    }

    static double dist(double[] a, double[] b) {
        return Math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]));
    }

    // ================================================================================= the land, asked once a cell

    /** The land round a scene: every cell is read once, however many lines go through it. */
    private static final class Near implements Land {
        private static final int R = 34, DOWN = 14, H = 34;
        private final Land land;
        private final int x0, y0, z0;
        /** 0: not asked yet; else 1 + what fills it, and how high in sixteenths above that. */
        private final byte[] fill = new byte[(2 * R + 1) * (2 * R + 1) * H], high = new byte[fill.length];

        Near(Land land, Box main) {
            this.land = land;
            double[] m = main.mid();
            x0 = (int) Math.floor(m[0]) - R;
            y0 = (int) Math.floor(main.y0) - DOWN;
            z0 = (int) Math.floor(m[2]) - R;
        }

        private int at(int x, int y, int z) {
            int a = x - x0, b = y - y0, c = z - z0;
            return a < 0 || b < 0 || c < 0 || a > 2 * R || b >= H || c > 2 * R ? -1 : (b * (2 * R + 1) + c) * (2 * R + 1) + a;
        }

        @Override
        public int fill(int x, int y, int z) {
            int i = at(x, y, z);
            if (i < 0) return land.fill(x, y, z);
            if (fill[i] == 0) {
                int f = land.fill(x, y, z);
                fill[i] = (byte) (1 + f);
                high[i] = (byte) (f == CLEAR ? 0 : Math.round(16 * Math.max(0, Math.min(1, land.high(x, y, z)))));
            }
            return fill[i] - 1;
        }

        @Override
        public double high(int x, int y, int z) {
            int i = at(x, y, z);
            return i < 0 ? land.high(x, y, z) : high[i] / 16.0;
        }
    }
}
