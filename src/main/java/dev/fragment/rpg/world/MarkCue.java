package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Cue;

/**
 * MARK cues, and what a creature's clips say of a told blow: the ring under whose turn it is, the gem over the one a move is aimed at, the rim
 * under everyone a told blow will reach, the crown of the one who winds it up, the coil over one whose blow was broken. Which of them is on
 * whom, and since when, is the stage's to say (stage.Marked); they are worn, so the fight's WornCue shows them (Dec 24; until then the first two
 * were the game's own particles and the rest a runner that played them again and again).
 */
final class MarkCue {
    private MarkCue() { }

    static void play(Battle b, Cue c, long now) {
        b.marks().mark(c, now);
    }

    /** A clip cue was played on a unit. */
    static void saw(Battle b, BattleUnit u, String role, long now) {
        b.marks().clip(u.unit, role, now);
    }
}
