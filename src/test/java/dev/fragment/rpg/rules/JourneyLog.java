package dev.fragment.rpg.rules;

import java.util.List;
import java.util.Set;
import java.util.function.Consumer;

/** For the tests and the simulator: a journey whose log is heard from its first line, and things given to it for nothing (both are the rules' own). */
public final class JourneyLog {
    private JourneyLog() { }

    public static Journey heard(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed, Consumer<String> log) {
        return new Journey(k, data, heroes, allies, rng, failsAllowed, Set.of(), log);
    }

    /** NIGHT: what a task does, for nobody's night. */
    public static void gift(Journey j, int seat, Journey.Task task, int other, String card) {
        j.gift(seat, task, other, card);
    }

    /** Any time: a word done. */
    public static void word(Journey j, Word w, int seat) {
        j.word(w, seat, -1);
    }
}
