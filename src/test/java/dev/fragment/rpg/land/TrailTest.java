package dev.fragment.rpg.land;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/** The road on lands made by hand: it goes from clearing to clearing without a step over one block, and the same land gives it again. */
class TrailTest {
    private static Trail road(long seed) {
        return Trail.find(Lands.rolling(640, 160, seed), 11, 40, 70, seed);
    }

    @Test
    void elevenClearingsAndNoStepOverOne() {
        int found = 0;
        for (long seed = 1; seed <= 6; seed++) {
            Trail t = road(seed);
            if (t == null) continue;
            found++;
            assertEquals(11, t.stops.size());
            assertEquals(10, t.legs.size());
            assertEquals(0, t.high(), "a step over one block, land " + seed);
            for (int i = 1; i < t.stops.size(); i++) {
                LandMap.Spot a = t.stops.get(i - 1), b = t.stops.get(i);
                double d = Math.hypot(b.x() - a.x(), b.z() - a.z());
                assertTrue(d >= 40 && d <= 70, "clearings " + d + " apart");
                assertTrue(b.x() > a.x(), "the road goes on along the land");
            }
        }
        assertTrue(found >= 5, "roads in " + found + " of 6 lands");
    }

    @Test
    void everyFloorIsLevel() {
        Trail t = road(3);
        for (LandMap.Spot s : t.stops)
            for (int x = s.x() - Trail.FLOOR; x <= s.x() + Trail.FLOOR; x++)
                for (int z = s.z() - Trail.FLOOR; z <= s.z() + Trail.FLOOR; z++)
                    if (Math.hypot(x - s.x(), z - s.z()) <= Trail.FLOOR) assertEquals(s.y(), t.floor(x, z), "the floor at " + x + " " + z);
    }

    @Test
    void theSameLandGivesTheSameRoad() {
        Trail a = road(3), b = road(3);
        assertEquals(a.stops, b.stops);
        for (int i = 0; i < a.legs.size(); i++) {
            List<int[]> p = a.legs.get(i).way(), q = b.legs.get(i).way();
            assertEquals(p.size(), q.size());
            for (int k = 0; k < p.size(); k++) assertArrayEquals(p.get(k), q.get(k));
        }
        assertArrayEquals(a.plan.want, b.plan.want);
    }

    @Test
    void whatStandsBesideTheRoadStandsOffIt() {
        Trail t = road(3);
        int n = 0;
        for (int leg = 0; leg < t.legs.size(); leg++) {
            for (int[] p : t.beside(leg, 12, 4)) {
                n++;
                assertEquals(Shaper.Plan.NOTHING, t.mark(p[0], p[1]));
                assertEquals(1, Math.abs(p[2]) + Math.abs(p[3]), "it faces one of the four winds");
                boolean near = t.legs.get(leg).way().stream().anyMatch(q -> Math.hypot(q[0] - p[0], q[1] - p[1]) <= 6);
                assertTrue(near, "it stands by its leg");
            }
        }
        assertTrue(n >= 20, "only " + n + " places beside the road");
    }

    @Test
    void theMouthsLieJustOutsideTheFloor() {
        Trail t = road(3);
        for (int i = 0; i < t.legs.size(); i++) {
            int[] out = t.mouth(i), in = t.entry(i + 1);
            LandMap.Spot a = t.stops.get(i), b = t.stops.get(i + 1);
            assertEquals(Trail.FLOOR + 1.0, Math.hypot(out[0] - a.x(), out[1] - a.z()), 1.2);
            assertEquals(Trail.FLOOR + 1.0, Math.hypot(in[0] - b.x(), in[1] - b.z()), 1.2);
        }
    }

    /** The heights nearest the wanted ones that never change by more than one, with what is fixed kept. */
    @Test
    void easingNeverStepsOverOne() {
        int[] h = {5, 5, 9, 14, 3, 3, 3, 20, 6, 6};
        boolean[] fixed = new boolean[h.length];
        fixed[0] = fixed[9] = true;
        int[] y = Shaper.ease(h, fixed);
        assertEquals(5, y[0]);
        assertEquals(6, y[9]);
        for (int k = 1; k < y.length; k++) assertTrue(Math.abs(y[k] - y[k - 1]) <= 1, java.util.Arrays.toString(y));
    }
}
