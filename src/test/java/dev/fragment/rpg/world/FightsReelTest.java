package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Unit;
import org.junit.jupiter.api.Test;

/** What one film of the fighters needs: the reel (/rpg check 21 reel fights) and the two bosses' fights. */
class FightsReelTest {
    /** /rpg fight brute and chieftain open with the boss's blow wound up, from a seed near the one asked for. */
    @Test
    void theBossesFightsOpenWoundUp() {
        for (String boss : new String[]{Unit.BRUTE, Unit.CHIEFTAIN}) {
            for (long seed = 1; seed < 2000; seed += 200) assertTrue(Battle.woundUp(boss, seed) >= 0, boss + " from seed " + seed);
        }
    }

    /** It lays its beats out for every fighter, and fits the film. */
    @Test
    void everyFighterInUnderFourMinutes() {
        Look look = Look.load();
        for (String names : new String[]{"", "heroes", "brute chieftain"}) {
            Checks.Run r = new Checks.Run(21, null, null);
            assertNull(FightsReel.play(r, look, names), names);
            System.out.println("FightsReel \"" + names + "\": " + r.until / 1000 + " s, " + r.steps.size() + " moments");
            assertTrue(r.until < 240_000, names + ": " + r.until + " ms");
            assertTrue(r.steps.size() > 30, names + ": only " + r.steps.size() + " moments");
        }
        assertNotNull(FightsReel.play(new Checks.Run(21, null, null), look, "nobody"));
    }
}
