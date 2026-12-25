package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Cue;

/**
 * Hands each cue to the small class that does its kind in the engine (prompt P2, point 4). A cue names a role, never a
 * file: the classes find the clip, particle system or sound for it in the world's data files. A player with motion
 * reduced does not get the cues for which {@link Cue#motion()} is true.
 */
final class CuePlayer {
    private CuePlayer() { }

    static void play(Battle b, Cue c, long now) {
        if (b.options.reduced && c.motion()) return;
        switch (c.kind) {
            case CAMERA -> CameraCue.play(b, c);
            case CLIP -> ClipCue.play(b, c, now);
            case MOVE -> MoveCue.play(b, c, now);
            case EFFECT -> EffectCue.play(b, c, now);
            case TINT -> TintCue.play(b, c);
            case SOUND -> b.desk.play(c);
            case NUMBER -> NumberCue.play(b, c, now);
            case HOLD -> HoldCue.play(b, c, now);
            case MARK -> MarkCue.play(b, c, now);
            case PLATE -> {
                PlateCue.play(b, c, now);
                if (c.what.equals("keyword-off") && b.of(c.unit) != null) b.ground().gone(b, b.of(c.unit), c.text, now);
                if (c.what.startsWith("keyword-") || c.what.equals("shield")) b.worn().plate(b.of(c.unit), c, b.action(c), now);
            }
            case WORN -> {
                b.worn().play(b.of(c.unit), c, now);
                if (c.what.equals("over")) b.ground().over(now);
            }
            case MOTE -> {
                BattleUnit from = b.of(c.unit), to = b.of(c.other);
                if (from != null && to != null && !b.motes().state.send(c.text, from, to, Math.max(1, (int) c.to), c.lasts, now, null)) Quiet.note("nothing flies named " + c.text);
            }
            case GROUND -> b.ground().play(b, c, now);
            case PANEL -> PanelCue.play(b, c.what.equals("dice") ? c.said() : c, now);      // (its dice go with it; the words are for a look with no dice)
            case SHOT, GUEST, LINK, BODY, SKY -> b.forms().play(c, now);
            case SCENE -> SceneCue.play(b, c, now);
        }
    }
}
