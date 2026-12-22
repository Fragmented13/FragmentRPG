package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import dev.fragment.rpg.land.LandMap;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;

/**
 * The plainest dress of a stop: single blocks of the game's on a bare clearing, everything at a fixed place of it. What a
 * journey is played on until Sites.dress stands, with its signatures; kept for a land that has none.
 */
final class PlainSites {
    private PlainSites() { }

    private static final Map<String, List<BlockSelection>> UNDO = new HashMap<>();

    /** A clearing's own directions: f ahead (the way one comes in), r to its right, from its middle. */
    private record Lie(Realm realm, Clearing c, double fx, double fz) {
        Vector3d at(double f, double r) {
            Vector3d m = c.middle();
            double x = m.x + fx * f - fz * r, z = m.z + fz * f + fx * r;
            double y = Feet.floor(realm.world(), x, m.y, z, 2.2, 3);
            return new Vector3d(x, Double.isNaN(y) ? m.y : y, z);
        }

        float yaw(double df, double dr) {
            return Realm.yaw(fx * df - fz * dr, fz * df + fx * dr);
        }
    }

    static CompletableFuture<Site> dress(Realm realm, int i, String kind, String id, String doing, List<double[]> foes) {
        Clearing c = realm.clearings().get(i);
        double fx = -Math.sin(c.yawIn()), fz = -Math.cos(c.yawIn());
        Lie l = new Lie(realm, c, fx, fz);
        String key = realm.world().getName() + ":" + i + (kind.equals("fork") ? ":fork" : "");
        List<BlockSelection> undo = UNDO.remove(key);
        if (undo != null) for (int k = undo.size() - 1; k >= 0; k--) undo.get(k).place(null, realm.world(), null, null);
        List<BlockSelection> done = new ArrayList<>();
        UNDO.put(key, done);
        List<Spot> at = new ArrayList<>(), seats = new ArrayList<>(), ways = new ArrayList<>();
        Map<String, Spot> things = new LinkedHashMap<>(), stations = new LinkedHashMap<>();
        int n = foes.size();
        for (int k = 0; k < n; k++) {
            double r = (k - (n - 1) / 2.0) * 2.6, f = 3.2 + (k % 2) * 1.5;
            Vector3d p = l.at(f, r);
            float yaw = "eating".equals(doing) || "sharpening".equals(doing) ? l.yaw(3.6 - f, -r) : "asleep".equals(doing) ? l.yaw(0.4, k % 2 == 0 ? 1 : -1) : l.yaw(-1, 0);
            at.add(new Spot("foe" + k, p, yaw, 0, null));
        }
        switch (kind) {
            case "place" -> {
                switch (id) {
                    case "camp" -> {
                        thing(l, done, things, "near", 0, -5, "Furniture_Crude_Chest_Small");
                        thing(l, done, things, "middle", 5.5, 0, "Furniture_Crude_Chest_Small");
                        thing(l, done, things, "far", 6.5, 5, "Furniture_Crude_Chest_Small");
                    }
                    case "seam" -> {
                        thing(l, done, things, "thin", -1, -6, "Rock_Stone");
                        thing(l, done, things, "thick", 4, -6, "Rock_Stone");
                        thing(l, done, things, "deep", 7, 1, "Rock_Stone");
                    }
                    default -> {
                        thing(l, done, things, "ledge", 0, 6, "Furniture_Village_Crate");
                        thing(l, done, things, "loft", 4, 6, "Furniture_Crude_Chest_Small");
                        thing(l, done, things, "top", 7, 3, "Furniture_Crude_Torch");
                    }
                }
            }
            case "event" -> thing(l, done, things, "speaker", 2, 0, "Furniture_Kweebec_Lantern");
            case "trader" -> thing(l, done, things, "trader", 2, 0, "Furniture_Village_Crate");
            case "shrine" -> thing(l, done, things, "shrine", 2, 0, "Furniture_Kweebec_Lantern");
            case "camp" -> {
                set(realm, done, l.at(0, 0), "Bench_Campfire");
                thing(l, done, stations, "cook", 1.8, 1.8, "Furniture_Village_Crate");
                thing(l, done, stations, "train", 5, -4.5, "Furniture_Village_Crate");
                thing(l, done, stations, "sharpen", 5, 4.5, "Bench_Weapon");
                thing(l, done, stations, "scout", -5.5, 5, "Furniture_Crude_Torch");
                thing(l, done, stations, "watch", -5.5, -5, "Furniture_Crude_Torch");
                thing(l, done, stations, "sleep", 0, -6.5, "Furniture_Crude_Bed");
                stations.put("talk", new Spot("talk", l.at(-1.8, 0), l.yaw(1, 0), 1.6, null));
                thing(l, done, stations, "trader", 0, 6.8, "Furniture_Village_Crate");
                thing(l, done, stations, "pack", -3, 3.4, "Furniture_Crude_Chest_Small");
                stations.put("road", new Spot("road", l.at(8.5, 0), l.yaw(1, 0), 2.2, null));
                for (int k = 0; k < 4; k++) {
                    double a = Math.toRadians(-150 + 100 * k);
                    seats.add(new Spot("seat" + k, l.at(Math.cos(a) * 2.6, Math.sin(a) * 2.6), l.yaw(-Math.cos(a), -Math.sin(a)), 0, null));
                }
            }
            case "fork" -> {
                int m = Math.max(2, id == null ? 2 : Integer.parseInt(id));
                for (int k = 0; k < m; k++) {
                    double r = m == 1 ? 0 : (k - (m - 1) / 2.0) * (m == 2 ? 7 : 5);
                    Vector3d p = l.at(8.2, r);
                    ways.add(new Spot("way" + k, p, l.yaw(1, 0), 1.6, null));
                    set(realm, done, l.at(8.8, r + 1.6), "Furniture_Crude_Torch");
                }
            }
            default -> { }
        }
        Site s = new Site(kind, id, l.at(-5, 0), c.yawIn(), List.copyOf(at), things, stations, seats, ways, new Vector3d(c.middle()), c.yawIn());
        return CompletableFuture.completedFuture(s);
    }

    private static void thing(Lie l, List<BlockSelection> done, Map<String, Spot> into, String id, double f, double r, String block) {
        Vector3d p = l.at(f, r);
        Vector3i b = set(l.realm(), done, p, block);
        into.put(id, new Spot(id, p, l.yaw(-f, -r), 2.3, b));
    }

    /** A block on the ground at a point; where it stands, or null if the game has no such block. */
    private static Vector3i set(Realm r, List<BlockSelection> done, Vector3d p, String block) {
        int x = (int) Math.floor(p.x), y = (int) Math.floor(p.y + 0.01), z = (int) Math.floor(p.z);
        if (y <= LandMap.NONE) return null;
        BlockSelection s = new BlockSelection();
        Ground.block(s, block, x, y, z, 0);
        if (s.getBlockCount() == 0) return null;
        s.tryFixFiller(true);
        done.add(s.place(null, r.world(), null, null));
        return new Vector3i(x, y, z);
    }
}
