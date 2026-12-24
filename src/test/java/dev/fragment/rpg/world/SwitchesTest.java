package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Rules;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/** The parts of the rules a server turns on or off without a new build: its own file over the set in the jar. */
class SwitchesTest {
    @TempDir
    Path folder;

    @AfterEach
    void nothingIsLaidOver() {
        System.clearProperty(Switches.ASK);
        Rules.over(Map.of());
        Switches.dir = null;
    }

    @Test
    void aPartIsTurnedOnKeptAndTurnedOff() throws IOException {
        int built = Rules.play().GROWTH;
        Switches.dir = folder.resolve("not there yet");
        Switches.load();
        assertEquals(built, Rules.play().GROWTH, "no file: as the build has it");
        assertTrue(Switches.told().get(0).contains("as the build has it"));

        Rules before = Rules.play();
        assertNull(Switches.set("growth", true));
        assertEquals(2, Rules.play().GROWTH);
        assertEquals(built, before.GROWTH, "a run already begun keeps its rules");
        assertEquals(0, Rules.defaults().GROWTH, "the tests' set is not touched");
        assertTrue(Switches.told().get(0).startsWith("growth (") && Switches.told().get(0).contains("): on, GROWTH 2 by this server's rules.json"));

        Rules.over(Map.of());                    // the server starts again
        Switches.load();
        assertEquals(2, Rules.play().GROWTH, "it was kept");
        assertNull(Switches.set("growth", false));
        assertEquals(0, Rules.play().GROWTH);
        assertTrue(Files.readString(Switches.dir.resolve("rules.json")).contains("\"GROWTH\": 0.0"));
        assertNotNull(Switches.set("fireworks", true), "no such part");
    }

    /** The new enemies come and go by one word, with every number that belongs to them; the file keeps the word's key, and a number it names wins. */
    @Test
    void aPartBringsItsNumbers() throws IOException {
        Switches.dir = folder;
        Rules built = Rules.play();
        assertEquals("2 0", built.GROWTH + " " + built.FOES, "the set in the jar plays growth, and the first eight enemies");
        Switches.load();
        assertEquals("2 2", Rules.play().GROWTH + " " + Rules.play().FOES, "the plugin plays growth, and the lands' own enemies");
        has(Rules.switched("foes", true));
        assertTrue(Switches.told().get(1).contains("): on, FOES 2 as the build has it"), Switches.told().get(1));
        assertTrue(Rules.switched("foes", true).size() > 15 && Rules.switched("foes", true).keySet().equals(Rules.switched("foes", false).keySet()));

        assertNull(Switches.set("foes", true));
        has(Rules.switched("foes", true));
        assertEquals("2 2", Rules.play().GROWTH + " " + Rules.play().FOES);
        assertEquals("{\"FOES\":2.0}", Files.readString(folder.resolve("rules.json")).replaceAll("\\s", ""));
        assertTrue(Switches.told().get(1).startsWith("foes (the new enemies of the three lands): on, FOES 2 by this server's rules.json"));

        Rules.over(Map.of());                    // the server starts again
        Switches.load();
        has(Rules.switched("foes", true));
        assertNull(Switches.set("foes", false));
        has(Rules.switched("foes", false));
        for (String key : Rules.switched("foes", false).keySet()) assertEquals(number(built, key), number(Rules.play(), key), key + " as the build has it");

        Files.writeString(folder.resolve("rules.json"), "{\"FOES\": 2, \"WOUNDS\": 0, \"RD.FOE1\": 0.7}");
        Switches.load();
        assertEquals("2.0 0.0 0.7", number(Rules.play(), "FOES") + " " + number(Rules.play(), "WOUNDS") + " " + number(Rules.play(), "RD.FOE1"));
        assertEquals(Rules.switched("foes", true).get("RD.FOE2"), number(Rules.play(), "RD.FOE2"));

        System.setProperty(Switches.ASK, "FOES=0");
        Switches.load();
        assertEquals(Rules.switched("foes", false).get("RD.FOE2"), number(Rules.play(), "RD.FOE2"), "a start of its own brings them too");
    }

    /** The lands' own enemies hit softer until somebody asks for their full strength; the first eight are as they were; a number of the file wins. */
    @Test
    void theNewEnemiesAreGentleUntilHardIsSaid() throws IOException {
        Switches.dir = folder;
        Switches.load();
        assertEquals(Switches.GENTLE, number(Rules.play(), "RD.FOE"));
        assertTrue(Switches.told().get(2).startsWith("hard (") && Switches.told().get(2).endsWith("): off, RD.FOE 0.65 as the build has it"), Switches.told().get(2));
        assertNull(Switches.set("hard", true));
        assertEquals(1.0, number(Rules.play(), "RD.FOE"));
        assertTrue(Switches.told().get(2).endsWith("): on, RD.FOE 1 by this server's rules.json"), Switches.told().get(2));
        assertNull(Switches.set("hard", false));
        assertEquals(Switches.GENTLE, number(Rules.play(), "RD.FOE"));

        Files.delete(folder.resolve("rules.json"));
        Switches.load();
        assertNull(Switches.set("foes", false));
        assertEquals(1.0, number(Rules.play(), "RD.FOE"), "the first eight as they always were");
        Files.writeString(folder.resolve("rules.json"), "{\"RD.FOE\": 0.85}");
        Switches.load();
        assertEquals(0.85, number(Rules.play(), "RD.FOE"));
    }

    private static void has(Map<String, Double> keys) {
        Rules k = Rules.play();
        keys.forEach((key, v) -> assertEquals(v, number(k, key), key));
    }

    /** A rule's number by its key, as setting() takes it: RD.FOE1, FOES, or an enemy kind's (BOSS.hp). */
    private static double number(Rules k, String key) {
        if (key.startsWith("RD.")) return k.RD.get(key.substring(3), Double.NaN);
        String[] at = key.split("\\.");
        try {
            Object v = Rules.class.getField(at[0]).get(k);
            return ((Number) (at.length == 1 ? v : Rules.EnemyKind.class.getField(at[1]).get(v))).doubleValue();
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(key, e);
        }
    }

    /** A boot in the VM may be given rules for itself alone: over the file, never into it. */
    @Test
    void aStartMayBeGivenItsOwn() throws IOException {
        Switches.dir = folder;
        Files.writeString(folder.resolve("rules.json"), "{\"RD.LOOKS\": 3}");
        System.setProperty(Switches.ASK, "GROWTH=2, RD.LOOKS=2,nonsense");
        Switches.load();
        assertEquals(2, Rules.play().GROWTH);
        assertEquals(2, Rules.play().RD.get("LOOKS", 0));
        assertTrue(Switches.told().get(0).contains("for this start alone"));
        assertNull(Switches.set("growth", false));
        assertEquals(0, Rules.play().GROWTH, "the command has the last word");
        assertEquals(2, Rules.play().RD.get("LOOKS", 0));
        assertTrue(Files.readString(folder.resolve("rules.json")).contains("\"RD.LOOKS\": 3"));
    }

    /** Any line of the file that is a rule holds; one that is none is left out and the rest still holds. */
    @Test
    void aLineThatIsNoRuleIsLeftOut() throws IOException {
        Switches.dir = folder;
        Files.writeString(folder.resolve("rules.json"), "{\"GROWTH\": 2, \"NO_SUCH_RULE\": 1, \"RD.LOOKS\": 3}");
        Switches.load();
        assertEquals(2, Rules.play().GROWTH);
        assertEquals(3, Rules.play().RD.get("LOOKS", 0));
        assertFalse(Switches.told().isEmpty());
        Files.writeString(folder.resolve("rules.json"), "not json at all");
        Switches.load();
        assertEquals(Rules.defaults().GROWTH, 0);
        assertEquals(1, Rules.play().RD.get("LOOKS", 0), "an unreadable file lays nothing");
    }
}
