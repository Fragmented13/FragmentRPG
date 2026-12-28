package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.npc.util.InventoryHelper;
import dev.fragment.rpg.home.HomePlan;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.function.BiConsumer;
import java.util.function.BiFunction;

/**
 * Who is home: whoever walked last sits round the fire, everybody else is on a spot of their own with something to do. They are
 * held where they stand (Frozen, as a fight holds its people); when their place is another they walk there. Whoever a player walks up to turns round and says one line, in the
 * caption the band speaks in everywhere (Speech), then goes back to what they were doing.
 */
final class HomePeople {
    /** How near one has to come to be spoken to, and how far away one is gone again; how long until the same person speaks again. */
    static final double NEAR = 3.2, GONE = 5.5;
    static final long QUIET = 20_000;

    /** Whoever sits, lies or leans goes on with it; what they always carry. */
    private static final Set<String> STILL = Set.of("sit", "sleep", "perch", "eat", "lean");
    private static final String HELD = "own";
    /** So long somebody goes on with one of them, ms, and up to so much longer. */
    private static final long GOES_ON = 9000, MORE = 7000;

    /** One of them, as they stand in the world. */
    static final class Body {
        HomePlan.Person is;
        /** Where they are now: on their spot, or on the way to it. */
        final Vector3d at;
        float yaw;
        Ref<EntityStore> ref;
        private List<Vector3d> way = List.of();
        private int wayAt;
        private boolean leaves;
        private int line, turn;
        private final Set<String> told = new HashSet<>();
        private long spoke, next;
        /** When the clip they play began, and what of it was heard last: the number of its beat. */
        private long began;
        private int beat;
        private HomePlan.Heard heard;
        private String holds = HELD;
        private boolean turned;

        Body(HomePlan.Person is) {
            this.is = is;
            at = spot(is);
            yaw = looks(is);
        }

        static Vector3d spot(HomePlan.Person p) {
            return new Vector3d(p.x(), p.y() + HomeBlocks.GROUND, p.z());
        }

        static float looks(HomePlan.Person p) {
            return Realm.yaw(p.lookX() - p.x(), p.lookZ() - p.z());
        }

        boolean walks() {
            return wayAt < way.size();
        }

        boolean here() {
            return ref != null && ref.isValid();
        }

        /** In a scene of their own: nothing else moves them. */
        private boolean acts;
        /** They are not where they are meant to be, whatever is written of them: the next stand() sends them. */
        private boolean gone;

        /** One who sits or sleeps goes on with it, whoever comes by. */
        boolean still() {
            return STILL.contains(is.does());
        }
    }

    private final Look look;
    private final HomePlan plan;
    private final List<Body> bodies = new ArrayList<>();
    /** Who is elsewhere now (a fight in the ring), and where they come back from: null until they do. */
    private final Set<String> lent = new HashSet<>();
    private Vector3d from;
    /** What has just happened to whoever came home (won, lost, grown, first), the newest first: what somebody says of it comes before anything else, once. */
    private final List<String> news = new ArrayList<>();

    HomePeople(Look look, HomePlan plan) {
        this.look = look;
        this.plan = plan;
    }

    List<Body> all() {
        return List.copyOf(bodies);
    }

    void news(String what) {
        news.remove(what);
        news.addFirst(what);
        for (Body b : bodies) b.spoke = 0;
    }

    /**
     * Brings in whoever the plan has now. Whoever is here and has their place elsewhere walks there; whoever has none any more walks out
     * through the gate. ways: a way on foot between two places, or none (then they are simply there); later runs something on the world's
     * thread after so many ms.
     */
    void stand(Store<EntityStore> store, List<HomePlan.Person> now, BiConsumer<Long, Runnable> later, BiFunction<Vector3d, Vector3d, List<Vector3d>> ways, Vector3d gate) {
        if (!lent.isEmpty()) now = now.stream().filter(p -> !lent.contains(p.who())).toList();
        for (Body b : List.copyOf(bodies)) {
            if (lent.contains(b.is.who()) || b.acts) continue;
            HomePlan.Person p = now.stream().filter(q -> q.who().equals(b.is.who())).findFirst().orElse(null);
            if (b.here() && b.is.equals(p) && !b.gone) continue;
            b.gone = false;
            Vector3d to = p == null ? gate : Body.spot(p);
            if (b.here() && p != null) {
                if (!p.lines().equals(b.is.lines())) b.line = 0;
                b.is = p;
                b.leaves = false;
                store.ensureAndGetComponent(b.ref, Nameplate.getComponentType()).setText(p.plate());
                if (b.at.distance(to) < 0.1) {                        // only what they do or say is another now
                    b.yaw = Body.looks(p);
                    b.way = List.of();
                    if (!b.turned || b.still()) {
                        Battle.turn(store, b.ref, b.yaw);
                        busy(store, b);
                    }
                    continue;
                }
            }
            List<Vector3d> way = b.here() ? new ArrayList<>(ways.apply(new Vector3d(b.at), to)) : List.of();
            if (way.isEmpty()) {
                away(store, b);
                bodies.remove(b);
                continue;
            }
            way.add(new Vector3d(to));
            b.way = way;
            b.wayAt = 0;
            b.leaves = p == null;
            b.turned = false;
            ClipCue.release(store, b.ref);
            holds(store, b, HELD);
        }
        for (HomePlan.Person p : now) {
            if (bodies.stream().anyMatch(b -> b.is.equals(p) || b.acts && b.is.who().equals(p.who()))) continue;
            Body b = new Body(p);
            List<Vector3d> way = List.of();
            if (came.remove(p.who()) && from != null) {                       // out of the ring, and from there on foot
                Vector3d out = new Vector3d(from).add(Math.random() * 3 - 1.5, 0, Math.random() * 5 - 2.5);
                way = new ArrayList<>(ways.apply(out, Body.spot(p)));
                if (!way.isEmpty()) b.at.set(out);
            }
            if (!bring(store, b)) continue;
            bodies.add(b);
            if (!way.isEmpty()) {
                way.add(Body.spot(p));
                b.way = way;
                b.wayAt = 0;
            }
            for (long ms : new long[]{Battle.SETTLE_MS, 1000}) later.accept(ms, () -> {          // the client plays a role's own Spawn set first (Battle.settleSoon)
                if (!b.here()) return;
                Battle.settle(store, b.ref);
                if (!b.walks() && !b.acts) busy(store, b);
            });
        }
    }

    /** Blocks a second on foot, and when it is far. */
    private static final double WALKS = 2.6, RUNS = 5.4;

    /** Every tick: whoever is on the way to their place goes on. */
    void walk(Store<EntityStore> store, World world, double dt) {
        for (Body b : List.copyOf(bodies)) {
            if (!b.walks() || !b.here() || b.acts) continue;
            boolean runs = b.way.size() - b.wayAt > 14;
            double go = (runs ? RUNS : WALKS) * dt, x = b.at.x, z = b.at.z;
            while (go > 0 && b.walks()) {
                Vector3d to = b.way.get(b.wayAt);
                double dx = to.x - b.at.x, dz = to.z - b.at.z, d = Math.hypot(dx, dz);
                if (d <= go) {
                    b.at.x = to.x;
                    b.at.z = to.z;
                    b.wayAt++;
                } else {
                    b.at.x += dx / d * go;
                    b.at.z += dz / d * go;
                }
                go -= d;
            }
            if (!b.walks()) {
                b.way = List.of();
                b.wayAt = 0;
                Band.gait(store, b.ref, 0);
                if (b.leaves) {
                    away(store, b);
                    bodies.remove(b);
                    continue;
                }
                b.at.set(Body.spot(b.is));
                b.yaw = Body.looks(b.is);
                move(store, b, b.yaw);
                busy(store, b);
                continue;
            }
            double y = Feet.floor(world, b.at.x, b.at.y, b.at.z, 1.3, 2.6);
            if (!Double.isNaN(y)) b.at.y += Math.max(-9 * dt, Math.min(9 * dt, y - b.at.y));
            b.yaw = Band.turn(b.yaw, Realm.yaw(b.at.x - x, b.at.z - z), (float) (9 * dt));
            Band.gait(store, b.ref, runs ? 2 : 1);
            move(store, b, b.yaw);
        }
    }

    private static void move(Store<EntityStore> store, Body b, float yaw) {
        TransformComponent tc = store.getComponent(b.ref, TransformComponent.getComponentType());
        if (tc != null) tc.setPosition(new Vector3d(b.at));
        Battle.turn(store, b.ref, yaw);
    }

    /** Whoever is nearest to a place, within reach, standing or sitting there; looking: only somebody one looks at (a yaw), or null for all round. */
    Body before(Vector3d at, Float looking) {
        Body best = null;
        double least = NEAR;
        for (Body b : bodies) {
            double d = b.at.distance(at);
            if (!b.here() || b.walks() || b.acts || d >= least) continue;
            if (looking != null && Math.abs(Band.turn(0, Realm.yaw(b.at.x - at.x, b.at.z - at.z) - looking, 9)) > 0.95) continue;
            least = d;
            best = b;
        }
        return best;
    }

    /** Whoever fights in the ring is there, and not at their place. */
    void lend(Store<EntityStore> store, List<String> who) {
        lent.clear();
        lent.addAll(who);
        for (Body b : List.copyOf(bodies)) if (lent.contains(b.is.who())) {
            away(store, b);
            bodies.remove(b);
        }
    }

    /** They are back: brought in there by the next stand(), and they walk from there to their places. */
    void back(Vector3d from) {
        this.from = new Vector3d(from);
        came.addAll(lent);
        lent.clear();
    }

    private final Set<String> came = new HashSet<>();

    /** They are in a scene now: whoever plays it moves them. */
    void act(Store<EntityStore> store, Set<String> who) {
        for (Body b : bodies) if (who.contains(b.is.who())) {
            b.acts = true;
            b.way = List.of();
            b.wayAt = 0;
            b.turned = false;
        }
    }

    /** They are themselves again; from where they stand the next stand() sends them on their way. */
    void free(Set<String> who) {
        for (Body b : bodies) if (b.acts && who.contains(b.is.who())) {
            b.acts = false;
            b.holds = HELD;
            b.gone = true;
        }
    }

    /** One clip of somebody's, by a role of theirs or as Set:Clip. */
    void plays(Store<EntityStore> store, Body b, String name) {
        Look.Clip c = clip(b, name);
        if (c != null) ClipCue.play(store, b.ref, c);
    }

    /** Whom a player stands before now: they stay where they are. */
    java.util.Set<String> met() {
        java.util.Set<String> out = new HashSet<>();
        for (Body b : bodies) if (b.turned || b.walks() || b.acts) out.add(b.is.who());
        return out;
    }

    /** Somebody by name, or null if they are not here. */
    Body of(String who) {
        for (Body b : bodies) if (b.is.who().equals(who) && b.here()) return b;
        return null;
    }

    /** What somebody says when this has just happened, or null. */
    static String line(HomePlan.Person p, String when) {
        for (HomePlan.Line l : p.lines()) if (l.when().equals(when)) return l.text();
        return null;
    }

    private boolean bring(Store<EntityStore> store, Body b) {
        Heroes.Person who = look.heroes.in(look.heroes.named(b.is.who()), look.heroes.step(1));        // (as they set out)
        if (who == null) return false;                                // someone this build has no body for yet: their place stays empty
        try {
            var road = Folk.BOOK.body(b.is.who());           // who stands at the road's stops too (Tally) is one and the same here
            b.ref = Battle.spawnAs(store, road != null ? road.role() : who.look().role(), null, new Vector3d(b.at), new Rotation3f(0f, b.yaw, 0f));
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
            Look.Clip c = n.indexOf(':') > 0 ? Look.Clip.parse(n) : who.look().clips().get(n);
            if (c != null) return c;
        }
        return null;
    }

    /** Back to what they do there, or on to the next of it. */
    private void busy(Store<EntityStore> store, Body b) {
        HomePlan.Doing d = plan.does(b.is.does());
        List<String> does = d == null ? List.of(b.is.does()) : d.clips();
        String name = does.get(b.turn++ % does.size());
        Look.Clip c = clip(b, name, does.getFirst());
        b.began = System.currentTimeMillis();
        b.next = b.began + GOES_ON + (long) (Math.random() * MORE);
        b.heard = d == null || !name.equals(does.getFirst()) ? null : d.heard();
        b.beat = -1;
        holds(store, b, d == null ? HELD : d.holds());
        if (c != null) ClipCue.play(store, b.ref, c);
    }

    /** What is in somebody's hand: what they always carry (the first of their three slots, and the other hand's), a thing of their work (the second), or nothing (the third). */
    private void holds(Store<EntityStore> store, Body b, String what) {
        if (what.equals(b.holds)) return;
        b.holds = what;
        holds(store, b.ref, what);
    }

    static void holds(Store<EntityStore> store, Ref<EntityStore> ref, String what) {
        try {
            boolean own = what.equals(HELD);
            if (!own && !what.isEmpty() && !InventoryHelper.setHotbarItem(ref, what, (byte) 1, store)) Quiet.note("home: nothing named " + what + " to hold");
            InventoryHelper.setHotbarSlot(ref, (byte) (own ? 0 : what.isEmpty() ? 2 : 1), store);
            InventoryHelper.setOffHandSlot(ref, (byte) (own ? 0 : -1), store);
        } catch (RuntimeException e) {
            Quiet.once("a thing in the hand of somebody at home", e);
        }
    }

    /** Every tick: what is heard of somebody's work (a hammer on an anvil), as the clip has it: hears gets the sound and where it is made. */
    void work(long now, BiConsumer<String, Vector3d> hears) {
        for (Body b : bodies) {
            if (b.heard == null || !b.here() || b.walks() || b.acts || b.turned && !b.still()) continue;
            int beat = Math.floorDiv((int) (now - b.began - b.heard.at()), b.heard.every());
            if (beat <= b.beat) continue;
            b.beat = beat;
            hears.accept(b.heard.sound(), new Vector3d(b.at).add(0, 1, 0));
        }
    }

    /** What somebody says next: of what is new first, then everything else in turn. */
    String says(Body b) {
        for (String n : news) for (HomePlan.Line l : b.is.lines()) if (l.when().equals(n) && b.told.add(n)) return l.text();
        List<String> plain = new ArrayList<>();
        for (HomePlan.Line l : b.is.lines()) if (l.when().isEmpty()) plain.add(l.text());
        return plain.isEmpty() ? null : plain.get(b.line++ % plain.size());
    }

    /** A look at who has come near whom: they turn to him. talks: whether this player is spoken to unasked; heard gets each line as it is said. */
    void tick(Store<EntityStore> store, List<PlayerRef> players, long now, java.util.function.Predicate<PlayerRef> talks, BiConsumer<PlayerRef, String[]> heard) {
        for (Body b : bodies) {
            if (!b.here() || b.walks() || b.acts) continue;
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
                String line = b.spoke != 0 && now - b.spoke < QUIET || !talks.test(who) ? null : says(b);
                if (line == null) continue;
                b.spoke = now;
                heard.accept(who, new String[]{b.is.plate(), line});
                speaks(store, b);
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

    /** They talk with their hands, those who stand. */
    void speaks(Store<EntityStore> store, Body b) {
        Look.Clip talk = b.still() ? null : clip(b, "talk");
        if (talk != null) ClipCue.play(store, b.ref, talk);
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
