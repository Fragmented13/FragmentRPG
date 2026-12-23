package dev.fragment.rpg.world;

import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.asset.type.gameplay.GameplayConfig;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.RoadFinder;
import dev.fragment.rpg.land.Trail;

import java.io.DataOutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.zip.GZIPOutputStream;

/**
 * Proves the lands with no player, in the PC's VM: a full boot with -Dfragment.rpg.land=woods:21,steppe:22 makes each
 * land, walks its road in thought over the blocks as they lie, writes them down for a picture of our own, removes it and
 * stops the server. Without the property nothing of this runs.
 */
final class LandCheck {
    private LandCheck() { }

    static final String ASK = "fragment.rpg.land";

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("LANDCHECK " + f, a);
    }

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> plugin.getTaskRegistry().schedule(() -> {
            CompletableFuture<Void> all = CompletableFuture.completedFuture(null);
            for (String s : System.getProperty(ASK).split(",")) all = all.thenCompose(v -> one(s.split(":")).exceptionally(ex -> {      // the others are still looked at
                say("FAILED %s: %s", s, ex);
                return null;
            }));
            all.whenComplete((v, ex) -> {
                if (ex != null) {
                    say("FAILED %s", ex);
                    ex.printStackTrace();
                } else {
                    say("DONE");
                }
                HytaleServer.get().shutdownServer();
            });
        }, 2, TimeUnit.SECONDS));
    }

    private static CompletableFuture<Void> one(String[] p) {
        long t = System.nanoTime();
        return Realm.make(p[0], Long.parseLong(p[1]), Universe.get().getDefaultWorld(), new Transform(0.5, 100, 0.5), s -> say("says: %s", s)).thenComposeAsync(r -> CompletableFuture.supplyAsync(() -> {
            say("%s seed %s: ready to enter after %.1f s, %d clearings", p[0], p[1], (System.nanoTime() - t) / 1e9, r.clearings().size());
            return r;
        }, r.world())).thenCompose(r -> r.ready(r.size() - 1).thenApply(v -> r)).thenCompose(r -> dressed(r, p.length > 2 ? p[2] : "walk").thenApplyAsync(v -> {
            say("%s seed %s: the whole road stands and is dressed after %.1f s", p[0], p[1], (System.nanoTime() - t) / 1e9);
            if (p.length < 3 || !Set.of("ground", "sites", "folk").contains(p[2])) look(r, p[0] + "-" + p[1] + (p.length > 2 ? "-" + p[2] : ""));
            return r;
        }, r.world())).thenCompose(r -> {
            String name = r.world().getName();
            r.remove();
            CompletableFuture<Void> gone = new CompletableFuture<>();
            long u = System.nanoTime();
            wait(name, u, gone);
            return gone;
        });
    }

    /** "walk": as /rpg walk shows a land. "all1", "all2"...: every plan of sites.json, thirteen a land, one line each. "ground": the road alone, for many lands in one boot. "sites": the drawn camp and places, each laid, walked and taken away (SitesCheck). "folk": everybody who stands at a stop, met, asked and answered (FolkCheck). */
    private static CompletableFuture<Void> dressed(Realm r, String how) {
        if (how.equals("ground")) return CompletableFuture.completedFuture(null);
        if (how.equals("sites")) return SitesCheck.all(r);
        if (how.equals("folk")) return FolkCheck.all(r);
        if (!how.startsWith("all")) return Walk.show(r);
        List<String[]> stops = new ArrayList<>();
        for (String k : SitePlans.keys()) {
            if (k.equals("gate") || k.startsWith("doing.") || k.startsWith("mouth.") || k.startsWith("fork.") || k.equals("elite")) continue;
            int dot = k.indexOf('.');
            stops.add(new String[]{dot < 0 ? k : k.substring(0, dot), dot < 0 ? null : k.substring(dot + 1)});
        }
        String[] doing = {"eating", "asleep", "sharpening", "watching", "waiting"};
        int from = 13 * (Integer.parseInt(how.substring(3)) - 1);
        CompletableFuture<Void> all = Sites.dress(r, 0, "gate", null, null, List.of()).thenAccept(s -> told(0, s, 0));
        for (int k = from; k < Math.min(from + 13, stops.size()); k++) {
            String[] s = stops.get(k);
            int i = k - from + 1, n = k;
            all = all.thenCompose(v -> {
                long t = System.nanoTime();
                return Sites.dress(r, i, s[0], s[1], s[0].equals("fight") ? doing[n % 5] : null, List.of(new double[]{0.9}, new double[]{0.5}, new double[]{0.4})).thenAccept(q -> told(i, q, (System.nanoTime() - t) / 1e6));
            });
        }
        return all;
    }

    private static void told(int i, Site s, double ms) {
        say("site %d: %s %s in %.0f ms: %d foes, things %s, stations %s, %d seats, %d ways", i, s.kind(), s.id(), ms, s.foes().size(), s.things().keySet(), s.stations().keySet(), s.seats().size(), s.ways().size());
    }

    private static void wait(String name, long since, CompletableFuture<Void> gone) {
        RpgPlugin.get().getTaskRegistry().schedule(() -> {
            boolean still = Universe.get().getWorld(name) != null;
            if (still && System.nanoTime() - since < 20_000_000_000L) {
                wait(name, since, gone);
                return;
            }
            say("removed: %s, after %.0f ms", !still, (System.nanoTime() - since) / 1e6);
            gone.complete(null);
        }, 200, TimeUnit.MILLISECONDS);
    }

    /** The rules in force, the road as the blocks have it, and the blocks themselves. */
    private static void look(Realm r, String name) {
        World w = r.world();
        GameplayConfig g = w.getGameplayConfig();
        say("rules: breaking %s, placing %s, movement %s, fall damage %s, creatures %s, weather %s, sun %.0f%%", g.getWorldConfig().isBlockBreakingAllowed(null), g.getWorldConfig().isBlockPlacementAllowed(),
                g.getPlayerConfig().getMovementConfigId(), w.getWorldConfig().isFallDamageEnabled(), w.getWorldConfig().isSpawningNPC(), w.getWorldConfig().getForcedWeather(),
                w.getWorldConfig().getClientEffects().getSunHeightPercent());
        Trail t = r.trail;
        LandMap m = new LandMap(t.map.x0, t.map.z0, t.map.w, t.map.d);
        for (int cx = m.x0 >> 5; cx < m.x0 + m.w >> 5; cx++) for (int cz = m.z0 >> 5; cz < m.z0 + m.d >> 5; cz++) Ground.read(w, m, cx, cz);
        Cells c = new Cells(w);
        int steps = 0, high = 0, stopped = 0, off = 0;
        StringBuilder where = new StringBuilder();
        for (RoadFinder.Leg l : t.legs) {
            int last = Integer.MIN_VALUE;
            for (int[] q : l.way()) {
                int y = t.floor(q[0], q[1]);
                if (!Ground.solid(c.id(q[0], y, q[1]))) {
                    off++;
                    where.append(" no ground but '").append(c.name(q[0], y, q[1])).append("' at ").append(q[0]).append(' ').append(y).append(' ').append(q[1]);
                }
                if (Ground.solid(c.id(q[0], y + 1, q[1])) || Ground.solid(c.id(q[0], y + 2, q[1]))) {
                    stopped++;
                    if (where.length() < 160) where.append(' ').append(c.name(q[0], y + 1, q[1])).append('/').append(c.name(q[0], y + 2, q[1])).append(" at ").append(q[0]).append(' ').append(y).append(' ').append(q[1]);
                }
                if (last != Integer.MIN_VALUE) {
                    steps++;
                    if (Math.abs(y - last) > 1) high++;
                }
                last = y;
            }
        }
        int near = 99, ends = 0;
        for (RoadFinder.Leg l : t.legs) for (int[] q : l.way()) near = Math.min(near, t.map.brink(q[0], q[1]));
        for (byte v : t.map.cover) if (v == LandMap.VOID) ends++;
        say("where the land ends: %d columns with no ground, the road never nearer to them than %d%s; from the middle of the land's south side the road is %.0f away", ends, near, near == 99 ? " or more" : "",
                r.corridor.away(t.map.x0 + t.map.w / 2.0, t.map.z0 + t.map.d));
        say("the road over the blocks: %d steps, %d over one block, %d with no ground, %d with something in the way%s", steps, high, off, stopped, where);
        for (int i = 0; i < t.stops.size(); i++) {
            LandMap.Spot s = t.stops.get(i);
            int bare = 0, all = 0;
            for (int x = s.x() - 9; x <= s.x() + 9; x++) for (int z = s.z() - 9; z <= s.z() + 9; z++) {
                if (Math.hypot(x - s.x(), z - s.z()) > 9) continue;
                all++;
                if (Ground.solid(c.id(x, s.y(), z)) && !Ground.solid(c.id(x, s.y() + 1, z))) bare++;
            }
            Clearing k = r.clearings().get(i);
            say("  %d at %d %d %d, %d of %d columns free to stand on, in %.0f out %.0f degrees", i, s.x(), s.y(), s.z(), bare, all, Math.toDegrees(k.yawIn()), Math.toDegrees(k.yawOut()));
        }
        // pits: a column that lies three or more under all its four neighbours, near the road
        int pits = 0;
        StringBuilder holes = new StringBuilder();
        for (int x = m.x0 + 1; x < m.x0 + m.w - 1; x++) for (int z = m.z0 + 1; z < m.z0 + m.d - 1; z++) {
            int y = m.y(x, z), low = Math.min(Math.min(m.y(x + 1, z), m.y(x - 1, z)), Math.min(m.y(x, z + 1), m.y(x, z - 1)));
            if (y == LandMap.NONE || low == LandMap.NONE || low - y < 3 || m.cover(x, z) != LandMap.FREE || r.corridor.away(x + 0.5, z + 0.5) > 25) continue;
            pits++;
            if (holes.length() < 90) holes.append(' ').append(x).append(' ').append(y).append(' ').append(z);
        }
        say("pits within 25 blocks of the road: %d%s", pits, holes);
        try {
            write(r, c, name);
        } catch (Exception e) {
            Quiet.once("writing a land down", e);
        }
    }

    /** A land's ground as numbers, for the road's search to be tried on it again without the game; only where a check asked for it. */
    static void keep(LandMap m, String name) {
        String out = System.getProperty("fragment.rpg.out");
        if (out == null) return;
        try (DataOutputStream o = new DataOutputStream(new GZIPOutputStream(Files.newOutputStream(Path.of(out, "ground-" + name.replace('/', '-') + ".gz")), 1 << 16))) {
            for (int v : new int[]{m.x0, m.z0, m.w, m.d}) o.writeInt(v);
            for (short v : m.ground) o.writeShort(v);
            o.write(m.cover);
        } catch (Exception e) {
            Quiet.once("keeping a land's ground", e);
        }
    }

    /** The land's blocks as numbers, for a picture of our own: the box, the names, the cells, the road. */
    private static void write(Realm r, Cells c, String name) throws Exception {
        LandMap m = r.trail.map;
        int lo = 319, hi = 0;
        for (short g : m.ground) if (g != LandMap.NONE) {
            lo = Math.min(lo, g);
            hi = Math.max(hi, g);
        }
        lo = Math.max(0, lo - 3);
        hi = Math.min(319, hi + 40);
        Path f = Path.of(System.getProperty("fragment.rpg.out", "."), "blocks-" + name.replace('/', '-') + ".gz");
        Map<Integer, Integer> of = new LinkedHashMap<>();
        byte[] cells = new byte[2 * m.w * m.d * (hi - lo + 1)];
        int k = 0;
        for (int y = lo; y <= hi; y++) for (int z = m.z0; z < m.z0 + m.d; z++) for (int x = m.x0; x < m.x0 + m.w; x++) {
            int id = c.id(x, y, z);
            int n = id > 0 ? of.computeIfAbsent(id, q -> of.size() + 2) : c.wet(x, y, z) ? 1 : 0;
            cells[k++] = (byte) (n >> 8);
            cells[k++] = (byte) n;
        }
        try (DataOutputStream o = new DataOutputStream(new GZIPOutputStream(Files.newOutputStream(f), 1 << 16))) {
            for (int v : new int[]{m.x0, lo, m.z0, m.w, hi - lo + 1, m.d, of.size()}) o.writeInt(v);
            for (int id : of.keySet()) o.writeUTF(Cells.name(id));
            o.write(cells);
            o.writeInt(r.trail.stops.size());
            for (LandMap.Spot s : r.trail.stops) for (int v : new int[]{s.x(), s.y(), s.z()}) o.writeInt(v);
            for (RoadFinder.Leg l : r.trail.legs) {
                o.writeInt(l.way().size());
                for (int[] p : l.way()) for (int v : new int[]{p[0], r.trail.floor(p[0], p[1]), p[1]}) o.writeInt(v);
            }
        }
        say("written down: %s, %d kinds of block; quietly failed: %s", f.getFileName(), of.size(), Quiet.report().replace('\n', ';'));
    }
}
