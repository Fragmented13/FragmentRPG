package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.stage.Pieces;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The road's own moments, as far as they can be read without a world: every land has its gate, a camp's lamps are found by what they are called, the end has its ten lights. */
class BetweenTest {
    private static final JsonObject LANDS = read("lands.json");

    private static JsonObject read(String file) {
        try {
            return JsonParser.parseString(Files.readString(Path.of("src/main/resources/rpg", file))).getAsJsonObject();
        } catch (IOException e) {
            throw new AssertionError(file, e);
        }
    }

    @Test
    void everyLandHasItsGate() {
        for (String land : LANDS.getAsJsonObject("lands").keySet()) {
            String gate = Between.GATES.get(land);
            assertNotNull(gate, land + " has no gate");
            Pieces.Look l = Pieces.defaults().look(gate);
            assertNotNull(l, gate);
            assertTrue(l.tall() > 3 && l.tall() < 5.5, gate + " is " + l.tall() + " blocks tall");
            assertTrue(l.on() >= OnFoot.ARRIVES + 1200, gate + " opens as the land's name falls, and is not open before: " + l.on());
        }
        for (double[] p : Arms.ROW) assertTrue(p[0] + 2 < Between.GATE, "whoever shows a new weapon stands in the gate");
    }

    /** Whatever block a land's dress calls a lamp, a torch or a candle is one to a camp's evening; and its fire is a fire, not a lamp. */
    @Test
    void aCampsLampsAreFoundByTheirNames() {
        Map<String, String> asked = new TreeMap<>();
        JsonObject base = LANDS.getAsJsonObject("base").getAsJsonObject("dress");
        for (String role : List.of("lantern", "lamp", "torch", "candle", "waylamp", "hang")) {
            for (JsonElement e : base.getAsJsonArray(role)) asked.put(e.getAsString(), "base");
            for (Map.Entry<String, JsonElement> l : LANDS.getAsJsonObject("lands").entrySet()) {
                JsonObject dress = l.getValue().getAsJsonObject().has("dress") ? l.getValue().getAsJsonObject().getAsJsonObject("dress") : new JsonObject();
                if (dress.has(role)) for (JsonElement e : dress.getAsJsonArray(role)) asked.put(e.getAsString(), l.getKey());
            }
        }
        assertTrue(asked.size() >= 8, asked.toString());
        for (Map.Entry<String, String> e : asked.entrySet()) if (!e.getKey().startsWith("#") && !e.getKey().contains("/")) assertTrue(Between.lamp(e.getKey()), e + " is no lamp");
        assertTrue(Between.fire("Fragment_Rpg_Fire") && Between.fire("Deco_Campfire") && Between.fire("*Deco_Campfire_State_Definitions_Off"));
        assertFalse(Between.lamp("Fragment_Rpg_Fire") || Between.lamp("Rock_Stone") || Between.fire("Furniture_Kweebec_Lantern"));
    }

    /** The fire of each land's camp is where a beaten band looks for it: so near the clearing's middle, by a name that says it burns; and nothing else there has such a name. */
    @Test
    void theFireOfEveryCampIsFound() {
        for (String land : List.of("woods", "steppe", "stones")) {
            int fires = 0;
            for (Map.Entry<String, JsonElement> layer : read("sites/camp." + land + ".json").getAsJsonObject("blocks").entrySet()) {
                for (Map.Entry<String, JsonElement> b : layer.getValue().getAsJsonObject().entrySet()) {
                    if (!Between.fire(b.getKey().split(">")[0])) continue;
                    for (String at : b.getValue().getAsString().split(" ")) {
                        String[] p = at.split(",");
                        assertTrue(Math.abs(Integer.parseInt(p[0])) < Between.BESIDE && Math.abs(Integer.parseInt(p[2])) < Between.BESIDE, land + ": its fire is at " + at);
                        fires++;
                    }
                }
            }
            assertEquals(1, fires, land + " has one fire");
        }
    }

    @Test
    void tenLightsStandAtTheEndTwoOfEachClass() {
        assertEquals(10, Between.TEN.size());
        for (String c : List.of("Mage", "Warrior", "Healer", "Tank", "Ranger")) {
            assertEquals(2, Between.TEN.stream().filter(c::equals).count(), c);
            assertEquals("Spark_" + c, Fallen.word(c));
        }
        assertEquals("Spark_Warrior", Fallen.word("Bear"), "a friend of no class has the warm one");
        assertTrue(Between.LIGHT + 9 * Between.EACH < Between.GIVEN, "what is given back comes when all ten stand");
        assertTrue(Between.GIVEN + Pieces.defaults().look("Lost_Otto").on() + 1500 < Between.ENDS, "and is looked at for a while");
    }
}
