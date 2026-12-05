package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.entityeffect.config.EntityEffect;
import com.hypixel.hytale.server.core.asset.type.entityeffect.config.OverlapBehavior;
import com.hypixel.hytale.server.core.entity.effect.EffectControllerComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Cue;

/**
 * TINT cues: the hit unit flashes white, then shows its element's colour for the rest of the cue's length. The flash
 * is a ModelVFX of the pack's carried by an entity effect (look.json flash; seen in the game Dec 5, check 18), the
 * colour one of our own tint effects (Server/Entity/Effects/FragmentRPG, one an element). Both are added in the same
 * instant: the flash lies over the colour while it lasts, so no frame between the two shows the unit as it was. A
 * blow with no element of its own (look.json flash.bare: plain) has the flash alone, so its picture is not laid
 * over a unit painted white for a quarter second. Without a flash (an old cue, or the effect not loaded) the colour
 * has the whole length, as until 0.1.21.
 */
final class TintCue {
    private TintCue() { }

    static void play(Battle b, Cue c) {
        BattleUnit u = b.of(c.unit);
        if (u == null || !u.live()) return;
        int ms = Math.max(1, c.lasts);
        int flash = Double.isNaN(c.to) ? 0 : (int) Math.min(ms, Math.round(c.to));
        String fx = b.look.flash();
        boolean flashed = flash > 0 && fx != null && effect(b.store(), u.ref, fx, flash / 1000f);
        if (flashed && b.look.bare(c.what)) return;
        tint(b, u, c.what, ms / 1000f);
    }

    static boolean tint(Battle b, BattleUnit u, String element, float seconds) {
        return tint(b.store(), u.ref, element, seconds);
    }

    /** An element's tint on an entity for a time. False if the effect is not loaded or the entity takes no effects. */
    static boolean tint(Store<EntityStore> store, Ref<EntityStore> ref, String element, float seconds) {
        String id = "FragmentRPG_Tint_" + Character.toUpperCase(element.charAt(0)) + element.substring(1);
        try {
            EntityEffect fx = EntityEffect.getAssetMap().getAsset(id);
            if (fx == null) fx = EntityEffect.getAssetMap().getAsset("FragmentRPG_Tint_Plain");
            if (fx == null) {
                Quiet.note("no tint effect " + id);
                return false;
            }
            EffectControllerComponent ec = store.getComponent(ref, EffectControllerComponent.getComponentType());
            if (ec == null) return false;
            return ec.addEffect(ref, fx, seconds, OverlapBehavior.OVERWRITE, store);
        } catch (RuntimeException e) {
            Quiet.once("tint " + id, e);
            return false;
        }
    }

    /** One of the pack's entity effects on an entity for a time, by its id. False if it is not loaded or the entity takes no effects. */
    static boolean effect(Store<EntityStore> store, Ref<EntityStore> ref, String id, float seconds) {
        try {
            EntityEffect fx = EntityEffect.getAssetMap().getAsset(id);
            if (fx == null) {
                Quiet.note("no entity effect " + id);
                return false;
            }
            EffectControllerComponent ec = store.getComponent(ref, EffectControllerComponent.getComponentType());
            if (ec == null) return false;
            return ec.addEffect(ref, fx, seconds, OverlapBehavior.OVERWRITE, store);
        } catch (RuntimeException e) {
            Quiet.once("effect " + id, e);
            return false;
        }
    }
}
