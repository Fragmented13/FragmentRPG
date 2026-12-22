package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.SoundCategory;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEventLayer;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.SoundUtil;
import dev.fragment.rpg.stage.Cue;

/**
 * Plays a sound event to a player, without a place: the camera, not the player's character, is where a fight is heard
 * from. What is played and how loud is {@link SoundDesk}'s and {@link SoundBook}'s; this is the one door to the game.
 */
final class SoundCue {
    private SoundCue() { }

    /**
     * A SOUND cue as it was played until Dec 22, 2026: one event of the game's own for its role. It is what is heard while
     * look.json's sounds.ours is false, or where the server has not taken the events of ours in.
     */
    static void before(Battle b, Cue c) {
        String id = c.asset;
        if (id == null && c.what.equals("hit")) id = b.look.landSound(b.look.landing(null, b.action(c), c.text, false));
        if (id == null) id = b.look.sound(c.what, c.text);
        if (id == null || id.startsWith("SFX_Rpg_")) return;           // (a moment's own of ours, which was not there before)
        float pitch = Double.isNaN(c.to) ? 1f : (float) (1 + 0.06 * c.to), loud = Double.isNaN(c.from) ? 1f : (float) c.from;
        sound(b.player, id, b.look.volume(c.what) * loud, pitch);
    }

    /** A role's sound by itself, outside a fight's cues (a check, the way on foot): ours at the level the ladder gives the role, else the game's as before. */
    static void role(PlayerRef player, Look look, String role, String key, float pitch) {
        String id = look.sound(role, key);
        if (id == null) return;
        sound(player, id, look.ours() ? look.book().role(id, role, 1f).volume() : look.volume(role), pitch);
    }

    /** Whether the server has these events: ours are in our own pack, and a pack that was not taken in whole must not make the fight mute. */
    static boolean has(java.util.List<String> events) {
        try {
            for (String id : events) {
                int i = SoundEvent.getAssetMap().getIndex(id);
                if (i == Integer.MIN_VALUE || i == 0) {
                    Quiet.note("the sound " + id + " is not on the server: the game's own sounds are played as before");
                    return false;
                }
            }
            return true;
        } catch (RuntimeException e) {
            Quiet.once("the sounds of ours", e);
            return false;
        }
    }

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
