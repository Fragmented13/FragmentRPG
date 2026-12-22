package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.stream.Stream;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

/**
 * Every golden saved run under src/test/resources/saves (written by the code of its day: v1 by 0.1.48's, v2 by 0.1.50's,
 * and so on; WriteSaveGoldens) loads with today's code, stands at the question its name says, and plays to the end
 * with the simulated player without throwing. A save is never refused because the game grew (the review of Dec 16,
 * SPEC item 2). Under rules changed since, it plays on differently from how it would have: that is allowed.
 */
class OldSavesTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();
    /** The rules a save of the cards is written and read with: today's, with Rules.CARDS on. */
    static Rules cards() {
        Rules k = K.copy();
        k.set("CARDS", 1);
        return k;
    }

    /** The rules a save with growth's second version is written and read with: the set the game plays, with Rules.GROWTH on. */
    static Rules growth() {
        Rules k = Rules.before();
        k.set("GROWTH", 2);
        return k;
    }

    /** Saves named for the cards (cards, evolve, evolved) are read with the cards on; for growth (growth, form, formed), with growth. */
    static Rules rulesFor(String name) {
        if (name.contains("_growth") || name.contains("_form")) return growth();
        return name.contains("_cards") || name.contains("_evolve") ? cards() : K;
    }

    static final Path DIR = Fixtures.root().resolve(Path.of("src", "test", "resources", "saves"));

    static List<Path> files() throws IOException {
        try (Stream<Path> s = Files.list(DIR)) {
            return s.filter(p -> p.getFileName().toString().endsWith(".json")).sorted().toList();
        }
    }

    static JsonObject read(Path f) throws IOException {
        return JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
    }

    @TestFactory
    List<DynamicTest> eachOldSaveLoadsAndPlaysToTheEnd() throws IOException {
        List<Path> all = files();
        assertTrue(all.size() >= 14, "the golden saves are there: " + all.size());
        List<DynamicTest> out = new ArrayList<>();
        for (Path f : all) out.add(DynamicTest.dynamicTest(f.getFileName().toString(), () -> {
            String name = f.getFileName().toString();
            JsonObject o = read(f);
            Rules k = rulesFor(name);
            Road road = Road.fromJson(k, D, o.getAsJsonObject("road"));
            Long.parseLong(o.get("seed").getAsString());
            assertEquals(name.contains("_coop_"), o.get("coop").getAsBoolean(), name + ": coop");
            String at = name.substring(name.lastIndexOf('_') + 1, name.length() - ".json".length());
            Road.Step want = switch (at) {
                case "door", "seer", "started", "evolved", "formed" -> Road.Step.DOORS;
                case "growth" -> Road.Step.CARDS;
                case "form" -> Road.Step.EVOLVE;
                default -> Road.Step.valueOf(at.toUpperCase(Locale.ROOT));
            };
            assertEquals(want, road.step(), name + ": the question it was saved at");
            int steps = SaveScenes.playOut(road, new SimPlayer(k, D));
            assertTrue(road.run().over(), name + ": the run ends");
            assertTrue(steps > 0, name + ": it played");
        }));
        return out;
    }
}
