package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Cue;

/**
 * HOLD cues: everyone involved freezes for a few hundredths of a second on a hit. The hold is drawn into our own clips
 * (P3); Hytale's clips have none, and the fight already waits the hold out in its timing, so here nothing more happens.
 */
final class HoldCue {
    private HoldCue() { }

    static void play(Battle b, Cue c) {
        // the timing holds; the clips that will hold too are P3's
    }
}
