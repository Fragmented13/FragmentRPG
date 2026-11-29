package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/** The data files: what a pack can lay over them, what is refused, and the one rule about what the rules may import. */
class DataTest {
    @Test
    void theJarsFilesHoldTheModelsUnits() {
        RulesData d = RulesData.defaults();
        assertEquals(39, d.skills().size());
        assertEquals(4, d.heroes().size());
        assertEquals(3, d.allies().size());
        assertEquals(8, d.enemies().size());
        assertEquals("Aberrant Brute", d.lead(UnitDef.Role.MINI).name);
        assertEquals("Trork Chieftain", d.lead(UnitDef.Role.BOSS).name);
        assertNotSame(d.ally("Wolf"), d.enemy("Wolf"));         // the wolf in a party seat is not the wolf you fight
        assertEquals(1.5, d.ally("Wolf").threat, 0);
    }

    @Test
    void aPackCanChangeOneRuleAndKeepTheRest() {
        Rules k = Rules.defaults();
        List<String> unknown = k.read(new StringReader("{\"POTION\": 0.5, \"BOSS\": {\"dmg\": 1.6}, \"NOT_A_RULE\": 1}"));
        assertEquals(List.of("NOT_A_RULE"), unknown);
        assertEquals(0.5, k.POTION, 0);
        assertEquals(1.6, k.BOSS.dmg, 0);
        assertEquals(3.6, k.BOSS.hp, 0);                        // the fields the pack did not name keep their value
        assertEquals(6, k.BOSS.resolve);
        assertEquals(0.5, k.BOSS.enrage, 0);
        assertEquals(22, k.HERO_BASE);
        k.set("SLIP", 0.2);
        k.set("MINIBOSS.hp", 3);
        assertEquals(0.2, k.SLIP, 0);
        assertEquals(3.0, k.MINIBOSS.hp, 0);
        assertThrows(IllegalArgumentException.class, () -> k.set("NOPE", 1));
        assertThrows(IllegalArgumentException.class, () -> k.set("BOSS.nope", 1));
        assertThrows(IllegalArgumentException.class, () -> k.read(new StringReader("{\"MAX_ROUNDS\": 2.5}")), "a count must be whole");
        assertEquals(0.4, Rules.defaults().POTION, 0);          // each call reads the jar's file afresh
    }

    @Test
    void aPackCanReplaceASkillOrAddACreature() {
        RulesData d = RulesData.source()
                .skills(new StringReader("[{\"name\": \"Fireball\", \"cost\": 12, \"stat\": \"magic\", \"mult\": 2.0}, {\"name\": \"Peck\", \"mult\": 0.5}]"))
                .creatures(new StringReader("[{\"name\": \"Crow\", \"w\": [3, 0, 9, 2, 1, 5], \"resolve\": 1, \"ai\": [{\"move\": \"Peck\"}], \"fromStage\": 2},"
                        + " {\"name\": \"Zombie\", \"w\": [6, 0, 2, 8, 2, 2], \"resolve\": 5, \"ai\": [{\"move\": \"Bite\"}]}]"))
                .build();
        assertEquals(12, d.skill("Fireball").cost);
        assertEquals(2.0, d.skill("Fireball").mult, 0);
        assertEquals(null, d.skill("Fireball").kw);             // a replaced entry is the pack's whole entry
        assertEquals(40, d.skills().size());
        assertEquals(d.skill("Fireball"), d.hero("Mage").kit.get(1).skill, "the Mage's kit names the pack's Fireball");
        assertEquals(5, d.enemy("Zombie").resolve);
        List<String> early = new ArrayList<>(), later = new ArrayList<>();
        for (UnitDef u : d.pool(1)) early.add(u.name);
        for (UnitDef u : d.pool(2)) later.add(u.name);
        assertEquals("Zombie", early.get(0), "a replaced creature keeps its place in the pool");
        assertEquals(5, early.size());
        assertTrue(later.contains("Crow"));
        assertEquals(1.0, d.enemy("Crow").ai.get(0).weight, 0);
    }

    @Test
    void aWrongEntrySaysWhatIsWrong() {
        assertThrows(IllegalArgumentException.class, () -> RulesData.source().skills(new StringReader("[{\"name\": \"X\", \"kind\": \"smash\"}]")).build());
        assertThrows(IllegalArgumentException.class, () -> RulesData.source().skills(new StringReader("[{\"name\": \"X\", \"kind\": \"heal\"}]")).build(),
                "a heal on one enemy");
        assertThrows(IllegalArgumentException.class, () -> RulesData.source().classes(new StringReader(
                "[{\"name\": \"Bard\", \"w\": [1, 1, 1, 1, 1, 1], \"kit\": [{\"level\": 1, \"skill\": \"Sing\"}]}]")).build(), "a skill that does not exist");
        assertThrows(IllegalArgumentException.class, () -> RulesData.source().creatures(new StringReader(
                "[{\"name\": \"Ghost\", \"w\": [1, 1, 1, 1, 1, 1], \"ai\": [{\"move\": \"Howl\", \"when\": \"once\"}]}]")).build(), "no move it can always use");
        assertThrows(IllegalArgumentException.class, () -> RulesData.source().creatures(new StringReader(
                "[{\"name\": \"Blob\", \"w\": [0, 0, 0, 0, 0, 0], \"ai\": [{\"move\": \"Bite\"}]}]")).build(), "weights that are all 0");
        assertThrows(IllegalArgumentException.class, () -> RulesData.defaults().skill("Nope"));
    }

    /**
     * CLAUDE.md: nothing under dev.fragment.rpg.rules imports com.hypixel, so the rules run with no game around them. The
     * same holds for the stage player's package, and the rules do not know the stage.
     */
    @Test
    void theRulesAndTheStagePlayerImportNothingOfTheGame() throws IOException {
        assertTrue(plain("rules", "java.", "com.google.gson.", "dev.fragment.rpg.rules.") >= 17);
        assertTrue(plain("stage", "java.", "com.google.gson.", "dev.fragment.rpg.rules.", "dev.fragment.rpg.stage.") >= 5);
    }

    private static int plain(String pkg, String... allowed) throws IOException {
        Path dir = dev.fragment.rpg.sim.Fixtures.root().resolve(Path.of("src", "main", "java", "dev", "fragment", "rpg", pkg));
        int files = 0;
        try (Stream<Path> walk = Files.walk(dir)) {
            for (Path p : (Iterable<Path>) walk.filter(f -> f.toString().endsWith(".java"))::iterator) {
                files++;
                for (String line : Files.readAllLines(p, StandardCharsets.UTF_8)) {
                    String code = line.trim();
                    if (code.startsWith("*") || code.startsWith("/*") || code.startsWith("//")) continue;       // a comment may name the rule
                    assertTrue(!code.contains("com.hypixel"), p.getFileName() + " names com.hypixel: " + code);
                    if (!line.startsWith("import ")) continue;
                    String what = line.substring(7).replace("static ", "");
                    boolean ok = false;
                    for (String a : allowed) ok |= what.startsWith(a);
                    assertTrue(ok, p.getFileName() + " imports " + what);
                }
            }
        }
        return files;
    }
}
