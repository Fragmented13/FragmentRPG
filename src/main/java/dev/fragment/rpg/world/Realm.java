package dev.fragment.rpg.world;

import com.hypixel.hytale.builtin.instances.InstancesPlugin;
import com.hypixel.hytale.builtin.instances.config.InstanceWorldConfig;
import com.hypixel.hytale.builtin.instances.removal.WorldEmptyCondition;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.util.ChunkUtil;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.modules.entity.component.HeadRotation;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.time.WorldTimeResource;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.Universe;
import com.hypixel.hytale.server.core.universe.world.ClientEffectWorldSettings;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.spawn.GlobalSpawnProvider;
import com.hypixel.hytale.server.core.universe.world.storage.ChunkStore;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.core.universe.world.storage.GetChunkFlags;
import com.hypixel.hytale.server.core.util.EventTitleUtil;
import dev.fragment.rpg.land.Corridor;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.Consumer;

/**
 * One generated land with a road through it: an instance of one of the game's own lands under our rules, never saved,
 * gone when its last player leaves. The road is searched off the land's thread; everything else runs on it (make may
 * be called from anywhere). The same land and seed give the same road.
 */
final class Realm {
    /**
     * What a player waits for: NEAR blocks of the land, a road of FIRST clearings found in them, and STAND of those built.
     * The rest of the land is made while they set out, and the road is then searched again from the last one built, or
     * from one after it, on all of it.
     */
    static final int NEAR = 256, FIRST = 4, STAND = 3;
    /** (Trials) The next lands have no road beyond their beginning. */
    static volatile boolean endless = true;
    /** How many seeds are tried before a land is given up. */
    static final int TRIES = 4;

    /** The lands that stand now, by their world's name. */
    private static final Map<String, Realm> OPEN = new ConcurrentHashMap<>();
    /** Who is on the way into a land, and what waits for their arrival. */
    private static final Map<UUID, CompletableFuture<Void>> ARRIVING = new ConcurrentHashMap<>();
    private static final Map<UUID, Realm> BOUND = new ConcurrentHashMap<>();
    private static final ExecutorService SEARCH = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "FragmentRPG road");
        t.setDaemon(true);
        t.setPriority(Thread.NORM_PRIORITY - 1);
        return t;
    });
    /** The land's own spawn point depends on who asks: nobody asks, so a seed always starts at the same place. */
    private static final UUID NOBODY = new UUID(0x4652414752504731L, 1L);

    final Lands.Def def;
    private final long seed;
    private final World world;
    /** The road as far as it is known: a longer one takes its place once, on the land's thread. */
    volatile Trail trail;
    /** Read by anybody: grows once, when the rest of the road is found. */
    private volatile List<Clearing> clearings = List.of();
    private final List<CompletableFuture<Void>> stands = new ArrayList<>();
    /** What is still being made of it. */
    private volatile Beyond beyond;
    /** The land seen from its road, for whoever leaves it; made anew when the road has grown. */
    volatile Corridor corridor;
    /** Which way is open and lit (Sites.next); on the land's thread. */
    final Lights lights;
    /** Only shown (/rpg walk): no journey says what is next, so the walker's own steps do. */
    volatile boolean shown;

    private Realm(Lands.Def def, long seed, World world, Trail trail) {
        this.def = def;
        this.seed = seed;
        this.world = world;
        this.trail = trail;
        for (int i = 0; i < trail.wishes.size(); i++) stands.add(new CompletableFuture<>());
        corridor = new Corridor(trail);
        lights = new Lights(trail.wishes.size());
        found(STAND);
    }

    /** The first n clearings as the trail has them now: those that will not move any more. */
    private void found(int n) {
        List<Clearing> c = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            LandMap.Spot s = trail.stops.get(i);
            int[] in = i == 0 ? null : trail.entry(i), out = i >= trail.legs.size() ? null : trail.mouth(i);
            float yawIn = in == null ? 0 : yaw(s.x() - in[0], s.z() - in[1]), yawOut = out == null ? yawIn : yaw(out[0] - s.x(), out[1] - s.z());
            c.add(new Clearing(i, new Vector3d(s.x() + 0.5, s.y() + 1, s.z() + 0.5), in == null ? yawOut : yawIn, yawOut, trail.half(i)));
        }
        clearings = List.copyOf(c);
    }

    static Realm of(World w) {
        return w == null ? null : OPEN.get(w.getName());
    }

    static Collection<Realm> all() {
        return OPEN.values();
    }

    String land() {
        return def.key();
    }

    long seed() {
        return seed;
    }

    World world() {
        return world;
    }

    /**
     * 0 is the gate; then one clearing for every stop and every camp of a land, in the order they are walked: fourteen
     * (Trail.LAND). A new land knows its first three; the rest join some seconds later, all at once (size() says how
     * many a whole land has; wait for ready(i) before asking for clearing i or for the leg that leads there).
     */
    List<Clearing> clearings() {
        return clearings;
    }

    /** How many clearings the whole land has. */
    int size() {
        return trail.wishes.size();
    }

    /** Clearing i and the leg before it are shaped and can be stood on. Fails where the land ran out of road. */
    CompletableFuture<Void> ready(int i) {
        if (!stands(i) && beyond != null) beyond.all();
        return stands.get(i).copy();
    }

    /** Whether clearing i stands already, so that nobody has to wait for it. */
    boolean stands(int i) {
        return stands.get(i).isDone();
    }

    /** The ground points of the path from clearing i to i + 1, about a block apart: where feet stand. */
    List<Vector3d> leg(int i) {
        List<Vector3d> out = new ArrayList<>();
        for (int[] p : trail.legs.get(i).way()) out.add(new Vector3d(p[0] + 0.5, trail.floor(p[0], p[1]) + 1, p[1] + 0.5));
        return out;
    }

    /** The yaw that looks along (dx, dz). */
    static float yaw(double dx, double dz) {
        return (float) Math.atan2(-dx, -dz);
    }

    private static double ms(long since) {
        return (System.nanoTime() - since) / 1e6;
    }

    private static void info(String f, Object... a) {
        RpgPlugin.get().info("land: " + f, a);
    }

    /**
     * Makes a land and its road; says tells the waiting player how it goes, in plain words. Up to four seeds are tried,
     * always the same ones for the same first seed.
     */
    static CompletableFuture<Realm> make(String land, long seed, World home, Transform back, Consumer<String> says) {
        Lands.Def d = Lands.get(land);
        if (d == null) return CompletableFuture.failedFuture(new IllegalArgumentException("no land named " + land));
        return attempt(d, seed, 0, home, back, says);
    }

    private static CompletableFuture<Realm> attempt(Lands.Def d, long seed, int n, World home, Transform back, Consumer<String> says) {
        long s = n == 0 ? seed : seed * 31 + 7919L * n, t = System.nanoTime();
        return spawn(d, s, home, back).thenCompose(w -> {
            info("%s seed %d is up after %.0f ms as %s", d.instance(), s, ms(t), w.getName());
            return survey(w, d, s, n + 1 >= TRIES, says).handle((r, ex) -> {
                if (r != null) return CompletableFuture.completedFuture(r);
                if (ex != null) Quiet.once("making the land " + d.instance() + " " + s, ex);
                info("%s seed %d has no road%s", d.instance(), s, ex == null ? "" : " (" + ex + ")");
                InstancesPlugin.safeRemoveInstance(w);
                if (n + 1 >= TRIES) return CompletableFuture.<Realm>failedFuture(new IllegalStateException("no road in " + TRIES + " lands"));
                says.accept("No good road there. Another land...");
                return attempt(d, seed, n + 1, home, back, says);
            }).thenCompose(f -> f);
        });
    }

    /** The game's own generator under our rules. Nothing of it is ever saved. */
    private static CompletableFuture<World> spawn(Lands.Def d, long seed, World home, Transform back) {
        return InstancesPlugin.get().spawnInstance(d.instance(), null, home, back, c -> {
            c.setSeed(seed);
            c.setGameplayConfig("Fragment_Rpg_Land");          // nothing broken, gathered, placed or lost
            c.setSpawningNPC(false);                           // none of the game's own creatures...
            c.setIsSpawnMarkersEnabled(false);                 // ...nor those its ruins bring
            c.setObjectiveMarkersEnabled(false);
            c.setPvpEnabled(false);
            c.setFallDamageEnabled(false);
            c.setGameTime(WorldTimeResource.ZERO_YEAR.plusSeconds((long) (d.hour() * 3600)));
            c.setGameTimePaused(true);
            c.setForcedWeather(d.weather());
            ClientEffectWorldSettings sun = new ClientEffectWorldSettings();
            sun.setSunHeightPercent(d.sunHeight());
            sun.setSunAngleRadians((float) Math.toRadians(d.sunAngle()));
            c.setClientEffects(sun);
            c.setCanUnloadChunks(false);                       // an unloaded chunk would come back without its road
            c.setCanSaveChunks(false);
            c.setDeleteOnRemove(true);
            c.setDeleteOnUniverseStart(true);                  // after a crash the next start clears it away
            InstanceWorldConfig.ensureAndGet(c).setRemovalConditions(new WorldEmptyCondition(1800));     // half an hour to walk in
        });
    }

    /** Reads the land as it is made, finds its road and builds the first of it. last: no other land will be tried after this one. */
    private static CompletableFuture<Realm> survey(World w, Lands.Def d, long seed, boolean last, Consumer<String> says) {
        long t0 = System.nanoTime();
        return w.getWorldConfig().getSpawnProvider().getSpawnPointAsync(w, NOBODY).thenComposeAsync(at -> {
            Vector3d s = at.getPosition();
            boolean fixed = d.from().size() == 2;
            int cx0 = fixed ? d.from().getFirst() >> 5 : ChunkUtil.chunkCoordinate((int) (d.island() ? s.x - d.length() / 2.0 : s.x - 32));
            int cz0 = fixed ? d.from().getLast() >> 5 : ChunkUtil.chunkCoordinate((int) (s.z - d.width() / 2.0));
            int nx = d.length() / 32, nz = d.width() / 32, all = Math.max(nz, d.wide() / 32), near = NEAR / 32, side = (all - nz) / 2;
            LandMap m = new LandMap(cx0 << 5, cz0 - side << 5, nx << 5, all << 5);
            List<int[]> begin = new ArrayList<>(), beyond = new ArrayList<>();          // the beginning, then on along the land
            for (int cx = cx0; cx < cx0 + nx; cx++) for (int cz = cz0 - side; cz < cz0 - side + all; cz++) (cx < cx0 + near && cz >= cz0 && cz < cz0 + nz ? begin : beyond).add(new int[]{cx, cz});
            // The beginning alone, and the rest only once there is a road (Beyond): the game makes what it is asked for in any order, so with all 196 columns asked for
            // at once he stood before the gate until nearly the last was made: 35 to 51 s, where 0.7.1 took 27 and this takes 12 to 24 (his PC's files, one slow hour, Dec 22).
            AtomicLong took = new AtomicLong();
            return read(w, m, begin, says, took).thenApplyAsync(v -> {
                info("the first %d chunks made and read after %.0f ms, %.0f of them our own reading", near * nz, ms(t0), took.get() / 1e6);
                long t = System.nanoTime();
                Trail trail = Trail.begin(m, m.part(cx0 << 5, cz0 << 5, NEAR, nz << 5), Trail.LAND, FIRST, seed, last);
                info("the road's beginning was searched in %.0f ms: %s", ms(t), trail == null ? "none" : trail.stops.size() + " clearings");
                return trail;
            }, SEARCH).thenApplyAsync(trail -> {
                if (trail == null) return null;
                Realm r = new Realm(d, seed, w, trail);
                for (int i = 0; i < STAND; i++) r.shape(i);
                w.getWorldConfig().setSpawnProvider(new GlobalSpawnProvider(r.arrival()));
                OPEN.put(w.getName(), r);
                Beyond rest = new Beyond(w, m, beyond, took);
                r.beyond = rest;
                Compat.after(w, rest::all, CALM_MS);
                rest.made.thenApplyAsync(v -> {
                    long t = System.nanoTime();
                    LandCheck.keep(m, d.key() + "-" + seed);
                    Trail whole = endless ? trail.goOn(STAND) : null;
                    info("the rest of the land made after %.0f ms (%.0f our own reading), its road searched in %.0f ms: %s", (t - t0) / 1e6, took.get() / 1e6, ms(t), whole == null ? "none" : whole.stops.size() + " clearings");
                    if (whole == null) throw new IllegalStateException("the land ran out of road");
                    return new Whole(whole, new Corridor(whole));
                }, SEARCH).thenAcceptAsync(r::goOn, w).whenComplete((v, ex) -> {
                    if (ex == null) return;
                    if (w.isAlive()) Quiet.once("the rest of the road", ex);        // (left again before it was found: nothing went wrong)
                    for (CompletableFuture<Void> f : r.stands) f.completeExceptionally(ex);
                });
                return r;
            }, w);
        }, w);
    }

    /** Chunks into the map, each read on the land's thread as it comes. */
    private static CompletableFuture<Void> read(World w, LandMap m, List<int[]> chunks, Consumer<String> says, AtomicLong took) {
        List<CompletableFuture<?>> all = new ArrayList<>();
        AtomicInteger done = new AtomicInteger();
        int of = chunks.size();
        for (int[] c : chunks) {
            all.add(load(w, c[0], c[1]).thenRunAsync(() -> {
                look(w, m, c, took);
                int n = done.incrementAndGet();
                if (says != null && (n == of / 3 || n == 2 * of / 3)) says.accept(n == of / 3 ? "The land takes shape..." : "Hills, trees, a way through...");
            }, w));
        }
        return CompletableFuture.allOf(all.toArray(new CompletableFuture[0]));
    }

    /** So many columns of the land beyond are asked for at once while he looks round at the gate, and for how long: his own surroundings are being made too. */
    private static final int CALMLY = 8;
    private static final long CALM_MS = 15_000;

    /** The land beyond its beginning: asked for calmly at first, all that is left after a while, or as soon as somebody waits for it. */
    private static final class Beyond {
        final CompletableFuture<Void> made = new CompletableFuture<>();
        private final World w;
        private final LandMap m;
        private final List<int[]> columns;
        private final AtomicLong took;
        private final AtomicInteger next = new AtomicInteger(), done = new AtomicInteger();

        Beyond(World w, LandMap m, List<int[]> columns, AtomicLong took) {
            this.w = w;
            this.m = m;
            this.columns = columns;
            this.took = took;
            if (columns.isEmpty()) made.complete(null);
            for (int i = 0; i < CALMLY; i++) ask();
        }

        /** Everything that is left, at once. */
        void all() {
            while (next.get() < columns.size() && !made.isDone()) ask();
        }

        private void ask() {
            int i = next.getAndIncrement();
            if (i >= columns.size() || made.isDone()) return;
            int[] c = columns.get(i);
            load(w, c[0], c[1]).thenRunAsync(() -> look(w, m, c, took), w).whenComplete((v, ex) -> {
                if (ex != null) made.completeExceptionally(ex);
                else if (done.incrementAndGet() == columns.size()) made.complete(null);
                else ask();
            });
        }
    }

    /** One column is read into the map; what that takes of the land's own thread is added up. */
    private static void look(World w, LandMap m, int[] c, AtomicLong took) {
        long t = System.nanoTime();
        Ground.read(w, m, c[0], c[1]);
        took.addAndGet(System.nanoTime() - t);
    }

    /** (Trials) The game's own generator is quick where there is nothing to make: so many ms a column, one after another, are what a true land costs. */
    private static final int SLOW = Integer.getInteger("fragment.rpg.slowland", 0);
    private static CompletableFuture<Void> maker = CompletableFuture.completedFuture(null);

    private static synchronized CompletableFuture<Void> slowly() {
        if (SLOW > 0) maker = maker.thenRunAsync(() -> { }, CompletableFuture.delayedExecutor(SLOW, java.util.concurrent.TimeUnit.MILLISECONDS));
        return maker;
    }

    /** One column with all its sections, which come one by one. */
    private static CompletableFuture<Void> load(World w, int cx, int cz) {
        return slowly().thenCompose(z -> column(w, cx, cz));
    }

    private static CompletableFuture<Void> column(World w, int cx, int cz) {
        return w.getChunkStore().getChunkReferenceAsync(ChunkUtil.indexChunk(cx, cz), GetChunkFlags.NONE).thenComposeAsync(r -> {
            CompletableFuture<?>[] s = new CompletableFuture[10];
            for (int y = 0; y < 10; y++) s[y] = w.getChunkStore().getChunkSectionReferenceAsync(cx, y, cz, GetChunkFlags.NONE);
            return CompletableFuture.allOf(s);
        }, w);
    }

    /**
     * Whether the ground at a place lives (its section is made and ticks). What is put on ground that does not is not refused by the game: it is
     * taken out of the world, kept with the section, and put back by itself once that ticks, as the game's own creature with a mind of its own and
     * nobody of ours holding it. In his game on Dec 24 the last boss had four strangers with him for that: whoever puts something down asks first.
     */
    static boolean lives(Store<EntityStore> store, Vector3d at) {
        ChunkStore chunks = store.getExternalData().getWorld().getChunkStore();
        Ref<ChunkStore> section = chunks.getChunkSectionReference(ChunkUtil.chunkCoordinate(at.x), ChunkUtil.chunkCoordinate(at.y), ChunkUtil.chunkCoordinate(at.z));
        return section != null && section.isValid() && !chunks.getStore().getArchetype(section).contains(ChunkStore.REGISTRY.getNonTickingComponentType());
    }

    /** The ground round a place lives from now on, though nobody has been near it yet: a body stood where it does not is not taken by the world. */
    void live(Vector3d at) {
        int y = ChunkUtil.chunkCoordinate((int) at.y);
        for (int cx = ChunkUtil.chunkCoordinate((int) at.x - 14); cx <= ChunkUtil.chunkCoordinate((int) at.x + 14); cx++) {
            for (int cz = ChunkUtil.chunkCoordinate((int) at.z - 14); cz <= ChunkUtil.chunkCoordinate((int) at.z + 14); cz++) {
                world.getChunkStore().getChunkReferenceAsync(ChunkUtil.indexChunk(cx, cz), GetChunkFlags.SET_TICKING);
                for (int cy = Math.max(0, y - 1); cy <= Math.min(9, y + 1); cy++) world.getChunkStore().getChunkSectionReferenceAsync(cx, cy, cz, GetChunkFlags.SET_TICKING);
            }
        }
    }

    private record Whole(Trail trail, Corridor corridor) { }

    /** The rest is found: one clearing a tick, so that nobody walking in the first ones feels it. */
    private void goOn(Whole w) {
        trail = w.trail();
        corridor = w.corridor();
        found(trail.stops.size());
        next(STAND);
    }

    private void next(int i) {
        if (i >= size() || !world.isAlive()) return;
        shape(i);
        Compat.after(world, () -> next(i + 1), 50);
    }

    /** The earthworks of clearing i and of the leg before it, and the road's own lights: then it can be stood on. */
    private void shape(int i) {
        long t = System.nanoTime();
        int[] b = trail.box(i);
        BlockSelection works = Ground.works(world, trail, def, seed, b[0], b[1], b[2], b[3]);
        double made = ms(t);
        works.placeNoReturn(world, new org.joml.Vector3i(), world.getEntityStore().getStore());
        int things = i == 0 ? 0 : Sites.leg(this, i);
        info("clearing %d and the way there: %d cells in %.1f ms (worked out in %.1f), %d lights", i, works.getBlockCount(), ms(t), made, things);
        stands.get(i).complete(null);
    }

    /** Where one arrives: at the back of the gate's clearing, looking through the stones down the road. */
    Transform arrival() {
        Clearing g = clearings.getFirst();
        double dx = -Math.sin(g.yawOut()), dz = -Math.cos(g.yawOut());
        return new Transform(g.middle().x - dx * 6, g.middle().y, g.middle().z - dz * 6, 0f, g.yawOut(), 0f);
    }

    /** Takes a player in, to the gate; done when their game says it is ready. They come back to where they stand now. */
    CompletableFuture<Void> enter(PlayerRef player) {
        CompletableFuture<Void> there = new CompletableFuture<>();
        Ref<EntityStore> ref = player.getReference();
        if (ref == null || !ref.isValid()) return CompletableFuture.failedFuture(new IllegalStateException("the player is gone"));
        World from = ref.getStore().getExternalData().getWorld();
        from.execute(() -> {
            try {
                if (!ref.isValid()) throw new IllegalStateException("the player is gone");
                Store<EntityStore> store = ref.getStore();
                TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
                HeadRotation head = store.getComponent(ref, HeadRotation.getComponentType());
                // out of another land of ours, or out of home: they come back to where this one was asked for from (spawn), not into the last one
                Transform here = of(from) != null || Homes.of(from) != null ? null : new Transform(new Vector3d(tc.getPosition()), new Rotation3f(head == null ? tc.getRotation() : head.getRotation()));
                BOUND.put(player.getUuid(), this);
                ARRIVING.put(player.getUuid(), there);
                InstancesPlugin.teleportPlayerToLoadingInstance(ref, store, CompletableFuture.completedFuture(world), here, arrival());
            } catch (RuntimeException e) {
                lost(player.getUuid(), "the way did not open");
                there.completeExceptionally(e);
            }
        });
        return there;
    }

    /** Every player's game that is ready in a world (PlayerReadyEvent), on that world's thread: in a land of ours the walk begins; at home what was kept is given back. */
    static void ready(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        Realm r = of(store.getExternalData().getWorld());
        CompletableFuture<Void> there = ARRIVING.get(player.getUuid());
        if (there != null && (r == null || r != BOUND.get(player.getUuid()))) lost(player.getUuid(), "the game brought him elsewhere");
        if (r == null) {
            if (Modes.giveBack(store, ref, player.getUuid())) info("%s is home, in their own game mode", player.getUsername());
            return;
        }
        Modes.adventure(store, ref, player.getUuid());
        // a moment after the loading picture, so the first look down the road comes first
        Compat.after(r.world, () -> {
            // (whoever begins a journey here gets the land's own crest from it: OnFoot.arrived)
            boolean crest = Journeys.get(player.getUuid()) != null && Moment.of(RpgPlugin.get().kit(), r.def.name(), null) != null;
            if (ref.isValid() && !crest) EventTitleUtil.showEventTitleToPlayer(player, Message.raw(r.def.name()), Message.raw(r.def.line()), true, null, 5f, 1.5f, 1.5f);
        }, 1200);
        Wander.begin(player);
        info("%s has arrived in %s (%s, seed %d)", player.getUsername(), r.def.name(), r.def.instance(), r.seed);
        there = ARRIVING.remove(player.getUuid());
        BOUND.remove(player.getUuid());
        if (there != null) there.complete(null);
    }

    /** Whoever is on the way into a land and will not come: he quit on the way, or the game put him down somewhere else. Whoever waits for him hears it. */
    static void lost(UUID player, String why) {
        CompletableFuture<Void> there = ARRIVING.remove(player);
        BOUND.remove(player);
        if (there != null) there.completeExceptionally(new IllegalStateException(why));
    }

    /** Sends a player home, to where they came from; the land goes when the last has left. */
    CompletableFuture<Void> leave(PlayerRef player) {
        CompletableFuture<Void> gone = new CompletableFuture<>();
        world.execute(() -> {
            try {
                Ref<EntityStore> ref = player.getReference();
                if (ref == null || !ref.isValid()) {            // he has quit: the game itself brings him home when he comes back
                    gone.complete(null);
                    return;
                }
                if (of(ref.getStore().getExternalData().getWorld()) != this) throw new IllegalStateException("not in this land");
                Modes.giveBack(ref.getStore(), ref, player.getUuid());
                InstancesPlugin.exitInstance(ref, ref.getStore()).whenComplete((v, ex) -> {
                    if (ex != null) gone.completeExceptionally(ex);
                    else gone.complete(null);
                });
            } catch (RuntimeException e) {
                gone.completeExceptionally(e);
            }
        });
        return gone;
    }

    /** Takes the land away once nobody is in it. */
    void remove() {
        OPEN.remove(world.getName());
        if (world.isAlive()) InstancesPlugin.safeRemoveInstance(world);
    }

    /** Forgets the lands whose worlds are gone (the game removes an empty one by itself). */
    static void sweep() {
        OPEN.values().removeIf(r -> !r.world.isAlive() || Universe.get().getWorld(r.world.getName()) == null);
    }
}
