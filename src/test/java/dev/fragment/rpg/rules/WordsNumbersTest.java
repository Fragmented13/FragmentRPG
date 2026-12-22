package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Grown;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.stage.Words;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/**
 * What a player reads of a number is what the model says it is: every text of words.json, filled by stage.Words for a level 5 hero
 * with the move it belongs to (an evolution's own), against the same text filled by the model (rules/results/words_level5.json,
 * written by tools/words_fixture.py from rules/tools/check_words.py).
 */
class WordsNumbersTest {
    private final Rules k = played();
    private final RulesData data = RulesData.defaults();
    private final Growth growth = Growth.defaults(data);
    private final Words words = Words.defaults();

    /** The played set with growth's second version on, as the model's tool has it. */
    private static Rules played() {
        Rules k = Rules.before().copy();
        k.set("GROWTH", 2);
        return k;
    }

    private static JsonObject fixture() throws IOException {
        return JsonParser.parseString(Files.readString(Fixtures.root().resolve("rules/results/words_level5.json"), StandardCharsets.UTF_8)).getAsJsonObject();
    }

    private Map<String, Unit> heroes(int level) {
        Map<String, Unit> out = new LinkedHashMap<>();
        for (String c : new String[]{"Tank", "Warrior", "Mage", "Healer", "Ranger"}) {
            Unit u = Unit.hero(k, data.hero(c), level);
            Grown.put(k, growth, u, null);                      // what its level gives it with growth on, and no form or card yet
            out.put(c, u);
        }
        return out;
    }

    /** The heroes the texts are filled for are the model's, number for number. */
    @Test
    void theHeroesAreTheModels() throws IOException {
        JsonObject f = fixture();
        Map<String, Unit> mine = heroes(f.get("level").getAsInt());
        for (Map.Entry<String, JsonElement> e : f.getAsJsonObject("heroes").entrySet()) {
            JsonObject h = e.getValue().getAsJsonObject();
            Unit u = mine.get(e.getKey());
            assertEquals(h.get("power").getAsDouble(), u.power, 1e-6, e.getKey() + ": Power");
            assertEquals(h.get("magic").getAsDouble(), u.magic, 1e-6, e.getKey() + ": Magic");
            assertEquals(h.get("hp").getAsInt(), u.maxHp, e.getKey() + ": health");
            assertEquals(h.get("mana").getAsDouble(), u.maxMana, 1e-6, e.getKey() + ": mana");
            assertEquals(h.get("out").getAsDouble(), u.out, 1e-6, e.getKey() + ": what its level adds to a hit");
            assertEquals(h.get("flow").getAsDouble(), u.flow, 1e-6, e.getKey() + ": a turn's mana");
        }
    }

    /**
     * The move a text's own numbers are of, as this Java makes it: an evolution's own, never the plain spell's; what growth makes of a
     * plain spell; today's move; null for a text that belongs to none.
     */
    private Skill move(String section, String name, JsonObject t) {
        if (t.get("move").isJsonNull()) return null;
        String base = t.getAsJsonObject("move").get("name").getAsString(), cls = t.get("cls").getAsString();
        return switch (section) {
            case "forms" -> growth.move(base, Map.of(base, name), Map.of(), cls);
            case "bases" -> growth.move(base, Map.of(), Map.of(), cls);
            default -> data.skill(base);
        };
    }

    @Test
    void everyTextHasTheModelsNumbers() throws IOException {
        JsonObject f = fixture();
        Map<String, Unit> heroes = heroes(f.get("level").getAsInt());
        List<String> off = new ArrayList<>();
        int n = 0;
        for (JsonElement e : f.getAsJsonArray("texts")) {
            JsonObject t = e.getAsJsonObject();
            String section = t.get("section").getAsString(), name = t.get("name").getAsString();
            String text = switch (section) {
                case "moves" -> words.move(name, false).say();
                case "bases" -> words.move(name, true).say();
                case "forms" -> words.form(name).say();
                case "cards" -> words.step(name, t.get("step").getAsInt());
                case "knots" -> words.knot(name).say();
                case "trophies" -> words.trophy(name).say();
                default -> throw new AssertionError("a section this test does not know: " + section);
            };
            assertFalse(text.isEmpty(), section + " " + name + ": no text");
            n++;
            if (t.get("cls").isJsonNull()) continue;                                            // an enemy's: the model fills none
            Unit u = heroes.get(t.get("cls").getAsString());
            Skill s = move(section, name, t);
            String mine = name.equals("Guard") ? Words.plain(words.guard(k, u)) : words.fill(k, u, s, text), theirs = t.get("filled").getAsString();
            if (!mine.equals(theirs)) off.add(section + " " + name + ":\n   ours  " + mine + "\n   model " + theirs);
            assertEquals(mine, name.equals("Guard") ? mine : Words.plain(words.marked(k, u, s, text)), name + ": marked, it reads the same");
        }
        assertTrue(n >= 330, "only " + n + " texts in the fixture (tools/words_fixture.py writes it)");
        assertEquals(List.of(), off, off.size() + " texts say another number than the model");
    }
}
