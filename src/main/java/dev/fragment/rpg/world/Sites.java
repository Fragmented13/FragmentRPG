package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.world.World;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Noise;
import dev.fragment.rpg.land.Trail;

import java.util.List;

/** What stands on a land's road: the gate's stones, the lights, a stone at every clearing's way out, and something in each clearing. On the land's own thread. */
final class Sites {
    private Sites() { }

    /** A place's own directions: ahead (a unit way) and right of it. */
    record Frame(double x, double z, double fx, double fz) {
        static Frame of(double x, double z, float yaw) {
            return new Frame(x, z, -Math.sin(yaw), -Math.cos(yaw));
        }

        int[] at(double right, double ahead) {
            return new int[]{(int) Math.round(x - fz * right + fx * ahead), (int) Math.round(z + fx * right + fz * ahead)};
        }

        /** The quarter turns that take a prefab's own +z to this frame's ahead. */
        int quarters() {
            return quarters(fx, fz);
        }

        static int quarters(double x, double z) {
            return Math.abs(z) >= Math.abs(x) ? z >= 0 ? 0 : 2 : x >= 0 ? 1 : 3;
        }

        Frame square() {
            int q = quarters();
            return new Frame(x, z, q == 1 ? 1 : q == 3 ? -1 : 0, q == 0 ? 1 : q == 2 ? -1 : 0);
        }
    }

    /** Dresses the whole road of a new land; gives how many things were set. */
    static int road(Realm r) {
        Trail t = r.trail;
        int[] n = new int[1];
        for (int leg = 0; leg < t.legs.size(); leg++) {
            int k = leg;
            for (int[] p : t.beside(leg, r.def.lampEvery(), r.def.lampAside())) light(r, n, r.def.lamps().get(k++ % r.def.lamps().size()), p);
        }
        gate(r, n);
        for (int i = 1; i < t.stops.size(); i++) clearing(r, i, n);
        return n[0];
    }

    private static void light(Realm r, int[] n, String what, int[] p) {
        set(r, n, what, p[0], p[1], Frame.quarters(p[2], p[3]));
    }

    /** A prefab (a path with slashes) or a single block, on the ground at a column. */
    private static void set(Realm r, int[] n, String what, int x, int z, int quarters) {
        int y = r.trail.floor(x, z);
        if (y == LandMap.NONE) return;
        World w = r.world();
        if (what.contains("/")) {
            if (Ground.put(w, what, x, y, z, quarters) != null) n[0]++;
            return;
        }
        BlockSelection s = new BlockSelection();
        Ground.block(s, what, x, y + 1, z, quarters);
        if (s.getBlockCount() == 0) return;
        s.tryFixFiller(true);
        s.place(null, w, null, null);
        n[0]++;
    }

    private static String pick(Realm r, List<String> of, int salt) {
        return of.get((int) (Noise.cell(r.seed(), salt, 77) * of.size()));
    }

    /** The gate: a horseshoe of standing stones, tallest where the road leaves between them, lanterns at their feet. */
    private static void gate(Realm r, int[] n) {
        Clearing g = r.clearings().getFirst();
        int[] m = r.trail.mouth(0);
        Frame out = Frame.of(m[0], m[1], g.yawOut()), all = Frame.of(r.trail.stops.getFirst().x(), r.trail.stops.getFirst().z(), g.yawOut());
        put(r, n, out, r.def.gate().getFirst(), -6, 1, 0);
        put(r, n, out, r.def.gate().getLast(), 6, 1, 0);
        put(r, n, out, r.def.lantern(), -3, -1, 0);
        put(r, n, out, r.def.lantern(), 3, -1, 0);
        double[] angles = {55, -55, 92, -92, 128, -128, 164, -164};
        for (int k = 0; k < angles.length; k++) {
            double a = Math.toRadians(angles[k]), far = Trail.FLOOR + 0.5;
            put(r, n, all, k < 2 ? pick(r, r.def.stones(), k) : r.def.small().get((k + 3) % r.def.small().size()), Math.sin(a) * far, Math.cos(a) * far, k);
        }
    }

    /** Sets a thing at a place of a frame, and where it would stand on the road, as much farther off as it must. */
    private static void put(Realm r, int[] n, Frame f, String what, double right, double ahead, int turn) {
        int q = f.quarters() + turn;
        for (int k = 0; k <= 9; k++) {
            int[] p = right == 0 ? f.at(0, ahead + k) : f.at(right + Math.signum(right) * k, ahead);
            if (k < 9 && onRoad(r, what.contains("/") ? Ground.feet(what, q) : new int[][]{{0, 0}}, p)) continue;
            if (k < 9) set(r, n, what, p[0], p[1], q);
            return;
        }
    }

    private static boolean onRoad(Realm r, int[][] feet, int[] p) {
        for (int[] c : feet) if (r.trodden(p[0] + c[0], p[1] + c[1])) return true;
        return false;
    }

    private static final String TENT = "Monuments/Incidental/Softwood/Tent/Incidental_Softwood_00", LOG = "Trees/Logs/Oak/Moss/Logs_Oak_Moss_001",
            RED = "Trees/Logs/Oak/Mushroom_Cap_Red/Logs_Oak_Mushroom_Cap_Red_00", TRORK = "Npc/Trork/Tent/Trork_Tent_001",
            BONFIRE = "Npc/Trork/Bonfire/Trork_Bonfire_Trork_Bonfire_001", FIRE = "Furniture_Crude_Brazier";

    /** A stone where the road goes on, and one of five scenes. */
    private static void clearing(Realm r, int i, int[] n) {
        Clearing c = r.clearings().get(i);
        LandMap.Spot s = r.trail.stops.get(i);
        boolean last = i == r.trail.stops.size() - 1;
        if (!last) {
            int[] m = r.trail.mouth(i);
            Frame out = Frame.of(m[0], m[1], c.yawOut());
            put(r, n, out, pick(r, r.def.stones(), 10 + i), 5, 0, 0);
            put(r, n, out, r.def.lantern(), 3, -2, 0);
        }
        Frame f = bay(r, i).square();
        switch (last ? 9 : i % 4) {
            case 1 -> {
                put(r, n, f, LOG, -5, 5, 0);
                put(r, n, f, RED + 1, 4, 7, 1);
                put(r, n, f, RED + 3, -1, 7, 0);
            }
            case 2 -> {
                put(r, n, f, TENT + 1, -5, 8, 0);
                put(r, n, f, TENT + 3, 5, 8, 0);
                put(r, n, f, FIRE, 0, 5, 0);
                put(r, n, f, LOG, 0, 8, 0);
            }
            case 3 -> {
                for (int k = 0; k < 5; k++) put(r, n, f, r.def.small().get(k % r.def.small().size()), Math.sin((k - 2) * 0.62) * 7.5, Math.cos((k - 2) * 0.62) * 7.5, k);
            }
            case 0 -> {
                put(r, n, f, TRORK, 4, 9, 0);
                put(r, n, f, BONFIRE, -4, 6, 0);
            }
            default -> {
                for (int k = 0; k < 8; k++) put(r, n, f, k % 2 == 0 ? pick(r, r.def.stones(), 30 + k) : r.def.small().get(k % r.def.small().size()),
                        Math.sin(k * Math.PI / 4 + 0.39) * 8.5, Math.cos(k * Math.PI / 4 + 0.39) * 8.5, k);
                put(r, n, f, FIRE, 0, 1, 0);
            }
        }
    }

    /** The side of a clearing the road leaves free: ahead goes from its middle away from where one comes in and goes out. */
    static Frame bay(Realm r, int i) {
        LandMap.Spot s = r.trail.stops.get(i);
        int[] in = i == 0 ? r.trail.mouth(0) : r.trail.entry(i), out = i == r.trail.stops.size() - 1 ? in : r.trail.mouth(i);
        double ax = in[0] - s.x(), az = in[1] - s.z(), bx = out[0] - s.x(), bz = out[1] - s.z(), la = Math.hypot(ax, az), lb = Math.hypot(bx, bz);
        double x = -(ax / la + bx / lb), z = -(az / la + bz / lb), l = Math.hypot(x, z);
        return l < 0.35 ? new Frame(s.x(), s.z(), -az / la, ax / la) : new Frame(s.x(), s.z(), x / l, z / l);
    }
}
