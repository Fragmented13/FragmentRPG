package dev.fragment.rpg.foot;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * The band side by side before an eye. At the last gate they stood as the walk had left them: one behind the other, two with their backs to the picture (his game, Dec 24). Here
 * each has a place of its own across what the eye sees, on the side it stood on, the outer ones half a step nearer, so that the row bends round whoever looks. No Hytale in it.
 */
public final class Row {
    private Row() { }

    /** So far from one to the next, and so much nearer the eye by the square of how far out one stands. */
    static final double APART = 1.35, BENDS = 0.12;
    /** Where a place cannot be stood on: the whole row a little nearer to the eye, or farther, or to a side. */
    private static final double[][] INSTEAD = {{0, 0}, {-0.7, 0}, {0.7, 0}, {0, 0.7}, {0, -0.7}, {-1.4, 0}, {1.4, 0}, {0, 1.4}, {0, -1.4}};

    /** at: where each stands now, {x, z}; the eye at (ex, ez). Where each stands in the row, in the same order; at itself if there is no ground for a row. */
    public static List<double[]> before(double ex, double ez, List<double[]> at, Fan.Ground ground) {
        if (at.isEmpty()) return at;
        double mx = 0, mz = 0;
        for (double[] p : at) {
            mx += p[0] / at.size();
            mz += p[1] / at.size();
        }
        double dx = mx - ex, dz = mz - ez, d = Math.max(1e-6, Math.hypot(dx, dz)), ax = dx / d, az = dz / d, rx = -az, rz = ax;       // away from the eye, and to its right
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < at.size(); i++) order.add(i);
        order.sort(Comparator.comparingDouble(i -> at.get(i)[0] * rx + at.get(i)[1] * rz));
        for (double[] w : INSTEAD) {
            List<double[]> out = new ArrayList<>(at);
            boolean all = true;
            for (int k = 0; k < order.size() && all; k++) {
                double side = (k - (order.size() - 1) / 2.0) * APART, on = w[0] - BENDS * side * side;
                double[] p = {mx + ax * on + rx * (side + w[1]), mz + az * on + rz * (side + w[1])};
                all = ground.stands(p[0], p[1]);
                out.set(order.get(k), p);
            }
            if (all) return out;
        }
        return at;
    }
}
