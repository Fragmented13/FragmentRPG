package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.chunk.section.BlockSection;
import com.hypixel.hytale.server.core.universe.world.chunk.section.FluidSection;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;

import java.util.HashMap;
import java.util.Map;

/** Reads many cells of a world quickly: a section is looked up once. For one piece of work on the world's own thread, then thrown away. */
final class Cells {
    private final ChunkStore chunks;
    private final Store<ChunkStore> store;
    private final Map<Long, BlockSection> blocks = new HashMap<>();
    private final Map<Long, FluidSection> fluids = new HashMap<>();
    private long at = Long.MIN_VALUE;
    private BlockSection here;

    Cells(World w) {
        chunks = w.getChunkStore();
        store = chunks.getStore();
    }

    private static long key(int x, int y, int z) {
        return ((long) (x >> 5) & 0x3ffffff) << 38 | ((long) (z >> 5) & 0x3ffffff) << 12 | (y >> 5) & 0xfff;
    }

    /** The block id of a cell: 0 for air, -1 where nothing is loaded. */
    int id(int x, int y, int z) {
        if (y < 0 || y > 319) return -1;
        long k = key(x, y, z);
        if (k != at) {
            at = k;
            here = blocks.get(k);
            if (here == null && !blocks.containsKey(k)) {
                Ref<ChunkStore> r = chunks.getChunkSectionReference(x >> 5, y >> 5, z >> 5);
                here = r == null || !r.isValid() ? null : store.getComponent(r, BlockSection.getComponentType());
                blocks.put(k, here);
            }
        }
        return here == null ? -1 : here.get(x, y, z);
    }

    /** Which cell of a block larger than one cell this is (0: its own), and how the block is turned. Of a cell id() found. */
    int filler(int x, int y, int z) {
        return id(x, y, z) < 0 ? 0 : here.getFiller(x, y, z);
    }

    int turned(int x, int y, int z) {
        return id(x, y, z) < 0 ? 0 : here.getRotationIndex(x, y, z);
    }

    /** The same, 0 for air. */
    int turn(int x, int y, int z) {
        return id(x, y, z) <= 0 ? 0 : here.getRotationIndex(x, y, z);
    }

    boolean wet(int x, int y, int z) {
        if (y < 0 || y > 319) return false;
        long k = key(x, y, z);
        FluidSection f = fluids.computeIfAbsent(k, q -> {
            Ref<ChunkStore> r = chunks.getChunkSectionReference(x >> 5, y >> 5, z >> 5);
            return r == null || !r.isValid() ? null : store.getComponent(r, FluidSection.getComponentType());
        });
        return f != null && f.getFluidId(x, y, z) != 0;
    }

    String name(int x, int y, int z) {
        return name(id(x, y, z));
    }

    static String name(int id) {
        BlockType t = id < 0 ? null : BlockType.getAssetMap().getAsset(id);
        return t == null ? "" : t.getId();
    }

    /** The id of one of the game's blocks, or -1 where this version has none of that name (noted once). */
    static int find(String name) {
        int i = BlockType.getAssetMap().getIndex(name);
        if (i < 0) Quiet.note("no block named " + name);
        return i;
    }
}
