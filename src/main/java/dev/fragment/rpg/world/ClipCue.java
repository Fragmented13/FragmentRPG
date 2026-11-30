package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.asset.type.itemanimation.config.ItemPlayerAnimations;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Cue;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * CLIP cues: a unit plays the clip clips.json gives its role. A model's own animation set (Idle, Hurt, Death, Alerted)
 * plays by name; an attack is a clip of an item-animation set, which is how Hytale's creatures attack (Bear_Grizzly_Default
 * holds Stomp and the swipes). The player's hero plays the item-animation sets of a weapon (Staff, Default). A unit that
 * falls is taken away once its death clip has played. Its own sounds come with its hurt and down clips.
 */
final class ClipCue {
    private ClipCue() { }

    private static final Map<String, ItemPlayerAnimations> SETS = new ConcurrentHashMap<>();

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        if (u == null || !u.live()) return;
        String sound = u.look.sounds().get(c.what.equals("hurt-burn") ? "hurt" : c.what);
        if (sound != null) SoundCue.sound(b, sound, 1f);
        if (c.what.equals("down") && !u.player) {
            u.down = true;
            if (u.unit.side != 0) {
                Battle.die(b, u, now);      // an enemy: Hytale's own death, without loot
                return;
            }
            lieDown(b, u, now);             // an ally: down until it is revived
            return;
        }
        if (c.what.equals("up")) {
            u.down = false;
            u.removeAt = -1;
            if (!u.player) {
                AnimationUtils.stopAnimation(u.ref, AnimationSlot.Action, true, b.store());
                Battle.pose(b.store(), u.ref, false);
            }
        }
        Look.Clip clip = u.look.clips().get(c.what);
        if (clip == null && c.what.equals("hurt-burn")) clip = u.look.clips().get("hurt");
        if (clip != null) play(b.store(), u.ref, clip);
        if (c.what.equals("down")) u.down = true;
    }

    /**
     * An ally that falls plays its Death clip, then lies in its Sleep clip until a Revival stands it up ("up"). A
     * clip played on the Action slot ends and gives the unit back its standing pose, so the Death clip alone fell and
     * stood again (check 1, Nov 29). Sleep loops (its Looping is unset in the models, as Idle's is), and the lane engine
     * keeps its frozen plants lying down with it in the same game. The fight never takes an ally away while it is down.
     */
    private static void lieDown(Battle b, BattleUnit u, long now) {
        u.removeAt = -1;
        Look.Clip death = u.look.clips().get("down");
        if (death != null) play(b.store(), u.ref, death);
        Look.Clip lie = u.look.clips().get("lie");
        if (lie == null) return;
        long at = now + Math.max(0, u.look.downMs() - 60);
        b.runners.add(t -> {
            if (t < at) return true;
            if (u.down && u.live()) play(b.store(), u.ref, lie);
            return false;
        });
    }

    /**
     * Plays a clip on an entity's Action slot from its start. False if the clip's set is not loaded. Every short form of
     * AnimationUtils.playAnimation leaves the entity's own client out (0.7.7: they pass false for "send to self"), so a
     * clip played on the player reached everyone but the player himself (check 6 in the first play session). The long
     * forms are used, with true; for an NPC it changes nothing.
     */
    static boolean play(Store<EntityStore> store, Ref<EntityStore> ref, Look.Clip clip) {
        try {
            AnimationUtils.stopAnimation(ref, AnimationSlot.Action, true, store);
            if (clip.set() == null) {
                AnimationUtils.playAnimation(ref, AnimationSlot.Action, null, clip.name(), true, store);
                return true;
            }
            ItemPlayerAnimations set = set(clip.set());
            if (set == null) {
                Quiet.note("no item-animation set named " + clip.set());
                return false;
            }
            AnimationUtils.playAnimation(ref, AnimationSlot.Action, set.getId(), clip.name(), true, store);
            return true;
        } catch (RuntimeException e) {
            Quiet.once("clip " + clip, e);
            return false;
        }
    }

    /**
     * An item-animation set by its id, or by the end of its id: the ids may carry the folders they sit in
     * (NPC/Beast/Bear_Grizzly/Bear_Grizzly_Default), so "Bear_Grizzly_Default" finds it either way.
     */
    static ItemPlayerAnimations set(String name) {
        ItemPlayerAnimations hit = SETS.get(name);
        if (hit != null) return hit;
        var map = ItemPlayerAnimations.getAssetMap();
        ItemPlayerAnimations a = map.getAsset(name);
        if (a == null) {
            for (String key : map.getAssetMap().keySet()) {
                if (key.equals(name) || key.endsWith("/" + name) || key.equalsIgnoreCase(name)) {
                    a = map.getAsset(key);
                    break;
                }
            }
        }
        if (a != null) SETS.put(name, a);
        return a;
    }
}
