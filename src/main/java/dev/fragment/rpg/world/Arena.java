package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.hypixel.hytale.math.util.MathUtil;
import com.hypixel.hytale.protocol.BlockMaterial;
import com.hypixel.hytale.server.core.modules.collision.WorldUtil;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * Where a fight stands: laid out from the player's feet and the way they face. Forward points from the party to the
 * enemies; the arena's middle is the middle of the lane between the two fronts. A fight works its seats out for the
 * units that are there (dev.fragment.rpg.stage.Stage) and the player stands in the hero's, wherever that falls: the
 * middle is found from it ({@link #forSeat}). The engine checks keep P2's fixed seats from stage.json "checks", with the
 * player in the first party seat ({@link #around}). Nothing in the world is changed.
 */
final class Arena {
    /** Unit vectors on the ground: forward (party to enemies) and right. */
    final double fx, fz, rx, rz;
    /** The yaw a unit of the party faces with, and the enemies' (Hytale's: forward is (-sin yaw, -cos yaw)). */
    final float partyYaw, enemyYaw;
    /** The middle of the arena, on the ground at the player's feet. */
    final Vector3d middle;
    final List<Vector3d> partySeats = new ArrayList<>(), enemySeats = new ArrayList<>();
    /** Why the spot was refused; null if it is fine. */
    final String problem;
    private final ChunkStore chunks;
    private final double slack;

    /** An arena whose middle lies so that the player's feet are at [f, r] of it; its seat lists start empty. */
    private Arena(Vector3d feet, double yaw, Look look, World world, double f, double r) {
        fx = -Math.sin(yaw);
        fz = -Math.cos(yaw);
        rx = Math.cos(yaw);
        rz = -Math.sin(yaw);
        partyYaw = (float) yaw;
        enemyYaw = (float) (yaw + Math.PI);
        middle = new Vector3d(feet.x - fx * f - rx * r, feet.y, feet.z - fz * f - rz * r);
        slack = look.num("groundSlack", 1.6);
        chunks = world.getChunkStore();
        problem = null;
    }

    /** A fight's arena: the player stands in the hero's seat, [f, r] from the lane's middle. The fight fills the seat lists. */
    static Arena forSeat(Vector3d feet, double yaw, Look look, World world, double f, double r) {
        return new Arena(feet, yaw, look, world, f, r);
    }

    private Arena(Vector3d feet, double yaw, Look look, World world) {
        fx = -Math.sin(yaw);
        fz = -Math.cos(yaw);
        rx = Math.cos(yaw);
        rz = -Math.sin(yaw);
        partyYaw = (float) yaw;
        enemyYaw = (float) (yaw + Math.PI);
        JsonArray party = look.checks().getAsJsonArray("partySeats"), enemies = look.checks().getAsJsonArray("enemySeats");
        double[] you = Look.pair(party.get(0));
        middle = new Vector3d(feet.x - fx * you[0] - rx * you[1], feet.y, feet.z - fz * you[0] - rz * you[1]);
        slack = look.num("groundSlack", 1.6);
        String why = null;
        chunks = world.getChunkStore();
        for (int i = 0; i < party.size(); i++) {
            Vector3d s = i == 0 ? new Vector3d(feet) : seat(Look.pair(party.get(i)));
            if (i > 0) why = why != null ? why : ground(chunks, s, feet.y, slack, "a party seat");
            partySeats.add(s);
        }
        for (int i = 0; i < enemies.size(); i++) {
            Vector3d s = seat(Look.pair(enemies.get(i)));
            why = why != null ? why : ground(chunks, s, feet.y, slack, "an enemy seat");
            enemySeats.add(s);
        }
        problem = why;
    }

    static Arena around(Vector3d feet, double yaw, Look look, World world) {
        return new Arena(feet, yaw, look, world);
    }

    /** Where a point of the world lies in the lane: {f, r} from the middle. */
    double[] lane(Vector3d p) {
        double dx = p.x - middle.x, dz = p.z - middle.z;
        return new double[]{dx * fx + dz * fz, dx * rx + dz * rz};
    }

    /** A point [forward, right] from the middle, at the middle's height. */
    Vector3d seat(double[] fr) {
        return at(fr[0], fr[1], 0);
    }

    Vector3d at(double f, double r, double up) {
        return new Vector3d(middle.x + fx * f + rx * r, middle.y + up, middle.z + fz * f + rz * r);
    }

    Vector3d at(JsonObject fru) {
        return at(fru.get("f").getAsDouble(), fru.get("r").getAsDouble(), fru.get("u").getAsDouble());
    }

    /**
     * A fight's seat stands at the floor the player stands on (fault 1 of the P3 plan: the Skeleton Archer stood a
     * block down for two fights, in a hole the slack let pass). What is wrong with the seat, or null: no block under it,
     * or a block standing in it. P3.1 lays a floor; this is the guard.
     */
    String floor(Vector3d s) {
        double y = middle.y;
        if (!solid(chunks, s.x, y - 0.5, s.z)) return "has no block under it";
        if (solid(chunks, s.x, y + 0.5, s.z) || solid(chunks, s.x, y + 1.5, s.z)) return "has a block standing in it";
        return null;
    }

    /** The point on the solid ground under it (or just above, within the slack); as it was if there is none. */
    Vector3d grounded(Vector3d p) {
        Vector3d s = new Vector3d(p);
        ground(chunks, s, p.y, slack, "a point");
        return s;
    }

    /** Puts the seat on the solid ground under it; the reason it cannot stand there, or null. */
    private static String ground(ChunkStore chunks, Vector3d s, double feetY, double slack, String what) {
        int top = (int) Math.floor(feetY + slack + 0.01);
        for (int by = top; by >= top - 6; by--) {
            if (solid(chunks, s.x, by + 0.5, s.z)) {
                double y = by + 1;
                if (Math.abs(y - feetY) > slack) return what + " is " + (y > feetY ? "up on a rise" : "down in a dip");
                if (solid(chunks, s.x, y + 0.5, s.z) || solid(chunks, s.x, y + 1.5, s.z)) return what + " is blocked";
                s.y = y;
                return null;
            }
        }
        return what + " has no ground under it";
    }

    private static boolean solid(ChunkStore chunks, double x, double y, double z) {
        long packed = WorldUtil.getPackedMaterialAndFluidAtPosition(chunks, x, y, z);
        return MathUtil.unpackLeft(packed) == BlockMaterial.Solid.ordinal();
    }

    /** The middle of a side's front line: where an area skill's wave rolls and the camera looks when it hits everyone. */
    Vector3d line(boolean enemies, int count) {
        List<Vector3d> seats = enemies ? enemySeats : partySeats;
        double x = 0, y = 0, z = 0;
        int n = Math.max(1, Math.min(count, seats.size()));
        for (int i = 0; i < n; i++) {
            x += seats.get(i).x;
            y += seats.get(i).y;
            z += seats.get(i).z;
        }
        return new Vector3d(x / n, y / n, z / n);
    }
}
