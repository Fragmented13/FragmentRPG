package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.math.Axis;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.asset.type.fluid.Fluid;
import com.hypixel.hytale.server.core.prefab.PrefabStore;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3i;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The land's blocks in the game: what the plain core (Works, Dresser) worked out is placed here, and the game's own prefabs
 * are brought in by name, tidied. On the land's own thread only.
 */
final class Ground {
    private Ground() { }

    /** Whether a foot meets it: ground or anything else solid. */
    static boolean solid(int id) {
        return (Cells.kindOf(id) & Blocks.BODY) != 0;
    }

    /** One column chunk (32 by 32 columns) into the map (Works.read). False if it is not loaded. */
    static boolean read(World w, LandMap m, int cx, int cz) {
        return Works.read(new Cells(w), m, cx, cz);
    }

    /** The cells that turn the land into the plan between two columns of x (Works.road). */
    static BlockSelection works(World w, Trail t, Lands.Def def, long seed, int x0, int x1, int z0, int z1) {
        return cells(Works.road(new Cells(w), t, def, seed, x0, x1, z0, z1));
    }

    /** Clears a box of columns of what grows, up to y1 (Works.open). */
    static BlockSelection open(World w, Trail t, int x0, int x1, int z0, int z1, int y1) {
        return cells(Works.open(new Cells(w), t, x0, x1, z0, z1, y1));
    }

    /** Cells of the plain core as the game places them; a block that has a state of its own gets a fresh one. */
    static BlockSelection cells(Patch p) {
        BlockSelection s = new BlockSelection(p.size(), 0);
        add(s, p);
        return s;
    }

    private static void add(BlockSelection s, Patch p) {
        int water = Fluid.getAssetMap().getIndex("Water_Source");
        Map<Integer, Holder<ChunkStore>> own = new HashMap<>();
        p.each((x, y, z, id, turn) -> {
            if (id == Patch.WATER) {
                if (water <= Fluid.UNKNOWN_ID) return;                     // no such fluid here: the cell stays as it is. An unknown one stops the whole world when somebody's foot comes to it
                s.addBlockAtWorldPos(x, y, z, BlockType.EMPTY_ID, 0, 0, 0);
                s.addFluidAtWorldPos(x, y, z, water, (byte) 1);
                return;
            }
            Holder<ChunkStore> h = id == 0 ? null : own.computeIfAbsent(id, q -> BlockType.getAssetMap().getAsset(q).getBlockEntity());
            s.addBlockAtWorldPos(x, y, z, id, turn, 0, 0, h == null ? null : h.clone());
        });
    }

    /** Low growth that may stay on a clearing's floor. */
    static boolean low(String name) {
        return (Blocks.kindOf(name, false) & Blocks.LOW) != 0;
    }

    /** A living tree's own wood, not a house's. */
    static boolean tree(String name) {
        return (Blocks.kindOf(name, false) & Blocks.WOOD) != 0;
    }

    static boolean crown(String name) {
        return (Blocks.kindOf(name, false) & Blocks.CROWN) != 0;
    }

    /** Empties a cell once: not if it is among those that are gone already. */
    static void gone(BlockSelection s, Set<Long> gone, int x, int y, int z) {
        if (gone.add(Patch.key(x, y, z))) s.addBlockAtWorldPos(x, y, z, BlockType.EMPTY_ID, 0, 0, 0);
    }

    /** The same with nothing filled, for a place that lays its own ground. */
    static void fell(Cells c, BlockSelection s, Set<Long> gone, int x, int y, int z) {
        fell(null, c, s, gone, x, y, z);
    }

    /** Takes away the whole tree a piece of wood belongs to, its roots' holes filled (Works.fell). */
    static void fell(Trail t, Cells c, BlockSelection s, Set<Long> gone, int x, int y, int z) {
        if (gone.contains(Patch.key(x, y, z))) return;
        Patch p = new Patch();
        for (long k : gone) p.hold(Patch.x(k), Patch.y(k), Patch.z(k));
        Works.fell(c, t, p, x, y, z);
        p.each((a, b, d, id, turn) -> gone.add(Patch.key(a, b, d)));
        add(s, p);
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
        int[] n = new int[2], low = {Integer.MAX_VALUE};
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
            if (b.blockId() != BlockType.EMPTY_ID) low[0] = Math.min(low[0], y - src.getAnchorY());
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
        // seen from the ground block: what has a footing below its anchor stands in the ground, what begins at it (a bush, a young tree) the game sets on top
        out.setAnchor(src.getAnchorX(), src.getAnchorY() - (low[0] >= 0 && low[0] < Integer.MAX_VALUE ? 1 : 0), src.getAnchorZ());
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

    /** The columns a turned prefab stands on, seen from its ground block: those with anything up to three blocks above it. */
    static synchronized int[][] feet(String key, int quarters) {
        int q = Math.floorMod(quarters, 4);
        return FEET.computeIfAbsent(key + "@" + q, k -> {
            BlockSelection s = turned(key, q);
            if (s == null) return new int[0][];
            Map<Long, int[]> at = new HashMap<>();
            s.forEachBlock((x, y, z, b) -> {
                int dx = x - s.getAnchorX(), dy = y - s.getAnchorY(), dz = z - s.getAnchorZ();
                if (dy >= 1 && dy <= 3 && b.blockId() != BlockType.EMPTY_ID) at.put(Patch.key(dx, 0, dz), new int[]{dx, dz});
            });
            return at.values().toArray(new int[0][]);
        });
    }

    private static final Map<String, int[][]> GROWTH = new HashMap<>();

    /** The cells of a turned prefab that is nothing but growth without a body, {x, y, z, id, turn} from its ground block; none for any other. */
    static synchronized int[][] growth(String key, int quarters) {
        int q = Math.floorMod(quarters, 4);
        return GROWTH.computeIfAbsent(key + "@" + q, k -> {
            BlockSelection s = turned(key, q);
            if (s == null) return new int[0][];
            List<int[]> at = new ArrayList<>();
            boolean[] body = {false};
            s.forEachBlock((x, y, z, b) -> {
                body[0] |= solid(b.blockId());
                if (b.blockId() != BlockType.EMPTY_ID && b.filler() == 0) at.add(new int[]{x - s.getAnchorX(), y - s.getAnchorY(), z - s.getAnchorZ(), b.blockId(), b.rotation()});
            });
            return body[0] ? new int[0][] : at.toArray(new int[0][]);
        });
    }

    private static final Map<String, int[][]> TIMBER = new HashMap<>();

    /** The cells of a turned prefab that are trunk, branch or leaves, {x, y, z} from its ground block. */
    static synchronized int[][] timber(String key, int quarters) {
        int q = Math.floorMod(quarters, 4);
        return TIMBER.computeIfAbsent(key + "@" + q, k -> {
            BlockSelection s = turned(key, q);
            if (s == null) return new int[0][];
            List<int[]> at = new ArrayList<>();
            s.forEachBlock((x, y, z, b) -> {
                if (b.blockId() != BlockType.EMPTY_ID && (Cells.kindOf(b.blockId()) & (Blocks.WOOD | Blocks.CROWN)) != 0) at.add(new int[]{x - s.getAnchorX(), y - s.getAnchorY(), z - s.getAnchorZ()});
            });
            return at.toArray(new int[0][]);
        });
    }

    private static final Map<String, int[][]> LAMPS = new HashMap<>();

    /** The lamps in a turned prefab that can be put out: {x, y, z from its ground block, id, turn}. */
    static synchronized int[][] lamps(String key, int quarters) {
        int q = Math.floorMod(quarters, 4);
        return LAMPS.computeIfAbsent(key + "@" + q, k -> {
            BlockSelection s = turned(key, q);
            if (s == null) return new int[0][];
            List<int[]> at = new ArrayList<>();
            s.forEachBlock((x, y, z, b) -> {
                if (b.filler() == 0 && Cells.darkOf(b.blockId()) >= 0) at.add(new int[]{x - s.getAnchorX(), y - s.getAnchorY(), z - s.getAnchorZ(), b.blockId(), b.rotation()});
            });
            return at.toArray(new int[0][]);
        });
    }

    /** Sets one of the game's prefabs down with its ground block at (x, y, z), turned by quarters. Gives the undo, or null if there is no such prefab. */
    static BlockSelection put(World w, String key, int x, int y, int z, int quarters) {
        BlockSelection s = turned(key, quarters);
        if (s == null) return null;
        BlockSelection before = s.place(null, w, new Vector3i(x, y, z), null);
        before.setPosition(before.getX() + x, before.getY() + y, before.getZ() + z);       // what place gives back knows the selection's own place, not where it was put
        return before;
    }

    /** A block of the game's with a fresh state of its own into a selection. quarters: 0 to 3 faces it south, east, north or west; 4 and 5 lay a trunk along z or x. */
    static void block(BlockSelection s, String name, int x, int y, int z, int quarters) {
        int id = Cells.find(name);
        if (id < 0) return;
        Holder<ChunkStore> own = BlockType.getAssetMap().getAsset(id).getBlockEntity();
        s.addBlockAtWorldPos(x, y, z, id, quarters, 0, 0, own == null ? null : own.clone());
    }
}
