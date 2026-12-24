package dev.fragment.rpg.foot;

import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Random;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Those who have something to show him come round before his eyes (Fan). */
class FanTest {
    /** How far a place is, and at what angle from where he looks, right above 0. */
    private static double[] seen(double x, double z, double yaw, double[] p) {
        return new double[]{Math.hypot(p[0] - x, p[1] - z), Math.toDegrees(Guide.bearing(x, z, yaw, p[0], p[1]))};
    }

    /** As a fight's two ranks leave them, all at his elbow: each has a place before him, a few steps off, from left to right as they stood. */
    @Test
    void theyComeRoundBeforeHim() {
        for (int turn = 0; turn < 12; turn++) {
            double yaw = turn * Math.PI / 6, fx = -Math.sin(yaw), fz = -Math.cos(yaw), x = 40, z = -7;
            List<double[]> at = List.of(new double[]{x - fx * 1.5 - fz * 2.6, z - fz * 1.5 + fx * 2.6}, new double[]{x + fx * 0.6 + fz * 2.6, z + fz * 0.6 - fx * 2.6}, new double[]{x - fx * 2, z - fz * 2});
            List<double[]> to = Fan.places(x, z, yaw, at, (a, b) -> true);
            double[] right = seen(x, z, yaw, to.get(0)), left = seen(x, z, yaw, to.get(1)), middle = seen(x, z, yaw, to.get(2));
            assertEquals(42, right[1], 0.01);
            assertEquals(-42, left[1], 0.01);
            assertEquals(0, middle[1], 0.01);
            for (double[] p : List.of(right, left, middle)) assertEquals(4.8, p[0], 0.01);
        }
    }

    @Test
    void whoStandsWellStaysAndWhoIsFarOffComes() {
        List<double[]> at = List.of(new double[]{5, 0}, new double[]{0, 30}, new double[]{1, 1});
        List<double[]> to = Fan.places(0, 0, 0, at, (a, b) -> true);
        assertSame(at.get(0), to.get(0));
        for (int i = 1; i < 3; i++) {
            double[] p = seen(0, 0, 0, to.get(i));
            assertTrue(Math.abs(p[1]) < 60 && p[0] > 3.6 && p[0] < 5, p[0] + " at " + p[1]);
        }
    }

    /** Water, a wall, a cliff: another place beside it; and where nothing will do they stay where they are. Nobody ever stands in another. */
    @Test
    void theGroundHasItsSay() {
        Random r = new Random(5);
        int moved = 0;
        for (int i = 0; i < 400; i++) {
            double yaw = r.nextDouble() * 7, bad = r.nextDouble() * 6 - 3, wide = r.nextDouble() * 4;
            List<double[]> at = List.of(new double[]{r.nextGaussian() * 2, 2 + r.nextDouble()}, new double[]{-2 - r.nextDouble(), r.nextGaussian()}, new double[]{14, r.nextGaussian() * 3});
            Fan.Ground g = (a, b) -> Math.abs(a - bad) > wide / 2;
            List<double[]> to = Fan.places(0, 0, yaw, at, g);
            for (int k = 0; k < 3; k++) {
                if (to.get(k) == at.get(k)) continue;
                moved++;
                assertTrue(g.stands(to.get(k)[0], to.get(k)[1]));
                for (int m = 0; m < 3; m++) if (m != k && to.get(m) != at.get(m)) assertTrue(Math.hypot(to.get(k)[0] - to.get(m)[0], to.get(k)[1] - to.get(m)[1]) >= Fan.ROOM);
            }
        }
        assertTrue(moved > 700, "moved " + moved);
        List<double[]> at = List.of(new double[]{1, 1}), to = Fan.places(0, 0, 0, at, (a, b) -> false);
        assertSame(at.get(0), to.get(0));
    }
}
