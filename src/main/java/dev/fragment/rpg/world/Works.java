package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Noise;
import dev.fragment.rpg.land.Shaper;
import dev.fragment.rpg.land.Trail;

import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * What is done to a land so that it can be walked, as cells to write: the earthworks of a road and its clearings, trees
 * felled whole where they stand in the way, a box opened to the sky, a sight cut through the wood. Plain (Blocks).
 */
final class Works {
    private Works() { }

    /** One column chunk (32 by 32 columns) into the map; a wet column's height is the water's top. False if it is not loaded. */
    static boolean read(Blocks b, LandMap m, int cx, int cz) {
        if (b.id(cx << 5, 0, cz << 5) < 0 && b.id(cx << 5, 100, cz << 5) < 0) return false;
        for (int x = cx << 5; x < (cx + 1) << 5; x++) {
            for (int z = cz << 5; z < (cz + 1) << 5; z++) {
                if (!m.in(x, z)) continue;
                m.put(x, z, LandMap.NONE, LandMap.VOID);           // unless some ground is found
                int solid = 0, water = -1;          // the lowest solid thing that is not ground, and the top of the water, met on the way down
                for (int y = 319; y >= 0; y--) {
                    int id = b.id(x, y, z);
                    if (id < 0) {
                        y = (y >> 5) << 5;
                        continue;
                    }
                    int k = b.kind(id);
                    if ((k & Blocks.BODY) == 0) {
                        if (water < 0 && b.wet(x, y, z)) water = y;
                        continue;
                    }
                    if ((k & Blocks.SOIL) == 0) {
                        solid = y;
                        continue;
                    }
                    m.put(x, z, water >= 0 ? water : y, water >= 0 ? LandMap.WATER : solid > 0 && solid - y <= 3 ? LandMap.BLOCKED : LandMap.FREE);
                    break;
                }
            }
        }
        return true;
    }

    private static int[] ids(Blocks b, List<String> names) {
        int[] out = new int[names.size()];
        for (int i = 0; i < out.length; i++) out[i] = names.get(i).isEmpty() ? 0 : b.index(names.get(i));      // "": the land's own ground shows through
        return out;
    }

    /**
     * The cells that turn the land into the plan between two columns of x: cut and filled ground, the road's own soil worn
     * into it with ragged edges, planks over water; trees in the way are felled whole. Grass and flowers stay wherever
     * nobody walks. What was written before and has not changed since is left alone.
     */
    static Patch road(Blocks b, Trail t, Lands.Def def, long seed, int x0, int x1, int z0, int z1) {
        Patch out = new Patch();
        LandMap m = t.map;
        Shaper.Plan p = t.plan;
        int dirt = b.index(def.fill()), plank = b.index(def.planks());
        int[] path = ids(b, def.path()), side = ids(b, def.side());
        for (int x = Math.max(x0, m.x0); x <= Math.min(x1, m.x0 + m.w - 1); x++) {
            for (int z = Math.max(z0, m.z0); z <= Math.min(z1, m.z0 + m.d - 1); z++) {
                int i = m.i(x, z), want = p.want[i], have = p.wroteAs[i] != 0 ? p.wrote[i] : p.healed[i] != LandMap.NONE ? p.healed[i] : m.ground[i];
                byte k = p.mark[i], as = (byte) (k + 8 * t.worn[i] + 1);
                if (want == LandMap.NONE || have == LandMap.NONE || p.wroteAs[i] == as && p.wrote[i] == want) continue;
                boolean road = t.worn[i] > 0 && k != Shaper.Plan.BRIDGE;         // it goes on across a floor
                int top = b.id(x, have, z), soil = p.wroteAs[i] == 0 && t.blocked(x, z) ? turf(b, t, x, z) : top;       // under a tree's roots lies bare dirt
                if (road) {
                    int[] of = t.worn[i] == 2 ? path : side;
                    int pick = of[(int) (Noise.cell(seed, x, z) * of.length)];
                    if (pick > 0) soil = pick;
                }
                int grown = Math.max(0, b.id(x, have + 1, z));
                if (k == Shaper.Plan.BRIDGE) {
                    out.set(x, want, z, plank, 0);
                } else {
                    for (int y = have + 1; y < want; y++) out.set(x, y, z, dirt, 0);
                    if (want != have || soil != top) out.set(x, want, z, soil, 0);
                }
                p.wrote[i] = (short) want;
                p.wroteAs[i] = as;
                boolean trodden = road && soil != top || k == Shaper.Plan.BRIDGE;
                for (int y = want + 1; y <= Math.max(have, want) + 5; y++) {
                    int id = b.id(x, y, z);
                    if (id <= 0) continue;
                    int what = b.kind(id);
                    if ((what & Blocks.WOOD) != 0) fell(b, t, out, x, y, z);
                    else if (y <= have || trodden || y > want + 1 || (what & Blocks.LOW) == 0) out.clear(x, y, z);
                }
                if (!trodden && want != have && (b.kind(grown) & Blocks.LOW) != 0 && !b.called(grown).contains("Tall")) {
                    out.set(x, want + 1, z, grown, 0);
                    out.hold(x, want + 1, z);
                }
            }
        }
        return out;
    }

    /**
     * Clears a box of columns of what grows, from the ground up to y1: trees are felled whole, bushes and hanging leaves
     * are taken cell by cell. Low growth stays, and so do rocks and whatever was built.
     */
    static Patch open(Blocks b, Trail t, int x0, int x1, int z0, int z1, int y1) {
        Patch out = new Patch();
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int g = t.floor(x, z);
                if (g == LandMap.NONE) continue;
                for (int y = g + 1; y <= y1; y++) {
                    int id = b.id(x, y, z);
                    if (id <= 0) continue;
                    int k = b.kind(id);
                    if ((k & Blocks.WOOD) != 0) fell(b, t, out, x, y, z);
                    else if ((k & Blocks.CROWN) != 0 || y > g + 1 && (k & (Blocks.PLANT | Blocks.LOW)) == Blocks.PLANT) out.clear(x, y, z);
                }
            }
        }
        return out;
    }

    /** The cells a line of sight goes through, {x, y, z}, from one point to another. */
    static List<int[]> line(double ax, double ay, double az, double bx, double by, double bz) {
        List<int[]> out = new java.util.ArrayList<>();
        double dx = bx - ax, dy = by - ay, dz = bz - az;
        int n = (int) Math.ceil(Math.sqrt(dx * dx + dy * dy + dz * dz) * 4);
        int lx = Integer.MIN_VALUE, ly = 0, lz = 0;
        for (int k = 0; k <= n; k++) {
            int x = (int) Math.floor(ax + dx * k / n), y = (int) Math.floor(ay + dy * k / n), z = (int) Math.floor(az + dz * k / n);
            if (x == lx && y == ly && z == lz) continue;
            out.add(new int[]{x, y, z});
            lx = x;
            ly = y;
            lz = z;
        }
        return out;
    }

    /** The first cell on the way from one point to another that hides what lies behind it, or null. Growth that is not leaves hides nothing. */
    static int[] hides(Blocks b, double ax, double ay, double az, double bx, double by, double bz) {
        List<int[]> l = line(ax, ay, az, bx, by, bz);
        for (int[] c : l) if (blind(b, c[0], c[1], c[2])) return c;
        return null;
    }

    static boolean blind(Blocks b, int x, int y, int z) {
        int k = b.kind(Math.max(0, b.id(x, y, z)));
        return (k & (Blocks.BODY | Blocks.WOOD)) != 0 || (k & Blocks.CROWN) != 0 && (k & Blocks.LOW) == 0;
    }

    /**
     * Cuts a sight from an eye to a far thing: a lane between the trees, wide blocks across at the eye and twice that at
     * its end; a tree whose wood stands in it is felled whole, leaves that hang into it are taken. Ground, rocks and what
     * was built stay (near: nothing is touched so many blocks round the far thing, which is ours).
     */
    static Patch sight(Blocks b, Trail t, double[] eye, double[] to, double wide, double near) {
        Patch out = new Patch();
        double dx = to[0] - eye[0], dy = to[1] - eye[1], dz = to[2] - eye[2], far = Math.sqrt(dx * dx + dy * dy + dz * dz), flat = Math.max(1e-6, Math.hypot(dx, dz));
        double sx = -dz / flat, sz = dx / flat;                     // straight across the line
        for (double k = 0; k < far - near; k += 0.5) {
            double half = wide * (1 + k / far) / 2, px = eye[0] + dx * k / far, py = eye[1] + dy * k / far, pz = eye[2] + dz * k / far;
            for (double a = -half; a <= half + 1e-9; a += 0.5) for (double u = -Math.min(half, 1.5); u <= Math.min(half, 1.5) + 1e-9; u += 0.5) {
                int x = (int) Math.floor(px + sx * a), y = (int) Math.floor(py + u), z = (int) Math.floor(pz + sz * a);
                int id = b.id(x, y, z);
                if (id <= 0 || out.holds(x, y, z)) continue;
                int q = b.kind(id);
                if ((q & Blocks.WOOD) != 0) fell(b, t, out, x, y, z);
                else if ((q & Blocks.CROWN) != 0 || (q & Blocks.PLANT) != 0 && y > t.floor(x, z) + 1) out.clear(x, y, z);
            }
        }
        return out;
    }

    /** The 26 cells round a cell: a birch's leaves touch only at their corners. */
    private static final int[][] AROUND = new int[26][];

    static {
        int k = 0;
        for (int d = 0; d < 27; d++) if (d != 13) AROUND[k++] = new int[]{d % 3 - 1, d / 3 % 3 - 1, d / 9 - 1};
    }

    private static final int REACH = 15, MOST = 1600, DEEP = 9;

    /**
     * Takes away the whole tree this piece of wood belongs to: all wood that touches it within reach, and the leaves that
     * hang on that wood and on no other. A trunk cut at head height would leave its crown in the air; its roots reach into
     * the ground, and what they leave there is filled again, level with the ground beside it (t null: nothing is filled).
     */
    static void fell(Blocks b, Trail t, Patch out, int sx, int sy, int sz) {
        if (out.holds(sx, sy, sz)) return;
        Map<Long, Integer> wood = new HashMap<>(), leaves = new HashMap<>(), kept = new HashMap<>();
        ArrayDeque<int[]> open = new ArrayDeque<>(), edge = new ArrayDeque<>(), others = new ArrayDeque<>();
        open.add(new int[]{sx, sy, sz});
        wood.put(Patch.key(sx, sy, sz), 0);
        while (!open.isEmpty()) {
            int[] p = open.poll();
            edge.add(new int[]{p[0], p[1], p[2], 0});
            for (int[] d : AROUND) {
                int x = p[0] + d[0], y = p[1] + d[1], z = p[2] + d[2];
                long k = Patch.key(x, y, z);
                if (wood.containsKey(k) || wood.size() >= MOST || Math.abs(x - sx) > REACH || Math.abs(z - sz) > REACH) continue;
                if ((kind(b, x, y, z) & Blocks.WOOD) == 0) continue;
                wood.put(k, 0);
                open.add(new int[]{x, y, z});
            }
        }
        while (!edge.isEmpty()) {
            int[] p = edge.poll();
            if (p[3] >= DEEP) continue;
            for (int[] d : AROUND) {
                int x = p[0] + d[0], y = p[1] + d[1], z = p[2] + d[2];
                long k = Patch.key(x, y, z);
                if (wood.containsKey(k) || leaves.containsKey(k)) continue;
                int what = kind(b, x, y, z);
                if ((what & Blocks.CROWN) != 0) {
                    leaves.put(k, p[3] + 1);
                    edge.add(new int[]{x, y, z, p[3] + 1});
                } else if ((what & Blocks.WOOD) != 0 && kept.putIfAbsent(k, 0) == null) {
                    others.add(new int[]{x, y, z, 0});
                }
            }
        }
        while (!others.isEmpty()) {                     // what hangs nearer to a tree that stays, stays
            int[] p = others.poll();
            for (int[] d : AROUND) {
                int x = p[0] + d[0], y = p[1] + d[1], z = p[2] + d[2], depth = p[3] + 1;
                long k = Patch.key(x, y, z);
                Integer of = leaves.get(k);
                if (of == null || of < depth || kept.containsKey(k)) continue;
                kept.put(k, depth);
                others.add(new int[]{x, y, z, depth});
            }
        }
        Set<Long> stands = new HashSet<>();
        for (Long k : wood.keySet()) stands.add(Patch.key(Patch.x(k), 0, Patch.z(k)));
        Map<Long, Integer> tops = new HashMap<>();
        for (Long k : stands) tops.put(k, t == null ? LandMap.NONE : surface(t, Patch.x(k), Patch.z(k)));
        for (Long k : wood.keySet()) {
            int x = Patch.x(k), y = Patch.y(k), z = Patch.z(k), top = tops.get(Patch.key(x, 0, z));
            if (y > top) out.clear(x, y, z);
            else if (t.map.in(x, z) && t.plan.want[t.map.i(x, z)] == LandMap.NONE && out.hold(x, y, z)) out.set(x, y, z, y == top ? turf(b, t, x, z) : b.index("Soil_Dirt"), 0);
        }
        if (t != null) for (Map.Entry<Long, Integer> e : tops.entrySet()) if (t.blocked(Patch.x(e.getKey()), Patch.z(e.getKey()))) t.heal(Patch.x(e.getKey()), Patch.z(e.getKey()), e.getValue());
        for (Long k : leaves.keySet()) if (!kept.containsKey(k)) out.clear(Patch.x(k), Patch.y(k), Patch.z(k));
    }

    private static int kind(Blocks b, int x, int y, int z) {
        return b.kind(Math.max(0, b.id(x, y, z)));
    }

    private static final int[][] WINDS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /** The y of the ground of a column a tree is taken from: as it is where only a branch hangs over it; under a trunk as it lies a few steps off in the four winds, the lower of the middle two. */
    private static int surface(Trail t, int x, int z) {
        if (!t.blocked(x, z) || t.plan.want[t.map.i(x, z)] != LandMap.NONE) return t.floor(x, z) == LandMap.NONE ? 0 : t.floor(x, z);
        int[] h = new int[4];
        int n = 0;
        for (int[] d : WINDS) {
            for (int k = 1; k <= 7; k++) {
                int a = x + d[0] * k, c = z + d[1] * k;
                if (!t.map.in(a, c) || t.blocked(a, c) || t.floor(a, c) == LandMap.NONE) continue;
                h[n++] = t.floor(a, c);
                break;
            }
        }
        if (n == 0) return t.map.y(x, z);
        Arrays.sort(h, 0, n);
        return h[(n - 1) / 2];
    }

    /** What the ground beside a trunk is covered with. */
    private static int turf(Blocks b, Trail t, int x, int z) {
        for (int k = 1; k <= 7; k++) for (int[] d : WINDS) {
            int a = x + d[0] * k, c = z + d[1] * k;
            if (!t.map.in(a, c) || t.map.cover(a, c) != LandMap.FREE || t.trodden(a, c)) continue;
            int id = b.id(a, t.map.y(a, c), c);
            if (id > 0 && (b.kind(id) & Blocks.SOIL) != 0) return id;
        }
        return b.index("Soil_Grass");
    }
}
