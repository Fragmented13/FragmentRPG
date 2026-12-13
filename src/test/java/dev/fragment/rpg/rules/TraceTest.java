package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.sim.Sim;
import dev.fragment.rpg.rules.sim.Fixtures;

import java.util.List;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

/**
 * For seeds 1 to 50 the Java fight's log equals the model's ({@code python3 rules_d20.py trace N}, saved as
 * rules/traces/d20/trace_NNN.txt) line for line. It is the first boss fight for four heroes, every roll printed.
 */
class TraceTest {
    static java.util.stream.IntStream seeds() {
        return java.util.stream.IntStream.rangeClosed(1, 50);
    }

    @ParameterizedTest(name = "seed {0}")
    @MethodSource("seeds")
    void theFightsLogIsTheModels(int seed) {
        List<String> want = Fixtures.lines("rules", "traces", "d20", String.format("trace_%03d.txt", seed));
        List<String> got = Fixtures.collect(out -> Sim.trace(Rules.defaults(), RulesData.defaults(), seed, out));
        assertTrue(want.size() > 20, "the model's log for seed " + seed + " is missing or short");
        for (int i = 0; i < Math.min(want.size(), got.size()); i++) {
            assertEquals(want.get(i), got.get(i), "seed " + seed + ", line " + (i + 1));
        }
        assertEquals(want.size(), got.size(), "seed " + seed + ": number of lines");
    }
}
