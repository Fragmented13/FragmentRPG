package dev.fragment.rpg.rules;

/**
 * The two ways the rules round and add up, and how attribute points are shared out. Plain functions of their
 * arguments. What a roll needs and what a blow does are in {@link Dice}.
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
     * now and then, which is enough to turn a choice between two near-equal options.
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
}
