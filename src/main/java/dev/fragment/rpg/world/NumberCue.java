package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.modules.entity.damage.Damage;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageCause;
import com.hypixel.hytale.server.core.modules.entity.damage.DamageSystems;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Cue;

/**
 * NUMBER cues. On an NPC a hit's number is Hytale's own damage number, in the colour of the element's damage cause: the
 * NPC takes the damage for real, and its health is set far too high for the fight's numbers to matter (Battle.hold). The
 * player's character never takes real damage, so its numbers show on its row of the party panel.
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
            if (row >= 0 && b.hud != null) pop(b, row, shown, now);
            if (!u.player && u.live() && c.what.equals("heal")) EffectCue.particle(b, b.look.effect("heal", null), EffectCue.chest(u), 0.8f);
            return;
        }
        if (amount <= 0) return;
        String element = c.what.equals("burn") ? "burn" : c.text;
        try {
            DamageCause cause = DamageCause.getAssetMap().getAsset(b.look.cause(element));
            if (cause == null) cause = DamageCause.PHYSICAL;
            DamageSystems.executeDamage(u.ref, b.store(), new Damage(Damage.NULL_SOURCE, cause, amount));
        } catch (RuntimeException e) {
            Quiet.once("a damage number", e);
        }
        if (c.what.equals("crit")) EffectCue.particle(b, b.look.effect("crit", null), EffectCue.chest(u), 0f);
    }

    /** A number on a party member's row, gone again a moment later. */
    static void pop(Battle b, int row, String text, long now) {
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.partyPop(cmd, row, text);
        b.hud.send(cmd);
        long until = now + POP_MS;
        b.runners.add(t -> {
            if (t < until) return true;
            UICommandBuilder off = new UICommandBuilder();
            BattleHud.partyPop(off, row, "");
            b.hud.send(off);
            return false;
        });
    }
}
