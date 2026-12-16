package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * State per seat (the model's commit cfe549f, Dec 16; the review's F2/F3): every party member with Step In or Vigil
 * fires its own, once a round, the first in seat order that can; a Seer's kept dice are her seat's. On loaded dice, as
 * RulesTest; the model's twins are check_d20's "state per seat" checks (two Tanks, two Healers). Ranks and upgrades,
 * which the model also keys by seat now, are not in the Java rules (RANKS and UPGRADES are held at 0).
 */
class SeatsTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static Unit hero(String name) {
        return Unit.hero(K, D.hero(name), 5);
    }

    private static Unit foe(String name) {
        return Unit.enemy(K, D.enemy(name), Run.plan(K).get(0), K.NORMAL, false, 1);
    }

    private static void shows(Unit enemy, String move, Unit target) {
        enemy.intents.clear();
        enemy.intents.add(new Intent(D.skill(move), target));
    }

    private static void still(List<Unit> party) {
        for (Unit u : party) {
            u.flips = 0;
            u.sides = 0;
        }
    }

    @Test
    void aFightWiresEveryStepInAndVigilInSeatOrder() {
        Unit t1 = hero("Tank"), t2 = hero("Tank"), h1 = hero("Healer"), h2 = hero("Healer"), z = foe("Zombie");
        List<Unit> party = List.of(t1, h1, t2, h2);
        new Fight(K, D, party, List.of(z), new Loaded(1), new Supplies(1), null);
        for (Unit p : party) {
            assertEquals(List.of(t1, t2), p.steppers, p.name);
            assertEquals(List.of(h1, h2), p.keepers, p.name);
        }
        assertEquals(List.of(), z.steppers, "an enemy has none");
    }

    @Test
    void twoTanksEachStepInOnceARoundTheFirstInSeatOrderFirst() {
        Unit t1 = hero("Tank"), t2 = hero("Tank"), t3 = hero("Tank");
        Unit z1 = foe("Zombie"), z2 = foe("Zombie"), z3 = foe("Zombie");
        List<Unit> party = List.of(t1, t2, t3);
        // the order: the Zombies first, in turn; each Bites the third Tank, whom the other two stand by
        Loaded dice = new Loaded(1).d20(1, 1, 1, 20, 19, 18).d20(15, 14).d20(15, 14).d20(15);
        Fight f = new Fight(K, D, party, List.of(z1, z2, z3), dice, new Supplies(1), null);
        still(party);
        assertSame(t1, Dice.stepsIn(K, z1, t3), "the round's first attack on him: the first Tank's");
        assertFalse(Dice.stepsIn(K, z1, t1) == t1, "nobody stands by himself");
        for (Unit z : List.of(z1, z2, z3)) shows(z, "Bite", t3);
        f.advance();
        assertTrue(t1.stepped && t2.stepped, "each Tank's own Step In was read");
        assertEquals(2, f.result.stepIns, "two Step Ins; the third Bite was rolled plainly");
        assertEquals(0, dice.left(), "two dice, two dice, then one");
        assertNull(Dice.stepsIn(K, z1, t3), "neither has one left this round");
    }

    @Test
    void eachTankStepsInByHisOwnRule() {
        Unit t1 = hero("Tank"), t2 = hero("Tank"), w = hero("Warrior"), m = hero("Mage"), z = foe("Zombie");
        new Fight(K, D, List.of(t1, t2, w, m), List.of(z), new Loaded(1), new Supplies(1), null);
        t2.style = UnitDef.Style.WARDEN;            // the second a Warden: he stands by either rank
        assertSame(t1, Dice.stepsIn(K, z, w), "the Warrior in front: the first Tank's");
        assertSame(t2, Dice.stepsIn(K, z, m), "the Mage behind: only the Warden's");
        t2.stepped = true;
        t2.stepsRound = 1;                          // his one cover this round used (C3: Step In counts its covers)
        assertNull(Dice.stepsIn(K, z, m), "and the first Tank's own rule does not reach the back");
    }

    @Test
    void twoHealersEachKeepTheirOwnVigil() {
        Unit tank = hero("Tank"), h1 = hero("Healer"), h2 = hero("Healer");
        Unit z1 = foe("Zombie"), z2 = foe("Zombie"), z3 = foe("Zombie");
        List<Unit> party = List.of(tank, h1, h2);
        Skill bite = D.skill("Bite");
        // the Zombies first; three Bites at the Tank, each a hit that leaves him low (a 16 against Armour 16 needs 11)
        Loaded dice = new Loaded(1).d20(1, 1, 1, 20, 19, 18).d20(16).d20(16).d20(16);
        Fight f = new Fight(K, D, party, List.of(z1, z2, z3), dice, new Supplies(1), null);
        still(party);
        for (Unit z : List.of(z1, z2, z3)) shows(z, "Bite", tank);
        int dmg = Stats.round(Dice.damage(K, z1, tank, bite));
        tank.hp = 3 * dmg + 4;              // low after each Bite: under a third of his health, never down
        assertTrue(tank.hp - dmg < K.VIGIL_AT * tank.maxHp, "the first Bite leaves him low");
        f.advance();
        assertTrue(h1.vigiled && h2.vigiled, "each Healer's own Vigil answered a blow");
        assertEquals(2, f.result.vigils, "and the third found neither ready");
    }

    @Test
    void eachSeerKeepsHerOwnDice() {
        Unit h1 = hero("Healer"), t = hero("Tank"), h2 = hero("Healer"), z = foe("Zombie");
        h1.style = h2.style = UnitDef.Style.SEER;
        Supplies sup = new Supplies(1);
        sup.kept(0).addAll(List.of(5, 17));
        sup.kept(2).addAll(List.of(9));
        new Fight(K, D, List.of(h1, t, h2), List.of(z), new Loaded(1), sup, null);
        assertSame(sup.kept(0), h1.kept, "the first Seer holds the dice of seat 0");
        assertSame(sup.kept(2), h2.kept, "the second those of seat 2");
        assertNull(t.kept, "the Tank is no Seer");
        assertEquals(List.of(9), h2.kept);
    }
}
