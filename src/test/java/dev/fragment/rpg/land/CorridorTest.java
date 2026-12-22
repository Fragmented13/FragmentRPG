package dev.fragment.rpg.land;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/** How far the land lies from its road, and a road that keeps away from where the land ends. */
class CorridorTest {
    @Test
    void theNearestRoadIsFoundFromAnywhere() {
        Trail t = Trail.find(Lands.rolling(896, 160, 3), Trail.LAND, 3);
        Corridor c = new Corridor(t);
        java.util.Random r = new java.util.Random(5);
        for (int n = 0; n < 300; n++) {
            double x = t.map.x0 + r.nextDouble() * t.map.w, z = t.map.z0 + r.nextDouble() * t.map.d, best = 1e9;
            for (RoadFinder.Leg l : t.legs) for (int[] p : l.way()) best = Math.min(best, Math.hypot(x - p[0] - 0.5, z - p[1] - 0.5));
            for (java.util.List<RoadFinder.Leg> o : t.ways.values()) for (RoadFinder.Leg l : o) for (int[] p : l.way()) best = Math.min(best, Math.hypot(x - p[0] - 0.5, z - p[1] - 0.5));
            assertEquals(best, c.away(x, z), 1.2, "from " + x + " " + z);
        }
        LandMap.Spot s = t.stops.get(4);
        assertEquals(4, c.clearing(s.x() + 3, s.z() - 5));
        assertEquals(0, c.away(s.x() + 0.5, s.z() + 0.5), 1e-9);
        int[] p = c.back(s.x() + 0.5, t.map.z0 - 200);              // from far outside the map
        assertTrue(t.map.in(p[0], p[2]));
        assertEquals(t.floor(p[0], p[2]), p[1]);
    }

    /** Dec 21: a walker went over the edge of the snow land beside a road stone. */
    @Test
    void theRoadKeepsAwayFromWhereTheLandEnds() {
        LandMap m = Lands.rolling(896, 160, 3);
        for (int x = m.x0; x < m.x0 + m.w; x++) for (int z = m.z0; z < m.z0 + m.d; z++) {
            double bay = 24 + 14 * Math.sin(x / 41.0);
            if (z - m.z0 < bay || x - m.x0 < 30) m.put(x, z, LandMap.NONE, LandMap.VOID);
        }
        Trail t = Trail.find(m, Trail.LAND, 3);
        assertNotNull(t);
        for (int i = 0; i < t.stops.size(); i++) assertTrue(m.brink(t.stops.get(i).x(), t.stops.get(i).z()) >= t.half(i) + RoadFinder.BRINK, "clearing " + i + " at the end of the land");
        for (int leg = 0; leg < t.legs.size(); leg++) {
            for (int[] p : t.legs.get(leg).way()) assertTrue(m.brink(p[0], p[1]) > 4, "the road " + m.brink(p[0], p[1]) + " from the end");
            for (int[] p : t.beside(leg, 12, 5)) assertTrue(m.brink(p[0], p[1]) >= 6, "a lantern at the end of the land");
        }
    }
}
