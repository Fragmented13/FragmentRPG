package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.HeadRotation;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Folks;
import dev.fragment.rpg.foot.Folks.Do;
import dev.fragment.rpg.foot.Folks.Step;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.LongSupplier;

/**
 * The people and creatures of the road who are no enemies (rpg/folk.json, foot/Folks): stood at a stop as soon as it is dressed,
 * they wait in their own way, look up when he comes near, keep their eyes on him while the question about them is open, and take
 * the answer as they take it: glad, cross, off up the road, back under the ground. They are held bodies like the band's
 * (Battle.hold), moved from here a little every tick; nothing touches them, no blow finds them, and they shove nobody. They stay
 * when he walks on and are gone once he is out of sight, with their clearing, and with the journey.
 */
final class Folk {
    /** Off with -Dfragment.rpg.folk=false, or with look.json's walk.folk: then every stop is as empty as before. */
    static final String SWITCH = "fragment.rpg.folk";
    /** So far from their clearing he does not see them go, blocks; how many times a body that cannot be brought in yet is tried again. */
    private static final double SIGHT = 62;
    private static final int TRIES = 30;
    /** Blocks a second: a walk, a run, a flight; radians a second a body and a head turn. */
    private static final double WALK = 1.7, RUN = 5.2, FLY = 6.5, TURN = 4.2, HEAD = 6.0;
    /** How far a head turns on its shoulders, and how far it looks up or down. */
    private static final double NECK = 1.15, NOD = 0.6;
    /** Whom a question at a camp's trader is about: whoever stands so near it. */
    private static final double ABOUT = 4.5;

    /** So far a hammer or a pick is heard, blocks: the events' own falling off ends there. */
    private static final double HEARD = 48;

    static final Folks BOOK = Folks.load();

    /** The ears of him who walks there: a sound of ours, where it is made, how loud beside its own level. */
    interface Ears {
        void hear(String sound, Vector3d at, double loud);
    }

    /** One of them on their feet. */
    static final class One {
        final Folks.Row row;
        final Folks.Doing does;
        final Vector3d home, pos;
        final float homeYaw;
        Ref<EntityStore> ref;
        float yaw, headYaw, headPitch;
        /** Which way a step turned them, or NaN: their own way, or toward him. */
        double held = Double.NaN;
        private float sentYaw = Float.NaN, sentHead = Float.NaN, sentPitch = Float.NaN;
        private int gait;
        private List<Vector3d> path = List.of();
        private int next;
        private double sunk;
        /** What is heard of the clip they play, and when each is next. */
        private List<Folks.Heard> heard = List.of();
        private long[] sounds = {};

        One(Folks.Row row, Vector3d at, float yaw, long now) {
            this.row = row;
            does = new Folks.Doing(row, now, Math::random);
            home = new Vector3d(at);
            pos = new Vector3d(at);
            homeYaw = yaw;
            this.yaw = yaw;
            headYaw = yaw;
        }

        boolean live() {
            return ref != null && ref.isValid();
        }
    }

    /** Everybody at one clearing. */
    static final class Group {
        final Folks.Stop stop;
        final int clearing;
        final Vector3d middle;
        final List<One> who = new ArrayList<>();
        private boolean due = true;
        private long tryAt, scene;
        private int tries, beat;

        Group(Folks.Stop stop, int clearing, Vector3d middle) {
            this.stop = stop;
            this.clearing = clearing;
            this.middle = middle;
        }
    }

    private final World world;
    private final Realm realm;
    private final boolean on;
    private final Consumer<String> log;
    /** The time, ms: the game's, or a check's own, which runs faster. */
    private final LongSupplier clock;
    final List<Group> groups = new ArrayList<>();

    Folk(World world, Realm realm, boolean on, Consumer<String> log) {
        this(world, realm, on, log, System::currentTimeMillis);
    }

    Folk(World world, Realm realm, boolean on, Consumer<String> log, LongSupplier clock) {
        this.world = world;
        this.clock = clock;
        this.realm = realm;
        this.on = on && !"false".equals(System.getProperty(SWITCH));
        this.log = log;
    }

    // ---- where they stand

    /**
     * Where one of them stands and which way they look, {x, y, z, yaw}; null where the site has no such spot. middle: the
     * clearing's, on the ground. The y is the spot's own, or the middle's, to be brought to the ground there; one that stands on
     * a thing is stood as high over the ground as the row says and not looked for again.
     */
    static double[] place(Folks.Row row, Site site, Vector3d middle) {
        Spot s = row.at() == null ? null : site.things().containsKey(row.at()) ? site.things().get(row.at()) : site.stations().get(row.at());
        if (row.at() != null && s == null) return null;
        double x = s == null ? middle.x + row.ahead() : s.at().x, z = s == null ? middle.z + row.right() : s.at().z, y = s == null ? middle.y : s.at().y;
        double yaw = row.face() != null ? wind(row.face()) : s != null ? s.yaw() : Math.PI;
        x += Math.sin(yaw) * row.back();
        z += Math.cos(yaw) * row.back();
        return new double[]{x, y, z, yaw};
    }

    /** The yaw of a letter of the four winds: ahead is east, right is south. */
    static double wind(String f) {
        return switch (f.charAt(0)) {
            case 'E' -> -Math.PI / 2;
            case 'S' -> Math.PI;
            case 'W' -> Math.PI / 2;
            default -> 0;
        };
    }

    /** A stop has been dressed: whoever stands there is brought in as soon as the ground lives. */
    void stand(Site site, int clearing) {
        leave(clearing);
        Folks.Stop stop = on ? BOOK.stop(site.kind(), site.id()) : null;
        if (stop == null || stop.rows().isEmpty()) return;
        Vector3d middle = new Vector3d(realm.clearings().get(clearing).middle());
        Group g = new Group(stop, clearing, middle);
        long now = clock.getAsLong();
        for (Folks.Row row : stop.rows()) {
            double[] p = place(row, site, middle);
            if (p == null) {
                Quiet.note("nobody stands for " + row.who() + ": the site " + stop.key() + " has no spot " + row.at());
                continue;
            }
            g.who.add(new One(row, new Vector3d(p[0], p[1], p[2]), (float) p[3], now));
        }
        groups.add(g);
    }

    /** Brings a group in. False while the land does not live there yet: nobody stands, and it is tried again. */
    private boolean bring(Store<EntityStore> store, Group g, long now) {
        for (One w : g.who) {
            double y = Feet.floor(world, w.home.x, w.home.y, w.home.z, w.row.on() ? 0.2 : 2, 3);
            if (!w.row.on() && !Double.isNaN(y)) w.home.y = y;
            w.pos.set(w.home).add(0, w.row.up(), 0);
            try {
                w.ref = Battle.spawnAs(store, BOOK.body(w.row.who()).role(), null, new Vector3d(w.pos), new Rotation3f(0f, w.yaw, 0f));
            } catch (RuntimeException e) {
                Quiet.once("standing " + w.row.who(), e);
                w.ref = null;
            }
            if (w.ref == null) {
                away(store, g);
                return false;
            }
            Battle.hold(store, w.ref);
            store.putComponent(w.ref, Intangible.getComponentType(), Intangible.INSTANCE);
            look(store, w);
        }
        g.scene = now;
        return true;
    }

    /** Who stands at a clearing now, for the picture of what is asked there. */
    List<Motif.Who> there(int clearing) {
        List<Motif.Who> out = new ArrayList<>();
        for (Group g : groups) {
            if (g.clearing != clearing) continue;
            for (One w : g.who) {
                if (!g.due && !w.live()) continue;
                Folks.Body b = BOOK.body(w.row.who());
                Vector3d at = new Vector3d(w.pos);
                out.add(new Motif.Who(w.row.who(), at, at, b.half(), b.tall(), w.yaw, !w.row.turns().equals("none"), w.row.of("ask") != null, w.row.on(), b.body()));
            }
        }
        return out;
    }

    // ---- what they hear

    /** An answer about them has been given: they take it as they take it. */
    void ends(String stop, String answer, String degree) {
        long now = clock.getAsLong();
        for (Group g : groups) {
            if (!g.stop.key().equals(stop)) continue;
            String mood = g.stop.mood(answer, degree);
            for (One w : g.who) w.does.ends(mood, now);
            log.accept(g.stop.key() + ": " + answer + (degree == null ? "" : " " + degree) + ", " + (mood.isEmpty() ? "they go on" : mood));
        }
    }

    /** Whoever stands within reach of a place, and has something of their own to do then, does it (something was bought; the keeper speaks). */
    boolean does(String who, String mood, Vector3d near, double reach) {
        boolean any = false;
        long now = clock.getAsLong();
        for (Group g : groups) {
            for (One w : g.who) {
                if (who != null && !who.equals(w.row.who()) || near != null && OnFoot.flat(near, w.pos) > reach || w.row.of(mood) == null || !w.live()) continue;
                w.does.ends(mood, now);
                any = true;
            }
        }
        return any;
    }

    // ---- every tick

    /** him: where he stands; about: what an open question is about, or null while none is; ears: what plays him a sound. */
    void tick(Store<EntityStore> store, long now, double dt, Vector3d him, Vector3d about, Ears ears) {
        for (int i = groups.size() - 1; i >= 0; i--) {
            Group g = groups.get(i);
            double far = OnFoot.flat(him, g.middle);
            if (g.due) {
                if (now < g.tryAt || far > SIGHT) continue;
                if (g.tries == 0) realm.live(g.middle);                                 // nobody has been there yet, and they are to be seen from afar
                if (bring(store, g, now)) {
                    g.due = false;
                    List<String> names = new ArrayList<>();
                    for (One w : g.who) names.add(w.row.who());
                    log.accept(g.stop.key() + " at clearing " + g.clearing + ": there " + (names.size() == 1 ? "is " : "are ") + String.join(", ", names));
                } else {
                    g.tryAt = now + 1000;
                    if (++g.tries < TRIES) continue;
                    Quiet.note("nobody could be stood at " + g.stop.key());
                    groups.remove(i);
                }
                continue;
            }
            if (far > SIGHT + 8) {
                away(store, g);
                groups.remove(i);
                continue;
            }
            scene(g, now, him);
            for (One w : g.who) {
                if (!w.live()) continue;
                one(store, g, w, now, dt, him, about);
                hear(w, now, OnFoot.flat(him, w.pos) < HEARD ? ears : null);
            }
        }
    }

    /** A hammer comes down, a pick, a stick; a rope goes: he hears it from where it is. */
    private static void hear(One w, long now, Ears ears) {
        for (int i = 0; i < w.heard.size(); i++) {
            if (now < w.sounds[i]) continue;
            Folks.Heard h = w.heard.get(i);
            if (ears != null) ears.hear(h.sound(), new Vector3d(w.pos).add(0, 1, 0), h.loud());
            do w.sounds[i] = h.every() > 0 ? w.sounds[i] + h.every() : Long.MAX_VALUE; while (w.sounds[i] <= now);
        }
    }

    /** The small scene they are in, while none of them has seen him. */
    private void scene(Group g, long now, Vector3d him) {
        if (g.stop.every() <= 0) return;
        long t = now - g.scene;
        if (t >= g.stop.every()) {
            g.scene = now;
            g.beat = 0;
            return;
        }
        while (g.beat < g.stop.beats().size() && t >= g.stop.beats().get(g.beat).at()) {
            Folks.Beat b = g.stop.beats().get(g.beat++);
            boolean busy = false;
            for (One w : g.who) busy |= w.does.heeds();
            if (!busy) g.who.get(b.row()).does.beat(b.step(), now);
        }
    }

    private void one(Store<EntityStore> store, Group g, One w, long now, double dt, Vector3d him, Vector3d about) {
        double off = OnFoot.flat(him, w.pos);
        w.does.sees(off, about != null && (g.stop.key().startsWith("event ") || OnFoot.flat(about, w.pos) < ABOUT), now);
        w.does.tick(now);
        Step s = w.does.step();
        if (w.does.fresh()) begin(store, g, w, s);
        if (w.does.left()) {
            remove(store, w);
            return;
        }
        boolean moved = s != null && s.is().moves() && move(store, w, s, now, dt);
        turn(w, off, him, dt, s != null && s.is().moves() && s.is() != Do.SINK);
        if (moved || due(w)) look(store, w);
    }

    /** A step begins: its clip plays, or its way is found. */
    private void begin(Store<EntityStore> store, Group g, One w, Step s) {
        w.heard = List.of();
        if (s == null || !s.is().moves()) gait(store, w, 0);
        if (s == null) {
            if (w.does.heeds()) w.held = Double.NaN;
            Battle.settle(store, w.ref);
            return;
        }
        switch (s.is()) {
            case LOOP, CLIP -> play(store, w, s.clip());
            case STAND -> Battle.settle(store, w.ref);
            case FACE -> w.held = s.face().equals("him") ? Double.NaN : wind(s.face());
            case TO -> {
                w.path = List.of(new Vector3d(g.middle.x + s.ahead(), w.home.y, g.middle.z + s.right()));
                goes(store, w, s);
            }
            case ROAD -> {
                w.path = road(g, w);
                goes(store, w, s);
            }
            case UP -> {
                List<Vector3d> way = road(g, w);
                Vector3d to = way.isEmpty() ? new Vector3d(w.pos).add(20, 0, 0) : new Vector3d(way.getLast());
                w.path = List.of(to.add(0, 14, 0));
                goes(store, w, s);
            }
            case OFF -> {
                w.path = List.of(new Vector3d(w.pos).add(3, 0, -22));               // north, where the scenery is, and a little on
                goes(store, w, s);
            }
            case SINK -> w.sunk = 0;
            case GONE -> { }
        }
    }

    private void goes(Store<EntityStore> store, One w, Step s) {
        w.next = 0;
        w.held = Double.NaN;
        if (s.clip() != null) play(store, w, s.clip());
        else Battle.settle(store, w.ref);
        gait(store, w, s.is() == Do.UP ? 0 : s.run() ? 2 : 1);
    }

    private static void gait(Store<EntityStore> store, One w, int g) {
        if (w.gait == g) return;
        w.gait = g;
        Band.gait(store, w.ref, g);
    }

    private void play(Store<EntityStore> store, One w, String clip) {
        Look.Clip c = Look.Clip.parse(clip);
        if (c.set() == null && !ClipCue.worn(store, w.ref, c.name())) {
            Quiet.note(w.row.who() + " has no clip " + clip);
            Battle.settle(store, w.ref);
            return;
        }
        ClipCue.play(store, w.ref, c);
        w.heard = BOOK.heard(w.row.who(), clip);
        w.sounds = new long[w.heard.size()];
        for (int i = 0; i < w.sounds.length; i++) w.sounds[i] = clock.getAsLong() + w.heard.get(i).at();
    }

    /** The road ahead from where one stands: the way to the next clearing, thirty steps of it. */
    private List<Vector3d> road(Group g, One w) {
        List<Vector3d> out = new ArrayList<>();
        if (g.clearing >= realm.trail.legs.size()) return List.of(new Vector3d(w.pos).add(26, 0, 0));
        double best = realm.trail.half(g.clearing) - 2;
        for (int[] p : realm.trail.legs.get(g.clearing).way()) {
            Vector3d q = new Vector3d(p[0] + 0.5, w.pos.y, p[1] + 0.5);
            if (OnFoot.flat(q, g.middle) < best) continue;
            out.add(q);
            if (out.size() > 30) break;
        }
        return out.isEmpty() ? List.of(new Vector3d(w.pos).add(26, 0, 0)) : out;
    }

    /** Moves one of them on. True: their place is another. */
    private boolean move(Store<EntityStore> store, One w, Step s, long now, double dt) {
        if (s.is() == Do.SINK) {
            double by = 1.1 * dt * 1000 / Math.max(1, s.ms());
            w.sunk += by;
            w.pos.y -= by;
            return true;
        }
        if (w.next >= w.path.size()) {
            w.does.done(now);
            return false;
        }
        Vector3d to = w.path.get(w.next);
        double dx = to.x - w.pos.x, dz = to.z - w.pos.z, d = Math.hypot(dx, dz), by = (s.is() == Do.UP ? FLY : s.run() ? RUN : WALK) * dt;
        if (d <= Math.max(by, 0.05)) {
            w.next++;
            if (w.next >= w.path.size()) w.does.done(now);
            return false;
        }
        w.pos.x += dx / d * by;
        w.pos.z += dz / d * by;
        float want = Realm.yaw(dx, dz);
        w.yaw = Band.turn(w.yaw, want, (float) (9 * dt));
        if (s.is() == Do.UP) {
            w.pos.y += Math.min(to.y - w.pos.y, by * 0.75);
        } else {
            double y = Feet.floor(world, w.pos.x, w.pos.y, w.pos.z, 1.6, 3.2);
            if (!Double.isNaN(y)) w.pos.y += Math.max(-9 * dt, Math.min(9 * dt, y - w.pos.y));
        }
        return true;
    }

    /** The body toward him or its own way, the head after him as far as a neck goes. */
    private static void turn(One w, double off, Vector3d him, double dt, boolean goes) {
        boolean eyes = !w.row.turns().equals("none") && !goes && off < w.row.see() * 1.25 && off > 0.4;
        double at = eyes ? Realm.yaw(him.x - w.pos.x, him.z - w.pos.z) : w.yaw;
        if (!goes) {
            double want = !Double.isNaN(w.held) ? w.held : w.row.turns().equals("body") && w.does.heeds() && eyes ? at : w.homeYaw;
            w.yaw = Band.turn(w.yaw, (float) want, (float) (TURN * dt));
        }
        double side = Math.atan2(Math.sin(at - w.yaw), Math.cos(at - w.yaw));
        boolean sees = eyes && Math.abs(side) < 2.1;                                  // whoever is behind them is not looked at over the shoulder
        double head = sees ? w.yaw + Math.max(-NECK, Math.min(NECK, side)) : w.yaw;
        double nod = sees ? Math.max(-NOD, Math.min(NOD, Math.atan2(him.y + 1.5 - (w.pos.y + 1.5), off))) : 0;
        w.headYaw = Band.turn(w.headYaw, (float) head, (float) (HEAD * dt));
        w.headPitch += (float) Math.max(-HEAD * dt, Math.min(HEAD * dt, nod - w.headPitch));
    }

    /** Whether what the clients were told of them is old by now. */
    private static boolean due(One w) {
        return !(Math.abs(w.yaw - w.sentYaw) < 0.01 && Math.abs(w.headYaw - w.sentHead) < 0.02 && Math.abs(w.headPitch - w.sentPitch) < 0.02);
    }

    /** Puts one where they are now, looking where they look. */
    private static void look(Store<EntityStore> store, One w) {
        TransformComponent tc = store.getComponent(w.ref, TransformComponent.getComponentType());
        if (tc == null) return;
        tc.setPosition(new Vector3d(w.pos));
        tc.setRotation(new Rotation3f(0f, w.yaw, 0f));
        HeadRotation head = store.getComponent(w.ref, HeadRotation.getComponentType());
        if (head != null) head.setRotation(new Rotation3f(w.headPitch, w.headYaw, 0f));
        w.sentYaw = w.yaw;
        w.sentHead = w.headYaw;
        w.sentPitch = w.headPitch;
    }

    // ---- gone

    private static void remove(Store<EntityStore> store, One w) {
        if (w.live()) {
            try {
                store.removeEntity(w.ref, RemoveReason.REMOVE);
            } catch (RuntimeException e) {
                Quiet.once("taking one of the road's people away", e);
            }
        }
        w.ref = null;
    }

    private static void away(Store<EntityStore> store, Group g) {
        for (One w : g.who) remove(store, w);
    }

    /** Whoever stood at a clearing that is dressed for something else is gone. */
    void leave(int clearing) {
        Store<EntityStore> store = world.getEntityStore().getStore();
        groups.removeIf(g -> {
            if (g.clearing != clearing) return false;
            away(store, g);
            return true;
        });
    }

    /** The journey ends here, or goes on in another land. */
    void remove(Store<EntityStore> store) {
        for (Group g : groups) away(store, g);
        groups.clear();
    }

    /** How many bodies stand now (FolkCheck, the tests' eyes on a boot). */
    int standing() {
        int n = 0;
        for (Group g : groups) for (One w : g.who) if (w.live()) n++;
        return n;
    }
}
