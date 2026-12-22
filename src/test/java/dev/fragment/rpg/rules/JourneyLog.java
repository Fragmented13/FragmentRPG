package dev.fragment.rpg.rules;

import java.util.List;
import java.util.Set;
import java.util.function.Consumer;

/** For the tests and the simulator: a journey whose log is heard from its first line (the constructor is the rules' own). */
public final class JourneyLog {
    private JourneyLog() { }

    public static Journey heard(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed, Consumer<String> log) {
        return new Journey(k, data, heroes, allies, rng, failsAllowed, Set.of(), log);
    }
}
