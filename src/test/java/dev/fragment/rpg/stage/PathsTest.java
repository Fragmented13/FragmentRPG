package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

/** The ways of what flies and of bodies that are thrown (Paths): each starts where it should, ends where it should, and makes no jump on the way. */
class PathsTest {
    private static final double[] HERO = {-4, 0.5, 1.1}, FOE = {5, -1, 0.9};

    private static double gap(double[] a, double[] b) {
        return Math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]));
    }

    @Test
    void whatIsShotGetsThereAndMakesNoJump() {
        for (String way : Paths.SHOTS) {
            for (int nth = 0; nth < 6; nth++) {
                double most = Paths.flies(way);
                double[] was = Paths.shot(way, HERO, FOE, 0, nth);
                if (!way.equals("sky")) assertTrue(gap(was, HERO) < 0.01, way + " starts at " + java.util.Arrays.toString(was));
                else assertTrue(was[2] >= Paths.SKY - 0.01, "out of the sky");
                for (int i = 1; i <= 100; i++) {
                    double[] at = Paths.shot(way, HERO, FOE, most * i / 100, nth);
                    assertTrue(gap(at, was) < 0.75, way + " jumps " + gap(at, was) + " blocks at " + i + "%");
                    assertTrue(at[2] > -0.05, way + " flies under the ground");
                    was = at;
                }
                double[] there = Paths.shot(way, HERO, FOE, 1, nth);
                double off = switch (way) {
                    case "up" -> 0;                         // it goes nowhere near
                    case "over" -> Math.abs(gap(there, FOE) - 1.0);
                    case "sky" -> gap(there, FOE) - 0.34 * 3;
                    default -> gap(there, FOE);
                };
                assertTrue(off < 0.02, way + " misses its mark by " + off);
            }
        }
        assertTrue(Paths.shot("over", HERO, FOE, Paths.flies("over"), 0)[2] < 0.3, "it stands in the ground behind");
        assertTrue(Paths.shot("over", HERO, FOE, Paths.flies("over"), 0)[0] > FOE[0] + 2, "behind it");
        double side = 0;
        for (int i = 0; i <= 20; i++) side = Math.max(side, Paths.shot("back", FOE, HERO, i / 20.0, 0)[0]);
        assertTrue(side > FOE[0] + 0.5, "what comes back first goes round behind the last one: " + side);
    }

    @Test
    void aBodyGoesItsWay() {
        double[] seat = {5, -1, 0}, tank = {-2, 0, 0};
        for (String way : Paths.WAYS) {
            double size = way.equals("lifted") ? 1.5 : 1;
            double[] a = way.equals("drops") ? new double[]{5, -1, 1.5} : way.equals("walks") || way.equals("free") || way.equals("back") ? new double[]{8, 1, 0} : seat;
            double[] b = way.equals("thrown") || way.equals("dragged") || way.equals("steps") ? new double[]{8, -1, 0} : way.equals("knockback") ? new double[]{5.5, -1, 0}
                    : way.equals("leap") ? new double[]{-1, 0, 0} : Paths.end(way, a, seat, tank, true, size);
            double[] first = Paths.body(way, a, b, 0, size), last = Paths.body(way, a, b, 1, size);
            assertArrayEquals(a, new double[]{first[0], first[1], first[2]}, 1e-6, way + " starts where it stands");
            if (Paths.returns(way)) assertArrayEquals(a, new double[]{last[0], last[1], last[2]}, 1e-6, way + " ends where it began");
            else assertArrayEquals(b, new double[]{last[0], last[1], last[2]}, 1e-6, way + " ends where it goes");
            double[] was = first;
            for (int i = 1; i <= 60; i++) {
                double[] at = Paths.body(way, a, b, i / 60.0, size);
                assertTrue(gap(at, was) < 1.0, way + " jumps " + gap(at, was) + " blocks");
                if (!way.equals("sinks") && !way.equals("swallowed")) assertTrue(at[2] >= -1e-9, way + " goes under the ground");
                was = at;
            }
        }
        assertTrue(Paths.body("thrown", seat, new double[]{8, -1, 0}, 0.5, 1)[2] > 2, "it flies over their heads");
        assertTrue(Paths.body("sinks", seat, seat, 0.4, 1)[2] < -1.2, "to the shoulders");
        assertEquals(5 + 2.6, Paths.end("behind", tank, tank, seat, false, 1)[0], 1e-9, "behind them, as he faces");
        assertEquals(-2 + 1.15, Paths.end("held", seat, seat, tank, true, 1)[0], 1e-9, "before him, between him and its own side");
        assertTrue(Paths.end("flees", seat, seat, null, true, 1)[0] > seat[0] + 5, "off behind its own side");
    }
}
