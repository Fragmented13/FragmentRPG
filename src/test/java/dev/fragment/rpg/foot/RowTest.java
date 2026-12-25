package dev.fragment.rpg.foot;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The band before the last gate: whatever way they came, the eye sees all four, side by side. */
class RowTest {
    @Test
    void theEyeSeesAllOfThemSideBySide() {
        Random r = new Random(5);
        for (int n = 0; n < 300; n++) {
            double ex = r.nextDouble() * 40, ez = r.nextDouble() * 40, a = r.nextDouble() * 7;
            List<double[]> at = new ArrayList<>();
            for (int k = 0; k < 4; k++) at.add(new double[]{ex + Math.cos(a) * 7 + r.nextGaussian(), ez + Math.sin(a) * 7 + r.nextGaussian()});
            List<double[]> to = Row.before(ex, ez, at, (x, z) -> true);
            double mx = 0, mz = 0;
            for (double[] p : at) {
                mx += p[0] / 4;
                mz += p[1] / 4;
            }
            double m = Math.atan2(mz - ez, mx - ex);
            List<Double> seen = new ArrayList<>();
            for (int k = 0; k < 4; k++) {
                double[] p = to.get(k);
                double far = Math.hypot(p[0] - ex, p[1] - ez), b = Math.IEEEremainder(Math.atan2(p[1] - ez, p[0] - ex) - m, 2 * Math.PI);
                assertTrue(Math.hypot(p[0] - mx, p[1] - mz) < 2.2, "one is sent away");
                assertTrue(far > 3, "one stands at the lens");
                seen.add(b);
                for (int j = 0; j < k; j++) {
                    assertTrue(Math.hypot(p[0] - to.get(j)[0], p[1] - to.get(j)[1]) > 1.2, "two stand in one another");
                    assertTrue(Math.abs(b - seen.get(j)) * far > 1.1, "one hides another");
                    // who stood farther to the right stands farther to the right
                    double was = side(at.get(k), at.get(j), ex, ez, mx, mz), is = side(to.get(k), to.get(j), ex, ez, mx, mz);
                    assertTrue(was * is >= 0, "two have changed places");
                }
            }
        }
    }

    private static double side(double[] p, double[] q, double ex, double ez, double mx, double mz) {
        return -(p[0] - q[0]) * (mz - ez) + (p[1] - q[1]) * (mx - ex);
    }

    @Test
    void whereThereIsNoGroundForItTheyStayWhereTheyAre() {
        List<double[]> at = List.of(new double[]{5, 0}, new double[]{6, 1}, new double[]{7, -1});
        assertSame(at, Row.before(0, 0, at, (x, z) -> false));
        // a wall on one side: the whole row stands a little aside
        List<double[]> to = Row.before(0, 0, at, (x, z) -> z < 1.2);
        for (double[] p : to) assertTrue(p[1] < 1.2);
        assertEquals(3, to.stream().distinct().count());
    }
}
