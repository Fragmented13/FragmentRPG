package dev.fragment.rpg.world;

import com.hypixel.hytale.math.shape.Box;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.protocol.BlockMaterial;
import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.asset.type.blockhitbox.BlockBoundingBoxes;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import dev.fragment.rpg.land.Footing;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.RoadFinder;
import org.joml.Vector3d;

import java.io.DataOutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.zip.GZIPOutputStream;

/**
 * Proves the drawn camps and places with no player, in the PC's VM: a full boot with
 * -Dfragment.rpg.places=woods:21:camp+camp+place.camp lays each into the land where such a stop may be, walks it in the
 * world's own blocks from the road before it to the road behind it, looks through every camera shot, writes the blocks
 * down for a picture of our own, takes it away again and compares. Without the property nothing of this runs.
 */
final class PlaceCheck {
    private PlaceCheck() { }

    static final String ASK = "fragment.rpg.places";
    private static final int ROUND = 46;

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("PLACECHECK " + f, a);
    }

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> plugin.getTaskRegistry().schedule(() -> {
            CompletableFuture<Void> all = CompletableFuture.completedFuture(null);
            for (String s : System.getProperty(ASK).split(",")) all = all.thenCompose(v -> land(s.split(":")).exceptionally(ex -> {
                say("FAILED %s: %s", s, ex);
                ex.printStackTrace();
                return null;
            }));
            all.whenComplete((v, ex) -> {
                say("DONE%s", ex == null ? "" : " with " + ex);
                HytaleServer.get().shutdownServer();
            });
        }, 2, TimeUnit.SECONDS));
    }

    private static CompletableFuture<Void> land(String[] p) {
        long t = System.nanoTime();
        return Realm.make(p[0], Long.parseLong(p[1]), Universe.get().getDefaultWorld(), new Transform(0.5, 100, 0.5), s -> { }).thenCompose(r -> r.ready(r.size() - 1).thenApplyAsync(v -> r, r.world())).thenCompose(r -> {
            say("%s seed %s stands after %.1f s", p[0], p[1], (System.nanoTime() - t) / 1e9);
            List<Integer> camps = new ArrayList<>(List.of(4, 8, 12)), places = new ArrayList<>(List.of(3, 9, 2, 6, 11));
            CompletableFuture<Void> all = CompletableFuture.completedFuture(null);
            for (String what : p[2].split("\\+")) {
                boolean camp = what.equals("camp");
                List<Integer> of = camp ? camps : places;
                if (of.isEmpty()) continue;
                int i = of.removeFirst();
                all = all.thenComposeAsync(v -> one(r, i, camp ? "camp" : "place", camp ? null : what.substring(what.indexOf('.') + 1)), r.world());
            }
            return all.thenRunAsync(r::remove, r.world());
        });
    }

    private static CompletableFuture<Void> one(Realm r, int i, String kind, String id) {
        LandMap.Spot m = r.trail.stops.get(i);
        String name = r.land() + "-" + r.seed() + "-" + i + "-" + (id == null ? kind : id);
        int[] was = cells(r.world(), m);
        long t = System.nanoTime();
        List<double[]> foes = kind.equals("camp") ? List.of() : List.of(new double[]{0.9}, new double[]{0.5}, new double[]{0.4});
        return Sites.dress(r, i, kind, id, null, foes).thenComposeAsync(s -> {
            say("%s laid in %.0f ms (some ticks): stations %s, things %s, %d foes, %d seats", name, (System.nanoTime() - t) / 1e6, s.stations().keySet(), s.things().keySet(), s.foes().size(), s.seats().size());
            look(r, i, s, Places.plan(r.land(), kind, id), name);
            return Sites.clear(r, i).thenRunAsync(() -> {
                int[] now = cells(r.world(), m);
                int off = 0;
                for (int k = 0; k < now.length; k++) if (now[k] != was[k]) off++;
                say("%s taken away again: %d of %d cells are not as they were", name, off, now.length);
            }, r.world());
        }, r.world());
    }

    /** A world's blocks as boxes that stop a body. */
    static Footing.Boxes boxes(World w) {
        Cells c = new Cells(w);
        return (x, y, z) -> {
            int id = c.id(x, y, z);
            if (id <= 0 || c.filler(x, y, z) != 0) return null;
            BlockType t = BlockType.getAssetMap().getAsset(id);
            if (t == null || t.getMaterial() != BlockMaterial.Solid) return null;
            BlockBoundingBoxes b = BlockBoundingBoxes.getAssetMap().getAsset(t.getHitboxTypeIndex());
            if (b == null) return new double[][]{{x, y, z, x + 1, y + 1, z + 1}};
            BlockBoundingBoxes.RotatedVariantBoxes v = b.get(c.turn(x, y, z));
            Box[] of = v.hasDetailBoxes() ? v.getDetailBoxes() : new Box[]{v.getBoundingBox()};
            double[][] out = new double[of.length][];
            for (int k = 0; k < of.length; k++) out[k] = new double[]{x + of[k].min.x, y + of[k].min.y, z + of[k].min.z, x + of[k].max.x, y + of[k].max.y, z + of[k].max.z};
            return out;
        };
    }

    private static void look(Realm r, int i, Site s, PlacePlan p, String name) {
        LandMap.Spot m = r.trail.stops.get(i);
        Footing.Boxes b = boxes(r.world());
        int x0 = m.x() + p.west - 30, x1 = m.x() + p.east + 30, z0 = m.z() + p.north - 12, z1 = m.z() + p.south + 12;
        Footing f = new Footing(b, x0, m.y() - 14, z0, x1, m.y() + 30, z1);
        // from the road before it, twenty blocks out, to the road behind it
        int[] from = out(r.trail.legs.get(i - 1), m, p, -1), to = i < r.trail.legs.size() ? out(r.trail.legs.get(i), m, p, 1) : null;
        int n = f.walk(from[0] + 0.5, r.trail.floor(from[0], from[1]) + 1, from[1] + 0.5, x0, z0, x1, z1);
        List<String> wrong = new ArrayList<>();
        if (n < 100) wrong.add("the walk ends where it begins, at " + from[0] + " " + from[1]);
        if (to != null && f.near(to[0] + 0.5, r.trail.floor(to[0], to[1]) + 1, to[1] + 0.5) > 1) wrong.add("the road behind it is not reached");
        Map<String, Spot> all = new LinkedHashMap<>(s.stations());
        all.putAll(s.things());
        for (Spot q : s.seats()) all.put(q.id(), q);
        for (Spot q : s.foes()) all.put(q.id(), q);
        for (Map.Entry<String, Spot> e : all.entrySet()) {
            Vector3d at = e.getValue().at();
            if (f.stands(at.x, at.z).stream().noneMatch(q -> Math.abs(q.feet() - at.y) <= 0.6)) wrong.add(e.getKey() + " is inside something or in the air");
            else if (f.near(at.x, at.y, at.z) > 0.75) wrong.add(e.getKey() + " cannot be reached");
        }
        for (String k : p.shots.keySet()) {
            Places.Shot q = Places.shot(s, k);
            int[] hit = Footing.between(b, new double[]{q.eye().x, q.eye().y, q.eye().z}, new double[]{q.at().x, q.at().y, q.at().z}, 0.9);
            if (hit != null) wrong.add("the shot " + k + " meets " + new Cells(r.world()).name(hit[0], hit[1], hit[2]) + " at " + (hit[0] - m.x()) + " " + (hit[1] - m.y()) + " " + (hit[2] - m.z()));
        }
        say("%s walked: %d places, %d spots and %d shots looked at, %s", name, n, all.size(), p.shots.size(), wrong.isEmpty() ? "all of them good" : wrong.size() + " WRONG: " + String.join("; ", wrong));
        try {
            write(r.world(), m, name);
        } catch (Exception e) {
            Quiet.once("writing a place down", e);
        }
        String quiet = Quiet.report();
        if (!quiet.isBlank()) say("quietly failed: %s", quiet.replace('\n', ';'));
    }

    /** The column of a leg some twenty blocks outside a place's ground: step -1 along the leg that comes in, 1 along the one that goes on. */
    private static int[] out(RoadFinder.Leg l, LandMap.Spot m, PlacePlan p, int step) {
        List<int[]> way = l.way();
        int far = 0;
        for (int k = step > 0 ? 0 : way.size() - 1; k >= 0 && k < way.size(); k += step) {
            int[] q = way.get(k);
            if (p.ground(q[0] - m.x(), q[1] - m.z()) == PlacePlan.NONE && ++far >= 20) return q;
        }
        return step > 0 ? way.getLast() : way.getFirst();
    }

    private static int[] cells(World w, LandMap.Spot m) {
        Cells c = new Cells(w);
        int n = 2 * ROUND + 1, k = 0;
        int[] out = new int[n * n * 70];
        for (int y = m.y() - 14; y < m.y() + 56; y++) for (int z = m.z() - ROUND; z <= m.z() + ROUND; z++) for (int x = m.x() - ROUND; x <= m.x() + ROUND; x++) {
            int id = c.id(x, y, z);
            out[k++] = id <= 0 ? c.wet(x, y, z) ? -7 : id : id * 64 + c.turn(x, y, z);
        }
        return out;
    }

    /** The blocks round a clearing with their turns, for a picture of our own: x0, y0, z0 from the middle, the sizes, the names, then two bytes a kind and one a turn. */
    private static void write(World w, LandMap.Spot m, String name) throws Exception {
        Cells c = new Cells(w);
        int n = 2 * ROUND + 1, h = 70;
        Map<Integer, Integer> of = new LinkedHashMap<>();
        byte[] cells = new byte[3 * n * n * h];
        int k = 0;
        for (int y = m.y() - 14; y < m.y() - 14 + h; y++) for (int z = m.z() - ROUND; z <= m.z() + ROUND; z++) for (int x = m.x() - ROUND; x <= m.x() + ROUND; x++) {
            int id = c.id(x, y, z), v = id > 0 ? c.filler(x, y, z) != 0 ? 0 : of.computeIfAbsent(id, q -> of.size() + 2) : c.wet(x, y, z) ? 1 : 0;
            cells[k++] = (byte) (v >> 8);
            cells[k++] = (byte) v;
            cells[k++] = (byte) (v > 1 ? c.turn(x, y, z) : 0);
        }
        Path f = Path.of(System.getProperty("fragment.rpg.out", "."), "place-" + name + ".gz");
        try (DataOutputStream o = new DataOutputStream(new GZIPOutputStream(Files.newOutputStream(f), 1 << 16))) {
            for (int v : new int[]{-ROUND, -14, -ROUND, n, h, n, of.size()}) o.writeInt(v);
            for (int id : of.keySet()) o.writeUTF(Cells.name(id));
            o.write(cells);
        }
        say("written down: %s", f.getFileName());
    }
}
