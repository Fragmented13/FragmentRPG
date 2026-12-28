package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.asset.type.fluid.Fluid;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import dev.fragment.rpg.home.Base;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomePlan;
import org.joml.Vector3i;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Home's blocks: the plan of a stage worked out cell by cell (the game's prefabs by name, our own blocks over them, the
 * stones of the runs and what they brought), put into the world whole, or as what changes from one state to another, lowest first.
 */
final class HomeBlocks {
    private HomeBlocks() { }

    /** Where the plan's y 0 lies in the world: high enough that the land's end is a long way down. */
    static final int GROUND = 100;

    /** One cell as the world holds it; wet: still water, and no block. */
    record Put(int id, int rotation, int filler, int support, Holder<ChunkStore> state, boolean wet) {
        boolean same(Put o) {
            return o != null && id == o.id && rotation == o.rotation && filler == o.filler && wet == o.wet;
        }
    }

    /** What a run's stone is cut from: slate for a lost one, marble for a won one, gold for one walked with a burden. */
    private static final String[] LOST = {"Rock_Slate_Brick_Smooth", "Rock_Slate_Brick_Stairs"}, WON = {"Rock_Marble_Brick_Smooth", "Rock_Marble_Brick_Stairs"},
            BURDEN = {"Rock_Gold_Brick_Smooth", "Rock_Gold_Brick_Stairs"};
    private static final String WATER = "water";

    static String stone(HomeBook.Walked w, boolean step) {
        return (w.burden() ? BURDEN : w.won() ? WON : LOST)[step ? 1 : 0];
    }

    static long at(int x, int y, int z) {
        return ((long) x & 0x3ffffff) << 38 | ((long) z & 0x3ffffff) << 12 | y & 0xfff;
    }

    static int x(long k) {
        return (int) (k >> 38);
    }

    static int z(long k) {
        return (int) (k << 26 >> 38);
    }

    static int y(long k) {
        return (int) (k & 0xfff);
    }

    /**
     * Every cell of home at a stage with so many steps to go, by its place in the world, with every place of the base at its level, the runs laid on the path and what
     * they brought on the shelf.
     */
    static Map<Long, Put> cells(HomePlan plan, int stage, int left, List<HomeBook.Walked> runs, Base base) {
        Map<Long, Put> out = new HashMap<>();
        for (HomePlan.Piece p : plan.pieces()) {
            HomePlan.Cell where = p.where(stage, left);
            if (where == null) continue;
            if (p.prefab() == null) lay(out, p.cells(), where);
            else fetch(out, p, where);
        }
        lay(out, plan.own(stage), plan.base().blocks(stage, base));
        Map<HomePlan.Cell, HomePlan.Block> stones = new HashMap<>();
        for (int i = 0; i < Math.min(runs.size(), plan.path().size()); i++) {
            HomeBook.Walked w = runs.get(i);
            HomePlan.Stone s = plan.path().get(i);
            stones.put(s.at(), new HomePlan.Block(stone(w, s.step()), 0));
        }
        List<String> brought = new ArrayList<>();
        for (HomeBook.Walked w : runs) if (!w.brought().isEmpty()) brought.add(w.brought());
        stones.putAll(plan.found(stage, brought));
        for (HomeBook.Walked w : runs) {
            HomePlan.Block thing = w.brought().isEmpty() ? null : plan.thing(w.brought());
            HomePlan.Cell at = w.brought().isEmpty() ? null : plan.place(w.brought());
            if (thing != null && at != null) stones.put(at, thing);
        }
        lay(out, stones, new HomePlan.Cell(0, 0, 0));
        return out;
    }

    /** Our own cells over what is there, large blocks filled in; "Empty" clears. */
    private static void lay(Map<Long, Put> out, Map<HomePlan.Cell, HomePlan.Block> own, Map<HomePlan.Cell, HomePlan.Block> over) {
        Map<HomePlan.Cell, HomePlan.Block> all = new HashMap<>(own);          // in one: a wide block of the base clears what grew where its other half lies
        all.putAll(over);
        lay(out, all, new HomePlan.Cell(0, 0, 0));
    }

    private static void lay(Map<Long, Put> out, Map<HomePlan.Cell, HomePlan.Block> cells, HomePlan.Cell at) {
        BlockSelection s = new BlockSelection(cells.size(), 0);
        for (Map.Entry<HomePlan.Cell, HomePlan.Block> e : cells.entrySet()) {
            int x = e.getKey().x() + at.x(), y = e.getKey().y() + at.y() + GROUND, z = e.getKey().z() + at.z();
            if (e.getValue().nothing()) {
                out.remove(at(x, y, z));
                continue;
            }
            if (e.getValue().name().equals(WATER)) {
                out.put(at(x, y, z), new Put(BlockType.EMPTY_ID, 0, 0, 0, null, true));
                continue;
            }
            int id = Cells.find(e.getValue().name());
            if (id < 0) {
                Quiet.note("home: no block named " + e.getValue().name());
                continue;
            }
            Holder<ChunkStore> own = BlockType.getAssetMap().getAsset(id).getBlockEntity();
            s.addBlockAtWorldPos(x, y, z, id, e.getValue().rotation(), 0, 0, own == null ? null : own.clone());
        }
        s.tryFixFiller(true);
        s.forEachBlock((x, y, z, b) -> out.put(at(x, y, z), new Put(b.blockId(), b.rotation(), b.filler(), b.supportValue(), b.holder(), false)));
    }

    /** One of the game's prefabs by name, turned, without what the plan leaves out of it. */
    private static void fetch(Map<Long, Put> out, HomePlan.Piece p, HomePlan.Cell at) {
        BlockSelection s = Ground.turned(p.prefab(), p.turn());
        if (s == null) return;                                       // Ground has noted that this version of the game has none
        s.forEachBlock((x, y, z, b) -> {
            long k = at(x - s.getAnchorX() + at.x(), y - s.getAnchorY() + at.y() + GROUND, z - s.getAnchorZ() + at.z());
            if (b.blockId() == BlockType.EMPTY_ID) {
                out.remove(k);
                return;
            }
            if (!p.leave().isEmpty() && left(p.leave(), Cells.name(b.blockId()))) return;
            out.put(k, new Put(b.blockId(), b.rotation(), b.filler(), b.supportValue(), b.holder(), false));
        });
    }

    /** Whether a name is one the plan leaves out: whole, or by its beginning when it ends in a star. */
    static boolean left(List<String> leave, String name) {
        for (String l : leave) if (l.endsWith("*") ? name.startsWith(l.substring(0, l.length() - 1)) : name.equals(l)) return true;
        return false;
    }

    private static void add(BlockSelection s, long k, Put p) {
        if (p == null || p.wet) s.addBlockAtWorldPos(x(k), y(k), z(k), BlockType.EMPTY_ID, 0, 0, 0);
        else s.addBlockAtWorldPos(x(k), y(k), z(k), p.id, p.rotation, p.filler, p.support, p.state == null ? null : p.state.clone());
        if (p == null || !p.wet) return;
        int water = Fluid.getAssetMap().getIndex("Water_Source");
        if (water > Fluid.UNKNOWN_ID) s.addFluidAtWorldPos(x(k), y(k), z(k), water, (byte) 1);       // no such fluid: a dry hollow (Ground.add)
    }

    static BlockSelection whole(Map<Long, Put> cells) {
        BlockSelection s = new BlockSelection(cells.size(), 0);
        cells.forEach((k, p) -> add(s, k, p));
        return s;
    }

    /** What turns one state into another, in layers from the lowest up; at most so many layers. */
    static List<BlockSelection> change(Map<Long, Put> from, Map<Long, Put> to, int layers) {
        TreeMap<Integer, List<Long>> by = new TreeMap<>();
        for (Map.Entry<Long, Put> e : to.entrySet()) if (!e.getValue().same(from.get(e.getKey()))) by.computeIfAbsent(y(e.getKey()), q -> new ArrayList<>()).add(e.getKey());
        for (Long k : from.keySet()) if (!to.containsKey(k)) by.computeIfAbsent(y(k), q -> new ArrayList<>()).add(k);
        List<BlockSelection> out = new ArrayList<>();
        int each = Math.max(1, (by.size() + layers - 1) / layers), n = 0;
        BlockSelection s = null;
        for (List<Long> layer : by.values()) {
            if (n++ % each == 0) {
                s = new BlockSelection();
                out.add(s);
            }
            for (Long k : layer) add(s, k, to.get(k));
        }
        return out;
    }

    static void put(World w, BlockSelection s) {
        s.placeNoReturn(w, new Vector3i(), w.getEntityStore().getStore());
    }
}
