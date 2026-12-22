package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.HomePlan;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.BiConsumer;

/**
 * Who is home: whoever walked last sits round the fire, everybody else is on a spot of their own with something to do. They are
 * held where they stand (Frozen, as a fight holds its people). Whoever a player walks up to turns round and says one line, in the
 * caption the band speaks in everywhere (Speech), then goes back to what they were doing.
 */
final class HomePeople {
    /** How near one has to come to be spoken to, and how far away one is gone again; how long until the same person speaks again. */
    static final double NEAR = 3.2, GONE = 5.5;
    static final long QUIET = 20_000;

    /** What someone does there, one after another: the band's clips by their role (heroes.json). */
    private static final Map<String, String[]> DOES = Map.of(
            "guard", new String[]{"watch", "idle"},
            "watch", new String[]{"watch"},
            "dice", new String[]{"talk", "watch"},
            "cook", new String[]{"watch", "talk"},
            "chop", new String[]{"idle", "watch"},
            "read", new String[]{"talk", "watch"},
            "sit", new String[]{"sit"},
            "sleep", new String[]{"lie"},
            "shout", new String[]{"victory", "talk", "watch"},
            "talk", new String[]{"talk", "watch"});
    /** So long somebody goes on with one of them, ms, and up to so much longer. */
    private static final long GOES_ON = 9000, MORE = 7000;

    /** One of them, as they stand in the world. */
    static final class Body {
        final HomePlan.Person is;
        final Vector3d at;
        final float yaw;
        Ref<EntityStore> ref;
        private int line, turn;
        private final Set<String> told = new HashSet<>();
        private long spoke, next;
        private boolean turned;

        Body(HomePlan.Person is) {
            this.is = is;
            at = new Vector3d(is.x(), is.y() + HomeBlocks.GROUND, is.z());
            yaw = Realm.yaw(is.lookX() - is.x(), is.lookZ() - is.z());
        }

        boolean here() {
            return ref != null && ref.isValid();
        }

        /** One who sits or sleeps goes on with it, whoever comes by. */
        boolean still() {
            return is.does().equals("sit") || is.does().equals("sleep");
        }
    }

    private final Look look;
    private final List<Body> bodies = new ArrayList<>();
    /** What has just happened to whoever came home (won, lost, grown, first), the newest first: what somebody says of it comes before anything else, once. */
    private final List<String> news = new ArrayList<>();

    HomePeople(Look look) {
        this.look = look;
    }

    List<Body> all() {
        return List.copyOf(bodies);
    }

    void news(String what) {
        news.remove(what);
        news.addFirst(what);
        for (Body b : bodies) b.spoke = 0;
    }

    /** Brings in whoever the plan has now, and sends away whoever it has not, or has elsewhere. Later runs something on the world's thread after so many ms. */
    void stand(Store<EntityStore> store, List<HomePlan.Person> now, BiConsumer<Long, Runnable> later) {
        for (Iterator<Body> i = bodies.iterator(); i.hasNext(); ) {
            Body b = i.next();
            if (now.contains(b.is) && b.here()) continue;
            away(store, b);
            i.remove();
        }
        for (HomePlan.Person p : now) {
            if (bodies.stream().anyMatch(b -> b.is.equals(p))) continue;
            Body b = new Body(p);
            if (!bring(store, b)) continue;
            bodies.add(b);
            for (long ms : new long[]{Battle.SETTLE_MS, 1000}) later.accept(ms, () -> {          // the client plays a role's own Spawn set first (Battle.settleSoon)
                if (!b.here()) return;
                Battle.settle(store, b.ref);
                busy(store, b);
            });
        }
    }

    private boolean bring(Store<EntityStore> store, Body b) {
        Heroes.Person who = look.heroes.named(b.is.who());
        if (who == null) return false;                                // someone this build has no body for yet: their place stays empty
        try {
            b.ref = Battle.spawnAs(store, who.look().role(), null, new Vector3d(b.at), new Rotation3f(0f, b.yaw, 0f));
        } catch (RuntimeException e) {
            Quiet.once("bringing " + b.is.who() + " home", e);
        }
        if (!b.here()) {
            Quiet.note("home: " + b.is.who() + " could not be brought in");
            return false;
        }
        Battle.hold(store, b.ref);
        store.putComponent(b.ref, Intangible.getComponentType(), Intangible.INSTANCE);       // no blow finds them, as in a fight
        Battle.turn(store, b.ref, b.yaw);
        store.ensureAndGetComponent(b.ref, Nameplate.getComponentType()).setText(b.is.plate());
        return true;
    }

    private Look.Clip clip(Body b, String... names) {
        Heroes.Person who = look.heroes.named(b.is.who());
        if (who != null) for (String n : names) {
            Look.Clip c = who.look().clips().get(n);
            if (c != null) return c;
        }
        return null;
    }

    /** Back to what they do there, or on to the next of it. */
    private void busy(Store<EntityStore> store, Body b) {
        String[] does = DOES.getOrDefault(b.is.does(), new String[]{b.is.does()});
        Look.Clip c = clip(b, does[b.turn++ % does.length], does[0]);
        b.next = System.currentTimeMillis() + GOES_ON + (long) (Math.random() * MORE);
        if (c != null) ClipCue.play(store, b.ref, c);
    }

    /** What somebody says next: of what is new first, then everything else in turn. */
    private String says(Body b) {
        for (String n : news) for (HomePlan.Line l : b.is.lines()) if (l.when().equals(n) && b.told.add(n)) return l.text();
        List<String> plain = new ArrayList<>();
        for (HomePlan.Line l : b.is.lines()) if (l.when().isEmpty()) plain.add(l.text());
        return plain.isEmpty() ? null : plain.get(b.line++ % plain.size());
    }

    /** A look at who has come near whom. Heard gets each line as it is said. */
    void tick(Store<EntityStore> store, List<PlayerRef> players, long now, BiConsumer<PlayerRef, String[]> heard) {
        for (Body b : bodies) {
            if (!b.here()) continue;
            Vector3d near = null;
            PlayerRef who = null;
            double best = GONE;
            for (PlayerRef p : players) {
                Ref<EntityStore> ref = p.getReference();
                TransformComponent tc = ref == null || !ref.isValid() || ref.getStore() != store ? null : store.getComponent(ref, TransformComponent.getComponentType());
                if (tc == null) continue;
                double d = tc.getPosition().distance(b.at);
                if (d < best) {
                    best = d;
                    near = new Vector3d(tc.getPosition());
                    who = p;
                }
            }
            if (near != null && best < NEAR && !b.turned) {
                b.turned = true;
                if (!b.still()) Battle.turn(store, b.ref, Realm.yaw(near.x - b.at.x, near.z - b.at.z));
                String line = b.spoke != 0 && now - b.spoke < QUIET ? null : says(b);
                if (line == null) continue;
                b.spoke = now;
                heard.accept(who, new String[]{b.is.plate(), line});
                Look.Clip talk = b.still() ? null : clip(b, "talk");
                if (talk != null) ClipCue.play(store, b.ref, talk);
            } else if (b.turned && near == null) {
                b.turned = false;
                if (b.still()) continue;
                Battle.turn(store, b.ref, b.yaw);
                busy(store, b);
            } else if (!b.turned && !b.still() && b.next > 0 && now > b.next) {
                busy(store, b);
            }
        }
    }

    private static void away(Store<EntityStore> store, Body b) {
        if (!b.here()) return;
        try {
            store.removeEntity(b.ref, RemoveReason.REMOVE);
        } catch (RuntimeException e) {
            Quiet.once("sending " + b.is.who() + " off", e);
        }
        b.ref = null;
    }

    void remove(Store<EntityStore> store) {
        for (Body b : bodies) away(store, b);
        bodies.clear();
    }
}
