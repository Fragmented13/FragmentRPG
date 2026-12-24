package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/** What lives over the ground a fight has changed (Dec 24): it lies where the look lies, there are few of it, and it goes with the ground. */
class GlowsTest {
    private static final Grounds.Lane LANE = new Grounds.Lane(0, 0, 1, 0, 0, 1);

    private static final Grounds.Floor LAWN = GroundsTest.LAWN;

    @Test
    void eachIsThereAndLiesOnItsLook() {
        Glows glows = Glows.load();
        Grounds ground = Grounds.load();
        Set<String> looks = Wear.load(false).looks().keySet();
        for (Map.Entry<String, Glows.Row> e : glows.rows().entrySet()) {
            Grounds.Look look = ground.looks().get(e.getKey());
            assertTrue(look != null, "no ground named " + e.getKey());
            assertTrue(looks.contains(e.getValue().glow()), e.getKey() + ": nothing named " + e.getValue().glow());
            assertTrue(e.getValue().most() <= 4, e.getKey() + " has " + e.getValue().most());
            Grounds.Place at = look.shape().equals("line") ? Grounds.Place.line(-3, 0, 4, 1) : Grounds.Place.spot(1, 0.5);
            List<double[]> spots = Glows.places(look, at, e.getValue().most());
            assertFalse(spots.isEmpty(), e.getKey());
            assertTrue(spots.size() <= e.getValue().most(), e.getKey());
            for (double[] p : spots) {
                double far = look.shape().equals("line") ? 4 : Math.max(look.along(), look.across()) + 0.01;
                assertTrue(Math.hypot(p[0] - (look.shape().equals("line") ? 0.5 : 1), p[1] - 0.5) <= far * (look.shape().equals("patch") ? 1.2 : 1), e.getKey() + ": one lies at " + p[0] + " " + p[1]);
            }
        }
    }

    @Test
    void itComesWithTheGroundAndGoesWithIt() {
        Glows glows = Glows.load();
        Grounds ground = Grounds.load();
        Wear wear = Wear.load(false);
        assertTrue(ground.lay("ice", "frost", Grounds.Place.spot(0, 0), 0, 1000, LANE, LAWN, List.of()));
        assertTrue(ground.lay("burn/3", ground.left("burn"), Grounds.Place.spot(6, 0), 0, 1000, LANE, LAWN, List.of()));
        glows.tick(ground, wear, 1050);
        assertEquals(Set.of("lit ice"), wear.worn(1050).stream().map(w -> w.look.word()).collect(Collectors.toSet()), "what a status leaves has none: the body wears the fire");
        int many = wear.worn(1050).size();
        glows.tick(ground, wear, 2000);
        assertEquals(many, wear.worn(2000).size(), "they are there once");
        ground.lift("ice", 3000);
        glows.tick(ground, wear, 3050);
        assertTrue(wear.worn(3050).stream().allMatch(Wear.Worn::leaving));
        assertEquals(0, wear.worn(5000).size());
        assertEquals(0, wear.wearers().size());
    }
}
