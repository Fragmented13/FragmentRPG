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

    /** How long a fallen unit lies before it goes (its Death clip, roughly). */
    static final long DOWN_MS = 1400;
    private static final Map<String, ItemPlayerAnimations> SETS = new ConcurrentHashMap<>();

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        if (u == null || !u.live()) return;
        Look.Clip clip = u.look.clips().get(c.what);
        if (clip == null && c.what.equals("hurt-burn")) clip = u.look.clips().get("hurt");
        if (clip != null) play(b.store(), u.ref, clip);
        String sound = u.look.sounds().get(c.what.equals("hurt-burn") ? "hurt" : c.what);
        if (sound != null) SoundCue.sound(b, sound, 1f);
        if (c.what.equals("down")) {
            u.down = true;
            if (!u.player) u.removeAt = now + DOWN_MS;
        } else if (c.what.equals("up")) {
            u.down = false;
            u.removeAt = -1;
        }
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
