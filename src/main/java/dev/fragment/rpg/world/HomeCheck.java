package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomePlan;
import org.joml.Vector3d;

import java.io.BufferedWriter;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.zip.GZIPOutputStream;

/**
 * Proves home with no player, in the PC's VM: a full boot with -Dfragment.rpg.home=1,2,3 puts up each of those stages,
 * reads every block back, walks it in thought from the gate to everybody's side, writes the blocks down for a picture of
 * our own, turns each stage into the next as a homecoming does, and stops the server. Without the property nothing of
 * this runs.
 */
final class HomeCheck {
    private HomeCheck() { }

    static final String ASK = "fragment.rpg.home";
    private static final UUID NOBODY = new UUID(0x4652414752504731L, 2L);

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("HOMECHECK " + f, a);
    }

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> plugin.getTaskRegistry().schedule(() -> {
            CompletableFuture<Void> all = CompletableFuture.completedFuture(null);
            for (String s : System.getProperty(ASK).split(",")) all = all.thenCompose(v -> one(Integer.parseInt(s.trim())).exceptionally(ex -> {
                say("FAILED %s: %s", s, ex);
                ex.printStackTrace();
                return null;
            }));
            all.whenComplete((v, ex) -> {
                say(ex == null ? "DONE" : "FAILED %s", ex);
                HytaleServer.get().shutdownServer();
            });
        }, 2, TimeUnit.SECONDS));
    }

    private static CompletableFuture<Void> one(int stage) {
        long t = System.nanoTime();
        HomePlan plan = Homes.plan();
        return Home.make(NOBODY, new HomeBook(), plan, RpgPlugin.get().look(), stage, Home.WON_HOUR, Universe.get().getDefaultWorld(), new Transform(0.5, 100, 0.5)).thenComposeAsync(h -> {
            Homes.open(h);
            CompletableFuture<Home> later = new CompletableFuture<>();
            RpgPlugin.get().getTaskRegistry().schedule(() -> later.complete(h), 2500, TimeUnit.MILLISECONDS);      // the people settle in
            return later;
        }).thenComposeAsync(h -> CompletableFuture.supplyAsync(() -> {
            say("stage %d (%s): ready to enter after %.1f s, 2.5 s of it waited here", stage, plan.stage(stage).name(), (System.nanoTime() - t) / 1e9);
            look(h, "" + stage);
            return h;
        }, h.world)).thenCompose(h -> {
            CompletableFuture<Home> grown = new CompletableFuture<>();
            long g = System.nanoTime();
            h.world.execute(() -> {                                  // on to the next stage; at the last one everybody's lost thing comes home at once
                List<HomeBook.Walked> runs = new ArrayList<>(List.of(new HomeBook.Walked(true, false, ""), new HomeBook.Walked(false, false, ""), new HomeBook.Walked(true, true, "")));
                if (stage >= plan.stages().size()) for (String who : plan.everybody()) runs.add(new HomeBook.Walked(true, false, who));
                int to = Math.min(stage + 1, plan.stages().size());
                h.become(to, plan.left(plan.stage(to).steps()), runs, true);
                wait(h, g, grown);
            });
            return grown;
        }).thenComposeAsync(h -> CompletableFuture.supplyAsync(() -> {
            look(h, stage < plan.stages().size() ? stage + "-" + (stage + 1) : stage + "-found");
            Homes.close(h);
            return (Void) null;
        }, h.world));
    }

    private static void wait(Home h, long since, CompletableFuture<Home> done) {
        RpgPlugin.get().getTaskRegistry().schedule(() -> {
            if (h.building() && System.nanoTime() - since < 60_000_000_000L) {
                wait(h, since, done);
                return;
            }
            say("grew in %.1f s", (System.nanoTime() - since) / 1e9);
            done.complete(h);
        }, 200, TimeUnit.MILLISECONDS);
    }

    /** Every block as the world has it against what was meant, who is there, and who can be walked up to. */
    static void look(Home h, String name) {
        World w = h.world;
        Cells c = new Cells(w);
        int wrong = 0, turned = 0;
        StringBuilder first = new StringBuilder();
        for (Map.Entry<Long, HomeBlocks.Put> e : h.stands().entrySet()) {
            int x = HomeBlocks.x(e.getKey()), y = HomeBlocks.y(e.getKey()), z = HomeBlocks.z(e.getKey()), id = c.id(x, y, z);
            if (e.getValue().wet() ? id > 0 : id != e.getValue().id()) {
                if (wrong++ < 6) first.append(' ').append(Cells.name(e.getValue().id())).append(" is '").append(Cells.name(id)).append("' at ").append(x).append(' ').append(y).append(' ').append(z).append(';');
            } else if (c.turn(x, y, z) != e.getValue().rotation()) {
                turned++;
            }
        }
        say("stage %s: %d cells meant, %d are something else, %d lie another way%s", name, h.stands().size(), wrong, turned, first);
        Map<Long, Integer> reach = walk(h, c);
        StringBuilder who = new StringBuilder();
        int cut = 0;
        for (HomePeople.Body b : h.people.all()) {
            Ref<EntityStore> ref = b.ref;
            TransformComponent tc = ref == null || !ref.isValid() ? null : w.getEntityStore().getStore().getComponent(ref, TransformComponent.getComponentType());
            Vector3d at = tc == null ? null : tc.getPosition();
            Integer near = null;
            for (int dx = -2; dx <= 2; dx++) for (int dz = -2; dz <= 2; dz++) for (int dy = -1; dy <= 1; dy++) {
                Integer s = reach.get(HomeBlocks.at((int) Math.floor(b.at.x) + dx, (int) Math.floor(b.at.y) + dy, (int) Math.floor(b.at.z) + dz));
                if (s != null && (near == null || s < near)) near = s;
            }
            if (near == null) cut++;
            int under = c.id((int) Math.floor(b.at.x), (int) Math.floor(b.at.y - 0.05), (int) Math.floor(b.at.z));
            who.append(' ').append(b.is.who()).append(at == null ? " (NOT HERE)" : String.format(" %.1f %.1f %.1f on '%s', %s steps from the gate;", at.x, at.y - HomeBlocks.GROUND, at.z, Cells.name(under), near == null ? "NO WAY, not" : near));
        }
        say("stage %s: %d of %d people here, %d cut off, %d columns can be walked to:%s", name, h.people.all().size(), h.residents().size(), cut, reach.size(), who);
        Map<String, HomePlan.Goal> goals = h.plan.goals(h.stage());
        StringBuilder far = new StringBuilder();
        goals.forEach((k, g) -> {
            for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) for (int dy = -1; dy <= 1; dy++) {
                if (reach.containsKey(HomeBlocks.at((int) Math.floor(g.x()) + dx, (int) Math.floor(g.y() + HomeBlocks.GROUND) + dy, (int) Math.floor(g.z()) + dz))) return;
            }
            far.append(' ').append(k).append(';');
        });
        say("stage %s: %d places to walk to, out of reach:%s", name, goals.size(), far.isEmpty() ? " none" : far);
        try {
            write(h, c, name);
        } catch (Exception e) {
            Quiet.once("writing home down", e);
        }
    }

    /** Where feet can get to from the gate, with one block up or down at a time: steps by place. */
    private static Map<Long, Integer> walk(Home h, Cells c) {
        Vector3d s = h.arrival().getPosition();
        Map<Long, Integer> seen = new HashMap<>();
        ArrayDeque<int[]> open = new ArrayDeque<>();
        int[] a = {(int) Math.floor(s.x), (int) Math.floor(s.y), (int) Math.floor(s.z)};
        seen.put(HomeBlocks.at(a[0], a[1], a[2]), 0);
        open.add(a);
        while (!open.isEmpty() && seen.size() < 60000) {
            int[] p = open.poll();
            int n = seen.get(HomeBlocks.at(p[0], p[1], p[2]));
            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) for (int up = 1; up >= -2; up--) {
                int x = p[0] + d[0], y = p[1] + up, z = p[2] + d[1];
                if (free(c, x, y, z) && free(c, x, y + 1, z) && !free(c, x, y - 1, z) && (up < 1 || free(c, p[0], p[1] + 2, p[2]))) {
                    if (seen.putIfAbsent(HomeBlocks.at(x, y, z), n + 1) == null) open.add(new int[]{x, y, z});
                    break;
                }
            }
        }
        return seen;
    }

    /** The points of a way for feet from a place to within a step of another, one block up or down at a time; empty where there is none. */
    static List<Vector3d> way(Home h, Cells c, Vector3d from, Vector3d to) {
        Map<Long, Long> before = new HashMap<>();
        ArrayDeque<int[]> open = new ArrayDeque<>();
        int[] a = {(int) Math.floor(from.x), (int) Math.floor(from.y + 0.01), (int) Math.floor(from.z)};
        long start = HomeBlocks.at(a[0], a[1], a[2]), end = 0, near = 0;
        double best = 1e9;
        before.put(start, start);
        open.add(a);
        while (!open.isEmpty() && end == 0 && before.size() < 60000) {
            int[] p = open.poll();
            long k = HomeBlocks.at(p[0], p[1], p[2]);
            double d = Math.hypot(p[0] + 0.5 - to.x, p[2] + 0.5 - to.z);
            if (d < best && Math.abs(p[1] - to.y) < 2) {
                best = d;
                near = k;
            }
            if (d < 1.1 && Math.abs(p[1] - to.y) < 1.6) end = k;
            for (int[] q : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) for (int up = 1; up >= -2; up--) {
                int x = p[0] + q[0], y = p[1] + up, z = p[2] + q[1];
                if (free(c, x, y, z) && free(c, x, y + 1, z) && !free(c, x, y - 1, z) && (up < 1 || free(c, p[0], p[1] + 2, p[2]))) {
                    if (before.putIfAbsent(HomeBlocks.at(x, y, z), k) == null) open.add(new int[]{x, y, z});
                    break;
                }
            }
        }
        if (end == 0 && best < 2.6) end = near;                     // somebody stands behind a table: one speaks over it
        List<Vector3d> out = new java.util.LinkedList<>();
        if (end == 0) return out;
        for (long k = end; k != start; k = before.get(k)) out.addFirst(new Vector3d(HomeBlocks.x(k) + 0.5, HomeBlocks.y(k), HomeBlocks.z(k) + 0.5));
        out.add(new Vector3d(HomeBlocks.x(end) + 0.5, HomeBlocks.y(end), HomeBlocks.z(end) + 0.5));
        return new java.util.ArrayList<>(out);
    }

    private static boolean free(Cells c, int x, int y, int z) {
        return !Ground.solid(c.id(x, y, z));
    }

    /** What stands, cell by cell: x y z rotation name, for a picture of our own and to hold against the generator's own sum. */
    private static void write(Home h, Cells c, String name) throws Exception {
        Path f = Path.of(System.getProperty("fragment.rpg.out", "."), "home-" + name + ".txt.gz");
        Set<Long> box = new HashSet<>(h.stands().keySet());
        try (BufferedWriter o = new BufferedWriter(new OutputStreamWriter(new GZIPOutputStream(Files.newOutputStream(f)), StandardCharsets.UTF_8))) {
            for (Long k : box) {
                int x = HomeBlocks.x(k), y = HomeBlocks.y(k), z = HomeBlocks.z(k), id = c.id(x, y, z);
                if (id <= 0) continue;
                o.write(x + " " + (y - HomeBlocks.GROUND) + " " + z + " " + c.turn(x, y, z) + " " + h.stands().get(k).filler() + " " + Cells.name(id) + "\n");
            }
        }
        say("stage %s written down: %s", name, f.getFileName());
    }
}
