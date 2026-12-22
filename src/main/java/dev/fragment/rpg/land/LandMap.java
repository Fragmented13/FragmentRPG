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

    /** How far each column lies from the nearest VOID one, at most 99; null until edges() was called. */
    private byte[] brink;

    /** Works out where the land ends, from what is read so far. */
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
     * What a square of ground round a column is like and what it takes to make it level: its middle height, its lowest
     * and highest, how many of its columns are wet or have something standing on them, and the blocks to cut and fill.
     */
    public record Spot(int x, int z, int y, int low, int high, int wet, int blocked, int cut, int fill) {
        public int rise() {
            return high - low;
        }

        /** Blocks to move before a fight can stand here; a trunk or a boulder counts as eight. */
        public int work() {
            return cut + fill + 8 * blocked;
        }
    }

    /** The square of 2r + 1 columns round (x, z), or null where the land is not known. */
    public Spot spot(int x, int z, int r) {
        int n = (2 * r + 1) * (2 * r + 1), k = 0, wet = 0, blocked = 0;
        int[] h = new int[n];
        for (int a = x - r; a <= x + r; a++) {
            for (int b = z - r; b <= z + r; b++) {
                if (!in(a, b)) return null;
                int i = i(a, b);
                if (ground[i] == NONE || cover[i] == UNKNOWN) return null;
                h[k++] = ground[i];
                if (cover[i] == WATER) wet++;
                if (cover[i] == BLOCKED) blocked++;
            }
        }
        Arrays.sort(h);
        int m = h[n / 2], cut = 0, fill = 0;
        for (int v : h) {
            if (v > m) cut += v - m;
            else fill += m - v;
        }
        return new Spot(x, z, m, h[0], h[n - 1], wet, blocked, cut, fill);
    }
}
