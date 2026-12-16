package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayDeque;
import java.util.Deque;
import org.junit.jupiter.api.Test;

/**
 * A fight's life at the seams that stand without the game (the review of Dec 16, F6 and F7). A Battle itself needs a
 * world and a store, so what is held here is the rule each seam follows: input is taken in no state after DONE, and the
 * ticker never has more than one tick of a fight waiting, however slow the world.
 */
class LifecycleTest {
    @Test
    void inputAfterAStopDoesNothing() {
        assertFalse(Input.listens(Battle.State.DONE), "a stopped fight takes no key or click");
        for (Battle.State s : Battle.State.values()) if (s != Battle.State.DONE) assertTrue(Input.listens(s), s + ": as before");
    }

    /** A world that runs a queued task only every fifth ticker beat: ticks never pile up behind it. */
    @Test
    void aTickCannotPileUpBehindASlowOne() {
        TickGate gate = new TickGate();
        Deque<Runnable> world = new ArrayDeque<>();
        int[] ran = {0};
        int maxWaiting = 0;
        for (int beat = 0; beat < 100; beat++) {
            if (gate.claim()) world.add(() -> {            // as RpgPlugin.tickAll queues Battle.tick
                gate.release();                             // the tick's first line
                ran[0]++;
            });
            maxWaiting = Math.max(maxWaiting, world.size());
            if (beat % 5 == 4) while (!world.isEmpty()) world.poll().run();
        }
        assertEquals(1, maxWaiting, "one tick waits at most");
        assertEquals(20, ran[0], "a tick runs every time the world gets to it");
        assertTrue(gate.claim(), "after the last ran, the next may be queued");
        assertFalse(gate.claim(), "but only one");
        gate.release();                                     // a queue that failed gives the claim back
        assertTrue(gate.claim());
    }
}
