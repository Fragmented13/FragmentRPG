package dev.fragment.rpg.land;

import java.util.Arrays;

/** The land seen from its road: how far any column lies from it, and which piece of the road is nearest. Made once a road is found. */
public final class Corridor {
    private final Trail t;
    private final LandMap m;
    /** For every column the index of the road's nearest column. */
    private final int[] near;

    public Corridor(Trail t) {
        this.t = t;
        this.m = t.map;
        near = new int[m.w * m.d];
        Arrays.fill(near, -1);
        for (RoadFinder.Leg l : t.legs) for (int[] p : l.way()) near[m.i(p[0], p[1])] = m.i(p[0], p[1]);
        for (java.util.List<RoadFinder.Leg> o : t.ways.values()) for (RoadFinder.Leg l : o) for (int[] p : l.way()) near[m.i(p[0], p[1])] = m.i(p[0], p[1]);
        // each column asks its neighbours for their nearest: down the land and back up it, both ways across
        for (int pass = 0; pass < 2; pass++) {
            for (int z = 0; z < m.d; z++) {
                for (int x = 0; x < m.w; x++) ask(x, z, -1, 0, 0, -1, -1, -1, 1, -1);
                for (int x = m.w - 1; x >= 0; x--) ask(x, z, 1, 0);
            }
            for (int z = m.d - 1; z >= 0; z--) {
                for (int x = m.w - 1; x >= 0; x--) ask(x, z, 1, 0, 0, 1, 1, 1, -1, 1);
                for (int x = 0; x < m.w; x++) ask(x, z, -1, 0);
            }
        }
    }

    private void ask(int x, int z, int... from) {
        int i = z * m.w + x;
        for (int k = 0; k < from.length; k += 2) {
            int a = x + from[k], b = z + from[k + 1];
            if (a < 0 || b < 0 || a >= m.w || b >= m.d) continue;
            int n = near[b * m.w + a];
            if (n >= 0 && (near[i] < 0 || far(x, z, n) < far(x, z, near[i]))) near[i] = n;
        }
    }

    private int far(int x, int z, int n) {
        int dx = x - n % m.w, dz = z - n / m.w;
        return dx * dx + dz * dz;
    }

    /** The road's nearest column, {x, y of its ground block, z}; seen from outside the map as from its edge. */
    public int[] back(double x, double z) {
        int a = Math.max(0, Math.min(m.w - 1, (int) Math.floor(x) - m.x0)), b = Math.max(0, Math.min(m.d - 1, (int) Math.floor(z) - m.z0)), n = near[b * m.w + a];
        int rx = n % m.w + m.x0, rz = n / m.w + m.z0;
        return new int[]{rx, t.floor(rx, rz), rz};
    }

    /** How far a place lies from the road, in blocks. */
    public double away(double x, double z) {
        int[] p = back(x, z);
        return Math.hypot(x - p[0] - 0.5, z - p[2] - 0.5);
    }

    /** Whose level floor a place is on: a clearing's index, or -1. */
    public int clearing(double x, double z) {
        for (int i = 0; i < t.stops.size(); i++) if (Math.hypot(x - t.stops.get(i).x() - 0.5, z - t.stops.get(i).z() - 0.5) <= t.half(i)) return i;
        return -1;
    }
}
