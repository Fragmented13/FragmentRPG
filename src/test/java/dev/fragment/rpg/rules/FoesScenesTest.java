package dev.fragment.rpg.rules;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.foes.Tricks;
import dev.fragment.rpg.rules.sim.Fixtures;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The enemies of three lands in Java (rules.foes) play every scene of the model's own checks as the model does: every trick, its answer and
 * what else touches it, on the same laid-out dice, to the same lines of the log and the same bodies after every step ({@link FoesScene}).
 * {@code python3 rules/tools/foes_scenes_d20.py} writes the scenes again when a rule or a number changes.
 */
class FoesScenesTest {
    private static final Map<String, List<JsonObject>> CHECKS = new LinkedHashMap<>();
    private static final List<JsonObject> TEXTS = new ArrayList<>();

    static {
        String only = System.getProperty("foes.only");
        for (String line : Fixtures.lines("rules", "results", "d20", "foes_scenes.jsonl")) {
            JsonObject o = JsonParser.parseString(line).getAsJsonObject();
            if (o.has("texts")) TEXTS.add(o);
            else if (only == null || o.get("check").getAsString().matches(only)) CHECKS.computeIfAbsent(o.get("check").getAsString(), x -> new ArrayList<>()).add(o);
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
            try {
                new FoesScene(doc).play();
            } catch (AssertionError | RuntimeException e) {
                throw new AssertionError("scene " + i + " (" + doc.get("heroes") + " against " + doc.get("foes") + "): " + e.getMessage(), e);
            }
        }
    }

    /** Every creature as two stages make it: its numbers, and the sentences a player reads, the numbers filled in. */
    @Test
    void everyCreatureIsMadeAndReadAsInTheModel() {
        Rules k = Rules.before();
        k.set("FOES", 2);
        RulesData data = RulesData.defaults();
        for (JsonObject o : TEXTS) {
            String name = o.get("texts").getAsString();
            boolean big = List.of("Trork Chieftain", "Feastmaster", "Void Guardian").contains(name);
            Unit u = Unit.enemy(k, data.enemy(name), FoesScene.stage(o.getAsJsonArray("stage")), big ? k.BOSS : k.NORMAL, big, 1.0);
            assertEquals(o.get("max_hp").getAsInt(), u.maxHp, name);
            assertEquals(o.get("power").getAsDouble(), u.power, 1e-8, name);
            assertEquals(o.get("magic").getAsDouble(), u.magic, 1e-8, name);
            assertEquals(o.get("enrage").getAsDouble(), u.enrage, 1e-9, name);
            assertEquals(o.get("armour") + " " + o.get("ward") + " " + o.get("rank").getAsString() + " " + o.get("speed"), u.armour + " " + u.ward + " " + u.rank.word + " " + u.speed, name);
            assertEquals(o.get("text").getAsString(), Tricks.says(k, data, u, false), name);
            if (o.get("more").isJsonNull()) assertNull(Tricks.says(k, data, u, true), name);
            else assertEquals(o.get("more").getAsString(), Tricks.says(k, data, u, true), name);
            if (o.has("spread")) {
                Rules spread = k.copy();
                spread.set("AIM_SPREAD", 1);
                assertEquals(o.get("spread").getAsString(), Tricks.says(spread, data, u, false), name);
            }
            if (!o.has("then")) continue;
            u.tk.n = 2;
            u.tk.on = true;
            assertEquals(o.get("then").getAsString(), Tricks.says(k, data, u, false), name);
        }
        assertEquals(2 * Foes.defaults().creatures().size(), TEXTS.size());
    }

    @Test
    void theScenesAreThere() {
        if (System.getProperty("foes.only") == null) assertEquals(58, CHECKS.size(), "checks of the model with a scene");
        assertTrue(TEXTS.size() > 60);
    }
}
