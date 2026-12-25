package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.sim.Fixtures;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

/**
 * What 3, 6 and 10 points of an attribute teach plays in Java as in the model, step by step, on the same laid-out dice: the scenes of
 * {@code rules/tools/check_points_d20.py}, written down by {@code points_scenes_d20.py}.
 */
class PointsScenesTest {
    private static final Map<String, List<JsonObject>> CHECKS = new LinkedHashMap<>();

    static {
        for (String line : Fixtures.lines("rules", "results", "d20", "points_scenes.jsonl")) {
            JsonObject o = JsonParser.parseString(line).getAsJsonObject();
            CHECKS.computeIfAbsent(o.get("check").getAsString(), x -> new ArrayList<>()).add(o);
        }
    }

    static Stream<String> checks() {
        return CHECKS.keySet().stream();
    }

    @ParameterizedTest(name = "{0}")
    @MethodSource("checks")
    void aStepPlaysAsInTheModel(String check) {
        int i = 0;
        for (JsonObject doc : CHECKS.get(check)) {
            i++;
            try {
                new Scene(doc, null, true).play();
            } catch (AssertionError | RuntimeException e) {
                throw new AssertionError("scene " + i + " of " + check + " (" + doc.get("heroes") + " against " + doc.get("foes") + ", " + doc.get("plain") + "): " + e.getMessage(), e);
            }
        }
    }

    @Test
    void theScenesAreThere() {
        assertEquals(19, CHECKS.size(), "a check for each of the eighteen steps, and one for what a point does for the other kind of hero");
    }
}
