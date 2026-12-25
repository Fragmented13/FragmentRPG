package dev.fragment.rpg.world;

import com.hypixel.hytale.math.util.MathUtil;
import com.hypixel.hytale.protocol.BlockMaterial;
import com.hypixel.hytale.server.core.modules.collision.WorldUtil;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import org.joml.Vector3d;

/** Where feet can stand, and whether one point sees another, read off the blocks. On the world's thread. */
final class Feet {
    private Feet() { }

    static boolean solid(ChunkStore c, double x, double y, double z) {
        return MathUtil.unpackLeft(WorldUtil.getPackedMaterialAndFluidAtPosition(c, x, y, z)) == BlockMaterial.Solid.ordinal();
    }

    /** The floor nearest under (x, y, z), or up to so far above it: a solid block with room for a person on it. NaN if there is none within up and down. */
    static double floor(World w, double x, double y, double z, double up, double down) {
        ChunkStore c = w.getChunkStore();
        int from = (int) Math.floor(y + up), to = (int) Math.floor(y - down) - 1;
        for (int by = from; by >= to; by--) {
            if (by < 1 || !solid(c, x, by + 0.5, z) || solid(c, x, by + 1.5, z) || solid(c, x, by + 2.5, z)) continue;
            return by + (solid(c, x, by + 0.9, z) ? 1 : solid(c, x, by + 0.7, z) ? 0.75 : 0.5);          // a road's ramp, a stair, a rug's edge: on it, not over it
        }
        return Double.NaN;
    }

    /** Whether one can stand with feet at exactly this height: ground under them, room for a person over it. */
    static boolean stands(World w, double x, double y, double z) {
        ChunkStore c = w.getChunkStore();
        return solid(c, x, y - 0.5, z) && !solid(c, x, y + 0.5, z) && !solid(c, x, y + 1.5, z);
    }

    /** Whether nothing solid stands between two points. */
    static boolean clear(World w, Vector3d a, Vector3d b) {
        ChunkStore c = w.getChunkStore();
        double d = a.distance(b);
        int n = (int) Math.ceil(d / 0.6);
        for (int i = 1; i < n; i++) {
            double t = i / (double) n;
            if (solid(c, a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t)) return false;
        }
        return true;
    }

    /** How far along the line from a to b a camera can stand before something solid is in its way, as a share of the line. */
    static double free(World w, Vector3d a, Vector3d b) {
        ChunkStore c = w.getChunkStore();
        double d = a.distance(b);
        int n = (int) Math.ceil(d / 0.4);
        for (int i = 1; i <= n; i++) {
            double t = i / (double) n;
            if (solid(c, a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t)) return Math.max(0, (i - 2.0) / n);
        }
        return 1;
    }
}
