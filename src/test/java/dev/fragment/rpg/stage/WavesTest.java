package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** What runs along the ground (Dec 24): it is at each body when its blow lands, it never asks too much of a machine, and it hides nobody of its own side. */
class WavesTest {
    private static final Waves WAVES = Waves.load();
    private static final Set<String> WAYS = Set.of("wall", "jumps", "whirls", "files", "round", "closes", "here and there");
    private static final Stage.Size WOLF = new Stage.Size(1.5, 1.69, 0.49, 1.76), TRORK = new Stage.Size(0.84, 0.21, 0.85, 2.31), HERO = new Stage.Size(0.23, 0.2, 0.39, 1.89), GREAT = new Stage.Size(1.62, 0.69, 2.28, 4.67);

    private static List<Stage.Seat> side(Random r, boolean enemies) {
        List<Stage.Seat> out = new ArrayList<>();
        int many = 1 + r.nextInt(enemies ? 5 : 4);
        for (int i = 0; i < many; i++) {
            double f = (i < 2 || i == 4 ? 3.2 : 5.6) + r.nextDouble() * 1.6, across = -2.2 + 2.2 * (i % 2 == 0 ? i / 2 : i) + r.nextDouble() * 0.6;
            Stage.Size size = enemies ? List.of(WOLF, TRORK, GREAT).get(r.nextInt(many > 2 ? 2 : 3)) : HERO;
            out.add(new Stage.Seat(enemies ? f : -f, across, size, enemies));
        }
        return out;
    }

    @Test
    void everyLookHasAWayAndNoWaveAsksTooMuch() {
        assertTrue(WAVES.looks().size() >= 10);
        for (Waves.Look l : WAVES.looks().values()) {
            assertTrue(WAYS.contains(l.way()), l.word() + " goes " + l.way());
            assertTrue(l.most() <= 24 && l.most() * l.nodes() <= 900, l.word() + ": " + l.most() + " cells of " + l.nodes() + " nodes");
            assertTrue(l.heart() == null || WAVES.looks().containsKey(l.heart()), l.word());
            assertTrue(l.ms() >= 1000 && l.ms() <= 1800, l.word() + " lives " + l.ms() + " ms");
        }
        for (String move : WAVES.moves().keySet()) assertNotNull(WAVES.of(null, move, null), move);
        for (String element : List.of("fire", "ice", "earth", "wind", "arcane", "light")) assertEquals(element, WAVES.of(null, "Somebody's", element).word());
        assertNull(WAVES.of(null, "Somebody's", "plain"));
        assertEquals("void", WAVES.of("void", "Arrow Rain", "fire").word(), "what a form names comes first");
        assertEquals("arrows", WAVES.of(null, "Arrow Rain", "plain").word());
    }

    /** Fights at random, both ways round, whatever runs: how many cells, where they lie, and when it is at whom it strikes. */
    @Test
    void aWaveIsAtEachBodyWhenItsBlowLands() {
        Random r = new Random(24);
        for (int n = 0; n < 400; n++) {
            boolean enemies = r.nextBoolean();
            List<Stage.Seat> to = side(r, enemies);
            int way = enemies ? 1 : -1, first = 300 + r.nextInt(400), last = first + r.nextInt(800);
            double[] from = {way * -5.2, -1.5 + 3 * r.nextDouble()};
            double clear = way * -2.9;
            for (Waves.Look l : WAVES.looks().values()) {
                if (l.word().equals("blast") || l.word().equals("hole")) continue;
                for (String word : List.of(Waves.RUNS, Waves.DROPS)) {
                    List<Waves.Cell> cells = WAVES.cells(l, word, from, clear, to, first, last, false, 10_000);
                    String what = l.word() + " " + word + " at " + to;
                    assertFalse(cells.isEmpty(), what);
                    assertTrue(cells.size() <= l.most(), what + ": " + cells.size() + " cells");
                    int nodes = cells.stream().mapToInt(c -> c.look().nodes()).sum();
                    assertTrue(nodes <= 900 + 30, what + ": " + nodes + " nodes");
                    long before = 0;
                    for (Waves.Cell c : cells) {
                        assertTrue(c.at() >= 10_000 && c.at() >= before, what + ": they come in their order, none before the cue");
                        before = c.at();
                        assertEquals(!enemies, c.back(), what);
                        assertTrue(c.at() - 10_000 <= last + 700, what + ": the last sets out " + (c.at() - 10_000) + " ms after the cue, its last blow lands at " + last);
                        if (way * c.f() < way * clear + 0.4 && c.goes() == null) assertTrue(c.size() <= 0.8, what + ": it stands " + c.size() + " high among its own side");
                    }
                    if (word.equals(Waves.DROPS) || l.way().equals("round") || l.way().equals("closes")) continue;       // these are about all of them at once
                    for (Stage.Seat s : to) {
                        double best = 1e9;
                        for (Waves.Cell c : cells) {
                            for (long t = c.at() + l.lead(); t <= c.at() + l.lead() + (c.goes() == null ? 0 : (long) c.goes()[3]); t += 25) {
                                double[] at = c.where(t);
                                double df = Math.max(0, Math.max(s.f0() - at[0], at[0] - s.f1())), dr = Math.max(0, Math.max(s.r0() - at[1], at[1] - s.r1()));
                                if (t - 10_000 >= first - 130 && t - 10_000 <= last + 330) best = Math.min(best, Math.hypot(df, dr));
                            }
                        }
                        assertTrue(best < 1.4, what + ": nothing of it comes nearer than " + best + " to " + s + " while its blows land");
                    }
                }
            }
        }
    }

    @Test
    void forAPlayerWithMotionReducedItIsLessAndLower() {
        List<Stage.Seat> to = List.of(new Stage.Seat(3.6, -1.6, TRORK, true), new Stage.Seat(4.2, 2.0, WOLF, true), new Stage.Seat(7.2, 0.4, TRORK, true));
        for (Waves.Look l : WAVES.looks().values()) {
            List<Waves.Cell> full = WAVES.cells(l, Waves.RUNS, new double[]{-5, 0}, -3, to, 450, 780, false, 0), calm = WAVES.cells(l, Waves.RUNS, new double[]{-5, 0}, -3, to, 450, 780, true, 0);
            assertTrue(calm.size() <= full.size(), l.word());
            assertTrue(calm.stream().mapToDouble(Waves.Cell::size).max().orElse(0) < full.stream().mapToDouble(Waves.Cell::size).max().orElse(0), l.word());
        }
    }

    /** What travels sets out where it is laid and ends where it is to; it never leaps. */
    @Test
    void whatTravelsGoesThereItself() {
        Waves.Look wind = WAVES.looks().get("wind");
        List<Stage.Seat> to = List.of(new Stage.Seat(3.6, -1.6, TRORK, true), new Stage.Seat(7.2, 2.0, WOLF, true));
        for (Waves.Cell c : WAVES.cells(wind, Waves.RUNS, new double[]{-5, 0}, -3, to, 450, 780, false, 0)) {
            assertNotNull(c.goes());
            double[] was = c.where(c.at());
            assertEquals(c.f(), was[0], 1e-9);
            for (long t = c.at(); t <= c.until(); t += 50) {
                double[] is = c.where(t);
                assertTrue(Math.hypot(is[0] - was[0], is[1] - was[1]) < 1.9, "it leaps " + Math.hypot(is[0] - was[0], is[1] - was[1]) + " in a tick");
                was = is;
            }
            assertEquals(c.goes()[0], was[0], 1e-6);
            assertEquals(c.goes()[1], was[1], 1e-6);
        }
    }

    /** Every creature goes in something, and what is named in the data is a creature. */
    @Test
    void whoeverFallsBreaksIntoWhatItWasMadeOf() {
        dev.fragment.rpg.rules.RulesData d = dev.fragment.rpg.rules.RulesData.defaults();
        assertTrue(WAVES.gone().containsKey(Waves.DUST));
        for (Waves.Look l : WAVES.gone().values()) assertTrue(l.ms() >= 900 && l.ms() <= 1300 && l.nodes() <= 60, l.word() + " " + l.ms() + " ms, " + l.nodes() + " nodes");
        java.util.Map<String, String> into = new java.util.TreeMap<>();
        for (String name : java.util.List.of("Skeleton Archer", "Root Spirit", "Void Larva", "Magma Toad", "Wolf")) {
            Waves.Cell c = WAVES.goes(name, new Stage.Seat(4, 1, WOLF, true), 700);
            into.put(name, c.look().word());
            assertEquals(700, c.at());
            assertTrue(c.size() >= 0.6 && c.size() <= 2, name);
            assertFalse(c.back());
        }
        assertEquals("{Magma Toad=ember, Root Spirit=wood, Skeleton Archer=bone, Void Larva=void, Wolf=dust}", into.toString());
    }
}
