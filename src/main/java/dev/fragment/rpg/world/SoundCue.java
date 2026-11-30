package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.SoundCategory;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent;
import com.hypixel.hytale.server.core.universe.world.SoundUtil;
import dev.fragment.rpg.stage.Cue;

/**
 * SOUND cues: Hytale's own sounds for now (look.json), by the beat and the action's element, played to the player
 * without a place (the camera, not the player's character, is where the fight is heard from). A run of hits rises a
 * step in pitch each time.
 */
final class SoundCue {
    private SoundCue() { }

    static void play(Battle b, Cue c) {
        String id = c.asset != null ? c.asset : b.look.sound(c.what, c.text);
        if (id == null) return;
        float pitch = Double.isNaN(c.to) ? 1f : (float) (1 + 0.06 * c.to);
        sound(b, id, pitch);
    }

    static void sound(Battle b, String id, float pitch) {
        try {
            int idx = SoundEvent.getAssetMap().getIndex(id);
            if (idx == Integer.MIN_VALUE || idx == 0) {
                Quiet.note("no sound named " + id);
                return;
            }
            SoundUtil.playSoundEvent2dToPlayer(b.player, idx, SoundCategory.SFX, 1f, pitch);
        } catch (RuntimeException e) {
            Quiet.once("sound " + id, e);
        }
    }
}
