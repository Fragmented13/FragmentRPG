package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.sim.Fixtures;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/**
 * The HUD's markup, checked the way the client will read it: the server never parses a .ui file, and the fishing plugin
 * saw one bad file refuse a whole join. So: ASCII only, an element id is letters and digits only (an underscore was the
 * fault it saw), braces and brackets balance, and every element the Java sets is in the markup.
 */
class UiMarkupTest {
    private static final Path UI = Fixtures.root().resolve(Path.of("assets", "Common", "UI", "Custom", "Hud", "FragmentRPG"));
    private static final Path JAVA = Fixtures.root().resolve(Path.of("src", "main", "java", "dev", "fragment", "rpg", "world"));
    /** The panels built of numbered parts, and how many of each the Java uses. */
    private static final Map<String, Integer> FAMILIES = Map.of("RpgS", BattleHud.STRIP_CELLS, "RpgP", BattleHud.PARTY_ROWS,
            "RpgK", BattleHud.KEYS, "RpgQ", 7);

    private static String strip(String s) {
        return s.replaceAll("//[^\n]*", "");
    }

    private static Set<String> ids() throws IOException {
        Set<String> out = new HashSet<>();
        try (Stream<Path> files = Files.list(UI)) {
            for (Path p : (Iterable<Path>) files.filter(f -> f.toString().endsWith(".ui"))::iterator) {
                Matcher m = Pattern.compile("#([A-Za-z0-9_]+)\\s*\\{").matcher(strip(Files.readString(p, StandardCharsets.UTF_8)));
                while (m.find()) out.add(m.group(1));
            }
        }
        return out;
    }

    @Test
    void theMarkupIsWhatTheClientReads() throws IOException {
        int files = 0;
        try (Stream<Path> list = Files.list(UI)) {
            for (Path p : (Iterable<Path>) list.filter(f -> f.toString().endsWith(".ui"))::iterator) {
                files++;
                String raw = Files.readString(p, StandardCharsets.UTF_8);
                for (char c : raw.toCharArray()) assertTrue(c < 128, p.getFileName() + " has a character that is not ASCII");
                String s = strip(raw).replaceAll("\"[^\"]*\"", "\"\"");
                assertEquals(count(s, '{'), count(s, '}'), p.getFileName() + ": braces");
                assertEquals(count(s, '('), count(s, ')'), p.getFileName() + ": brackets");
                Matcher bad = Pattern.compile("#[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]*").matcher(s);
                assertFalse(bad.find(), p.getFileName() + ": an element id with an underscore");
            }
        }
        assertEquals(6, files);
        for (String f : BattleHud.FILES) assertTrue(Files.exists(UI.resolve(f)), "BattleHud appends " + f + ", which is missing");
        assertTrue(Files.exists(UI.resolve("Plates.ui")));
    }

    @Test
    void everyElementTheJavaSetsIsInTheMarkup() throws IOException {
        Set<String> ids = ids();
        int checked = 0;
        Pattern literal = Pattern.compile("\"#(Rpg[A-Za-z0-9]+)\\.");
        Pattern family = Pattern.compile("\"#(Rpg[A-Z])\"\\s*\\+\\s*[\\w.()\\[\\]]+\\s*\\+\\s*\"([A-Za-z0-9]*)\\.");
        try (Stream<Path> files = Files.list(JAVA)) {
            for (Path p : (Iterable<Path>) files.filter(f -> f.toString().endsWith(".java"))::iterator) {
                String s = Files.readString(p, StandardCharsets.UTF_8);
                Matcher m = literal.matcher(s);
                while (m.find()) {
                    assertTrue(ids.contains(m.group(1)), p.getFileName() + " sets #" + m.group(1) + ", which no markup has");
                    checked++;
                }
                m = family.matcher(s);
                while (m.find()) {
                    Integer n = FAMILIES.get(m.group(1));
                    assertTrue(n != null, p.getFileName() + ": a numbered panel " + m.group(1) + " the test does not know");
                    for (int i = 0; i < n; i++) {
                        String id = m.group(1) + i + m.group(2);
                        assertTrue(ids.contains(id), p.getFileName() + " sets #" + id + ", which no markup has");
                        checked++;
                    }
                }
            }
        }
        for (int i = 0; i < BattleHud.PARTY_ROWS; i++) {          // BattleHud.fill's bars, named by a variable
            for (String bar : new String[]{"Hp", "HpLoss", "Mp", "Sig"}) {
                assertTrue(ids.contains("RpgP" + i + bar), "#RpgP" + i + bar + " is missing");
                checked++;
            }
        }
        assertTrue(checked > 150, "only " + checked + " ids were checked");
    }

    private static int count(String s, char c) {
        int n = 0;
        for (char x : s.toCharArray()) if (x == c) n++;
        return n;
    }
}
