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
 * Growth in Java plays every scene of the model's own checks as the model does: every form, every step of every card, every
 * knot and trophy, on the same laid-out dice, to the same lines of the log and the same bodies after every step
 * ({@link Scene}). {@code python3 rules/tools/growth_scenes_d20.py} writes the scenes again when a rule or a number changes.
 */
class GrowthScenesTest {
    private static final Map<String, List<JsonObject>> CHECKS = new LinkedHashMap<>();

    static {
        String only = System.getProperty("growth.only");
        for (String line : Fixtures.lines("rules", "results", "d20", "growth_scenes.jsonl")) {
            JsonObject o = JsonParser.parseString(line).getAsJsonObject();
            String name = o.get("check").getAsString();
            if (only == null || List.of(only.split(",")).contains(name)) CHECKS.computeIfAbsent(name, x -> new ArrayList<>()).add(o);
        }
    }

    static Stream<String> checks() {
        return CHECKS.keySet().stream();
    }

    @ParameterizedTest(name = "{0}")
    @MethodSource("checks")
    void aCheckPlaysAsInTheModel(String check) {
        int i = 0;
        for (JsonObject doc : CHECKS.get(check)) {
            i++;
            Scene s;
            try {
                s = new Scene(doc);
                s.play();
            } catch (AssertionError | RuntimeException e) {
                throw new AssertionError("scene " + i + " of " + check + " (" + doc.get("heroes") + " against " + doc.get("foes") + ", " + doc.get("plain") + "): " + e.getMessage(), e);
            }
        }
    }

    @Test
    void theScenesAreThere() {
        if (System.getProperty("growth.only") == null) assertEquals(151, CHECKS.size(), "checks of the model with a scene");
    }
}
