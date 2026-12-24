package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Noise;
import dev.fragment.rpg.land.Shaper;
import dev.fragment.rpg.land.Trail;

import java.util.ArrayDeque;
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

    /** A land's block of half a block's height ("step" in rpg/lands.json): the edge of every step of a road is made of it, so that a road is walked and never jumped (Trail.ramp). */
    static String ramp(Lands.Def def) {
        List<String> of = def.dress().get("step");
        return of == null || of.isEmpty() ? "Soil_Pathway_Half" : of.getFirst();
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
        int half = b.index(ramp(def));
        for (int x = Math.max(x0, m.x0); x <= Math.min(x1, m.x0 + m.w - 1); x++) {
            for (int z = Math.max(z0, m.z0); z <= Math.min(z1, m.z0 + m.d - 1); z++) {
                int i = m.i(x, z), want = p.want[i] == LandMap.NONE && p.wroteAs[i] != 0 ? m.ground[i] : p.want[i], have = p.wroteAs[i] != 0 ? p.wrote[i] : p.healed[i] != LandMap.NONE ? p.healed[i] : m.ground[i];
                byte k = p.mark[i], as = (byte) (k + 8 * t.worn[i] + 1);
                if (want == LandMap.NONE || have == LandMap.NONE || p.wroteAs[i] == as && p.wrote[i] == want || t.drawn(x, z)) continue;
                boolean road = k != Shaper.Plan.BRIDGE && (t.worn[i] == 1 || t.worn[i] == 2 || t.worn[i] == 3 && Noise.hills(seed + 5, x, z, 2.2) < 0.5);         // it goes on across a floor; at its edge it frays
                boolean wet = m.cover(x, z) == LandMap.WATER && k != Shaper.Plan.BRIDGE && p.wroteAs[i] == 0;
                int top = b.id(x, have, z), soil = p.wroteAs[i] == 0 && t.blocked(x, z) || wet ? turf(b, t, x, z) : top;       // under a tree's roots lies bare dirt, and a pool is filled
                for (int y = have - 4; wet && y < Math.min(have + 1, want); y++) if ((b.kind(Math.max(0, b.id(x, y, z))) & Blocks.BODY) == 0) out.lay(x, y, z, dirt);
                if (road) {
                    int[] of = t.worn[i] == 2 ? path : side;
                    int pick = of[(int) (Noise.cell(seed, x, z) * of.length)];
                    if (pick > 0) soil = pick;
                    if (half > 0 && t.ramp(x, z)) soil = half;
                }
                int grown = Math.max(0, b.id(x, have + 1, z));
                if (k == Shaper.Plan.BRIDGE) {
                    out.lay(x, want, z, plank);
                } else {
                    for (int y = have + 1; y < want; y++) out.lay(x, y, z, dirt);
                    if (want != have || soil != top) out.lay(x, want, z, soil);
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
        loose(b, t, out);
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
                    if (id <= 0 || t.ours(Patch.key(x, y, z))) continue;
                    int k = b.kind(id);
                    if ((k & Blocks.WOOD) != 0) fell(b, t, out, x, y, z);
                    else if ((k & Blocks.CROWN) != 0 || y > g + 1 && (k & (Blocks.PLANT | Blocks.LOW)) == Blocks.PLANT) out.clear(x, y, z);
                }
            }
        }
        loose(b, t, out);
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
                if (id <= 0 || t.ours(Patch.key(x, y, z)) || out.holds(x, y, z)) continue;
                int q = b.kind(id);
                if ((q & Blocks.WOOD) != 0) fell(b, t, out, x, y, z);
                else if ((q & Blocks.CROWN) != 0 || (q & Blocks.PLANT) != 0 && y > t.floor(x, z) + 1) out.clear(x, y, z);
            }
        }
        loose(b, t, out);
        return out;
    }

    /** A clump of more cells than this belongs to something that stands. */
    private static final int HANG = 2500;

    /** Where a tree or some leaves were taken, what is left of a crown may hang on nothing any more: every clump of leaves and branches that touches neither the ground nor anything else that stands goes too. */
    static void loose(Blocks b, Trail t, Patch out) {
        List<int[]> cut = new java.util.ArrayList<>();
        out.each((x, y, z, id, turn) -> {
            if (id == 0) cut.add(new int[]{x, y, z});
        });
        Set<Long> firm = new HashSet<>();                 // what is known to hold
        for (int[] c : cut) for (int[] d : AROUND) {
            int sx = c[0] + d[0], sy = c[1] + d[1], sz = c[2] + d[2];
            if (!grown(b, t, out, sx, sy, sz) || firm.contains(Patch.key(sx, sy, sz))) continue;
            ArrayDeque<int[]> open = new ArrayDeque<>(List.of(new int[]{sx, sy, sz}));
            Set<Long> clump = new HashSet<>(Set.of(Patch.key(sx, sy, sz)));
            boolean held = false;
            while (!open.isEmpty() && !held) {
                int[] p = open.poll();
                for (int[] e : AROUND) {
                    int x = p[0] + e[0], y = p[1] + e[1], z = p[2] + e[2];
                    long k = Patch.key(x, y, z);
                    if (grown(b, t, out, x, y, z)) {
                        if (firm.contains(k) || clump.size() > HANG) held = true;
                        else if (clump.add(k)) open.add(new int[]{x, y, z});
                    } else if ((becomes(b, out, x, y, z) & (Blocks.BODY | Blocks.WOOD | Blocks.CROWN)) == Blocks.BODY) {
                        held = true;
                    }
                }
            }
            if (held) firm.addAll(clump);
            else for (long k : clump) out.clear(Patch.x(k), Patch.y(k), Patch.z(k));
        }
        ArrayDeque<int[]> bare = new ArrayDeque<>();
        out.each((x, y, z, id, turn) -> {
            if (id == 0) bare.add(new int[]{x, y, z});
        });
        while (!bare.isEmpty()) {                       // and what hung on it: flames, vines, a hive
            int[] c = bare.poll();
            for (int[] d : SIDES) {
                int x = c[0] + d[0], y = c[1] + d[1], z = c[2] + d[2];
                if (b.id(x, y, z) <= 0 || out.at(x, y, z) != null || t != null && t.ours(Patch.key(x, y, z)) || (kind(b, x, y, z) & (Blocks.SOIL | Blocks.WOOD | Blocks.CROWN)) != 0) continue;
                boolean holds = false;
                for (int[] e : SIDES) holds |= (becomes(b, out, x + e[0], y + e[1], z + e[2]) & (Blocks.BODY | Blocks.WOOD | Blocks.CROWN)) != 0;
                if (holds) continue;
                out.clear(x, y, z);
                bare.add(new int[]{x, y, z});
            }
        }
    }

    /** The six cells that share a side with one. */
    static final int[][] SIDES = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};

    /** The kind of what is in a cell once the patch is laid. */
    private static int becomes(Blocks b, Patch out, int x, int y, int z) {
        Integer to = out.at(x, y, z);
        return to == null ? kind(b, x, y, z) : b.kind(Math.max(0, to));
    }

    /** Wood or leaves of a tree that are not taken. */
    private static boolean grown(Blocks b, Trail t, Patch out, int x, int y, int z) {
        if (t != null && t.ours(Patch.key(x, y, z))) return false;
        int k = kind(b, x, y, z);
        return ((k & Blocks.WOOD) != 0 || (k & Blocks.CROWN) != 0 && (k & Blocks.LOW) == 0) && !out.holds(x, y, z) && out.at(x, y, z) == null;
    }

    /** The 26 cells round a cell: a birch's leaves touch only at their corners. */
    private static final int[][] AROUND = new int[26][];

    static {
        int k = 0;
        for (int d = 0; d < 27; d++) if (d != 13) AROUND[k++] = new int[]{d % 3 - 1, d / 3 % 3 - 1, d / 9 - 1};
    }

    private static final int REACH = 16, MOST = 5000, DEEP = 9;

    /** All wood that touches a piece of wood within reach of it, by its cells. */
    static Map<Long, Integer> wood(Blocks b, Trail t, int sx, int sy, int sz) {
        return wood(b, t, sx, sy, sz, REACH, MOST);
    }

    private static Map<Long, Integer> wood(Blocks b, Trail t, int sx, int sy, int sz, int reach, int most) {
        Map<Long, Integer> wood = new HashMap<>(Map.of(Patch.key(sx, sy, sz), 0));
        ArrayDeque<int[]> open = new ArrayDeque<>(List.of(new int[]{sx, sy, sz}));
        while (!open.isEmpty()) {
            int[] p = open.poll();
            for (int[] d : AROUND) {
                int x = p[0] + d[0], y = p[1] + d[1], z = p[2] + d[2];
                long k = Patch.key(x, y, z);
                if (wood.containsKey(k) || wood.size() >= most || Math.abs(x - sx) > reach || Math.abs(z - sz) > reach || (kind(b, x, y, z) & Blocks.WOOD) == 0 || t != null && t.ours(Patch.key(x, y, z))) continue;
                wood.put(k, 0);
                open.add(new int[]{x, y, z});
            }
        }
        return wood;
    }

    /**
     * Takes away the whole tree this piece of wood belongs to: all wood that touches it within reach, and the leaves that
     * hang on that wood and on no other. A trunk cut at head height would leave its crown in the air; its roots reach into
     * the ground, and what they leave there is filled again, level with the ground beside it (t null: nothing is filled).
     */
    static void fell(Blocks b, Trail t, Patch out, int sx, int sy, int sz) {
        if (out.holds(sx, sy, sz) || t != null && t.ours(Patch.key(sx, sy, sz))) return;
        Map<Long, Integer> wood = wood(b, t, sx, sy, sz), leaves = new HashMap<>(), kept = new HashMap<>();
        long foot = Patch.key(sx, sy, sz);
        for (long k : wood.keySet()) if (Patch.y(k) < Patch.y(foot) || Patch.y(k) == Patch.y(foot) && k < foot) foot = k;
        Map<Long, Integer> whole = wood(b, t, Patch.x(foot), Patch.y(foot), Patch.z(foot));        // a great tree is met at one end of a branch: all of it is what stands round its foot
        if (whole.containsKey(Patch.key(sx, sy, sz))) wood = whole;
        if (wood.size() >= MOST || whole.size() >= MOST) wood = wood(b, t, sx, sy, sz, 3 * REACH, 5 * MOST);       // a giant: half of it would leave the other half in the air
        ArrayDeque<int[]> edge = new ArrayDeque<>(), others = new ArrayDeque<>();
        for (long k : wood.keySet()) edge.add(new int[]{Patch.x(k), Patch.y(k), Patch.z(k), 0});
        while (!edge.isEmpty()) {
            int[] p = edge.poll();
            if (p[3] >= DEEP) continue;
            for (int[] d : AROUND) {
                int x = p[0] + d[0], y = p[1] + d[1], z = p[2] + d[2];
                long k = Patch.key(x, y, z);
                if (wood.containsKey(k) || leaves.containsKey(k)) continue;
                int what = t != null && t.ours(Patch.key(x, y, z)) ? 0 : kind(b, x, y, z);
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
        Map<Long, Integer> tops = surface(t, stands);
        for (Long k : wood.keySet()) {
            int x = Patch.x(k), y = Patch.y(k), z = Patch.z(k), top = tops.get(Patch.key(x, 0, z));
            if (y > top) out.clear(x, y, z);
            else if (t.map.in(x, z) && t.plan.want[t.map.i(x, z)] == LandMap.NONE && out.hold(x, y, z)) out.set(x, y, z, y == top ? turf(b, t, x, z) : b.index("Soil_Dirt"), 0);
        }
        if (t != null) for (Map.Entry<Long, Integer> e : tops.entrySet()) if (t.blocked(Patch.x(e.getKey()), Patch.z(e.getKey())) && t.mark(Patch.x(e.getKey()), Patch.z(e.getKey())) == Shaper.Plan.NOTHING) t.heal(Patch.x(e.getKey()), Patch.z(e.getKey()), e.getValue());
        for (Long k : leaves.keySet()) if (!kept.containsKey(k)) out.clear(Patch.x(k), Patch.y(k), Patch.z(k));
    }

    private static int kind(Blocks b, int x, int y, int z) {
        return b.kind(Math.max(0, b.id(x, y, z)));
    }

    private static final int[][] WINDS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /** The y of the ground of the columns a tree is taken from: as it is where only a branch hangs over it; under the trunk it runs on from the ground round it, from its rim inwards. t null: no ground is known. */
    private static Map<Long, Integer> surface(Trail t, Set<Long> columns) {
        Map<Long, Integer> out = new HashMap<>();
        List<Long> under = new java.util.ArrayList<>();
        for (long k : columns) {
            int x = Patch.x(k), z = Patch.z(k), y = t == null ? LandMap.NONE : t.floor(x, z);
            if (t != null && t.blocked(x, z) && t.plan.want[t.map.i(x, z)] == LandMap.NONE) under.add(k);
            else out.put(k, y == LandMap.NONE && t != null ? 0 : y);
        }
        under.sort(null);
        List<Long> filled = List.copyOf(under);
        while (!under.isEmpty()) {
            Map<Long, Integer> ring = new HashMap<>();
            for (long k : under) {
                int sum = 0, n = 0;
                for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) {
                    int x = Patch.x(k) + dx, z = Patch.z(k) + dz, y = under.contains(Patch.key(x, 0, z)) || t.blocked(x, z) && !out.containsKey(Patch.key(x, 0, z)) ? LandMap.NONE : out.getOrDefault(Patch.key(x, 0, z), t.floor(x, z));
                    if (y == LandMap.NONE) continue;
                    sum += y;
                    n++;
                }
                if (n > 0) ring.put(k, Math.round(sum / (float) n));
            }
            if (ring.isEmpty()) for (long k : under) ring.put(k, t.map.y(Patch.x(k), Patch.z(k)));      // it stands among rocks
            out.putAll(ring);
            under.removeAll(ring.keySet());
        }
        if (filled.isEmpty()) return out;
        Map<Integer, Integer> wish = new HashMap<>();
        for (long k : filled) if (t.map.in(Patch.x(k), Patch.z(k))) wish.put(t.map.i(Patch.x(k), Patch.z(k)), out.get(k));
        Map<Integer, Integer> even = t.even(wish);
        for (long k : filled) if (t.map.in(Patch.x(k), Patch.z(k))) out.put(k, even.get(t.map.i(Patch.x(k), Patch.z(k))));
        return out;
    }

    /** What the ground beside a trunk is covered with. */
    static int turf(Blocks b, Trail t, int x, int z) {
        for (int k = 1; k <= 24; k++) for (int[] d : WINDS) {
            int a = x + d[0] * k, c = z + d[1] * k;
            if (!t.map.in(a, c) || t.map.cover(a, c) != LandMap.FREE || t.open(a, c)) continue;
            int id = b.id(a, t.map.y(a, c), c);
            if (id > 0 && (b.kind(id) & Blocks.SOIL) != 0) return id;
        }
        return b.index("Soil_Grass");
    }
}
