package dev.fragment.rpg.land;

import dev.fragment.rpg.land.LandMap.Spot;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.PriorityQueue;

/**
 * A road through a stretch of land: clearings a fight can stand in, one after another along the land's long side (x),
 * and the easiest way on foot from each to the next. No randomness: the same land gives the same road.
 */
public final class RoadFinder {
    private RoadFinder() { }

    /** The radius of a clearing's floor (Shaper.floor), which the climb from one to the next must leave alone. */
    static final int FLOOR = 9;

    /** Nothing of a road stands nearer than this to where the land ends, beyond a clearing's own floor. */
    static final int BRINK = 10;

    /** Every clearing worth having: dry, not on a cliff, few trunks, well away from the land's end; looked for every step blocks. */
    public static List<Spot> clearings(LandMap m, int r, int step, int maxRise, int maxBlocked) {
        List<Spot> out = new ArrayList<>();
        for (int x = m.x0 + r; x < m.x0 + m.w - r; x += step) {
            for (int z = m.z0 + r; z < m.z0 + m.d - r; z += step) {
                Spot s = m.brink(x, z) < r + BRINK ? null : m.spot(x, z, r);
                if (s != null && s.wet() == 0 && s.rise() <= maxRise && s.blocked() <= maxBlocked) out.add(s);
            }
        }
        return out;
    }

    /** What a straight walk between two clearings would meet, as a cost: steep steps and water. */
    static double straight(LandMap m, Spot a, Spot b) {
        double dist = Math.hypot(b.x() - a.x(), b.z() - a.z()), cost = dist * 0.15;
        int n = (int) dist, last = a.y();
        for (int k = 1; k <= n; k++) {
            int x = (int) Math.round(a.x() + (b.x() - a.x()) * k / (double) n), z = (int) Math.round(a.z() + (b.z() - a.z()) * k / (double) n);
            int y = m.y(x, z);
            if (y == LandMap.NONE) return Double.POSITIVE_INFINITY;
            int dh = Math.abs(y - last);
            cost += dh <= 1 ? dh * 0.2 : dh * 1.5;
            if (m.cover(x, z) == LandMap.WATER) cost += 1.5;
            last = y;
        }
        return cost;
    }

    /** The cheapest chain of up to n clearings going up in x, each min to max blocks from the one before. Shorter if the land gives no more. */
    public static List<Spot> chain(LandMap m, List<Spot> spots, int n, double min, double max) {
        List<Spot> s = new ArrayList<>(spots);
        s.sort((a, b) -> a.x() != b.x() ? Integer.compare(a.x(), b.x()) : Integer.compare(a.z(), b.z()));
        int k = s.size();
        double[][] cost = new double[n][k];
        int[][] from = new int[n][k];
        for (double[] c : cost) Arrays.fill(c, Double.POSITIVE_INFINITY);
        for (int j = 0; j < k; j++) {
            if (s.get(j).x() < m.x0 + max) cost[0][j] = s.get(j).work() / 40.0;
            from[0][j] = -1;
        }
        int reached = 0;
        for (int step = 1; step < n; step++) {
            for (int i = 0; i < k; i++) {
                if (cost[step - 1][i] == Double.POSITIVE_INFINITY) continue;
                Spot a = s.get(i);
                for (int j = i + 1; j < k; j++) {
                    Spot b = s.get(j);
                    if (b.x() - a.x() > max) break;
                    double dist = Math.hypot(b.x() - a.x(), b.z() - a.z());
                    if (dist < min || dist > max || b.x() - a.x() < dist * 0.5) continue;      // on along the land, not across it
                    if (Math.abs(b.y() - a.y()) > dist - 2 * FLOOR - 4) continue;                  // room to climb between the two floors
                    double c = cost[step - 1][i] + b.work() / 40.0 + straight(m, a, b);
                    if (c < cost[step][j]) {
                        cost[step][j] = c;
                        from[step][j] = i;
                        reached = step;
                    }
                }
            }
            if (reached < step) break;
        }
        int best = -1;
        for (int j = 0; j < k; j++) if (best < 0 || cost[reached][j] < cost[reached][best]) best = j;
        List<Spot> out = new ArrayList<>();
        for (int step = reached, j = best; step >= 0 && j >= 0; j = from[step][j], step--) out.add(0, s.get(j));
        return out;
    }

    /**
     * A leg of the road, column by column ({x, z}), and what it needs: steps of more than one block (stairs or a cut),
     * wet columns (planks) and columns with something standing on them (cleared). rise: the greatest single step.
     */
    public record Leg(List<int[]> way, int steep, int wet, int blocked, int rise, double cost) { }

    /** The easiest way on foot with no bends of its own. */
    public static Leg walk(LandMap m, int ax, int az, int bx, int bz, int margin) {
        return walk(m, ax, az, bx, bz, margin, 0, 0);
    }

    /**
     * The easiest way on foot between two clearings: A star over the columns, eight ways, within margin blocks of their
     * box. bend: how much dearer the dearest ground is than the cheapest where all is level (0: a straight line); the
     * dear and the cheap lie in patches by the seed, so a road over open ground winds as a trodden one does. Null: none.
     */
    public static Leg walk(LandMap m, int ax, int az, int bx, int bz, int margin, double bend, long seed) {
        int x0 = Math.max(m.x0, Math.min(ax, bx) - margin), x1 = Math.min(m.x0 + m.w - 1, Math.max(ax, bx) + margin);
        int z0 = Math.max(m.z0, Math.min(az, bz) - margin), z1 = Math.min(m.z0 + m.d - 1, Math.max(az, bz) + margin);
        int w = x1 - x0 + 1, n = w * (z1 - z0 + 1);
        double[] g = new double[n];
        int[] from = new int[n];
        boolean[] shut = new boolean[n];
        Arrays.fill(g, Double.POSITIVE_INFINITY);
        PriorityQueue<double[]> open = new PriorityQueue<>((p, q) -> Double.compare(p[0], q[0]));
        int start = (az - z0) * w + ax - x0, goal = (bz - z0) * w + bx - x0;
        g[start] = 0;
        from[start] = -1;
        open.add(new double[]{Math.hypot(bx - ax, bz - az), start});
        while (!open.isEmpty()) {
            int at = (int) open.poll()[1];
            if (shut[at]) continue;
            if (at == goal) break;
            shut[at] = true;
            int x = x0 + at % w, z = z0 + at / w, y = m.y(x, z);
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    int nx = x + dx, nz = z + dz;
                    if ((dx == 0 && dz == 0) || nx < x0 || nx > x1 || nz < z0 || nz > z1) continue;
                    int to = (nz - z0) * w + nx - x0, ny = m.y(nx, nz);
                    if (shut[to] || ny == LandMap.NONE) continue;
                    int dh = Math.abs(ny - y);
                    byte c = m.cover(nx, nz);
                    double cost = Math.hypot(dx, dz) * (bend == 0 ? 1 : 1 + bend * Noise.hills(seed, nx, nz, 9)) + (dh == 0 ? 0 : dh == 1 ? 0.5 : dh <= 3 ? 5.0 * dh : 25.0 * dh)
                            + (c == LandMap.WATER ? 7 : c == LandMap.BLOCKED ? 4 : c == LandMap.UNKNOWN ? 50 : 0) + 4 * Math.max(0, BRINK - m.brink(nx, nz));
                    if (g[at] + cost < g[to]) {
                        g[to] = g[at] + cost;
                        from[to] = at;
                        open.add(new double[]{g[to] + Math.hypot(bx - nx, bz - nz), to});
                    }
                }
            }
        }
        if (g[goal] == Double.POSITIVE_INFINITY) return null;
        List<int[]> way = new ArrayList<>();
        for (int at = goal; at >= 0; at = from[at]) way.add(0, new int[]{x0 + at % w, z0 + at / w});
        int steep = 0, wet = 0, blocked = 0, rise = 0;
        for (int k = 0; k < way.size(); k++) {
            int[] p = way.get(k);
            if (m.cover(p[0], p[1]) == LandMap.WATER) wet++;
            if (m.cover(p[0], p[1]) == LandMap.BLOCKED) blocked++;
            if (k == 0) continue;
            int dh = Math.abs(m.y(p[0], p[1]) - m.y(way.get(k - 1)[0], way.get(k - 1)[1]));
            rise = Math.max(rise, dh);
            if (dh > 1) steep++;
        }
        return new Leg(way, steep, wet, blocked, rise, g[goal]);
    }
}
