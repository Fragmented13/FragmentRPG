package dev.fragment.rpg.land;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * A road that can be walked: its clearings in order, the legs between them and the earthworks of both. It is found in
 * two goes, so that a player can set out on the first while the rest of the land is still being made: begin looks at
 * the land's near end only, goOn at all of it. No chance of its own: the same land and seed give the same road.
 */
public final class Trail {
    /** What a clearing must be: how far from the one before it, how many level blocks from its middle to its edge, and whether the one before should see it. */
    public record Wish(double min, double max, int half, boolean seen) { }

    /** The clearings of LAND a fork leads to: the road before each is longer, with room for four ways to part and to meet again. */
    public static final List<Integer> FORKS = List.of(2, 6, 11);
    /** A land's road: 0 the gate, then three days of three stops and a camp, and the boss in sight of the last camp. */
    public static final List<Wish> LAND = land();
    /** The clearings of LAND that are camps. */
    public static final List<Integer> CAMPS = List.of(4, 8, 12);
    /** Beyond the level floor the ground eases into the land over this many columns. */
    public static final int EASE = 4;
    /** The road runs straight this far beyond a floor's edge before it may bend. */
    static final int GATE = 3;
    /** The half width of the level place where the ways of a fork part. */
    public static final int PARTING = 6;
    /** How much a road bends over open ground (RoadFinder.walk). */
    static final double BEND = 1.4;
    /** What a clearing may be before the work on it, from the best land to the worst that still will do: its rise, and columns with something on them. */
    private static final int[][] WORTH = {{7, 70}, {10, 130}, {14, 220}};

    private static List<Wish> land() {
        List<Wish> w = new ArrayList<>();
        w.add(new Wish(0, 0, 10, false));
        for (int day = 0; day < 3; day++) {
            for (int stop = 0; stop < 3; stop++) w.add(FORKS.contains(w.size()) ? new Wish(52, 68, 10, false) : new Wish(36, 56, 10, true));
            w.add(new Wish(30, 40, 11, false));
        }
        w.add(new Wish(38, 56, 12, true));
        return List.copyOf(w);
    }

    public final LandMap map;
    /** What each clearing was wished to be, the ones not found yet among them. */
    public final List<Wish> wishes;
    public final List<LandMap.Spot> stops = new ArrayList<>();
    /** Leg i goes from clearing i to i + 1. */
    public final List<RoadFinder.Leg> legs = new ArrayList<>();
    /** The other ways of a fork, by the leg they part from: to the left (north), to the right, and the narrow one farther right. The leg itself is the middle way. */
    public final Map<Integer, List<RoadFinder.Leg>> ways = new HashMap<>();
    public final Shaper.Plan plan;
    /** 2: a column the road's own middle goes over, 1: one beside it, 0: none; floors included. */
    public final byte[] worn;
    private final long seed;

    private Trail(LandMap map, List<Wish> wishes, long seed) {
        this.map = map;
        this.wishes = wishes;
        this.seed = seed;
        plan = new Shaper.Plan(map);
        worn = new byte[map.w * map.d];
    }

    /** The whole road in one go, or null. */
    public static Trail find(LandMap m, List<Wish> wishes, long seed) {
        return begin(m, m.x0 + m.w, wishes, wishes.size(), seed);
    }

    /** The first clearings of a road, from the columns west of until alone; null if they hold no such road. */
    public static Trail begin(LandMap m, int until, List<Wish> wishes, int first, long seed) {
        for (int k = 0; k < WORTH.length; k++) {
            Trail t = new Trail(m, wishes, seed);
            if (t.add(until, first, k)) return t;
        }
        return null;
    }

    /** The rest of the road, from the last clearing found, on all of the land; false if there is none (the road then ends where it did). */
    public boolean goOn() {
        for (int k = 0; k < WORTH.length; k++) if (add(map.x0 + map.w, wishes.size(), k)) return true;
        return false;
    }

    private boolean add(int until, int upTo, int worth) {
        int done = stops.size(), from = Math.max(0, done - 1);
        if (done >= upTo) return true;
        map.edges();
        List<Wish> ask = wishes.subList(from, upTo);
        Map<Integer, List<LandMap.Spot>> spots = new HashMap<>();
        for (Wish w : ask) spots.computeIfAbsent(w.half(), r -> RoadFinder.thin(RoadFinder.clearings(map, until, r, 4, WORTH[worth][0], WORTH[worth][1]), 7));
        List<LandMap.Spot> found = RoadFinder.chain(map, spots, ask, done == 0 ? null : stops.getLast());
        if (found.size() < ask.size()) return false;
        List<LandMap.Spot> all = new ArrayList<>(stops);
        all.addAll(done == 0 ? found : found.subList(1, found.size()));
        List<RoadFinder.Leg> over = new ArrayList<>();
        Map<Integer, List<RoadFinder.Leg>> part = new HashMap<>();
        for (int i = Math.max(1, done); i < upTo; i++) {
            boolean fork = wishes == LAND && FORKS.contains(i);
            RoadFinder.Leg l = between(all.get(i - 1), half(i - 1) + (fork ? 2 * PARTING + 4 : 0), all.get(i), half(i), seed + i, until);
            if (l == null) return false;
            over.add(l);
            if (!fork) continue;
            List<RoadFinder.Leg> others = part(all.get(i - 1), half(i - 1), all.get(i), half(i), l, seed + i, until);
            if (others == null) return false;
            part.put(i - 1, others);
        }
        // a trial on a copy first: a road with a step over one block is not taken, and leaves no marks
        Shaper.Plan trial = plan.copy();
        shape(trial, all, over, part, done);
        List<RoadFinder.Leg> every = new ArrayList<>(over);
        for (List<RoadFinder.Leg> l : part.values()) every.addAll(l);
        for (RoadFinder.Leg l : every) if (high(trial, l) > 0) return false;
        shape(plan, all, over, part, done);
        stops.addAll(all.subList(done, upTo));
        legs.addAll(over);
        ways.putAll(part);
        for (RoadFinder.Leg l : every) for (int[] p : l.way()) for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) {
            if (!map.in(p[0] + dx, p[1] + dz) || dx != 0 && dz != 0) continue;
            int i = map.i(p[0] + dx, p[1] + dz);
            worn[i] = (byte) Math.max(worn[i], dx == 0 && dz == 0 ? 2 : 1);
        }
        return true;
    }

    /** Straight out of one clearing by its east, the easiest way over the land, and straight into the next by its west. */
    private RoadFinder.Leg between(LandMap.Spot a, int ha, LandMap.Spot b, int hb, long seed, int until) {
        int ox = a.x() + ha + GATE, ix = b.x() - hb - GATE;
        RoadFinder.Leg over = RoadFinder.walk(map, ox, a.z(), ix, b.z(), 30, BEND, seed, until,
                (x, z) -> Math.hypot(x - a.x(), z - a.z()) < ha + GATE - 0.5 || Math.hypot(x - b.x(), z - b.z()) < hb + GATE - 0.5);
        if (over == null) return null;
        List<int[]> way = new ArrayList<>();
        for (int x = a.x(); x < ox; x++) way.add(new int[]{x, a.z()});
        way.addAll(over.way());
        for (int x = ix + 1; x <= b.x(); x++) way.add(new int[]{x, b.z()});
        return RoadFinder.leg(map, way, over.cost());
    }

    /** The other ways of a fork: each leaves the parting's middle on its own side, keeps well off the others and comes into the next clearing by the same west; the fourth joins the third. */
    private List<RoadFinder.Leg> part(LandMap.Spot a, int ha, LandMap.Spot b, int hb, RoadFinder.Leg middle, long seed, int until) {
        int px = a.x() + ha + GATE + PARTING, ix = b.x() - hb - GATE;
        java.util.Set<Long> near = new java.util.HashSet<>();
        for (int[] q : middle.way()) if (q[0] > px + PARTING && q[0] < ix - 6) for (int dx = -5; dx <= 5; dx++) for (int dz = -5; dz <= 5; dz++) near.add(key(q[0] + dx, q[1] + dz));
        RoadFinder.Off off = (x, z) -> near.contains(key(x, z)) || Math.hypot(x - px, z - a.z()) < PARTING + 1.5
                || Math.hypot(x - a.x(), z - a.z()) < ha + GATE || Math.hypot(x - b.x(), z - b.z()) < hb + GATE - 0.5;
        List<RoadFinder.Leg> out = new ArrayList<>();
        for (int side = -1; side <= 1; side += 2) {
            List<int[]> way = new ArrayList<>();
            for (int k = 0; k < PARTING; k++) way.add(new int[]{px + k, a.z() + side * k});
            RoadFinder.Leg over = RoadFinder.walk(map, px + PARTING, a.z() + side * PARTING, ix, b.z(), 34, BEND, seed + side, until, off);
            if (over == null) return null;
            way.addAll(over.way());
            out.add(RoadFinder.leg(map, way, over.cost()));
        }
        List<int[]> third = out.get(1).way(), way = new ArrayList<>();
        int[] join = third.get(Math.min(third.size() - 1, 2 * PARTING + 7));
        for (int k = 0; k < PARTING + 2; k++) way.add(new int[]{px, a.z() + k});
        RoadFinder.Leg over = RoadFinder.walk(map, px, a.z() + PARTING + 2, join[0], join[1], 20, BEND, seed + 5, until, off);
        if (over == null) return null;
        way.addAll(over.way());
        out.add(RoadFinder.leg(map, way, over.cost()));
        return out;
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }

    private void shape(Shaper.Plan p, List<LandMap.Spot> all, List<RoadFinder.Leg> over, Map<Integer, List<RoadFinder.Leg>> part, int done) {
        for (int i = done; i < all.size(); i++) Shaper.floor(p, all.get(i), wishes.get(i).half(), EASE);
        for (int leg : part.keySet()) {
            LandMap.Spot a = all.get(leg);
            Shaper.floor(p, new LandMap.Spot(a.x() + half(leg) + GATE + PARTING, a.z(), a.y(), a.y(), a.y(), 0, 0, 0, 0), PARTING, 3);
        }
        int first = all.size() - over.size();
        for (int k = 0; k < over.size(); k++) {
            int i = first + k;
            Shaper.road(p, over.get(k).way(), all.get(i - 1).y(), all.get(i).y());
            for (RoadFinder.Leg l : part.getOrDefault(i - 1, List.of())) {
                int[] end = l.way().getLast();
                Shaper.road(p, l.way(), all.get(i - 1).y(), floor(p, end[0], end[1]));
            }
        }
    }

    /** Level blocks from clearing i's middle to its edge. */
    public int half(int i) {
        return wishes.get(i).half();
    }

    /** The y of the ground block a foot stands on at a column, once the earthworks are done. */
    public int floor(int x, int z) {
        return floor(plan, x, z);
    }

    private int floor(Shaper.Plan p, int x, int z) {
        if (!map.in(x, z)) return LandMap.NONE;
        int i = map.i(x, z);
        return p.want[i] != LandMap.NONE ? p.want[i] : map.ground[i];
    }

    /** What the plan marks a column as (Shaper.Plan.FLOOR, ROAD and so on). */
    public byte mark(int x, int z) {
        return map.in(x, z) ? plan.mark[map.i(x, z)] : Shaper.Plan.NOTHING;
    }

    /** Where the ways from clearing i to the next part: the middle of a small level place on the road just outside it, {x, ground y, z}. */
    public int[] parting(int i) {
        LandMap.Spot a = stops.get(i);
        return new int[]{a.x() + half(i) + GATE + PARTING, a.y(), a.z()};
    }

    /** Whether the road goes over a column, its edges included. */
    public boolean trodden(int x, int z) {
        return map.in(x, z) && worn[map.i(x, z)] > 0;
    }

    /** Steps over one block on the way from end to end: 0, or the road was not taken. */
    public int high() {
        int n = 0;
        for (RoadFinder.Leg l : legs) n += high(plan, l);
        for (List<RoadFinder.Leg> o : ways.values()) for (RoadFinder.Leg l : o) n += high(plan, l);
        return n;
    }

    private int high(Shaper.Plan p, RoadFinder.Leg l) {
        int n = 0;
        for (int k = 1; k < l.way().size(); k++) {
            int[] a = l.way().get(k - 1), b = l.way().get(k);
            if (Math.abs(floor(p, a[0], a[1]) - floor(p, b[0], b[1])) > 1) n++;
        }
        return n;
    }

    /** Where leg i leaves clearing i: the first column of the leg outside the level floor. {x, z}. */
    public int[] mouth(int i) {
        LandMap.Spot s = stops.get(i);
        for (int[] p : legs.get(i).way()) if (Math.hypot(p[0] - s.x(), p[1] - s.z()) > half(i) + 0.5) return p;
        return legs.get(i).way().getLast();
    }

    /** Where leg i - 1 comes into clearing i: its last column outside the level floor. {x, z}. */
    public int[] entry(int i) {
        LandMap.Spot s = stops.get(i);
        List<int[]> way = legs.get(i - 1).way();
        for (int k = way.size() - 1; k >= 0; k--) if (Math.hypot(way.get(k)[0] - s.x(), way.get(k)[1] - s.z()) > half(i) + 0.5) return way.get(k);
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
