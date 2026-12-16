package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

/** The evolutions' generic deed (the model's af3c314): "kills:<skill name>", enemies that skill killed in the hero's hand. */
class KillsDeedTest {
    static final RulesData D = RulesData.defaults();

    static Cards evo(String count) {
        return Cards.read(JsonParser.parseString("{\"cards\": [], \"evolutions\": [{\"id\": \"E\", \"cls\": \"Mage\", \"base\": \"Frost Bolt\","
                + " \"needs\": {}, \"deed\": {\"count\": \"" + count + "\", \"at\": 3, \"text\": \"x\"}, \"text\": \"x\", \"fields\": {},"
                + " \"paints\": []}]}").getAsJsonObject(), D);
    }

    @Test
    void aSkillsKillsAreADeed() {
        assertEquals("kills:Frost Bolt", evo("kills:Frost Bolt").evo("E").deedCount());
        assertThrows(IllegalArgumentException.class, () -> evo("kills:No Such Skill"));
        assertThrows(IllegalArgumentException.class, () -> evo("hugs"));
    }
}
