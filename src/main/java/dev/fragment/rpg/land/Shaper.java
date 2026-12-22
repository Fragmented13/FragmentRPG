package dev.fragment.rpg.land;

import java.util.List;

/** Earthworks, as heights only: what the ground should be for a fight's floor and for a road. The world side writes the blocks. */
public final class Shaper {
    private Shaper() { }

    /** The wanted height of every column of a map (LandMap.NONE: leave it), and which columns are road or floor. */
    public static final class Plan {
        public final LandMap m;
        public final short[] want;
        public final byte[] mark;
        /** The columns a foot walks on along the middle of a road: no later road changes their height. */
        final boolean[] walked;
        /** What has been written into the world so far (the world side keeps it here): the height, and mark + 8 * worn + 1; 0 where nothing was. */
        public final short[] wrote;
        public final byte[] wroteAs;
        /** The height of the ground where a tree was taken away with its roots (NONE elsewhere). Kept here and not in the map: a road is searched on the land as it grew. */
        public final short[] healed;
        public static final byte NOTHING = 0, FLOOR = 1, EDGE = 2, ROAD = 3, BRIDGE = 4;

        public Plan(LandMap m) {
            this(m, null);
        }

        /** An empty plan for the same land that knows what an earlier one has written into it. */
        Plan(LandMap m, Plan before) {
            this.m = m;
            want = new short[m.ground.length];
            mark = new byte[want.length];
            walked = new boolean[want.length];
            wrote = before == null ? new short[want.length] : before.wrote;
            wroteAs = before == null ? new byte[want.length] : before.wroteAs;
            healed = before == null ? new short[want.length] : before.healed;
            if (before == null) java.util.Arrays.fill(healed, LandMap.NONE);
            java.util.Arrays.fill(want, LandMap.NONE);
        }

        void put(int x, int z, int y, byte k) {
            if (!m.in(x, z)) return;
            int i = m.i(x, z);
            if (mark[i] == FLOOR || mark[i] >= ROAD && k == EDGE || walked[i]) return;
            want[i] = (short) y;
            mark[i] = k;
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

    /** A round level floor of radius r at the spot's own height, easing into the land over the next few columns. */
    public static void floor(Plan p, LandMap.Spot s, int r, int ease) {
        for (int x = s.x() - r - ease; x <= s.x() + r + ease; x++) {
            for (int z = s.z() - r - ease; z <= s.z() + r + ease; z++) {
                double d = Math.hypot(x - s.x(), z - s.z());
                int y = p.m.y(x, z);
                if (y == LandMap.NONE || d > r + ease || d > r + 0.5 && p.m.cover(x, z) == LandMap.WATER) continue;      // a bank stays a bank
                if (d <= r + 0.5) p.put(x, z, s.y(), Plan.FLOOR);
                else p.put(x, z, (int) Math.round(s.y() + (y - s.y()) * (d - r) / (ease + 1.0)), Plan.EDGE);
            }
        }
    }

    /** Where the eye of a fight goes at most, seen from the middle of its floor: so far south, so far west, so high; and how far from the middle the room it looks at reaches south, and to either side (world.Dresser has the same shot). */
    static final double EYE_R = 18.1, EYE_A = -4.54, EYE_U = 12.4, SEATS_R = 6.2, SEATS_A = 9.7;

    /** The highest ground a column may have for the eye of a fight to see over it, seen from the floor's own height; or a very high one where it does not stand in the way. */
    static int under(int right, int ahead) {
        double s = (right - SEATS_R) / (EYE_R - SEATS_R);
        if (s <= 0 || s > 1.12 || Math.abs(ahead - EYE_A * s) > SEATS_A * Math.max(0, 1 - s) + 1.5) return 1 << 20;
        return Math.max(0, (int) Math.floor(EYE_U * Math.min(1, s)) - 1);
    }

    /** How much of a hill stands south of a floor between it and the eye that looks at a fight on it, in blocks. */
    static int hill(LandMap m, int x, int z, int y) {
        int n = 0;
        for (int r = (int) SEATS_R; r <= EYE_R + 2; r++) for (int a = -(int) SEATS_A - 2; a <= SEATS_A + 2; a++) {
            int g = m.y(x + a, z + r);
            if (g != LandMap.NONE) n += Math.max(0, g - y - under(r, a));
        }
        return n;
    }

    /** How many columns to either side a road that is cut into the land has sloping banks. */
    static final int BANK = 7;

    /** The land beside a way does not stand up like a wall where the road was cut into it: it rises from the road's edge by a block a column. */
    static void banks(Plan p, List<int[]> way) {
        LandMap m = p.m;
        for (int[] c : way) {
            int h = p.want[m.i(c[0], c[1])];
            for (int dx = -BANK - 1; dx <= BANK + 1; dx++) for (int dz = -BANK - 1; dz <= BANK + 1; dz++) {
                int x = c[0] + dx, z = c[1] + dz;
                if (!m.in(x, z) || m.y(x, z) == LandMap.NONE || m.cover(x, z) == LandMap.WATER) continue;
                double far = Math.hypot(dx, dz) - 1;                          // from the road's edge, which is a block from its middle
                int i = m.i(x, z), may = h + (int) Math.ceil(far), is = p.want[i] != LandMap.NONE ? p.want[i] : m.ground[i];
                if (far <= 0.5 || far > BANK || is <= may || p.mark[i] == Plan.FLOOR || p.mark[i] >= Plan.ROAD) continue;
                p.want[i] = (short) may;
                p.mark[i] = Plan.EDGE;
            }
        }
    }

    /** Takes that hill down to a slope the eye sees over. */
    static void slope(Plan p, LandMap.Spot s) {
        for (int r = (int) SEATS_R; r <= EYE_R + 2; r++) for (int a = -(int) SEATS_A - 2; a <= SEATS_A + 2; a++) {
            int x = s.x() + a, z = s.z() + r;
            if (!p.m.in(x, z) || p.m.y(x, z) == LandMap.NONE) continue;
            int i = p.m.i(x, z), is = p.want[i] != LandMap.NONE ? p.want[i] : p.m.ground[i], may = s.y() + under(r, a);
            if (is <= may || p.mark[i] == Plan.FLOOR || p.mark[i] >= Plan.ROAD) continue;
            p.want[i] = (short) may;
            p.mark[i] = Plan.EDGE;
        }
    }

    /**
     * A road three wide along a leg: its heights follow the land but never step more than one block from a column to the
     * next, whatever the ground does; what is fixed (its ends, a floor, a road laid before) keeps its height as long as
     * the way between leaves room to climb. A wet column is a bridge. The middle of the way is written last, so that
     * widening it never lifts the column a foot stands on; nor does it change the middle of a road laid before.
     */
    public static void road(Plan p, List<int[]> way, int startY, int endY) {
        int n = way.size();
        int[] h = new int[n];
        boolean[] fixed = new boolean[n];
        java.util.Set<Long> mid = new java.util.HashSet<>();
        for (int k = 0; k < n; k++) {
            int x = way.get(k)[0], z = way.get(k)[1], i = p.m.i(x, z);
            fixed[k] = k == 0 || k == n - 1 || p.mark[i] == Plan.FLOOR || p.mark[i] >= Plan.ROAD;
            h[k] = k == 0 ? startY : k == n - 1 ? endY : fixed[k] ? p.want[i] : p.m.y(x, z);
            mid.add(key(x, z));
        }
        int[] y = ease(h, fixed);
        for (int pass = 0; pass < 2; pass++) {
            for (int k = 0; k < n; k++) {
                int x = way.get(k)[0], z = way.get(k)[1];
                if (pass == 1) lay(p, x, z, y[k]);
                else for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) if (!mid.contains(key(x + d[0], z + d[1]))) lay(p, x + d[0], z + d[1], y[k]);
            }
        }
        for (int[] c : way) p.walked[p.m.i(c[0], c[1])] = true;
    }

    private static long key(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }

    private static void lay(Plan p, int x, int z, int y) {
        p.put(x, z, y, p.m.cover(x, z) == LandMap.WATER ? Plan.BRIDGE : Plan.ROAD);
    }

    /**
     * The heights nearest the wanted ones that never change by more than one from one to the next: halfway between the
     * lowest such line above them all and the highest below, held between the lines the fixed ones allow.
     */
    static int[] ease(int[] h, boolean[] fixed) {
        int n = h.length, far = 1 << 20;
        int[] up = h.clone(), down = h.clone(), roof = new int[n], floor = new int[n], y = new int[n];
        for (int k = 0; k < n; k++) {
            roof[k] = fixed[k] ? h[k] : far;
            floor[k] = fixed[k] ? h[k] : -far;
        }
        for (int k = 1; k < n; k++) {
            up[k] = Math.max(up[k], up[k - 1] - 1);
            down[k] = Math.min(down[k], down[k - 1] + 1);
            roof[k] = Math.min(roof[k], roof[k - 1] + 1);
            floor[k] = Math.max(floor[k], floor[k - 1] - 1);
        }
        for (int k = n - 2; k >= 0; k--) {
            up[k] = Math.max(up[k], up[k + 1] - 1);
            down[k] = Math.min(down[k], down[k + 1] + 1);
            roof[k] = Math.min(roof[k], roof[k + 1] + 1);
            floor[k] = Math.max(floor[k], floor[k + 1] - 1);
        }
        for (int k = 0; k < n; k++) y[k] = Math.max(floor[k], Math.min(roof[k], Math.floorDiv(up[k] + down[k], 2)));
        return y;
    }
}
