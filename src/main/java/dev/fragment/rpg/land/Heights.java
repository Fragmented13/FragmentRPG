package dev.fragment.rpg.land;

import java.util.ArrayDeque;
import java.util.Arrays;

/**
 * Heights that hang together: each has a wish, some are held between two bounds, and two that touch may differ by a block
 * at most (two that follow each other along a road by less, where there is room to climb gently). What comes out lies as
 * near to the wishes as that lets it: halfway between the lowest such heights above them all and the highest below.
 */
final class Heights {
    /** Higher than anything. */
    private static final int FAR = 1 << 20;
    private final int[] wish, low, high, over;
    /** The pairs: a, b, and whether one follows the other along a road. */
    private int[] pairs = new int[96];
    private int n;

    Heights(int size) {
        wish = new int[size];
        low = new int[size];
        high = new int[size];
        over = new int[size];
        Arrays.fill(low, -FAR);
        Arrays.fill(over, -FAR);
        Arrays.fill(high, FAR);
    }

    void wish(int k, int y) {
        wish[k] = y;
    }

    /** One of them lies between these two; of several such words the narrowest counts, and where they leave nothing the last. */
    void hold(int k, int from, int to) {
        low[k] = Math.max(low[k], from);
        high[k] = Math.min(high[k], to);
        if (low[k] <= high[k]) return;
        low[k] = from;
        high[k] = to;
    }

    /** One of them lies no lower than this, if the others can be met as well. */
    void over(int k, int y) {
        over[k] = Math.max(over[k], y);
    }

    /** Two that lie side by side. */
    void touch(int a, int b) {
        pair(a, b, 0);
    }

    /** Two that follow each other along a road. */
    void follow(int a, int b) {
        pair(a, b, 1);
    }

    private void pair(int a, int b, int follows) {
        if (n + 3 > pairs.length) pairs = Arrays.copyOf(pairs, 2 * pairs.length);
        pairs[n++] = a;
        pairs[n++] = b;
        pairs[n++] = follows;
    }

    /** The heights if a road may climb so many blocks in so many columns, or null if what is held does not allow it. */
    int[] climbing(int blocks, int columns) {
        return solve(blocks, columns, true, false);
    }

    /** The gentlest that what is held allows: a block in two columns, two in three, a block a column; else as good as it gets, with a step where it must be. */
    int[] gentlest() {
        for (boolean dry : new boolean[]{true, false}) for (int[] c : new int[][]{{1, 2}, {2, 3}, {1, 1}}) {
            int[] y = solve(c[0], c[1], dry, false);
            if (y != null) return y;
        }
        return solve(1, 1, false, true);
    }

    /** Everything in columns-ths of a block. dry: over is minded; any: where there are no such heights, the nearest. */
    private int[] solve(int blocks, int columns, boolean dry, boolean any) {
        int size = wish.length;
        int[] least = low.clone();
        for (int k = 0; dry && k < size; k++) least[k] = Math.max(low[k], over[k]);
        int[] at = new int[size + 1], to = new int[2 * n / 3], by = new int[to.length];
        for (int p = 0; p < n; p += 3) {
            at[pairs[p]]++;
            at[pairs[p + 1]]++;
        }
        for (int k = 0, sum = 0; k <= size; k++) {
            int c = at[k];
            at[k] = sum;
            sum += c;
        }
        int[] fill = at.clone();
        for (int p = 0; p < n; p += 3) {
            int most = pairs[p + 2] == 1 ? blocks : columns;
            to[fill[pairs[p]]] = pairs[p + 1];
            by[fill[pairs[p]]++] = most;
            to[fill[pairs[p + 1]]] = pairs[p];
            by[fill[pairs[p + 1]]++] = most;
        }
        int[] floor = spread(scaled(least, columns), at, to, by, 1), roof = spread(scaled(high, columns), at, to, by, -1);
        for (int k = 0; k < size; k++) if (!any && floor[k] > roof[k]) return null;
        int[] up = spread(scaled(wish, columns), at, to, by, 1), down = spread(scaled(wish, columns), at, to, by, -1), y = new int[size];
        for (int k = 0; k < size; k++) y[k] = Math.floorDiv(Math.max(floor[k], Math.min(roof[k], Math.floorDiv(up[k] + down[k], 2))), columns);
        return y;
    }

    private static int[] scaled(int[] h, int by) {
        int[] out = h.clone();
        for (int k = 0; k < out.length; k++) out[k] *= by;
        return out;
    }

    /** sign 1: raises each to where every other lets it lie no lower; -1: lowers each to where every other lets it lie no higher. */
    private static int[] spread(int[] h, int[] at, int[] to, int[] by, int sign) {
        ArrayDeque<Integer> open = new ArrayDeque<>();
        for (int k = 0; k < h.length; k++) open.add(k);
        boolean[] waits = new boolean[h.length];
        Arrays.fill(waits, true);
        while (!open.isEmpty()) {
            int k = open.poll();
            waits[k] = false;
            for (int e = at[k]; e < at[k + 1]; e++) {
                int may = h[k] - sign * by[e];
                if (sign * (may - h[to[e]]) <= 0) continue;
                h[to[e]] = may;
                if (!waits[to[e]]) open.add(to[e]);
                waits[to[e]] = true;
            }
        }
        return h;
    }
}
