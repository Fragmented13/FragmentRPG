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
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.core.universe.world.storage.GetChunkFlags;
import com.hypixel.hytale.server.core.util.EventTitleUtil;
import dev.fragment.rpg.land.Corridor;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.RoadFinder;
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
import java.util.function.Consumer;

/**
 * One generated land with a road through it: an instance of one of the game's own lands under our rules, never saved,
 * gone when its last player leaves. The road is searched off the land's thread; everything else runs on it (make may
 * be called from anywhere). The same land and seed give the same road.
 */
final class Realm {
    /** The gate, ten stops... the first cut's road, as the proof walked it; fourteen follow with the camps. */
    static final int CLEARINGS = 11;
    static final double NEAR = 40, FAR = 70;
    /** How many seeds are tried before a land is given up. */
    static final int TRIES = 4;

    /** The lands that stand now, by their world's name. */
    private static final Map<String, Realm> OPEN = new ConcurrentHashMap<>();
    /** Who is on the way into a land, and what waits for their arrival. */
    private static final Map<UUID, CompletableFuture<Void>> ARRIVING = new ConcurrentHashMap<>();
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
    final Trail trail;
    private final List<Clearing> clearings;
    private final boolean[] trodden;
    /** The land seen from its road, for whoever leaves it. */
    final Corridor corridor;

    private Realm(Lands.Def def, long seed, World world, Trail trail) {
        this.def = def;
        this.seed = seed;
        this.world = world;
        this.trail = trail;
        List<Clearing> c = new ArrayList<>();
        for (int i = 0; i < trail.stops.size(); i++) {
            LandMap.Spot s = trail.stops.get(i);
            Vector3d middle = new Vector3d(s.x() + 0.5, s.y() + 1, s.z() + 0.5);
            int[] in = i == 0 ? null : trail.entry(i), out = i == trail.stops.size() - 1 ? null : trail.mouth(i);
            float yawIn = in == null ? 0 : yaw(s.x() - in[0], s.z() - in[1]), yawOut = out == null ? yawIn : yaw(out[0] - s.x(), out[1] - s.z());
            c.add(new Clearing(i, middle, in == null ? yawOut : yawIn, yawOut, Trail.FLOOR));
        }
        clearings = List.copyOf(c);
        corridor = new Corridor(trail);
        trodden = new boolean[trail.map.w * trail.map.d];
        for (RoadFinder.Leg l : trail.legs) for (int[] p : l.way()) for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++)
            if (trail.map.in(p[0] + dx, p[1] + dz)) trodden[trail.map.i(p[0] + dx, p[1] + dz)] = true;
    }

    /** Whether the road goes over a column, its edges included. */
    boolean trodden(int x, int z) {
        return trail.map.in(x, z) && trodden[trail.map.i(x, z)];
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

    /** 0 is the gate, then every stop in the order they are walked. */
    List<Clearing> clearings() {
        return clearings;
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
            return survey(w, d, s, says).handle((r, ex) -> {
                if (r != null) return CompletableFuture.completedFuture(r);
                if (ex != null) Quiet.once("making the land " + d.instance() + " " + s, ex);
                info("%s seed %d has no road of %d clearings%s", d.instance(), s, CLEARINGS, ex == null ? "" : " (" + ex + ")");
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

    private static CompletableFuture<Realm> survey(World w, Lands.Def d, long seed, Consumer<String> says) {
        long t0 = System.nanoTime();
        return w.getWorldConfig().getSpawnProvider().getSpawnPointAsync(w, NOBODY).thenComposeAsync(at -> {
            Vector3d s = at.getPosition();
            boolean fixed = d.from().size() == 2;
            int cx0 = fixed ? d.from().getFirst() >> 5 : ChunkUtil.chunkCoordinate((int) (d.island() ? s.x - d.length() / 2.0 : s.x - 32));
            int cz0 = fixed ? d.from().getLast() >> 5 : ChunkUtil.chunkCoordinate((int) (s.z - d.width() / 2.0));
            int nx = d.length() / 32, nz = d.width() / 32;
            LandMap m = new LandMap(cx0 << 5, cz0 << 5, nx << 5, nz << 5);
            AtomicInteger done = new AtomicInteger();
            List<CompletableFuture<?>> all = new ArrayList<>();
            for (int cx = cx0; cx < cx0 + nx; cx++) {
                for (int cz = cz0; cz < cz0 + nz; cz++) {
                    int x = cx, z = cz;
                    all.add(load(w, x, z).thenRunAsync(() -> {
                        Ground.read(w, m, x, z);
                        int n = done.incrementAndGet(), of = nx * nz;
                        if (n == of / 3 || n == 2 * of / 3) says.accept(n == of / 3 ? "The land takes shape..." : "Hills, trees, a way through...");
                    }, w));
                }
            }
            return CompletableFuture.allOf(all.toArray(new CompletableFuture[0])).thenApplyAsync(v -> {
                info("%d chunks made and read after %.0f ms", nx * nz, ms(t0));
                long t = System.nanoTime();
                Trail trail = Trail.find(m, CLEARINGS, NEAR, FAR, seed);
                info("the road was searched in %.0f ms: %s", ms(t), trail == null ? "none" : trail.stops.size() + " clearings");
                return trail;
            }, SEARCH);
        }, w).thenApplyAsync(trail -> trail == null ? null : shape(new Realm(d, seed, w, trail)), w);
    }

    /** One column with all its sections, which come one by one. */
    private static CompletableFuture<Void> load(World w, int cx, int cz) {
        return w.getChunkStore().getChunkReferenceAsync(ChunkUtil.indexChunk(cx, cz), GetChunkFlags.NONE).thenComposeAsync(r -> {
            CompletableFuture<?>[] s = new CompletableFuture[10];
            for (int y = 0; y < 10; y++) s[y] = w.getChunkStore().getChunkSectionReferenceAsync(cx, y, cz, GetChunkFlags.NONE);
            return CompletableFuture.allOf(s);
        }, w);
    }

    /** Earthworks and dress, before anybody is let in. */
    private static Realm shape(Realm r) {
        long t = System.nanoTime();
        BlockSelection works = Ground.works(r.world, r.trail, r.def, r.seed);
        double made = ms(t);
        t = System.nanoTime();
        works.placeNoReturn(r.world, new org.joml.Vector3i(), r.world.getEntityStore().getStore());
        double placed = ms(t);
        t = System.nanoTime();
        int things = Sites.road(r);
        info("%d cells of road and floors worked out in %.0f ms, placed in %.0f ms; %d things set along it in %.0f ms", works.getBlockCount(), made, placed, things, ms(t));
        Transform gate = r.arrival();
        r.world.getWorldConfig().setSpawnProvider(new GlobalSpawnProvider(gate));
        OPEN.put(r.world.getName(), r);
        return r;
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
                Transform here = new Transform(new Vector3d(tc.getPosition()), new Rotation3f(head == null ? tc.getRotation() : head.getRotation()));
                ARRIVING.put(player.getUuid(), there);
                InstancesPlugin.teleportPlayerToLoadingInstance(ref, store, CompletableFuture.completedFuture(world), here, arrival());
            } catch (RuntimeException e) {
                ARRIVING.remove(player.getUuid());
                there.completeExceptionally(e);
            }
        });
        return there;
    }

    /** Every player's game that is ready in a world (PlayerReadyEvent), on that world's thread: in a land of ours the walk begins; at home what was kept is given back. */
    static void ready(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        Realm r = of(store.getExternalData().getWorld());
        if (r == null) {
            if (Modes.giveBack(store, ref, player.getUuid())) info("%s is home, in their own game mode", player.getUsername());
            return;
        }
        Modes.adventure(store, ref, player.getUuid());
        // a moment after the loading picture, so the first look down the road comes first
        Compat.after(r.world, () -> {
            if (ref.isValid()) EventTitleUtil.showEventTitleToPlayer(player, Message.raw(r.def.name()), Message.raw(r.def.line()), true, null, 5f, 1.5f, 1.5f);
        }, 1200);
        Wander.begin(player);
        info("%s has arrived in %s (%s, seed %d)", player.getUsername(), r.def.name(), r.def.instance(), r.seed);
        CompletableFuture<Void> there = ARRIVING.remove(player.getUuid());
        if (there != null) there.complete(null);
    }

    /** Sends a player home, to where they came from; the land goes when the last has left. */
    CompletableFuture<Void> leave(PlayerRef player) {
        CompletableFuture<Void> gone = new CompletableFuture<>();
        world.execute(() -> {
            try {
                Ref<EntityStore> ref = player.getReference();
                if (ref == null || !ref.isValid() || of(ref.getStore().getExternalData().getWorld()) != this) throw new IllegalStateException("not in this land");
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
