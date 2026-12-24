package dev.fragment.rpg.foot;

import dev.fragment.rpg.land.TestLand;
import dev.fragment.rpg.land.Trail;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Met;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Road;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Whole days walked by somebody who does everything wrong first: at every step he walks past what waits, or back down the road,
 * or off into the woods, or stands about; then he does what the screen says and nothing else. At every moment there must be a
 * line, and a mark or the thing itself before him; he may never be ten blocks past a step that waits; and the screen alone
 * must bring him there (Dec 21, 22:04: Angel walked past his first camp and through five clearings, out of the game).
 */
class DayTest {
    /** Lands walked for each thing done wrong: six were walked when this was written (Dec 22), three keep the suite quick. */
    private static final int SEEDS = 3;
    private static final double DT = 0.05, SPEED = 5.5, UNIT = Guide.HIGH / 2 / Math.tan(Math.toRadians(Guide.LENS / 2));

    // ------------------------------------------------------------------------------------------------ a road to walk on

    /** Fourteen clearings along a road that winds, with a hook in it that comes back on itself; the three forks part in four ways and meet again. */
    static Route road() {
        List<Route.Stop> stops = new ArrayList<>();
        double x = 0;
        for (int i = 0; i < Stops.WHOLE; i++) {
            stops.add(new Route.Stop(x, 100, 40 * Math.sin(i * 1.3), i == 4 || i == 8 || i == 12 ? 11 : 10));
            x += i == 1 || i == 5 || i == 10 ? 62 : 44;
        }
        List<List<List<Trailing.Point>>> legs = new ArrayList<>();
        for (int i = 0; i + 1 < stops.size(); i++) {
            Route.Stop a = stops.get(i), b = stops.get(i + 1);
            boolean fork = i == 1 || i == 5 || i == 10;
            List<List<Trailing.Point>> ways = new ArrayList<>();
            ways.add(line(new double[][]{{a.x(), a.z()}, {a.x() + 13, a.z()}, {a.x() + (fork ? 27 : 20), a.z() + (i == 7 ? 14 : 0)}, {(a.x() + b.x()) / 2 + (i == 7 ? -9 : 3), (a.z() + b.z()) / 2}, {b.x() - 13, b.z()}, {b.x(), b.z()}}));
            if (fork) for (double[] w : new double[][]{{-6, -18}, {6, 18}, {8, 27}}) {
                ways.add(line(new double[][]{{a.x() + 19, a.z()}, {a.x() + 25, a.z() + w[0]}, {(a.x() + b.x()) / 2 + 4, (a.z() + b.z()) / 2 + w[1]}, {b.x() - 13, b.z()}}));
            }
            legs.add(ways);
        }
        return new Route(stops, legs);
    }

    private static List<Trailing.Point> line(double[][] p) {
        List<Trailing.Point> out = new ArrayList<>();
        for (int i = 0; i + 1 < p.length; i++) {
            double dx = p[i + 1][0] - p[i][0], dz = p[i + 1][1] - p[i][1];
            int n = Math.max(1, (int) Math.ceil(Math.hypot(dx, dz)));
            for (int k = i == 0 ? 0 : 1; k <= n; k++) out.add(new Trailing.Point(p[i][0] + dx * k / n, 100, p[i][1] + dz * k / n));
        }
        return out;
    }

    // ------------------------------------------------------------------------------------------------ who walks it

    private static final Player GUARDS = new Player() {
        @Override
        public Quick quick(Fight f, Unit member) {
            return Quick.NONE;
        }

        @Override
        public Order order(Fight f, Unit member) {
            return Order.guard();
        }

        @Override
        public int flip(Fight f, dev.fragment.rpg.rules.Roll roll) {
            return -1;
        }

        @Override
        public boolean onrush(Fight f, Unit member) {
            return false;
        }
    };

    /** What he does wrong before he does what he is told. */
    private enum Wrong { NOTHING, PAST, BACK, OFF, STANDS }

    private static Journey journey(long seed, boolean learns) {
        RulesData data = RulesData.defaults();
        List<UnitDef> heroes = new ArrayList<>();
        for (String n : new String[]{"Tank", "Warrior", "Mage", "Healer"}) heroes.add(data.hero(n));
        Rules k = Rules.before();
        if (learns) {
            k.set("GROWTH", 2);
            k.set("RD.FIRST_FORM", 1);
        }
        return new Journey(k, data, heroes, List.of(), new Rng(seed), 2);
    }

    /** The band's names, by their seats; he plays the Tank. */
    private static final List<String> BAND = List.of("You", "Barnaby", "Yarrow", "Linnet");

    /** Drives a journey as OnFoot does, by the guide's word alone. */
    private static final class Walker {
        final Journey j;
        final Route r;
        final Guide g = new Guide();
        final Random dice;
        double x, z, yaw, time, sinceCall = 1e9, sinceNearer, furthest;
        boolean atFire;
        int way, pushes, setBack, calls, steps;
        final Map<Next.Kind, Integer> walked = new EnumMap<>(Next.Kind.class);
        final Set<String> lines = new TreeSet<>();
        Guide.Out out;
        /** The band learns on foot (look.json walk.picks): where he became free, where each of the others stands, how many he talked to, how often he walked on without them. */
        final boolean learns;
        double[] spot;
        final double[][] stands = new double[4][];
        int talked, wentOn;

        Walker(long seed, Route r) {
            this(seed, r, false);
        }

        Walker(long seed, Route r, boolean learns) {
            j = journey(seed, learns);
            this.learns = learns;
            this.r = r;
            dice = new Random(seed);
            g.road(r);
            x = r.stop(0).x() - 6;
            z = r.stop(0).z();
            yaw = -Math.PI / 2;
        }

        /** Whatever is asked on the bar or fought is answered here; stops where he walks. */
        Next onward() {
            for (int i = 0; i < 400; i++) {
                switch (j.step()) {
                    case FIGHT -> {
                        Fight f = j.fight(new FightLog() { });
                        for (Unit e : f.foes) {
                            e.affix = null;
                            e.hp = 0;
                        }
                        f.play(GUARDS);
                        j.fought(f);
                    }
                    case EVENT -> {
                        List<Journey.Answer> all = j.event().answers();
                        for (int k = 0; k < all.size(); k++) if (all.get(k).open()) {
                            j.answer(k, all.get(k).best(), -1);
                            break;
                        }
                    }
                    case PICK -> {
                        if (learns && j.pick() != Journey.Pick.LESSON) {
                            if (!j.byHero()) {
                                j.first(0);
                                spot = null;
                            }
                            if (j.step() != Journey.Step.PICK) continue;
                            if (j.after() == Journey.Step.NIGHT && !atFire) return stand();
                            if (!j.waiting().contains(0)) return stand();
                            answers(0);                 // his own page opens by itself
                            continue;
                        }
                        Road road = Road.picks(j);
                        while (road.step() != Road.Step.OVER && (!learns || j.step() == Journey.Step.PICK && j.pick() == Journey.Pick.LESSON)) assertNull(road.pick(0));
                    }
                    case PLACE -> {
                        if (!j.place().id().equals("trader") && !j.place().id().equals("shrine")) return stand();
                        j.leave();
                    }
                    case WALK -> {
                        atFire = false;
                        if (j.ahead().kind() != Journey.Kind.FORK) return stand();
                        j.arrive();
                    }
                    case OVER -> {
                        return null;
                    }
                    default -> {
                        return stand();
                    }
                }
            }
            throw new AssertionError("asked for ever at " + j.step());
        }

        /** All that one hero has to pick, on their page. */
        private void answers(int seat) {
            j.first(seat);
            assertEquals(seat, j.asked());
            Road road = Road.picks(j, seat);
            for (int i = 0; road.step() != Road.Step.OVER; i++) {
                assertTrue(i < 20, "asked for ever");
                assertNull(road.pick(road.step() == Road.Step.EVOLVE ? road.choices().size() - 1 : 0));
            }
        }

        private List<Integer> others() {
            return j.waiting().stream().filter(s -> s != 0).toList();
        }

        /** Those who wait for him: where they are is theirs to say. */
        private void people() {
            g.people(others().stream().map(s -> new Trailing.Point(stands[s][0], 100, stands[s][1])).toList(), others().stream().map(BAND::get).toList());
        }

        private Next stand() {
            if (j.step() == Journey.Step.PICK) {
                boolean night = j.after() == Journey.Step.NIGHT;
                int i = j.where().passed() % Stops.LAND, c = night ? Stops.night(i, r.size()) : Stops.before(i, r.size());
                Next n = Next.learn(c, others().stream().map(BAND::get).toList(), "her", night, atFire, "lantern");
                g.step(n, way);
                if (n.kind() != Next.Kind.LEARN) return n;
                if (spot == null) {
                    spot = night ? new double[]{r.stop(c).x(), r.stop(c).z()} : new double[]{x, z};
                    for (int k = 1; k < 4; k++) stands[k] = new double[]{spot[0] + 5 * Math.sin(k * 2.1), spot[1] + 5 * Math.cos(k * 2.1)};
                    g.aim(spot[0], 100, spot[1]);
                }
                people();
                return n;
            }
            Next n = Next.of(j, r.size(), atFire, "lantern");
            assertNotNull(n, "nothing leads at " + j.step());
            g.step(n, way);
            return n;
        }

        double past() {                                 // how far past the edge of a clearing whose step waits he is
            Next n = g.next();
            if (n.kind() == Next.Kind.FORK || n.kind() == Next.Kind.INSIDE || n.kind() == Next.Kind.LEARN || n.kind().out() || g.at() == null) return 0;
            Route.Stop s = r.stop(n.clearing());
            if (Math.hypot(s.x() - x, s.z() - z) <= s.half() + 2) return 0;         // in the clearing itself, whatever bend of the road is near
            return g.at().steps() - r.steps(n.clearing()) - r.stop(n.clearing()).half();
        }

        /** One tick at a speed; checks all that must hold at every moment, and does with him what the guide says. True while the step goes on. */
        boolean tick(double speed, String at) {
            x += -Math.sin(yaw) * speed * DT;
            z += -Math.cos(yaw) * speed * DT;
            time += DT;
            out = g.tick(x, 100, z, yaw, 0, speed > 0, DT);
            Next n = g.next();
            walked.merge(n.kind(), 1, Integer::sum);
            assertNotNull(out.line(), at + ": no line");
            assertTrue(Next.words(out.line()) <= Next.WORDS, at + ": a line of " + Next.words(out.line()) + " words: " + out.line());
            lines.add(out.line());
            double d = Math.hypot(g.aim().x() - x, g.aim().z() - z), middle = Math.hypot(r.stop(n.clearing()).x() - x, r.stop(n.clearing()).z() - z);
            boolean before = n.kind().ground() ? middle <= n.close() + 0.5 : d <= Math.max(4.5, n.kind() == Next.Kind.FORK || n.kind() == Next.Kind.LEARN ? n.close() + 1 : 0);
            if (n.kind() == Next.Kind.LEARN && d < n.close() - 1) {
                assertEquals(others().size(), out.ways().size(), at + ": a mark over everyone who waits for him");
                assertTrue(out.mark() == null && !out.light() && out.wisp() == null && out.chime() == 0, at + ": he is among them, nothing leads him");
            }
            assertTrue(out.mark() != null || before, at + ": no mark, " + Math.round(d) + " blocks from it");
            if (out.mark() != null) points(at);
            assertFalse(out.carried(), at + ": lost altogether at " + x + " " + z);
            if (out.turn() == null || !out.turn().back()) furthest = Math.max(furthest, past());
            // off in the woods the road's nearest point can leap on by some steps: then he is set back in that same moment
            assertTrue(past() < 10 || out.turn() != null && out.turn().back(), at + ": " + past() + " blocks past what waits");
            if (out.turn() != null && out.turn().back()) {
                setBack++;
                x = out.turn().x();
                z = out.turn().z();
                yaw = Math.atan2(-out.turn().dx(), -out.turn().dz());
                assertTrue(out.mark() != null || before, at + ": set back without a mark");
            } else if (out.turn() != null && Math.hypot(out.turn().dx(), out.turn().dz()) > 0.5) {
                pushes++;
                x += out.turn().dx() * 1.6;
                z += out.turn().dz() * 1.6;
            }
            sinceCall += DT;
            if (out.call() != null) {
                assertTrue(sinceCall >= Guide.AGAIN - 0.2, at + ": called again after " + sinceCall + " s");
                assertTrue(Next.words(out.call()) <= Next.WORDS, out.call());
                lines.add(out.call());
                sinceCall = 0;
                calls++;
            }
            return !met(n, middle);
        }

        /** The mark tells the truth: over the thing itself, or at the end he must turn to. */
        private void points(String at) {
            double b = Guide.bearing(x, z, yaw, g.aim().x(), g.aim().z());
            Guide.Mark m = out.mark();
            assertTrue(m.steps() >= 1 && m.text().endsWith(m.steps() == 1 ? " step" : " steps"), m.text());
            if (m.side() == 0) assertEquals(Math.tan(b), (m.x() - Guide.WIDE / 2) / UNIT, 1e-6, at + ": the mark stands beside it");
            else assertTrue(m.side() > 0 == b > 0 || Math.abs(b) > Math.toRadians(159), at + ": the mark sends him round the long way, " + Math.toDegrees(b));
        }

        /** What OnFoot does when he has come to it. */
        private boolean met(Next n, double middle) {
            switch (n.kind()) {
                case FOES -> {
                    boolean by = g.at().steps() > g.aimSteps() + 6;
                    if (Math.hypot(g.aim().x() - x, g.aim().z() - z) > 7.5 && !by) return false;
                    List<Met> may = j.ahead().may();
                    Met m = by && may.contains(Met.CAUGHT) ? Met.CAUGHT : may.get(dice.nextInt(may.size()));
                    j.arrive(m, m == Met.AMBUSH ? 0 : -1, m == Met.AMBUSH ? 2 : -1);
                }
                case QUIET -> {
                    if (!out.there()) return false;
                    j.arrive(Met.CAUGHT, -1, -1);
                }
                case MEET -> {
                    if (!out.there()) return false;
                    j.arrive();
                }
                case FORK -> {
                    if (out.way() < 0) return false;
                    int k = Math.min(out.way(), j.fork().ways().size() - 1);
                    way = g.routeWay(out.way());
                    j.take(k);
                    return true;
                }
                case FIRE -> {
                    if (!out.there()) return false;
                    atFire = true;
                }
                case INSIDE, OUT -> {
                    if (!out.there()) return false;
                    j.leave();
                }
                case DAWN -> {
                    if (!out.there()) return false;
                    j.dawn();
                }
                case CAMP -> {
                    return false;
                }
                case LEARN -> {                         // he goes on without them: they are asked one after another
                    if (!out.there()) return false;
                    double off = Math.hypot(x - spot[0], z - spot[1]);
                    assertTrue(off > 8.9, "a few steps about are not walking on: " + off);
                    for (int s : others()) answers(s);
                    assertTrue(j.step() != Journey.Step.PICK || j.pick() == Journey.Pick.LESSON);
                    wentOn++;
                }
            }
            way = 0;
            return true;
        }

        void look(double tx, double tz) {
            yaw = Math.atan2(-(tx - x), -(tz - z));
        }

        /** What he does wrong first, for so long or until something has come of it. True while the step goes on. */
        boolean errs(Wrong w, String at) {
            Next n = g.next();
            double t0 = time, side = dice.nextBoolean() ? 1 : -1;
            Route.On from = r.on(x, z, Math.max(0, n.clearing() - 2), Math.min(r.size() - 1, n.clearing() + 1));
            switch (w) {
                case PAST -> {                          // round it through the woods, eighteen blocks off, and on for as long as he can
                    for (double s = from.steps(); time - t0 < 75; s += SPEED * DT) {
                        Route.Pose p = r.at(s + 2, 0);
                        double off = Math.min(18, (time - t0) * 3) * side;
                        look(p.x() - p.dz() * off, p.z() + p.dx() * off);
                        if (!tick(SPEED, at)) return false;
                    }
                }
                case BACK -> {
                    while (time - t0 < 50) {            // back along the road from wherever he has been put, again and again
                        Route.On here = r.on(x, z, Math.max(0, n.clearing() - 3), Math.min(r.size() - 1, n.clearing() + 1));
                        Route.Pose p = r.at(here.steps() - 3, 0);
                        look(p.x(), p.z());
                        if (!tick(SPEED, at)) return false;
                    }
                }
                case OFF -> {                           // off into the woods, where the land's own eye turns him round at 46 blocks (Wander)
                    Route.Pose p = r.at(from.steps(), 0);
                    double hx = -p.dz() * side, hz = p.dx() * side;
                    while (time - t0 < 40) {
                        look(x + hx, z + hz);
                        if (g.at() != null && g.at().off() > 44) {
                            x = g.at().x();
                            z = g.at().z();
                        }
                        if (!tick(SPEED, at)) return false;
                    }
                }
                case STANDS -> {
                    int before = calls;
                    boolean calledLately = sinceCall < Guide.AGAIN;
                    while (time - t0 < Guide.AGAIN + 5) {
                        yaw += 0.01;
                        if (!tick(0, at)) return false;
                    }
                    assertTrue(calls > before || calledLately, at + ": stood for a minute and nobody called");
                }
                default -> { }
            }
            return true;
        }

        /** Does what the screen says and nothing else: turns to the mark, walks at it; where there is none it stands before him. */
        void obeys(String at) {
            double t0 = time;
            while (true) {
                assertTrue(time - t0 < 120, at + ": the mark does not bring him there; he stands at " + Math.round(x) + " " + Math.round(z) + ", " + out);
                double speed = SPEED;
                if (g.next().kind() == Next.Kind.LEARN && !others().isEmpty()) {          // up to the one the first mark stands over, and F; then the next
                    int s = others().getFirst();
                    if (Math.hypot(stands[s][0] - x, stands[s][1] - z) < 3) {
                        answers(s);
                        talked++;
                        if (j.step() != Journey.Step.PICK || others().isEmpty()) {
                            way = 0;
                            return;
                        }
                        stand();
                        continue;
                    }
                    Guide.Mark w = out == null || out.ways().isEmpty() ? null : out.ways().getFirst();
                    if (w == null) {
                        if (out != null && out.mark() != null) look(g.aim().x(), g.aim().z());
                    } else {
                        double err = w.side() != 0 ? w.side() * 1.5 : Math.atan((w.x() - Guide.WIDE / 2) / UNIT);
                        yaw -= Math.max(-3.5 * DT, Math.min(3.5 * DT, err));
                        if (Math.abs(err) > 0.5) speed = 0;
                    }
                    if (!tick(speed, at)) return;
                    continue;
                }
                Guide.Mark m = out == null ? null : out.mark();
                if (m == null) look(g.aim().x(), g.aim().z());
                else {
                    double err = m.side() != 0 ? m.side() * 1.5 : Math.atan((m.x() - Guide.WIDE / 2) / UNIT);
                    yaw -= Math.max(-3.5 * DT, Math.min(3.5 * DT, err));
                    if (Math.abs(err) > 0.5) speed = 0;
                }
                if (g.next().kind() == Next.Kind.FORK && Math.hypot(g.aim().x() - x, g.aim().z() - z) < 6) into();
                if (!tick(speed, at)) return;
                if (g.next().kind() == Next.Kind.CAMP || g.next().patient() && g.next().kind() == Next.Kind.INSIDE) return;
            }
        }

        /** Before a fork he reads the cards and walks into one of its ways. */
        private void into() {
            int leg = g.next().clearing(), w = dice.nextInt(r.ways(leg));
            for (double s = r.parting(leg) - 2; ; s += SPEED * DT) {
                Route.Pose p = r.at(s + 1.5, w);
                look(p.x(), p.z());
                out = g.tick(x, 100, z, yaw, 0, true, DT);
                if (out.way() >= 0) return;
                assertTrue(s < r.parting(leg) + 30, "way " + w + " is never taken");
                x += -Math.sin(yaw) * SPEED * DT;
                z += -Math.cos(yaw) * SPEED * DT;
                time += DT;
            }
        }

        /** The camp's hours, and a place's things: something is done where he is. False when nothing is left to do here. */
        boolean works() {
            if (j.step() == Journey.Step.NIGHT) {
                if (j.night().free().isEmpty()) return false;
                Journey.Sleeper s = j.night().free().getFirst();
                if (dice.nextInt(3) == 0) for (Journey.Station st : j.night().stations()) {
                    if (st.task() == Journey.Task.WATCH && st.open()) {
                        j.send(s.seat(), Journey.Task.WATCH);
                        return true;
                    }
                }
                j.sleep(s.seat());
                return true;
            }
            if (j.step() != Journey.Step.PLACE) return false;
            if (j.place().choosesWay()) {
                j.wayUp(dice.nextBoolean());
                return true;
            }
            for (Journey.Thing t : j.place().things()) if (t.may() && !t.open() && dice.nextInt(4) > 0) {
                j.touch(t.id(), 2);
                return true;
            }
            return false;
        }
    }

    /** From the gate to the second morning's first stop, and in the long run to the land's end. */
    private static Walker day(long seed, Route road, Wrong[] wrongs, int until, boolean learns) {
        Walker w = new Walker(seed, road, learns);
        while (true) {
            if (w.j.step() == Journey.Step.OVER || w.j.where().passed() >= until) return w;
            Next n = w.onward();
            if (n == null || w.j.where().passed() >= until) return w;
            Wrong e = wrongs[w.steps % wrongs.length];
            String at = "seed " + seed + ", step " + ++w.steps + ", " + n.kind() + " at clearing " + n.clearing() + ", " + e;
            if (w.steps > 260) throw new AssertionError("a day that never ends: " + at);
            w.out = null;
            if (!w.errs(e, at)) continue;
            w.obeys(at);
            if (n.kind() == Next.Kind.CAMP || n.kind() == Next.Kind.INSIDE) {
                while (w.g.next().kind() == n.kind() && w.works()) if (w.j.step() == Journey.Step.NIGHT || w.j.step() == Journey.Step.PLACE) w.stand();
                if (w.j.step() == Journey.Step.PLACE && w.g.next().kind() == Next.Kind.INSIDE) w.j.leave();       // he walks on without a look
            }
        }
    }

    @Test
    void whateverHeDoesWrongFirstTheScreenBringsHimThere() {
        Route road = road();
        Set<Next.Kind> kinds = EnumSet.noneOf(Next.Kind.class);
        Set<String> lines = new TreeSet<>();
        int pushes = 0, back = 0, calls = 0, talked = 0, wentOn = 0;
        double furthest = 0;
        for (Wrong e : Wrong.values()) for (long seed = 1; seed <= SEEDS; seed++) {
            Walker w = day(seed, road, new Wrong[]{e}, Stops.LAND, seed > 1);
            talked += w.talked;
            wentOn += w.wentOn;
            kinds.addAll(w.walked.keySet());
            lines.addAll(w.lines);
            pushes += w.pushes;
            back += w.setBack;
            calls += w.calls;
            furthest = Math.max(furthest, w.furthest);
        }
        kinds.add(Next.Kind.QUIET);                             // an ambush is the road's rare luck: the test after the next has it
        assertEquals(EnumSet.allOf(Next.Kind.class), kinds, "every kind of step was walked");
        assertTrue(pushes > 20 && back > 0 && calls > 20, pushes + " pushes, set back " + back + " times, called " + calls + " times");
        assertTrue(talked > 20 && wentOn > 3, "talked to " + talked + " who waited for him, went on without them " + wentOn + " times");
        System.out.println("DayTest: " + talked + " of the band had something to show and were walked up to; " + wentOn + " times he walked on, and they were asked in a row");
        System.out.println("DayTest: " + SEEDS * Wrong.values().length + " lands walked, " + pushes + " pushes, set back " + back + " times, never more than " + String.format("%.1f", furthest) + " blocks past what waits, called " + calls + " times; " + lines.size() + " lines: " + lines);
    }

    @Test
    void aWholeLandIsWalkedByOneWhoErrsAtEveryStep() {
        Route road = road();
        for (long seed = 11; seed < 11 + SEEDS; seed++) {
            Walker w = day(seed, road, new Wrong[]{Wrong.PAST, Wrong.BACK, Wrong.OFF, Wrong.STANDS, Wrong.PAST}, Stops.LAND, true);
            assertTrue(w.j.where().passed() >= Stops.LAND || w.j.step() == Journey.Step.OVER, "he came to " + w.j.where());
        }
    }

    /** The same on roads found in lands, which bend as their hills want it. */
    @Test
    void onRoadsFoundInLandsToo() {
        int walked = 0;
        for (long land = 1; land <= 3; land++) {
            Trail t = TestLand.road(land);
            if (t == null) continue;
            walked++;
            Route road = Route.of(t, t.stops.size());
            for (Wrong e : new Wrong[]{Wrong.PAST, Wrong.BACK, Wrong.OFF}) day(land, road, new Wrong[]{e, Wrong.STANDS}, Stops.LAND, e != Wrong.OFF);
        }
        assertTrue(walked >= 2, "only " + walked + " lands had a road");
        System.out.println("DayTest: " + walked + " roads found in lands, each walked three times");
    }

    /** Who goes round the quiet road through the woods is met all the same, before he is past it. */
    @Test
    void nobodyGoesRoundAnAmbush() {
        for (double off : new double[]{0, 7, 12, 20, 30}) {
            Guide g = new Guide();
            g.road(road());
            g.step(new Next(Next.Kind.QUIET, 5, "The road", "The road is", "quiet", "Walk on. The road is too quiet.", "Walk on. The road is too quiet.", 20, 12, false), 0);
            Route r = g.road();
            boolean met = false;
            for (double s = r.steps(4); s < r.steps(5) + 12 && !met; s += SPEED * DT) {
                Route.Pose p = r.at(s, 0);
                met = g.tick(p.x() - p.dz() * off, 100, p.z() + p.dx() * off, 0, 0, true, DT).there();
                assertTrue(met || s < r.steps(5) + 6, off + " blocks off the road he walks by them");
            }
            assertTrue(met);
        }
    }

    // ------------------------------------------------------------------------------------------------ the parts of it

    private static Guide at(Next.Kind k) {
        Guide g = new Guide();
        g.road(road());
        g.step(new Next(k, 4, "The fire", "The fire is", "fire", "Night falls. Go to the fire.", "Night falls. Go to the fire.", 9, 0, false), 0);
        return g;
    }

    /** A tall light far off, seen by a camera that looks up or down: the mark stands where the light crosses the marks' row. */
    @Test
    void theMarkStandsOverTheLightItselfWhereverOneLooks() {
        double half = Math.tan(Math.toRadians(Guide.LENS / 2));
        for (double pitch = -0.9; pitch <= 0.5; pitch += 0.1) for (double b = -1.0; b <= 1.0; b += 0.1) {
            double best = 1e9, x = 0;
            for (double h = -40; h < 900; h += 0.1) {
                double e = Math.atan2(h, 60), cx = Math.cos(e) * Math.sin(b), f = Math.cos(e) * Math.cos(b), up = Math.sin(e);
                double deep = f * Math.cos(pitch) + up * Math.sin(pitch), v = up * Math.cos(pitch) - f * Math.sin(pitch);
                if (deep < 0.05) continue;
                double row = Guide.HIGH / 2 - v / deep / half * Guide.HIGH / 2;
                if (Math.abs(row - Guide.ROW) < best) {
                    best = Math.abs(row - Guide.ROW);
                    x = Guide.WIDE / 2 + cx / deep / half * Guide.HIGH / 2;
                }
            }
            if (best > 1 || x < Guide.EDGE || x > Guide.WIDE - Guide.EDGE) continue;
            assertEquals(x, Guide.across(b, pitch), 1.5, "looking " + Math.round(Math.toDegrees(pitch)) + " degrees up, " + Math.round(Math.toDegrees(b)) + " to the side");
        }
    }

    @Test
    void theMarkSlidesWithTheTurnAndSitsAtTheEndHeMustTurnTo() {
        Guide g = at(Next.Kind.FIRE);
        Route r = g.road();
        double x = r.stop(3).x(), z = r.stop(3).z(), to = Math.atan2(-(g.aim().x() - x), -(g.aim().z() - z)), last = -1;
        for (int d = 55; d >= -55; d -= 5) {                    // he turns from left of it to right of it: it slides from right to left
            Guide.Mark m = g.tick(x, 100, z, to + Math.toRadians(d), 0, false, DT).mark();
            assertEquals(0, m.side(), d + " degrees off it is on the screen");
            if (last >= 0) assertTrue(m.x() < last, "it slides against his turn");
            last = m.x();
        }
        assertEquals(Guide.WIDE / 2, g.tick(x, 100, z, to, 0, false, DT).mark().x(), 1e-6);
        for (int d : new int[]{75, 90, 120, 150}) {
            assertEquals(1, at(Next.Kind.FIRE).tick(x, 100, z, to + Math.toRadians(d), 0, false, DT).mark().side(), d + " degrees left of it: turn right");
            assertEquals(-1, at(Next.Kind.FIRE).tick(x, 100, z, to - Math.toRadians(d), 0, false, DT).mark().side(), d + " degrees right of it: turn left");
        }
        int jumps = 0, side = 0;                                // dead behind him it does not dance from end to end
        for (int i = 0; i < 200; i++) {
            int now = g.tick(x, 100, z, to + Math.PI + 0.1 * Math.sin(i), 0, false, DT).mark().side();
            if (side != 0 && now != side) jumps++;
            side = now;
        }
        assertEquals(0, jumps);
        Guide.Mark m = g.tick(x, 100, z, to, 0, false, DT).mark();
        assertEquals("The fire: " + m.steps() + " steps", m.text());
        assertEquals(r.steps(4) - r.steps(3), m.steps(), 1.5, "steps are blocks of the road");
    }

    @Test
    void theBandCallsAfterTwentySecondsAndNotTwiceAMinute() {
        Guide g = at(Next.Kind.FIRE);
        Route.Stop s = g.road().stop(3);
        List<Double> calls = new ArrayList<>();
        for (int i = 0; i < 200 / DT; i++) if (g.tick(s.x(), 100, s.z(), -Math.PI / 2, 0, false, DT).call() != null) calls.add(i * DT);
        assertEquals(Guide.LOST, calls.getFirst(), 0.2);
        for (int i = 1; i < calls.size(); i++) assertTrue(calls.get(i) - calls.get(i - 1) >= Guide.AGAIN - 0.1, calls.toString());
        assertTrue(calls.size() >= 3, calls.toString());
        g = at(Next.Kind.FIRE);                                 // who walks there is never called
        Route r = g.road();
        for (double at = r.steps(3); at < r.steps(4) - 10; at += SPEED * DT / 4) {
            Route.Pose p = r.at(at, 0);
            assertNull(g.tick(p.x(), 100, p.z(), 0, 0, true, DT).call(), "he is on his way");
        }
    }

    @Test
    void whatWaitsIsHeardTheLouderAndTheOftenerTheNearerHeComes() {
        for (double d = 5; d < 100; d++) assertTrue(Guide.loud(d) >= Guide.loud(d + 1) && Guide.loud(d) <= 1 && Guide.loud(d) > 0.1);
        assertTrue(Guide.loud(10) > 3 * Guide.loud(60));
        double[] times = new double[2];
        for (int k = 0; k < 2; k++) {
            Guide g = at(Next.Kind.FIRE);
            Route.Pose p = g.road().at(g.aimSteps() - (k == 0 ? 55 : 14), 0);
            int n = 0;
            for (int i = 0; i < 60 / DT; i++) if (g.tick(p.x() + 0.01 * (i % 2), 100, p.z(), 0, 0, true, DT).chime() > 0) n++;
            times[k] = 60.0 / n;
        }
        assertTrue(times[1] < times[0] * 0.75, "every " + times[1] + " s near, every " + times[0] + " s far");
    }

    /** The small lights wake one after another along the road, toward what waits, whichever way that is. */
    @Test
    void theLightsRunTowardWhatWaits() {
        for (boolean ahead : new boolean[]{true, false}) {
            Guide g = at(Next.Kind.FIRE);
            Route r = g.road();
            Route.Pose p = r.at(g.aimSteps() + (ahead ? -44 : 11.5), 0);
            double last = Double.NaN;
            int woke = 0, on = 0;
            for (int i = 0; i < 4 / DT; i++) {
                Trailing.Point w = g.tick(p.x(), 100, p.z(), 0, 0, true, DT).wisp();
                if (w == null) continue;
                Route.On o = r.on(w.x(), w.z(), 2, 5);
                assertTrue(o.off() < 3.2, "a light " + o.off() + " off the road");
                if (!Double.isNaN(last) && (o.steps() > last) == ahead) on++;
                last = o.steps();
                woke++;
            }
            assertTrue(woke >= (ahead ? 7 : 2) && on >= (woke - 1) * 0.6, woke + " lights, " + on + " of them farther on");
        }
    }

    @Test
    void theBandGoesAheadOfHimWaitsAndComesBackForHim() {
        Guide g = at(Next.Kind.FIRE);
        Route r = g.road();
        Leading lead = new Leading();
        double me = r.steps(3);
        for (double s = me; s < g.aimSteps() - 14; s += SPEED * DT) {
            Route.Pose p = r.at(s, 0);
            g.tick(p.x(), 100, p.z(), 0, 0, true, DT);
            assertTrue(lead.leads(g));
            for (int k = 0; k < 3; k++) {
                Route.Pose b = lead.place(g, k);
                double on = r.on(b.x(), b.z(), 2, 5).steps() - s;
                assertTrue(on > 1.5 && on < 10, "the " + k + "th goes " + on + " steps before him");
                for (int m = 0; m < k; m++) assertTrue(Math.hypot(b.x() - lead.place(g, m).x(), b.z() - lead.place(g, m).z()) > 0.9, "two go in one another");
            }
            me = s;
        }
        Route.Pose stood = lead.place(g, 0);
        for (double s = me; s > me - 8; s -= SPEED * DT) {              // he turns back: they stand and look after him
            Route.Pose p = r.at(s, 0);
            g.tick(p.x(), 100, p.z(), 0, 0, true, DT);
            assertEquals(stood, lead.place(g, 0), "they do not follow him the wrong way");
        }
        Route.Pose p = r.at(me - 25, 0);
        g.tick(p.x(), 100, p.z(), 0, 0, true, DT);
        assertTrue(r.on(lead.place(g, 0).x(), lead.place(g, 0).z(), 2, 5).steps() < me - 10, "far behind, they come back for him");
        assertFalse(lead.home(g));
        p = r.at(g.aimSteps() - 20, 0);
        g.tick(p.x(), 100, p.z(), 0, 0, true, DT);
        assertTrue(lead.home(g), "near the fire they go and sit down");
    }

    /** Before enemies they stop out of their sight, and once he is past them they are behind him again. */
    @Test
    void theBandNeverWalksIntoThePack() {
        Guide g = new Guide();
        g.road(road());
        g.step(new Next(Next.Kind.FOES, 5, "3 on the road", "They are", "blades", "Walk on: something moves ahead.", "They sleep. Creep up and strike first.", 26, 17, false), 0);
        Leading lead = new Leading();
        Route r = g.road();
        for (double s = r.steps(4); s < g.aimSteps(); s += SPEED * DT) {
            Route.Pose p = r.at(s, 0);
            g.tick(p.x(), 100, p.z(), 0, 0, true, DT);
            if (!lead.leads(g)) {
                assertTrue(s > g.aimSteps() - 18, "they stop leading at " + (g.aimSteps() - s));
                return;
            }
            for (int k = 0; k < 3; k++) assertTrue(g.aimSteps() - r.on(lead.place(g, k).x(), lead.place(g, k).z(), 4, 6).steps() > 15.5, "within their sight");
        }
        throw new AssertionError("they led him all the way in");
    }

    /** Taken far off by something that is not his feet (a death and the gate again, a command): the band is told to find him. */
    @Test
    void whoIsTakenAwayIsFound() {
        Guide g = new Guide();
        g.road(road());
        g.step(new Next(Next.Kind.MEET, 9, "The Old Seam", "The Old Seam is", "place", "Walk on: an old mine lies ahead.", "Go in and look round.", 16, 5, false), 0);
        Route r = g.road();
        assertTrue(g.tick(r.stop(0).x(), 100, r.stop(0).z(), 0, 0, true, DT).carried());
        assertFalse(g.tick(r.stop(8).x(), 100, r.stop(8).z(), 0, 0, true, DT).carried());
    }

    /** The land's second half is still being found when he comes to the end of the first: he is told to wait, held there, and led on when it is there. */
    @Test
    void aRoadThatIsStillBeingFoundSaysSo() {
        Route whole = road();
        List<Route.Stop> stops = new ArrayList<>();
        for (int i = 0; i < 5; i++) stops.add(whole.stop(i));
        List<List<List<Trailing.Point>>> legs = new ArrayList<>();
        for (int i = 0; i < 4; i++) legs.add(List.of(List.of()));
        Route half = new Route(stops, legs);
        Guide g = new Guide();
        g.road(half);
        g.step(new Next(Next.Kind.FOES, 5, "3 on the road", "They are", "blades", "Walk on: something moves ahead.", "One is on watch. Come from behind.", 26, 17, false), 0);
        Guide.Out o = g.tick(stops.get(3).x(), 100, stops.get(3).z(), 0, 0, true, DT);
        assertEquals("Wait here. The road is still growing.", o.line());
        assertNotNull(o.mark());
        assertFalse(o.light());
        g.road(whole);
        assertEquals("Walk on: something moves ahead.", g.tick(stops.get(4).x(), 100, stops.get(4).z(), 0, 0, true, DT).line());
        assertEquals(whole.steps(5), g.aimSteps(), 0.5);
    }

    /** Every line a journey can say, over many journeys. */
    @Test
    void noLineHasMoreThanEightWords() {
        Set<String> all = new TreeSet<>();
        for (long seed = 1; seed <= 25; seed++) {
            Walker w = new Walker(seed, road());
            for (int i = 0; i < 400; i++) {
                Next n = w.onward();
                if (n == null) break;
                all.addAll(List.of(n.far(), n.near(), n.shut(true), n.shut(false), n.call(0, false), n.call(-1, false), n.call(1, false), n.call(0, true)));
                assertTrue(n.what().length() <= 22, "the mark's name is long: " + n.what());
                switch (n.kind()) {
                    case FOES, QUIET -> w.j.arrive(w.j.ahead().may().getFirst(), -1, -1);
                    case MEET -> w.j.arrive();
                    case FORK -> w.j.take(w.dice.nextInt(w.j.fork().ways().size()));
                    case FIRE -> w.atFire = true;
                    case DAWN -> w.j.dawn();
                    default -> {
                        if (!w.works() && w.j.step() == Journey.Step.PLACE) w.j.leave();
                    }
                }
            }
        }
        List<String> ten = dev.fragment.rpg.stage.Story.defaults().heroes().stream().map(dev.fragment.rpg.stage.Story.Hero::name).toList();
        for (String a : ten) for (String b : ten) for (boolean night : new boolean[]{false, true}) for (List<String> who : List.of(List.<String>of(), List.of(a), List.of(a, b), List.of(a, b, "Otto"))) {
            Next n = Next.learn(3, who, who.size() == 1 ? night ? "him" : null : null, night, true, "lantern");
            all.addAll(List.of(n.far(), n.near(), n.shut(true), n.shut(false), n.call(0, false), n.call(1, true)));
        }
        for (String s : all) {
            assertTrue(Next.words(s) <= Next.WORDS, Next.words(s) + " words: " + s);
            assertTrue(s.length() <= 52, s.length() + " letters: " + s);
        }
        System.out.println("DayTest: " + all.size() + " lines in 25 journeys, the longest " + all.stream().mapToInt(String::length).max().orElse(0) + " letters");
    }
}
