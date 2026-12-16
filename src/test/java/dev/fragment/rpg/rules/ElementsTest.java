package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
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
    void aResistedElementDoesHalfAndItsRiderNeverLands() {
        int plain = blow(rules(), "Mage", "Fireball", 15, "Trork Chieftain", null).dealt();
        Rules k = rules("ELEMENTS", "1");
        Blow crit = blow(k, "Mage", "Fireball", 20, "Trork Chieftain", null);
        assertEquals(0, crit.z.burnT, "a crit, and still no Burn");
        int half = blow(k, "Mage", "Fireball", 15, "Trork Chieftain", null).dealt();
        assertTrue(Math.abs(half - plain * 0.5) <= 1, half + " against " + plain);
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
