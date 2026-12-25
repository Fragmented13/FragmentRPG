package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashSet;
import java.util.Set;

import org.junit.jupiter.api.Test;

/** Where a number stands that comes while others stand on the same body: over them, beside them, and never on them. */
class PopsTest {
    /** Five stings within a second on one who stands high in the picture (his game, Dec 24: 48, 32 and 48 lay on each other): five places, the nearest first. */
    @Test
    void numbersInQuickSuccessionStandBesideEachOther() {
        for (int side : new int[]{1, -1}) {
            int[] over = new int[5];
            long[] frees = new long[5];
            Set<Integer> taken = new HashSet<>();
            for (int i = 0; i < 5; i++) {
                int c = Pops.place(over, frees, Pops.TOP + 30, side);           // room for one line and no second
                assertTrue(taken.add(c), "the " + (i + 1) + ". lies on another");
                assertEquals((i + 1) / 2, Math.abs(c), "a place farther off before a nearer one");
                over[c + 2] = 90;
                frees[c + 2] = 1000 + i;
            }
            assertEquals(0, Pops.place(over, frees, Pops.TOP + 30, side), "with no room left the one that goes first gives way");
        }
    }

    /** With room over the body they stand over each other, as they did. */
    @Test
    void withRoomTheyStandOverEachOther() {
        int[] over = {0, 0, 90, 0, 0};
        long[] frees = {0, 0, 900, 0, 0};
        assertEquals(0, Pops.place(over, frees, Pops.TOP + 200, 1));
        assertEquals(1, Pops.place(over, frees, Pops.TOP + 60, 1));
    }
}
