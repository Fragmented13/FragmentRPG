package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;

/** What things do in a fight (Rules.THINGS): the twin of sections 3 to 5 of the reference model's {@code rules/things.py}. */
final class Gear {
    private Gear() { }

    /** What a hero hits with, whatever its class: the larger of its Power and its Magic. */
    static double best(Unit u) {
        return Math.max(u.power, u.magic) * u.out;
    }
}
