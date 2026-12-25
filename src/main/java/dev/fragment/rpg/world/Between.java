package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Pieces;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;

/**
 * What the world does at the road's own moments (Dec 24, 2026; before it they were words). A land begins: its gate stands shut before the band and swings open as the
 * land's name falls. Night falls: as he comes near the camp its lamps come on one after another, on ahead of him to the fire, and when he is there the fire leaps up.
 * Day comes: they go out again. A fight is lost: they are low on the ground round the last fire, and get up one after another as their stones do. The journey ends: the
 * band before the last gate, their standard, ten lights that come up round them, one for each who walks these roads, and what one of them had lost, given back.
 *
 * <p>All of it is pieces of the pack ({@link Pieces}, rpg/pieces.json) stood by {@link PieceCue}; nothing of the journey waits for any of it, but the end, whose page
 * comes when it has been seen or clicked away. What cannot be stood is left out.
 */
final class Between {
    /** How far before him a land's gate stands: behind whoever of the band shows what they have now ({@link Arms#ROW}). */
    static final double GATE = 10.5;
    /** So far beyond it, or so far from it, it goes. */
    private static final double THROUGH = 7, GONE = 34;
    /** The gate of each land, by its key in rpg/lands.json. */
    static final Map<String, String> GATES = Map.of("woods", "Gate_Woods", "oaks", "Gate_Woods", "steppe", "Gate_Reach", "stones", "Gate_Cold");

    /** From so near he sees the lamps come on, so long after one another; and when he breaks camp they go out so long after one another. */
    static final double SEES = 30;
    static final int LAMPS = 9, APART = 330, OUT = 140;
    /** How far from the fire a lamp is still the camp's; how near each other two are one. */
    static final int ROUND = 14;
    private static final double ONE = 1.6;
    /** What a lamp's block is called, in any of the lands. */
    static final List<String> LAMP = List.of("Lantern", "Lamp", "Torch", "Candle", "Brazier");

    /** The journey's end: when the standard comes down, when the first of the ten lights does and how long after one another, when what they are given back comes, how long it is all looked at, ms. */
    static final int STANDARD = 500, LIGHT = 1000, EACH = 150, GIVEN = 2600, ENDS = 6000;
    /** One light for each of the ten, two to a class. */
    static final List<String> TEN = List.of("Mage", "Warrior", "Healer", "Tank", "Ranger", "Ranger", "Tank", "Healer", "Warrior", "Mage");

    private final OnFoot o;
    /** Tonight's camp: where its lamps are, where its fire is; what stands at them. */
    private List<Vector3d> at = List.of();
    private Vector3d fire;
    private final List<PieceCue> lamps = new ArrayList<>();
    private boolean lit, burns;
    /** The journey's end is being shown, or has been. */
    private Ending ending;

    Between(OnFoot o) {
        this.o = o;
    }

    private Store<EntityStore> store() {
        return o.world.getEntityStore().getStore();
    }

    private Vector3d him() {
        return o.band.members.get(o.band.mine).pos;
    }

    // ================================================================================= a land begins

    /** So often the gate has been asked for, every half second, where the ground would not take it yet. */
    private int asked;

    /** He stands at the beginning of a land: its gate is before him, shut, and opens as its name comes (the clip has that beat of waiting in it: moments6.gate). */
    void gate() {
        String word = GATES.get(o.realm.land());
        if (word == null || Pieces.defaults().look(word) == null) return;
        float way = o.realm.clearings().getFirst().yawOut();
        double fx = -Math.sin(way), fz = -Math.cos(way);
        Vector3d him = new Vector3d(him()), p = new Vector3d(him.x + fx * GATE, him.y, him.z + fz * GATE);
        double y = Feet.floor(o.world, p.x, p.y, p.z, 3, 4);
        if (Double.isNaN(y)) return;
        p.y = y;
        long now = System.currentTimeMillis();
        if (!Realm.lives(store(), p)) {                     // the ground there does not live yet: a moment later, as long as he stands before it
            o.realm.live(p);
            if (++asked <= 24) o.later(500, this::gate);
            return;
        }
        PieceCue gate = PieceCue.stand(store(), word, p, PieceCue.toward(p, him), 1, 600_000, false, now);
        if (gate == null) return;
        o.log("the land's gate stands at %.0f %.0f %.0f", p.x, p.y, p.z);
        sound("gate", null, p, 1.0);                        // (timed from the gate's first frame: its leaves swing at 1.4 s)
        boolean[] goes = {false};
        o.runners.add(new Runner() {
            @Override
            public boolean run(long t) {
                Vector3d h = him();
                double on = (h.x - p.x) * fx + (h.z - p.z) * fz, far = Math.hypot(h.x - p.x, h.z - p.z);
                if (!goes[0] && (on > THROUGH || far > GONE)) {
                    goes[0] = true;
                    gate.goes(t);
                }
                return gate.run(t);
            }

            @Override
            public void drop() {
                gate.drop();
            }
        });
    }

    // ================================================================================= a land is behind them

    /** So far before him the next land's gate comes up; he is through it so far beyond its sill; and so long he has for it at the most, ms: nobody holds his feet. */
    private static final double[] AHEAD = {9, 8, 10.5, 7};
    private static final double SILL = 0.7;
    static final int WAITS = 4200;

    /**
     * A land is won: the gate of the next one comes up out of the road before him, stands shut for a breath, and opens. He goes on as he likes; through is called when he is
     * through it, or has seen it long enough. False: there is no such gate, or no place for one, and nobody waits for anything.
     */
    boolean farewell(String land, Runnable through) {
        String word = GATES.getOrDefault(land, "").replace("Gate_", "Way_");
        if (word.isEmpty() || Pieces.defaults().look(word) == null) return false;
        Vector3d him = new Vector3d(him()), eye = new Vector3d(him).add(0, 1.6, 0), place = null;
        com.hypixel.hytale.server.core.modules.entity.component.HeadRotation head = store().getComponent(o.player.getReference(), com.hypixel.hytale.server.core.modules.entity.component.HeadRotation.getComponentType());
        float out = o.realm.clearings().getLast().yawOut();
        double fx = 0, fz = 0;
        for (float yaw : head == null ? new float[]{out} : new float[]{head.getRotation().yaw(), out}) {        // where he looks; else at the way out of here
            fx = -Math.sin(yaw);
            fz = -Math.cos(yaw);
            for (double far : AHEAD) {
                Vector3d p = new Vector3d(him.x + fx * far, him.y, him.z + fz * far);
                p.y = Feet.floor(o.world, p.x, p.y, p.z, 1.6, 2.4);
                double left = Feet.floor(o.world, p.x - fz * 1.8, him.y, p.z + fx * 1.8, 2, 3), right = Feet.floor(o.world, p.x + fz * 1.8, him.y, p.z - fx * 1.8, 2, 3);
                if (Double.isNaN(p.y) || Double.isNaN(left) || Double.isNaN(right) || Math.abs(left - p.y) > 1.1 || Math.abs(right - p.y) > 1.1) continue;     // (its two posts stand too)
                if (!Realm.lives(store(), p) || Feet.free(o.world, eye, new Vector3d(p).add(0, 2, 0)) < 0.97) continue;
                place = p;
                break;
            }
            if (place != null) break;
        }
        if (place == null) return false;
        Vector3d p = place;
        double ax = fx, az = fz;
        long began = System.currentTimeMillis();
        PieceCue gate = PieceCue.stand(store(), word, p, PieceCue.toward(p, him), 1, 600_000, false, began);
        if (gate == null) return false;
        o.log("the gate of the next land (%s) comes up %.1f blocks before him", land, Math.hypot(p.x - him.x, p.z - him.z));
        sound("gate", null, p, 1.0);
        boolean[] told = {false};
        o.runners.add(new Runner() {
            @Override
            public boolean run(long t) {
                Vector3d h = him();
                if (!told[0] && ((h.x - p.x) * ax + (h.z - p.z) * az > SILL || t - began > WAITS)) {
                    told[0] = true;
                    through.run();
                }
                return gate.run(t);
            }

            @Override
            public void drop() {
                gate.drop();
            }
        });
        return true;
    }

    // ================================================================================= night, and day

    /** A camp has been put up: where its lamps and its fire are. It is still dark in it. */
    void camp(Site site) {
        out();
        lit = burns = false;
        Spot talk = site.stations().get("talk");
        fire = talk == null ? new Vector3d(site.fightAt()) : Motif.fire(site, talk);
        at = lamps(new Cells(o.world), fire);
        o.log("the camp has %d lamps", at.size());
    }

    /** Every lamp round a fire, the nearest first, no more than so many; two that hang side by side are one. */
    private static List<Vector3d> lamps(Cells cells, Vector3d fire) {
        List<Vector3d> all = new ArrayList<>();
        int x0 = (int) Math.floor(fire.x), y0 = (int) Math.floor(fire.y), z0 = (int) Math.floor(fire.z);
        for (int x = x0 - ROUND; x <= x0 + ROUND; x++) for (int z = z0 - ROUND; z <= z0 + ROUND; z++) for (int y = y0 - 2; y <= y0 + 7; y++) {
            int id = cells.id(x, y, z);
            if (id > 0 && lamp(Cells.name(id))) all.add(new Vector3d(x + 0.5, y + 0.5, z + 0.5));
        }
        all.sort(Comparator.comparingDouble(p -> p.distance(fire)));
        List<Vector3d> out = new ArrayList<>();
        for (Vector3d p : all) if (out.size() < LAMPS && out.stream().noneMatch(q -> q.distance(p) < ONE)) out.add(p);
        return out;
    }

    static boolean lamp(String block) {
        return LAMP.stream().anyMatch(block::contains);
    }

    /** Every tick on the way, while a camp stands. */
    void tick(long now, Vector3d him) {
        if (fire == null || lit || him.distance(fire) > SEES) return;
        lit = true;
        List<Vector3d> on = new ArrayList<>(at);
        on.sort(Comparator.comparingDouble(p -> p.distance(him)));          // on ahead of him, and the last by the fire
        for (int i = 0; i < on.size(); i++) {
            Vector3d p = on.get(i);
            long when = now + 200 + (long) i * APART;
            o.runners.add(t -> {
                if (!lit) return false;
                if (t < when) return true;
                PieceCue l = PieceCue.stand(store(), "Lamplight", p, 0, 1, 1_800_000, false, t);
                if (l == null) return false;
                lamps.add(l);
                sound("lamp", null, p, 1.0);
                o.runners.add(l);
                return false;
            });
        }
    }

    /** He is at the fire: it leaps up. Once a night. */
    void fire() {
        if (fire == null || burns) return;
        burns = true;
        PieceCue f = PieceCue.stand(store(), "Fire_Wakes", fire, PieceCue.toward(fire, him()), 1, 0, false, System.currentTimeMillis());
        if (f == null) return;
        o.runners.add(f);
        sound("fireWakes", null, fire, 1.0);
    }

    /** Day: the lamps go out, one after another. */
    void dawn() {
        long now = System.currentTimeMillis();
        lit = true;
        int i = 0;
        for (PieceCue l : lamps) {
            long when = now + (long) i++ * OUT;
            o.runners.add(t -> {
                if (t < when) return true;
                l.goes(t);
                return false;
            });
        }
        lamps.clear();
    }

    /** The camp is taken down, or something else is stood. */
    void out() {
        for (PieceCue l : lamps) l.drop();
        lamps.clear();
        at = List.of();
        fire = null;
        lit = false;
    }

    // ================================================================================= beaten

    /** Carried back: where the others are round the fire, beyond it as he sees it and to its right; how long the first stays low, and how long after one the next gets up, ms. */
    private static final double[][] CARRIED = {{-0.7, -2.4}, {-0.7, 2.4}, {1.9, 1.4}, {1.9, -1.4}};
    static final int LOW = 1500, RISE = 520;
    /** How large their stone is there: it hangs at 1.3 blocks for one who lies, and has to clear the head of one who kneels. */
    private static final double OVER_LOW = 1.4;

    /**
     * A lost fight: they have been carried to last night's fire, or to the gate. They are low on the ground there, round the fire, the stone of each still over them; one after
     * another it goes up and opens, and they get up. It is quiet, it keeps him from nothing, and when he walks on they come. ember: the fire ({@link #burning}), null at the
     * gate; way: how he looks, at the fire or along the road.
     */
    void carried(Vector3d ember, float way) {
        this.ember = ember;
        Store<EntityStore> store = store();
        long now = System.currentTimeMillis();
        Vector3d him = new Vector3d(him());
        double fx = -Math.sin(way), fz = -Math.cos(way);
        Vector3d mid = ember != null ? ember : new Vector3d(him.x + fx * 4, him.y, him.z + fz * 4);
        if (ember != null) {
            PieceCue f = PieceCue.stand(store, "Fire_Wakes", ember, PieceCue.toward(ember, him), 0.8, 0, false, now);
            if (f != null) o.runners.add(f);
            sound("fireWakes", null, ember, 0.8);
        }
        int n = 0;
        for (int seat = 0; seat < o.band.members.size(); seat++) {
            BattleUnit u = o.band.members.get(seat);
            if (seat == o.band.mine || !u.live()) continue;
            double[] c = CARRIED[Math.min(n, CARRIED.length - 1)];
            Vector3d p = new Vector3d(mid.x + fx * c[0] - fz * c[1], him.y, mid.z + fz * c[0] + fx * c[1]);
            double y = Feet.floor(o.world, p.x, p.y, p.z, 2, 3);
            if (Double.isNaN(y)) continue;                              // no ground there: this one stands beside him, as they came
            p.y = y;
            long up = LOW + (long) n++ * RISE;
            o.band.getsUp(store, seat, new Spot("carried:" + seat, p, Realm.yaw(mid.x - p.x, mid.z - p.z), 0, null), up);
            String word = Fallen.word(u.unit.name);
            PieceCue s = word == null ? null : PieceCue.stand(store, word, p, PieceCue.toward(p, him), OVER_LOW, (int) up, false, now);
            if (s != null) o.runners.add(s);
        }
        o.log("carried back: %d of them get up, %s", n, ember == null ? "no fire near" : "by the fire");
    }

    /** The fire they were carried back to last; null: there was none. */
    Vector3d ember;
    /** How far from a clearing's middle its camp's fire may burn: it is 3 to 5 blocks beside the road in the three camps (rpg/sites/camp.*.json). */
    static final int BESIDE = 7;

    /** The floor under the fire that burns in a clearing; null for none, or where nobody has loaded it. */
    Vector3d burning(Vector3d at) {
        Cells cells = new Cells(o.world);
        Vector3d best = null;
        for (int x = (int) Math.floor(at.x) - BESIDE; x <= at.x + BESIDE; x++) for (int z = (int) Math.floor(at.z) - BESIDE; z <= at.z + BESIDE; z++) for (int y = (int) Math.floor(at.y) - 2; y <= at.y + 3; y++) {
            int id = cells.id(x, y, z);
            if (id <= 0 || !fire(Cells.name(id))) continue;
            Vector3d p = new Vector3d(x + 0.5, y, z + 0.5);
            if (best == null || p.distance(at) < best.distance(at)) best = p;
        }
        return best;
    }

    static boolean fire(String block) {
        return block.contains("Campfire") || block.contains("Rpg_Fire");
    }

    // ================================================================================= the end

    /**
     * The journey is won: the band before the last gate, and what stands up round them; then comes what is asked after it. who: whose lost thing they bring home, as
     * {@link Homes#brings} says it, "" for none. False: it has been shown, or cannot be.
     */
    boolean ends(String who, Runnable then) {
        if (ending != null) return false;
        Vector3d eye = o.looksAtAll();
        if (eye == null) return false;
        o.abreast(eye);
        ending = new Ending(eye, who, then);
        o.runners.add(ending);
        o.log("the journey's end is shown, %d ms", ENDS);
        return true;
    }

    /** Whether the last gate stands and the band before it. */
    boolean ending() {
        return ending != null && !ending.over;
    }

    /** A click or a key while the end is shown: it has been seen. True if there was something to end. */
    boolean seen() {
        if (ending == null || ending.over) return false;
        ending.until = 0;
        return true;
    }

    private final class Ending implements Runner {
        private record Due(long at, String word, Vector3d where, double size, int stays) { }

        private final Vector3d eye;
        private final Runnable then;
        private final List<Due> due = new ArrayList<>();
        private final List<PieceCue> stood = new ArrayList<>();
        /** Whose lost thing they bring home; "" for none. */
        private final String who;
        private long until;
        private boolean over;

        Ending(Vector3d eye, String who, Runnable then) {
            this.eye = eye;
            this.who = who;
            this.then = then;
            long now = System.currentTimeMillis();
            until = now + ENDS;
            Vector3d mid = o.middle();
            double dx = mid.x - eye.x, dz = mid.z - eye.z, d = Math.max(1e-6, Math.hypot(dx, dz));
            dx /= d;                                            // away from the eye
            dz /= d;
            String gate = GATES.getOrDefault(o.realm.land(), "Gate_Woods");
            add(now, gate, mid, dx * 4.4, dz * 4.4, 1.15);
            add(now + STANDARD, "Standard", mid, dx * 1.3, dz * 1.3, 1.15);
            add(now + STANDARD + 116, "Slam", mid, dx * 1.3, dz * 1.3, 1);
            add(now + STANDARD + 200, "Glory_Great", mid, dx * 1.5, dz * 1.5, 1.1);
            for (int i = 0; i < TEN.size(); i++) {              // round them, from one side of the picture over the back to the other
                double a = Math.toRadians(-108 + 216.0 * ((i % 2 == 0 ? i / 2 : 9 - i / 2) + 0.5) / 10), r = 3.6;
                double x = r * (Math.cos(a) * dx - Math.sin(a) * dz), z = r * (Math.cos(a) * dz + Math.sin(a) * dx);
                add(now + LIGHT + (long) i * EACH, "Spark_" + TEN.get(i), mid, x, z, 1.3);
            }
            // one thing a journey, as the keeper has it: it stands before them, and then on the shelf at home
            if (!who.isEmpty() && Pieces.defaults().look("Lost_" + who) != null) {
                add(now + GIVEN - 80, "Sun_Opens", mid, -dx * 1.9, -dz * 1.9, 0.8);
                add(now + GIVEN, "Lost_" + who, mid, -dx * 1.9, -dz * 1.9, 2.3);
            }
            o.heard.role("won", "journey");                 // the gate, the standard, the ten lights and the sun are all in it, from this moment on
            o.cheers();
        }

        private void add(long at, String word, Vector3d mid, double x, double z, double size) {
            Vector3d p = new Vector3d(mid.x + x, mid.y, mid.z + z);
            double y = Feet.floor(o.world, p.x, p.y, p.z, 2, 3);
            if (Double.isNaN(y) || Pieces.defaults().look(word) == null) return;
            p.y = y;
            due.add(new Due(at, word, p, size, ENDS + 14_000));
        }

        @Override
        public boolean run(long now) {
            for (int i = due.size() - 1; i >= 0; i--) {
                Due x = due.get(i);
                if (now < x.at) continue;
                due.remove(i);
                PieceCue p = PieceCue.stand(store(), x.word, x.where, PieceCue.toward(x.where, eye), x.size, x.stays, false, now);
                if (p != null) stood.add(p);
                if (x.word.startsWith("Lost_")) o.broughtBack(who);
            }
            stood.removeIf(p -> !p.run(now));
            if (!over && now >= until) {
                over = true;
                o.shownOver(then);
            }
            return !stood.isEmpty() || !due.isEmpty() || !over;          // (it stands on behind the page that comes now)
        }

        @Override
        public void drop() {
            for (PieceCue p : stood) p.drop();
            stood.clear();
            due.clear();
        }

        @Override
        public void held(int ms) { }
    }

    // ================================================================================= sound

    private void sound(String role, String key, Vector3d at, double loud) {
        String id = o.look.sound(role, key);
        Ref<EntityStore> me = o.player.getReference();
        if (id != null && me != null && me.isValid()) o.heard.at(store(), me, id, at, loud);
    }
}
