package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

/**
 * What a won fight leaves, in a fight: Java plays every scene of the model's own checks of the things (rules/tools/check_things_d20.py) as the model
 * does, every weapon and charm as it is found and great, every bottle and every relic, on the same laid-out dice, to the same lines of the log and the
 * same bodies after every step. {@code python3 rules/tools/things_scenes_d20.py} writes the scenes again when a thing changes.
 */
class ThingsScenesTest {
    private static final Map<String, List<Scenes.One>> CHECKS = new LinkedHashMap<>();

    static {
        for (Scenes.One o : Scenes.things()) CHECKS.computeIfAbsent(o.check, x -> new ArrayList<>()).add(o);
    }

    static Stream<String> checks() {
        return CHECKS.keySet().stream();
    }

    @ParameterizedTest(name = "{0}")
    @MethodSource("checks")
    void aThingDoesAsInTheModel(String check) {
        for (Scenes.One o : CHECKS.get(check)) {
            try {
                o.play(null, f -> { }, s -> { });
            } catch (AssertionError | RuntimeException e) {
                throw new AssertionError(o + ": " + e.getMessage(), e);
            }
        }
    }

    @Test
    void theScenesAreThere() {
        assertEquals(44, CHECKS.size(), "every thing but the Feast Bell, which rings at the fire");
    }
}
