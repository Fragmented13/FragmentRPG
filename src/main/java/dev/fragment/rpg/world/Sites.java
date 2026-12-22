package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.asset.type.fluid.Fluid;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Noise;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.CompletableFuture;

/**
 * What stands at each kind of stop, built from the plans in rpg/sites.json with the land's own dress (rpg/lands.json).
 * Every clearing lies the same way (Trail): the road comes in from the west and leaves by the east, so ahead is east
 * and right is south. A fight is seen from the south; its scenery stands to the north. On the land's own thread, a few
 * milliseconds a tick.
 */
final class Sites {
    /** The four winds a thing can face, in the order a quarter turn takes them (a prefab's +z is the south). */
    static final String WINDS = "SENW";
    /** What one tick may be given, in nanoseconds. */
    private static final long SHARE = 6_000_000;

    /** What was done to a clearing, to undo when it is dressed for something else. */
    private static final class Dressed {
        final ArrayDeque<BlockSelection> before = new ArrayDeque<>();
        final List<Ref<EntityStore>> captions = new ArrayList<>();
        /** What else is put right once the blocks are back (Places: the heights the road knows). */
        Runnable after;
        Site site;
    }

    /** By realm: clearing i's under i, the fork's at its way out under -1 - i. */
    private static final Map<Realm, Map<Integer, Dressed>> DONE = new java.util.WeakHashMap<>();

    private final Realm r;
    private final World w;
    private final Trail t;
    /** The middle's column and the y feet stand at. */
    private final int cx, cz, cy;
    private final long salt;
    private final Dressed done;
    private final Set<Long> taken = new HashSet<>();
    private final Map<String, int[]> blocks = new LinkedHashMap<>();
    private final Map<String, SitePlans.Step> used = new HashMap<>();
    private final ArrayDeque<Runnable> work = new ArrayDeque<>();
    private BlockSelection cells = new BlockSelection();

    private Sites(Realm r, int cx, int cy, int cz, long salt, Dressed done) {
        this.r = r;
        this.w = r.world();
        this.t = r.trail;
        this.cx = cx;
        this.cy = cy;
        this.cz = cz;
        this.salt = salt;
        this.done = done;
    }

    /**
     * Dresses clearing i for a stop and says where everything is. kind: "gate", "fight", "elite", "mini", "boss", "fork",
     * "place", "event", "trader", "shrine" or "camp" (any case); id: a place's or an event's, and for a fork how many ways
     * it has ("2" to "4"); doing: what the enemies are at ("asleep", "eating", "sharpening", "watching") or null; foes: one
     * entry a body, its width first. A fork stands at clearing i's way out, where the ways to i + 1 part, and leaves what
     * stands at i alone; what the band chooses is then dressed at i + 1. Dressing a clearing again undoes what stood there.
     */
    static CompletableFuture<Site> dress(Realm realm, int i, String kind, String id, String doing, List<double[]> foes) {
        String k = kind.toLowerCase(java.util.Locale.ROOT);
        boolean fork = k.equals("fork");
        return realm.ready(fork ? i + 1 : i).thenComposeAsync(v -> {
            Map<Integer, Dressed> of = DONE.computeIfAbsent(realm, q -> new HashMap<>());
            int key = fork ? -1 - i : i;
            Dressed old = of.remove(key), now = new Dressed();
            if (old != null) undo(realm, old);
            of.put(key, now);
            LandMap.Spot s = realm.trail.stops.get(i);
            int[] at = fork ? realm.trail.parting(i) : new int[]{s.x(), s.y(), s.z()};
            String which = fork && id == null ? realm.land().equals(Lands.keys().getFirst()) ? "2" : "3" : id;
            if (Places.has(realm, k, which)) return Places.dress(realm, i, k, which, foes == null ? List.of() : foes, now.before, q -> now.after = q).thenApply(s2 -> now.site = s2);      // drawn whole: tools/places
            return new Sites(realm, at[0], at[1] + 1, at[2], realm.seed() * 31 + i * 7919L + (fork ? 13 : 0), now).dress(i, k, which, doing, foes == null ? List.of() : foes);
        }, realm.world());
    }

    /** Takes away what stands at clearing i: it is as it was before it was dressed. */
    static CompletableFuture<Void> clear(Realm realm, int i) {
        return CompletableFuture.runAsync(() -> {
            Dressed old = DONE.getOrDefault(realm, Map.of()).remove(i);
            if (old != null) undo(realm, old);
        }, realm.world());
    }

    private static void undo(Realm r, Dressed d) {
        while (!d.before.isEmpty()) d.before.pollLast().placeNoReturn(r.world(), new Vector3i(), r.world().getEntityStore().getStore());
        if (d.after != null) d.after.run();
        Store<EntityStore> store = r.world().getEntityStore().getStore();
        for (Ref<EntityStore> c : d.captions) if (c.isValid()) store.removeEntity(c, RemoveReason.REMOVE);
    }

    private static Dressed of(Realm r, Site site) {
        for (Dressed d : DONE.getOrDefault(r, Map.of()).values()) if (d.site == site) return d;
        return null;
    }

    private CompletableFuture<Site> dress(int i, String kind, String id, String doing, List<double[]> foes) {
        List<SitePlans.Plan> plans = new ArrayList<>();
        switch (kind) {
            case "fight" -> {
                plans.add(one("fight.", i));
                plans.add(plan("doing." + (doing == null ? "waiting" : doing)));
            }
            case "elite" -> {
                plans.add(one("fight.", i));
                plans.add(plan("elite"));
                plans.add(plan("doing." + (doing == null ? "waiting" : doing)));
            }
            case "mini", "boss" -> {
                plans.add(either(kind + "." + r.def.key(), kind));
                plans.add(plan("doing.waiting"));
            }
            case "place" -> plans.add(either("place." + id, "place.camp"));
            case "event" -> plans.add(either("event." + id, "event"));
            case "fork" -> plans.add(either("fork." + id, "fork.3"));
            default -> plans.add(either(kind, "fight.log"));
        }
        for (SitePlans.Plan p : plans) if (p != null) for (SitePlans.Step s : p.steps()) queue(s);
        flush();
        CompletableFuture<Site> made = new CompletableFuture<>();
        run(() -> {
            done.site = site(i, kind, id, plans, foes);
            made.complete(done.site);
        }, made);
        return made;
    }

    private static SitePlans.Plan plan(String key) {
        SitePlans.Plan p = SitePlans.get(key);
        if (p == null) Quiet.note("no plan named " + key + " in sites.json");
        return p;
    }

    private static SitePlans.Plan either(String first, String or) {
        SitePlans.Plan p = SitePlans.get(first);
        return p != null ? p : plan(or);
    }

    /** One of the plans under a prefix, never the same as at the clearing before. */
    private SitePlans.Plan one(String prefix, int i) {
        List<SitePlans.Plan> all = SitePlans.all(prefix);
        int start = (int) (Noise.cell(r.seed(), prefix.length(), 5) * all.size());
        return all.get(Math.floorMod(start + i * 2 + i / all.size(), all.size()));
    }

    /** Does the queued work a share a tick. */
    private void run(Runnable then, CompletableFuture<Site> made) {
        long end = System.nanoTime() + SHARE;
        try {
            while (!work.isEmpty()) {
                work.poll().run();
                if (System.nanoTime() > end && !work.isEmpty()) {
                    Compat.after(w, () -> run(then, made), 1);
                    return;
                }
            }
            then.run();
        } catch (RuntimeException e) {
            Quiet.once("dressing a site", e);
            made.completeExceptionally(e);
        }
    }

    // ---- where things are

    private int x(double a) {
        return cx + (int) Math.round(a);
    }

    private int z(double right) {
        return cz + (int) Math.round(right);
    }

    /** The y of the ground block of a column once the road's earthworks are done. */
    private int ground(int x, int z) {
        return t.floor(x, z);
    }

    private static long col(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }

    private double chance(int x, int z, int n) {
        return Noise.cell(salt + n * 104729L, x, z);
    }

    /** What a plan names, as it is in this land and turned as it should stand. */
    private record Thing(String name, int turn) {
        boolean prefab() {
            return name.contains("/");
        }
    }

    /**
     * "@role" is one of the land's things of that role ("@role.2" its third), "a|b" one of several, anything else itself;
     * "@N" at the end says which way it faces (else face does), a digit how its block is turned. Null for nothing.
     */
    private Thing thing(String what, char face, int x, int z) {
        String[] any = what.split("\\|");
        String s = any.length == 1 ? any[0] : any[(int) (chance(x, z, 3) * any.length)];
        int cut = s.lastIndexOf('@');
        Integer turn = null;
        if (cut > 0) {
            char c = s.charAt(cut + 1);
            if (Character.isDigit(c)) turn = c - '0';
            else face = c;
            s = s.substring(0, cut);
        }
        if (s.startsWith("@")) {
            int dot = s.indexOf('.');
            List<String> list = r.def.dress().get(dot < 0 ? s.substring(1) : s.substring(1, dot));
            if (list == null || list.isEmpty()) {
                Quiet.note("the land " + r.def.key() + " has no " + s);
                return null;
            }
            s = dot < 0 ? list.get((int) (chance(x, z, 7) * list.size())) : list.get(Integer.parseInt(s.substring(dot + 1)) % list.size());
        }
        if (s.isEmpty()) return null;
        char front = 'S';
        cut = s.lastIndexOf('@');
        if (cut > 0) {
            char c = s.charAt(cut + 1);
            if (Character.isDigit(c)) turn = c - '0';
            else front = c;
            s = s.substring(0, cut);
        }
        return new Thing(s, turn != null ? turn : Math.floorMod(WINDS.indexOf(face) - WINDS.indexOf(front), 4));
    }

    /** A single block of a plan into the cells that are gathered. */
    private void lay(String what, int x, int y, int z, char face) {
        Thing h = thing(what, face, x, z + y * 31);
        if (h != null && !h.prefab()) Ground.block(cells, h.name(), x, y, z, h.turn());
    }

    // ---- the steps

    private void queue(SitePlans.Step s) {
        work.add(() -> {
            switch (s.what()) {
                case "put" -> put(s);
                case "mound" -> mound(s);
                case "carve" -> carve(s);
                case "water" -> water(s);
                case "ground" -> soil(s);
                case "scatter" -> scatter(s);
                case "open" -> open(s);
                default -> Quiet.note("a step that is not known: " + s.what());
            }
        });
    }

    /** What single blocks were gathered goes into the world, before a step that must see it and at the end. */
    private void flush() {
        work.add(this::flushNow);
    }

    private void flushNow() {
        if (cells.getBlockCount() == 0 && cells.getFluidCount() == 0) return;
        BlockSelection s = cells;
        cells = new BlockSelection();
        s.tryFixFiller(true);
        done.before.add(s.place(null, w, null, null));
    }

    private void put(SitePlans.Step s) {
        int x = x(s.a()), z = z(s.r());
        Thing h = thing(s.of(), s.face(), x, z);
        if (h == null) return;
        if (h.name().startsWith("#")) {
            build(h.name().substring(1), x, z, s);
            return;
        }
        int[][] feet = h.prefab() ? Ground.feet(h.name(), h.turn()) : new int[][]{{0, 0}};
        if (!s.over()) {                                    // off the road, straight away from it
            int step = z >= cz ? 1 : -1, tries = 0;
            while (onRoad(feet, x, z) && ++tries <= 6) z += step;
            if (tries > 6) return;
        }
        int y = ground(x, z);
        if (y == LandMap.NONE) return;
        if (h.prefab()) {
            flushNow();
            BlockSelection before = Ground.put(w, h.name(), x, y + s.up(), z, h.turn());
            if (before != null) done.before.add(before);
        } else {
            Ground.block(cells, h.name(), x, y + 1 + s.up(), z, h.turn());
        }
        for (int[] f : feet) taken.add(col(x + f[0], z + f[1]));
        if (s.id() != null) {
            blocks.put(s.id(), new int[]{x, y + 1 + s.up(), z});
            used.put(s.id(), s);
        }
    }

    private boolean onRoad(int[][] feet, int x, int z) {
        for (int[] f : feet) if (t.trodden(x + f[0], z + f[1])) return true;
        return false;
    }

    /** One of our own drawings in letters: north is up, a blank leaves the cell, "." clears it. */
    private void build(String key, int x, int z, SitePlans.Step s) {
        SitePlans.Build b = SitePlans.build(key);
        if (b == null) {
            Quiet.note("no build named " + key + " in sites.json");
            return;
        }
        int base = ground(x, z);
        if (base == LandMap.NONE) return;
        for (int l = 0; l < b.layers().size(); l++) {
            List<String> rows = b.layers().get(l);
            for (int row = 0; row < rows.size(); row++) {
                for (int c = 0; c < rows.get(row).length(); c++) {
                    char ch = rows.get(row).charAt(c);
                    if (ch == ' ') continue;
                    int px = x + c - b.col(), pz = z + row - b.row(), py = base + b.low() + l + s.up();
                    taken.add(col(px, pz));
                    if (ch == '.') {
                        cells.addBlockAtWorldPos(px, py, pz, BlockType.EMPTY_ID, 0, 0, 0);
                        continue;
                    }
                    String name = b.keys().get(ch);
                    if (name == null) {
                        Quiet.note("the build " + key + " has no key " + ch);
                        continue;
                    }
                    String id = null;
                    int is = name.indexOf('=');
                    if (is > 0) {
                        id = name.substring(0, is);
                        name = name.substring(is + 1);
                    }
                    lay(name, px, py, pz, 'S');
                    if (id != null) blocks.put(id, new int[]{px, py, pz});
                }
            }
        }
        if (s.id() != null) {
            blocks.put(s.id(), new int[]{x, base + 1 + s.up(), z});
            used.put(s.id(), s);
        }
    }

    /** A hill of rock with the land's own turf on it: use gives how far it reaches right and ahead, high its top. */
    private void mound(SitePlans.Step s) {
        double rr = s.use()[0], ra = s.use()[1];
        for (int x = x(s.a() - ra); x <= x(s.a() + ra); x++) {
            for (int z = z(s.r() - rr); z <= z(s.r() + rr); z++) {
                double dx = (x - cx - s.a()) / ra, dz = (z - cz - s.r()) / rr, d = dx * dx + dz * dz;
                int y = ground(x, z);
                if (d >= 1 || y == LandMap.NONE || !s.over() && t.trodden(x, z)) continue;
                int top = cy - 1 + (int) Math.round(s.high() * Math.pow(1 - d, 0.55) - 1.1 * Noise.hills(salt, x, z, 4));
                if (top <= y) continue;
                for (int k = y; k < top; k++) lay(s.of(), x, k, z, 'S');
                lay(s.as() == null ? s.of() : s.as(), x, top, z, 'S');
                if (s.as() != null && chance(x, z, 11) < 0.4) lay("@tuft", x, top + 1, z, 'S');
                taken.add(col(x, z));
            }
        }
    }

    /** Clears a box of cells, from up to high blocks over the floor; as: what its floor is laid with. */
    private void carve(SitePlans.Step s) {
        for (int x = x(s.a()); x <= x(s.a2()); x++) {
            for (int z = z(s.r()); z <= z(s.r2()); z++) {
                for (int k = 0; k < s.high(); k++) cells.addBlockAtWorldPos(x, cy + s.up() + k, z, BlockType.EMPTY_ID, 0, 0, 0);
                if (s.as() != null) lay(s.as(), x, cy + s.up() - 1, z, 'S');
            }
        }
    }

    /** Lays the ground of a box with something, n columns in a hundred (0: all). */
    private void soil(SitePlans.Step s) {
        for (int x = x(s.a()); x <= x(s.a2()); x++) {
            for (int z = z(s.r()); z <= z(s.r2()); z++) {
                int y = ground(x, z);
                if (y == LandMap.NONE || s.n() > 0 && chance(x, z, 13) * 100 >= s.n()) continue;
                lay(s.of(), x, y, z, 'S');
            }
        }
    }

    /** A runnel of still water let into the ground, a block deep, wherever its banks hold it. as: what grows or lies on its banks. */
    private void water(SitePlans.Step s) {
        int id = Fluid.getAssetMap().getIndex("Water_Source");
        Set<Long> wet = new HashSet<>();
        for (int x = x(s.a()); x <= x(s.a2()); x++) {
            double mid = s.r() + (s.r2() - s.r()) / 2 + 1.6 * (Noise.hills(salt, x, 3, 6) - 0.5) * 2, half = (s.r2() - s.r()) / 2;
            for (int z = z(s.r() - 2); z <= z(s.r2() + 2); z++) {
                if (Math.abs(z - cz - mid) > half || ground(x, z) != cy - 1 || t.trodden(x, z) || taken.contains(col(x, z))) continue;
                if (ground(x + 1, z) < cy - 1 || ground(x - 1, z) < cy - 1 || ground(x, z + 1) < cy - 1 || ground(x, z - 1) < cy - 1) continue;
                wet.add(col(x, z));
            }
        }
        for (long k : wet) {
            int x = (int) (k >> 32), z = (int) k;
            cells.addBlockAtWorldPos(x, cy - 1, z, BlockType.EMPTY_ID, 0, 0, 0);
            cells.addBlockAtWorldPos(x, cy, z, BlockType.EMPTY_ID, 0, 0, 0);
            cells.addFluidAtWorldPos(x, cy - 1, z, id, (byte) 1);
            lay("@bed", x, cy - 2, z, 'S');
            taken.add(col(x, z));
            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int bx = x + d[0], bz = z + d[1];
                if (s.as() == null || wet.contains(col(bx, bz)) || t.trodden(bx, bz) || chance(bx, bz, 17) > 0.3 || !taken.add(col(bx, bz))) continue;
                lay(s.as(), bx, ground(bx, bz) + 1, bz, WINDS.charAt((int) (chance(bx, bz, 19) * 4)));
            }
        }
    }

    /** Sets n small things about by chance, between two distances from the place (use), off the road and clear of what stands there; high: only as far south as this. */
    private void scatter(SitePlans.Step s) {
        int set = 0;
        for (int k = 0; k < s.n() * 8 && set < s.n(); k++) {
            double turn = Noise.cell(salt + 31, k, s.of().length()) * 2 * Math.PI, far = s.use()[0] + (s.use()[1] - s.use()[0]) * Math.sqrt(Noise.cell(salt + 37, k, s.of().length()));
            int x = x(s.a() + Math.cos(turn) * far), z = z(s.r() + Math.sin(turn) * far), y = ground(x, z);
            if (y == LandMap.NONE || s.high() != 0 && z - cz > s.high() || t.trodden(x, z) || t.map.cover(x, z) == LandMap.WATER) continue;
            Thing h = thing(s.of(), WINDS.charAt(k % 4), x, z);
            int[][] feet = h != null && h.prefab() ? Ground.feet(h.name(), h.turn()) : new int[][]{{0, 0}};
            if (h == null || onRoad(feet, x, z)) continue;
            boolean free = true;
            for (int[] f : feet) if (taken.contains(col(x + f[0], z + f[1]))) free = false;
            if (!free) continue;
            for (int[] f : feet) taken.add(col(x + f[0], z + f[1]));
            set++;
            if (h.prefab()) {
                BlockSelection before = Ground.put(w, h.name(), x, y, z, h.turn());
                if (before != null) done.before.add(before);
            } else {
                Ground.block(cells, h.name(), x, y + 1, z, h.turn());
            }
        }
    }

    /** Fells what stands in a box up to high blocks over the floor: nothing between the eye and the fight, open sky over a camp. */
    private void open(SitePlans.Step s) {
        flushNow();
        BlockSelection air = Ground.open(w, t, x(s.a()), x(s.a2()), z(s.r()), z(s.r2()), cy + s.high());
        if (air.getBlockCount() > 0) done.before.add(air.place(null, w, null, null));
    }

    // ---- what it says

    private Vector3d feet(double right, double ahead, int up) {
        int x = x(Math.floor(ahead + 0.5)), z = z(Math.floor(right + 0.5)), y = ground(x, z);
        return new Vector3d(cx + 0.5 + ahead, (y == LandMap.NONE ? cy - 1 : y) + 1 + up, cz + 0.5 + right);
    }

    private Spot spot(String id, SitePlans.Place p) {
        Vector3d at = feet(p.r(), p.a(), p.up());
        double yaw = p.at() != null ? Realm.yaw(p.at()[1] - p.a(), p.at()[0] - p.r()) : p.yaw() != null ? p.yaw() : 0;
        return new Spot(id, at, (float) yaw, 2.5, null);
    }

    /** The spot of a block with a name: one stands where the plan says, or a step from it towards the middle, and looks at it. */
    private Spot spot(String id, String name) {
        int[] b = blocks.get(name);
        SitePlans.Step s = used.get(name);
        double right = b[2] - cz, ahead = b[0] - cx, len = Math.max(1, Math.hypot(right, ahead));
        double ur = s != null && s.use() != null ? s.use()[0] : right - right / len * 1.4, ua = s != null && s.use() != null ? s.use()[1] : ahead - ahead / len * 1.4;
        Vector3d at = feet(ur, ua, 0);
        return new Spot(id, at, Realm.yaw(b[0] + 0.5 - at.x, b[2] + 0.5 - at.z), 2.6, new Vector3i(b[0], b[1], b[2]));
    }

    private Site site(int i, String kind, String id, List<SitePlans.Plan> plans, List<double[]> foes) {
        Map<String, Spot> things = new LinkedHashMap<>(), stations = new LinkedHashMap<>();
        List<Spot> seats = new ArrayList<>(), ways = new ArrayList<>(), all = new ArrayList<>();
        SitePlans.Place stand = null;
        for (SitePlans.Plan p : plans) {
            if (p == null) continue;
            if (p.stand() != null) stand = p.stand();
            for (Map.Entry<String, List<SitePlans.Place>> e : p.places().entrySet()) {
                String k = e.getKey();
                int n = 0;
                for (SitePlans.Place q : e.getValue()) {
                    if (k.equals("foe")) all.add(spot("foe" + n++, q));
                    else if (k.equals("seat")) seats.add(spot("seat" + n++, q));
                    else if (k.equals("way")) ways.add(spot("way" + n++, q));
                    else if (k.startsWith("station:")) stations.put(k.substring(8), spot(k.substring(8), q));
                    else if (k.startsWith("thing:")) things.put(k.substring(6), spot(k.substring(6), q));
                    else things.put(k + ":" + ++n, spot(k + ":" + n, q));
                }
            }
        }
        for (String b : blocks.keySet()) {
            if (b.startsWith("station:")) stations.put(b.substring(8), spot(b.substring(8), b));
            else if (b.startsWith("thing:")) things.put(b.substring(6), spot(b.substring(6), b));
        }
        // the widest body gets the first place, which has the most room
        Integer[] order = new Integer[foes.size()];
        for (int k = 0; k < order.length; k++) order[k] = k;
        Arrays.sort(order, (p, q) -> Double.compare(foes.get(q)[0], foes.get(p)[0]));
        Spot[] wait = new Spot[foes.size()];
        for (int k = 0; k < order.length; k++) {
            Spot s = k < all.size() ? all.get(k) : new Spot("foe" + k, feet(-3 + k, 5, 0), (float) (Math.PI / 2), 2.5, null);
            wait[order[k]] = new Spot("foe" + order[k], s.at(), s.yaw(), s.reach(), null);
        }
        Vector3d at = stand == null ? feet(0, -4, 0) : feet(stand.r(), stand.a(), stand.up());
        float face = stand == null || stand.yaw() == null ? (float) (-Math.PI / 2) : stand.yaw().floatValue();
        return new Site(kind, id, at, face, List.of(wait), things, stations, seats, ways, new Vector3d(cx + 0.5, cy, cz + 0.5), (float) (-Math.PI / 2));
    }

    // ---- the road, the ways of a fork, and what was used

    /** The lights along a leg. Gives how many. */
    static int leg(Realm r, int leg) {
        Trail t = r.trail;
        int k = leg, n = 0;
        List<String> lamps = r.def.dress().get("roadlamp");
        for (int[] p : t.beside(leg, r.def.lampEvery(), r.def.lampAside())) {
            String what = lamps.get(k++ % lamps.size());
            int q = p[2] == 1 ? 1 : p[2] == -1 ? 3 : p[3] == 1 ? 0 : 2, y = t.floor(p[0], p[1]);
            if (what.contains("/")) {
                if (Ground.put(r.world(), what, p[0], y, p[1], q) != null) n++;
                continue;
            }
            BlockSelection s = new BlockSelection();
            Ground.block(s, what, p[0], y + 1, p[1], q);
            s.tryFixFiller(true);
            s.place(null, r.world(), null, null);
            n++;
        }
        return n;
    }

    /** Puts the signpost's word over way n of a fork and the mark of what is up there at its mouth. kind: "fight", "elite", "place", "event", "trader" or "shrine" (any case). */
    static void way(Realm r, Site site, int n, String sign, String mouth, String kind) {
        r.world().execute(() -> {
            Dressed d = of(r, site);
            if (d == null || n < 0 || n >= site.ways().size()) return;
            Spot at = site.ways().get(n);
            Sites s = new Sites(r, (int) Math.floor(at.at().x), (int) Math.round(at.at().y), (int) Math.floor(at.at().z), r.seed() + n * 131L, d);
            SitePlans.Plan plan = either("mouth." + kind.toLowerCase(java.util.Locale.ROOT), "mouth.place");
            if (plan != null) for (SitePlans.Step q : plan.steps()) s.queue(q);
            s.flush();
            s.run(() -> {
                Ref<EntityStore> c = Caption.set(r.world(), new Vector3d(at.at().x, at.at().y + 2.7, at.at().z), sign);
                if (c != null) d.captions.add(c);
            }, new CompletableFuture<>());
        });
    }

    /** Shows that a thing was used: a chest open, a seam broken, a notice torn, a pot on the fire. state: one of the block's own states. */
    static void changed(Realm r, Site site, String id, String state) {
        r.world().execute(() -> {
            Spot s = site.things().containsKey(id) ? site.things().get(id) : site.stations().get(id);
            if (s == null || s.block() == null) return;
            int x = s.block().x, y = s.block().y, z = s.block().z;
            Cells c = new Cells(r.world());
            int was = c.id(x, y, z);
            BlockType now = was <= 0 ? null : BlockType.getAssetMap().getAsset(was).getBlockForState(state);
            if (now == null) {
                Quiet.note(Cells.name(was) + " has no state " + state);
                return;
            }
            BlockSelection b = new BlockSelection();
            Holder<ChunkStore> own = now.getBlockEntity();
            b.addBlockAtWorldPos(x, y, z, BlockType.getAssetMap().getIndex(now.getId()), c.turn(x, y, z), 0, 0, own == null ? null : own.clone());
            b.tryFixFiller(true);
            BlockSelection before = b.place(null, r.world(), null, null);
            Dressed d = of(r, site);
            if (d != null) d.before.add(before);
        });
    }
}
