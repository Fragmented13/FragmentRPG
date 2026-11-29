package dev.fragment.rpg.rules;

/**
 * The formulas: attribute points to attributes, an attack's damage and chances, and the two ways the rules round and
 * add up. Everything here is a plain function of its arguments, so the interface can show the number a skill will do
 * before the player commits to it.
 */
public final class Stats {
    private Stats() { }

    /** The attributes, in the order of every weight list: Might, Mind, Agility, Vitality, Spirit, Luck. */
    public static final int MIGHT = 0, MIND = 1, AGILITY = 2, VITALITY = 3, SPIRIT = 4, LUCK = 5;

    /** Shares points by weight: whole parts first, then one point each to the largest remainders (ties to the earlier attribute). */
    public static int[] alloc(int points, int[] weights) {
        int tot = 0;
        for (int w : weights) tot += w;
        if (tot <= 0) throw new IllegalArgumentException("attribute weights add up to " + tot);
        int n = weights.length;
        double[] rest = new double[n];
        int[] out = new int[n];
        int given = 0;
        for (int i = 0; i < n; i++) {
            double raw = (double) (points * weights[i]) / tot;
            out[i] = (int) raw;
            rest[i] = raw - out[i];
            given += out[i];
        }
        for (int left = points - given; left > 0; left--) {
            int best = -1;
            for (int i = 0; i < n; i++) if (rest[i] >= 0 && (best < 0 || rest[i] > rest[best])) best = i;
            if (best < 0) break;
            out[best]++;
            rest[best] = -1;
        }
        return out;
    }

    /** The nearest whole number, a half going up. Every amount the rules round is zero or more. */
    public static int round(double x) {
        return (int) Math.floor(x + 0.5);
    }

    /**
     * The first n numbers added the way the reference model's {@code sum()} adds them: Python (3.12 and later) carries
     * the rounding error along (Neumaier's sum) and adds it at the end. A plain running total differs in the last digit
     * for about one list in six, which is enough to turn a choice between two near-equal options.
     */
    public static double sum(double[] xs, int n) {
        double f = 0.0, c = 0.0;
        for (int i = 0; i < n; i++) {
            double x = xs[i];
            double t = f + x;
            if (Math.abs(f) >= Math.abs(x)) c += (f - t) + x;
            else c += (x - t) + f;
            f = t;
        }
        if (c != 0.0 && Double.isFinite(c)) f += c;
        return f;
    }

    /** Damage before the random spread and a crit: steps 2 to 4 of an attack in the rules tab. */
    public static double baseDamage(Rules k, Unit att, Unit tgt, Skill skill) {
        boolean magic = skill.magic;
        double stat = magic ? att.magic : att.power;
        if (skill.strike && k.STRIKE_MAGIC * att.magic > att.power) {        // a caster's Strike is a bolt
            magic = true;
            stat = k.STRIKE_MAGIC * att.magic;
        }
        double raw = stat * skill.mult;
        if (att.rally > 0) raw *= k.RALLY;
        double dfn = magic ? tgt.ward : tgt.guardStat;
        if (tgt.buffet > 0) dfn *= k.BUFFET_CUT;
        dfn = Math.max(0.0, dfn - att.pierce);
        double dmg = Math.max(k.DMG_FLOOR * raw, raw - dfn);
        if (skill.payoff != null && tgt.has(skill.payoff)) dmg *= k.PAYOFF;
        dmg *= att.out * tgt.inn;
        if (att.chill > 0) dmg *= k.CHILL_OUT;
        if (tgt.guard) dmg *= k.GUARD_CUT;
        if (tgt.coverT > 0) dmg *= 1.0 - tgt.cover;
        return dmg;
    }

    public static double hitChance(Rules k, Unit att, Unit tgt) {
        return Math.min(1.0, Math.max(k.HIT_MIN, att.accuracy - tgt.evasion));
    }

    /** What the attack does on average: hit chance, damage and the share crits add. */
    public static double expect(Rules k, Unit att, Unit tgt, Skill skill) {
        return hitChance(k, att, tgt) * baseDamage(k, att, tgt, skill) * (1.0 + att.crit * (att.critPow - 1.0));
    }

    /** The chance the skill's keyword takes, once the attack has hit. */
    public static double kwChance(Rules k, Unit att, Unit tgt, Skill skill) {
        return Math.min(1.0, Math.max(k.KW_MIN, skill.chance + k.KW_PER_POINT * (att.potency - tgt.resolve)));
    }
}
