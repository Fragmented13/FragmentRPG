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
import com.hypixel.hytale.server.core.modules.entity.teleport.Teleport;
import com.hypixel.hytale.server.core.modules.time.WorldTimeResource;
import com.hypixel.hytale.server.core.prefab.selection.standard.BlockSelection;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.spawn.GlobalSpawnProvider;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.core.universe.world.storage.GetChunkFlags;
import com.hypixel.hytale.server.core.util.EventTitleUtil;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomePlan;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Home as it stands now: an empty world of its own with the island put into it, under the rules of a land of ours, never
 * saved. It is worked out from the plan (rpg/home.json) and from its owner's record of runs, so the same record always
 * gives the same place. Everything but make and enter runs on its own thread.
 */
final class Home {
    static final String INSTANCE = "Fragment_Rpg_Home", SKY = "Fragment_Rpg_Home";
    /** The hour one comes home at: late afternoon after a won run, night after a lost one. */
    static final double WON_HOUR = 17.6, LOST_HOUR = 21.6;
    /** How far below the ground a fall ends, back at the gate. */
    static final int DEEP = 26;
    /** Something that moors is put up in so many layers, one every so many ms. */
    static final int LAYERS = 44;
    static final long LAYER_MS = 180;

    final UUID owner;
    final World world;
    final HomePlan plan;
    final HomeBook book;
    final HomePeople people;
    /** The stage and the steps still to go that stand now. */
    private int stage, left;
    private Map<Long, HomeBlocks.Put> stands = new HashMap<>();
    private boolean building;
    /** Who walked through the gate, and where everybody stood at the last look. */
    private final Map<UUID, Walker> walkers = new ConcurrentHashMap<>();
    final AtomicBoolean busy = new AtomicBoolean();

    private static final class Walker {
        boolean out;
        long told;
    }

    private Home(UUID owner, World world, HomePlan plan, HomeBook book, Look look) {
        this.owner = owner;
        this.world = world;
        this.plan = plan;
        this.book = book;
        people = new HomePeople(look);
    }

    private static void info(String f, Object... a) {
        RpgPlugin.get().info("home: " + f, a);
    }

    private static double ms(long since) {
        return (System.nanoTime() - since) / 1e6;
    }

    int stage() {
        return stage;
    }

    int left() {
        return left;
    }

    int cells() {
        return stands.size();
    }

    Map<Long, HomeBlocks.Put> stands() {
        return stands;
    }

    /**
     * Opens a home: the empty world, its ground and its people. at: the stage to show, or 0 for what the record says; the
     * record's runs that were not shown yet are left for settle().
     */
    static CompletableFuture<Home> make(UUID owner, HomeBook book, HomePlan plan, Look look, int at, double hour, World from, Transform back) {
        long t = System.nanoTime();
        return InstancesPlugin.get().spawnInstance(INSTANCE, null, from, back, c -> {
            c.setGameplayConfig("Fragment_Rpg_Land");          // nothing broken, gathered, placed or lost
            c.setSpawningNPC(false);
            c.setIsSpawnMarkersEnabled(false);
            c.setObjectiveMarkersEnabled(false);
            c.setPvpEnabled(false);
            c.setFallDamageEnabled(false);
            c.setGameTime(WorldTimeResource.ZERO_YEAR.plusSeconds((long) (hour * 3600)));
            c.setGameTimePaused(true);
            c.setForcedWeather(SKY);
            c.setCanUnloadChunks(false);
            c.setCanSaveChunks(false);
            c.setDeleteOnRemove(true);
            c.setDeleteOnUniverseStart(true);
            InstanceWorldConfig.ensureAndGet(c).setRemovalConditions(new WorldEmptyCondition(10800));      // a journey of three hours finds its way back here
        }).thenCompose(w -> {
            Home h = new Home(owner, w, plan, book, look);
            int first = at > 0 ? at : plan.reached(book.steps(book.seen()));
            h.stage = first;
            h.left = at > 0 ? 1 : plan.left(book.steps(book.seen()));
            return CompletableFuture.supplyAsync(() -> HomeBlocks.cells(plan, h.stage, h.left, book.runs().subList(0, book.seen())), w).thenCompose(cells -> h.load(cells).thenApplyAsync(v -> {
                double loaded = ms(t);
                long u = System.nanoTime();
                HomeBlocks.put(w, HomeBlocks.whole(cells));
                h.stands = cells;
                h.people.stand(w.getEntityStore().getStore(), plan.people(h.stage), h::later);
                w.getWorldConfig().setSpawnProvider(new GlobalSpawnProvider(h.arrival()));
                info("stage %d is up after %.0f ms as %s: %d cells put down in %.0f ms, %d people", h.stage, ms(t), w.getName(), cells.size(), ms(u), h.people.all().size());
                if (loaded > 3000) info("its world took %.0f ms", loaded);
                return h;
            }, w));
        });
    }

    /** Every column the cells lie in, loaded: a block put into a chunk that is not there is lost. */
    private CompletableFuture<Void> load(Map<Long, HomeBlocks.Put> cells) {
        Map<Long, int[]> columns = new HashMap<>();
        for (Long k : cells.keySet()) {
            int cx = HomeBlocks.x(k) >> 5, cz = HomeBlocks.z(k) >> 5;
            columns.put(ChunkUtil.indexChunk(cx, cz), new int[]{cx, cz});
        }
        List<CompletableFuture<?>> all = new ArrayList<>();
        for (int[] c : columns.values()) {
            all.add(world.getChunkStore().getChunkReferenceAsync(ChunkUtil.indexChunk(c[0], c[1]), GetChunkFlags.NONE).thenComposeAsync(r -> {
                CompletableFuture<?>[] s = new CompletableFuture[10];
                for (int y = 0; y < 10; y++) s[y] = world.getChunkStore().getChunkSectionReferenceAsync(c[0], y, c[1], GetChunkFlags.NONE);
                return CompletableFuture.allOf(s);
            }, world));
        }
        return CompletableFuture.allOf(all.toArray(new CompletableFuture[0]));
    }

    private void later(long ms, Runnable what) {
        Compat.after(world, () -> {
            if (world.isAlive()) what.run();
        }, ms);
    }

    private static Transform look(HomePlan.Spot s) {
        return new Transform(s.x(), s.y() + HomeBlocks.GROUND, s.z(), 0f, Realm.yaw(s.lookX() - s.x(), s.lookZ() - s.z()), 0f);
    }

    /** Where one comes in: off the road, through the gate, with everything in front. */
    Transform arrival() {
        return look(plan.spot("arrive"));
    }

    /** Takes a player in. They come back, when they leave, to where they stand now. */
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
                InstancesPlugin.teleportPlayerToLoadingInstance(ref, store, CompletableFuture.completedFuture(world), here, arrival());
                there.complete(null);
            } catch (RuntimeException e) {
                there.completeExceptionally(e);
            }
        });
        return there;
    }

    /** A player's game is ready here: the walk in, and then whatever the runs since the last visit have brought. */
    void ready(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        Modes.adventure(store, ref, player.getUuid());
        walkers.put(player.getUuid(), new Walker());
        HomePlan.Stage s = plan.stage(stage);
        later(1200, () -> {
            if (ref.isValid()) EventTitleUtil.showEventTitleToPlayer(player, Message.raw("The Near End"), Message.raw(s.line()), true, null, 5f, 1.5f, 1.5f);
        });
        info("%s is home: stage %d, %d runs on the path", player.getUsername(), stage, book.runs().size());
        if (player.getUuid().equals(owner) && book.seen() < book.runs().size()) later(6500, () -> settle(true));
    }

    /** Sends a player back to where they came from. */
    CompletableFuture<Void> leave(PlayerRef player) {
        CompletableFuture<Void> gone = new CompletableFuture<>();
        world.execute(() -> {
            try {
                Ref<EntityStore> ref = player.getReference();
                if (ref == null || !ref.isValid() || Homes.of(ref.getStore().getExternalData().getWorld()) != this) throw new IllegalStateException("not at home");
                walkers.remove(player.getUuid());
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

    /** Brings the place up to its record, in front of whoever is here. */
    void settle(boolean slowly) {
        int steps = book.steps(), n = plan.reached(steps);
        boolean higher = n > stage;
        become(n, plan.left(steps), book.runs(), slowly);
        book.seeAll();
        Homes.keep(owner, book);
        if (higher) tell("The Near End has grown", plan.stage(n).line());
        else if (left > 0) tell("Something out there has come nearer", left == 1 ? "One more run, and it is here." : left + " steps to go: a lost run is one, a won run two.");
    }

    /** Turns what stands into another state: whole at once, or layer by layer from below. */
    void become(int to, int toGo, List<HomeBook.Walked> runs, boolean slowly) {
        if (building) return;
        long t = System.nanoTime();
        Map<Long, HomeBlocks.Put> next = HomeBlocks.cells(plan, to, toGo, runs);
        List<BlockSelection> layers = HomeBlocks.change(stands, next, slowly ? LAYERS : 1);
        double worked = ms(t);
        Store<EntityStore> store = world.getEntityStore().getStore();
        stage = to;
        left = toGo;
        stands = next;
        building = true;
        load(next).thenRunAsync(() -> {
            long wait = 0;
            for (BlockSelection s : layers) {
                if (wait == 0) HomeBlocks.put(world, s);
                else later(wait, () -> HomeBlocks.put(world, s));
                wait += LAYER_MS;
            }
            later(slowly ? wait : 0, () -> {
                building = false;
                people.stand(store, plan.people(stage), this::later);
            });
        }, world);
        info("turns into stage %d, %d steps to go: %d layers worked out in %.0f ms", to, toGo, layers.size(), worked);
    }

    boolean building() {
        return building;
    }

    private void tell(String title, String line) {
        for (PlayerRef p : world.getPlayerRefs()) EventTitleUtil.showEventTitleToPlayer(p, Message.raw(title), Message.raw(line), false, null, 4.5f, 0.6f, 1.2f);
    }

    /** Five looks a second: who talks, who fell, who went through the gate. */
    void tick(long now) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        List<PlayerRef> here = List.copyOf(world.getPlayerRefs());
        people.tick(store, here, now, line -> info("said: %s", line));
        for (PlayerRef p : here) {
            Ref<EntityStore> ref = p.getReference();
            Walker w = walkers.get(p.getUuid());
            if (w == null || ref == null || !ref.isValid() || Battles.get(p.getUuid()) != null) continue;
            TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
            if (tc == null) continue;
            Vector3d at = tc.getPosition();
            if (at.y < HomeBlocks.GROUND - DEEP) {
                info("%s fell at %.0f %.0f and stands at the gate again", p.getUsername(), at.x, at.z);
                store.putComponent(ref, Teleport.getComponentType(), Teleport.createForPlayer(arrival()));
                if (now - w.told > 6000) EventTitleUtil.showEventTitleToPlayer(p, Message.raw("The road puts you back at its gate"), null, false, null, 2.5f, 0.4f, 0.8f);
                w.told = now;
                w.out = false;
                continue;
            }
            HomePlan.Spot g = plan.spot("gate");                   // its middle; beyond it lies the road
            boolean out = at.z < g.z() - 1.5 && Math.abs(at.x - g.x()) < 9;
            if (out && !w.out) {
                w.out = true;
                HomeGate.through(this, store, ref, p);
            } else if (!out && at.z > g.z() + 1) {
                w.out = false;
            }
        }
    }

    /** The hour of the day, at once, for everybody here. */
    void hour(double h) {
        WorldTimeResource time = world.getEntityStore().getStore().getResource(WorldTimeResource.getResourceType());
        time.setDayTime(h / WorldTimeResource.HOURS_PER_DAY, world, world.getEntityStore().getStore());
    }

    void remove() {
        if (world.isAlive()) InstancesPlugin.safeRemoveInstance(world);
    }
}
