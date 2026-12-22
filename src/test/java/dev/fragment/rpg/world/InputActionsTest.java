package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.Test;

/**
 * Our key bindings (0.8.1's input actions, check 20): one for each cell of the skill bar, on the number row by its
 * place on the keyboard, each with a name and a description the pack's language file gives, and the ids the plugin
 * reads a cell from.
 */
class InputActionsTest {
    @Test
    void eachCellHasAKeyOnTheNumberRowWithANameInThePack() throws IOException {
        Map<String, String> words = new HashMap<>();
        for (String line : Files.readAllLines(Path.of("assets/Server/Languages/en-US/fragmentrpg.lang"))) {
            int eq = line.indexOf('=');
            if (line.startsWith("#") || eq < 0) continue;
            words.put("fragmentrpg." + line.substring(0, eq).trim(), line.substring(eq + 1).trim());
        }
        try (var files = Files.list(Path.of("assets/Server/InputActions"))) {
            assertEquals(BattleHud.KEYS + 1, files.count(), "a binding for each cell, the one that uses what is near on a journey, and no other");
        }
        for (int n = 1; n <= BattleHud.KEYS; n++) {
            String id = RpgPlugin.INPUT + "Cell" + n;
            JsonObject a = JsonParser.parseString(Files.readString(Path.of("assets/Server/InputActions/" + id + ".json"))).getAsJsonObject();
            assertEquals("Number" + n, a.get("Scancode").getAsString(), id + " is on the number row, by the key's place");
            assertTrue(!a.has("Keycode"), id + ": a scancode or a keycode, not both");
            assertTrue(words.containsKey(a.get("Name").getAsString()), id + "'s name is in the language file");
            assertTrue(words.containsKey(a.get("Description").getAsString()), id + "'s description is in the language file");
            assertEquals(n - 1, RpgPlugin.cell(id), id + " picks cell " + n);
        }
        assertEquals(-1, RpgPlugin.cell(RpgPlugin.INPUT + "Cell0"));
        assertEquals(-1, RpgPlugin.cell(RpgPlugin.INPUT + "Cell10"));
        assertEquals(-1, RpgPlugin.cell("Somebody_Cell1"));
    }
}
