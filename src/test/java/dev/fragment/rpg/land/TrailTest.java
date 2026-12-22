package dev.fragment.rpg.land;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/** The road on lands made by hand: it goes from clearing to clearing without a step over one block, and the same land gives it again. */
class TrailTest {
    private static Trail road(long seed) {
        return Trail.find(Lands.rolling(704, 160, seed), Trail.LAND, seed);
    }

    @Test
    void fourteenClearingsAndNoStepOverOne() {
        int found = 0;
        for (long seed = 1; seed <= 6; seed++) {
            Trail t = road(seed);
            if (t == null) continue;
            found++;
            assertEquals(14, t.stops.size());
            assertEquals(13, t.legs.size());
            assertEquals(0, t.high(), "a step over one block, land " + seed);
            for (int i = 1; i < t.stops.size(); i++) {
                LandMap.Spot a = t.stops.get(i - 1), b = t.stops.get(i);
                double d = Math.hypot(b.x() - a.x(), b.z() - a.z());
                assertTrue(d >= Trail.LAND.get(i).min() && d <= Trail.LAND.get(i).max(), "clearing " + i + " is " + d + " from the one before");
                assertTrue(b.x() > a.x(), "the road goes on along the land");
            }
        }
        assertTrue(found >= 5, "roads in " + found + " of 6 lands");
    }

    @Test
    void everyFloorIsLevel() {
        Trail t = road(3);
        for (int i = 0; i < t.stops.size(); i++) {
            LandMap.Spot s = t.stops.get(i);
            for (int x = s.x() - t.half(i); x <= s.x() + t.half(i); x++)
                for (int z = s.z() - t.half(i); z <= s.z() + t.half(i); z++)
                    if (Math.hypot(x - s.x(), z - s.z()) <= t.half(i)) assertEquals(s.y(), t.floor(x, z), "the floor of " + i + " at " + x + " " + z);
        }
    }

    /** A player sets out on the first six while the land beyond is not even known; the rest goes on from there, and it is the same every time. */
    @Test
    void theRoadGoesOnFromItsFirstHalf() {
        int whole = 0;
        for (long seed = 1; seed <= 6; seed++) {
            LandMap all = Lands.rolling(704, 160, seed), near = new LandMap(all.x0, all.z0, all.w, all.d);
            copy(all, near, 0, 288);
            Trail t = Trail.begin(near, near.x0 + 288, Trail.LAND, 6, seed);
            if (t == null) continue;
            assertEquals(6, t.stops.size());
            assertEquals(5, t.legs.size());
            short[] first = t.plan.want.clone();
            List<LandMap.Spot> stops = List.copyOf(t.stops);
            copy(all, near, 288, 704);
            if (!t.goOn()) continue;
            whole++;
            assertEquals(14, t.stops.size());
            assertEquals(stops, t.stops.subList(0, 6));
            assertEquals(0, t.high());
            for (int leg = 0; leg < 5; leg++) for (int[] p : t.legs.get(leg).way()) assertEquals(first[near.i(p[0], p[1])], t.plan.want[near.i(p[0], p[1])], "the first legs lie as they lay");
            Trail again = Trail.begin(all, all.x0 + 288, Trail.LAND, 6, seed);
            assertTrue(again.goOn());
            assertEquals(t.stops, again.stops, "what lay beyond does not change the first half");
        }
        assertTrue(whole >= 5, "whole roads in " + whole + " of 6 lands");
    }

    private static void copy(LandMap from, LandMap to, int a, int b) {
        for (int x = from.x0 + a; x < from.x0 + b; x++) for (int z = from.z0; z < from.z0 + from.d; z++) to.put(x, z, from.y(x, z), from.cover(x, z));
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
        assertTrue(n >= 14, "only " + n + " places beside the road");
    }

    /** Whatever stands in a clearing is drawn for one way in and one way out. */
    @Test
    void theRoadComesInFromTheWestAndLeavesByTheEast() {
        for (long seed = 1; seed <= 6; seed++) {
            Trail t = road(seed);
            if (t == null) continue;
            for (int i = 0; i < t.legs.size(); i++) {
                LandMap.Spot a = t.stops.get(i), b = t.stops.get(i + 1);
                assertArrayEquals(new int[]{a.x() + t.half(i) + 1, a.z()}, t.mouth(i), "out of " + i);
                assertArrayEquals(new int[]{b.x() - t.half(i + 1) - 1, b.z()}, t.entry(i + 1), "into " + (i + 1));
                for (int[] p : t.legs.get(i).way()) {
                    if (Math.hypot(p[0] - a.x(), p[1] - a.z()) <= t.half(i)) assertEquals(a.z(), p[1], "straight across " + i);
                    if (Math.hypot(p[0] - b.x(), p[1] - b.z()) <= t.half(i + 1)) assertEquals(b.z(), p[1], "straight across " + (i + 1));
                }
            }
        }
    }

    /** A fork's ways part on level ground, keep apart where they go and all come out at the next clearing. */
    @Test
    void theWaysOfAForkPartAndMeetAgain() {
        for (long seed = 1; seed <= 6; seed++) {
            Trail t = road(seed);
            if (t == null) continue;
            assertEquals(Trail.FORKS.size(), t.ways.size());
            for (int to : Trail.FORKS) {
                int[] p = t.parting(to - 1);
                for (int x = p[0] - 4; x <= p[0] + 4; x++) for (int z = p[2] - 4; z <= p[2] + 4; z++) assertEquals(p[1], t.floor(x, z), "level where they part");
                List<RoadFinder.Leg> o = t.ways.get(to - 1);
                assertEquals(3, o.size());
                int[] in = t.entry(to);
                for (int k = 0; k < 2; k++) {
                    int[] end = o.get(k).way().getLast();
                    assertTrue(Math.abs(end[0] - in[0]) <= Trail.GATE && end[1] == in[1], "way " + k + " comes out at the next clearing");
                }
                int k7 = Trail.PARTING + 1;
                int[] left = o.get(0).way().get(k7), middle = t.legs.get(to - 1).way().get(t.half(to - 1) + Trail.GATE + Trail.PARTING + k7), right = o.get(1).way().get(k7);
                assertTrue(left[1] < middle[1] - 3 && right[1] > middle[1] + 3, "left to right as one walks: " + left[1] + " " + middle[1] + " " + right[1]);
            }
        }
    }

    @Test
    void theMouthsLieJustOutsideTheFloor() {
        Trail t = road(3);
        for (int i = 0; i < t.legs.size(); i++) {
            int[] out = t.mouth(i), in = t.entry(i + 1);
            LandMap.Spot a = t.stops.get(i), b = t.stops.get(i + 1);
            assertEquals(t.half(i) + 1.0, Math.hypot(out[0] - a.x(), out[1] - a.z()), 1.2);
            assertEquals(t.half(i + 1) + 1.0, Math.hypot(in[0] - b.x(), in[1] - b.z()), 1.2);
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
