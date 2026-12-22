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
        public static final byte NOTHING = 0, FLOOR = 1, EDGE = 2, ROAD = 3, BRIDGE = 4;

        public Plan(LandMap m) {
            this.m = m;
            want = new short[m.ground.length];
            mark = new byte[want.length];
            walked = new boolean[want.length];
            wrote = new short[want.length];
            wroteAs = new byte[want.length];
            java.util.Arrays.fill(want, LandMap.NONE);
        }

        /** The same plan again, to try something on. */
        Plan copy() {
            Plan p = new Plan(m);
            System.arraycopy(want, 0, p.want, 0, want.length);
            System.arraycopy(mark, 0, p.mark, 0, mark.length);
            System.arraycopy(walked, 0, p.walked, 0, walked.length);
            return p;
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
