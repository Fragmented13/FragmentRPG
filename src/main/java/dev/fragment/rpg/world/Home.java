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
import com.hypixel.hytale.protocol.InteractionType;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import dev.fragment.rpg.home.Base;
import dev.fragment.rpg.home.BasePlan;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomeDay;
import dev.fragment.rpg.home.HomePlan;
import dev.fragment.rpg.stage.Story;
import org.joml.Vector3d;
import org.joml.Vector3i;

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
    /** Something that moors is put up in so many layers at the most, in so many ms, lowest first. */
    static final int LAYERS = 50;
    static final long MOORS_MS = 8000;
    /** So long an empty home stays, s; and so long it is kept for somebody who is on the way to it, ms. */
    static final double EMPTY_S = Double.parseDouble(System.getProperty("fragment.rpg.homeempty", "180"));
    private static final long KEPT_MS = 120_000;

    final UUID owner;
    final World world;
    final HomePlan plan;
    final HomeBook book;
    final HomePeople people;
    /** Which level each place stands at, what is new and what was found: the book's, and over it what a tester has set by hand. */
    final Base.Shown base;
    /** Who does what, and when they turn to something else; what has a page. */
    final HomeDay day;
    final HomeBase things;
    /** The stage and the steps still to go that stand now, and the runs that lie on its path. */
    private int stage, left;
    private List<HomeBook.Walked> path = List.of();
    private Map<Long, HomeBlocks.Put> stands = new HashMap<>();
    private boolean building;
    /** How long what was put up last took, ms. */
    private long lasts;
    private double hour;
    /** Who is here. */
    private final Map<UUID, Walker> walkers = new ConcurrentHashMap<>();
    /** The words that hang now, by what they hang over. */
    private final Map<String, Ref<EntityStore>> words = new HashMap<>();
    private long next, ticked;
    final AtomicBoolean busy = new AtomicBoolean();

    /** One who is here: whether they are out on the road, when they were last told something, and what they hear. */
    private static final class Walker {
        final SoundWalk ears;
        boolean out;
        long told;

        Walker(SoundWalk ears) {
            this.ears = ears;
        }
    }

    private Home(UUID owner, World world, HomePlan plan, HomeBook book, Look look) {
        this.owner = owner;
        this.world = world;
        this.plan = plan;
        this.book = book;
        people = new HomePeople(look, plan);
        base = new Base.Shown((Object) book instanceof Base b ? b : null);
        day = new HomeDay(plan, owner.getLeastSignificantBits() ^ 31L * book.runs().size());
        things = new HomeBase(this);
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

    /** How many runs' stones lie on the path. */
    int laid() {
        return Math.min(path.size(), plan.path().size());
    }

    double hour() {
        return hour;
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
            InstanceWorldConfig.ensureAndGet(c).setRemovalConditions(new WorldEmptyCondition(3600));     // (Homes.sweep takes it away long before that, and never while somebody is on the way)
        }).thenCompose(w -> {
            Home h = new Home(owner, w, plan, book, look);
            int first = at > 0 ? at : plan.reached(book.steps(book.seen()));
            h.stage = first;
            h.left = at > 0 ? 1 : plan.left(book.steps(book.seen()));
            h.path = List.copyOf(book.runs().subList(0, book.seen()));
            h.hour = hour;
            return CompletableFuture.supplyAsync(() -> HomeBlocks.cells(plan, h.stage, h.left, h.path, h.base), w).thenCompose(cells -> h.load(cells).thenApplyAsync(v -> {
                double loaded = ms(t);
                long u = System.nanoTime();
                HomeBlocks.put(w, HomeBlocks.whole(cells));
                h.stands = cells;
                w.getWorldConfig().setSpawnProvider(new GlobalSpawnProvider(h.arrival()));
                info("stage %d is up after %.0f ms as %s: its world %.0f ms, %d cells put down in %.0f ms", h.stage, ms(t), w.getName(), loaded, cells.size(), ms(u));
                h.wakes(false);
                return h.residents();
            }, w)).thenCompose(all -> h.live(all).thenApplyAsync(v -> {
                h.stand(w.getEntityStore().getStore());
                info("%d of %d people are home", h.people.all().size(), all.size());
                return h;
            }, w));
        });
    }

    /** The ground round everybody who is at home lives, though no player is near: a body stood where it does not is not taken by the world (Realm.live). */
    private CompletableFuture<Void> live(List<HomePlan.Person> all) {
        Map<Long, int[]> columns = new HashMap<>();
        for (HomePlan.Person p : all) for (int dx = -14; dx <= 14; dx += 14) for (int dz = -14; dz <= 14; dz += 14) {
            int cx = (int) Math.floor(p.x() + dx) >> 5, cz = (int) Math.floor(p.z() + dz) >> 5;
            columns.put(ChunkUtil.indexChunk(cx, cz), new int[]{cx, cz});
        }
        List<CompletableFuture<?>> asked = new ArrayList<>();
        for (int[] c : columns.values()) {
            asked.add(world.getChunkStore().getChunkReferenceAsync(ChunkUtil.indexChunk(c[0], c[1]), GetChunkFlags.SET_TICKING));
            for (int y = 2; y <= 4; y++) asked.add(world.getChunkStore().getChunkSectionReferenceAsync(c[0], y, c[1], GetChunkFlags.SET_TICKING));
        }
        return CompletableFuture.allOf(asked.toArray(new CompletableFuture[0]));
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

    /** The four who walked last, or nobody yet: they sit at the fire before the run's stone is laid. */
    List<String> walked() {
        List<String> now = Homecoming.with(owner);                     // (between two lands of a journey: those who walk it)
        return now.isEmpty() ? book.band() : now;
    }

    /** Whose things stand on the shelf. */
    private List<String> brought() {
        List<String> out = new ArrayList<>();
        for (HomeBook.Walked w : path) if (!w.brought().isEmpty()) out.add(w.brought());
        return out;
    }

    /** Whose thing stands there and has not been talked about, or null. */
    private String waits() {
        String who = book.waits();
        return who != null && brought().contains(who) ? who : null;
    }

    List<HomePlan.Person> residents() {
        return day.people();
    }

    /** Everybody's day begins anew at what stands now. keep: whoever is at something that is still there goes on with it. */
    private void wakes(boolean keep) {
        day.begin(stage, base, sits(), brought(), waits(), keep, System.currentTimeMillis());
    }

    /** The class somebody walks as ("Tank"), or null for whoever is of the house alone. */
    static String classOf(String who) {
        Heroes.Person p = RpgPlugin.get().look().heroes.named(who);
        return p == null || !Journeys.BAND.contains(p.cls()) && !p.cls().equals(Journeys.PLAYS) ? null : p.cls();
    }

    /** Whether somebody is the one of their class who walks with him now: whoever sits at the fire as he comes in. */
    boolean leads(String who) {
        return sits().contains(who);
    }

    /** The seat somebody has in a band beside the player (their class), or null: the player is its mage, and it has no ranger yet. */
    private static String seat(String who) {
        Heroes.Person p = RpgPlugin.get().look().heroes.named(who);
        return p == null || !Journeys.BAND.contains(p.cls()) || p.cls().equals(Journeys.PLAYS) ? null : p.cls();
    }

    /** Who sits at the fire: whoever walked with the player last (the fourth blanket is the player's own), and whoever was asked along in the seat of theirs. */
    List<String> sits() {
        List<String> out = new ArrayList<>(walked().isEmpty() ? plan.band() : walked());
        for (String who : book.asked()) {
            String seat = seat(who);
            if (seat != null && !out.contains(who)) for (int i = 0; i < out.size(); i++) if (seat.equals(seat(out.get(i)))) out.set(i, who);
        }
        return out;
    }

    /** Everybody to their places, on foot if they are here already. */
    private void stand(Store<EntityStore> store) {
        wakes(true);
        go(store);
    }

    /** ... to where the day has them now. */
    void go(Store<EntityStore> store) {
        HomePlan.Spot g = plan.spot("gate");
        people.stand(store, residents(), this::later, (a, b) -> HomeCheck.way(this, new Cells(world), a, b), new Vector3d(g.x(), g.y() + HomeBlocks.GROUND, g.z() - 6));
    }

    /** F before somebody: they come along on the next journey, or not after all; whoever has no seat in the band says why. Only whose home it is asks. */
    void use(PlayerRef player) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        Ref<EntityStore> ref = player.getReference();
        TransformComponent tc = ref == null || !ref.isValid() || ref.getStore() != store ? null : store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null || !player.getUuid().equals(owner) || building || System.currentTimeMillis() < talking) return;
        HeadRotation head = store.getComponent(ref, HeadRotation.getComponentType());
        Vector3d him = new Vector3d(tc.getPosition());
        float looks = head == null ? tc.getRotation().yaw() : head.getRotation().yaw();
        HomePeople.Body b = people.before(him, looks);
        HomeBase.Thing t = things.before(him, looks);
        if (t != null && (b == null || Math.hypot(t.touch().x() - him.x, t.touch().z() - him.z) < b.at.distance(him) + 0.4)) {       // the keeper stands behind what one touches
            things.opens(player, t, System.currentTimeMillis());
            return;
        }
        if (b == null) return;
        String who = b.is.who(), seat = seat(who);
        boolean comes = seat != null && !book.asked().contains(who);
        String says = HomePeople.line(b.is, comes ? "asked" : "stays");
        if (says == null && seat == null) says = people.says(b);          // no seat to be asked for: he has walked up to them all the same, and they have a word
        if (says != null) {
            Speech.of(player).say(b.is.plate(), says, 0);
            people.speaks(store, b);
        }
        info("%s asks %s along: %s", player.getUsername(), who, seat == null ? "no seat" : comes ? "yes" : "not after all");
        if (seat == null) return;
        List<String> same = new ArrayList<>();
        for (String o : book.asked()) if (seat.equals(seat(o))) same.add(o);
        book.ask(who, comes, same);
        Homes.keep(owner, book);
        later(900, () -> stand(store));                               // they say it first
    }

    /** The keeper's name, as his plate says it: his own once it has come home. */
    private String keeper() {
        return brought().contains(HomePlan.KEEPER) ? Story.defaults().found : HomePlan.KEEPER;
    }

    private long keptUntil, emptySince;
    private boolean closed;

    /** Somebody is on the way here: it stays. False if it is being taken away already; then another has to be put up. */
    synchronized boolean expect() {
        if (closed || !world.isAlive()) return false;
        keptUntil = System.currentTimeMillis() + KEPT_MS;
        return true;
    }

    /** Whether it can go: nobody has been here for so long, and nobody is on the way. Once true, nobody comes here any more. */
    synchronized boolean spent(long now) {
        if (closed || !world.isAlive()) return true;
        if (now < keptUntil || world.getPlayerCount() > 0) {
            emptySince = 0;
            return false;
        }
        if (emptySince == 0) emptySince = now;
        closed = now - emptySince >= EMPTY_S * 1000;
        return closed;
    }

    void later(long ms, Runnable what) {
        Compat.after(world, () -> {
            if (world.isAlive()) what.run();
        }, ms);
    }

    private static Transform look(HomePlan.Spot s) {
        return new Transform(s.x(), s.y() + HomeBlocks.GROUND, s.z(), 0f, Realm.yaw(s.lookX() - s.x(), s.lookZ() - s.z()), 0f);
    }

    /** Where one comes in: off the road, through the gate, with everything in front; and with an eye on what is about to moor, if something is. */
    Transform arrival() {
        int n = plan.reached(book.steps());
        HomePlan.Spot s = n > stage ? plan.maybe("arrive:" + n) : null;
        return look(s == null ? plan.spot("arrive") : s);
    }

    /** Takes a player in. They come back, when they leave, to where they stand now. */
    CompletableFuture<Void> enter(PlayerRef player) {
        CompletableFuture<Void> there = new CompletableFuture<>();
        if (!expect()) return CompletableFuture.failedFuture(new IllegalStateException("this home is being taken away"));
        Ref<EntityStore> ref = player.getReference();
        if (ref == null || !ref.isValid()) return CompletableFuture.failedFuture(new IllegalStateException("the player is gone"));
        World from = ref.getStore().getExternalData().getWorld();
        from.execute(() -> {
            try {
                if (!ref.isValid()) throw new IllegalStateException("the player is gone");
                Store<EntityStore> store = ref.getStore();
                TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
                HeadRotation head = store.getComponent(ref, HeadRotation.getComponentType());
                // out of a land of ours: they go back, when they leave, to where this home was asked for from, not into the land
                Transform here = Realm.of(from) != null || Homes.of(from) != null ? null : new Transform(new Vector3d(tc.getPosition()), new Rotation3f(head == null ? tc.getRotation() : head.getRotation()));
                if (player.getUuid().equals(owner)) world.execute(() -> sets(Homecoming.after(owner, !book.runs().isEmpty()), null));      // whoever is in it stands ready before he sees the place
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
        synchronized (this) {
            keptUntil = 0;
        }
        walkers.put(player.getUuid(), new Walker(new SoundWalk(player, RpgPlugin.get().look())));
        boolean his = player.getUuid().equals(owner), news = his && book.seen() < book.runs().size();
        later(1200, () -> {
            if (!ref.isValid()) return;
            player.sendMessage(Message.raw("Out through the gate begins a journey. /rpg home back goes to your own world.").color("#9fe39a"));
            EventTitleUtil.showEventTitleToPlayer(player, Message.raw("The Near End"), Message.raw(his ? plan.stage(stage).line() : "Somebody else's home. Look all you like."), true, null, 4.5f, 1.2f, 1.2f);
        });
        info("%s is home: stage %d, %d of %d runs on the path", player.getUsername(), stage, path.size(), book.runs().size());
        if (news) {
            people.news(book.runs().getLast().won() ? "won" : "lost");
            later(6000, () -> settlesLater(12));
        } else if (his && book.runs().isEmpty()) {
            people.news("first");
        }
    }

    /** Whether a player's game is ready here. */
    boolean has(UUID player) {
        return walkers.containsKey(player);
    }

    /** Sends a player back to where they came from. */
    CompletableFuture<Void> leave(PlayerRef player) {
        CompletableFuture<Void> gone = new CompletableFuture<>();
        world.execute(() -> {
            try {
                Ref<EntityStore> ref = player.getReference();
                if (ref == null || !ref.isValid() || Homes.of(ref.getStore().getExternalData().getWorld()) != this) throw new IllegalStateException("not at home");
                gone(ref.getStore(), player);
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

    /** What was his here goes with him. */
    private void gone(Store<EntityStore> store, PlayerRef player) {
        walkers.remove(player.getUuid());
        Speech s = Speech.get(player.getUuid());
        if (s != null) s.close(store);
    }

    /** ... once the scene is over that he sees as he comes in; tries: how many seconds it waits for that at the most. */
    private void settlesLater(int tries) {
        if (scene != null && tries > 0) later(1000, () -> settlesLater(tries - 1));
        else settle(true);
    }

    /** Brings the place up to its record, in front of whoever is here. */
    void settle(boolean slowly) {
        if (building || path.size() >= book.runs().size()) return;
        List<HomeBook.Walked> fresh = book.runs().subList(path.size(), book.runs().size());
        List<String> brought = new ArrayList<>();
        for (HomeBook.Walked w : fresh) if (!w.brought().isEmpty()) brought.add(w.brought());
        int steps = book.steps(), n = plan.reached(steps);
        boolean higher = n > stage;
        become(n, plan.left(steps), book.runs(), slowly);
        book.seeAll();
        Homes.keep(owner, book);
        if (slowly) heard(higher ? "wall up" : null);
        if (higher) {
            people.news("grown");
            tell("The Near End has grown", plan.stage(n).line());
            if (!brought.isEmpty()) later(slowly ? MOORS_MS + 1000 : 5000, () -> came(brought.getLast()));
        } else if (!brought.isEmpty()) {
            came(brought.getLast());
        } else if (left > 0) {
            tell(fresh.isEmpty() || !fresh.getLast().won() ? "A stone for this run" : "A white stone for this run", next());
        }
    }

    private void came(String who) {
        tell("Something has come home", who.equals(HomePlan.KEEPER) ? "It is Tally's name. He is at the shelf with it." : "It is " + who + "'s. " + who + " is at the shelf with it.");
    }

    /** So far somebody's work is heard, blocks. */
    private static final double HEARD = 30;
    /** How near one comes to the two at the shelf until they go on talking, and whoever is in earshot reads it. */
    private static final double TALKS = 6, EARSHOT = 14;
    private long talking;
    /** The two at the shelf have had their scene: they go back to their places when it is over. */
    private boolean back;

    /** Whose thing has just come home stands at the shelf with the keeper, and they have a scene there, once (the story's own: design/story/scenes.txt, found_<name>). */
    private void scene(List<PlayerRef> here, Store<EntityStore> store, long now) {
        String who = waits();
        HomePlan.Spot s = plan.maybe("shelf:owner");
        if (who == null || s == null || building || now < talking) return;
        Vector3d there = new Vector3d(s.x(), s.y() + HomeBlocks.GROUND, s.z());
        List<PlayerRef> near = new ArrayList<>();
        boolean comes = false;
        for (PlayerRef p : here) {
            Ref<EntityStore> ref = p.getReference();
            TransformComponent tc = ref == null || !ref.isValid() || ref.getStore() != store || !walkers.containsKey(p.getUuid()) ? null : store.getComponent(ref, TransformComponent.getComponentType());
            if (tc == null) continue;
            double d = tc.getPosition().distance(there);
            if (d < EARSHOT) near.add(p);
            comes |= d < TALKS && p.getUuid().equals(owner);
        }
        HomePeople.Body one = people.of(who), two = people.of(HomePlan.KEEPER);
        if (!comes || one != null && one.walks() || two != null && two.walks()) return;       // they are still on their way there
        Story.Talk t = null;
        for (Story.Talk x : Story.defaults().talks()) if (x.id().equals("found_" + who.toLowerCase(java.util.Locale.ROOT))) t = x;
        book.hears(who);
        Homes.keep(owner, book);
        if (who.equals(HomePlan.KEEPER)) Voices.named(owner);
        if (t == null) return;
        long ms = 0;                        // (whoever wants nobody to talk sees the two of them stand there with it)
        for (PlayerRef p : near) if (!Voices.quiet(p.getUuid())) ms = Math.max(ms, Speech.of(p).talk(t.lines(), p.getUsername()));
        talking = now + ms + 1500;
        back = true;
        info("%s and what is theirs again: %d lines, %.1f s", who, t.lines().size(), ms / 1000.0);
    }

    /** What is heard of it: a stone set down, a thing put on the shelf, or something large that comes in and ties up. The sounds are the fight's own (look.json, sounds). */
    private void heard(String form) {
        for (Walker w : walkers.values()) {
            if (form == null) {
                w.ears.role("stations", "sharpen");
                continue;
            }
            for (long ms : new long[]{0, 2600, 5200}) later(ms, () -> w.ears.role("forms", form));
            later(MOORS_MS + 200, () -> w.ears.role("level"));
        }
    }

    /** What is to come, in plain words. */
    private String next() {
        if (left <= 0) return "Everything that was out there has come in.";
        return left == 1 ? "One more run, and what drifts out there is here." : "What drifts out there needs " + left + " more steps: a lost run is one, a won run is two.";
    }

    /** Turns what stands into another state: whole at once, or layer by layer from below. */
    void become(int to, int toGo, List<HomeBook.Walked> runs, boolean slowly) {
        if (building) return;
        long t = System.nanoTime();
        Map<Long, HomeBlocks.Put> next = HomeBlocks.cells(plan, to, toGo, runs, base);
        List<BlockSelection> layers = HomeBlocks.change(stands, next, slowly ? LAYERS : 1);
        lasts = slowly ? layers.size() * Math.min(400, MOORS_MS / Math.max(1, layers.size())) : 0;
        double worked = ms(t);
        Store<EntityStore> store = world.getEntityStore().getStore();
        stage = to;
        left = toGo;
        path = List.copyOf(runs);
        stands = next;
        building = true;
        load(next).thenRunAsync(() -> {
            long wait = 0, each = Math.min(400, MOORS_MS / Math.max(1, layers.size()));
            for (BlockSelection s : layers) {
                if (wait == 0) HomeBlocks.put(world, s);
                else later(wait, () -> HomeBlocks.put(world, s));
                wait += each;
            }
            later(slowly ? wait : 0, () -> {
                wakes(true);
                live(residents()).thenRunAsync(() -> {
                    go(store);
                    unhang(store);
                    building = false;
                }, world);
            });
        }, world);
        info("turns into stage %d, %d steps to go: %d layers worked out in %.0f ms", to, toGo, layers.size(), worked);
    }

    boolean building() {
        return building;
    }

    /** How long what went up last took to stand, ms. */
    long lasts() {
        return lasts;
    }

    /** The base at other levels than before, in front of whoever is here: from below, with its dust and its blows, whoever stands in the way gone first; then its keeper walks over. */
    void raise(Map<String, Integer> levels, boolean slowly) {
        if (building || levels.isEmpty()) return;
        HomeBuild build = new HomeBuild(this, levels);
        build.aside();
        become(stage, left, path, slowly);
        if (slowly) build.shows(lasts);
    }

    /** The scene he sees on his way to the fire: ready, or playing, or null. */
    private HomeScenes scene;

    /** Sets a scene up for whoever comes home: after what ("won", "lost", "any", "first"); key: a certain one, or null. False if there is none. */
    boolean sets(String after, String key) {
        if (scene != null) scene.ends();
        scene = null;
        HomeScenes s = building ? null : HomeScenes.ready(this, after, key);
        if (s == null) return false;
        people.act(world.getEntityStore().getStore(), s.cast());
        scene = s;
        return true;
    }

    /** Whether a scene stands ready or plays. */
    boolean acting() {
        return scene != null;
    }

    /** The next of them turns to something else, whatever the hour (a tester's word). */
    void turns() {
        day.due();
        String who = day.turn(System.currentTimeMillis(), people.met());
        if (who == null) return;
        info("%s goes to %s", who, day.of(who).does());
        go(world.getEntityStore().getStore());
    }

    /** Some of the band fight in the ring: their places are empty until they are back. */
    void lends(List<String> who) {
        people.lend(world.getEntityStore().getStore(), who);
    }

    /** They come back from the ring on their own feet. */
    void back(Vector3d from) {
        people.back(from);
        go(world.getEntityStore().getStore());
    }

    /** What one hears of it, for everybody here. */
    void hears(java.util.function.BiConsumer<SoundWalk, Ref<EntityStore>> what) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        for (PlayerRef p : world.getPlayerRefs()) {
            Walker w = walkers.get(p.getUuid());
            Ref<EntityStore> ref = p.getReference();
            if (w != null && ref != null && ref.isValid() && ref.getStore() == store) what.accept(w.ears, ref);
        }
    }

    private void tell(String title, String line) {
        for (PlayerRef p : world.getPlayerRefs()) EventTitleUtil.showEventTitleToPlayer(p, Message.raw(title), Message.raw(line), false, null, 4.5f, 0.6f, 1.2f);
    }

    /** Every tick: what is said; five times a second who is near whom, who fell, who went out through the gate, and which words hang. */
    void tick(long now) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        people.walk(store, world, Math.min(0.1, (now - ticked) / 1000.0));
        people.work(now, (sound, at) -> hears((ears, ref) -> {
            TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
            if (tc != null && tc.getPosition().distance(at) < HEARD) ears.at(store, ref, sound, at, 0.8);
        }));
        ticked = now;
        List<PlayerRef> here = List.copyOf(world.getPlayerRefs());
        for (PlayerRef p : here) {
            Speech s = Speech.get(p.getUuid());
            if (s != null && walkers.containsKey(p.getUuid()) && Battles.get(p.getUuid()) == null) s.tick(store, now, true);
        }
        if (scene != null) {
            Vector3d him = null;
            for (PlayerRef p : here) if (p.getUuid().equals(owner) && walkers.containsKey(owner)) {
                Ref<EntityStore> ref = p.getReference();
                TransformComponent tc = ref == null || !ref.isValid() || ref.getStore() != store ? null : store.getComponent(ref, TransformComponent.getComponentType());
                if (tc != null) him = new Vector3d(tc.getPosition());
            }
            if (!scene.tick(now, him)) scene = null;
        }
        if (now < next) return;
        next = now + 200;
        scene(here, store, now);
        if (back && now > talking && !building) {
            back = false;
            stand(store);
        }
        if (now > talking) people.tick(store, here, now, p -> !Voices.quiet(p.getUuid()), (p, said) -> {
            if (!walkers.containsKey(p.getUuid())) return;
            Speech.of(p).say(said[0], said[1], 0);
            info("%s to %s: %s", said[0], p.getUsername(), said[1]);
        });
        if (now > talking && !building && !back && scene == null && day.turn(now, people.met()) != null) go(store);
        things.tick(store, !building);
        Vector3d first = null;
        for (PlayerRef p : here) {
            Ref<EntityStore> ref = p.getReference();
            Walker w = walkers.get(p.getUuid());
            if (w == null || ref == null || !ref.isValid() || ref.getStore() != store || Battles.get(p.getUuid()) != null) continue;
            TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
            if (tc == null) continue;
            Vector3d at = tc.getPosition();
            if (first == null) first = new Vector3d(at);
            HomePlan.Spot f = plan.spot("fire");
            w.ears.tick(store, ref, at, new Vector3d(f.x(), f.y() + HomeBlocks.GROUND, f.z()), hour, now);
            if (at.y < HomeBlocks.GROUND - DEEP) {
                info("%s fell at %.0f %.0f and stands at the gate again", p.getUsername(), at.x, at.z);
                store.putComponent(ref, Teleport.getComponentType(), Teleport.createForPlayer(arrival()));
                if (now - w.told > 6000) EventTitleUtil.showEventTitleToPlayer(p, Message.raw("The road puts you back at its gate"), Message.raw("It does that. Nobody knows why."), false, null, 2.5f, 0.4f, 0.8f);
                w.told = now;
                w.out = false;
                continue;
            }
            HomePlan.Spot g = plan.spot("gate");                   // its middle; beyond it lies the road
            boolean out = at.z < g.z() - 2 && Math.abs(at.x - g.x()) < 9;
            if (out && !w.out) {
                w.out = true;
                HomeGate.through(this, store, ref, p);
            } else if (!out && at.z > g.z() + 1) {
                w.out = false;
            }
        }
        if (first == null || building) return;
        words(store, first, now);
        turn(now);
    }

    /** So long the lamp's opening stays at one column, ms: once round in about seven seconds. */
    private static final long TURNS = 900;
    private long turned;
    private int side;

    /** The lighthouse's lamp: two columns of its drum are open; the one behind shuts, the one before opens. Kept in stands, so that what grows later knows what is there. */
    private void turn(long now) {
        HomePlan.Lamp l = plan.lamp(stage);
        if (l == null || now - turned < TURNS) return;
        turned = now;
        int n = l.round().size(), lit = Cells.find(l.lit()), dark = Cells.find(l.dark());
        if (lit <= 0 || dark <= 0) return;
        BlockSelection s = new BlockSelection();
        side = (side + 1) % n;
        for (int k : new int[]{side, (side + n - 2) % n}) for (HomePlan.Cell c : l.round().get(k)) {
            int id = k == side ? lit : dark;
            s.addBlockAtWorldPos(c.x(), c.y() + HomeBlocks.GROUND, c.z(), id, 0, 0, 0);
            stands.put(HomeBlocks.at(c.x(), c.y() + HomeBlocks.GROUND, c.z()), new HomeBlocks.Put(id, 0, 0, 0, null, false));
        }
        HomeBlocks.put(world, s);
    }

    /** How near a word is read from, and how near one stands to a stone to read it. */
    private static final double READ = 7.5, ON = 0.8;

    /** What hangs in the air for whoever comes near: what the gate, the shelf and the quay are for, and whose run the stone under him is. */
    private void words(Store<EntityStore> store, Vector3d at, long now) {
        Map<String, Vector3d> want = new HashMap<>();
        Map<String, String> say = new HashMap<>();
        for (String s : new String[]{"gate", "shelf"}) {
            HomePlan.Spot o = plan.sign(s);
            if (o == null || Math.hypot(o.x() - at.x, o.z() - at.z) > READ) continue;
            want.put(s, new Vector3d(o.x(), o.y() + HomeBlocks.GROUND, o.z()));
            say.put(s, switch (s) {
                case "gate" -> FootSaves.any(owner) ? "Go on" : "Set out" + (book.asked().isEmpty() ? "" : " with " + String.join(" and ", book.asked()));
                default -> book.brought().size() + " of " + plan.shelf().size() + " lost things";
            });
        }
        HomeBase.Thing thing = now < ownedUntil ? null : things.named(at);
        if (thing != null) {
            want.put("thing", things.over(thing));
            say.put("thing", thing.name());
        }
        HomePeople.Body near = now > talking ? people.before(at, null) : null;
        if (near != null && seat(near.is.who()) != null) {
            want.put("person", new Vector3d(near.at).add(0, 2.55, 0));
            say.put("person", book.asked().contains(near.is.who()) ? "walks with you" : "F: ask along");
        }
        for (int i = 0; i < laid(); i++) {
            HomePlan.Cell c = plan.path().get(i).at();
            if (Math.abs(c.x() + 0.5 - at.x) > ON || Math.abs(c.z() + 0.5 - at.z) > ON || Math.abs(c.y() + 1 + HomeBlocks.GROUND - at.y) > 1.2) continue;
            HomeBook.Walked w = path.get(i);
            want.put("stone", new Vector3d(c.x() + 0.5, c.y() + 1.15 + HomeBlocks.GROUND, c.z() - 0.9));
            say.put("stone", "Run " + (i + 1) + (w.won() ? ", won" : ", lost") + (w.stops() > 0 ? w.won() ? "" : " at stop " + w.stops() : "") + (w.band().isEmpty() ? "" : ": " + String.join(", ", w.band())));
            break;
        }
        if (now < ownedUntil) {
            want.put("owned", ownedAt);
            say.put("owned", owned);
        }
        for (String s : List.copyOf(words.keySet())) if (!want.containsKey(s)) Label.take(store, words.remove(s));
        want.forEach((s, v) -> {
            Ref<EntityStore> l = words.get(s);
            if (l == null || !l.isValid()) {
                words.put(s, Label.hang(store, v, say.get(s)));
                return;
            }
            Label.say(store, l, say.get(s));
            TransformComponent tc = store.getComponent(l, TransformComponent.getComponentType());
            if (tc != null && tc.getPosition().distance(v) > 0.05) tc.setPosition(v);
        });
        words.values().removeIf(java.util.Objects::isNull);
    }

    /** Whose chest or bed he has just laid a hand on, and until when that hangs over it. */
    private static final long OWNED = 2600;
    private String owned;
    private Vector3d ownedAt;
    private long ownedUntil;

    /** A word over something, for a moment. */
    void owns(String what, Vector3d at) {
        owned = what;
        ownedAt = at;
        ownedUntil = System.currentTimeMillis() + OWNED;
    }

    private void unhang(Store<EntityStore> store) {
        for (Ref<EntityStore> l : words.values()) Label.take(store, l);
        words.clear();
    }

    /** What the game itself may do with a block here: anything but sitting and a door would keep something in a place that is not kept (a chest, a bench, a bed). */
    boolean leaves(Vector3i at) {
        return BlockUse.leaves(world, at, false);
    }

    /** F on something that is only looked at here: whose it is hangs over it for a moment, and the keeper has a word on it for whoever wants to hear him unasked. */
    void used(PlayerRef player, Vector3i at) {
        String name = Cells.name(new Cells(world).id(at.x, at.y, at.z));
        if (name == null || !walkers.containsKey(player.getUuid())) return;
        HomeBase.Thing thing = things.at(new Vector3i(at.x, at.y - HomeBlocks.GROUND, at.z));
        if (thing != null) {
            if (player.getUuid().equals(owner) && !building) things.opens(player, thing, System.currentTimeMillis());
            return;
        }
        List<String> all = plan.everybody();
        String whose = all.get(Math.floorMod(at.x * 31 + at.z * 17 + at.y, all.size()));
        boolean his = whose.equals(HomePlan.KEEPER);
        String what = name.contains("Chest") ? "chest" : name.contains("Bed") ? "bed" : null;
        if (what == null) return;
        if (Voices.quiet(player.getUuid())) {
            owns(whose + "'s " + what, new Vector3d(at.x + 0.5, at.y + 1.5, at.z + 0.5));
        } else if (what.equals("chest")) Speech.of(player).say(keeper(), his ? "That one's mine. There's nothing in it. I looked." : "That one's " + whose + "'s. I keep the keys.", 0);
        else Speech.of(player).say(keeper(), his ? "That's my bed. I'm never in it." : "That's " + whose + "'s bed. Ask first.", 0);
    }

    /** The hour of the day, at once, for everybody here. */
    void hour(double h) {
        hour = h;
        WorldTimeResource time = world.getEntityStore().getStore().getResource(WorldTimeResource.getResourceType());
        time.setDayTime(h / WorldTimeResource.HOURS_PER_DAY, world, world.getEntityStore().getStore());
    }

    void remove() {
        if (world.isAlive()) InstancesPlugin.safeRemoveInstance(world);
    }
}
