package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.land.LandMap;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.function.BooleanSupplier;

/**
 * What stands at each kind of stop, built from the plans in rpg/sites.json with the land's own dress (rpg/lands.json) by a
 * Dresser; and the land's lights (Lights): which way is open and lit. Every clearing lies the same way (Trail): the road
 * comes in from the west and leaves by the east, so ahead is east and right is south. A fight is seen from the south; its
 * scenery stands to the north. On the land's own thread, a few milliseconds a tick.
 */
final class Sites {
    /** What one tick may be given, in nanoseconds. */
    private static final long SHARE = 6_000_000;

    /** What was done to a clearing, to undo when it is dressed for something else. */
    private static final class Dressed {
        final ArrayDeque<BlockSelection> before = new ArrayDeque<>();
        final List<Ref<EntityStore>> captions = new ArrayList<>();
        /** What else is put right once the blocks are back (Standing.after: the heights the road knows). */
        Runnable after;
        Site site;
        /** The head of what is raised over it, or null. */
        double[] top;
        /** The cells of its prefabs a tree could be made of (Trail.ours). */
        final List<Long> mine = new ArrayList<>();
    }

    /** By realm: clearing i's under i, the fork's at its way out under -1 - i. */
    private static final Map<Realm, Map<Integer, Dressed>> DONE = new java.util.WeakHashMap<>();

    private Sites() { }

    /** A dresser's hands in the game: what stood there before is kept. */
    private record Hands(World w, Dressed d) implements Dresser.Hands {
        @Override
        public void lay(Patch p) {
            BlockSelection s = Ground.cells(p);
            s.tryFixFiller(true);
            d.before.add(s.place(null, w, null, null));
        }

        @Override
        public void put(String prefab, int x, int y, int z, int quarters) {
            BlockSelection before = Ground.put(w, prefab, x, y, z, quarters);
            if (before != null) d.before.add(before);
        }
    }

    /**
     * Dresses clearing i for a stop and says where everything is. kind: "gate", "fight", "elite", "mini", "boss", "fork",
     * "place", "event", "trader", "shrine" or "camp" (any case); id: a place's or an event's, and for a fork how many ways
     * it has ("2" to "4"); doing: what the enemies are at ("asleep", "eating", "sharpening", "watching") or null; foes: one
     * entry a body, its width first. A fork stands at clearing i's way out, where the ways to i + 1 part, and leaves what
     * stands at i alone; what the band chooses is then dressed at i + 1. Dressing a clearing again undoes what stood there.
     * With it comes what says from the clearing before what waits here: a mark at that one's way out, and something tall.
     */
    static CompletableFuture<Site> dress(Realm realm, int i, String kind, String id, String doing, List<double[]> foes) {
        String k = kind.toLowerCase(Locale.ROOT);
        boolean fork = k.equals("fork");
        return realm.ready(fork ? i + 1 : i).thenComposeAsync(v -> {
            Map<Integer, Dressed> of = DONE.computeIfAbsent(realm, q -> new HashMap<>());
            int key = fork ? -1 - i : i;
            Dressed old = of.remove(key), now = new Dressed();
            if (old != null) undo(realm, old);
            of.put(key, now);
            String which = fork && id == null ? realm.land().equals(Lands.keys().getFirst()) ? "2" : "3" : id;
            Lights lights = realm.lights;
            int next = fork ? i + 1 : i;
            if (fork) lights.fork(next, Integer.parseInt(which));
            boolean lit = lights.led ? lights.lit(next) : i > 0;
            Standing s = new Standing(new Cells(realm.world()), new Hands(realm.world(), now), realm.trail, realm.def, realm.seed(), i, k, which, doing, lit);
            now.after = s::after;
            CompletableFuture<Site> made = new CompletableFuture<>();
            run(realm.world(), s::step, () -> {
                now.site = s.done(lights, foes == null ? List.of() : foes);
                now.top = s.top();
                now.mine.addAll(s.mine());
                show(realm, lights.led || i == 0 ? lights.next() : next, lights.led ? lights.taken() : -1);
                made.complete(now.site);
            }, made);
            return made;
        }, realm.world());
    }

    private static void undo(Realm r, Dressed d) {
        while (!d.before.isEmpty()) d.before.pollLast().placeNoReturn(r.world(), new Vector3i(), r.world().getEntityStore().getStore());
        if (d.after != null) d.after.run();
        for (long c : d.mine) r.trail.ours(c, false);
        Store<EntityStore> store = r.world().getEntityStore().getStore();
        for (Ref<EntityStore> c : d.captions) if (c.isValid()) store.removeEntity(c, RemoveReason.REMOVE);
    }

    /** Takes away what stands at clearing i: it is as it was before it was dressed. */
    static CompletableFuture<Void> clear(Realm realm, int i) {
        return CompletableFuture.runAsync(() -> {
            Dressed old = DONE.getOrDefault(realm, Map.of()).remove(i);
            if (old != null) undo(realm, old);
        }, realm.world());
    }

    private static Dressed of(Realm r, Site site) {
        for (Dressed d : DONE.getOrDefault(r, Map.of()).values()) if (d.site == site) return d;
        return null;
    }

    /** Does small steps, a share a tick, for as long as there are any; then the rest. */
    private static void run(World w, BooleanSupplier step, Runnable then, CompletableFuture<?> made) {
        long end = System.nanoTime() + SHARE;
        try {
            while (step.getAsBoolean()) {
                if (System.nanoTime() > end) {
                    Compat.after(w, () -> run(w, step, then, made), 1);
                    return;
                }
            }
            then.run();
        } catch (RuntimeException e) {
            Quiet.once("dressing a site", e);
            made.completeExceptionally(e);
        }
    }

    // ---- the lights: what is next

    /**
     * Clearing i is what waits next. The way there opens (nothing stands in its mouth any more), the lamps along it burn, and
     * so does what stands at it and over it; every other way goes dark, those behind open, those beyond shut. way: -1, or at
     * a fork the way taken (0 the leftmost, as site.ways()): the others go dark and shut. i -1: all is dark. Touches only
     * what changes. Until this is called for the first time, whatever was dressed last is next.
     */
    static CompletableFuture<Void> next(Realm realm, int i, int way) {
        realm.lights.led = true;
        return show(realm, i, way);
    }

    private static CompletableFuture<Void> show(Realm realm, int i, int way) {
        return CompletableFuture.runAsync(() -> {
            Patch p = realm.lights.next(new Cells(realm.world()), i, way);
            if (!p.isEmpty()) light(realm, p);
        }, realm.world()).whenComplete((v, ex) -> {
            if (ex != null) Quiet.once("the lights of a land", ex);
        });
    }

    /** Writes what the lights change; a lamp taller than a cell is written whole. */
    private static void light(Realm realm, Patch p) {
        BlockSelection s = Ground.cells(p);
        s.tryFixFiller(true);
        s.placeNoReturn(realm.world(), new Vector3i(), realm.world().getEntityStore().getStore());
    }

    /** Where the light over clearing i hangs, or the head of whatever is raised there; null until clearing i is dressed, and where its mast stands on a hill on the way instead of over it. */
    static Vector3d tall(Realm realm, int i) {
        Dressed d = DONE.getOrDefault(realm, Map.of()).get(i);
        if (d == null || d.top == null) return null;
        LandMap.Spot s = realm.trail.stops.get(i);
        return Math.hypot(d.top[0] - s.x(), d.top[2] - s.z()) > realm.trail.half(i) + 10 ? null : new Vector3d(d.top[0], d.top[1], d.top[2]);
    }

    /** The lamps along the way to clearing i and what shuts its mouth (Dresser.way). Gives how many lamps. */
    static int leg(Realm r, int i) {
        World w = r.world();
        int n = Standing.way(new Cells(w), new Hands(w, new Dressed()), r.trail, r.def, r.seed(), i).way(r.lights, i);      // a way is never undone
        Patch p = r.lights.now(new Cells(w));
        if (!p.isEmpty()) light(r, p);
        return n;
    }

    // ---- the ways of a fork, and what was used

    /** Puts the signpost's word over way n of a fork and the mark of what is up there at its mouth. kind: "fight", "elite", "place", "event", "trader" or "shrine" (any case). */
    static void way(Realm r, Site site, int n, String sign, String mouth, String kind) {
        r.world().execute(() -> {
            Dressed d = of(r, site);
            if (d == null || n < 0 || n >= site.ways().size()) return;
            Spot at = site.ways().get(n);
            Dresser m = Standing.mouth(new Cells(r.world()), new Hands(r.world(), d), r.trail, r.def, r.seed(), site, n, kind.toLowerCase(Locale.ROOT));
            run(r.world(), () -> {
                if (m.work.isEmpty()) return false;
                m.work.poll().run();
                return true;
            }, () -> {
                d.mine.addAll(m.mine);
                for (Map.Entry<Integer, Dressed> e : DONE.getOrDefault(r, Map.of()).entrySet()) if (e.getValue() == d) for (Lights.Switch l : m.lamps) r.lights.fork(-e.getKey(), n, l);
                Patch p = r.lights.now(new Cells(r.world()));
                if (!p.isEmpty()) light(r, p);
                Ref<EntityStore> c = Caption.set(r.world(), m.hung != null ? new Vector3d(m.hung[0], m.hung[1], m.hung[2]) : new Vector3d(at.at().x, at.at().y + 2.7, at.at().z), sign);
                if (c != null) d.captions.add(c);
            }, new CompletableFuture<>());
        });
    }

    /**
     * Cells of a site that are another block from now on (a stone that sings, a plinth that comes up): {x, y, z} each, whole blocks or things of one cell;
     * "" clears them; state: one of the block's own, or null. At once, on the land's own thread; when the site is taken away it goes with it.
     */
    static void put(Realm r, Site site, List<int[]> cells, String block, String state) {
        Dressed d = of(r, site);
        if (d == null) return;
        BlockType t = block.isEmpty() ? null : BlockType.getAssetMap().getAsset(block);
        if (t != null && state != null) t = t.getBlockForState(state);
        if (t == null && !block.isEmpty()) {
            Quiet.note("no block named " + block + (state == null ? "" : " with a state " + state));
            return;
        }
        BlockSelection b = new BlockSelection();
        for (int[] c : cells) {
            Holder<ChunkStore> own = t == null ? null : t.getBlockEntity();
            b.addBlockAtWorldPos(c[0], c[1], c[2], t == null ? 0 : BlockType.getAssetMap().getIndex(t.getId()), 0, 0, 0, own == null ? null : own.clone());
        }
        b.tryFixFiller(true);
        d.before.add(b.place(null, r.world(), null, null));
    }

    /** What a camp gets once it stands (Camp.furnish), in one go; it goes again with the site. Gives how much of it stands there then. */
    static int furnish(Realm r, Site site, List<Camp.Put> what) {
        Dressed d = of(r, site);
        if (d == null || what.isEmpty()) return 0;
        BlockSelection b = new BlockSelection();
        for (Camp.Put p : what) {
            BlockType t = BlockType.getAssetMap().getAsset(p.block());
            if (t == null) {
                Quiet.note("no block named " + p.block());
                continue;
            }
            Holder<ChunkStore> own = t.getBlockEntity();
            b.addBlockAtWorldPos(p.x(), p.y(), p.z(), BlockType.getAssetMap().getIndex(t.getId()), p.turn(), 0, 0, own == null ? null : own.clone());
        }
        b.tryFixFiller(true);
        d.before.add(b.place(null, r.world(), null, null));
        Cells now = new Cells(r.world());
        return (int) what.stream().filter(p -> now.id(p.x(), p.y(), p.z()) == BlockType.getAssetMap().getIndex(p.block())).count();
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
            b.addBlockAtWorldPos(x, y, z, BlockType.getAssetMap().getIndex(now.getId()), c.turned(x, y, z), 0, 0, own == null ? null : own.clone());
            b.tryFixFiller(true);
            BlockSelection before = b.place(null, r.world(), null, null);
            Dressed d = of(r, site);
            if (d != null) d.before.add(before);
        });
    }
}
