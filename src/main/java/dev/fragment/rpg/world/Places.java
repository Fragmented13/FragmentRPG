package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.RoadFinder;
import dev.fragment.rpg.land.Shaper;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Deque;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;
import java.util.concurrent.CompletableFuture;
import java.util.function.Consumer;

/**
 * Lays a drawn camp or place (PlacePlan) into a land: its own ground, easing into the land round it; trees in its way
 * felled whole; the road through it with no step over a block; then the game's prefabs and single blocks. What was there
 * before is handed to the caller to put back. On the land's own thread, a few milliseconds a tick.
 */
final class Places {
    private Places() { }

    /** What one tick may be given, in nanoseconds. */
    private static final long SHARE = 6_000_000;
    /** Leaves of trees that stay may hang over a place from this high over its floor. */
    private static final int EAVES = 9;
    /** Trees this near to a place are felled with those in it: their crowns would hang in the eye. */
    private static final int MARGIN = 3;
    /** How far out a road is laid again until it meets the land's own height. */
    private static final int REACH = 24;

    /** Where a camera stands and what it looks at while a thing is asked about. */
    record Shot(Vector3d eye, Vector3d at) { }

    private static final Map<Site, Map<String, Shot>> SHOTS = new WeakHashMap<>();

    /** The camera's place for a station or a thing of a site, clear of everything that stands there; null where none was drawn. */
    static Shot shot(Site site, String id) {
        Map<String, Shot> of = SHOTS.get(site);
        return of == null ? null : of.get(id);
    }

    /** The plan for a stop in a land: its own, or the first land's; null where none was drawn. */
    static PlacePlan plan(String land, String kind, String id) {
        String k = kind.equals("place") ? "place." + id : kind.equals("camp") ? "camp" : null;
        if (k == null) return null;
        PlacePlan p = PlacePlan.get(k + "." + land);
        return p != null ? p : PlacePlan.get(k + "." + Lands.keys().getFirst());
    }

    static boolean has(Realm r, String kind, String id) {
        return plan(r.land(), kind, id) != null;
    }

    /**
     * Lays the plan for this stop at clearing i. before: takes what stood there, the newest last. undone: what else must
     * run when it is taken away again. The clearing after it must stand first (its road begins here), and is waited for.
     */
    static CompletableFuture<Site> dress(Realm r, int i, String kind, String id, List<double[]> foes, Deque<BlockSelection> before, Consumer<Runnable> undone) {
        return r.ready(Math.min(i + 1, r.size() - 1)).handle((v, ex) -> null).thenComposeAsync(v -> new Laying(r, i, plan(r.land(), kind, id), before).lay(undone).thenApply(l -> l.site(kind, id, foes)), r.world());
    }

    /** One place being laid. */
    private static final class Laying {
        final Realm r;
        final World w;
        final Trail t;
        final PlacePlan p;
        final Deque<BlockSelection> before;
        final int cx, cy, cz, x0, z0, wide, deep;
        /** By column of the box round it all: the ground's height wanted, and what the column is. */
        final int[] want;
        final byte[] as;
        static final byte LEAVE = 0, OWN = 1, EDGE = 2, ROAD = 3;
        final Set<Long> gone = new HashSet<>();
        final ArrayDeque<Runnable> work = new ArrayDeque<>();
        final CompletableFuture<Laying> made = new CompletableFuture<>();

        Laying(Realm r, int i, PlacePlan p, Deque<BlockSelection> before) {
            this.r = r;
            this.w = r.world();
            this.t = r.trail;
            this.p = p;
            this.before = before;
            LandMap.Spot s = t.stops.get(i);
            cx = s.x();
            cy = s.y();
            cz = s.z();
            x0 = p.west - REACH;
            z0 = p.north - REACH;
            wide = p.east - p.west + 1 + 2 * REACH;
            deep = p.south - p.north + 1 + 2 * REACH;
            want = new int[wide * deep];
            as = new byte[want.length];
        }

        int at(int x, int z) {
            return (z - z0) * wide + x - x0;
        }

        boolean in(int x, int z) {
            return x >= x0 && z >= z0 && x < x0 + wide && z < z0 + deep;
        }

        /** The land's own ground at a column of ours, from its middle's floor; NONE where there is none. */
        int land(int x, int z) {
            int y = t.floor(cx + x, cz + z);
            return y == LandMap.NONE ? PlacePlan.NONE : y - cy;
        }

        CompletableFuture<Laying> lay(Consumer<Runnable> undone) {
            heights();
            roads();
            short[] wants = t.plan.want.clone(), wrote = t.plan.wrote.clone();
            byte[] marks = t.plan.mark.clone(), wroteAs = t.plan.wroteAs.clone();
            undone.accept(() -> {
                for (int z = z0; z < z0 + deep; z++) for (int x = x0; x < x0 + wide; x++) {
                    if (as[at(x, z)] == LEAVE || !t.map.in(cx + x, cz + z)) continue;
                    int k = t.map.i(cx + x, cz + z);
                    t.plan.want[k] = wants[k];
                    t.plan.wrote[k] = wrote[k];
                    t.plan.mark[k] = marks[k];
                    t.plan.wroteAs[k] = wroteAs[k];
                }
            });
            for (int x = x0; x < x0 + wide; x += 4) {
                int from = x;
                work.add(() -> earth(from, Math.min(from + 4, x0 + wide)));
            }
            for (PlacePlan.Prefab f : p.prefabs) work.add(() -> prefab(f));
            work.add(this::blocks);
            go();
            return made;
        }

        private void go() {
            long end = System.nanoTime() + SHARE;
            try {
                while (!work.isEmpty()) {
                    work.poll().run();
                    if (System.nanoTime() > end && !work.isEmpty()) {
                        Compat.after(w, this::go, 1);
                        return;
                    }
                }
                made.complete(this);
            } catch (RuntimeException e) {
                Quiet.once("laying " + p.key, e);
                made.completeExceptionally(e);
            }
        }

        /** Our own columns as drawn; round them the ground eases into the land's. Another clearing's floor and open water stay as they are. */
        private void heights() {
            for (int z = p.north; z <= p.south; z++) for (int x = p.west; x <= p.east; x++) {
                short h = p.ground(x, z);
                if (h == PlacePlan.NONE || land(x, z) == PlacePlan.NONE) continue;
                want[at(x, z)] = h;
                as[at(x, z)] = OWN;
            }
            for (int z = p.north - p.ease; z <= p.south + p.ease; z++) for (int x = p.west - p.ease; x <= p.east + p.ease; x++) {
                int have = land(x, z);
                if (as[at(x, z)] == OWN || have == PlacePlan.NONE || t.trodden(cx + x, cz + z) || elsewhere(x, z) || t.map.cover(cx + x, cz + z) == LandMap.WATER) continue;
                double best = p.ease + 0.01;
                int h = 0;
                for (int dz = -p.ease; dz <= p.ease; dz++) for (int dx = -p.ease; dx <= p.ease; dx++) {
                    short g = p.ground(x + dx, z + dz);
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (g == PlacePlan.NONE || d >= best) continue;
                    best = d;
                    h = g;
                }
                if (best > p.ease) continue;
                want[at(x, z)] = (int) Math.round(h + (have - h) * best / (p.ease + 1.0));
                as[at(x, z)] = EDGE;
            }
        }

        /** Whether a column belongs to the level floor of another clearing. */
        private boolean elsewhere(int x, int z) {
            for (int k = 0; k < t.stops.size(); k++) {
                LandMap.Spot s = t.stops.get(k);
                if (s.x() == cx && s.z() == cz) continue;
                if (Math.hypot(cx + x - s.x(), cz + z - s.z()) <= t.half(k) + Trail.EASE) return true;
            }
            return false;
        }

        /** Every road that leaves us climbs or falls a block a step at most, from our ground until it meets the height it had; three wide, its banks eased. */
        private void roads() {
            List<RoadFinder.Leg> legs = new ArrayList<>(t.legs);
            for (List<RoadFinder.Leg> l : t.ways.values()) legs.addAll(l);
            for (RoadFinder.Leg l : legs) {
                List<int[]> way = l.way();
                for (int k = 1; k < way.size(); k++) {
                    int[] a = way.get(k - 1), b = way.get(k);
                    boolean ia = own(a), ib = own(b);
                    if (ia && !ib) out(way, k, 1, want[at(a[0] - cx, a[1] - cz)]);
                    if (ib && !ia) out(way, k - 1, -1, want[at(b[0] - cx, b[1] - cz)]);
                }
            }
        }

        private boolean own(int[] q) {
            return in(q[0] - cx, q[1] - cz) && as[at(q[0] - cx, q[1] - cz)] == OWN;
        }

        private void out(List<int[]> way, int k, int step, int from) {
            int h = from;
            for (; k >= 0 && k < way.size(); k += step) {
                int x = way.get(k)[0] - cx, z = way.get(k)[1] - cz;
                if (!in(x, z) || as[at(x, z)] == OWN) return;
                int have = land(x, z);
                if (have == PlacePlan.NONE) return;
                int next = Math.max(h - 1, Math.min(h + 1, have));
                if (next == have && Math.abs(have - h) <= 1) return;             // it has met the height it had
                h = next;
                for (int dx = -3; dx <= 3; dx++) for (int dz = -3; dz <= 3; dz++) {
                    int a = x + dx, b = z + dz, far = Math.max(Math.abs(dx), Math.abs(dz));
                    if (!in(a, b) || as[at(a, b)] == OWN || land(a, b) == PlacePlan.NONE) continue;
                    int i = at(a, b), was = as[i] == LEAVE ? land(a, b) : want[i];
                    if (far == 0 || far == 1 && dx * dz == 0 && as[i] != ROAD) {
                        want[i] = h;
                        as[i] = far == 0 ? ROAD : as[i] == LEAVE ? EDGE : as[i];
                    } else if (as[i] != ROAD && far > 1 && Math.abs(was - h) > far) {
                        want[i] = was > h ? h + far : h - far;
                        as[i] = EDGE;
                    }
                }
            }
        }

        /** The ground of a strip of columns. */
        private void earth(int from, int to) {
            Cells c = new Cells(w);
            BlockSelection s = new BlockSelection();
            int dirt = Cells.find(r.def.fill());
            for (int x = from; x < to; x++) for (int z = z0; z < z0 + deep; z++) {
                byte k = as[at(x, z)];
                int wx = cx + x, wz = cz + z, have = land(x, z);
                if (k == LEAVE) {
                    if (near(x, z) && Ground.tree(c.name(wx, cy + have + 1, wz))) Ground.fell(c, s, gone, wx, cy + have + 1, wz);
                    continue;
                }
                int h = want[at(x, z)];
                if (k != OWN && h == have) {
                    if (near(x, z) && Ground.tree(c.name(wx, cy + have + 1, wz))) Ground.fell(c, s, gone, wx, cy + have + 1, wz);
                    continue;
                }
                int top = c.id(wx, cy + have, wz);
                String grown = c.name(wx, cy + have + 1, wz);
                if (k != OWN && built(grown)) continue;                                                 // a lamp of the road's stays on its ground
                int high = Math.max(have + 6, k == OWN ? h + p.sky : have + 3);
                for (int y = Math.min(have, h) + 1; y <= high; y++) {
                    int id = c.id(wx, cy + y, wz);
                    if (id <= 0) continue;
                    String n = Cells.name(id);
                    if (y > have && Ground.tree(n) && (k != OWN || y <= Math.max(have, h) + 8)) Ground.fell(c, s, gone, wx, cy + y, wz);
                    else if (y > h && (y <= have || k == OWN ? !(y > EAVES && Ground.crown(n)) || y <= have : n.startsWith("Plant_"))) Ground.gone(s, gone, wx, cy + y, wz);
                }
                for (int y = have + 1; y < h; y++) s.addBlockAtWorldPos(wx, cy + y, wz, dirt, 0, 0, 0);
                String soil = p.soil(x, z);
                int put = k == OWN && soil != null ? Cells.find(soil) : top;
                if (h != have || put != top) s.addBlockAtWorldPos(wx, cy + h, wz, put < 0 ? top : put, 0, 0, 0);
                if (k == EDGE && Ground.low(grown) && !grown.contains("Tall")) s.addBlockAtWorldPos(wx, cy + h + 1, wz, Cells.find(grown), 0, 0, 0);
                if (!t.map.in(wx, wz)) continue;
                int i = t.map.i(wx, wz);
                t.plan.want[i] = t.plan.wrote[i] = (short) (cy + h);
                if (t.plan.mark[i] == Shaper.Plan.NOTHING) t.plan.mark[i] = k == OWN ? Shaper.Plan.FLOOR : Shaper.Plan.EDGE;
                t.plan.wroteAs[i] = (byte) (t.plan.mark[i] + 8 * t.worn[i] + 1);
            }
            if (s.getBlockCount() > 0) before.add(s.place(null, w, null, null));
        }

        /** Something people set there, not grown and not ground. */
        private static boolean built(String n) {
            return !n.isEmpty() && !n.equals("Empty") && !n.startsWith("Plant_") && !n.startsWith("Rubble_") && !n.startsWith("Rock_") && !n.startsWith("Soil_") && !Ground.tree(n);
        }

        private boolean near(int x, int z) {
            for (int dz = -MARGIN; dz <= MARGIN; dz++) for (int dx = -MARGIN; dx <= MARGIN; dx++) if (p.ground(x + dx, z + dz) != PlacePlan.NONE) return true;
            return false;
        }

        private void prefab(PlacePlan.Prefab f) {
            BlockSelection s = Ground.turned(f.name(), f.turn());
            if (s == null) return;
            if (!f.cut().isEmpty()) {
                BlockSelection all = s, some = new BlockSelection(all.getBlockCount(), 0);
                some.setAnchor(all.getAnchorX(), all.getAnchorY(), all.getAnchorZ());
                all.forEachBlock((x, y, z, b) -> {
                    int px = f.x() + x - all.getAnchorX(), py = f.y() + y - all.getAnchorY(), pz = f.z() + z - all.getAnchorZ();
                    if (Ground.crown(Cells.name(b.blockId()))) for (int[] q : f.cut()) if (px >= q[0] && py >= q[1] && pz >= q[2] && px <= q[3] && py <= q[4] && pz <= q[5]) return;
                    some.addBlockAtLocalPos(x, y, z, b.blockId(), b.rotation(), b.filler(), b.supportValue(), b.holder());
                });
                s = some;
            }
            before.add(s.place(null, w, new Vector3i(cx + f.x(), cy + f.y(), cz + f.z()), null));
        }

        /** The single blocks, those that take more than one cell filled in. */
        private void blocks() {
            BlockSelection s = new BlockSelection();
            for (PlacePlan.Blocks b : p.blocks) {
                int id = b.name().isEmpty() ? BlockType.EMPTY_ID : Cells.find(b.name());
                if (id < 0) continue;
                BlockType type = BlockType.getAssetMap().getAsset(id);
                for (int k = 0; k < b.cells().length; k += 3) {
                    Holder<ChunkStore> own = type == null || type.getBlockEntity() == null ? null : type.getBlockEntity().clone();
                    s.addBlockAtWorldPos(cx + b.cells()[k], cy + b.cells()[k + 1], cz + b.cells()[k + 2], id, b.turn(), 0, 0, own);
                }
            }
            s.tryFixFiller(true);
            before.add(s.place(null, w, null, null));
        }

        // ---- what it says

        private Vector3d world(double x, double y, double z) {
            return new Vector3d(cx + x, cy + y, cz + z);
        }

        private Spot spot(String id, PlacePlan.Point q) {
            return new Spot(id, world(q.x(), q.y(), q.z()), q.yaw(), q.reach(), q.block() == null ? null : new Vector3i(cx + q.block()[0], cy + q.block()[1], cz + q.block()[2]));
        }

        private static final Set<String> STATIONS = Set.of("cook", "train", "sharpen", "scout", "watch", "talk", "sleep", "trader", "pack", "dummy", "road");

        Site site(String kind, String id, List<double[]> foes) {
            Map<String, Spot> things = new LinkedHashMap<>(), stations = new LinkedHashMap<>();
            List<Spot> seats = new ArrayList<>(), wait = new ArrayList<>();
            for (Map.Entry<String, PlacePlan.Point> e : p.spots.entrySet()) {
                String k = e.getKey();
                if (k.startsWith("seat:")) seats.add(spot(k, e.getValue()));
                else if (k.startsWith("foe:")) wait.add(spot(k, e.getValue()));
                else if (kind.equals("camp") && STATIONS.contains(k)) stations.put(k, spot(k, e.getValue()));
                else things.put(k, spot(k, e.getValue()));
            }
            // the widest body gets the first place, which has the most room
            Integer[] order = new Integer[foes.size()];
            for (int k = 0; k < order.length; k++) order[k] = k;
            Arrays.sort(order, (a, b) -> Double.compare(foes.get(b)[0], foes.get(a)[0]));
            Spot[] all = new Spot[foes.size()];
            for (int k = 0; k < order.length; k++) {
                Spot s = k < wait.size() ? wait.get(k) : new Spot("foe", world(2.5 * (k - wait.size()), 1, -3.5), (float) Math.PI / 2, 2.4, null);
                all[order[k]] = new Spot("foe" + order[k], s.at(), s.yaw(), s.reach(), null);
            }
            PlacePlan.Point stand = p.spots.containsKey("stand") ? p.spots.get("stand") : p.spots.get("in"), fight = p.spots.get("fight");
            Site s = new Site(kind, id, world(stand.x(), stand.y(), stand.z()), stand.yaw(), List.of(all), things, stations, seats, List.of(),
                    fight == null ? world(0.5, 1, 0.5) : world(fight.x(), fight.y(), fight.z()), fight == null ? (float) (-Math.PI / 2) : fight.yaw());
            Map<String, Shot> shots = new LinkedHashMap<>();
            p.shots.forEach((k, v) -> shots.put(k, new Shot(world(v[0], v[1], v[2]), world(v[3], v[4], v[5]))));
            SHOTS.put(s, shots);
            return s;
        }
    }
}
