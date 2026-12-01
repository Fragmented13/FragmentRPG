package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.server.core.modules.entity.damage.Damage;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageCause;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageSystems;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Cue;

/**
 * NUMBER cues. On an NPC a hit's number is Hytale's own damage number, in the colour of the element's damage cause: the
 * NPC takes the damage for real, and its health is set far too high for the fight's numbers to matter (Battle.hold). The
 * player's character never takes real damage, so its numbers show over its plate in the party's corner.
 *
 * Hytale shows a damage number only to the player who caused the damage (0.7.7: DamageSystems.EntityUIEvents queues the
 * number for the source's viewer, and only when the source is an entity that is a player). So every hit is dealt with
 * the player as its source, whoever struck in the fight; with no source, as in the first build, nobody saw a number.
 */
final class NumberCue {
    private NumberCue() { }

    static final long POP_MS = 900;

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        if (u == null) return;
        int amount = Double.isNaN(c.to) ? 0 : (int) Math.round(c.to);
        String shown = switch (c.what) {
            case "damage", "burn" -> "-" + amount;
            case "crit" -> "-" + amount + "!";
            case "heal" -> "+" + amount;
            case "miss" -> "miss";
            case "steady" -> "steady";
            default -> null;
        };
        if (shown == null) return;
        boolean hurt = c.what.equals("damage") || c.what.equals("crit") || c.what.equals("burn");
        if (u.player || !u.live() || !hurt) {
            int row = b.partyIndex(u);
            if (row >= 0 && b.hud != null) pop(b, row, shown, hurt ? BattleHud.RED : c.what.equals("heal") ? "#9fe39a" : BattleHud.INK, now);
            if (!u.player && u.live() && c.what.equals("heal")) EffectCue.particle(b, b.look.effect("heal", null), EffectCue.chest(u), 0.8f);
            return;
        }
        if (amount <= 0) return;
        String element = c.what.equals("burn") ? "burn" : c.text;
        try {
            DamageCause cause = DamageCause.getAssetMap().getAsset(b.look.cause(element));
            if (cause == null) cause = DamageCause.PHYSICAL;
            DamageSystems.executeDamage(u.ref, b.store(), new Damage(source(b.player.getReference()), cause, amount));
        } catch (RuntimeException e) {
            Quiet.once("a damage number", e);
        }
        if (c.what.equals("crit")) EffectCue.particle(b, b.look.effect("crit", null), EffectCue.chest(u), 0f);
    }

    /** The damage's source: the player, so that he sees the number; no source if he is gone. */
    static Damage.Source source(Ref<EntityStore> player) {
        return player != null && player.isValid() ? new Damage.EntitySource(player) : Damage.NULL_SOURCE;
    }

    /** A number on a party member's row, gone again a moment later. */
    static void pop(Battle b, int row, String text, String hex, long now) {
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.partyPop(cmd, row, text, hex);
        b.hud.send(cmd);
        long until = now + POP_MS;
        b.runners.add(t -> {
            if (t < until) return true;
            UICommandBuilder off = new UICommandBuilder();
            BattleHud.partyPop(off, row, "", null);
            b.hud.send(off);
            return false;
        });
    }
}
