package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.List;

/**
 * What a won fight gives, as it comes to them (Dec 24, 2026): it bursts up out of the place where the last of the enemies lay, hangs a moment, and flies to the
 * band, a piece to each in turn. Plain: where each piece is at a moment. The world stands them (world/SpoilsCue); they are only to be seen, the rules have
 * given it all already.
 */
public final class Spoils {
    /** So long a piece rises and hangs, and so long it then flies; how long after one the next goes up, ms; how long its going takes. */
    public static final int RISES = 520, FLIES = 420, GAP = 45, OFF = 230;
    /** No more pieces than this at once. */
    public static final int MOST = 14;

    /** One piece: which (rpg/pieces.json), whom it goes to by their number in the band, when it goes up. */
    public record Bit(String piece, int to, int start, double angle, double out, double high) {
        public int lands() {
            return start + RISES + FLIES;
        }

        public boolean landed(long age) {
            return age >= lands();
        }

        public boolean over(long age) {
            return age >= lands() + OFF;
        }

        /** Where it is, x, y and z, so long after the burst: from: where it bursts, to: the chest of the one it goes to now, who may walk. Null before it goes up. */
        public double[] at(long age, double[] from, double[] to) {
            long t = age - start;
            if (t < 0) return null;
            double p = Math.min(1, t / (double) RISES), wide = 1 - (1 - p) * (1 - p), up = high * (1 - Math.pow(1 - Math.min(1, p * 1.18), 2.4));
            double[] a = {from[0] + Math.cos(angle) * out * wide, from[1] + up - 0.35 * high * Math.max(0, p - 0.72), from[2] + Math.sin(angle) * out * wide};
            if (t <= RISES) return a;
            double q = Math.min(1, (t - RISES) / (double) FLIES), k = q * q * (1.7 - 0.7 * q), arc = 0.45 * Math.sin(Math.PI * k);
            return new double[]{a[0] + (to[0] - a[0]) * k, a[1] + (to[1] - a[1]) * k + arc, a[2] + (to[2] - a[2]) * k};
        }
    }

    private Spoils() { }

    /** So many of each: gold (its amount), food, potions, dice, and whether something was found; to a band of so many. */
    public static List<Bit> of(int gold, int food, int potions, int dice, boolean find, int band) {
        List<String> all = new ArrayList<>();
        int coins = gold <= 0 ? 0 : Math.min(9, 4 + gold / 5);
        List<String> rest = new ArrayList<>();
        for (int i = 0; i < Math.min(2, food); i++) rest.add("Loot_Bread");
        for (int i = 0; i < Math.min(2, potions); i++) rest.add("Loot_Potion");
        for (int i = 0; i < Math.min(2, dice); i++) rest.add("Loot_Die");
        if (find) rest.add("Loot_Find");
        for (int i = 0; i < coins; i++) {
            all.add("Loot_Coin");
            if (i % 2 == 1 && !rest.isEmpty()) all.add(rest.removeFirst());         // what is rarer comes up among the coins, not after them
        }
        all.addAll(rest);
        List<Bit> out = new ArrayList<>();
        for (int i = 0; i < Math.min(MOST, all.size()); i++) {
            boolean coin = all.get(i).equals("Loot_Coin");
            double a = i * 2.39996;                                                 // the golden angle: no two go up side by side
            out.add(new Bit(all.get(i), band <= 0 ? 0 : i % band, i * GAP, a, coin ? 0.55 + 0.30 * ((i * 7) % 5) / 4.0 : 0.35, coin ? 1.5 + 0.7 * ((i * 3) % 4) / 3.0 : 2.35));
        }
        return out;
    }

    /** How long all of it takes, ms. */
    public static int length(List<Bit> all) {
        int end = 0;
        for (Bit b : all) end = Math.max(end, b.lands() + OFF);
        return end;
    }
}
