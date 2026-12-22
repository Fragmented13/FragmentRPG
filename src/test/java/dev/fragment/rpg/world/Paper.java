package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

/** A whole land on paper: found, shaped and dressed by the same steps as Realm and Sites do it in the game, on a land kept in numbers. */
final class Paper {
    final String name;
    final Kept b;
    final Trail t;
    final Lands.Def def;
    final long seed;
    final Lights lights;
    /** What stands at each clearing, and the forks by the clearing they stand before. */
    final Map<Integer, Site> sites = new HashMap<>(), forks = new HashMap<>();
    final Map<Integer, double[]> tops = new HashMap<>();
    final Map<Integer, String> kinds = new HashMap<>();

    private Paper(String name, Kept b, Trail t, Lands.Def def, long seed) {
        this.name = name;
        this.b = b;
        this.t = t;
        this.def = def;
        this.seed = seed;
        lights = new Lights(t.wishes.size());
    }

    /** The lands the game made that are kept on this machine, "woods-21" and on; none elsewhere. */
    static List<String> kept() {
        if (Kept.folder() == null) return List.of();
        try (Stream<Path> f = Files.list(Kept.folder())) {
            return f.map(p -> p.getFileName().toString()).filter(n -> n.startsWith("raw-")).map(n -> n.substring(4, n.length() - 3)).sorted().toList();
        } catch (java.io.IOException e) {
            throw new IllegalStateException(e);
        }
    }

    /** One of them by its name, land and seed, with its road; null where it gives none. */
    static Paper of(String name) {
        try {
            int cut = name.lastIndexOf('-');
            return make(name, Kept.read(Kept.folder().resolve("raw-" + name + ".gz"), Kept.folder()), Lands.get(name.substring(0, cut)), Long.parseLong(name.substring(cut + 1)));
        } catch (java.io.IOException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Finds the road as Realm does, near end first, and shapes every clearing and way; all of it dark and shut. */
    static Paper make(String name, Kept b, Lands.Def def, long seed) {
        LandMap m = new LandMap(b.x0, b.z0, Math.min(b.w, def.length()), b.d);
        for (int cx = m.x0 >> 5; cx <= m.x0 + m.w - 1 >> 5; cx++) for (int cz = m.z0 >> 5; cz <= m.z0 + m.d - 1 >> 5; cz++) Works.read(b, m, cx, cz);
        Trail near = Trail.begin(m, m.x0 + Realm.NEAR, Trail.LAND, Realm.FIRST, seed, true), whole = near == null ? null : near.goOn(Realm.STAND);
        if (whole == null) return null;
        Paper p = new Paper(name, b, whole, def, seed);
        for (int i = 0; i < whole.stops.size(); i++) p.shape(i);
        return p;
    }

    private void shape(int i) {
        LandMap.Spot s = t.stops.get(i);
        int far = t.half(i) + Trail.EASE + 1, x0 = s.x() - far, x1 = s.x() + far, z0 = s.z() - far, z1 = s.z() + far;
        for (int road = 0; i > 0 && t.way(i - 1, road) != null; road++) for (int[] p : t.way(i - 1, road).way()) {
            x0 = Math.min(x0, p[0] - 1);
            x1 = Math.max(x1, p[0] + 1);
            z0 = Math.min(z0, p[1] - 1);
            z1 = Math.max(z1, p[1] + 1);
        }
        b.lay(Works.road(b, t, def, seed, x0, x1, z0, z1));
        if (i > 0) Standing.way(b, b, t, def, seed, i).way(lights, i);
    }

    /** Dresses a clearing, or the fork at its way out, as Sites.dress does. */
    Site dress(int i, String kind, String id, String doing, List<double[]> foes) {
        boolean fork = kind.equals("fork");
        if (fork) lights.fork(i + 1, Integer.parseInt(id));
        Standing s = new Standing(b, b, t, def, seed, i, kind, id, doing, lights.lit(fork ? i + 1 : i));
        while (s.step()) { }
        Site site = s.done(lights, foes);
        (fork ? forks : sites).put(fork ? i + 1 : i, site);
        if (!fork) kinds.put(i, id == null ? kind : kind + " " + id);
        if (!fork && s.top() != null) tops.put(i, s.top());
        b.lay(lights.now(b));
        return site;
    }

    /** The marks at a fork's mouths, as Sites.way sets them. */
    void way(int before, int n, String kind) {
        Dresser m = Standing.mouth(b, b, t, def, seed, forks.get(before), n, kind);
        while (!m.work.isEmpty()) m.work.poll().run();
        for (Lights.Switch l : m.lamps) lights.fork(before, n, l);
        b.lay(lights.now(b));
    }

    void next(int i, int way) {
        b.lay(lights.next(b, i, way));
    }

    /** Every kind of stop once, in the order /rpg walk shows them (Walk.stops). */
    Paper show() {
        String[][] stops = Walk.stops(seed);
        dress(0, "gate", null, null, List.of());
        for (int k = 0; k < stops.length; k++) {
            int i = k + 1;
            dress(i, stops[k][0], stops[k][1], stops[k][2], List.of(new double[]{0.9}, new double[]{0.5}, new double[]{0.4}));
            if (!Trail.FORKS.contains(i + 1)) continue;
            int ways = i == 1 ? 2 : 3;
            dress(i, "fork", String.valueOf(ways), null, List.of());
            way(i + 1, 0, stops[k + 1][0]);
            way(i + 1, 1, i == 1 ? "fight" : "event");
            if (ways > 2) way(i + 1, 2, "shrine");
        }
        return this;
    }

    // ---- on foot

    /** Every cell feet can be in, reached from one cell by steps of one column and no more than one block up or down, {y} by column; within so many blocks of it. */
    Map<Long, Integer> walk(int x, int y, int z, int far) {
        Map<Long, Integer> at = new HashMap<>();
        ArrayDeque<int[]> open = new ArrayDeque<>();
        Map<Long, Integer> seen = new HashMap<>();
        for (int k = 0; k <= 2 && open.isEmpty(); k++) for (int s : new int[]{k, -k}) if (open.isEmpty() && b.stands(x, y + s, z)) open.add(new int[]{x, y + s, z});
        for (int[] o : open) seen.put(Patch.key(o[0], o[1], o[2]), 0);
        while (!open.isEmpty()) {
            int[] c = open.poll();
            at.put(Patch.key(c[0], c[1], c[2]), 1);
            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) for (int up = 1; up >= -1; up--) {
                int nx = c[0] + d[0], ny = c[1] + up, nz = c[2] + d[1];
                if (Math.hypot(nx - x, nz - z) > far || !b.stands(nx, ny, nz) || up == 1 && b.high(c[0], c[1] + 2, c[2]) > 0.1 || up == -1 && b.high(nx, ny + 2, nz) > 0.1) continue;
                if (seen.putIfAbsent(Patch.key(nx, ny, nz), 0) == null) open.add(new int[]{nx, ny, nz});
                break;
            }
        }
        return at;
    }
}
