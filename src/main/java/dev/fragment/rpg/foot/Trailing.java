package dev.fragment.rpg.foot;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;

/**
 * Who follows walks where the leader walked: the leader's steps are kept as crumbs, and each follower has its place so far
 * back along them and a little to one side. A follower waits until its place is well away, catches up faster the farther
 * it lags, and stands once it is there; so the band strings out on the march and closes up at a halt.
 */
public final class Trailing {
    /** How far apart crumbs lie, and how many are kept. */
    static final double STEP = 0.5;
    static final int KEPT = 60;
    /** A follower sets out when its place is this far off, and stands when it is this near. */
    public static final double SET_OUT = 1.1;
    static final double THERE = 0.22;
    /** The fastest a follower runs, blocks a second (a sprinting player makes 7), and how quickly it gets there. */
    public static final double FAST = 8.2;
    static final double GAIN = 2.6, QUICKEN = 16;
    /** Slower than this a follower walks, faster it runs. */
    public static final double RUN = 3.6;

    /** A point of the way: x, y, z. */
    public record Point(double x, double y, double z) {
        double flat(Point o) {
            return Math.hypot(x - o.x, z - o.z);
        }
    }

    private final Deque<Point> crumbs = new ArrayDeque<>();

    /** The leader stands here now (feet on the ground). A leap farther than a step could be (a teleport) starts the trail anew. */
    public void lead(double x, double y, double z) {
        Point p = new Point(x, y, z), last = crumbs.peekFirst();
        if (last != null && last.flat(p) > 12) crumbs.clear();
        if (crumbs.isEmpty() || crumbs.peekFirst().flat(p) >= STEP) crumbs.addFirst(p);
        while (crumbs.size() > KEPT) crumbs.removeLast();
    }

    public void clear() {
        crumbs.clear();
    }

    public boolean empty() {
        return crumbs.isEmpty();
    }

    /**
     * The place so far back along the way, moved to its right by side (left below 0); the oldest crumb where the way is shorter. Null with no trail, and while he has not
     * taken a step: the only place there is then is where he stands himself (after the last boss all three walked into him, his game, Dec 24).
     */
    public Point place(double back, double side) {
        List<Point> all = new ArrayList<>(crumbs);
        if (all.size() < 2) return null;
        double left = back;
        for (int i = 0; i + 1 < all.size(); i++) {
            Point a = all.get(i), b = all.get(i + 1);
            double d = a.flat(b);
            if (d >= left) {
                double t = d < 1e-9 ? 0 : left / d;
                return beside(new Point(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t), a, b, side);
            }
            left -= d;
        }
        Point last = all.getLast();
        return beside(last, all.get(all.size() - 2), last, side);
    }

    /** With no way to follow: whoever is with him stays where they stand; who is farther off than FAR comes to him, each a step less near than the one before (nth). */
    public static Point close(Follower f, double hisX, double hisY, double hisZ, int nth) {
        double dx = f.x - hisX, dz = f.z - hisZ, d = Math.hypot(dx, dz), near = BESIDE + 1.1 * nth;
        if (d <= (f.walking ? near : FAR)) return new Point(f.x, f.y, f.z);
        return new Point(hisX + dx / d * near, hisY, hisZ + dz / d * near);
    }

    /** Farther off than this nobody is with him; and how near they come then. */
    static final double FAR = 6, BESIDE = 2.8;

    private static Point beside(Point p, Point a, Point b, double side) {
        double dx = a.x - b.x, dz = a.z - b.z, l = Math.hypot(dx, dz);
        return l < 1e-9 ? p : new Point(p.x - dz / l * side, p.y, p.z + dx / l * side);
    }

    /** One who follows: where it is, how fast it goes, whether it is on its way. */
    public static final class Follower {
        public double x, y, z, speed;
        public boolean walking;

        public Follower(double x, double y, double z) {
            this.x = x;
            this.y = y;
            this.z = z;
        }

        /** Goes toward a place for dt seconds. True while it moves. */
        public boolean toward(Point to, double dt) {
            if (to == null) return false;
            double dx = to.x - x, dz = to.z - z, d = Math.hypot(dx, dz);
            if (!walking && d > SET_OUT) walking = true;
            if (walking && d < THERE) walking = false;
            double want = walking ? Math.min(FAST, Math.max(1.2, d * GAIN)) : 0;
            speed += Math.max(-QUICKEN * 2 * dt, Math.min(QUICKEN * dt, want - speed));
            if (!walking) {
                speed = 0;
                return false;
            }
            double go = Math.min(d, speed * dt);
            if (d > 1e-9) {
                x += dx / d * go;
                z += dz / d * go;
            }
            return true;
        }
    }
}
