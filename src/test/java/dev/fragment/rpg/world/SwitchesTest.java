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
