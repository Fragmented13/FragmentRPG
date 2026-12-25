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
    public record Wish(double min, double max, int half, int tall, boolean fought, boolean fork) { }

    /** The clearings of LAND a fork leads to: the road before each is longer, with room for four ways to part and to meet again. */
    public static final List<Integer> FORKS = List.of(2, 6, 11);
    /** The clearings of LAND that are camps. */
    public static final List<Integer> CAMPS = List.of(4, 8, 12);
    /** The road runs straight this far beyond a floor's edge before it may bend. */
    public static final int GATE = 3;
    /** The half width of the level place where the ways of a fork part. */
    public static final int PARTING = 8;
    /** The ways of a fork keep their middles so far apart: two roads and two blocks of the land between them. */
    private static final int APART = 2 * Shaper.WIDE + 3;
    /**
     * What a column costs a road that should be kept off (RoadFinder.Off): a clearing's own floor; and the ground near another way of the same fork, first
     * as far from the parting as one sees from it, where ways that cross are no ways one can choose between, and then beyond, where they may meet again.
     */
    private static final double FLOORS = 60, CROSSED = 200, MEET = 5;
    private static final int SEEN = 36;
    /** The last blocks before the next clearing: there the ways are one again, on the middle one's line, so what is built at the clearing keeps its ground. */
    private static final int ENDS = 26;
    /** So far round the clearing it comes to a way of a fork has no business behind its western edge: it would go round the clearing and over the road that leaves it. */
    private static final int BEHIND = 40;
    /** How much a road bends over open ground (RoadFinder.walk). */
    static final double BEND = 1.4;
    /** Level blocks from the middle of a stop to its edge: both ranks of both sides, the ground between and what the fight's camera sees round them; the gate's, and the last fight's. */
    public static final int HALF = 13, GATE_HALF = 10, LAST_HALF = 15;
    /**
     * What a clearing may be before the work on it, from the best land to the worst that still will do: its rise, how
     * many columns have something on them, how many are water, and how much farther than wished it may lie. A land is
     * looked through for level places first; the last ones are for a land that gives nothing better.
     */
    private static final int[][] WORTH = {{3, 130, 0, 0}, {4, 200, 0, 8}, {6, 320, 0, 16}, {9, 450, 0, 28}, {20, 700, 60, 44}, {40, 1000, 200, 70}};
    /** How many of them a road is begun on while there are other lands to try. */
    private static final int GOOD = 3;
    /** How often the road is looked for again round two clearings that no way joins. */
    private static final int AGAIN = 10;

    /** The least from each clearing to the one before it: two floors, and a walk of twenty blocks or more between them; a fork's ways need room to part and meet. */
    private static final int[] LEAST = {0, 42, 72, 48, 48, 46, 72, 48, 46, 46, 48, 72, 48, 50};

    /** A land's road: 0 the gate, then three days of three stops and a camp, and the boss in sight of the last camp. */
    public static final List<Wish> LAND = land();

    private static List<Wish> land() {
        List<Wish> w = new ArrayList<>();
        for (int i = 0; i < LEAST.length; i++) {
            boolean camp = CAMPS.contains(i), fork = FORKS.contains(i);
            w.add(new Wish(LEAST[i], i == 0 ? 0 : LEAST[i] + (camp ? 14 : 22), i == 0 ? GATE_HALF : i == LEAST.length - 1 ? LAST_HALF : HALF, i == 0 || fork ? 0 : camp ? 22 : 9, i > 0 && !camp, fork));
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
    /** How a column is trodden: 2 along the road's middle, 1 to either side, 3 at its ragged edge, 0 not at all; across a floor the road is a path. */
    public final byte[] worn;
    /** What may stand on a column: 0 anything, 1 nothing that is in the way (the strip beside a road), 2 nothing at all (the road). */
    private final byte[] free;
    private final long seed;

    /** An empty road, or the first clearings of another one, with what was written of it. */
    private Trail(LandMap map, List<Wish> wishes, long seed, Trail of, int keep) {
        this.map = map;
        this.wishes = wishes;
        this.seed = seed;
        plan = new Shaper.Plan(map, of == null ? null : of.plan);
        worn = new byte[map.w * map.d];
        free = new byte[worn.length];
        if (keep == 0) return;
        stops.addAll(of.stops.subList(0, keep));
        legs.addAll(of.legs.subList(0, keep - 1));
        for (Map.Entry<Integer, List<RoadFinder.Leg>> e : of.ways.entrySet()) if (e.getKey() < keep - 1) ways.put(e.getKey(), e.getValue());
        shape(0);
    }

    /** The whole road in one go, or null. */
    public static Trail find(LandMap m, List<Wish> wishes, long seed) {
        return begin(m, m, wishes, wishes.size(), seed, true);
    }

    /**
     * The first clearings of a road on a land of which only a part is known yet: they are looked for on that part alone,
     * whatever else has been read by now, so that a land and a seed always begin the same way. Null if it holds no such
     * road. any: on whatever ground there is, rather than none.
     */
    public static Trail begin(LandMap m, LandMap part, List<Wish> wishes, int first, long seed, boolean any) {
        Trail none = new Trail(part, wishes, seed, null, 0);
        part.edges();
        for (int k = 0; k < (any ? WORTH.length : GOOD); k++) {
            Trail t = none.with(none.spots(0, first, k), first, k, 0);
            if (t == null) continue;
            if (m == part) return t;
            Trail on = new Trail(m, wishes, seed, null, 0);
            on.stops.addAll(t.stops);
            on.legs.addAll(t.legs);
            on.ways.putAll(t.ways);
            on.shape(0);
            return on;
        }
        return null;
    }

    /**
     * The whole road: this one and the rest of it, on all of the land. It goes on from the last clearing found, or from
     * an earlier one where that leads to a better road; the first built stay as they are. Null if there is none.
     */
    public Trail goOn(int built) {
        int all = wishes.size();
        if (stops.size() >= all) return this;
        map.edges();
        places.clear();
        digs.clear();
        for (int k = 0; k < WORTH.length; k++) {
            Map<Integer, List<LandMap.Spot>> spots = spots(Math.max(0, built - 1), all, k);
            for (int keep = stops.size(); keep >= Math.max(1, Math.min(built, stops.size())); keep--) {
                Trail t = with(spots, all, k, keep);
                if (t != null) return t;
            }
        }
        return null;
    }

    /** Every place of the land there could be a field, by its half width, and what each would cost: worked out once for a search. */
    private final Map<Integer, List<LandMap.Spot>> places = new HashMap<>();
    private final Map<LandMap.Spot, Double> digs = new HashMap<>();

    /** Where the clearings from one to another may lie, by the half width of their floors. */
    private Map<Integer, List<LandMap.Spot>> spots(int from, int to, int worth) {
        int[] may = WORTH[worth], most = WORTH[WORTH.length - 1];
        Map<Integer, List<LandMap.Spot>> out = new HashMap<>();
        for (Wish w : wishes.subList(from, to)) out.computeIfAbsent(w.half(), r -> RoadFinder.thin(places.computeIfAbsent(r, q -> RoadFinder.clearings(map, q, 4, most[0], most[1], most[2])).stream()
                .filter(s -> s.rise() <= may[0] && s.blocked() <= may[1] && s.wet() <= may[2]).toList(), 7));
        return out;
    }

    /** The first keep clearings of this road and new ones up to upTo; where two of them cannot be joined, others are taken. Null if there are none. */
    private Trail with(Map<Integer, List<LandMap.Spot>> spots, int upTo, int worth, int keep) {
        boolean[] crossed = {false};
        Trail t = with(spots, upTo, worth, keep, crossed);
        return t != null || !crossed[0] || worth < GOOD ? t : with(spots, upTo, worth, keep, null);          // a fork with crossing ways is better than no road, once the good grounds have been tried
    }

    /** crossed: whether a fork was given up because its ways cross (ordered); null: such a fork is taken as it is. */
    private Trail with(Map<Integer, List<LandMap.Spot>> spots, int upTo, int worth, int keep, boolean[] crossed) {
        List<Wish> ask = wishes.subList(Math.max(0, keep - 1), upTo);
        Set<RoadFinder.Pair> not = new HashSet<>();
        Map<Object, List<RoadFinder.Leg>> known = new HashMap<>();
        for (int n = 0; n < AGAIN; n++) {
            List<LandMap.Spot> found = RoadFinder.chain(map, spots, ask, keep == 0 ? null : stops.get(keep - 1), WORTH[worth][3], not, digs);
            if (found.size() < ask.size()) return null;
            Trail t = new Trail(map, wishes, seed, this, keep);
            t.crossed = crossed;
            t.stops.addAll(keep == 0 ? found : found.subList(1, found.size()));
            int bad = t.lay(keep, known);
            if (bad == 0) return t;
            not.add(new RoadFinder.Pair(t.stops.get(bad - 1), t.stops.get(bad)));
        }
        return null;
    }

    /** The ways to the clearings from done on, and their earthworks. Gives the first clearing no way leads to without a step over one block, or 0 if all is well. */
    private int lay(int done, Map<Object, List<RoadFinder.Leg>> known) {
        for (int i = Math.max(1, done); i < stops.size(); i++) {
            Object key = List.of(i, stops.get(i - 1), stops.get(i));
            List<RoadFinder.Leg> l = known.get(key);
            if (l == null) known.put(key, l = to(i));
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
    private List<RoadFinder.Leg> to(int i) {
        boolean fork = wishes == LAND && FORKS.contains(i);
        LandMap.Spot a = stops.get(i - 1), b = stops.get(i);
        RoadFinder.Leg l = between(a, half(i - 1) + (fork ? 2 * PARTING + 4 : 0), b, half(i), seed + i);
        if (l == null) return List.of();
        if (!fork) return List.of(l);
        List<RoadFinder.Leg> others = part(a, half(i - 1), b, half(i), l, seed + i), all = new ArrayList<>(List.of(l));
        if (others == null) return List.of();
        all.addAll(others);
        int px = a.x() + half(i - 1) + GATE + PARTING;
        if (crossed == null || ordered(all, px, a.z(), b.x() - half(i) - GATE, b.z())) return all;
        crossed[0] = true;
        return List.of();
    }

    /** While a road is looked for: where it is noted that a fork's ways did not lie as their signs hang, and two other clearings are to be taken; null where such a fork may stay. */
    private boolean[] crossed;

    /**
     * Whether the three ways of a fork lie from left to right in the order their signs have, as far as one sees from where they part, (px, pz), or to where they come together
     * again before (ix, iz). An outer one that finds no room on its own side runs over the others, and then the sign on the right leads to the left (his game, Dec 24).
     */
    static boolean ordered(List<RoadFinder.Leg> ways, int px, int pz, int ix, int iz) {
        double end = Math.min(SEEN - 6, Math.hypot(ix - px, iz - pz) - 0.6 * ENDS);
        for (double far = 12; far <= end; far += 3) {
            double left = bearing(ways.get(1), px, pz, far), middle = bearing(ways.get(0), px, pz, far), right = bearing(ways.get(2), px, pz, far);
            if (!(left < middle && middle < right)) return false;
        }
        return true;
    }

    /** In which direction a way lies from (px, pz) where it is first so far from there, radians, 0 on along the land and less to the left. */
    private static double bearing(RoadFinder.Leg l, int px, int pz, double far) {
        int from = 0;
        double least = Double.MAX_VALUE;
        for (int k = 0; k < l.way().size(); k++) {
            double d = Math.hypot(l.way().get(k)[0] - px, l.way().get(k)[1] - pz);
            if (d < least) {
                least = d;
                from = k;
            }
        }
        for (int k = from; k < l.way().size(); k++) {
            int[] q = l.way().get(k);
            if (Math.hypot(q[0] - px, q[1] - pz) >= far) return Math.atan2(q[1] - pz, q[0] - px);
        }
        return Double.NaN;
    }

    /** Straight out of one clearing by its east, the easiest way over the land, and straight into the next by its west. */
    private RoadFinder.Leg between(LandMap.Spot a, int ha, LandMap.Spot b, int hb, long seed) {
        int ox = a.x() + ha + GATE, ix = b.x() - hb - GATE;
        RoadFinder.Leg over = RoadFinder.walk(map, ox, a.z(), ix, b.z(), 30, BEND, seed,
                (x, z) -> Math.hypot(x - a.x(), z - a.z()) < ha + GATE - 0.5 || Math.hypot(x - b.x(), z - b.z()) < hb + GATE - 0.5 ? FLOORS : 0);
        if (over == null) return null;
        List<int[]> way = new ArrayList<>();
        for (int x = a.x(); x < ox; x++) way.add(new int[]{x, a.z()});
        way.addAll(over.way());
        for (int x = ix + 1; x <= b.x(); x++) way.add(new int[]{x, b.z()});
        return RoadFinder.leg(map, way, over.cost());
    }

    /** The other ways of a fork: each leaves the parting's middle on its own side, keeps well off the others and comes into the next clearing by the same west; the fourth joins the third. */
    private List<RoadFinder.Leg> part(LandMap.Spot a, int ha, LandMap.Spot b, int hb, RoadFinder.Leg middle, long seed) {
        int px = a.x() + ha + GATE + PARTING, ix = b.x() - hb - GATE;
        Set<Long> near = new HashSet<>(), line = new HashSet<>();
        for (int[] q : middle.way()) for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) line.add(key(q[0] + dx, q[1] + dz));
        // all of the middle way but its two ends, wherever it turns: where the next clearing lies more to the side than ahead, it runs across the land
        for (int[] q : middle.way()) if (q[0] > px && Math.hypot(q[0] - px, q[1] - a.z()) > PARTING && Math.hypot(q[0] - ix, q[1] - b.z()) > APART + 2)
            for (int dx = -APART; dx <= APART; dx++) for (int dz = -APART; dz <= APART; dz++) near.add(key(q[0] + dx, q[1] + dz));
        RoadFinder.Off off = (x, z) -> {
            double far = Math.hypot(x - px, z - a.z());
            if (far < PARTING + 1.5 || Math.hypot(x - a.x(), z - a.z()) < ha + GATE) return CROSSED;
            double to = Math.hypot(x - b.x(), z - b.z());
            if (to < hb + GATE - 0.5) return FLOORS;
            boolean by = near.contains(key(x, z));
            if (by && far < SEEN || x > ix + 1 && to < hb + BEHIND) return CROSSED;
            if (Math.hypot(x - ix, z - b.z()) < ENDS) return line.contains(key(x, z)) ? 0 : MEET;
            return by ? MEET : 0;
        };
        List<RoadFinder.Leg> out = new ArrayList<>();
        for (int side = -1; side <= 1; side += 2) {
            List<int[]> way = new ArrayList<>();
            for (int k = 0; k < PARTING + 1; k++) way.add(new int[]{px + k, a.z() + side * k});
            RoadFinder.Leg over = RoadFinder.walk(map, px + PARTING + 1, a.z() + side * (PARTING + 1), ix, b.z(), 38, BEND, seed + side, off);
            if (over == null) return null;
            way.addAll(over.way());
            out.add(RoadFinder.leg(map, way, over.cost()));
        }
        List<int[]> third = out.get(1).way(), way = new ArrayList<>();
        int at = Math.min(third.size() - 1, 3 * PARTING + 2);
        int[] join = third.get(at);
        for (int[] q : third.subList(PARTING + 2, Math.max(PARTING + 2, at - 5))) for (int dx = -7; dx <= 7; dx++) for (int dz = -7; dz <= 7; dz++) near.add(key(q[0] + dx, q[1] + dz));
        for (int k = 0; k < PARTING + 3; k++) way.add(new int[]{px, a.z() + k});
        RoadFinder.Leg over = RoadFinder.walk(map, px, a.z() + PARTING + 3, join[0], join[1], 24, BEND, seed + 5, off);
        if (over == null) return null;
        way.addAll(over.way());
        out.add(RoadFinder.leg(map, way, over.cost()));
        return out;
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }

    /** The earthworks of the clearings from done on and of the ways to them, into the plan: the level places first, each with the land round it, then the roads. */
    private void shape(int done) {
        List<Shaper.Field> stand = new ArrayList<>(), all = new ArrayList<>();
        for (int i = 0; i < stops.size(); i++) stand.add(new Shaper.Field(stops.get(i).x(), stops.get(i).z(), stops.get(i).y(), half(i), Shaper.MEETS));
        all.addAll(stand);
        int first = Math.max(0, done - 1);
        for (int leg = 0; leg < legs.size(); leg++) {
            if (!ways.containsKey(leg)) continue;
            int[] at = parting(leg);
            Shaper.Field f = new Shaper.Field(at[0], at[2], at[1], PARTING, PARTING);
            all.add(f);
            if (leg >= first) stand.add(f);
        }
        List<Shaper.Field> news = stand.subList(done, stand.size());
        for (Shaper.Field f : news) Shaper.field(plan, f, all);
        for (int leg = first; leg < legs.size(); leg++) {
            List<List<int[]>> roads = new ArrayList<>();
            for (int road = 0; way(leg, road) != null; road++) roads.add(way(leg, road).way());
            Shaper.roads(plan, roads, java.util.stream.IntStream.range(0, roads.size()).map(Trail::wide).toArray(), stops.get(leg).y(), stops.get(leg + 1).y(), all);
            for (int road = 0; road < roads.size(); road++) wear(way(leg, road), wide(road));
        }
        for (int i = first; i + 1 < stops.size(); i++) view(i);
        for (Shaper.Field f : news) Shaper.soften(plan, f);
        if (done > 0) Shaper.soften(plan, stand.get(done - 1));                // the new road leaves by its east
    }

    /** What shows a stop to the one before it stands about here: so far to the side of its middle, so far before it and so high. */
    private static final int MARK_ASIDE = 8, MARK_BEFORE = 13, MARK_HIGH = 8;

    /** Opens the view from where the road leaves clearing i to what will stand at the next, to its north or its south, whichever takes less. */
    private void view(int i) {
        LandMap.Spot b = stops.get(i + 1);
        int[] m = mouth(i);
        double[] eye = {m[0] + 0.5, stops.get(i).y() + 2.6, m[1] + 0.5}, north = {b.x() - MARK_BEFORE, b.y() + 1 + MARK_HIGH, b.z() - MARK_ASIDE}, south = {north[0], north[1], b.z() + MARK_ASIDE};
        Shaper.brow(plan, eye, Shaper.brow(plan, eye, north, true) <= Shaper.brow(plan, eye, south, true) ? north : south, false);
    }

    /** So many blocks from its middle to its edge: every road is seven wide, but a fork's narrow way is a footpath of three. */
    public static int wide(int road) {
        return road == 3 ? 1 : Shaper.WIDE;
    }

    private void wear(RoadFinder.Leg l, int wide) {
        double edge = Shaper.edge(wide);
        for (Map.Entry<Integer, double[]> e : Shaper.along(map, l.way(), edge + 1).entrySet()) {
            int i = e.getKey();
            double far = e.getValue()[0];
            boolean floor = plan.mark[i] == Shaper.Plan.FLOOR, path = floor && !gate(i);
            int how = far <= edge - 2 ? 2 : far <= (floor ? 2 : edge - 1) ? 1 : far <= (floor ? 2.4 : edge) ? 3 : 0;
            if (rank(how) > rank(worn[i])) worn[i] = (byte) how;
            free[i] = (byte) Math.max(free[i], far <= (path ? 1.5 : edge) ? 2 : path ? 0 : 1);
        }
    }

    /** Whether a column of a floor lies where a road comes into it: there the whole width stays free. */
    private boolean gate(int i) {
        int x = i % map.w, z = i / map.w;
        for (int c = Math.max(0, z - 3); c <= Math.min(map.d - 1, z + 3); c++) for (int a = Math.max(0, x - 3); a <= Math.min(map.w - 1, x + 3); a++) if (plan.mark[c * map.w + a] >= Shaper.Plan.ROAD) return true;
        return false;
    }

    private static int rank(int worn) {
        return worn == 3 ? 1 : worn == 1 ? 2 : worn == 2 ? 3 : 0;
    }

    /** Whether a fight may be fought at clearing i: everywhere but at the gate and at a camp. */
    public boolean fought(int i) {
        return wishes.get(i).fought();
    }

    /** Level blocks from clearing i's middle to its edge. */
    public int half(int i) {
        return wishes.get(i).half();
    }

    /** The y of the ground block a foot stands on at a column, once the earthworks are done. */
    public int floor(int x, int z) {
        if (!map.in(x, z)) return LandMap.NONE;
        int i = map.i(x, z);
        return plan.drawn[i] != LandMap.NONE ? plan.drawn[i] : plan.want[i] != LandMap.NONE ? plan.want[i] : plan.healed[i] != LandMap.NONE ? plan.healed[i] : map.ground[i];
    }

    /** Whether something grown or fallen stands on a column still: a trunk, a boulder. */
    public boolean blocked(int x, int z) {
        return map.cover(x, z) == LandMap.BLOCKED && plan.healed[map.i(x, z)] == LandMap.NONE;
    }

    /** A cell holds wood or leaves of something we set down, or no longer does: nobody takes it for a tree. cell: a key of the world side's own. */
    public void ours(long cell, boolean stands) {
        if (stands) plan.ours.add(cell);
        else plan.ours.remove(cell);
    }

    public boolean ours(long cell) {
        return plan.ours.contains(cell);
    }

    /** A drawn place gives a column its height, and with LandMap.NONE gives it back; the road's own works leave it alone meanwhile. */
    public void draw(int x, int z, int y) {
        if (map.in(x, z)) plan.drawn[map.i(x, z)] = (short) y;
    }

    /** Whether a column lies as a drawn place laid it. */
    public boolean drawn(int x, int z) {
        return map.in(x, z) && plan.drawn[map.i(x, z)] != LandMap.NONE;
    }

    /** A tree was taken away here: the ground is filled again up to y. */
    public void heal(int x, int z, int y) {
        if (!map.in(x, z)) return;
        if (log != null && plan.healed[map.i(x, z)] == LandMap.NONE) log.add(new int[]{x, z});
        plan.healed[map.i(x, z)] = (short) y;
    }

    private List<int[]> log;

    /** Every column healed from now on, {x, z}, is written down here (null: no more), so that a tree that comes back is a tree again. */
    public void logging(List<int[]> to) {
        log = to;
    }

    /**
     * Heights for ground that is filled again where trees stood, by the map's column: as near to these as it goes without a
     * step of more than one block between them or to the ground beside them.
     */
    public Map<Integer, Integer> even(Map<Integer, Integer> wish) {
        List<Integer> at = new ArrayList<>(wish.keySet());
        at.sort(null);
        Heights h = new Heights(at.size());
        Map<Integer, Integer> n = new HashMap<>();
        for (int k = 0; k < at.size(); k++) n.put(at.get(k), k);
        for (int k = 0; k < at.size(); k++) {
            int i = at.get(k);
            h.wish(k, wish.get(i));
            for (int o : Shaper.beside(map, i)) {
                int x = map.x0 + o % map.w, z = map.z0 + o / map.w;
                if (n.containsKey(o)) {
                    if (o > i) h.touch(k, n.get(o));
                } else if (!blocked(x, z) && floor(x, z) != LandMap.NONE) {
                    h.hold(k, floor(x, z) - 1, floor(x, z) + 1);
                }
            }
        }
        int[] y = h.gentlest();
        Map<Integer, Integer> out = new HashMap<>();
        for (int k = 0; k < y.length; k++) out.put(at.get(k), y[k]);
        return out;
    }

    /** The columns the earthworks of clearing i and of the ways that lead to it reach: {x from, x to, z from, z to}. */
    public int[] box(int i) {
        LandMap.Spot s = stops.get(i);
        int far = half(i) + Shaper.MEETS + 1, beside = Shaper.WIDE + Shaper.BANK + 2;
        int[] b = {s.x() - far, s.x() + far, s.z() - far, s.z() + far};
        for (int road = 0; i > 0 && way(i - 1, road) != null; road++) for (int[] p : way(i - 1, road).way()) {
            b[0] = Math.min(b[0], p[0] - beside);
            b[1] = Math.max(b[1], p[0] + beside);
            b[2] = Math.min(b[2], p[1] - beside);
            b[3] = Math.max(b[3], p[1] + beside);
        }
        return b;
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

    /** Whether the road goes over a column, its edges included; across a floor only the path itself. */
    public boolean trodden(int x, int z) {
        return map.in(x, z) && free[map.i(x, z)] == 2;
    }

    /**
     * Whether a road goes up at a column by half a block first: it is the edge of a step, and lies a block over the road beside
     * it. With its top at half its height nobody has to jump, whichever way they walk.
     */
    public boolean ramp(int x, int z) {
        if (!map.in(x, z) || worn[map.i(x, z)] == 0 || mark(x, z) != Shaper.Plan.ROAD && mark(x, z) != Shaper.Plan.FLOOR || drawn(x, z)) return false;
        int y = floor(x, z);
        for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) if (trodden(x + d[0], z + d[1]) && floor(x + d[0], z + d[1]) == y - 1) return true;
        return false;
    }

    /** Whether a column belongs to a road or to the strip beside it in which no trunk, rock or fence may stand. */
    public boolean open(int x, int z) {
        return map.in(x, z) && free[map.i(x, z)] > 0;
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
        if (!map.in(x, z) || mark(x, z) == Shaper.Plan.FLOOR || open(x, z) || map.cover(x, z) == LandMap.WATER || blocked(x, z)) return false;
        if (Math.abs(floor(x, z) - floor(p[0], p[1])) > 2 || map.brink(x, z) < 6) return false;
        boolean wide = Math.abs(rx) >= Math.abs(rz);
        out.add(new int[]{x, z, wide ? (int) -Math.signum(rx) : 0, wide ? 0 : (int) -Math.signum(rz)});
        return true;
    }
}
