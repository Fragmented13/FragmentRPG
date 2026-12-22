package dev.fragment.rpg.land;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Where feet can go among blocks, whatever their shape: a body 0.6 wide and 1.85 high on a lattice of half blocks, that
 * steps up and down a block at most. It is asked with every block's own boxes, so a half step, a stair, a fence and a
 * table count as what they are. (tools' walk.py does the same sum for the pictures.)
 */
public final class Footing {
    /** The boxes that stop a body, of the block whose cell this is: {x0, y0, z0, x1, y1, z1} in the world's measure; null for none. */
    public interface Boxes {
        double[][] at(int x, int y, int z);
    }

    public static final double HALF = 0.3, TALL = 1.85, STEP = 1.05;

    /** A height feet can stand at, and the ceiling over it. */
    public record Stand(double feet, double ceiling) { }

    private record Place(int i, int k, double feet) { }

    private final Map<Long, List<double[]>> columns = new HashMap<>();
    private final Map<Long, List<Stand>> known = new HashMap<>();
    private final Set<Place> seen = new HashSet<>();

    /** Gathers the boxes of all cells from (x0, y0, z0) to (x1, y1, z1). */
    public Footing(Boxes b, int x0, int y0, int z0, int x1, int y1, int z1) {
        for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) for (int y = y0; y <= y1; y++) {
            double[][] of = b.at(x, y, z);
            if (of == null) continue;
            for (double[] q : of)
                for (int cx = (int) Math.floor(q[0]); cx < Math.ceil(q[3]); cx++) for (int cz = (int) Math.floor(q[2]); cz < Math.ceil(q[5]); cz++) columns.computeIfAbsent(key(cx, cz), k -> new ArrayList<>()).add(q);
        }
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }

    /** Every height feet can stand at in a place, the lowest first. */
    public List<Stand> stands(double x, double z) {
        List<double[]> hit = new ArrayList<>();
        double e = 1e-6;
        for (int cx = (int) Math.floor(x - HALF); cx <= Math.floor(x + HALF - e); cx++) for (int cz = (int) Math.floor(z - HALF); cz <= Math.floor(z + HALF - e); cz++)
            for (double[] q : columns.getOrDefault(key(cx, cz), List.of()))
                if (q[0] < x + HALF - e && q[3] > x - HALF + e && q[2] < z + HALF - e && q[5] > z - HALF + e) hit.add(new double[]{q[1], q[4]});
        hit.sort((a, b) -> a[0] != b[0] ? Double.compare(a[0], b[0]) : Double.compare(a[1], b[1]));
        List<Stand> out = new ArrayList<>();
        double top = Double.NaN;
        for (double[] h : hit) {
            if (!Double.isNaN(top) && h[0] - top >= TALL) out.add(new Stand(top, h[0]));
            top = Double.isNaN(top) ? h[1] : Math.max(top, h[1]);
        }
        if (!Double.isNaN(top)) out.add(new Stand(top, 1e9));
        return out;
    }

    private List<Stand> lattice(int i, int k) {
        return known.computeIfAbsent(key(i, k), q -> stands(i / 2.0, k / 2.0));
    }

    /** Walks everywhere one can from a place, inside a box; gives how many places of the lattice were reached. */
    public int walk(double x, double y, double z, double x0, double z0, double x1, double z1) {
        seen.clear();
        ArrayDeque<Object[]> open = new ArrayDeque<>();
        int i0 = (int) Math.round(x * 2), k0 = (int) Math.round(z * 2);
        for (Stand s : lattice(i0, k0)) if (open.isEmpty() && Math.abs(s.feet() - y) < 0.8) {
            seen.add(new Place(i0, k0, s.feet()));
            open.add(new Object[]{i0, k0, s});
        }
        while (!open.isEmpty()) {
            Object[] o = open.poll();
            int i = (int) o[0], k = (int) o[1];
            Stand from = (Stand) o[2];
            for (int d = 0; d < 4; d++) {
                int a = i + (d == 0 ? 1 : d == 1 ? -1 : 0), b = k + (d == 2 ? 1 : d == 3 ? -1 : 0);
                if (a / 2.0 < x0 || a / 2.0 > x1 || b / 2.0 < z0 || b / 2.0 > z1) continue;
                for (Stand s : lattice(a, b)) {
                    if (Math.abs(s.feet() - from.feet()) > STEP || Math.min(s.ceiling(), from.ceiling()) - Math.max(s.feet(), from.feet()) < TALL) continue;
                    if (seen.add(new Place(a, b, s.feet()))) open.add(new Object[]{a, b, s});
                }
            }
        }
        return seen.size();
    }

    /** How far from a place the nearest one lies that was reached by the last walk, at about its height; 9.9 for none near. */
    public double near(double x, double y, double z) {
        double best = 9.9;
        int i0 = (int) Math.floor(x * 2), k0 = (int) Math.floor(z * 2);
        for (int i = i0 - 1; i <= i0 + 2; i++) for (int k = k0 - 1; k <= k0 + 2; k++) for (Stand s : known.getOrDefault(key(i, k), List.of()))
            if (Math.abs(s.feet() - y) <= 0.6 && seen.contains(new Place(i, k, s.feet()))) best = Math.min(best, Math.hypot(i / 2.0 - x, k / 2.0 - z));
        return best;
    }

    /** The first cell with a box on the straight line from an eye to what it looks at, stopping short of it; null when the view is free. */
    public static int[] between(Boxes b, double[] eye, double[] at, double stop) {
        double dx = at[0] - eye[0], dy = at[1] - eye[1], dz = at[2] - eye[2], n = Math.sqrt(dx * dx + dy * dy + dz * dz);
        for (double t = 0; t <= n - stop; t += 0.1) {
            double x = eye[0] + dx / n * t, y = eye[1] + dy / n * t, z = eye[2] + dz / n * t;
            int cx = (int) Math.floor(x), cy = (int) Math.floor(y), cz = (int) Math.floor(z);
            double[][] of = b.at(cx, cy, cz);
            if (of != null) for (double[] q : of) if (x >= q[0] && x <= q[3] && y >= q[1] && y <= q[4] && z >= q[2] && z <= q[5]) return new int[]{cx, cy, cz};
        }
        return null;
    }
}
