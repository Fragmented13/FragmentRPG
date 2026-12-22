package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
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
        // the d20 rules: a roll's reading says its word and the die it kept (Crit 19, Graze 6, Miss 3); a word alone
        // (Payback, Vigil, Cowers) says itself. A basic look until the art pass (Angel, Dec 12)
        String said = c.word;
        String shown = switch (c.what) {
            case "damage", "graze", "burn", "struck" -> "-" + amount;
            case "crit" -> "-" + amount + "!";
            case "heal" -> "+" + amount;
            case "miss" -> said != null ? said : "miss";
            case "steady" -> "steady";
            case "word" -> said;
            default -> null;
        };
        if (shown == null) return;
        if (b.look.ownNumbers()) {
            ours(b, c, u, amount, said, now);
            return;
        }
        boolean hurt = c.what.equals("damage") || c.what.equals("graze") || c.what.equals("crit") || c.what.equals("burn") || c.what.equals("struck");
        if (u.player || !u.live() || !hurt) {
            int row = b.partyIndex(u);
            String text = hurt && said != null ? said + "  " + shown : shown;
            if (row >= 0 && b.hud != null) pop(b, row, text, hurt ? BattleHud.RED : c.what.equals("heal") ? "#9fe39a" : BattleHud.INK, now);
            // an enemy has no row, and the game shows a number only for damage: its word stands over it (0.1.19; until
            // then a miss on an enemy showed nothing: a bear ran in, ran back, and no word said why)
            else if (row < 0 && u.live()) over(b, u, Character.toUpperCase(text.charAt(0)) + text.substring(1), now, c.lasts > 0 ? c.lasts : POP_MS);
            if (!u.player && u.live() && c.what.equals("heal")) EffectCue.particle(b, b.look.effect("heal", null), EffectCue.chest(u), 0.8f);
            return;
        }
        if (said != null) over(b, u, said, now);       // the reading over the game's own number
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

    /**
     * look.json kit.numbers "hud": the interface draws the number and its word over the body, larger than the game's own (Pops).
     * An enemy still takes the damage for real, so that its body answers it, but from nobody: the game shows a number only to
     * the player who caused the damage, so it shows none.
     */
    private static void ours(Battle b, Cue c, BattleUnit u, int amount, String said, long now) {
        boolean mine = b.partyIndex(u) >= 0;
        // "Crit 19" is a word and the die: the die stands on the ribbon, so the word alone stands over the body
        String word = said == null ? null : said.replaceAll("\\s+\\d+$", "");
        Pops.Tone tone = switch (c.what) {
            case "crit" -> mine ? Pops.Tone.HURT_CRIT : Pops.Tone.CRIT;
            case "damage", "struck" -> mine ? Pops.Tone.HURT : Pops.Tone.HIT;
            case "graze" -> mine ? Pops.Tone.HURT_GRAZE : Pops.Tone.GRAZE;
            case "burn" -> mine ? Pops.Tone.HURT_GRAZE : Pops.Tone.BURN;
            case "heal" -> Pops.Tone.HEAL;
            default -> null;
        };
        String number = tone == null || amount <= 0 ? null : c.what.equals("heal") ? "+" + amount : c.what.equals("crit") ? amount + "!" : Integer.toString(amount);
        String hex = c.what.equals("crit") ? BattleHud.SIG : c.what.equals("heal") ? BattleHud.GREEN : BattleHud.INK;
        if (word == null) word = switch (c.what) {
            case "crit" -> "Critical hit";
            case "miss" -> "Miss";
            case "steady" -> "Steady";
            case "burn" -> "Burn";
            default -> null;
        };
        if (number == null && word == null) return;
        b.pops.show(u, tone == null ? Pops.Tone.HIT : tone, number, word == null ? null : Deck.cap(word), hex, now, c.lasts > 0 && number == null ? Math.max(POP_MS, c.lasts) : POP_MS);
        if (u.live() && !u.player && c.what.equals("heal")) EffectCue.particle(b, b.look.effect("heal", null), EffectCue.chest(u), 0.8f);
        if (mine || !u.live() || number == null || c.what.equals("heal")) return;
        try {
            DamageCause cause = DamageCause.getAssetMap().getAsset(b.look.cause(c.what.equals("burn") ? "burn" : c.text));
            DamageSystems.executeDamage(u.ref, b.store(), new Damage(Damage.NULL_SOURCE, cause == null ? DamageCause.PHYSICAL : cause, amount));
        } catch (RuntimeException e) {
            Quiet.once("a blow on a body", e);
        }
        if (c.what.equals("crit")) EffectCue.particle(b, b.look.effect("crit", null), EffectCue.chest(u), 0f);
    }

    /** The damage's source: the player, so that he sees the number; no source if he is gone. */
    static Damage.Source source(Ref<EntityStore> player) {
        return player != null && player.isValid() ? new Damage.EntitySource(player) : Damage.NULL_SOURCE;
    }

    /**
     * A word over a unit for a moment: its nameplate says it ("Miss", "Steady", "+12"), then says its name again. A
     * nameplate whose text changes was tried every tick on seven units (check 8). The unit keeps the word itself
     * (BattleUnit.plate), so whatever else sets the plate meanwhile sets the word; a later word takes the plate over,
     * and the earlier one's end leaves it alone.
     */
    static void over(Battle b, BattleUnit u, String word, long now) {
        over(b, u, word, now, POP_MS);
    }

    /** A word that stays for ms. */
    static void over(Battle b, BattleUnit u, String word, long now, long ms) {
        if (u.down || !u.plateShown) return;
        long until = now + ms;
        u.word = word;
        u.wordUntil = until;
        plate(b, u);
        b.runners.add(t -> {
            if (t < until) return true;
            if (u.wordUntil == until) {
                u.word = null;
                plate(b, u);
            }
            return false;
        });
    }

    private static void plate(Battle b, BattleUnit u) {
        if (!u.live()) return;
        try {
            b.store().ensureAndGetComponent(u.ref, Nameplate.getComponentType()).setText(u.plate());
        } catch (RuntimeException e) {
            Quiet.once("a word over a unit", e);
        }
    }

    /** A number over a party member whose own body the game shows none for, gone again a moment later (kit.numbers "game"). */
    static void pop(Battle b, int row, String text, String hex, long now) {
        b.pops.show(b.party.get(row), Pops.Tone.HURT, null, text, hex, now, POP_MS);
    }
}
