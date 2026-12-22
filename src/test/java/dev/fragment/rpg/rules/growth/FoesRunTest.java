package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.Sim;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

/**
 * The enemies of three lands against bands that grow (GROWTH 2, FOES 2), in whole runs and whole journeys of the simulated player: every line of
 * their logs, every roll among them, is the model's ({@code rules/tools/foes_runs_d20.py}, kept by their hash as {@link GrowthRunTest}'s are).
 * Every four of the five classes play, a Mage alone and a Ranger alone.
 */
class FoesRunTest {
    private static final RulesData D = Rolling.DATA;
    private static final Rules K = Rolling.rules();

    static {
        K.set("FOES", 2);
    }

    @Test
    void wholeRunsPlayAsInTheModel() throws Exception {
        GrowthRunTest.asInTheModel("foes_runs.txt", "run_log_set_d20.py GROWTH=2 FOES=2", (kind, seed, log) -> {
            List<String> all = new ArrayList<>();
            Sim.runlogSet(K, D, "GROWTH=2 FOES=2", new long[]{seed}, List.of(kind), all::add);
            log.addAll(GrowthRunTest.formsLast(all));
        });
    }

    @Test
    void wholeJourneysPlayAsInTheModel() throws Exception {
        GrowthRunTest.asInTheModel("foes_journeys.txt", "run_log_journey_d20.py GROWTH=2 FOES=2 rolls=1", (kind, seed, log) -> {
            List<String> all = new ArrayList<>();
            JourneySim.log(K, D, List.of(seed), List.of(kind), List.of("GROWTH=2", "FOES=2"), true, all::add);
            log.addAll(GrowthRunTest.formsLast(all));
        });
    }
}
