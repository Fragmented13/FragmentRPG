package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.math.Axis;
import com.hypixel.hytale.protocol.BlockMaterial;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.prefab.PrefabStore;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Noise;
import dev.fragment.rpg.land.Shaper;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3i;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The land's blocks: reads the ground of loaded chunks into a LandMap, writes the earthworks of a road, fells the trees
 * that stand in its way whole, and brings in the game's own prefabs by name, tidied. On the land's own thread only.
 */
final class Ground {
    private Ground() { }

    private static final byte SOIL = 1, SOLID = 2, OTHER = 3;
    private static byte[] kinds;

    /** SOIL: what one walks on (soil, rock, sand, ore, snow, ice). SOLID: solid and not ground (trunks, leaves, walls). OTHER: air, plants and the rest. */
    private static byte kind(int id) {
        if (id <= 0) return OTHER;
        if (kinds == null || id >= kinds.length) kinds = new byte[BlockType.getAssetMap().getNextIndex()];
        byte k = kinds[id];
        if (k == 0) {
            BlockType t = BlockType.getAssetMap().getAsset(id);
            String n = t == null ? "" : t.getId();
            k = t == null || t.getMaterial() != BlockMaterial.Solid ? OTHER
                    : n.startsWith("Soil_") || n.startsWith("Rock_") || n.startsWith("Ore_") || n.startsWith("Sand") ? SOIL : SOLID;
            kinds[id] = k;
        }
        return k;
    }

    /** Whether a foot meets it: ground or anything else solid. */
    static boolean solid(int id) {
        return kind(id) != OTHER;
    }

    /** One column chunk (32 by 32 columns) into the map; a wet column's height is the water's top. False if it is not loaded. */
    static boolean read(World w, LandMap m, int cx, int cz) {
        Cells c = new Cells(w);
        if (c.id(cx << 5, 0, cz << 5) < 0 && c.id(cx << 5, 100, cz << 5) < 0) return false;
        for (int x = cx << 5; x < (cx + 1) << 5; x++) {
            for (int z = cz << 5; z < (cz + 1) << 5; z++) {
                if (!m.in(x, z)) continue;
                m.put(x, z, LandMap.NONE, LandMap.VOID);           // unless some ground is found
                int solid = 0, water = -1;          // the lowest solid thing that is not ground, and the top of the water, met on the way down
                for (int y = 319; y >= 0; y--) {
                    int id = c.id(x, y, z);
                    if (id < 0) {
                        y = (y >> 5) << 5;
                        continue;
                    }
                    byte k = kind(id);
                    if (k == OTHER && water < 0 && c.wet(x, y, z)) water = y;
                    if (k == SOLID) solid = y;
                    if (k != SOIL) continue;
                    m.put(x, z, water >= 0 ? water : y, water >= 0 ? LandMap.WATER : solid > 0 && solid - y <= 3 ? LandMap.BLOCKED : LandMap.FREE);
                    break;
                }
            }
        }
        return true;
    }

    /** Low growth that may stay on a clearing's floor, and be set again where the ground was moved. */
    private static boolean low(String name) {
        return (name.startsWith("Plant_Grass") || name.startsWith("Plant_Flower") || name.startsWith("Plant_Fern") || name.startsWith("Plant_Moss_Rug")) && !name.contains("Giant");
    }

    /**
     * The cells that turn the land into the plan between two columns of x: cut and filled ground, the road's own soil worn
     * into it with ragged edges, planks over water; trees in the way are felled whole. Grass and flowers stay wherever
     * nobody walks. What was written before and has not changed since is left alone.
     */
    static BlockSelection works(World w, Trail t, Lands.Def def, long seed, int x0, int x1, int z0, int z1) {
        BlockSelection s = new BlockSelection();
        Cells c = new Cells(w);
        LandMap m = t.map;
        Shaper.Plan p = t.plan;
        Set<Long> gone = new HashSet<>();
        int dirt = Cells.find(def.fill()), plank = Cells.find(def.planks());
        int[] path = ids(def.path()), side = ids(def.side());
        for (int x = Math.max(x0, m.x0); x <= Math.min(x1, m.x0 + m.w - 1); x++) {
            for (int z = Math.max(z0, m.z0); z <= Math.min(z1, m.z0 + m.d - 1); z++) {
                int i = m.i(x, z), want = p.want[i], have = p.wroteAs[i] != 0 ? p.wrote[i] : m.ground[i];
                byte k = p.mark[i], as = (byte) (k + 8 * t.worn[i] + 1);
                if (want == LandMap.NONE || have == LandMap.NONE || p.wroteAs[i] == as && p.wrote[i] == want) continue;
                p.wrote[i] = (short) want;
                p.wroteAs[i] = as;
                boolean road = t.worn[i] > 0 && k != Shaper.Plan.BRIDGE;         // it goes on across a floor
                int top = c.id(x, have, z), soil = top;
                if (road) {
                    int[] of = t.worn[i] == 2 ? path : side;
                    int pick = of[(int) (Noise.cell(seed, x, z) * of.length)];
                    if (pick > 0) soil = pick;
                }
                String grown = Cells.name(c.id(x, have + 1, z));
                if (k == Shaper.Plan.BRIDGE) {
                    s.addBlockAtWorldPos(x, want, z, plank, 0, 0, 0);
                } else {
                    for (int y = have + 1; y < want; y++) s.addBlockAtWorldPos(x, y, z, dirt, 0, 0, 0);
                    if (want != have || soil != top) s.addBlockAtWorldPos(x, want, z, soil, 0, 0, 0);
                }
                boolean trodden = road && soil != top || k == Shaper.Plan.BRIDGE;
                for (int y = want + 1; y <= Math.max(have, want) + 5; y++) {
                    int id = c.id(x, y, z);
                    if (id <= 0) continue;
                    String n = Cells.name(id);
                    if (tree(n)) fell(t, c, s, gone, x, y, z);
                    else if (y <= have || trodden || y > want + 1 || !low(n)) gone(s, gone, x, y, z);
                }
                if (!trodden && want != have && low(grown) && !grown.contains("Tall")) {
                    s.addBlockAtWorldPos(x, want + 1, z, Cells.find(grown), 0, 0, 0);
                    gone.add(at(x, want + 1, z));
                }
            }
        }
        return s;
    }

    /**
     * Clears a box of columns of what grows, from the ground up to y1: trees are felled whole, bushes and hanging leaves
     * are taken cell by cell. Low growth stays, and so do rocks and whatever was built.
     */
    static BlockSelection open(World w, Trail t, int x0, int x1, int z0, int z1, int y1) {
        BlockSelection s = new BlockSelection();
        Cells c = new Cells(w);
        Set<Long> gone = new HashSet<>();
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                int g = t.floor(x, z);
                if (g == LandMap.NONE) continue;
                for (int y = g + 1; y <= y1; y++) {
                    int id = c.id(x, y, z);
                    if (id <= 0) continue;
                    String n = Cells.name(id);
                    if (tree(n)) fell(t, c, s, gone, x, y, z);
                    else if (crown(n) || y > g + 1 && n.startsWith("Plant_") && !low(n)) gone(s, gone, x, y, z);
                }
            }
        }
        return s;
    }

    private static int[] ids(List<String> names) {
        int[] out = new int[names.size()];
        for (int i = 0; i < out.length; i++) out[i] = names.get(i).isEmpty() ? 0 : Cells.find(names.get(i));      // "": the land's own ground shows through
        return out;
    }

    private static long at(int x, int y, int z) {
        return ((long) x & 0x3ffffff) << 38 | ((long) z & 0x3ffffff) << 12 | y & 0xfff;
    }

    private static void gone(BlockSelection s, Set<Long> gone, int x, int y, int z) {
        if (gone.add(at(x, y, z))) s.addBlockAtWorldPos(x, y, z, BlockType.EMPTY_ID, 0, 0, 0);
    }

    /** A living tree's own wood, not a house's. */
    private static boolean tree(String n) {
        return n.startsWith("Wood_") && (n.contains("_Trunk") || n.contains("_Branch") || n.contains("_Roots"));
    }

    private static boolean crown(String n) {
        return n.startsWith("Plant_Leaves") || n.startsWith("Plant_Vine") || n.startsWith("Plant_Fruit") || n.startsWith("Plant_Moss");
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
     * hang on that wood and on no other. A trunk cut at head height would leave its crown in the air.
     */
    private static void fell(Trail t, Cells c, BlockSelection s, Set<Long> gone, int sx, int sy, int sz) {
        if (gone.contains(at(sx, sy, sz))) return;
        Map<Long, Integer> wood = new HashMap<>(), leaves = new HashMap<>(), kept = new HashMap<>();
        ArrayDeque<int[]> open = new ArrayDeque<>(), edge = new ArrayDeque<>(), others = new ArrayDeque<>();
        open.add(new int[]{sx, sy, sz});
        wood.put(at(sx, sy, sz), 0);
        while (!open.isEmpty()) {
            int[] p = open.poll();
            edge.add(new int[]{p[0], p[1], p[2], 0});
            for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) for (int dz = -1; dz <= 1; dz++) {
                int x = p[0] + dx, y = p[1] + dy, z = p[2] + dz;
                long k = at(x, y, z);
                if (wood.containsKey(k) || wood.size() >= MOST || Math.abs(x - sx) > REACH || Math.abs(z - sz) > REACH) continue;
                if (!tree(c.name(x, y, z))) continue;
                wood.put(k, 0);
                open.add(new int[]{x, y, z});
            }
        }
        while (!edge.isEmpty()) {
            int[] p = edge.poll();
            if (p[3] >= DEEP) continue;
            for (int[] d : AROUND) {
                int x = p[0] + d[0], y = p[1] + d[1], z = p[2] + d[2];
                long k = at(x, y, z);
                if (wood.containsKey(k) || leaves.containsKey(k)) continue;
                String n = c.name(x, y, z);
                if (crown(n)) {
                    leaves.put(k, p[3] + 1);
                    edge.add(new int[]{x, y, z, p[3] + 1});
                } else if (tree(n) && kept.putIfAbsent(k, 0) == null) {
                    others.add(new int[]{x, y, z, 0});
                }
            }
        }
        while (!others.isEmpty()) {                     // what hangs nearer to a tree that stays, stays
            int[] p = others.poll();
            for (int[] d : AROUND) {
                int x = p[0] + d[0], y = p[1] + d[1], z = p[2] + d[2], depth = p[3] + 1;
                long k = at(x, y, z);
                Integer of = leaves.get(k);
                if (of == null || of < depth || kept.containsKey(k)) continue;
                kept.put(k, depth);
                others.add(new int[]{x, y, z, depth});
            }
        }
        Map<Long, Integer> tops = new HashMap<>();                 // a tree's roots reach into the ground: what they leave is filled again
        Set<Long> stands = new HashSet<>();
        for (Long k : wood.keySet()) stands.add(at(x(k), 0, z(k)));
        for (Long k : wood.keySet()) {
            int x = x(k), y = y(k), z = z(k), top = tops.computeIfAbsent(at(x, 0, z), q -> surface(t, stands, x, z));
            if (y > top) {
                gone(s, gone, x, y, z);
            } else if (t.map.in(x, z) && t.plan.want[t.map.i(x, z)] == LandMap.NONE && gone.add(k)) {
                s.addBlockAtWorldPos(x, y, z, y == top ? turf(t, c, stands, x, z) : Cells.find("Soil_Dirt"), 0, 0, 0);
            }
        }
        for (Map.Entry<Long, Integer> e : tops.entrySet()) {
            int x = x(e.getKey()), z = z(e.getKey());
            if (e.getValue() > 0 && t.map.in(x, z) && t.map.cover(x, z) != LandMap.WATER) t.map.put(x, z, e.getValue(), LandMap.FREE);
        }
        for (Long k : leaves.keySet()) if (!kept.containsKey(k)) gone(s, gone, x(k), y(k), z(k));
    }

    /** The y of the ground round a trunk: as the plan has it, or as it lies a few steps off in the four winds, the lower of the middle two. */
    private static int surface(Trail t, Set<Long> stands, int x, int z) {
        if (t.map.in(x, z) && t.plan.want[t.map.i(x, z)] != LandMap.NONE) return t.plan.want[t.map.i(x, z)];
        int[] h = new int[4];
        int n = 0;
        for (int[] d : WINDS) {
            for (int k = 1; k <= 7; k++) {
                int a = x + d[0] * k, b = z + d[1] * k;
                if (!t.map.in(a, b) || t.map.cover(a, b) == LandMap.BLOCKED || t.map.y(a, b) == LandMap.NONE || stands.contains(at(a, 0, b))) continue;
                h[n++] = t.floor(a, b);
                break;
            }
        }
        if (n == 0) return t.map.y(x, z) == LandMap.NONE ? 0 : t.map.y(x, z);
        java.util.Arrays.sort(h, 0, n);
        return h[(n - 1) / 2];
    }

    private static final int[][] WINDS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    /** What the ground beside a trunk is covered with. */
    private static int turf(Trail t, Cells c, Set<Long> stands, int x, int z) {
        for (int k = 1; k <= 7; k++) for (int[] d : WINDS) {
            int a = x + d[0] * k, b = z + d[1] * k;
            if (!t.map.in(a, b) || t.map.cover(a, b) != LandMap.FREE || stands.contains(at(a, 0, b))) continue;
            int id = c.id(a, t.map.y(a, b), b);
            if (kind(id) == SOIL) return id;
        }
        return Cells.find("Soil_Grass");
    }

    private static int x(long k) {
        return (int) (k >> 38);
    }

    private static int z(long k) {
        return (int) (k << 26 >> 38);
    }

    private static int y(long k) {
        return (int) (k & 0xfff);
    }

    /** One of the game's prefabs as we use it, and what was left out of it. */
    record Tidied(BlockSelection cells, int entities, int spawners, int chests, List<String> children) { }

    private static final Map<String, Tidied> TIDIED = new HashMap<>();

    /**
     * One of the game's own prefabs by its name under Server/Prefabs, without its creatures (spawn markers), its block
     * spawners and the loot of its chests. A layout's children (Prefab_Spawner_Block, "Npc.Trork.Tent.*") are listed, not
     * placed. Null where this version of the game has none of that name.
     */
    static synchronized Tidied vanilla(String key) {
        if (TIDIED.containsKey(key)) return TIDIED.get(key);
        Tidied t = null;
        try {
            t = tidy(PrefabStore.get().getAssetPrefabFromAnyPack(key + ".prefab.json"));
        } catch (RuntimeException e) {
            Quiet.once("the prefab " + key, e);
        }
        if (t == null) Quiet.note("no prefab named " + key);
        TIDIED.put(key, t);
        return t;
    }

    private static Tidied tidy(BlockSelection src) {
        if (src == null) return null;
        BlockSelection out = new BlockSelection(src.getBlockCount(), 0);
        out.setAnchor(src.getAnchorX(), src.getAnchorY(), src.getAnchorZ());
        int[] n = new int[2];
        List<String> children = new ArrayList<>();
        src.forEachBlock((x, y, z, b) -> {
            BlockType t = BlockType.getAssetMap().getAsset(b.blockId());
            String name = t == null ? "" : t.getId();
            if (name.equals("Prefab_Spawner_Block")) {
                children.add(x + " " + y + " " + z + " turn " + b.rotation());
                return;
            }
            if (name.equals("Block_Spawner_Block")) {
                n[0]++;
                return;
            }
            Holder<ChunkStore> state = b.holder();
            if (state != null && t != null && t.getBlockEntity() != null) {      // its own state, as a freshly placed block has it: a chest is empty
                state = t.getBlockEntity().clone();
                n[1]++;
            } else if (state == null && t != null && t.getBlockEntity() != null && b.filler() == 0) {
                state = t.getBlockEntity().clone();
            }
            out.addBlockAtLocalPos(x, y, z, b.blockId(), b.rotation(), b.filler(), b.supportValue(), state);
        });
        src.forEachFluid((x, y, z, id, level) -> out.addFluidAtLocalPos(x, y, z, id, level));
        return new Tidied(out, src.getEntityCount(), n[0], n[1], children);
    }

    private static final Map<String, BlockSelection> TURNED = new HashMap<>();
    private static final Map<String, int[][]> FEET = new HashMap<>();

    /** A prefab turned by quarters, its large blocks filled in; shared: clone it before changing it. Null if there is none of that name. */
    static synchronized BlockSelection turned(String key, int quarters) {
        int q = Math.floorMod(quarters, 4);
        return TURNED.computeIfAbsent(key + "@" + q, k -> {
            Tidied v = vanilla(key);
            if (v == null) return null;
            BlockSelection s = q == 0 ? v.cells().cloneSelection() : v.cells().rotate(Axis.Y, 90 * q);
            s.tryFixFiller(true);
            return s;
        });
    }

    /** The columns a turned prefab stands on, seen from its ground block: those with something solid up to three blocks above it. */
    static synchronized int[][] feet(String key, int quarters) {
        int q = Math.floorMod(quarters, 4);
        return FEET.computeIfAbsent(key + "@" + q, k -> {
            BlockSelection s = turned(key, q);
            if (s == null) return new int[0][];
            Map<Long, int[]> at = new HashMap<>();
            s.forEachBlock((x, y, z, b) -> {
                int dx = x - s.getAnchorX(), dy = y - s.getAnchorY(), dz = z - s.getAnchorZ();
                if (dy >= 1 && dy <= 3 && solid(b.blockId())) at.put(at(dx, 0, dz), new int[]{dx, dz});
            });
            return at.values().toArray(new int[0][]);
        });
    }

    /** Sets one of the game's prefabs down with its ground block at (x, y, z), turned by quarters. Gives the undo, or null if there is no such prefab. */
    static BlockSelection put(World w, String key, int x, int y, int z, int quarters) {
        BlockSelection s = turned(key, quarters);
        return s == null ? null : s.place(null, w, new Vector3i(x, y, z), null);
    }

    /** A block of the game's with a fresh state of its own into a selection. quarters: 0 to 3 faces it south, east, north or west; 4 and 5 lay a trunk along z or x. */
    static void block(BlockSelection s, String name, int x, int y, int z, int quarters) {
        int id = Cells.find(name);
        if (id < 0) return;
        Holder<ChunkStore> own = BlockType.getAssetMap().getAsset(id).getBlockEntity();
        s.addBlockAtWorldPos(x, y, z, id, quarters, 0, 0, own == null ? null : own.clone());
    }
}
