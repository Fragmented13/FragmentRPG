package dev.fragment.rpg.land;

import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/** The road on lands made by hand: it goes from clearing to clearing without a step over one block, and the same land gives it again. */
class TrailTest {
    private static Trail road(long seed) {
        return Trail.find(Lands.rolling(896, 160, seed), Trail.LAND, seed);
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

    /** A player sets out on the first three while the land beyond is not even known; the rest goes on from there, and it is the same every time. */
    @Test
    void theRoadGoesOnFromItsBeginning() {
        for (long seed = 1; seed <= 6; seed++) {
            LandMap all = Lands.rolling(896, 160, seed), near = new LandMap(all.x0, all.z0, all.w, all.d);
            copy(all, near, 0, 256);
            Trail t = Trail.begin(near, near.part(near.x0, near.z0, 256, near.d), Trail.LAND, 4, seed, true);
            assertNotNull(t, "a beginning in land " + seed);
            assertEquals(4, t.stops.size());
            assertEquals(3, t.legs.size());
            short[] first = t.plan.want.clone();
            copy(all, near, 256, 896);
            Trail whole = t.goOn(3);
            assertNotNull(whole, "a whole road in land " + seed);
            assertEquals(4, t.stops.size(), "the first trail stays what it was");
            assertEquals(14, whole.stops.size());
            assertEquals(t.stops.subList(0, 3), whole.stops.subList(0, 3));
            assertEquals(0, whole.high());
            for (int leg = 0; leg < 2; leg++) for (int[] p : whole.legs.get(leg).way()) assertEquals(first[near.i(p[0], p[1])], whole.plan.want[near.i(p[0], p[1])], "the first legs lie as they lay");
            Trail again = Trail.begin(all, all.part(all.x0, all.z0, 256, all.d), Trail.LAND, 4, seed, true).goOn(3);
            assertEquals(whole.stops, again.stops, "what lay beyond does not change the beginning");
        }
    }

    /** A land with a cliff and a lake right across it still has a road: up a cut, and over a deck of planks. */
    @Test
    void aHardLandHasARoadToo() {
        LandMap m = Lands.rolling(896, 160, 2);
        for (int x = m.x0; x < m.x0 + m.w; x++) for (int z = m.z0; z < m.z0 + m.d; z++) {
            int far = x - m.x0;
            if (far >= 420) m.put(x, z, m.y(x, z) + 14, m.cover(x, z));                  // a wall of fourteen blocks
            if (far >= 560 && far < 640) m.put(x, z, 78, LandMap.WATER);                  // eighty blocks of water
        }
        Trail t = Trail.begin(m, m.part(m.x0, m.z0, 256, m.d), Trail.LAND, 4, 2, true);
        assertNotNull(t);
        t = t.goOn(3);
        assertNotNull(t);
        assertEquals(14, t.stops.size());
        assertEquals(0, t.high());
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
            for (int[] p : t.beside(leg, 12, 5)) {
                n++;
                assertFalse(t.open(p[0], p[1]), "it stands in the way");
                assertEquals(1, Math.abs(p[2]) + Math.abs(p[3]), "it faces one of the four winds");
                boolean near = t.legs.get(leg).way().stream().anyMatch(q -> Math.hypot(q[0] - p[0], q[1] - p[1]) <= 7);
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

    /** The ways of a fork come to the next clearing from its west: none goes round behind it, and none runs over the road that leaves it. */
    @Test
    void noWayOfAForkGoesRoundTheClearingItComesTo() {
        for (long seed = 1; seed <= 12; seed++) {
            Trail t = road(seed);
            if (t == null) continue;
            for (int to : Trail.FORKS) {
                LandMap.Spot b = t.stops.get(to);
                java.util.Set<String> out = new java.util.HashSet<>();
                if (to < t.legs.size()) for (int[] q : t.legs.get(to).way()) if (Math.hypot(q[0] - b.x(), q[1] - b.z()) > t.half(to) + 1) out.add(q[0] + " " + q[1]);
                for (RoadFinder.Leg l : t.ways.get(to - 1)) for (int[] q : l.way()) {
                    if (Math.hypot(q[0] - b.x(), q[1] - b.z()) < t.half(to) + 30) assertTrue(q[0] <= b.x(), "land " + seed + ": a way goes round behind clearing " + to + " at " + q[0] + " " + q[1]);
                    assertFalse(out.contains(q[0] + " " + q[1]), "land " + seed + ": a way crosses the road out of clearing " + to);
                }
            }
        }
    }

    /** The sign on the left hangs over the way that leads to the left, and the one on the right over the one to the right, as far as one sees (his game, Dec 24: three of eighteen forks did not). */
    @Test
    void theWaysOfAForkLieInTheOrderTheirSignsHave() {
        int forks = 0;
        for (long seed = 1; seed <= 16; seed++) {
            Trail t = road(seed);
            if (t == null) continue;
            for (int leg : t.ways.keySet()) {
                int[] p = t.parting(leg);
                double[] last = new double[3];
                for (double far : new double[]{12, 16, 20, 24}) for (int k = 0; k < 3; k++) {
                    int road = new int[]{1, 0, 2}[k];                       // left, middle, right
                    boolean past = false;
                    double b = Double.NaN;
                    for (int[] q : t.way(leg, road).way()) {
                        double d = Math.hypot(q[0] - p[0], q[1] - p[2]);
                        past |= d < 1;
                        if (!past || d < far) continue;
                        b = Math.toDegrees(Math.atan2(q[1] - p[2], q[0] - p[0]));
                        break;
                    }
                    if (k > 0) assertTrue(b > last[k - 1], "land " + seed + ", the fork after clearing " + leg + ": " + far + " blocks out its ways do not lie from left to right");
                    last[k] = b;
                }
                forks++;
            }
        }
        assertTrue(forks > 30, "only " + forks + " forks");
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

    /** Heights that hang together never step by more than one, whatever was wished; what is held is kept; and where there is room they climb a block in two columns. */
    @Test
    void heightsThatHangTogether() {
        int[] wish = {5, 5, 9, 14, 3, 3, 3, 20, 6, 6};
        Heights h = new Heights(wish.length);
        for (int k = 0; k < wish.length; k++) {
            h.wish(k, wish[k]);
            if (k > 0) h.follow(k - 1, k);
        }
        h.hold(0, 5, 5);
        h.hold(9, 6, 6);
        int[] y = h.gentlest();
        assertEquals(5, y[0]);
        assertEquals(6, y[9]);
        for (int k = 2; k < y.length; k++) assertTrue(Math.abs(y[k] - y[k - 1]) <= 1 && Math.abs(y[k] - y[k - 2]) <= 1, Arrays.toString(y));
        h.hold(9, 12, 12);                               // so high that it takes nearly a block a column: held anew, the last word counts
        assertNull(h.climbing(1, 2));
        y = h.gentlest();
        assertEquals(12, y[9]);
        for (int k = 1; k < y.length; k++) assertTrue(Math.abs(y[k] - y[k - 1]) <= 1, Arrays.toString(y));
        h.touch(0, 9);                                   // and side by side with where it began: that cannot be
        assertNull(h.climbing(1, 1));
    }
}
