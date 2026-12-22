package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.SoundCategory;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent;
import com.hypixel.hytale.server.core.universe.world.SoundUtil;
import dev.fragment.rpg.stage.Cue;

/**
 * SOUND cues: Hytale's own sounds for now (look.json), by the beat and the action's element, played to the player
 * without a place (the camera, not the player's character, is where the fight is heard from). A run of hits rises a
 * step in pitch each time. A hit that lands as a prop sounds as the prop (look.json sounds.lands: claws slash and a
 * bite snaps, where every plain blow was a mace's thud), and under a hit's own sound lie its weight's layers
 * (hit-heavy, hit-crit, hit-kill), each at its own volume (sounds.volume).
 */
final class SoundCue {
    private SoundCue() { }

    static void play(Battle b, Cue c) {
        String id = c.asset;
        if (id == null && c.what.equals("hit")) id = b.look.landSound(b.look.landing(null, b.action(c), c.text, false));
        if (id == null) id = b.look.sound(c.what, c.text);
        if (id == null) return;
        float pitch = Double.isNaN(c.to) ? 1f : (float) (1 + 0.06 * c.to), loud = Double.isNaN(c.from) ? 1f : (float) c.from;
        sound(b.player, id, b.look.volume(c.what) * loud, pitch);
    }

    static void sound(Battle b, String id, float pitch) {
        sound(b.player, id, 1f, pitch);
    }

    static void sound(com.hypixel.hytale.server.core.universe.PlayerRef player, String id, float volume, float pitch) {
        try {
            int idx = SoundEvent.getAssetMap().getIndex(id);
            if (idx == Integer.MIN_VALUE || idx == 0) {
                Quiet.note("no sound named " + id);
                return;
            }
            SoundUtil.playSoundEvent2dToPlayer(player, idx, SoundCategory.SFX, volume, pitch);
        } catch (RuntimeException e) {
            Quiet.once("sound " + id, e);
        }
    }
}
