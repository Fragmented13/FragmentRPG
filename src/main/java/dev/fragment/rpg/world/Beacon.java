package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.SoundCategory;
import com.hypixel.hytale.server.core.asset.type.particle.config.ParticleSystem;
import com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent;
import com.hypixel.hytale.server.core.universe.world.ParticleUtil;
import com.hypixel.hytale.server.core.universe.world.SoundUtil;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

import java.util.List;

/**
 * What stands over what waits, for the one player it waits for: the tall golden light (tools/way_fx.py), its flare, the small lights
 * along the road, and its call, which comes from where it is and grows louder as he comes near. Nothing of it stays: a light
 * that is not sent again is gone in two seconds. On the land's own thread.
 */
final class Beacon {
    static final String LIGHT = "Rpg_Way_Light", FLARE = "Rpg_Way_Flare", WISP = "Rpg_Way_Wisp";
    /** The light is sent again at half its life, ms: the two that then burn at once make one steady light. */
    static final long EVERY = 1200;
    /**
     * Its call, and the sound of a step that opens: the game's own, short, soft and low (measured by the sound lane in 0.8.3's
     * files: 1.7 s and -30 LUFS; 4.8 s and -26). Heard from this near at the farthest: a sound of the game carries 16 blocks and more.
     */
    static final String CALL = "SFX_Stamina_Potion_Success", OPENS = "SFX_Memories_Unlock_Local";
    /** Ours for the two since the night of Dec 24 (look.json sounds wayCalls, wayOpens): the call is heard every few seconds of the way, and was a potion's. */
    private final Look look;
    private static final double NEAR = 5;

    private final boolean lights;
    private Vector3d at;
    private boolean burns = true;
    private long next;

    /** lights: false where the walk goes without them (look.json walk.light); what waits is still heard. */
    Beacon(boolean lights, Look look) {
        this.lights = lights;
        this.look = look;
    }

    /** A sound of ours by its role, while ours are played; else the game's. */
    String sound(String role, String theirs) {
        String ours = look != null && look.ours() ? look.sound(role, null) : null;
        return ours == null ? theirs : ours;
    }

    /** The light stands here from now on; null: nowhere. A new place begins with a flare. */
    void stand(Vector3d p) {
        if (p == null) at = null;
        else if (at == null || at.distance(p) > 0.5) {
            at = new Vector3d(p);
            next = 0;
        }
    }

    /** The same light, its true place known now. */
    void move(Vector3d p) {
        if (at != null) at = new Vector3d(p);
    }

    /** Whether it burns: not while he stands before the thing itself. */
    void burn(boolean on) {
        burns = on;
    }

    /** Every tick: the light is sent again when it is due. */
    void tick(Store<EntityStore> store, Ref<EntityStore> me, long now) {
        if (at == null || !burns || now < next) return;
        next = now - next > 3 * EVERY ? now + EVERY : next + EVERY;
        send(store, me, LIGHT, at);
    }

    void flare(Store<EntityStore> store, Ref<EntityStore> me) {
        if (at != null) send(store, me, FLARE, at);
    }

    void wisp(Store<EntityStore> store, Ref<EntityStore> me, Vector3d p) {
        send(store, me, WISP, p);
    }

    /** A system for him alone, however far: the short forms of the game's call reach 75 blocks. */
    private void send(Store<EntityStore> store, Ref<EntityStore> me, String system, Vector3d p) {
        if (!lights) return;
        try {
            if (ParticleSystem.getAssetMap().getAsset(system) == null) {
                Quiet.note("no particle system named " + system + ": the light over what waits does not show");
                return;
            }
            ParticleUtil.spawnParticleEffect(system, p, List.of(me), store);
        } catch (RuntimeException e) {
            Quiet.once("the light over what waits", e);
        }
    }

    /** What waits calls: heard from its side, as loud as the guide says (0 to 1). */
    void call(Store<EntityStore> store, Ref<EntityStore> me, Vector3d ears, Vector3d from, double loud) {
        double dx = from.x - ears.x, dz = from.z - ears.z, l = Math.max(1e-6, Math.hypot(dx, dz)), d = Math.min(NEAR, l);
        try {
            String call = sound("wayCalls", CALL);
            int i = SoundEvent.getAssetMap().getIndex(call);
            if (i == Integer.MIN_VALUE || i == 0) {
                Quiet.note("no sound named " + call);
                return;
            }
            SoundUtil.playSoundEvent3dToPlayer(me, i, SoundCategory.SFX, ears.x + dx / l * d, ears.y + 1.5, ears.z + dz / l * d, (float) (1.6 * loud), 1f, store);
        } catch (RuntimeException e) {
            Quiet.once("the call of what waits", e);
        }
    }
}
