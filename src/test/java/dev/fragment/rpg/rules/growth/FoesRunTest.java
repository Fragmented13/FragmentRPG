package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.Sim;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * The game as it is played: growth against today's enemies (the set "play") and against the new ones of the three lands ("foes"), in whole runs
 * and whole journeys of the simulated player. Every line of their logs, every roll among them, is the model's
 * ({@code rules/tools/foes_runs_d20.py}, kept by their hash as {@link GrowthRunTest}'s are). Every four of the five classes play, a Mage alone
 * and a Ranger alone.
 */
class FoesRunTest {
    private static final RulesData D = Rolling.DATA;

    private static Rules rules(String set) {
        Rules k = Rules.play();
        if (!set.equals("play")) k.lay(set);
        return k;
    }

    @ParameterizedTest
    @ValueSource(strings = {"play", "foes"})
    void wholeRunsPlayAsInTheModel(String set) throws Exception {
        Rules k = rules(set);
        GrowthRunTest.asInTheModel(set + "_runs.txt", "run_log_set_d20.py SET=" + set, (kind, seed, log) -> {
            List<String> all = new ArrayList<>();
            Sim.runlogSet(k, D, set, "", new long[]{seed}, List.of(kind), all::add);
            log.addAll(GrowthRunTest.formsLast(all));
        });
    }

    /** The table the enemies' numbers are set by (journey hits, journey tune) says what the model's own tool says. */
    @ParameterizedTest
    @ValueSource(strings = {"play", "foes"})
    void theTableOfBlowsIsTheModels(String set) throws Exception {
        List<String> all = new ArrayList<>();
        JourneySim.hits(rules(set), D, 3, List.of("Tank+Warrior+Mage+Healer", "Ranger/Bear+Wolf+Owl"), true, all::add);
        assertEquals(Files.readAllLines(Path.of("rules/results/d20/" + set + "_hits.txt")), all);
    }

    @ParameterizedTest
    @ValueSource(strings = {"play", "foes"})
    void wholeJourneysPlayAsInTheModel(String set) throws Exception {
        Rules k = rules(set);
        GrowthRunTest.asInTheModel(set + "_journeys.txt", "run_log_journey_d20.py rolls=1 SET=" + set, (kind, seed, log) -> {
            List<String> all = new ArrayList<>();
            JourneySim.log(k, D, List.of(seed), List.of(kind), List.of(), true, all::add);
            log.addAll(GrowthRunTest.formsLast(all));
        });
    }
}
