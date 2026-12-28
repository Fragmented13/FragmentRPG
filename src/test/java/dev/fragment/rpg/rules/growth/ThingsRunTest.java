package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.JourneySim;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Whole journeys of the simulated player with what won fights leave (Rules.THINGS): every roll, every chest, every exchange, every stall and every bottle
 * is the model's ({@code rules/tools/things_runs_d20.py}, kept by their hash as {@link FoesRunTest}'s are). Every four of the five classes play, a Mage
 * alone and a Ranger alone.
 */
class ThingsRunTest {
    @Test
    void wholeJourneysPlayAsInTheModel() throws Exception {
        RulesData data = Rolling.DATA;
        Rules k = Rules.play();
        k.lay("foes");
        k.set("THINGS", 1);
        GrowthRunTest.asInTheModel("things_journeys.txt", "run_log_journey_d20.py rolls=1 SET=foes THINGS=1", (kind, seed, log) -> {
            List<String> all = new ArrayList<>();
            JourneySim.log(k, data, List.of(seed), List.of(kind), List.of("THINGS=1"), true, all::add);
            log.addAll(GrowthRunTest.picksLast(all));
        });
    }
}
