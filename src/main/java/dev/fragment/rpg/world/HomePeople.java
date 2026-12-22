package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.HomePlan;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * Who is home: each of the band on a spot of their own with something to do, held where they stand (Frozen, as a fight
 * holds its people). Whoever a player walks up to turns round and says one line, over their head for as long as it takes to
 * read, then goes back to what they were doing.
 */
final class HomePeople {
    /** How near one has to come to be spoken to, and how long until the same person speaks again. */
    static final double NEAR = 3.4, GONE = 6;
    static final long QUIET = 25_000;

    /** What someone does, in the order it is looked for: the clips of our own home sets, then the band's (heroes.json). */
    private static final Map<String, String[]> DOES = Map.of(
            "guard", new String[]{"watch", "idle"},
            "watch", new String[]{"watch", "idle"},
            "dice", new String[]{"HomeDice", "talk"},
            "cook", new String[]{"HomeStir", "watch"},
            "chop", new String[]{"HomeChop", "watch"},
            "read", new String[]{"HomeRead", "talk"},
            "sit", new String[]{"sit"},
            "talk", new String[]{"talk"});

    /** One of them, as they stand in the world. */
    static final class Body {
        final HomePlan.Person is;
        final Vector3d at;
        final float yaw;
        Ref<EntityStore> ref;
        private int line;
        private long spoke, until;
        private boolean turned;

        Body(HomePlan.Person is) {
            this.is = is;
            at = new Vector3d(is.x() + half(is.x()), is.y() + HomeBlocks.GROUND, is.z() + half(is.z()));
            yaw = Realm.yaw(is.lookX() + 0.5 - at.x, is.lookZ() + 0.5 - at.z);
        }

        /** A whole number names a column: one stands in its middle. */
        private static double half(double v) {
            return v == Math.floor(v) ? 0.5 : 0;
        }

        boolean here() {
            return ref != null && ref.isValid();
        }
    }

    private final Look look;
    private final List<Body> bodies = new ArrayList<>();

    HomePeople(Look look) {
        this.look = look;
    }

    List<Body> all() {
        return List.copyOf(bodies);
    }

    /** Brings in whoever the plan has now, and sends away whoever it has not, or has elsewhere. Later runs something on the world's thread after so many ms. */
    void stand(Store<EntityStore> store, List<HomePlan.Person> now, java.util.function.BiConsumer<Long, Runnable> later) {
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
        Battle.turn(store, b.ref, b.yaw);
        name(store, b, b.is.who());
        return true;
    }

    private static void name(Store<EntityStore> store, Body b, String text) {
        store.ensureAndGetComponent(b.ref, Nameplate.getComponentType()).setText(text);
    }

    /** Back to what they do there. */
    private void busy(Store<EntityStore> store, Body b) {
        Heroes.Person who = look.heroes.named(b.is.who());
        if (who == null) return;
        for (String c : DOES.getOrDefault(b.is.does(), new String[]{b.is.does()})) {
            if (c.startsWith("Home")) {
                if (!ClipCue.worn(store, b.ref, c)) continue;
                ClipCue.play(store, b.ref, new Look.Clip(null, c));
                return;
            }
            Look.Clip clip = who.look().clips().get(c);
            if (clip == null) continue;
            ClipCue.play(store, b.ref, clip);
            return;
        }
    }

    /** How long a line stays over a head: one second, and one more for every fifteen letters (the story's rule). */
    static long reads(String line) {
        return 1000 + line.length() * 1000L / 15;
    }

    /** A look at who has come near whom. Heard gets each line as it is said. */
    void tick(Store<EntityStore> store, List<PlayerRef> players, long now, Consumer<String> heard) {
        for (Body b : bodies) {
            if (!b.here()) continue;
            Vector3d near = null;
            double best = GONE;
            for (PlayerRef p : players) {
                Ref<EntityStore> ref = p.getReference();
                TransformComponent tc = ref == null || !ref.isValid() ? null : store.getComponent(ref, TransformComponent.getComponentType());
                if (tc == null) continue;
                double d = tc.getPosition().distance(b.at);
                if (d < best) {
                    best = d;
                    near = new Vector3d(tc.getPosition());
                }
            }
            if (b.until > 0 && now >= b.until) {
                b.until = 0;
                name(store, b, b.is.who());
            }
            if (near != null && best < NEAR && !b.turned) {
                b.turned = true;
                Battle.turn(store, b.ref, Realm.yaw(near.x - b.at.x, near.z - b.at.z));
                Look.Clip talk = look.heroes.named(b.is.who()).look().clips().get("talk");
                if (!b.is.lines().isEmpty() && (b.spoke == 0 || now - b.spoke > QUIET)) {
                    String line = b.is.lines().get(b.line++ % b.is.lines().size());
                    b.spoke = now;
                    b.until = now + reads(line);
                    name(store, b, b.is.who() + ": " + line);
                    heard.accept(b.is.who() + ": " + line);
                    if (talk != null) ClipCue.play(store, b.ref, talk);
                }
            } else if (b.turned && near == null && b.until == 0) {
                b.turned = false;
                Battle.turn(store, b.ref, b.yaw);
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
