package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;

/**
 * A throw as the screen shows it (Dec 24): the dice that lie there and, for a throw against a number, the ring of twenty faces round
 * the die with what each would have done. So the rule is seen before the die lands: the lit part hits, the dim part before it does half.
 * Plain data between the stage, which puts one on a PANEL roll or dice cue ({@link Cue#thrown}), and world.Throws, which draws it.
 */
public record Throw(Way way, List<Stone> stones, String ring, boolean foe) {
    /** One die that counts, in the ring (another may lie beside it, dim); several that count alike; ours against theirs. */
    public enum Way { ONE, ROW, VERSUS }

    /** A die as it lies: as thrown, the one that does not count, a face of gold (a 20, a double), broken by a 1, shut or beaten. */
    public enum How { PLAIN, LESS, GOLD, BROKEN, DULL }

    /** face: what it shows; 0: nothing (its faces are what is told). foe: of the enemies' stone. */
    public record Stone(int face, How how, boolean foe) { }

    /** What a face does, a letter a face from 1 to 20: nothing, the 1 that always misses, half, a hit, a critical hit. */
    public static final char MISS = '.', ONE = 'x', HALF = 'h', HIT = 'l', CRIT = 'g';

    /** The most dice a row shows. */
    public static final int ROW = 5;

    public Throw {
        stones = List.copyOf(stones);
    }

    /** The lowest face that hits as this throw is read, small dice and all; 0 where nothing says one. */
    public int need() {
        if (ring == null) return 0;
        for (int f = 1; f <= 20; f++) if (ring.charAt(f - 1) == HIT || ring.charAt(f - 1) == CRIT) return f;
        return 0;
    }

    /** What the die that counts did: a letter of the ring, or 0 where there is no ring or no face. */
    public char did() {
        int f = stones.isEmpty() ? 0 : stones.getFirst().face();
        return ring == null || f < 1 || f > 20 ? 0 : ring.charAt(f - 1);
    }

    // ---- a move's roll

    /** A roll as it stands: the die it kept, and the other one beside it. */
    public static Throw of(Rules k, Roll r) {
        boolean foe = r.actor.side == Unit.ENEMIES;
        Roll.Reading one = r.readings.isEmpty() ? null : r.readings.getFirst();
        int kept = r.readings.size() == 1 ? one.kept : first(r, one);
        List<Stone> out = new ArrayList<>();
        out.add(stone(kept, foe));
        int other = r.flipped != 0 ? r.flipped : 0;
        if (other == 0 && r.dice.length == 2) other = r.dice[0] == kept ? r.dice[1] : r.dice[0];
        if (r.again != 0) other = kept == r.again ? first(r, one) : r.again;
        if (other != 0) out.add(new Stone(other, How.LESS, foe));
        return new Throw(Way.ONE, out, ring(k, r), foe);
    }

    /** (R6) A roll a Refrain answered, as it fell first. */
    public static Throw first(Rules k, Roll r) {
        boolean foe = r.actor.side == Unit.ENEMIES;
        return new Throw(Way.ONE, List.of(stone(first(r, r.readings.isEmpty() ? null : r.readings.getFirst()), foe)), ring(k, r), foe);
    }

    /** ... and the Refrain's own die, the first one beside it. */
    public static Throw again(Rules k, Roll r) {
        boolean foe = r.actor.side == Unit.ENEMIES;
        return new Throw(Way.ONE, List.of(stone(r.again, foe), new Stone(first(r, r.readings.isEmpty() ? null : r.readings.getFirst()), How.LESS, foe)), ring(k, r), foe);
    }

    private static Stone stone(int face, boolean foe) {
        return new Stone(face, face == 20 ? How.GOLD : face == 1 ? How.BROKEN : How.PLAIN, foe);
    }

    /** The die a reading kept before a Refrain's: the one die, or the higher or the lower of two by its terms. */
    private static int first(Roll r, Roll.Reading o) {
        if (r.dice.length < 2 || o == null || o.terms.mode() == 0) return r.dice[0];
        return o.terms.mode() > 0 ? Math.max(r.dice[0], r.dice[1]) : Math.min(r.dice[0], r.dice[1]);
    }

    /** What each face would have done, as the roll's own reader has it: against several, a face that hits them all is a hit, one that hits some of them half. */
    static String ring(Rules k, Roll r) {
        int again = r.again;
        r.again = 0;
        try {
            StringBuilder b = new StringBuilder();
            for (int f = 1; f <= 20; f++) {
                int[] all = new int[r.dice.length];
                java.util.Arrays.fill(all, f);
                List<Roll.Reading> read = r.read(k, all);
                int hits = 0, half = 0, crits = 0;
                for (Roll.Reading x : read) {
                    if (x.degree >= Dice.HIT) hits++;
                    if (x.degree == Dice.CRIT) crits++;
                    if (x.degree == Dice.GRAZE) half++;
                }
                char c = read.isEmpty() ? MISS : hits == read.size() ? crits == hits ? CRIT : HIT : hits > 0 || half > 0 ? HALF : MISS;
                b.append(f == 1 && c == MISS ? ONE : c);
            }
            return b.toString();
        } catch (RuntimeException e) {              // a reader of growth's that will not be asked twice: the die lies there without its ring
            return null;
        } finally {
            r.again = again;
        }
    }

    // ---- what growth does with dice

    /** The dice of a show ({@link DiceShow}); null where it has none. */
    public static Throw of(DiceShow s, boolean foe) {
        if (s == null || s.dice().isEmpty()) return null;
        DiceShow.Die a = s.dice().getFirst(), b = s.dice().size() > 1 ? s.dice().get(1) : null;
        return switch (s.what()) {
            case THROWN, WAITS -> {
                List<Stone> out = new ArrayList<>();
                for (DiceShow.Die d : s.dice()) if (out.size() < ROW) out.add(new Stone(d.face(), how(d), foe));
                yield new Throw(out.size() == 1 ? Way.ONE : Way.ROW, out, null, foe);
            }
            case TAKEN -> new Throw(Way.ONE, List.of(stone(a.face(), foe)), null, foe);
            case TURNED -> new Throw(Way.ONE, List.of(stone(a.face(), foe), new Stone(a.was(), How.LESS, foe)), null, foe);
            case AGAINST -> b == null ? new Throw(Way.ONE, List.of(stone(a.face(), foe)), null, foe)
                    : new Throw(Way.ONE, List.of(new Stone(b.face(), b.how() == DiceShow.How.WINS ? How.PLAIN : How.DULL, foe), new Stone(a.face(), How.LESS, foe)), null, foe);
            case CONTEST -> b == null || b.face() < 1 ? new Throw(Way.ONE, List.of(stone(a.face(), foe)), null, foe)
                    : new Throw(Way.VERSUS, List.of(new Stone(a.face(), a.how() == DiceShow.How.FAILS ? How.DULL : How.PLAIN, false), new Stone(b.face(), b.how() == DiceShow.How.FAILS ? How.DULL : How.PLAIN, true)), null, foe);
            case FACES -> {
                char in = a.how() == DiceShow.How.SHUT ? MISS : CRIT, out = in == MISS ? HIT : MISS;
                StringBuilder r = new StringBuilder();
                for (int f = 1; f <= 20; f++) r.append(f >= a.face() && f <= Math.max(a.face(), a.was()) ? in : out);
                yield new Throw(Way.ONE, List.of(new Stone(0, How.PLAIN, foe)), r.toString(), foe);
            }
        };
    }

    private static How how(DiceShow.Die d) {
        return switch (d.how()) {
            case PAIR, GOLD -> How.GOLD;
            case SHUT, FAILS -> How.DULL;
            case PLAIN, WINS -> d.face() == 20 ? How.GOLD : How.PLAIN;
        };
    }
}
