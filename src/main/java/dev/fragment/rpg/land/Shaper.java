package dev.fragment.rpg.land;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Earthworks, as heights only: what the ground should be for a level field and for a road. Whatever is moved, the land
 * meets it softly: round a field it may rise or fall a block every two columns, beside a road a block a column. The world
 * side writes the blocks.
 */
public final class Shaper {
    private Shaper() { }

    /** A road is level across, so many blocks from its middle to either edge (seven wide), and one more is kept free of anything that stands. */
    public static final int WIDE = 3;
    /** How far a column may lie from the middle of a road and still belong to it, and to the strip beside it that is kept free. */
    static double edge(int wide) {
        return wide + 0.4;
    }
    /** So many columns round a field, and beside a road, the land is brought to meet them; what is higher beyond stands far enough off. */
    static final int MEETS = 16, BANK = 8;

    /** The wanted height of every column of a map (LandMap.NONE: leave it), and which columns are road or floor. */
    public static final class Plan {
        public final LandMap m;
        public final short[] want;
        public final byte[] mark;
        /** What has been written into the world so far (the world side keeps it here): the height, and mark + 8 * worn + 1; 0 where nothing was. */
        public final short[] wrote;
        public final byte[] wroteAs;
        /** The height of the ground where a tree was taken away with its roots (NONE elsewhere). Kept here and not in the map: a road is searched on the land as it grew. */
        public final short[] healed;
        /** The height a drawn place gave a column (Lie), NONE elsewhere: it counts before all others until the place is taken away. */
        final short[] drawn;
        /** The cells of what we set down that is made of the same wood and leaves as a tree (Patch.key): nobody fells it. */
        final Set<Long> ours;
        /** NOTHING; FLOOR: a level field; RIM: land that was moved to meet a field or a road; ROAD; BRIDGE: a road over water. */
        public static final byte NOTHING = 0, FLOOR = 1, RIM = 2, ROAD = 3, BRIDGE = 4;

        public Plan(LandMap m) {
            this(m, null);
        }

        /** An empty plan for the same land that knows what an earlier one has written into it. */
        Plan(LandMap m, Plan before) {
            this.m = m;
            want = new short[m.ground.length];
            mark = new byte[want.length];
            wrote = before == null ? new short[want.length] : before.wrote;
            wroteAs = before == null ? new byte[want.length] : before.wroteAs;
            healed = before == null ? new short[want.length] : before.healed;
            ours = before == null ? new HashSet<>() : before.ours;
            drawn = before == null ? new short[want.length] : before.drawn;
            if (before == null) Arrays.fill(drawn, LandMap.NONE);
            if (before == null) Arrays.fill(healed, LandMap.NONE);
            Arrays.fill(want, LandMap.NONE);
        }

        /** The height a column has by this plan so far. */
        int is(int i) {
            return want[i] != LandMap.NONE ? want[i] : m.ground[i];
        }

        public int[] work() {
            int cut = 0, fill = 0, columns = 0;
            for (int i = 0; i < want.length; i++) {
                if (want[i] == LandMap.NONE) continue;
                columns++;
                int d = want[i] - m.ground[i];
                if (d > 0) fill += d;
                else cut -= d;
            }
            return new int[]{columns, cut, fill};
        }
    }

    /** A level place: its middle, the y of its ground, how many blocks it reaches, and over how many more the land meets it. */
    record Field(int x, int z, int y, int half, int rim) {
        /** How far a column lies beyond its edge. */
        double over(int cx, int cz) {
            return Math.hypot(cx - x, cz - z) - half - 0.5;
        }
    }

    /** How far the ground may lie above or below a field so many columns beyond its edge. */
    static int lift(double over) {
        return over <= 0 ? 0 : over <= 6 ? (int) Math.ceil(over / 2) : 3 + (int) Math.ceil(over - 6);
    }

    /** Levels a field and brings the land round it to meet it, wherever no other field of all is nearer. */
    static void field(Plan p, Field f, List<Field> all) {
        int far = f.half + f.rim + 1;
        for (int x = f.x - far; x <= f.x + far; x++) {
            next:
            for (int z = f.z - far; z <= f.z + far; z++) {
                int y = p.m.y(x, z);
                double over = f.over(x, z);
                if (y == LandMap.NONE || over > f.rim) continue;
                int i = p.m.i(x, z);
                if (over <= 0) {
                    p.want[i] = (short) f.y;
                    p.mark[i] = Plan.FLOOR;
                    for (int o : beside(p.m, i)) if (p.m.cover[o] == LandMap.WATER && p.m.ground[o] > f.y && f.over(p.m.x0 + o % p.m.w, p.m.z0 + o / p.m.w) > 0) {
                        p.want[o] = p.m.ground[o];                                                       // water that stands higher beside it is dammed
                        p.mark[o] = Plan.RIM;
                    }
                    continue;
                }
                if (p.mark[i] == Plan.FLOOR || p.m.cover(x, z) == LandMap.WATER) continue;                // a bank stays a bank
                for (Field o : all) if (o != f && o.over(x, z) < over) continue next;
                int may = lift(over), to = Math.max(water(p.m, i), Math.max(f.y - may, Math.min(f.y + may, y)));      // and what holds water still holds it
                p.want[i] = to == y ? LandMap.NONE : (short) to;                                       // where the land lies well it is left alone, and so are its trees
                p.mark[i] = to == y ? Plan.NOTHING : Plan.RIM;
            }
        }
    }

    /** The highest water that stands beside a column, or NONE: ground cut lower than that would let it run. */
    private static int water(LandMap m, int i) {
        int y = LandMap.NONE;
        for (int o : beside(m, i)) if (m.cover[o] == LandMap.WATER) y = Math.max(y, m.ground[o]);
        return y;
    }

    /** So near a field no step is higher than one block. */
    static final int SOFT = 8;

    /** So much of a hill is taken at most to see over it. */
    static final int BROW = 5;

    /**
     * Takes the brow off a hill that hides the next clearing: along the line from the eyes of one who leaves a field to a
     * point over the next, no land stands into the line; to either side it rises again a block a column. Gives how many
     * blocks deep it is cut at the deepest, 0 where the view is free, and cuts nothing where that would be more than BROW.
     * dry: only looks.
     */
    static int brow(Plan p, double[] eye, double[] to, boolean dry) {
        double dx = to[0] - eye[0], dz = to[2] - eye[2], far = Math.hypot(dx, dz);
        int most = 0;
        for (int k = 1; k < far - 6; k++) {
            int x = (int) Math.floor(eye[0] + dx * k / far), z = (int) Math.floor(eye[2] + dz * k / far);
            if (p.m.y(x, z) == LandMap.NONE || p.m.cover(x, z) == LandMap.WATER) continue;
            int i = p.m.i(x, z);
            most = Math.max(most, p.is(i) - line(eye, to, k / far));
        }
        if (dry || most <= 0 || most > BROW) return most;
        int wide = BROW + 3;
        for (int z = (int) Math.floor(Math.min(eye[2], to[2])) - wide; z <= Math.max(eye[2], to[2]) + wide; z++) for (int x = (int) Math.floor(Math.min(eye[0], to[0])) - wide; x <= Math.max(eye[0], to[0]) + wide; x++) {
            double px = x + 0.5 - eye[0], pz = z + 0.5 - eye[2], along = (px * dx + pz * dz) / far, aside = Math.abs(px * dz - pz * dx) / far;
            if (along < 1 || along > far - 4 || aside > wide || p.m.y(x, z) == LandMap.NONE || p.m.cover(x, z) == LandMap.WATER) continue;
            int i = p.m.i(x, z), may = line(eye, to, along / far) + (int) Math.max(0, Math.ceil(aside - 2));
            if (firm(p, i) || p.is(i) <= may) continue;
            p.want[i] = (short) may;
            p.mark[i] = Plan.RIM;
        }
        return most;
    }

    /** The highest ground block that stays under a line of sight, so far along it (0 to 1). */
    private static int line(double[] eye, double[] to, double along) {
        return (int) Math.floor(eye[1] + (to[1] - eye[1]) * along - 1.5);
    }

    /** Leaves no step over one block in the land that lies within SOFT columns of a field, where a road or another field comes through it. The field, the roads and what is wet stay as they are. */
    static void soften(Plan p, Field f) {
        int far = f.half + SOFT + 1;
        List<Integer> ring = new ArrayList<>();
        Map<Integer, Integer> at = new HashMap<>();
        for (int z = f.z - far; z <= f.z + far; z++) for (int x = f.x - far; x <= f.x + far; x++) {
            double over = f.over(x, z);
            if (over <= 0 || over > SOFT || !p.m.in(x, z)) continue;
            int i = p.m.i(x, z);
            if (firm(p, i) || p.m.ground[i] == LandMap.NONE || p.m.cover[i] == LandMap.WATER) continue;
            at.put(i, ring.size());
            ring.add(i);
        }
        Heights h = new Heights(ring.size());
        for (int k = 0; k < ring.size(); k++) {
            int i = ring.get(k);
            h.wish(k, p.is(i));
            for (int o : beside(p.m, i)) {
                Integer other = at.get(o);
                if (other == null && firm(p, o)) h.hold(k, p.want[o] - 1, p.want[o] + 1);
                else if (other != null && other > k) h.touch(k, other);
            }
        }
        int[] y = h.gentlest();
        for (int k = 0; k < y.length; k++) {
            int i = ring.get(k);
            if (y[k] == p.is(i)) continue;
            p.want[i] = (short) y[k];
            p.mark[i] = Plan.RIM;
        }
    }

    /** The columns to the four sides of one. */
    static int[] beside(LandMap m, int i) {
        int x = i % m.w, z = i / m.w, n = 0;
        int[] out = new int[(x > 0 ? 1 : 0) + (x < m.w - 1 ? 1 : 0) + (z > 0 ? 1 : 0) + (z < m.d - 1 ? 1 : 0)];
        if (x > 0) out[n++] = i - 1;
        if (x < m.w - 1) out[n++] = i + 1;
        if (z > 0) out[n++] = i - m.w;
        if (z < m.d - 1) out[n] = i + m.w;
        return out;
    }

    private static boolean firm(Plan p, int i) {
        return p.mark[i] == Plan.FLOOR || p.mark[i] >= Plan.ROAD;
    }

    /** For every column within reach of a way, how far it lies from its middle and which of the way's columns is nearest, by the column's index. */
    static Map<Integer, double[]> along(LandMap m, List<int[]> way, double reach) {
        Map<Integer, double[]> out = new HashMap<>();
        int far = (int) Math.ceil(reach);
        for (int k = 0; k < way.size(); k++) {
            int[] c = way.get(k);
            for (int dx = -far; dx <= far; dx++) for (int dz = -far; dz <= far; dz++) {
                double d = Math.hypot(dx, dz);
                if (d > reach || !m.in(c[0] + dx, c[1] + dz)) continue;
                int i = m.i(c[0] + dx, c[1] + dz);
                double[] was = out.get(i);
                if (was == null || d < was[0]) out.put(i, new double[]{d, k});
            }
        }
        return out;
    }

    /**
     * The roads of one leg, all of them at once, each so many blocks wide to either side of its middle and level across:
     * they follow the lie of the land, a block in two columns where there is room to climb so gently, and never more than
     * one block a column; nor is there a step over one block where two pieces of them lie side by side, in a bend or where
     * a fork's ways part, or beside a field. A wet column is a bridge. The land beside them is brought to meet them, a
     * block a column, after a strip that lies as the road does. startY, endY: where the first of them begins and ends.
     */
    static void roads(Plan p, List<List<int[]>> ways, int[] wide, int startY, int endY, List<Field> fields) {
        LandMap m = p.m;
        int size = 0;
        int[] first = new int[ways.size()];
        Map<Integer, double[]> near = new HashMap<>();                       // by column: how far beyond the edge of the nearest road it lies, and which of all their columns that is
        for (int r = 0; r < first.length; r++) {
            first[r] = size;
            for (Map.Entry<Integer, double[]> e : along(m, ways.get(r), edge(wide[r]) + BANK).entrySet()) {
                double over = e.getValue()[0] - edge(wide[r]);
                double[] was = near.get(e.getKey());
                if (was == null || over < was[0]) near.put(e.getKey(), new double[]{over, size + e.getValue()[1]});
            }
            size += ways.get(r).size();
        }
        Heights h = new Heights(size);
        for (int r = 0; r < first.length; r++) {
            List<int[]> way = ways.get(r);
            int n = way.size();
            int[] lie = new int[n];
            for (int k = 0; k < n; k++) lie[k] = middle(p, way.get(k)[0], way.get(k)[1], wide[r]);
            for (int k = 0; k < n; k++) {
                int sum = 0, of = 0;
                for (int j = Math.max(0, k - 4); j <= Math.min(n - 1, k + 4); j++) {
                    sum += lie[j];
                    of++;
                }
                h.wish(first[r] + k, Math.round(sum / (float) of));
                if (k > 0) h.follow(first[r] + k - 1, first[r] + k);
            }
        }
        List<Integer> own = new ArrayList<>();
        Set<Long> known = new HashSet<>();
        for (Map.Entry<Integer, double[]> e : near.entrySet()) {
            int i = e.getKey(), k = (int) e.getValue()[1];
            if (e.getValue()[0] > 0 || m.ground[i] == LandMap.NONE || firm(p, i)) continue;
            own.add(i);
            int x = m.x0 + i % m.w, z = m.z0 + i / m.w, wet = Math.max(m.cover[i] == LandMap.WATER ? m.ground[i] : LandMap.NONE, water(m, i));
            if (wet != LandMap.NONE) h.over(k, wet);                    // over water, and not lower than what stands beside it
            for (Field f : fields) {                                          // near a field a road lies no higher or lower than the land beside it can follow
                double off = f.over(x, z);
                if (off <= SOFT) h.hold(k, f.y - (int) Math.ceil(off), f.y + (int) Math.ceil(off));
            }
            for (int o : beside(m, i)) {
                double[] other = near.get(o);
                int q = other == null ? k : (int) other[1];
                if (firm(p, o)) h.hold(k, p.want[o] - 1, p.want[o] + 1);
                else if (o > i && q != k && other[0] <= 0 && m.ground[o] != LandMap.NONE && known.add((long) Math.min(k, q) * size + Math.max(k, q))) h.touch(k, q);
            }
        }
        for (int r = 0; r < first.length; r++) for (int k = 0; k < ways.get(r).size(); k++) {
            int i = m.i(ways.get(r).get(k)[0], ways.get(r).get(k)[1]);
            if (firm(p, i)) h.hold(first[r] + k, p.want[i], p.want[i]);
        }
        h.hold(0, startY, startY);
        h.hold(ways.getFirst().size() - 1, endY, endY);
        int[] y = h.gentlest();
        for (int i : own) {
            p.want[i] = (short) y[(int) near.get(i)[1]];
            p.mark[i] = m.cover[i] == LandMap.WATER ? Plan.BRIDGE : Plan.ROAD;
        }
        for (Map.Entry<Integer, double[]> e : near.entrySet()) {
            int i = e.getKey();
            double over = e.getValue()[0];
            if (over <= 0 || firm(p, i) || m.ground[i] == LandMap.NONE || m.cover[i] == LandMap.WATER) continue;
            int to = y[(int) e.getValue()[1]], may = over <= 1 ? 0 : (int) Math.ceil(over - 1), is = p.is(i), now = Math.max(to - may, Math.min(to + may, is));
            if (now == is && over > 1) continue;                              // the strip beside a road is always cleared
            p.want[i] = (short) now;
            p.mark[i] = Plan.RIM;
        }
    }

    /** The middle one of the heights within r blocks of a column, as the plan has them so far. */
    private static int middle(Plan p, int x, int z, int r) {
        int[] h = new int[(2 * r + 1) * (2 * r + 1)];
        int n = 0;
        for (int a = -r; a <= r; a++) for (int c = -r; c <= r; c++) {
            if (a * a + c * c > r * r + 1 || p.m.y(x + a, z + c) == LandMap.NONE) continue;
            h[n++] = p.is(p.m.i(x + a, z + c));
        }
        if (n == 0) return p.m.y(x, z);
        Arrays.sort(h, 0, n);
        return h[n / 2];
    }
}
