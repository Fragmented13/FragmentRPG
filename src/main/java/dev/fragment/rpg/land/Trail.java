package dev.fragment.rpg.land;

import java.util.ArrayList;
import java.util.List;

/**
 * A road that can be walked: its clearings in order, the legs between them and the earthworks of both. Found in a map
 * with no randomness of its own: the same land and seed give the same road.
 */
public final class Trail {
    /** A clearing's floor is level this far from its middle, and eases into the land over the next few columns. */
    public static final int FLOOR = RoadFinder.FLOOR, EASE = 4;
    /** How much a road bends over open ground (RoadFinder.walk). */
    static final double BEND = 1.4;

    public final LandMap map;
    public final List<LandMap.Spot> stops;
    /** Leg i goes from clearing i to i + 1. */
    public final List<RoadFinder.Leg> legs;
    public final Shaper.Plan plan;

    private Trail(LandMap map, List<LandMap.Spot> stops, List<RoadFinder.Leg> legs, Shaper.Plan plan) {
        this.map = map;
        this.stops = stops;
        this.legs = legs;
        this.plan = plan;
    }

    /** A road of n clearings, each min to max blocks from the one before; null if this land has none, or none without a step over one block. */
    public static Trail find(LandMap m, int n, double min, double max, long seed) {
        m.edges();
        for (int[] w : WORTH) {
            Trail t = find(m, n, min, max, seed, w);
            if (t != null) return t;
        }
        return null;
    }

    /** What a clearing may be before the work on it, from the best land to the worst that still will do: its rise, and columns with something on them. */
    private static final int[][] WORTH = {{7, 60}, {10, 120}, {14, 200}};

    private static Trail find(LandMap m, int n, double min, double max, long seed, int[] worth) {
        List<LandMap.Spot> stops = RoadFinder.chain(m, RoadFinder.clearings(m, FLOOR, 4, worth[0], worth[1]), n, min, max);
        if (stops.size() < n) return null;
        List<RoadFinder.Leg> legs = new ArrayList<>();
        Shaper.Plan plan = new Shaper.Plan(m);
        for (LandMap.Spot s : stops) Shaper.floor(plan, s, FLOOR, EASE);
        for (int i = 1; i < n; i++) {
            LandMap.Spot a = stops.get(i - 1), b = stops.get(i);
            RoadFinder.Leg leg = RoadFinder.walk(m, a.x(), a.z(), b.x(), b.z(), 40, BEND, seed);
            if (leg == null) return null;
            legs.add(leg);
            Shaper.road(plan, leg.way(), a.y(), b.y());
        }
        Trail t = new Trail(m, stops, legs, plan);
        return t.high() == 0 ? t : null;
    }

    /** The y of the ground block a foot stands on at a column, once the earthworks are done. */
    public int floor(int x, int z) {
        if (!map.in(x, z)) return LandMap.NONE;
        int i = map.i(x, z);
        return plan.want[i] != LandMap.NONE ? plan.want[i] : map.ground[i];
    }

    /** What the plan marks a column as (Shaper.Plan.FLOOR, ROAD and so on). */
    public byte mark(int x, int z) {
        return map.in(x, z) ? plan.mark[map.i(x, z)] : Shaper.Plan.NOTHING;
    }

    /** Steps over one block on the way from end to end: 0, or the road is not taken. */
    public int high() {
        int high = 0;
        for (RoadFinder.Leg l : legs) {
            for (int k = 1; k < l.way().size(); k++) {
                int[] a = l.way().get(k - 1), b = l.way().get(k);
                if (Math.abs(floor(a[0], a[1]) - floor(b[0], b[1])) > 1) high++;
            }
        }
        return high;
    }

    /** Where leg i leaves clearing i: the first column of the leg outside the level floor. {x, z}. */
    public int[] mouth(int i) {
        LandMap.Spot s = stops.get(i);
        for (int[] p : legs.get(i).way()) if (Math.hypot(p[0] - s.x(), p[1] - s.z()) > FLOOR + 0.5) return p;
        return legs.get(i).way().getLast();
    }

    /** Where leg i - 1 comes into clearing i: its last column outside the level floor. {x, z}. */
    public int[] entry(int i) {
        LandMap.Spot s = stops.get(i);
        List<int[]> way = legs.get(i - 1).way();
        for (int k = way.size() - 1; k >= 0; k--) if (Math.hypot(way.get(k)[0] - s.x(), way.get(k)[1] - s.z()) > FLOOR + 0.5) return way.get(k);
        return way.getFirst();
    }

    /**
     * Places beside a leg: every so many columns, first on one side and then on the other, off the road and off the
     * floors. Each is {x, z, fx, fz}: the column, and the way to the road from there (one of the four winds).
     */
    public List<int[]> beside(int leg, int every, int aside) {
        List<int[]> way = legs.get(leg).way(), out = new ArrayList<>();
        int side = leg % 2 == 0 ? 1 : -1, last = -every / 2;
        for (int k = 3; k < way.size() - 3; k++) {
            if (k - last < every) continue;
            int[] a = way.get(k - 3), b = way.get(k + 3), p = way.get(k);
            double dx = b[0] - a[0], dz = b[1] - a[1], len = Math.max(1e-6, Math.hypot(dx, dz)), rx = -dz / len * side, rz = dx / len * side;
            int x = (int) Math.round(p[0] + rx * aside), z = (int) Math.round(p[1] + rz * aside);
            if (!map.in(x, z) || mark(x, z) != Shaper.Plan.NOTHING || map.cover(x, z) != LandMap.FREE) continue;      // the next column may do
            if (Math.abs(floor(x, z) - floor(p[0], p[1])) > 2 || map.brink(x, z) < 6) continue;
            boolean wide = Math.abs(rx) >= Math.abs(rz);
            out.add(new int[]{x, z, wide ? (int) -Math.signum(rx) : 0, wide ? 0 : (int) -Math.signum(rz)});
            last = k;
            side = -side;
        }
        return out;
    }
}
