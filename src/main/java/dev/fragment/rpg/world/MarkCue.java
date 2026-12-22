package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Cue;
import org.joml.Vector3d;

/**
 * MARK cues: a ring on the ground under the unit whose turn it is, an arrow over a marked target (stand-in particles), and
 * the rim under everyone a wound-up blow will reach (threat, until safe: AuraCue).
 */
final class MarkCue {
    private MarkCue() { }

    static void play(Battle b, Cue c) {
        BattleUnit u = b.of(c.unit);
        switch (c.what) {
            case "ring" -> {
                if (u != null) EffectCue.particle(b, b.look.effect("ring", null), new Vector3d(u.pos).add(0, 0.05, 0), b.look.seconds("ring"));
            }
            case "target" -> {
                if (u != null) EffectCue.particle(b, b.look.effect("target", null), new Vector3d(u.pos).add(0, 2.4, 0), b.look.seconds("target"));
            }
            case "threat" -> {
                if (u != null) b.auras.threat(u, true);
            }
            case "safe" -> {
                if (u != null) b.auras.threat(u, false);
                BattleUnit by = b.of(c.other);          // the blow has landed or broken: its maker's pulse ends with it
                if (by != null && "now".equals(by.aura)) by.aura = null;
            }
            default -> { }       // clear: the stand-in marks fade by themselves
        }
    }
}
