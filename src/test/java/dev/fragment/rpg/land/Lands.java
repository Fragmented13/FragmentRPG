package dev.fragment.rpg.land;

import java.util.Random;

/** Lands made by hand for the tests: rolling ground, a river across it, a wood, a cliff with one gap. */
public final class Lands {
    private Lands() { }

    /** Rolling ground with a river and a wood whose trees stand some nine blocks apart, and no cliff. */
    public static LandMap wooded(int w, int d, long seed) {
        LandMap m = rolling(-64, 32, w, d, seed);
        Random r = new Random(seed * 7);
        for (int x = 0; x < w; x++) for (int z = 0; z < d; z++) {
            byte c = m.cover(m.x0 + x, m.z0 + z);
            m.put(m.x0 + x, m.z0 + z, m.y(m.x0 + x, m.z0 + z) - (x > 300 && Math.abs(z - 60) > 6 ? 9 : 0), c == LandMap.WATER ? c : r.nextInt(80) == 0 ? LandMap.BLOCKED : LandMap.FREE);
        }
        return m;
    }

    static LandMap rolling(int w, int d, long seed) {
        return rolling(-40, 24, w, d, seed);
    }

    private static LandMap rolling(int x0, int z0, int w, int d, long seed) {
        LandMap m = new LandMap(x0, z0, w, d);
        Random r = new Random(seed);
        double p = r.nextDouble() * 6, q = r.nextDouble() * 6;
        for (int x = 0; x < w; x++) {
            for (int z = 0; z < d; z++) {
                double h = 100 + 5 * Math.sin(x / 37.0 + p) * Math.cos(z / 29.0 + q) + 2.5 * Math.sin(x / 13.0 + q);
                if (x > 300 && Math.abs(z - 60) > 6) h += 9;             // a cliff: one gap, at z 54 to 66
                byte c = Math.abs(x - 180 - 10 * Math.sin(z / 15.0)) < 4 ? LandMap.WATER : r.nextInt(38) == 0 ? LandMap.BLOCKED : LandMap.FREE;
                m.put(m.x0 + x, m.z0 + z, (int) h - (c == LandMap.WATER ? 3 : 0), c);
            }
        }
        return m;
    }
}
