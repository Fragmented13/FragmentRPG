package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.SoundCategory;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.SoundUtil;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

import java.util.Random;

/**
 * What the way on foot sounds like beside its fights: the camp's fire, heard from afar and louder the nearer he comes; the
 * night, while the journey holds the sky at it; the interface under his hand, and what he wins. Nothing in here goes round for
 * ever: a breath of the fire or of the night lasts a few seconds and is played again while he is there for it, so what he walks
 * away from is silent a moment later. The fire's own block has the game's loop, which ends with the block and is very soft
 * (-46.6 LUFS, measured): ours lies over it at the camp too. A step's sound is the game's own.
 *
 * <p>Silent as a whole while look.json's sounds.ours is false, or where the server has not taken our events in.
 */
final class SoundWalk {
    /** The fire is first heard from this far, and from this near on it is as loud as it gets, blocks. */
    static final double FAR = 72, NEAR = 8;
    /** How much quieter it is where it is first heard, dB. */
    static final double FADES = 11;
    /** A breath of the fire and of the night comes again after so long, ms: shorter than it lasts, so the two run into each other. */
    static final long FIRE = 2300, NIGHT = 4700;
    /** Something calls in the dark after so long at the least, and within so much more, ms. */
    static final long CALLS = 16_000, MORE = 26_000;
    /** The hours it is night, as the journey counts them. */
    static final double DUSK = 20, DAWN = 5.5;
    /** The sound comes from its side, this far from his ears: the game's own fading with distance is not asked. */
    private static final double SIDE = 5;

    private final PlayerRef player;
    private final Look look;
    private final boolean ours;
    private final Random chance = new Random();
    private long fire, night, call;

    SoundWalk(PlayerRef player, Look look) {
        this.player = player;
        this.look = look;
        if (look.ours() && !SoundCue.has(look.book().order())) look.before();
        this.ours = look.ours();
    }

    /** How loud the fire is from so many blocks away, 1 beside it; 0: not heard. */
    static double loud(double away) {
        if (away >= FAR) return 0;
        double x = Math.max(0, away - NEAR) / (FAR - NEAR);
        return Math.pow(10, -FADES * x / 20) * Math.min(1, (FAR - away) / 6);       // and it does not begin all at once
    }

    static boolean dark(double hour) {
        return !Double.isNaN(hour) && (hour >= DUSK || hour < DAWN);
    }

    /** Every tick on the way. fire: where the camp's fire burns; null while he is neither on his way to it nor at it. hour: the hour the journey holds the sky at; NaN: the land's own. */
    void tick(Store<EntityStore> store, Ref<EntityStore> me, Vector3d ears, Vector3d fire, double hour, long now) {
        if (!ours) return;
        if (fire != null && now >= this.fire) {
            double v = loud(Math.hypot(fire.x - ears.x, fire.z - ears.z));
            if (v > 0) {
                this.fire = now + FIRE;
                from(store, me, look.sound("way", "fire"), ears, fire, v);
            }
        }
        if (!dark(hour)) {
            call = 0;
            return;
        }
        if (now >= night) {
            night = now + NIGHT;
            SoundCue.role(player, look, "way", "night", 1f);
        }
        if (call == 0) call = now + CALLS / 2;
        else if (now >= call) {
            call = now + CALLS + chance.nextLong(MORE);
            SoundCue.role(player, look, "way", "call", 0.94f + 0.12f * chance.nextFloat());
        }
    }

    private void from(Store<EntityStore> store, Ref<EntityStore> me, String id, Vector3d ears, Vector3d at, double volume) {
        if (id == null) return;
        double dx = at.x - ears.x, dz = at.z - ears.z, l = Math.max(1e-6, Math.hypot(dx, dz)), d = Math.min(SIDE, l);
        try {
            int i = SoundEvent.getAssetMap().getIndex(id);
            if (i == Integer.MIN_VALUE || i == 0 || SoundCue.loops(SoundEvent.getAssetMap().getAsset(id))) return;
            SoundUtil.playSoundEvent3dToPlayer(me, i, SoundCategory.SFX, ears.x + dx / l * d, ears.y + 1.5, ears.z + dz / l * d, (float) volume, 1f, store);
        } catch (RuntimeException e) {
            Quiet.once("the fire from afar", e);
        }
    }

    /** Something of ours that is heard from where it is, and falls off with the way as the event itself says: a hammer, a pick, a rope that goes down (rpg/folk.json, "heard"). */
    void at(Store<EntityStore> store, Ref<EntityStore> me, String id, Vector3d at, double volume) {
        if (!ours) return;
        try {
            int i = SoundEvent.getAssetMap().getIndex(id);
            if (i == Integer.MIN_VALUE || i == 0 || SoundCue.loops(SoundEvent.getAssetMap().getAsset(id))) return;
            SoundUtil.playSoundEvent3dToPlayer(me, i, SoundCategory.SFX, at.x, at.y, at.z, (float) volume, 0.95f + 0.1f * chance.nextFloat(), store);
        } catch (RuntimeException e) {
            Quiet.once("a sound of the road's people", e);
        }
    }

    /** A thing of the interface or of the camp, by its role in look.json. */
    void role(String role) {
        role(role, null);
    }

    void role(String role, String key) {
        if (ours) SoundCue.role(player, look, role, key, 1f);
    }

    /** ... a little higher or lower than it is (1: as it is). */
    void role(String role, String key, float pitch) {
        if (ours) SoundCue.role(player, look, role, key, pitch);
    }

    /** What a call did, as it is told: coins, a level, something found. die: one was thrown and lands so long from now, ms (below 0: none). */
    void told(dev.fragment.rpg.rules.Journey.Told t, long die, java.util.List<Runner> runners, long now) {
        if (!ours) return;
        long at = now;
        if (t.die() != null && die >= 0) {
            at = now + die;
            SoundBook.Part air = look.book().die("far");
            SoundBook.Known k = air == null ? null : look.book().known(air.event());
            if (k != null) later(runners, Math.max(now, at - k.go()), air);           // it turns over the dish, then comes down
            later(runners, at, look.book().die("land"));
            int kept = t.die().kept();
            if (kept == 20 || kept == 1) later(runners, at + (kept == 1 ? SoundSheet.CRACKS : SoundSheet.BLAZES), look.book().die(kept == 1 ? "one" : "twenty"));
            at += 500;
        }
        String said = null;
        for (var c : t.changes()) {
            String is = gain(c);
            if (is != null && (said == null || is.equals("level"))) said = is;
        }
        if (said != null) later(runners, at, look.book().alone(look.sound(said, null)));
    }

    /** How far apart the stones of the map's road are lit, where many of them are: every other one is heard, ms. */
    private static final int STONES = 90;

    /** The map comes out, and so many stones of its road are lit one after another, each a step higher; or it is folded. */
    void map(boolean up, int stones, java.util.List<Runner> runners, long now) {
        if (!ours) return;
        role(up ? "mapOpens" : "mapFolds");
        String e = up ? look.sound("mapStone", null) : null;
        if (e == null) return;
        double[] steps = look.book().steps("road");
        long was = -1000;
        for (int i = 0, n = 0; i < stones; i++) {
            long at = MapHud.ROAD + (long) MapHud.STONE * i;
            if (at - was < STONES && i < stones - 1) continue;
            was = at;
            later(runners, now + at, new SoundBook.Part(e, 1f, (float) Math.pow(2, steps.length == 0 ? 0 : steps[Math.min(n++, steps.length - 1)] / 12)));
        }
    }

    /** What a change sounds like; null for one that is nobody's gain. */
    static String gain(dev.fragment.rpg.rules.Journey.Change c) {
        if (c.to() <= c.from()) return null;
        return switch (c.what()) {
            case LEVEL -> "level";
            case GOLD -> "coin";
            case FOOD, POTIONS, REDRAWS, DICE -> "found";
            case HEALTH -> "mend";
            default -> null;
        };
    }

    private void later(java.util.List<Runner> runners, long when, SoundBook.Part p) {
        if (p == null || p.event() == null) return;
        runners.add(t -> {
            if (t < when) return true;
            SoundCue.sound(player, p.event(), p.volume(), p.pitch());
            return false;
        });
    }
}
