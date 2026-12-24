package dev.fragment.rpg.foot;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Where those of the band stand who have something to show him, on the road. A fight, or a halt, leaves them at his elbow, and some may be far behind: they come round
 * before him, each to a place of its own in front of his eyes, so that he sees them all, and the mark over each, from where he stands and has a few steps to go to any.
 * Who stands well already, neither at his elbow nor far off, stays there. No Hytale in it: Learners sends them.
 */
public final class Fan {
    private Fan() { }

    /** Nearer than this is at his elbow, farther than that far off; so many steps before him they stand, and so wide an angle from one to the next, radians. */
    static final double CLOSE = 3.6, FAR = 9, STEPS = 4.8, APART = Math.toRadians(42);
    /** The least room between two of them. */
    static final double ROOM = 1.6;
    /** Where the first place will not do: a little aside of it, and nearer. */
    private static final double[] ASIDE = {0, 12, -12, 24, -24, 40, -40}, NEARER = {1, 0.84};

    /** Whether somebody can go to a place and stand there. */
    public interface Ground {
        boolean stands(double x, double z);
    }

    /**
     * He stands at (x, z) and looks along yaw, as the game counts it (0 looks north, a quarter turn more west). at: where each of them is, {x, z}. Where each of them waits
     * for him, in the same order; its own place for who stays, or can go nowhere better.
     */
    public static List<double[]> places(double x, double z, double yaw, List<double[]> at, Ground ground) {
        double fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = -fz, rz = fx;
        List<double[]> out = new ArrayList<>(at);
        List<Integer> go = new ArrayList<>();
        for (int i = 0; i < at.size(); i++) {
            double d = Math.hypot(at.get(i)[0] - x, at.get(i)[1] - z);
            if (d < CLOSE || d > FAR) go.add(i);
        }
        // from his left to his right as they stand now, so that nobody crosses another's way
        go.sort(Comparator.comparingDouble(i -> (at.get(i)[0] - x) * rx + (at.get(i)[1] - z) * rz));
        for (int k = 0; k < go.size(); k++) {
            double base = (k - (go.size() - 1) / 2.0) * APART;
            double[] best = null;
            for (double nearer : NEARER) for (double aside : ASIDE) {
                if (best != null) break;
                double a = base + Math.toRadians(aside), r = STEPS * nearer;
                double[] p = {x + (fx * Math.cos(a) + rx * Math.sin(a)) * r, z + (fz * Math.cos(a) + rz * Math.sin(a)) * r};
                if (ground.stands(p[0], p[1]) && room(out, go, k, p)) best = p;
            }
            if (best != null) out.set(go.get(k), best);
        }
        return out;
    }

    /** Whether a place is clear of everybody who stays, and of those who were sent before this one. */
    private static boolean room(List<double[]> all, List<Integer> go, int k, double[] p) {
        for (int i = 0; i < all.size(); i++) {
            int n = go.indexOf(i);
            if (n >= k) continue;                   // (on its way still)
            if (Math.hypot(all.get(i)[0] - p[0], all.get(i)[1] - p[1]) < ROOM) return false;
        }
        return true;
    }
}
