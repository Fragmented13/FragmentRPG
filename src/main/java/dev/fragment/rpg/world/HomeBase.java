package dev.fragment.rpg.world;

import com.hypixel.hytale.component.AddReason;
import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.asset.type.model.config.Model;
import com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset;
import com.hypixel.hytale.server.core.entity.UUIDComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ActiveAnimationComponent;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.tracker.NetworkId;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.Base;
import dev.fragment.rpg.home.BasePlan;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * What the base does for whoever walks about in it: a small gold arrow over whatever has something to do for him, the name of what he stands before, and F there, which
 * opens its page. The blocks are HomeBlocks', who works where is HomeDay's, and which level stands and what is new is {@link Base}'s.
 */
final class HomeBase {
    static final String ARROW = "Rpg_Base_Arrow";
    /** How far one reaches for a thing, blocks; how far off its middle the block he hits may lie; how far off his nose it may stand, radians. */
    private static final double REACH = 3.6, HITS = 1.9, FACES = 1.05;
    /** How near the name of a thing is read. */
    private static final double READ = 4.4;

    /** The page of a place or a station, by its key: true if it opened. */
    interface Pages {
        boolean open(Home home, PlayerRef player, String key);
    }

    /** Whoever draws the pages puts themselves here; until then a line over the thing says what it is and how far it is built. */
    static volatile Pages pages;

    /** One thing that has a page: a place at its level, or a station. */
    record Thing(String key, String name, BasePlan.Point touch, BasePlan.Point arrow, dev.fragment.rpg.home.HomePlan.Spot stand) { }

    private final Home home;
    private final Map<String, Ref<EntityStore>> arrows = new HashMap<>();

    HomeBase(Home home) {
        this.home = home;
    }

    List<Thing> things() {
        List<Thing> out = new ArrayList<>();
        BasePlan b = home.plan.base();
        for (BasePlan.Place p : b.places(home.stage())) {
            BasePlan.Level l = p.at(home.base.level(p.key()));
            out.add(new Thing(p.key(), p.name(), l.touch(), l.arrow(), l.stand()));
        }
        for (BasePlan.Station s : b.stations(home.stage())) out.add(new Thing(s.key(), s.name(), s.touch(), s.arrow(), s.stand()));
        return out;
    }

    /** What he reaches from where his feet are, looking along a yaw (NaN: all round): the nearest, or null. */
    Thing before(Vector3d at, double yaw) {
        Thing best = null;
        double least = REACH;
        for (Thing t : things()) {
            double dx = t.touch().x() - at.x, dz = t.touch().z() - at.z, d = Math.hypot(dx, dz);
            if (d >= least || Math.abs(t.touch().y() + HomeBlocks.GROUND - at.y - 1) > 2.6) continue;
            if (!Double.isNaN(yaw) && d > 0.8 && Math.abs(Band.turn(0, (float) (Realm.yaw(dx, dz) - yaw), 9)) > FACES) continue;
            least = d;
            best = t;
        }
        return best;
    }

    /** What a block he used belongs to (a cell of the plan's), or null. */
    Thing at(Vector3i block) {
        Thing best = null;
        double least = HITS;
        for (Thing t : things()) {
            double d = Math.hypot(Math.hypot(t.touch().x() - block.x - 0.5, t.touch().z() - block.z - 0.5), (t.touch().y() - block.y - 0.5) * 0.7);
            if (d < least) {
                least = d;
                best = t;
            }
        }
        return best;
    }

    private long used;

    /** F at a thing: its page. Both the key and the block say so; the second within a moment is the same press. */
    boolean opens(PlayerRef player, Thing t, long now) {
        if (now - used < 350) return true;
        used = now;
        RpgPlugin.get().info("home: %s opens %s, level %d", player.getUsername(), t.key(), home.base.level(t.key()));
        Pages p = pages;
        try {
            if (p != null && p.open(home, player, t.key())) return true;
        } catch (RuntimeException e) {
            Quiet.once("the page of " + t.key(), e);
        }
        if (t.key().equals("yard")) {                                 // whatever else her page will offer: a blow at the dummy
            String why = HomePractice.start(home, player, List.of());
            if (why == null) return true;
        }
        home.owns(Base.PLACES.contains(t.key()) ? t.name() + ", level " + home.base.level(t.key()) : t.name(), new Vector3d(t.arrow().x(), t.arrow().y() + HomeBlocks.GROUND - 0.6, t.arrow().z()));
        return true;
    }

    /** Five times a second: an arrow over whatever has news, over the heads of whoever has a point to place too. */
    void tick(Store<EntityStore> store, boolean shown) {
        Map<String, Vector3d> want = new HashMap<>();
        if (shown) {
            for (Thing t : things()) if (home.base.news(t.key())) want.put(t.key(), new Vector3d(t.arrow().x(), t.arrow().y() + HomeBlocks.GROUND, t.arrow().z()));
            for (HomePeople.Body b : home.people.all()) {
                String cls = Home.classOf(b.is.who());
                if (cls != null && b.here() && home.base.news(cls) && home.leads(b.is.who())) want.put(b.is.who(), new Vector3d(b.at).add(0, b.still() ? 1.9 : 2.45, 0));
            }
        }
        for (String k : List.copyOf(arrows.keySet())) if (!want.containsKey(k)) take(store, arrows.remove(k));
        want.forEach((k, at) -> {
            Ref<EntityStore> r = arrows.get(k);
            if (r == null || !r.isValid()) {
                r = stand(store, ARROW, "Loop", at, 0, 1);
                if (r != null) arrows.put(k, r);
                return;
            }
            TransformComponent tc = store.getComponent(r, TransformComponent.getComponentType());
            if (tc != null && tc.getPosition().distance(at) > 0.05) tc.setPosition(new Vector3d(at));
        });
    }

    int arrows() {
        return arrows.size();
    }

    void clear(Store<EntityStore> store) {
        for (Ref<EntityStore> r : arrows.values()) take(store, r);
        arrows.clear();
    }

    /** The name of what he stands before, and where it hangs: over the thing, over the arrow if one is there. */
    Thing named(Vector3d at) {
        Thing t = before(at, Double.NaN);
        return t != null && Math.hypot(t.stand().x() - at.x, t.stand().z() - at.z) < READ ? t : null;
    }

    Vector3d over(Thing t) {
        return new Vector3d(t.arrow().x(), t.arrow().y() + HomeBlocks.GROUND + (arrows.containsKey(t.key()) ? 0.75 : -0.45), t.arrow().z());
    }

    // ------------------------------------------------------------------------------------------ things of ours that stand for as long as home does

    /** A body of ours with a clip on it, never saved, gone only with the world or when it is taken; null if the pack has none of that name. */
    static Ref<EntityStore> stand(Store<EntityStore> store, String model, String clip, Vector3d at, double yaw, double scale) {
        try {
            ModelAsset asset = ModelAsset.getAssetMap().getAsset(model);
            if (asset == null) {
                Quiet.note("home: no model named " + model);
                return null;
            }
            if (!Realm.lives(store, at)) return null;
            Holder<EntityStore> h = EntityStore.REGISTRY.newHolder();
            h.addComponent(TransformComponent.getComponentType(), new TransformComponent(new Vector3d(at), new Rotation3f(0f, (float) yaw, 0f)));
            h.addComponent(NetworkId.getComponentType(), new NetworkId(store.getExternalData().takeNextNetworkId()));
            h.addComponent(ModelComponent.getComponentType(), new ModelComponent(Math.abs(scale - 1) < 0.005 ? Model.createUnitScaleModel(asset) : Model.createScaledModel(asset, (float) scale)));
            if (clip != null) {
                ActiveAnimationComponent playing = new ActiveAnimationComponent();
                playing.setPlayingAnimation(AnimationSlot.Status, clip);
                h.addComponent(ActiveAnimationComponent.getComponentType(), playing);
            }
            h.ensureComponent(UUIDComponent.getComponentType());
            h.ensureComponent(Intangible.getComponentType());
            h.ensureComponent(EntityStore.REGISTRY.getNonSerializedComponentType());
            return store.addEntity(h, AddReason.SPAWN);
        } catch (RuntimeException e) {
            Quiet.once("standing " + model + " at home", e);
            return null;
        }
    }

    static void take(Store<EntityStore> store, Ref<EntityStore> r) {
        if (r == null || !r.isValid()) return;
        try {
            store.removeEntity(r, RemoveReason.REMOVE);
        } catch (RuntimeException e) {
            Quiet.once("taking something of home's away", e);
        }
    }
}
