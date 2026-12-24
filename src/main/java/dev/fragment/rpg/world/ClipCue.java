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
        if (sound != null) b.desk.voice(sound);
        if (c.what.equals("down")) {
            u.down = true;
            if (!u.player && u.unit.side != 0) {
                Battle.die(b, u, now);      // an enemy: Hytale's own death, without loot
                return;
            }
            // an ally or the hero: down until it is revived or the fight ends. The hero stood at 0 health for two
            // whole fights (fault 2): clips.json gave the player no down clip, and this method passed the player by.
            lieDown(b, u, now);
            OnFoot.piece("what burns on over the fallen", () -> Fallen.falls(b, u, now));
            b.reframe();
            return;
        }
        if (c.what.equals("up")) {
            u.down = false;
            Fallen.rises(u, now);
            u.rose = now;
            u.removeAt = -1;
            b.reframe();
            AnimationUtils.stopAnimation(u.ref, AnimationSlot.Action, true, b.store());
            if (!u.player) Battle.pose(b.store(), u.ref, false);
        }
        if (u.down) return;                                  // a unit that lies down plays nothing over its lying pose
        MarkCue.saw(b, u, c.what, now);
        Look.Clip clip;
        if (c.text != null) {                                // the stage has picked it (stage.Clips), to land on its moment
            clip = Look.Clip.parse(c.text);
            if (clip == null) {                              // no clip here; run and ease let go of the one it is in
                if (c.what.equals("run") || c.what.equals("ease")) stop(b, u);
                return;
            }
        } else {
            clip = u.look.clips().get(c.what);
            if (clip == null && c.what.equals("hurt-burn")) clip = u.look.clips().get("hurt");
        }
        if (clip != null && clip.set() == null && !u.player && !worn(b.store(), u.ref, clip.name())) {
            clip = u.look.clips().get(c.what);               // a set of our people's model, on a stand-in that has not got it
        }
        if (clip != null) {
            u.clipped = true;                                // Battle.settleSoon leaves its slots alone from now on
            play(b.store(), u.ref, clip);
        }
    }

    /** Whether the model a body wears has an animation set of this name. */
    static boolean worn(Store<EntityStore> store, Ref<EntityStore> ref, String set) {
        var m = store.getComponent(ref, com.hypixel.hytale.server.core.modules.entity.component.ModelComponent.getComponentType());
        return m == null || m.getModel() == null || m.getModel().getAnimationSetMap() == null || m.getModel().getAnimationSetMap().containsKey(set);
    }

    /** A body lets go of the clip on its Action slot: it runs, or stands as it does when nothing plays. */
    private static void stop(Battle b, BattleUnit u) {
        try {
            AnimationUtils.stopAnimation(u.ref, AnimationSlot.Action, true, b.store());
        } catch (RuntimeException e) {
            Quiet.once("letting a body go", e);
        }
    }

    /** The hero stands up when the fight ends, whatever it was doing: whatever plays on its Action slot is stopped. */
    static void release(Store<EntityStore> store, Ref<EntityStore> player) {
        try {
            AnimationUtils.stopAnimation(player, AnimationSlot.Action, true, store);
        } catch (RuntimeException e) {
            Quiet.once("letting the hero stand", e);
        }
    }

    /** A unit that is down is put into its lying pose again (the hero's is lost when its hand changes slot: Battle.keepDown). */
    static void lie(Battle b, BattleUnit u) {
        Look.Clip lie = u.look.clips().get("lie");
        if (lie != null && u.live()) play(b.store(), u.ref, lie);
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
