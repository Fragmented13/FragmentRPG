package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.UnitDef;

import java.util.List;

/**
 * Whether a hero's flip is worth offering (the d20 board of Dec 11, point 2): the rules ask for every roll of a hero
 * with a flip left, and the fight stops for the player only when turning a die over reads better: more damage, a
 * kill, a better degree (a rider, a keyword), an undead held, the Mage's Afterglow. Otherwise the dice are kept at
 * once. No Hytale in here.
 */
final class Flips {
    private Flips() { }

    /** The die whose turning over reads best for the party, if it reads better than the dice as they lie; -1 if none does. */
    static int worth(Rules k, Roll r) {
        if (r == null || r.actor.flips <= 0) return -1;
        double base = score(k, r, r.readings), best = base;
        int die = -1;
        for (int i = 0; i < r.dice.length; i++) {
            double sc = score(k, r, r.read(k, r.alt(i)));
            if (sc > best + 1e-9) {
                best = sc;
                die = i;
            }
        }
        return die;
    }

    /** What these readings are worth to the party: an undead held, a kill, damage, then a better degree. */
    static double score(Rules k, Roll r, List<Roll.Reading> readings) {
        double sc = 0;
        for (Roll.Reading o : readings) {
            if (r.holds()) {
                sc += o.degree >= Dice.HIT ? 1000 : 0;
                continue;
            }
            sc += o.damage + (o.kills ? 10000 : 0) + 0.5 * o.degree;
        }
        if (glows(k, r, readings)) for (Roll.Reading o : readings) if (o.degree > Dice.MISS) sc += o.damage * Param.param(k, r.actor, "ECHO");
        return sc;
    }

    /** Her spell lands again where it struck when its die shows AFTERGLOW or more (the Mage's reaction). */
    static boolean glows(Rules k, Roll r, List<Roll.Reading> readings) {
        return r.actor.reaction == UnitDef.Reaction.AFTERGLOW && k.AFTERGLOW > 0 && Param.sparam(r.actor, r.skill, "cost") > 0
                && !readings.isEmpty() && readings.get(0).terms.spell() && readings.get(0).kept >= Param.param(k, r.actor, "AFTERGLOW");
    }

    /**
     * "7: miss", "14: hit, 23", "20: crit, 41, kills", "15/10: hit, 22, Afterglow": what one die's reading would do, for
     * the card. The Afterglow is named: a flip offered for it alone read the same hit on both lines (seen Dec 12).
     */
    static String says(Rules k, Roll r, List<Roll.Reading> readings, int[] dice) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < dice.length; i++) b.append(i == 0 ? "" : "/").append(dice[i]);
        if (readings.isEmpty()) return b.toString();
        Roll.Reading o = readings.get(0);
        b.append(": ").append(r.holds() ? (o.degree >= Dice.HIT ? "holds" : "stands") : switch (o.degree) {
            case Dice.CRIT -> "crit";
            case Dice.HIT -> "hit";
            case Dice.GRAZE -> "graze";
            default -> "miss";
        });
        if (!r.holds()) {
            int sum = 0;
            boolean kills = false;
            for (Roll.Reading x : readings) {
                sum += x.damage;
                kills |= x.kills;
            }
            if (sum > 0) b.append(", ").append(sum);
            if (kills) b.append(", kills");
            if (sum > 0 && glows(k, r, readings)) b.append(", Afterglow");
        }
        return b.toString();
    }

    /** The same in a sentence's words: "a 7: a miss", "a 14: a hit for 23", "15 and 10: a critical hit for 41, and one falls", "a 15: a hit for 70, and 35 more from Afterglow". */
    static String tells(Rules k, Roll r, List<Roll.Reading> readings, int[] dice) {
        if (readings.isEmpty()) return numbers(dice);
        Roll.Reading o = readings.get(0);
        if (r.holds()) return numbers(dice) + (o.degree >= Dice.HIT ? ": it holds" : ": it does not hold");
        int sum = 0, falls = 0, more = 0;
        for (Roll.Reading x : readings) {
            sum += x.damage;
            if (x.kills) falls++;
        }
        if (sum > 0 && glows(k, r, readings)) {             // the same hit twice read as no difference at all (seen Dec 24)
            for (Roll.Reading x : readings) if (x.degree > Dice.MISS) more += Math.max(1, (int) Math.round(x.damage * Param.param(k, r.actor, "ECHO")));
        }
        return tells(dice, o.degree, sum, falls, more);
    }

    /** "a 7", "15 and 10". */
    private static String numbers(int[] dice) {
        StringBuilder b = new StringBuilder(dice.length == 1 ? article(dice[0]) + " " + dice[0] : "");
        if (dice.length > 1) for (int i = 0; i < dice.length; i++) b.append(i == 0 ? "" : i == dice.length - 1 ? " and " : ", ").append(dice[i]);
        return b.toString();
    }

    /** The words of a blow's dice: how it went, what it takes in all, how many fall, and what Afterglow adds. */
    static String tells(int[] dice, int degree, int sum, int falls, int more) {
        StringBuilder b = new StringBuilder(numbers(dice)).append(switch (degree) {
            case Dice.CRIT -> ": a critical hit";
            case Dice.HIT -> ": a hit";
            case Dice.GRAZE -> ": half a hit";
            default -> ": a miss";
        });
        if (sum > 0) b.append(" for ").append(sum);
        if (falls > 0) b.append(falls == 1 ? ", and one falls" : ", and " + falls + " fall");
        if (more > 0) b.append(", and ").append(more).append(" more from Afterglow");
        return b.toString();
    }

    private static String article(int n) {
        return n == 8 || n == 11 || n == 18 ? "an" : "a";
    }
}
