package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.HomeScene;
import org.joml.Vector3d;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.UUID;

/**
 * Plays one silent scene as he comes home: whoever is in it stands ready when he comes in, it begins as he takes his first step (or a moment later by itself), and when it is
 * over they go back to their day. Nobody says anything and nothing waits for him. Which ones he has seen is kept beside his book ({@code home/<uuid>.scenes.txt}).
 */
final class HomeScenes {
    /** A step this far from where he came in begins it, blocks; without one it begins by itself after so long, ms. */
    private static final double STEP = 0.7;
    private static final long WAITS = 3500;
    /** Faster than this they run, blocks a second. */
    private static final double RUNS = 3.4;
    /** Clips that leave the legs alone: one walks with them. */
    private static final Set<String> TOPS = Set.of("", "Rpg_Base:Bears", "Rpg_Base:Haul", "Rpg_Base:Tray");
    private static volatile List<HomeScene> all;

    private final Home home;
    final HomeScene scene;
    private final Map<String, String> plays = new HashMap<>();
    private final Map<String, Integer> gaits = new HashMap<>();
    private final Map<HomeScene.Piece, Ref<EntityStore>> pieces = new HashMap<>();
    private final List<HomeScene.Sound> heard = new ArrayList<>();
    private long since, begins;
    private Vector3d came;

    private HomeScenes(Home home, HomeScene scene) {
        this.home = home;
        this.scene = scene;
    }

    static List<HomeScene> scenes() {
        List<HomeScene> a = all;
        if (a == null) all = a = HomeScene.load();
        return a;
    }

    // ------------------------------------------------------------------------------------------ which one

    private static Path file(UUID id) {
        return Homes.dir.resolve("home").resolve(id + ".scenes.txt");
    }

    /** The keys of those he has seen, the last last. */
    static List<String> seen(UUID id) {
        if (Homes.dir == null || !Files.exists(file(id))) return List.of();
        try {
            return Files.readAllLines(file(id), StandardCharsets.UTF_8).stream().filter(s -> !s.isBlank()).toList();
        } catch (Exception e) {
            Quiet.once("reading which scenes were seen", e);
            return List.of();
        }
    }

    private static void saw(UUID id, HomeScene s, List<HomeScene> could) {
        if (Homes.dir == null) return;
        List<String> now = new ArrayList<>(seen(id));
        if (now.contains(s.key())) now.removeAll(could.stream().map(HomeScene::key).toList());     // he has been through them all: they begin anew, and this one is the first
        now.add(s.key());
        try {
            Files.createDirectories(file(id).getParent());
            Files.write(file(id), now, StandardCharsets.UTF_8);
        } catch (Exception e) {
            Quiet.once("keeping which scenes were seen", e);
        }
    }

    /** Sets one up for him who comes home after something ("won", "lost", "any", "first"), or null: nobody is home who could. key: a certain one (a tester's word), or null. */
    static HomeScenes ready(Home home, String after, String key) {
        List<HomeScene> could = scenes().stream().filter(s -> s.fits(after, home.stage())).toList();
        HomeScene s = key == null ? HomeScene.next(scenes(), after, home.stage(), seen(home.owner), new Random()) : scenes().stream().filter(x -> x.key().equals(key)).findFirst().orElse(null);
        if (s == null) return null;
        for (String who : s.cast().keySet()) {
            HomePeople.Body b = home.people.of(who);
            if (b == null) return null;
        }
        HomeScenes p = new HomeScenes(home, s);
        p.since = System.currentTimeMillis();
        if (key == null) saw(home.owner, s, could);
        p.place(0, new Vector3d(0.5, 0, -20));
        RpgPlugin.get().info("home: the scene \"%s\" is ready (%s)", s.key(), String.join(", ", s.cast().keySet()));
        return p;
    }

    // ------------------------------------------------------------------------------------------ playing it

    /** Every tick; him: where he is, or null while he is not here yet. False when it is over. */
    boolean tick(long now, Vector3d him) {
        if (begins == 0) {
            if (him == null) {
                since = now;
                return true;
            }
            if (came == null) came = new Vector3d(him);
            place(0, him);
            if (him.distance(came) < STEP && now - since < WAITS) return true;
            begins = now;
            RpgPlugin.get().info("home: the scene \"%s\" plays", scene.key());
        }
        int t = (int) (now - begins);
        if (t >= scene.ms()) {
            ends();
            return false;
        }
        place(t, him == null ? came : him);
        things(t, him == null ? came : him);
        return true;
    }

    /** Everybody where they are at a moment. */
    private void place(int t, Vector3d him) {
        Store<EntityStore> store = home.world.getEntityStore().getStore();
        for (String who : scene.cast().keySet()) {
            HomePeople.Body b = home.people.of(who);
            if (b == null) continue;
            HomeScene.At a = scene.at(who, t, him.x, him.z);
            b.at.set(a.x(), 1 + HomeBlocks.GROUND + a.up(), a.z());
            b.yaw = Band.turn(b.yaw, Realm.yaw(a.lookX() - a.x(), a.lookZ() - a.z()), t == 0 ? 9 : 0.35f);
            TransformComponent tc = store.getComponent(b.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(new Vector3d(b.at));
            Battle.turn(store, b.ref, b.yaw);
            int gait = a.speed() > 0 && TOPS.contains(a.clip()) ? a.speed() > RUNS ? 2 : 1 : 0;
            if (gaits.getOrDefault(who, -1) != gait) {
                gaits.put(who, gait);
                Band.gait(store, b.ref, gait);
            }
            String is = a.clip() + "@" + a.since() + "/" + a.holds();
            if (is.equals(plays.put(who, is))) continue;
            HomePeople.holds(store, b.ref, a.holds());
            if (a.clip().isEmpty()) ClipCue.release(store, b.ref);
            else home.people.plays(store, b, a.clip());
        }
    }

    private void things(int t, Vector3d him) {
        Store<EntityStore> store = home.world.getEntityStore().getStore();
        for (HomeScene.Piece p : scene.pieces()) {
            boolean there = t >= p.t() && t < p.t() + p.ms();
            Ref<EntityStore> r = pieces.get(p);
            if (!there) {
                if (r != null) HomeBase.take(store, pieces.remove(p));
                continue;
            }
            double x = p.x(), z = p.z(), y = p.up(), yaw = Math.PI;
            if (p.on() != null) {
                HomeScene.At on = scene.at(p.on(), t, him.x, him.z);
                x = on.x();
                z = on.z();
                y += on.up();
                yaw = Realm.yaw(on.lookX() - x, on.lookZ() - z);
            }
            Vector3d at = new Vector3d(x, 1 + HomeBlocks.GROUND + y, z);
            if (r == null) {
                r = HomeBase.stand(store, p.model(), p.clip(), at, yaw, 1);
                if (r != null) pieces.put(p, r);
                continue;
            }
            if (p.on() == null || !r.isValid()) continue;
            TransformComponent tc = store.getComponent(r, TransformComponent.getComponentType());
            if (tc != null) {
                tc.setPosition(at);
                tc.setRotation(new Rotation3f(0f, (float) yaw, 0f));
            }
        }
        for (HomeScene.Sound s : scene.sounds()) if (t >= s.t() && !heard.contains(s)) {
            heard.add(s);
            home.hears((ears, ref) -> ears.at(store, ref, s.sound(), new Vector3d(s.x(), 2 + HomeBlocks.GROUND, s.z()), 0.8));
        }
    }

    /** It is over, or he has gone: what flew is gone, and everybody goes on with their day from where they stand. */
    void ends() {
        Store<EntityStore> store = home.world.getEntityStore().getStore();
        for (Ref<EntityStore> r : pieces.values()) HomeBase.take(store, r);
        pieces.clear();
        for (String who : scene.cast().keySet()) {
            HomePeople.Body b = home.people.of(who);
            if (b == null) continue;
            b.at.y = 1 + HomeBlocks.GROUND;
            TransformComponent tc = store.getComponent(b.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(new Vector3d(b.at));
            Band.gait(store, b.ref, 0);
            ClipCue.release(store, b.ref);
            HomePeople.holds(store, b.ref, "own");
        }
        home.people.free(scene.cast().keySet());
        home.go(store);
        RpgPlugin.get().info("home: the scene \"%s\" is over", scene.key());
    }

    /** Whoever is in it. */
    Set<String> cast() {
        return scene.cast().keySet();
    }

    boolean began() {
        return begins != 0;
    }
}
