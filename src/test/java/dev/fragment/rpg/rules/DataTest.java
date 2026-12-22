package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

/** The data files the exporter writes from the model load whole, and say what the design doc's d20 tab says. */
class DataTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    @Test
    void theDiesNumbersAreTheDraftTabs() {
        assertEquals(5, K.BONUS);
        assertEquals(4, K.GRAZE);
        assertEquals(0.5, K.GRAZE_DMG, 0.0);
        assertEquals(2, K.COVER);
        assertEquals(5, K.STAGGER_OFF);
        assertEquals(0.5, K.GUARD_CUT, 0.0);
        assertEquals(2, K.POWER_USES);
        assertEquals(5, K.AGI_PER_SIDE);
        assertEquals(1.0 / 3, K.SIDE_AT, 0.0);
        assertEquals(11, K.STAND);
        // Angel's ladder, way B (Dec 12): a crit face lower for every 3 Luck, three at the most, enemies on a 20
        // alone, a natural 20 a quarter more; and the damage tuned for it
        assertEquals(20, K.CRIT_FROM);
        assertEquals(20, K.CRIT_FROM_FOE);
        assertEquals(3, K.LUCK_PER_FACE);
        assertEquals(3, K.CRIT_FACES);
        assertEquals(1.25, K.CRIT_TOP, 0.0);
        assertEquals(1.79, K.NORMAL.dmg, 0.0);
        assertEquals(2.05, K.BOSS.dmg, 0.0);
        assertEquals(0.5, K.BOSS.enrage, 0.0);
        assertEquals(0.223, K.COOP_DMG, 0.0);         // retuned for styles (Dec 13), which lift heroes alone
        // styles, with Angel's four calls of Dec 13
        assertEquals(1, K.STYLES);
        assertEquals(10, K.STYLE_FROM);
        assertEquals(0.5, K.BERSERK_BOTH, 0.0);
        assertEquals(13, K.ICE_FROM);
        assertEquals(15, K.ICE_TO);
        assertEquals(1, K.JUG_ARMOUR);
        assertEquals(3, K.JUG_MAX);
        assertEquals(5, K.DOOR_W.length);
    }

    @Test
    void aNumberChangesByNameAndAnUnknownNameIsRefused() {
        Rules k = K.copy();
        k.set("BOSS.dmg", 2.5);
        k.set("GRAZE", 3);
        assertEquals(2.5, k.BOSS.dmg, 0.0);
        assertEquals(3.6, k.BOSS.hp, 0.0);
        assertEquals(3, k.GRAZE);
        assertEquals(2.05, K.BOSS.dmg, 0.0, "a copy is its own");
        assertThrows(IllegalArgumentException.class, () -> k.set("NOT_A_RULE", 1));
        assertThrows(IllegalArgumentException.class, () -> k.set("GRAZE", 2.5));
        // the odds follow a changed number
        assertEquals(0.20, Dice.chances(K, 9, Dice.NO_RIDER, 0, 0, false)[2], 1e-12);
        assertEquals(0.15, Dice.chances(k, 9, Dice.NO_RIDER, 0, 0, false)[2], 1e-12);
    }

    @Test
    void everyClassAndCreatureHasItsNumbers() {
        String[] heroes = {"Tank", "Warrior", "Mage", "Healer"};
        int[][] num = {{16, 14}, {14, 13}, {11, 16}, {12, 17}};
        UnitDef.Power[] powers = {UnitDef.Power.GRIT, UnitDef.Power.ONRUSH, UnitDef.Power.DRAW_DEEP, UnitDef.Power.DAYBREAK};
        UnitDef.Reaction[] reactions = {UnitDef.Reaction.STEP_IN, UnitDef.Reaction.PAYBACK, UnitDef.Reaction.AFTERGLOW, UnitDef.Reaction.VIGIL};
        for (int i = 0; i < heroes.length; i++) {
            UnitDef d = D.hero(heroes[i]);
            assertEquals(num[i][0], d.armour, heroes[i]);
            assertEquals(num[i][1], d.ward, heroes[i]);
            assertEquals(powers[i], d.power);
            assertEquals(reactions[i], d.reaction);
            assertEquals(i < 2 ? UnitDef.Rank.FRONT : UnitDef.Rank.BACK, d.rank);
        }
        assertEquals(4, D.heroes().size());
        assertEquals(3, D.allies().size());
        assertEquals(8, D.enemies().size());
        assertEquals(9, D.ally("Wolf").speed);
        assertEquals(8, D.enemy("Wolf").speed, "the enemies' Wolf is a step slower than the party's");
        assertEquals(UnitDef.Trick.WILD, D.enemy("Trork Warrior").trick);
        assertEquals(UnitDef.Trick.PACK, D.enemy("Wolf").trick);
        assertEquals(UnitDef.Trick.STANDS, D.enemy("Zombie").trick);
        assertEquals(UnitDef.Trick.BRITTLE, D.enemy("Skeleton Archer").trick);
        assertEquals(UnitDef.Trick.NUMBS, D.enemy("Ghoul").trick);
        assertNull(D.enemy("Trork Chieftain").trick, "the Chieftain has none yet");
        assertNull(D.enemy("Trork Doctor Witch").trick, "nor has the witch: her chant waits for act 2's tools");
        assertTrue(D.enemy("Zombie").undead && D.enemy("Ghoul").undead && D.enemy("Skeleton Archer").undead);
        assertFalse(D.enemy("Wolf").undead);
        assertEquals(UnitDef.Rank.BACK, D.enemy("Skeleton Archer").rank);
        assertEquals(4, D.pool(4).size() - 2, "the witch joins the pool at stage 4");
        assertEquals(5, D.pool(1).size());
    }

    @Test
    void theSkillsCarryWhatTheDieNeeds() {
        assertTrue(D.skill("Shot").arrow && D.skill("Volley").arrow);
        assertEquals(Skill.Area.BACK, D.skill("Volley").area);
        assertEquals(Skill.Area.RANK, D.skill("Explosion").area);
        assertEquals(Skill.Area.FRONT, D.skill("Cleave").area);
        assertNull(D.skill("Lava Wave").area, "a spell on all covers everyone");
        assertTrue(D.skill("Pounce").leap);
        assertTrue(D.skill("Shield Bash").blunt && D.skill("Slam").blunt);
        assertEquals(Skill.Element.FIRE, D.skill("Fireball").element);
        assertEquals(Skill.Element.LIGHT, D.skill("Smite").element);
        assertNotNull(D.daybreak());
        assertEquals(Skill.Kind.HOLD, D.daybreak().kind);
        assertTrue(D.skill("Rend").rend && D.strike().strike);
    }

    @Test
    void theRulesTouchNoHytale() throws Exception {
        java.nio.file.Path dir = dev.fragment.rpg.rules.sim.Fixtures.root().resolve("src/main/java/dev/fragment/rpg/rules");
        try (java.util.stream.Stream<java.nio.file.Path> files = java.nio.file.Files.walk(dir)) {
            for (java.nio.file.Path p : (Iterable<java.nio.file.Path>) files.filter(java.nio.file.Files::isRegularFile)::iterator) {
                // the code alone: a comment may name the game or another package
                String code = java.nio.file.Files.readString(p).replaceAll("(?s)/\\*.*?\\*/", "").replaceAll("//[^\n]*", "");
                assertFalse(code.contains("com.hypixel"), p.getFileName() + " uses the game");
                assertFalse(code.contains("dev.fragment.rpg.world") || code.contains("dev.fragment.rpg.stage"),
                        p.getFileName() + " leans on another package of the plugin");
            }
        }
    }
}
