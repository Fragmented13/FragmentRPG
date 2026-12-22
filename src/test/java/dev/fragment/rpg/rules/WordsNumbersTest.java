package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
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
    private final Rules k = Rules.play();
    private final RulesData data = RulesData.defaults();
    private final Words words = Words.defaults();

    private static JsonObject fixture() throws IOException {
        return JsonParser.parseString(Files.readString(Fixtures.root().resolve("rules/results/words_level5.json"), StandardCharsets.UTF_8)).getAsJsonObject();
    }

    private Map<String, Unit> heroes(int level) {
        Map<String, Unit> out = new LinkedHashMap<>();
        for (String c : new String[]{"Tank", "Warrior", "Mage", "Healer", "Ranger"}) out.put(c, Unit.hero(k, data.hero(c), level));
        return out;
    }

    /**
     * The fixture's heroes: this Java's own at that level, given the model's four numbers of a hero (Power, Magic, health and mana, which
     * are held to the model elsewhere, line for line, and may be a merge behind here). What every hit is times must be the same.
     */
    private Map<String, Unit> theirs(JsonObject f) {
        Map<String, Unit> out = heroes(f.get("level").getAsInt());
        for (Map.Entry<String, JsonElement> e : f.getAsJsonObject("heroes").entrySet()) {
            JsonObject h = e.getValue().getAsJsonObject();
            Unit u = out.get(e.getKey());
            u.maxHp = h.get("hp").getAsInt();
            u.maxMana = h.get("mana").getAsDouble();
            u.power = h.get("power").getAsDouble();
            u.magic = h.get("magic").getAsDouble();
            assertEquals(h.get("out").getAsDouble(), u.out, 1e-6, e.getKey() + ": what its level adds to a hit");
            assertEquals(h.get("flow").getAsDouble(), u.flow, 1e-6, e.getKey() + ": a turn's mana");
        }
        return out;
    }

    /** The move a text's own numbers are of: the evolution's, as the model has it; null where these rules have no such kind of move (its text then has no number of a move's). */
    private static Skill move(JsonElement m) {
        if (m.isJsonNull()) return null;
        String kind = m.getAsJsonObject().get("kind").getAsString();
        for (Skill.Kind k : Skill.Kind.values()) if (k.name().equalsIgnoreCase(kind)) return new Skill(m.getAsJsonObject());
        return null;
    }

    @Test
    void everyTextHasTheModelsNumbers() throws IOException {
        JsonObject f = fixture();
        Map<String, Unit> heroes = theirs(f);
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
            Skill s = move(t.get("move"));
            String mine = name.equals("Guard") ? Words.plain(words.guard(k, u)) : words.fill(k, u, s, text), theirs = t.get("filled").getAsString();
            if (!mine.equals(theirs)) off.add(section + " " + name + ":\n   ours  " + mine + "\n   model " + theirs);
            assertEquals(mine, name.equals("Guard") ? mine : Words.plain(words.marked(k, u, s, text)), name + ": marked, it reads the same");
        }
        assertTrue(n >= 330, "only " + n + " texts in the fixture (tools/words_fixture.py writes it)");
        assertEquals(List.of(), off, off.size() + " texts say another number than the model");
    }
}
