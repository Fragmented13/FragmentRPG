package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.BlockMaterial;
import com.hypixel.hytale.server.core.asset.type.blockhitbox.BlockBoundingBoxes;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.chunk.section.BlockSection;
import com.hypixel.hytale.server.core.universe.world.chunk.section.FluidSection;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import com.hypixel.hytale.server.core.util.FillerBlockUtil;

import java.util.HashMap;
import java.util.Map;

/** Reads many cells of a world quickly: a section is looked up once. For one piece of work on the world's own thread, then thrown away. */
final class Cells implements Blocks {
    private final ChunkStore chunks;
    private final Store<ChunkStore> store;
    private final Map<Long, BlockSection> blocks = new HashMap<>();
    private final Map<Long, FluidSection> fluids = new HashMap<>();
    private long at = Long.MIN_VALUE;
    private BlockSection here;
    private long wetAt = Long.MIN_VALUE;
    private FluidSection water;

    Cells(World w) {
        chunks = w.getChunkStore();
        store = chunks.getStore();
    }

    private static long key(int x, int y, int z) {
        return ((long) (x >> 5) & 0x3ffffff) << 38 | ((long) (z >> 5) & 0x3ffffff) << 12 | (y >> 5) & 0xfff;
    }

    /** The block id of a cell: 0 for air, -1 where nothing is loaded. */
    @Override
    public int id(int x, int y, int z) {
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
    @Override
    public int turn(int x, int y, int z) {
        return id(x, y, z) <= 0 ? 0 : here.getRotationIndex(x, y, z);
    }

    @Override
    public boolean wet(int x, int y, int z) {
        if (y < 0 || y > 319) return false;
        long k = key(x, y, z);
        if (k != wetAt) {               // looked up once a section, also where there is no water in it: that was the longest work of a land's making (Dec 22)
            wetAt = k;
            water = fluids.get(k);
            if (water == null && !fluids.containsKey(k)) {
                Ref<ChunkStore> r = chunks.getChunkSectionReference(x >> 5, y >> 5, z >> 5);
                water = r == null || !r.isValid() ? null : store.getComponent(r, FluidSection.getComponentType());
                fluids.put(k, water);
            }
        }
        return water != null && water.getFluidId(x, y, z) != 0;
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

    @Override
    public String called(int id) {
        return name(id);
    }

    @Override
    public int index(String name) {
        return find(name);
    }

    /** By a block's id; the ids stay as long as the server runs. A kind is kept as its bits + 1, a dark twin as its id + 1. */
    private static byte[] kinds = new byte[0];
    private static final Map<Integer, Integer> DARK = new java.util.concurrent.ConcurrentHashMap<>();

    static int kindOf(int id) {
        if (id <= 0) return 0;
        byte[] k = kinds;
        if (id >= k.length) kinds = k = java.util.Arrays.copyOf(k, Math.max(id + 1, BlockType.getAssetMap().getNextIndex()));
        if (k[id] == 0) {
            BlockType t = BlockType.getAssetMap().getAsset(id);
            k[id] = (byte) (1 + (t == null ? 0 : Blocks.kindOf(t.getId(), t.getMaterial() == BlockMaterial.Solid)));
        }
        return k[id] - 1;
    }

    @Override
    public int kind(int id) {
        return kindOf(id);
    }

    @Override
    public int dark(int id) {
        return darkOf(id);
    }

    static int darkOf(int id) {
        return id <= 0 ? -1 : DARK.computeIfAbsent(id, q -> {
            BlockType t = BlockType.getAssetMap().getAsset(q);
            if (t != null && t.isState() && t.getDefaultStateKey() != null) t = BlockType.getAssetMap().getAsset(t.getDefaultStateKey());
            BlockType off = t == null ? null : t.getBlockForState("Off");
            int i = off == null ? -1 : BlockType.getAssetMap().getIndex(off.getId());
            return i < 0 || i == q ? -1 : i;
        });
    }

    @Override
    public int[][] wide(int id, int quarters) {
        BlockType t = id <= 0 ? null : BlockType.getAssetMap().getAsset(id);
        BlockBoundingBoxes b = t == null ? null : BlockBoundingBoxes.getAssetMap().getAsset(t.getHitboxTypeIndex());
        BlockBoundingBoxes.RotatedVariantBoxes r = b == null || quarters < 0 || quarters > 3 ? null : b.get(quarters);
        return r == null ? new int[][]{{0, 0}} : Blocks.columns(r.getBoundingBox().min.x, r.getBoundingBox().min.z, r.getBoundingBox().max.x, r.getBoundingBox().max.z);
    }

    /** How high what fills a cell stands up in it, 0 to 1, by the block's own body; 1 for one that lies on its side. */
    double high(int x, int y, int z) {
        int id = id(x, y, z), turn = id <= 0 ? 0 : here.getRotationIndex(x, y, z);
        BlockType t = id <= 0 ? null : BlockType.getAssetMap().getAsset(id);
        BlockBoundingBoxes b = t == null || turn < 0 || turn > 3 ? null : BlockBoundingBoxes.getAssetMap().getAsset(t.getHitboxTypeIndex());
        BlockBoundingBoxes.RotatedVariantBoxes r = b == null ? null : b.get(turn);
        return id <= 0 ? 0 : r == null ? 1 : Math.max(0, Math.min(1, r.getBoundingBox().max.y - FillerBlockUtil.unpackY(here.getFiller(x, y, z))));
    }

    /** These cells as a picture sees them. */
    Shot.Land seen() {
        return new Shot.Land() {
            @Override
            public int fill(int x, int y, int z) {
                int id = id(x, y, z);
                return Shot.Land.fill(id, kindOf(id), wet(x, y, z));
            }

            @Override
            public double high(int x, int y, int z) {
                return Cells.this.high(x, y, z);
            }
        };
    }

    @Override
    public int[][] feet(String prefab, int quarters) {
        return Ground.feet(prefab, quarters);
    }

    @Override
    public int[][] timber(String prefab, int quarters) {
        return Ground.timber(prefab, quarters);
    }

    @Override
    public int[][] growth(String prefab, int quarters) {
        return Ground.growth(prefab, quarters);
    }

    @Override
    public int[][] lamps(String prefab, int quarters) {
        return Ground.lamps(prefab, quarters);
    }
}
