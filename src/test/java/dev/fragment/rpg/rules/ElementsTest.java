package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * The elements on loaded dice, as the model's check_d20 has them (E1, E2): every tag, the seat that laid a status,
 * weak and resist on the Trork Chieftain (weak to ice, resists fire). A hero behind a Tank strikes the Chieftain with
 * its die loaded to a face.
 */
class ElementsTest {
    static final RulesData D = RulesData.defaults();

    static Rules rules(String... keys) {
        Rules k = Rules.defaults().copy();
        for (int i = 0; i < keys.length; i += 2) k.set(keys[i], Double.parseDouble(keys[i + 1]));
        return k;
    }

    /** What one blow left: the striker, the Tank, the target, the enemy beside it, the log. */
    record Blow(Unit a, Unit t, Unit z, Unit z2, List<String> lines) {
        int dealt() {
            for (String l : lines) if (l.startsWith("  " + a.name + " ") && l.contains(" for ")) return Integer.parseInt(l.split(" for ")[1].split(" ")[0]);
            throw new AssertionError("no blow in " + lines);
        }
    }

    /** cls strikes foe with skill, its die loaded to face; prep runs before the blow. The Tank is seat 0, the striker 1. */
    static Blow blow(Rules k, String cls, String skill, int face, String foe, Consumer<Blow> prep) {
        Unit t = Unit.hero(k, D.hero("Tank"), 9), a = Unit.hero(k, D.hero(cls), 9);
        Stage st = Run.plan(k).get(0);
        boolean big = foe.equals("Trork Chieftain") || foe.equals("Aberrant Brute");
        Unit z = Unit.enemy(k, D.enemy(foe), st, foe.equals("Trork Chieftain") ? k.BOSS : big ? k.MINIBOSS : k.NORMAL, big, 1);
        Unit z2 = Unit.enemy(k, D.enemy("Zombie"), st, k.NORMAL, false, 1);
        List<String> lines = new ArrayList<>();
        Fight f = new Fight(k, D, List.of(t, a), List.of(z, z2), new Loaded(1).d20(1, 20, 1, 1).d20(face), new Supplies(1), new TextLog(lines::add));
        a.flips = 0;
        a.mana = 30.0;
        a.sides = 0;
        if (!a.kit.contains(D.skill(skill))) a.kit = List.of(D.strike(), D.skill(skill));
        Blow b = new Blow(a, t, z, z2, lines);
        if (prep != null) prep.accept(b);
        assertSame(a, f.advance());
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
        lines.clear();
        f.act(Order.skill(D.skill(skill), z));
        return b;
    }

    /** A primer laid by seat 0 (the Tank) on the target, two turns, a Burn of 10. */
    static Consumer<Blow> primed(String st, int by) {
        return b -> {
            switch (st) {
                case "chill" -> {
                    b.z.chill = 2;
                    b.z.chillBy = by;
                }
                case "burn" -> {
                    b.z.burnT = 2;
                    b.z.burnD = 10.0;
                    b.z.burnBy = by;
                }
                default -> {
                    b.z.stag = true;
                    b.z.stagBy = by;
                }
            }
        };
    }

    static boolean said(Blow b, String what) {
        return b.lines.stream().anyMatch(l -> l.contains(what));
    }

    @Test
    void icebreakIsACritAndSpendsTheChill() {
        Rules k = rules("REACT", "1");
        Blow b = blow(k, "Tank", "Shield Bash", 15, "Trork Chieftain", primed("chill", 0));
        assertTrue(b.lines.contains("    Icebreak: Tank then Tank"), b.lines.toString());
        assertEquals(0, b.z.chill);
        assertEquals(Math.max(1, Stats.round(Dice.damage(k, b.a, b.z, D.skill("Shield Bash")) * Dice.critMult(k, b.a, 15))), b.dealt());
        assertTrue(b.lines.get(0).contains(": crit for "), b.lines.get(0));
        Blow own = blow(k, "Tank", "Shield Bash", 15, "Trork Chieftain", primed("chill", 1));
        assertFalse(said(own, "Icebreak"), "never by the seat that laid the primer");
        assertEquals(2, own.z.chill);
        Blow graze = blow(k, "Tank", "Shield Bash", 7, "Trork Chieftain", primed("chill", 0));
        assertTrue(graze.lines.get(0).contains("graze"));
        assertFalse(said(graze, "Icebreak"), "never on a graze");
        assertEquals(2, graze.z.chill);
        assertFalse(said(blow(rules(), "Tank", "Shield Bash", 15, "Trork Chieftain", primed("chill", 0)), "Icebreak"), "off: none");
        Blow strike = blow(rules("REACT", "1", "ELEMENTS", "1"), "Healer", "Strike", 16, "Trork Chieftain", primed("burn", 0));
        assertFalse(said(strike, "Sunburst"), "a plain Strike reacts with nothing (REACT_STRIKE 0)");
        assertTrue(said(blow(rules("REACT", "1", "ELEMENTS", "1", "REACT_STRIKE", "1"), "Healer", "Strike", 16, "Trork Chieftain", primed("burn", 0)),
                "Sunburst"), "with REACT_STRIKE 1 it may");
    }

    @Test
    void sunburstLandsAllTheBurnNow() {
        Blow b = blow(rules("REACT", "1"), "Healer", "Smite", 15, "Trork Chieftain", primed("burn", 0));
        assertTrue(said(b, "Sunburst"), b.lines.toString());
        assertEquals(0, b.z.burnT);
        assertEquals(b.dealt() + 2 * 10, b.z.maxHp - b.z.hp);
    }

    @Test
    void toppleCutsABossAndTakesAnotherOnesAction() {
        Rules k = rules("REACT", "1");
        Blow boss = blow(k, "Warrior", "Sunder", 16, "Trork Chieftain", primed("stagger", 0));
        assertTrue(said(boss, "Topple"), boss.lines.toString());
        assertFalse(boss.z.stag);
        assertEquals(k.TOPPLE_BOSS, boss.z.topcut, 1e-12);
        Blow zombie = blow(k, "Warrior", "Sunder", 16, "Zombie", primed("stagger", 0));
        assertFalse(zombie.z.stag);
        assertEquals(1, zombie.z.skip);
        Blow low = blow(k, "Warrior", "Sunder", 8, "Zombie", primed("stagger", 0));
        assertFalse(said(low, "Topple"), "a die under the Ward topples nothing");
        assertTrue(low.z.stag);
    }

    @Test
    void wildfireGivesTheBurnToTheRank() {
        Blow b = blow(rules("REACT", "1"), "Mage", "Black Hole", 15, "Trork Chieftain", primed("burn", 0));
        assertTrue(said(b, "Wildfire"), b.lines.toString());
        assertEquals(2, b.z2.burnT);
        assertTrue(b.z.burnT > 0, "the Burn stays");
        assertEquals(0, b.z2.burnBy);
    }

    @Test
    void aReactionDrawsNoDie() {
        long[] after = new long[2];
        for (int on = 0; on < 2; on++) {
            Rules k = rules("REACT", Integer.toString(on));
            Unit t = Unit.hero(k, D.hero("Tank"), 9), a = Unit.hero(k, D.hero("Tank"), 9);
            Unit z = Unit.enemy(k, D.enemy("Trork Chieftain"), Run.plan(k).get(0), k.BOSS, true, 1);
            Rng rng = new Rng(15);
            Fight f = new Fight(k, D, List.of(t, a), List.of(z), rng, new Supplies(1), FightLog.NONE);
            for (Unit u = f.advance(); u != null && u != a; u = f.advance()) f.act(Order.guard());
            if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
            a.flips = 0;
            z.chill = 2;
            z.chillBy = 0;
            f.act(Order.skill(D.skill("Shield Bash"), z));
            after[on] = rng.state();
        }
        assertEquals(after[0], after[1], "the stream is where it is without it");
    }

    @Test
    void anAllyAnswersAPrimer() {
        Rules k = rules("REACT", "1", "ALLY_ANSWER", "1");
        Stage st = Run.plan(k).get(0);
        List<Unit> solo = List.of(Unit.hero(k, D.hero("Mage"), 9), Unit.ally(k, D.ally("Bear"), 9), Unit.ally(k, D.ally("Wolf"), 9),
                Unit.ally(k, D.ally("Owl"), 9));
        Unit foe = Unit.enemy(k, D.enemy("Trork Warrior"), st, k.NORMAL, false, 1);
        Fight f = new Fight(k, D, solo, List.of(foe), new Rng(1), new Supplies(0), FightLog.NONE);
        foe.wild = false;
        foe.chill = 2;
        foe.chillBy = 0;
        SimPlayer.Choice c = new SimPlayer(k, D).choose(f, solo.get(1));
        assertEquals("Maul", c.order.skill.name);
        assertSame(foe, c.first);
    }

    @Test
    void dazzle() {
        Rules k = rules("ELEMENTS", "1");
        Blow b = blow(k, "Healer", "Strike", 16, "Trork Chieftain", null);
        assertEquals(Skill.Element.LIGHT, Dice.element(k, b.a, D.strike()));
        assertEquals(2, b.z.dazzle);
        assertTrue(said(b, "    Trork Chieftain: dazzled"));
        assertEquals(0, blow(k, "Healer", "Strike", 12, "Trork Chieftain", null).z.dazzle, "a hit under the Ward does not");
        assertEquals(0, blow(k, "Warrior", "Strike", 16, "Trork Chieftain", null).z.dazzle, "nor another's Strike");
        int own = Dice.critFrom(k, b.a);
        assertEquals(Math.max(16, own - 1), Dice.critFrom(k, b.a, b.z));
        assertEquals(own, Dice.critFrom(k, b.a, b.z2));
        Unit zb = Unit.enemy(k, D.enemy("Zombie"), Run.plan(k).get(0), k.NORMAL, false, 1);
        assertFalse(Dice.staysDown(k, zb, D.strike(), Dice.HIT, 3));
        zb.dazzle = 1;
        assertTrue(Dice.staysDown(k, zb, D.strike(), Dice.HIT, 3), "a dazzled Zombie cannot stand");
        assertEquals(0, blow(rules(), "Healer", "Strike", 16, "Trork Chieftain", null).z.dazzle, "off: no Dazzle");
    }

    @Test
    void everySkillHasTheReviewsTag() {
        assertEquals(Skill.Element.FIRE, D.skill("Fireball").element);
        assertEquals(Skill.Element.ICE, D.skill("Frost Bolt").element);
        for (String n : List.of("Shield Bash", "Slam", "Shatter", "Maul", "Earth Armor")) assertEquals(Skill.Element.EARTH, D.skill(n).element, n);
        for (String n : List.of("Sunder", "Black Hole", "Gust")) assertEquals(Skill.Element.STORM, D.skill(n).element, n);
        for (String n : List.of("Smite", "Daybreak", "Revival")) assertEquals(Skill.Element.LIGHT, D.skill(n).element, n);
        assertEquals(null, D.strike().element);
        assertTrue(D.enemy("Trork Chieftain").weak.contains(Skill.Element.ICE));
        assertTrue(D.enemy("Trork Chieftain").resist.contains(Skill.Element.FIRE));
    }

    @Test
    void aStatusRemembersTheSeatThatLaidIt() {
        Blow b = blow(rules(), "Mage", "Frost Bolt", 20, "Trork Chieftain", null);
        assertTrue(b.z.chill > 0);
        assertEquals(1, b.z.chillBy, "the Mage, seat 1");
    }

    @Test
    void aResistedElementDoesHalfAndOnlyInTheFirstDraftItsRiderNeverLands() {
        int plain = blow(rules(), "Mage", "Fireball", 15, "Trork Chieftain", null).dealt();
        Rules first = rules("ELEMENTS", "1", "RESIST_RIDER", "1");
        assertEquals(0, blow(first, "Mage", "Fireball", 20, "Trork Chieftain", null).z.burnT, "the first draft: a crit, and still no Burn");
        Rules k = rules("ELEMENTS", "1");
        assertTrue(blow(k, "Mage", "Fireball", 20, "Trork Chieftain", null).z.burnT > 0, "the second draft: the Burn lands as on any target");
        int half = blow(k, "Mage", "Fireball", 15, "Trork Chieftain", null).dealt();
        assertTrue(Math.abs(half - plain * 0.5) <= 1, half + " against " + plain);
    }

    @Test
    void aWeaknessDoesAQuarterMore() {
        int plain = blow(rules(), "Mage", "Frost Bolt", 15, "Trork Chieftain", null).dealt();
        int more = blow(rules("ELEMENTS", "1"), "Mage", "Frost Bolt", 15, "Trork Chieftain", null).dealt();
        assertTrue(Math.abs(more - plain * 1.25) <= 1, more + " against " + plain);
        assertEquals(plain, blow(rules("ELEMENTS", "1", "WEAK_DMG", "1.0"), "Mage", "Frost Bolt", 15, "Trork Chieftain", null).dealt());
    }

    @Test
    void aWeaknessLandsTheRiderForSureAndGivesHalfTheCostBack() {
        Rules k = rules("ELEMENTS", "1");
        Blow b = blow(k, "Mage", "Frost Bolt", 5, "Trork Chieftain", null);
        assertTrue(b.lines.get(0).contains("graze"), b.lines.get(0));
        assertTrue(b.z.chill > 0, "a graze chills for sure");
        assertTrue(b.lines.contains("    Mage: a weakness, " + (int) (0.5 * D.skill("Frost Bolt").cost) + " mana back"), b.lines.toString());
        Blow off = blow(rules(), "Mage", "Frost Bolt", 5, "Trork Chieftain", null);
        assertEquals(0, off.z.chill, "off: a graze lays no Chill");
        assertEquals(off.a.mana + 0.5 * D.skill("Frost Bolt").cost, b.a.mana, 1e-9, "half the cost back, on: none off");
    }

    @Test
    void theHealersStrikeIsLightWithTheElements() {
        Unit h = Unit.hero(rules(), D.hero("Healer"), 9);
        assertEquals(null, Dice.element(rules(), h, D.strike()));
        assertEquals(Skill.Element.LIGHT, Dice.element(rules("ELEMENTS", "1"), h, D.strike()));
        assertEquals(null, Dice.element(rules("ELEMENTS", "1"), Unit.hero(rules(), D.hero("Mage"), 9), D.strike()));
    }

    @Test
    void theSimulatedPlayerSeesWeakAndResist() {
        Rules on = rules("ELEMENTS", "1"), off = rules();
        Blow b = blow(on, "Mage", "Fireball", 15, "Trork Chieftain", null);
        double vOn = new SimPlayer(on, D).attackValueOf(b.a, b.z, D.skill("Fireball"));
        double vOff = new SimPlayer(off, D).attackValueOf(b.a, b.z, D.skill("Fireball"));
        assertTrue(vOff > vOn, "a resisted Fireball is worth less: " + vOn + " against " + vOff);
    }
}
