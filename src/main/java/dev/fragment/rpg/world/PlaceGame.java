package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.SoundCategory;
import com.hypixel.hytale.server.core.asset.type.particle.config.ParticleSystem;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent;
import com.hypixel.hytale.server.core.universe.world.ParticleUtil;
import com.hypixel.hytale.server.core.universe.world.SoundUtil;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Journey;
import org.joml.Vector3d;

import java.util.List;

/**
 * A place with a game of its own (the Singing Stones, the Lantern Fox). OnFoot stands it when the place is dressed and asks it every
 * tick while he is in it: it moves its lights, its bodies and its blocks, and says to the rules what came of it by the two words every place
 * has, a thing touched and a slip. It says one line at a time, what to do now, and nothing of it outlives the place.
 */
abstract class PlaceGame {
    final OnFoot o;
    /** The site as the journey reads it, and as Sites made it (null on bare ground). */
    final Site site, raw;

    PlaceGame(OnFoot o, Site site, Site raw) {
        this.o = o;
        this.site = site;
        this.raw = raw;
    }

    /** The game of a place, or null for one that has none. */
    static PlaceGame of(OnFoot o, Store<EntityStore> store, Journey.Place p, Site site, Site raw) {
        return switch (p.id()) {
            case "stones" -> new Ring(o, site, raw);
            case "fox" -> new FoxRun(o, store, site, raw);
            default -> null;
        };
    }

    /** The journey is at this place, for the first time or after something here was touched. */
    abstract void step(Store<EntityStore> store, Journey.Place p);

    /** One tick while he walks about in it. It may move the journey on (told): then it is not asked again before the next one. */
    abstract void tick(Store<EntityStore> store, Ref<EntityStore> me, Journey.Place p, long now, double dt, Vector3d at);

    /** What to do now, in 28 letters at the most (foot.Next.LETTERS); null: what the guide says. */
    abstract String line(Journey.Place p);

    /** What is counted, for the small line under it, or null. */
    abstract String status(Journey.Place p);

    /** What is near and what it does, {name, what}, or null for what every place says of its things. */
    String[] hint(Journey.Place p, Vector3d at) {
        return null;
    }

    /** Whether a hand may be put on this thing now: by its own rules nothing here is taken by hand. */
    boolean may(Journey.Thing t) {
        return false;
    }

    /** Where one who plays it goes now (the robot): well, or, badly, as one who gets it wrong. Null: he stands still. */
    abstract Vector3d goes(Journey.Place p, Vector3d at, boolean well);

    /** Everything of its own goes: he has left, or a fight begins here. */
    abstract void remove(Store<EntityStore> store);

    // ---- what both show and sound with

    /** A system of particles for him alone. */
    void shows(Store<EntityStore> store, Ref<EntityStore> me, String system, double x, double y, double z) {
        try {
            if (ParticleSystem.getAssetMap().getAsset(system) == null) {
                Quiet.note("no particle system named " + system + ": a light of this place does not show");
                return;
            }
            ParticleUtil.spawnParticleEffect(system, new Vector3d(x, y, z), List.of(me), store);
        } catch (RuntimeException e) {
            Quiet.once("a light of " + site.id(), e);
        }
    }

    /** A sound from where it is made. */
    void sounds(Store<EntityStore> store, Ref<EntityStore> me, String event, double x, double y, double z, float loud) {
        try {
            int i = SoundEvent.getAssetMap().getIndex(event);
            if (i == Integer.MIN_VALUE || i == 0) {
                Quiet.note("no sound named " + event);
                return;
            }
            SoundUtil.playSoundEvent3dToPlayer(me, i, SoundCategory.SFX, x, y, z, loud, 1f, store);
        } catch (RuntimeException e) {
            Quiet.once("a sound of " + site.id(), e);
        }
    }

    /** The others stand where they can watch (the places "wait:1" and on). */
    void bandWaits() {
        int k = 0;
        for (int s = 0; s < o.band.members.size(); s++) {
            if (s == o.band.mine) continue;
            Spot w = site.things().get("wait:" + ++k);
            if (w != null) o.band.send(s, w, o.band.clip(s, "watch"));
        }
    }

    static boolean over(Vector3d at, Spot plate, double half) {
        return plate != null && Math.abs(at.x - plate.at().x) <= half && Math.abs(at.z - plate.at().z) <= half && Math.abs(at.y - plate.at().y) < 1.3;
    }
}
