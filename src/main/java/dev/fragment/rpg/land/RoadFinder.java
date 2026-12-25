package dev.fragment.rpg.land;

import dev.fragment.rpg.land.LandMap.Spot;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Set;

/**
 * A road through a stretch of land: clearings a fight can stand in, one after another along the land's long side (x),
 * and the easiest way on foot from each to the next. No randomness: the same land gives the same road.
 */
public final class RoadFinder {
    private RoadFinder() { }

    /** Nothing of a road stands nearer than this to where the land ends, beyond a clearing's own floor. */
    static final int BRINK = 9;

    /** Every clearing worth having, looked for every step blocks: not on a cliff, few trunks, no more water than maxWet columns, well away from the land's end and from what was not read of it. */
    public static List<Spot> clearings(LandMap m, int r, int step, int maxRise, int maxBlocked, int maxWet) {
        List<Spot> out = new ArrayList<>();
        int in = r + Shaper.SOFT + 2;                       // the land round a field is brought to meet it: it must have been read
        for (int x = m.x0 + in; x < m.x0 + m.w - in; x += step) {
            for (int z = m.z0 + in; z < m.z0 + m.d - in; z += step) {
                Spot s = m.brink(x, z) < r + BRINK ? null : m.spot(x, z, r);
                if (s != null && s.wet() <= maxWet && s.rise() <= maxRise && s.blocked() <= maxBlocked) out.add(s);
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

    /** The best spot of every patch of size blocks: enough to choose from, and few enough to choose quickly. */
    static List<Spot> thin(List<Spot> spots, int size) {
        Map<Long, Spot> best = new HashMap<>();
        for (Spot s : spots) best.merge((long) Math.floorDiv(s.x(), size) << 32 ^ Math.floorDiv(s.z(), size) & 0xffffffffL, s, (p, q) -> q.work() + 20 * q.rise() < p.work() + 20 * p.rise() ? q : p);
        return new ArrayList<>(best.values());
    }

    /** What the ground hides: how far the land rises over the line from the eyes of one who leaves a clearing by its east (so many blocks from its middle) to something so high over another's floor. */
    static double hidden(LandMap m, Spot a, int half, Spot b, int tall) {
        double ax = a.x() + half + 1, dist = Math.hypot(b.x() - ax, b.z() - a.z()), over = 0;
        int n = Math.max(1, (int) dist);
        for (int k = 2; k < n - 4; k++) {
            int x = (int) Math.round(ax + (b.x() - ax) * k / n), z = (int) Math.round(a.z() + (b.z() - a.z()) * k / (double) n);
            int y = m.y(x, z);
            if (y != LandMap.NONE) over = Math.max(over, y - (a.y() + 1.6 + (b.y() + tall - a.y() - 1.6) * k / (double) n));
        }
        return over;
    }

    /**
     * What it costs to have a field here: the blocks to move, trees at a few each; more for ground that rises by more than
     * a man's height; and what must be taken from the hills round it, or filled up to it, for the land to meet it softly. A
     * bowl dug into a slope costs more than a walk to the next meadow.
     */
    static double dig(LandMap m, Spot s, int half) {
        double c = s.work() / 15 + 5.0 * Math.max(0, s.rise() - 2), round = 0;
        int far = half + Shaper.MEETS;
        for (int dx = -far; dx <= far; dx += 2) for (int dz = -far; dz <= far; dz += 2) {
            double over = Math.hypot(dx, dz) - half - 0.5;
            int y = m.y(s.x() + dx, s.z() + dz);
            if (over <= 0 || over > Shaper.MEETS || y == LandMap.NONE || m.cover(s.x() + dx, s.z() + dz) == LandMap.WATER) continue;
            round += Math.max(0, Math.abs(y - s.y()) - Shaper.lift(over));
        }
        return c + round / 5;
    }

    /** Two clearings, one after the other. */
    record Pair(Spot a, Spot b) { }

    /** So much farther aside than ahead may a fork's next clearing lie, seen from where its ways part, and what each block more costs. */
    private static final double ASIDE = 0.8, ACROSS = 8;

    /**
     * What it costs that a fork leads across the land instead of along it. Its three ways leave the parting to the left, straight on and to the right; where the next clearing lies more
     * to a side than ahead, the outer one has no room on its own side and runs over the others, and its sign hangs over another's way (his game, Dec 24: three of eighteen forks).
     */
    static double across(double ahead, double aside) {
        return ACROSS * Math.max(0, Math.abs(aside) - ASIDE * Math.max(0, ahead));
    }

    /**
     * The cheapest chain of clearings going up in x, one for each wish: as far from the one before as it says, on a floor
     * as wide as it says, and with room between the two floors to leave the one by its east and reach the other by its
     * west. spots: the candidates by the half width of their floor. start: where the chain begins (its own wish, the
     * first, is then done), or null to begin near the land's low end. more: how much farther than wished the next may
     * lie. not: pairs that no way joins. digs: what is known already of what a field costs (dig). Shorter than the wishes if the land gives no more.
     */
    static List<Spot> chain(LandMap m, Map<Integer, List<Spot>> spots, List<Trail.Wish> wishes, Spot start, int more, Set<Pair> not, Map<Spot, Double> digs) {
        int n = wishes.size();
        List<List<Spot>> at = new ArrayList<>();
        double[][] cost = new double[n][];
        int[][] from = new int[n][];
        for (int step = 0; step < n; step++) {
            List<Spot> s = step == 0 && start != null ? List.of(start) : new ArrayList<>(spots.get(wishes.get(step).half()));
            if (s.size() > 1) s.sort((a, b) -> a.x() != b.x() ? Integer.compare(a.x(), b.x()) : Integer.compare(a.z(), b.z()));
            at.add(s);
            cost[step] = new double[s.size()];
            from[step] = new int[s.size()];
            Arrays.fill(cost[step], Double.POSITIVE_INFINITY);
        }
        double mid = m.z0 + m.d / 2.0;
        int west = at.getFirst().isEmpty() ? 0 : at.getFirst().getFirst().x();          // the land may begin with nothing
        for (int j = 0; j < at.getFirst().size(); j++) {
            Spot s = at.getFirst().get(j);
            if (start != null || s.x() < west + 40) cost[0][j] = dig(m, s, wishes.getFirst().half()) + Math.abs(s.z() - mid) / 40;
            from[0][j] = -1;
        }
        int reached = 0;
        for (int step = 1; step < n; step++) {
            Trail.Wish w = wishes.get(step);
            List<Spot> next = at.get(step);
            int low = 0;
            for (int i = 0; i < at.get(step - 1).size(); i++) {
                Spot a = at.get(step - 1).get(i);
                while (low < next.size() && next.get(low).x() <= a.x()) low++;
                if (cost[step - 1][i] == Double.POSITIVE_INFINITY) continue;
                for (int j = low; j < next.size(); j++) {
                    Spot b = next.get(j);
                    if (b.x() - a.x() > w.max() + more) break;
                    double dist = Math.hypot(b.x() - a.x(), b.z() - a.z());
                    int floors = wishes.get(step - 1).half() + w.half() + 2 * Trail.GATE;
                    if (dist < w.min() || dist > w.max() + more || b.x() - a.x() < floors + 0.4 * Math.abs(b.z() - a.z())) continue;      // on along the land, not across it
                    double climb = Math.abs(b.y() - a.y()), room = Math.hypot(b.x() - a.x() - floors, b.z() - a.z());
                    if (climb > (more < 40 ? 0.6 * room : room - 1)) continue;                // room to climb between the two floors, and to climb gently wherever the land allows it
                    double c = cost[step - 1][i] + digs.computeIfAbsent(b, q -> dig(m, q, w.half())) + Math.abs(b.z() - mid) / 60 + 2 * Math.max(0, climb - room / 4);
                    if (w.fork()) c += across(b.x() - a.x() - wishes.get(step - 1).half() - Trail.GATE - Trail.PARTING, b.z() - a.z());
                    if (c >= cost[step][j] || !not.isEmpty() && not.contains(new Pair(a, b))) continue;
                    c += straight(m, a, b) + (w.tall() > 0 ? 5 * hidden(m, a, wishes.get(step - 1).half(), b, w.tall()) : 0);
                    if (c >= cost[step][j]) continue;
                    cost[step][j] = c;
                    from[step][j] = i;
                    reached = step;
                }
            }
            if (reached < step) break;
        }
        int best = -1;
        for (int j = 0; j < cost[reached].length; j++) if (cost[reached][j] < Double.POSITIVE_INFINITY && (best < 0 || cost[reached][j] < cost[reached][best])) best = j;
        List<Spot> out = new ArrayList<>();
        for (int step = reached, j = best; step >= 0 && j >= 0; j = from[step][j], step--) out.add(0, at.get(step).get(j));
        return out;
    }

    /**
     * A leg of the road, column by column ({x, z}), and what it needs: steps of more than one block (stairs or a cut),
     * wet columns (planks) and columns with something standing on them (cleared). rise: the greatest single step.
     */
    public record Leg(List<int[]> way, int steep, int wet, int blocked, int rise, double cost) { }

    /** The easiest way on foot with no bends of its own. */
    public static Leg walk(LandMap m, int ax, int az, int bx, int bz, int margin) {
        return walk(m, ax, az, bx, bz, margin, 0, 0, null);
    }

    /**
     * The easiest way on foot between two clearings: A star over the columns, eight ways, within margin blocks of their
     * box. bend: how much dearer the dearest ground is than the cheapest where all is level (0: a straight line); the
     * dear and the cheap lie in patches by the seed, so a road over open ground winds as a trodden one does; ground that is
     * rough within a road's width is dearer than smooth. off: ground to keep off if there is any other. Null: none.
     */
    public static Leg walk(LandMap m, int ax, int az, int bx, int bz, int margin, double bend, long seed, Off off) {
        int x0 = Math.max(m.x0, Math.min(ax, bx) - margin), x1 = Math.min(m.x0 + m.w - 1, Math.max(ax, bx) + margin);
        int side = Shaper.WIDE + 4;                          // what lies beyond the land that was read is not shaped
        int z0 = Math.min(Math.min(az, bz), Math.max(m.z0 + side, Math.min(az, bz) - margin)), z1 = Math.max(Math.max(az, bz), Math.min(m.z0 + m.d - 1 - side, Math.max(az, bz) + margin));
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
                            + 0.35 * m.rough(nx, nz) + (c == LandMap.WATER ? 7 : c == LandMap.BLOCKED ? 4 : c == LandMap.UNKNOWN ? 50 : 0) + (off == null ? 0 : off.at(nx, nz)) + 4 * Math.max(0, BRINK - m.brink(nx, nz));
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
        return leg(m, way, g[goal]);
    }

    /** Ground to keep off: what a column of it costs, 0 where one may go. */
    interface Off {
        double at(int x, int z);
    }

    /** A way with what it needs counted. */
    static Leg leg(LandMap m, List<int[]> way, double cost) {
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
        return new Leg(way, steep, wet, blocked, rise, cost);
    }
}
