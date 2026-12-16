package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/** Two fights never stand one inside the other (the review of Dec 16, F8): the geometry Battle.start refuses by. */
class ArenaBoxTest {
    @Test
    void fightsSideBySideAreRefusedAndFightsApartAreNot() {
        ArenaBox a = ArenaBox.around("default", 100, 100);
        assertTrue(a.crosses(ArenaBox.around("default", 101, 100)), "a block apart: refused (the review's case)");
        assertTrue(a.crosses(ArenaBox.around("default", 139, 139)), "just under two reaches apart on both axes");
        assertFalse(a.crosses(ArenaBox.around("default", 140, 100)), "two reaches apart: the squares only touch");
        assertFalse(a.crosses(ArenaBox.around("default", 100, 200)), "far apart");
        assertFalse(a.crosses(ArenaBox.around("other", 100, 100)), "another world");
        assertFalse(a.crosses(null));
        ArenaBox near = ArenaBox.around("default", 110, 90);
        assertSame(near, ArenaBox.firstCrossed(a, List.of(ArenaBox.around("default", 500, 500), near)));
        assertNull(ArenaBox.firstCrossed(a, List.of()));
        for (double dx = -60; dx <= 60; dx += 7.5) for (double dz = -60; dz <= 60; dz += 7.5) {
            ArenaBox b = ArenaBox.around("default", 100 + dx, 100 + dz);
            assertTrue(a.crosses(b) == b.crosses(a), "crossing is mutual");
        }
    }
}
