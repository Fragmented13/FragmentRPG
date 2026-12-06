package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

/**
 * The speed of time a hit stop asks for stays inside what the game's own command takes (World.setTimeDilation,
 * 0.7.7: more than 0.01, at most 4), and never above its own time: a trial slows time, it never speeds it up.
 */
class TempoTest {
    @Test
    void aStopIsSlowButNeverUnderWhatTheGameTakes() {
        assertTrue(Tempo.STOPPED > 0.01f, "the game refuses 0.01 and less");
        assertEquals(Tempo.STOPPED, Tempo.clamp(0f));
        assertEquals(Tempo.STOPPED, Tempo.clamp(-3f));
        assertEquals(Tempo.STOPPED, Tempo.clamp(0.01f));
        assertEquals(0.25f, Tempo.clamp(0.25f));
        assertEquals(1f, Tempo.clamp(1f));
        assertEquals(1f, Tempo.clamp(4f), "nothing here speeds time up");
        assertEquals(1f, Tempo.clamp(Float.NaN), "no number is the game's own time");
    }
}
