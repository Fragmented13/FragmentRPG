package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.SoundCategory;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEventLayer;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.SoundUtil;

/**
 * Plays a sound event to a player, without a place: the camera, not the player's character, is where a fight is heard
 * from. What is played and how loud is {@link SoundDesk}'s and {@link SoundBook}'s; this is the one door to the game.
 */
final class SoundCue {
    private SoundCue() { }

    static void sound(Battle b, String id, float pitch) {
        sound(b.player, id, 1f, pitch);
    }

    static void sound(PlayerRef player, String id, float volume, float pitch) {
        try {
            int idx = SoundEvent.getAssetMap().getIndex(id);
            if (idx == Integer.MIN_VALUE || idx == 0) {
                Quiet.note("no sound named " + id);
                return;
            }
            if (loops(SoundEvent.getAssetMap().getAsset(id))) {
                Quiet.note("the sound " + id + " goes round for ever and no packet stops one: it is not played");
                return;
            }
            SoundUtil.playSoundEvent2dToPlayer(player, idx, SoundCategory.SFX, volume, pitch);
        } catch (RuntimeException e) {
            Quiet.once("sound " + id, e);
        }
    }

    /**
     * Whether an event has a layer that goes round until something ends it. The server can start a sound and cannot stop one:
     * until 0.5.7 the Skeleton Archer's wind-up was such an event (SFX_Skeleton_Alerted), and it went on, two and three
     * at once, to the end of the fight (the film of Dec 12, 19:40).
     */
    static boolean loops(SoundEvent e) {
        if (e == null || e.getLayers() == null) return false;
        for (SoundEventLayer l : e.getLayers()) if (l != null && l.isLooping()) return true;
        return false;
    }
}
