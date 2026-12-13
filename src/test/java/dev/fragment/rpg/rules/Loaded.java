package dev.fragment.rpg.rules;

import java.util.ArrayDeque;

/**
 * Loaded dice for the rule tests: the next d20s and d4s show the faces a test names, in order; once they are used up,
 * and for every draw that is not a die (which move, which target), the generator goes on as seeded.
 */
public final class Loaded extends Rng {
    private final ArrayDeque<Integer> d20 = new ArrayDeque<>(), d4 = new ArrayDeque<>();

    public Loaded(long seed) {
        super(seed);
    }

    public Loaded d20(int... faces) {
        for (int f : faces) d20.add(f);
        return this;
    }

    public Loaded d4(int... faces) {
        for (int f : faces) d4.add(f);
        return this;
    }

    public int left() {
        return d20.size() + d4.size();
    }

    @Override
    public int d20() {
        Integer f = d20.poll();
        return f != null ? f : super.d20();
    }

    @Override
    public int d4() {
        Integer f = d4.poll();
        return f != null ? f : super.d4();
    }
}
