package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;

/**
 * The drawn camp and places of a land in the real world, asked for with {@code -Dfragment.rpg.land=<land>:<seed>:sites} (LandCheck): each is
 * laid, every spot of it looked at (ground under it, nothing in it, walked to from the way in), then it is taken away again and
 * every cell compared with what was there before. One line each, "SITESCHECK".
 */
final class SitesCheck {
    private SitesCheck() { }

    private static final int AROUND = 36, DOWN = 16, UP = 62;

    private static void say(String f, Object... a) {
        RpgPlugin.get().info("SITESCHECK " + f, a);
    }

    static CompletableFuture<Void> all(Realm r) {
        CompletableFuture<Void> all = CompletableFuture.completedFuture(null);
        int i = 0;
        List<Integer> free = new ArrayList<>();
        for (int k = 1; k < r.size() - 1; k++) if (!Trail.CAMPS.contains(k)) free.add(k);
        for (String[] s : new String[][]{{"camp", null}, {"place", "camp"}, {"place", "ruin"}, {"place", "seam"}, {"place", "stones"}, {"place", "fox"}}) {
            int at = s[0].equals("camp") ? Trail.CAMPS.getFirst() : free.get(i++);
            all = all.thenCompose(v -> one(r, at, s[0], s[1]));
        }
        return all;
    }

    private static CompletableFuture<Void> one(Realm r, int i, String kind, String id) {
        String what = kind + (id == null ? "" : " " + id) + " at clearing " + i;
        PlacePlan p = PlacePlan.of(r.land(), kind, id);
        if (p == null || !p.fits(r.trail, i)) {
            say("%s: %s", what, p == null ? "nothing is drawn" : "it does not fit there");
            return CompletableFuture.completedFuture(null);
        }
        long t = System.nanoTime();
        return CompletableFuture.supplyAsync(() -> cells(r, i), r.world()).thenCompose(before -> Sites.dress(r, i, kind, id, "asleep", kind.equals("camp") ? List.of() : List.of(new double[]{1.4}, new double[]{0.9}, new double[]{0.8})).thenComposeAsync(site -> {
            int[] now = cells(r, i);
            say("%s: laid in %.0f ms, %d cells are others; %s", what, (System.nanoTime() - t) / 1e6, other(before, now), spots(r, i, site));
            played(r, site);
            return Sites.clear(r, i).thenRunAsync(() -> {
                int[] after = cells(r, i);
                say("%s: taken away again, %d cells are not as they were%s", what, other(before, after), other(before, after) == 0 ? "" : ": " + first(r, i, before, after));
            }, r.world());
        }, r.world()));
    }

    /** What a game of a place changes while it is played: the marks of the stones that sing, the plinth and its chest. All of it must go with the place. */
    private static void played(Realm r, Site site) {
        if (!"stones".equals(site.id())) return;
        Cells c = new Cells(r.world());
        Vector3d g = site.things().get("gift").at();
        int x0 = (int) Math.floor(g.x), y0 = (int) Math.floor(g.y + 0.01), z0 = (int) Math.floor(g.z), n = 0;
        for (int k = 0; k < Ring.SILENT.length; k++) {
            List<int[]> cells = new ArrayList<>();
            int id = Cells.find(Ring.SILENT[k]);
            for (int x = x0 - 14; x <= x0 + 14; x++) for (int z = z0 - 14; z <= z0 + 14; z++) for (int y = y0 - 1; y < y0 + 12; y++) if (c.id(x, y, z) == id) cells.add(new int[]{x, y, z});
            n += cells.size();
            for (int again = 0; again < 3; again++) {
                Sites.put(r, site, cells, Ring.SINGING[k], null);
                Sites.put(r, site, cells, Ring.SILENT[k], null);
            }
            Sites.put(r, site, cells, Ring.SINGING[k], null);
        }
        Sites.put(r, site, List.of(new int[]{x0, y0, z0}), Ring.SINGING[0], null);
        Sites.put(r, site, List.of(new int[]{x0, y0 + 1, z0}), Ring.CHEST, null);
        say("place stones: %d marks sing, a chest stands on its plinth", n);
    }

    /** Every cell round a clearing as one number: its block, how it is turned, whether it is wet. */
    private static int[] cells(Realm r, int i) {
        LandMap.Spot s = r.trail.stops.get(i);
        Cells c = new Cells(r.world());
        int w = 2 * AROUND + 1, n = 0;
        int[] out = new int[w * w * (DOWN + UP)];
        for (int x = s.x() - AROUND; x <= s.x() + AROUND; x++) for (int z = s.z() - AROUND; z <= s.z() + AROUND; z++) for (int y = s.y() - DOWN; y < s.y() + UP; y++, n++)
            out[n] = Math.max(0, c.id(x, y, z)) * 128 + (c.turn(x, y, z) & 63) + (c.wet(x, y, z) ? 64 : 0);
        return out;
    }

    /** How many cells are others, but for what the lights of the ways switch (Lights): brambles and mist in their mouths, lamps lit or out. */
    private static int other(int[] a, int[] b) {
        int n = 0;
        for (int k = 0; k < a.length; k++) if (a[k] != b[k] && !(way(a[k]) && way(b[k]))) n++;
        return n;
    }

    private static boolean way(int cell) {
        String n = Cells.name(cell / 128);
        return n.isEmpty() || n.equals("Empty") || n.contains("Bramble") || n.contains("Mist") || n.contains("Lantern") || n.contains("Lamp") || n.contains("Torch");
    }

    private static String first(Realm r, int i, int[] a, int[] b) {
        StringBuilder out = new StringBuilder();
        int w = 2 * AROUND + 1, h = DOWN + UP, said = 0;
        for (int k = 0; k < a.length && said < 5; k++) if (a[k] != b[k] && !(way(a[k]) && way(b[k]))) {
            out.append(said++ == 0 ? "" : ", ").append(k / h / w - AROUND).append(' ').append(k % h - DOWN).append(' ').append(k / h % w - AROUND).append(" was ").append(Cells.name(a[k] / 128)).append(" is ").append(Cells.name(b[k] / 128));
        }
        return out.toString();
    }

    /** What is wrong with the spots of a site, or that nothing is. */
    private static String spots(Realm r, int i, Site site) {
        LandMap.Spot s = r.trail.stops.get(i);
        Cells c = new Cells(r.world());
        int[] in = r.trail.entry(i);
        Set<Long> walked = new HashSet<>();
        ArrayDeque<int[]> open = new ArrayDeque<>();
        for (int up = 0; up <= 2 && open.isEmpty(); up++) if (stands(c, in[0], r.trail.floor(in[0], in[1]) + 1 + up, in[1])) open.add(new int[]{in[0], r.trail.floor(in[0], in[1]) + 1 + up, in[1]});
        while (!open.isEmpty()) {
            int[] q = open.poll();
            if (!walked.add(Patch.key(q[0], q[1], q[2]))) continue;
            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) for (int up = 1; up >= -1; up--) {
                int x = q[0] + d[0], y = q[1] + up, z = q[2] + d[1];
                if (Math.abs(x - s.x()) > AROUND || Math.abs(z - s.z()) > AROUND || !stands(c, x, y, z)) continue;
                open.add(new int[]{x, y, z});
                break;
            }
        }
        Map<String, Spot> all = new LinkedHashMap<>(site.things());
        all.putAll(site.stations());
        for (Spot q : site.seats()) all.put(q.id(), q);
        for (Spot q : site.foes()) all.put(q.id(), q);
        List<String> wrong = new ArrayList<>();
        for (Map.Entry<String, Spot> e : all.entrySet()) {
            if (e.getKey().startsWith("bed:")) continue;                    // one lies on it
            Vector3d at = e.getValue().at();
            int x = (int) Math.floor(at.x), y = (int) Math.floor(at.y + 0.01), z = (int) Math.floor(at.z);
            if (!stands(c, x, y, z)) wrong.add(e.getKey() + " has " + Cells.name(Math.max(0, c.id(x, y, z))) + " on " + Cells.name(Math.max(0, c.id(x, y - 1, z))));
            else if (!walked.contains(Patch.key(x, y, z))) wrong.add(e.getKey() + " is not walked to");
        }
        return all.size() + " spots, " + (wrong.isEmpty() ? "all stood on and walked to" : wrong.size() + " wrong: " + String.join(", ", wrong));
    }

    private static boolean stands(Cells c, int x, int y, int z) {
        return body(c, x, y - 1, z) && !body(c, x, y, z) && !body(c, x, y + 1, z);
    }

    private static boolean body(Cells c, int x, int y, int z) {
        return (c.kind(Math.max(0, c.id(x, y, z))) & Blocks.BODY) != 0;
    }
}
