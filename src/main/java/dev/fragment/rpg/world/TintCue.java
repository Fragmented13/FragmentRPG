package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.entityeffect.config.EntityEffect;
import com.hypixel.hytale.server.core.asset.type.entityeffect.config.OverlapBehavior;
import com.hypixel.hytale.server.core.entity.effect.EffectControllerComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Cue;

/**
 * TINT cues: the hit unit flashes its element's colour for the hold, through one of our own entity effects
 * (Server/Entity/Effects/FragmentRPG, one an element) given the cue's length. Check 5 tries the shortest lengths.
 */
final class TintCue {
    private TintCue() { }

    static void play(Battle b, Cue c) {
        BattleUnit u = b.of(c.unit);
        if (u == null || !u.live()) return;
        tint(b, u, c.what, Math.max(1, c.lasts) / 1000f);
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
}
