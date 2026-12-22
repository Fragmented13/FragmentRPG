package dev.fragment.rpg.land;

import java.util.Arrays;

/**
 * The ground of a stretch of land, read once from its blocks: for every column the height of its walkable top, and
 * whether water or something solid stands on it. Plain geometry, so a test can build one by hand; x and z are the
 * world's, a height is the y of the ground block itself (feet stand at y + 1).
 */
public final class LandMap {
    public static final short NONE = Short.MIN_VALUE;
    /** VOID: read, and there is no ground in it at all: the land ends there. UNKNOWN: not read yet. */
    public static final byte FREE = 0, WATER = 1, BLOCKED = 2, UNKNOWN = 3, VOID = 4;

    public final int x0, z0, w, d;
    public final short[] ground;
    public final byte[] cover;

    public LandMap(int x0, int z0, int w, int d) {
        this.x0 = x0;
        this.z0 = z0;
        this.w = w;
        this.d = d;
        ground = new short[w * d];
        cover = new byte[w * d];
        Arrays.fill(ground, NONE);
        Arrays.fill(cover, UNKNOWN);
    }

    /** A part of this map as it is now, on its own: what lies round it is not known there. */
    public LandMap part(int x, int z, int w, int d) {
        LandMap m = new LandMap(x, z, w, d);
        for (int c = z; c < z + d; c++) for (int a = x; a < x + w; a++) if (in(a, c)) m.put(a, c, y(a, c), cover(a, c));
        return m;
    }

    /** How far each column lies from the nearest VOID one, at most 99; null until edges() was called. */
    private byte[] brink;

    /** Works out where the land ends and how rough it is, from what is read so far. */
    public void edges() {
        byte[] b = new byte[w * d];
        for (int i = 0; i < b.length; i++) b[i] = (byte) (cover[i] == VOID ? 0 : 99);
        for (int z = 0; z < d; z++) for (int x = 0; x < w; x++) {
            int i = z * w + x, n = b[i];
            if (x > 0) n = Math.min(n, b[i - 1] + 1);
            if (z > 0) n = Math.min(n, b[i - w] + 1);
            b[i] = (byte) n;
        }
        for (int z = d - 1; z >= 0; z--) for (int x = w - 1; x >= 0; x--) {
            int i = z * w + x, n = b[i];
            if (x < w - 1) n = Math.min(n, b[i + 1] + 1);
            if (z < d - 1) n = Math.min(n, b[i + w] + 1);
            b[i] = (byte) n;
        }
        brink = b;
        byte[] r = new byte[w * d];
        for (int z = 0; z < d; z++) for (int x = 0; x < w; x++) {
            int lo = Integer.MAX_VALUE, hi = Integer.MIN_VALUE;
            for (int c = Math.max(0, z - 3); c <= Math.min(d - 1, z + 3); c++) for (int a = Math.max(0, x - 3); a <= Math.min(w - 1, x + 3); a++) {
                int g = ground[c * w + a];
                if (g == NONE) continue;
                lo = Math.min(lo, g);
                hi = Math.max(hi, g);
            }
            r[z * w + x] = (byte) Math.min(99, hi < lo ? 99 : hi - lo);
        }
        rough = r;
    }

    /** How much the ground rises and falls within three blocks of each column; null until edges() was called. */
    private byte[] rough;

    int rough(int x, int z) {
        return rough == null || !in(x, z) ? 0 : rough[i(x, z)];
    }

    /** Steps from a column to where the land ends, 99 for far or not known. */
    public int brink(int x, int z) {
        return brink == null || !in(x, z) ? 99 : brink[i(x, z)];
    }

    public boolean in(int x, int z) {
        return x >= x0 && z >= z0 && x < x0 + w && z < z0 + d;
    }

    public int i(int x, int z) {
        return (z - z0) * w + (x - x0);
    }

    public void put(int x, int z, int y, byte cover) {
        int i = i(x, z);
        ground[i] = (short) y;
        this.cover[i] = cover;
    }

    public int y(int x, int z) {
        return in(x, z) ? ground[i(x, z)] : NONE;
    }

    public byte cover(int x, int z) {
        return in(x, z) ? cover[i(x, z)] : UNKNOWN;
    }

    /**
     * What a round piece of ground is like and what it takes to make it level: its middle height, its lowest and highest,
     * how many of its columns are wet or have something standing on them, and the blocks to cut and fill.
     */
    public record Spot(int x, int z, int y, int low, int high, int wet, int blocked, int cut, int fill) {
        public int rise() {
            return high - low;
        }

        /** What it costs to stand here instead of on a meadow: every block that must be moved, trees at a few each. */
        double work() {
            return cut + fill + 2.0 * blocked;
        }
    }

    /** The columns within r blocks of (x, z), or null where the land is not known. */
    public Spot spot(int x, int z, int r) {
        int k = 0, wet = 0, blocked = 0;
        int[] h = new int[(2 * r + 1) * (2 * r + 1)];
        for (int a = -r; a <= r; a++) {
            for (int b = -r; b <= r; b++) {
                if (a * a + b * b > r * r + r) continue;
                if (!in(x + a, z + b)) return null;
                int i = i(x + a, z + b);
                if (ground[i] == NONE || cover[i] == UNKNOWN) return null;
                h[k++] = ground[i];
                if (cover[i] == WATER) wet++;
                if (cover[i] == BLOCKED) blocked++;
            }
        }
        Arrays.sort(h, 0, k);
        int m = h[k / 2], cut = 0, fill = 0;
        for (int q = 0; q < k; q++) {
            if (h[q] > m) cut += h[q] - m;
            else fill += m - h[q];
        }
        return new Spot(x, z, m, h[0], h[k - 1], wet, blocked, cut, fill);
    }
}
