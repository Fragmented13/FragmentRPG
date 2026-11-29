package dev.fragment.rpg.rules;

/**
 * SplitMix64. Every random draw of the rules comes from one of these, so the same seed and the same orders play the
 * same fight, here and in the reference model ({@code rules/rules_v0.py}, class Rng).
 */
public final class Rng {
    private long s;

    public Rng(long seed) {
        s = seed;
    }

    public long next() {
        s += 0x9E3779B97F4A7C15L;
        long z = s;
        z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
        z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
        return z ^ (z >>> 31);
    }

    /** A number from 0 up to, never reaching, 1: the top 53 bits of the next draw. */
    public double unit() {
        return (next() >>> 11) / 9007199254740992.0;
    }

    /** One draw: an index among the first n weights, each as likely as its weight. */
    public int pick(double[] weights, int n) {
        double r = unit() * Stats.sum(weights, n);
        for (int i = 0; i < n; i++) {
            r -= weights[i];
            if (r < 0) return i;
        }
        return n - 1;
    }

    /** One draw: an index from 0 to n - 1, each as likely as the others. */
    public int pick(int n) {
        double r = unit() * n;
        for (int i = 0; i < n; i++) {
            r -= 1.0;
            if (r < 0) return i;
        }
        return n - 1;
    }
}
