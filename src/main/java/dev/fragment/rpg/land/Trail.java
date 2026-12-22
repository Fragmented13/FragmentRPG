package dev.fragment.rpg.land;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * A road that can be walked: its clearings in order, the legs between them and the earthworks of both. It is found in
 * two goes, so that a player can set out on the first while the rest of the land is still being made: begin looks at
 * the land's near end only, goOn at all of it and gives a new, longer trail. No chance of its own: the same land and
 * seed give the same road.
 */
public final class Trail {
    /** What a clearing must be: how far from the one before it, how many level blocks from its middle to its edge, how high something stands there that the one before should see (0: nothing), and whether a fight may be fought there. */
    public record Wish(double min, double max, int half, int tall, boolean fought) { }

    /** The clearings of LAND a fork leads to: the road before each is longer, with room for four ways to part and to meet again. */
    public static final List<Integer> FORKS = List.of(2, 6, 11);
    /** The clearings of LAND that are camps. */
    public static final List<Integer> CAMPS = List.of(4, 8, 12);
    /** Beyond the level floor the ground eases into the land over this many columns. */
    public static final int EASE = 4;
    /** The road runs straight this far beyond a floor's edge before it may bend. */
    public static final int GATE = 3;
    /** The half width of the level place where the ways of a fork part. */
    public static final int PARTING = 6;
    /** How much a road bends over open ground (RoadFinder.walk). */
    static final double BEND = 1.4;
    /**
     * What a clearing may be before the work on it, from the best land to the worst that still will do: its rise, how
     * many columns have something on them, how many are water (a deck of planks then), and how much farther than wished
     * it may lie. The last two are for a land that gives nothing better.
     */
    private static final int[][] WORTH = {{7, 70, 0, 0}, {10, 130, 0, 0}, {14, 220, 0, 6}, {20, 400, 24, 16}, {34, 700, 120, 34}};
    /** How many of them a road is begun on while there are other lands to try. */
    private static final int GOOD = 3;
    /** How often the road is looked for again round two clearings that no way joins. */
    private static final int AGAIN = 10;

    /** The least from each clearing to the one before it: a place reaches 20 blocks round its middle, a camp 15, a fork's ways need 54 to part and meet. */
    private static final int[] LEAST = {0, 36, 54, 42, 44, 38, 54, 42, 38, 42, 42, 54, 44, 40};

    /** A land's road: 0 the gate, then three days of three stops and a camp, and the boss in sight of the last camp. */
    public static final List<Wish> LAND = land();

    private static List<Wish> land() {
        List<Wish> w = new ArrayList<>();
        for (int i = 0; i < LEAST.length; i++) {
            boolean camp = CAMPS.contains(i), fork = FORKS.contains(i);
            w.add(new Wish(LEAST[i], i == 0 ? 0 : LEAST[i] + (camp ? 12 : 18), i == LEAST.length - 1 ? 12 : camp ? 11 : 10, i == 0 || fork ? 0 : camp ? 22 : 9, i > 0 && !camp));
        }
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

    /** An empty road, or the first clearings of another one, with what was written of it. */
    private Trail(LandMap map, List<Wish> wishes, long seed, Trail of, int keep) {
        this.map = map;
        this.wishes = wishes;
        this.seed = seed;
        plan = new Shaper.Plan(map, of == null ? null : of.plan);
        worn = new byte[map.w * map.d];
        if (keep == 0) return;
        stops.addAll(of.stops.subList(0, keep));
        legs.addAll(of.legs.subList(0, keep - 1));
        for (Map.Entry<Integer, List<RoadFinder.Leg>> e : of.ways.entrySet()) if (e.getKey() < keep - 1) ways.put(e.getKey(), e.getValue());
        shape(0);
    }

    /** The whole road in one go, or null. */
    public static Trail find(LandMap m, List<Wish> wishes, long seed) {
        return begin(m, m.x0 + m.w, wishes, wishes.size(), seed, true);
    }

    /**
     * The first clearings of a road, from the columns west of until alone; null if they hold no such road. any: on
     * whatever ground there is, rather than none.
     */
    public static Trail begin(LandMap m, int until, List<Wish> wishes, int first, long seed, boolean any) {
        Trail none = new Trail(m, wishes, seed, null, 0);
        m.edges();
        for (int k = 0; k < (any ? WORTH.length : GOOD); k++) {
            Trail t = none.with(none.spots(until, 0, first, k), until, first, k, 0);
            if (t != null) return t;
        }
        return null;
    }

    /**
     * The whole road: this one and the rest of it, on all of the land. It goes on from the last clearing found, or from
     * an earlier one where that leads to a better road; the first built stay as they are. Null if there is none.
     */
    public Trail goOn(int built) {
        int all = wishes.size(), until = map.x0 + map.w;
        if (stops.size() >= all) return this;
        map.edges();
        for (int k = 0; k < WORTH.length; k++) {
            Map<Integer, List<LandMap.Spot>> spots = spots(until, Math.max(0, built - 1), all, k);
            for (int keep = stops.size(); keep >= Math.max(1, Math.min(built, stops.size())); keep--) {
                Trail t = with(spots, until, all, k, keep);
                if (t != null) return t;
            }
        }
        return null;
    }

    /** Where the clearings from one to another may lie, by the half width of their floors. */
    private Map<Integer, List<LandMap.Spot>> spots(int until, int from, int to, int worth) {
        int[] may = WORTH[worth];
        Map<Integer, List<LandMap.Spot>> out = new HashMap<>();
        for (Wish w : wishes.subList(from, to)) out.computeIfAbsent(w.half(), r -> RoadFinder.thin(RoadFinder.clearings(map, until, r, 4, may[0], may[1], may[2]), 7));
        return out;
    }

    /** The first keep clearings of this road and new ones up to upTo; where two of them cannot be joined, others are taken. Null if there are none. */
    private Trail with(Map<Integer, List<LandMap.Spot>> spots, int until, int upTo, int worth, int keep) {
        List<Wish> ask = wishes.subList(Math.max(0, keep - 1), upTo);
        Set<RoadFinder.Pair> not = new HashSet<>();
        Map<Object, List<RoadFinder.Leg>> known = new HashMap<>();
        for (int n = 0; n < AGAIN; n++) {
            List<LandMap.Spot> found = RoadFinder.chain(map, spots, ask, keep == 0 ? null : stops.get(keep - 1), WORTH[worth][3], not);
            if (found.size() < ask.size()) return null;
            Trail t = new Trail(map, wishes, seed, this, keep);
            t.stops.addAll(keep == 0 ? found : found.subList(1, found.size()));
            int bad = t.lay(keep, until, known);
            if (bad == 0) return t;
            not.add(new RoadFinder.Pair(t.stops.get(bad - 1), t.stops.get(bad)));
        }
        return null;
    }

    /** The ways to the clearings from done on, and their earthworks. Gives the first clearing no way leads to without a step over one block, or 0 if all is well. */
    private int lay(int done, int until, Map<Object, List<RoadFinder.Leg>> known) {
        for (int i = Math.max(1, done); i < stops.size(); i++) {
            Object key = List.of(i, stops.get(i - 1), stops.get(i));
            List<RoadFinder.Leg> l = known.get(key);
            if (l == null) known.put(key, l = to(i, until));
            if (l.isEmpty()) return i;
            legs.add(l.getFirst());
            if (l.size() > 1) ways.put(i - 1, l.subList(1, l.size()));
        }
        shape(done);
        for (int i = Math.max(1, done); i < stops.size(); i++) {
            int high = high(legs.get(i - 1));
            for (RoadFinder.Leg l : ways.getOrDefault(i - 1, List.of())) high += high(l);
            if (high > 0) return i;
        }
        return 0;
    }

    /** The way to clearing i, and the three others where it is a fork's; none if there is no way. */
    private List<RoadFinder.Leg> to(int i, int until) {
        boolean fork = wishes == LAND && FORKS.contains(i);
        LandMap.Spot a = stops.get(i - 1), b = stops.get(i);
        RoadFinder.Leg l = between(a, half(i - 1) + (fork ? 2 * PARTING + 4 : 0), b, half(i), seed + i, until);
        if (l == null) return List.of();
        if (!fork) return List.of(l);
        List<RoadFinder.Leg> others = part(a, half(i - 1), b, half(i), l, seed + i, until), all = new ArrayList<>(List.of(l));
        if (others == null) return List.of();
        all.addAll(others);
        return all;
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
        Set<Long> near = new HashSet<>();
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

    /** The earthworks of the clearings from done on and of the ways to them, into the plan. */
    private void shape(int done) {
        for (int i = done; i < stops.size(); i++) Shaper.floor(plan, stops.get(i), half(i), EASE);
        int first = Math.max(0, done - 1);
        for (int leg = first; leg < legs.size(); leg++) {
            if (!ways.containsKey(leg)) continue;
            int[] at = parting(leg);
            Shaper.floor(plan, new LandMap.Spot(at[0], at[2], at[1], at[1], at[1], 0, 0, 0, 0), PARTING, 3);
        }
        for (int leg = first; leg < legs.size(); leg++) {
            Shaper.road(plan, legs.get(leg).way(), stops.get(leg).y(), stops.get(leg + 1).y());
            wear(legs.get(leg));
            for (RoadFinder.Leg l : ways.getOrDefault(leg, List.of())) {
                int[] end = l.way().getLast();
                Shaper.road(plan, l.way(), stops.get(leg).y(), floor(end[0], end[1]));
                wear(l);
            }
        }
        for (int leg = first; leg < legs.size(); leg++) for (int road = 0; way(leg, road) != null; road++) Shaper.banks(plan, way(leg, road).way());
        for (int i = done; i < stops.size(); i++) if (fought(i)) Shaper.slope(plan, stops.get(i));
    }

    /** Whether a fight may be fought at clearing i: everywhere but at the gate and at a camp. */
    public boolean fought(int i) {
        return wishes.get(i).fought();
    }

    private void wear(RoadFinder.Leg l) {
        for (int[] p : l.way()) for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) {
            if (!map.in(p[0] + dx, p[1] + dz) || dx != 0 && dz != 0) continue;
            int i = map.i(p[0] + dx, p[1] + dz);
            worn[i] = (byte) Math.max(worn[i], dx == 0 && dz == 0 ? 2 : 1);
        }
    }

    /** Level blocks from clearing i's middle to its edge. */
    public int half(int i) {
        return wishes.get(i).half();
    }

    /** The y of the ground block a foot stands on at a column, once the earthworks are done. */
    public int floor(int x, int z) {
        if (!map.in(x, z)) return LandMap.NONE;
        int i = map.i(x, z);
        return plan.want[i] != LandMap.NONE ? plan.want[i] : plan.healed[i] != LandMap.NONE ? plan.healed[i] : map.ground[i];
    }

    /** Whether something grown or fallen stands on a column still: a trunk, a boulder. */
    public boolean blocked(int x, int z) {
        return map.cover(x, z) == LandMap.BLOCKED && plan.healed[map.i(x, z)] == LandMap.NONE;
    }

    /** A tree was taken away here: the ground is filled again up to y. */
    public void heal(int x, int z, int y) {
        if (map.in(x, z)) plan.healed[map.i(x, z)] = (short) y;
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
        for (RoadFinder.Leg l : legs) n += high(l);
        for (List<RoadFinder.Leg> o : ways.values()) for (RoadFinder.Leg l : o) n += high(l);
        return n;
    }

    private int high(RoadFinder.Leg l) {
        int n = 0;
        for (int k = 1; k < l.way().size(); k++) {
            int[] a = l.way().get(k - 1), b = l.way().get(k);
            if (Math.abs(floor(a[0], a[1]) - floor(b[0], b[1])) > 1) n++;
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

    /** The way from clearing leg to the next: 0 the leg itself, 1 and on a fork's others (ways); null if there is none of that number. */
    public RoadFinder.Leg way(int leg, int road) {
        if (road == 0) return legs.get(leg);
        List<RoadFinder.Leg> o = ways.getOrDefault(leg, List.of());
        return road <= o.size() ? o.get(road - 1) : null;
    }

    /**
     * Places beside a leg: every so many columns, first on one side and then on the other, off the road and off the
     * floors. Each is {x, z, fx, fz}: the column, and the way to the road from there (one of the four winds).
     */
    public List<int[]> beside(int leg, int every, int aside) {
        return beside(leg, 0, every, aside, false);
    }

    /** The same along any of the ways to the next clearing; both: on both sides at once. */
    public List<int[]> beside(int leg, int road, int every, int aside, boolean both) {
        List<int[]> way = way(leg, road).way(), out = new ArrayList<>();
        int side = leg % 2 == 0 ? 1 : -1, last = -every / 2;
        for (int k = 3; k < way.size() - 3; k++) {
            if (k - last < every) continue;
            boolean set = place(way, k, side, aside, out);
            if (both) set |= place(way, k, -side, aside, out);
            if (!set) continue;                                     // the next column may do
            last = k;
            side = -side;
        }
        return out;
    }

    private boolean place(List<int[]> way, int k, int side, int aside, List<int[]> out) {
        int[] a = way.get(k - 3), b = way.get(k + 3), p = way.get(k);
        double dx = b[0] - a[0], dz = b[1] - a[1], len = Math.max(1e-6, Math.hypot(dx, dz)), rx = -dz / len * side, rz = dx / len * side;
        int x = (int) Math.round(p[0] + rx * aside), z = (int) Math.round(p[1] + rz * aside);
        if (!map.in(x, z) || mark(x, z) != Shaper.Plan.NOTHING || map.cover(x, z) == LandMap.WATER || blocked(x, z)) return false;
        if (Math.abs(floor(x, z) - floor(p[0], p[1])) > 2 || map.brink(x, z) < 6) return false;
        boolean wide = Math.abs(rx) >= Math.abs(rz);
        out.add(new int[]{x, z, wide ? (int) -Math.signum(rx) : 0, wide ? 0 : (int) -Math.signum(rz)});
        return true;
    }
}
