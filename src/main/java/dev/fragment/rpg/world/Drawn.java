package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Lie;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Lays a drawn camp or place (PlacePlan) into a land by a dresser's hands: its ground as it lies there (Lie), what grew in its
 * way taken whole, then the game's prefabs and single blocks; and says where everything is. Small steps, into the dresser's
 * own queue. Plain (Blocks): the game and a land on paper lay a place by the same steps.
 */
final class Drawn {
    /** Leaves and branches of trees that stay may hang over a place from this high over its floor. */
    private static final int EAVES = 9;
    /** So many columns are done in one step. */
    private static final int STRIP = 3;

    private final Blocks b;
    private final Dresser.Hands hands;
    private final Trail t;
    private final Lands.Def def;
    private final Dresser d;
    private final PlacePlan p;
    private final int stop;
    /** Known from its first step on: by then what is raised over the stop stands, and the trees that were in its way are gone. */
    private Lie lie;
    /** The stop's middle and the y of its ground block. */
    private final int cx, cy, cz;

    Drawn(Blocks b, Dresser.Hands hands, Trail t, Lands.Def def, Dresser d, PlacePlan p, int stop) {
        this.b = b;
        this.hands = hands;
        this.t = t;
        this.def = def;
        this.d = d;
        this.p = p;
        LandMap.Spot s = t.stops.get(stop);
        cx = s.x();
        cy = s.y();
        cz = s.z();
        this.stop = stop;
    }

    /** Its steps, in their order; the first of them puts the others behind it. */
    void queue() {
        d.work.add(this::begin);
    }

    private void begin() {
        lie = new Lie(t, stop, p.box, p.parts, p.over, p.pieces, d::taken);
        for (int x = lie.x0; x < lie.x0 + lie.w; x++) for (int z = lie.z0; z < lie.z0 + lie.d; z++) if (lie.part(x, z) != Lie.NOT) d.take(x, z);
        for (int x = lie.x0; x < lie.x0 + lie.w; x += STRIP) {
            int from = x;
            d.work.add(() -> wood(from, Math.min(from + STRIP, lie.x0 + lie.w)));
        }
        d.work.add(this::claim);
        for (int x = lie.x0; x < lie.x0 + lie.w; x += STRIP) {
            int from = x;
            d.work.add(() -> earth(from, Math.min(from + STRIP, lie.x0 + lie.w)));
        }
        for (Record s : p.steps) {
            if (s instanceof PlacePlan.Prefab f) d.work.add(() -> d.prefab(f.name(), f.turn(), cx + f.x(), y(f.piece(), f.x(), f.z(), f.y()), cz + f.z()));
            else if (s instanceof PlacePlan.Cut c) d.work.add(() -> cut(c));
        }
        int night = Trail.CAMPS.indexOf(stop) + 1;                      // a land's first, second and third; 0 for what is no camp
        for (PlacePlan.Blocks g : p.blocks) if (night == 0 ? g.from() == 1 : night >= g.from() && night <= g.to()) d.work.add(() -> blocks(g));
        d.flush();
    }

    /** What is put right once its blocks are taken away again: the heights the road knows. */
    void undo() {
        if (lie != null) for (int x = lie.x0; x < lie.x0 + lie.w; x++) for (int z = lie.z0; z < lie.z0 + lie.d; z++) if (lie.gets(x, z) != LandMap.NONE) t.draw(x, z, LandMap.NONE);
    }

    private void claim() {
        for (int x = lie.x0; x < lie.x0 + lie.w; x++) for (int z = lie.z0; z < lie.z0 + lie.d; z++) if (lie.gets(x, z) != LandMap.NONE) t.draw(x, z, lie.gets(x, z));
    }

    /** The y a thing's own y means: over its level piece, or over the ground of its column. */
    private int y(int piece, int x, int z, int y) {
        if (piece >= 0) return cy + lie.lift[piece] + y;
        int g = lie.gets(cx + x, cz + z);
        return (g != LandMap.NONE ? g : t.floor(cx + x, cz + z)) + y;
    }

    // ---- the ground

    /** Trees whose wood stands on a column of the place, or on one whose ground is moved, are felled whole; leaves that hang low over it are taken. */
    private void wood(int from, int to) {
        Patch out = new Patch();
        for (int x = from; x < to; x++) for (int z = lie.z0; z < lie.z0 + lie.d; z++) {
            boolean own = lie.part(x, z) != Lie.NOT;
            int had = lie.had(x, z), gets = lie.gets(x, z);
            if (had == LandMap.NONE || !own && gets == LandMap.NONE) continue;
            int low = Math.min(had, gets), high = Math.max(had, gets) + (own ? EAVES : 3);
            for (int y = low; y <= high; y++) {
                int id = b.id(x, y, z);
                if (id <= 0 || t.ours(Patch.key(x, y, z))) continue;
                int k = b.kind(id);
                if ((k & Blocks.WOOD) != 0) Works.fell(b, t, out, x, y, z);
                else if (own && y > had && (k & Blocks.CROWN) != 0 && (k & Blocks.LOW) == 0) out.clear(x, y, z);
            }
        }
        Works.loose(b, t, out);
        if (!out.isEmpty()) hands.lay(out);
    }

    /** Cuts and fills some columns to the heights they get, tops the place's own with what was drawn, and clears what stood there. */
    private void earth(int from, int to) {
        Patch out = new Patch();
        int dirt = b.index(def.fill());
        for (int x = from; x < to; x++) for (int z = lie.z0; z < lie.z0 + lie.d; z++) {
            int had = lie.had(x, z), gets = lie.gets(x, z);
            boolean own = lie.part(x, z) != Lie.NOT, wet = t.map.cover(x, z) == LandMap.WATER;
            if (gets == LandMap.NONE || had == LandMap.NONE) continue;
            int top = Math.max(0, b.id(x, had, z)), grown = Math.max(0, b.id(x, had + 1, z));
            if (wet || (b.kind(top) & Blocks.SOIL) == 0) top = Works.turf(b, t, x, z);
            for (int y = Math.min(had, gets - 1); y > had - 14 && (b.kind(Math.max(0, b.id(x, y, z))) & Blocks.BODY) == 0; y--) out.lay(x, y, z, dirt);      // a pool is filled down to its bed
            for (int y = had + 1; y < gets; y++) out.lay(x, y, z, dirt);
            String soil = own ? p.soil(x - cx, z - cz) : null;
            int put = soil == null ? top : named(soil);
            if (put < 0) put = top;
            if (gets != had || put != b.id(x, had, z)) out.lay(x, gets, z, put);
            boolean bare = put != top || lie.part(x, z) >= 0;                // on a level piece only what was drawn grows: tall grass would hide what lies there
            for (int y = gets + 1; y <= Math.max(had, gets) + (own ? p.sky : 5); y++) {
                int id = b.id(x, y, z);
                if (id <= 0 || t.ours(Patch.key(x, y, z))) continue;
                int k = b.kind(id);
                if (y > had + (own ? EAVES : 0) && (k & (Blocks.WOOD | Blocks.CROWN)) != 0 && (k & Blocks.LOW) == 0) continue;      // of a tree that stays
                if (y <= had || y > gets + 1 || (k & Blocks.LOW) == 0 || bare) out.clear(x, y, z);
            }
            if (gets != had && !bare && (b.kind(grown) & Blocks.LOW) != 0 && !b.called(grown).contains("Tall")) {
                out.set(x, gets + 1, z, grown, 0);
                out.hold(x, gets + 1, z);
            }
        }
        Works.loose(b, t, out);                                         // what lay on ground that was cut away
        if (!out.isEmpty()) hands.lay(out);
    }

    /** A block's id, or one of the land's roles. */
    private int named(String name) {
        return name.startsWith("@") ? d.role(name) : b.index(name);
    }

    // ---- what stands on it

    /** Takes the leaves of what was set there out of a box. */
    private void cut(PlacePlan.Cut c) {
        d.now();
        Patch out = new Patch();
        int[] q = c.box();
        for (int x = q[0]; x <= q[3]; x++) for (int z = q[2]; z <= q[5]; z++) for (int y = q[1]; y <= q[4]; y++) {
            int wy = y(c.piece(), x, z, y), id = b.id(cx + x, wy, cz + z);
            if (id > 0 && (b.kind(id) & Blocks.CROWN) != 0 && (b.kind(id) & Blocks.LOW) == 0) out.clear(cx + x, wy, cz + z);
        }
        if (!out.isEmpty()) hands.lay(out);
    }

    private void blocks(PlacePlan.Blocks g) {
        for (int k = 0; k < g.cells().length; k += 3) {
            int x = g.cells()[k], z = g.cells()[k + 2];
            if (p.part(x, z) != Lie.NOT && lie.part(cx + x, cz + z) == Lie.NOT) continue;       // a stretch of the road, or a mast of ours, has this column
            d.block(g.name(), cx + x, y(g.piece(), x, z, g.cells()[k + 1]), cz + z, g.turn());
        }
    }

    // ---- what it says

    private Vector3d at(PlacePlan.Point q) {
        return new Vector3d(cx + q.x(), y(q.piece(), (int) Math.floor(q.x()), (int) Math.floor(q.z()), 0) + q.y(), cz + q.z());
    }

    private Spot spot(String id, PlacePlan.Point q) {
        int[] k = q.block();
        return new Spot(id, at(q), q.yaw(), q.reach(), k == null ? null : new Vector3i(cx + k[0], y(q.piece(), k[0], k[2], k[1]), cz + k[2]));
    }

    private static final Set<String> STATIONS = Set.of("cook", "train", "sharpen", "scout", "watch", "talk", "sleep", "trader", "pack", "dummy", "road");

    /** Where everything is, once the work is done. foes: one entry a body, its width first. */
    Site site(String kind, String id, List<double[]> foes) {
        Map<String, Spot> things = new LinkedHashMap<>(), stations = new LinkedHashMap<>(), rooms = new LinkedHashMap<>();
        List<Spot> seats = new ArrayList<>(), wait = new ArrayList<>();
        for (Map.Entry<String, PlacePlan.Point> e : p.spots.entrySet()) {
            String k = e.getKey();
            Spot s = spot(k, e.getValue());
            if (k.startsWith("seat:")) seats.add(s);
            else if (k.startsWith("foe:")) wait.add(s);
            else if (Camp.room(k)) {
                int x = (int) Math.floor(e.getValue().x()), z = (int) Math.floor(e.getValue().z());
                if (p.part(x, z) == Lie.NOT || lie.part(cx + x, cz + z) != Lie.NOT) rooms.put(k, s);        // a road took the others
            }
            else if (kind.equals("camp") && STATIONS.contains(k)) stations.put(k, s);
            else if (!k.equals("stand") && !k.equals("fight")) things.put(k, s);
        }
        Integer[] order = new Integer[foes.size()];                     // the widest body gets the first place, which has the most room
        for (int k = 0; k < order.length; k++) order[k] = k;
        Arrays.sort(order, (x, y) -> Double.compare(foes.get(y)[0], foes.get(x)[0]));
        Spot[] all = new Spot[foes.size()];
        for (int k = 0; k < order.length; k++) {
            Spot s = k < wait.size() ? wait.get(k) : new Spot("foe", new Vector3d(cx + 2.5 * (k - wait.size()), cy + 1, cz - 3.5), (float) (Math.PI / 2), 2.4, null);
            all[order[k]] = new Spot("foe" + order[k], s.at(), s.yaw(), s.reach(), null);
        }
        PlacePlan.Point stand = p.spots.get("stand"), fight = p.spots.get("fight");
        return new Site(kind, id, stand == null ? new Vector3d(cx - 6.5, cy + 1, cz + 0.5) : at(stand), stand == null ? (float) (-Math.PI / 2) : stand.yaw(), List.of(all), things, stations, seats, List.of(),
                fight == null ? new Vector3d(cx + 0.5 + Dresser.MIDDLE, cy + 1, cz + 0.5) : at(fight), fight == null ? (float) (-Math.PI / 2) : fight.yaw(), rooms);
    }
}
