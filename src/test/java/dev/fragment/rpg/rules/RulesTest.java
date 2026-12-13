package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The rules of a fight worked by hand, on loaded dice, so nothing here depends on luck or on the simulated player:
 * the die and its four results, his ladder, ranks and reach, a fight's questions (order, flip, Onrush), class powers, creature
 * tricks, the sidestep and the reactions. The numbers they are held to are the design doc's d20 tab.
 */
class RulesTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final Skill STRIKE = D.strike();

    private static Stage stage(int n) {
        return Run.plan(K).get(n - 1);
    }

    private static Unit hero(String name, int level) {
        return Unit.hero(K, D.hero(name), level);
    }

    private static Unit foe(String name) {
        return Unit.enemy(K, D.enemy(name), stage(1), K.NORMAL, false, 1);
    }

    private static Fight fight(Loaded dice, List<Unit> party, List<Unit> foes) {
        return new Fight(K, D, party, foes, dice, new Supplies(1), null);
    }

    /** What a full hit of this move does to this target as they stand: traits, cover, a Guard and a blunt blow are in it. */
    private static double full(Unit att, Unit tgt, Skill s) {
        return Dice.damage(K, att, tgt, s);
    }

    /**
     * Plays on to the next member who must decide, as Fight.advance does, and answers a Warrior's Onrush with no: the
     * tests that want one declare it themselves.
     */
    private static Unit next(Fight f) {
        Unit u = f.advance();
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
        return u;
    }

    /** Shows this move at this target as the enemy's next, so no draw decides it. */
    private static void shows(Unit enemy, String move, Unit target) {
        enemy.intents.clear();
        enemy.intents.add(new Intent(D.skill(move), target));
    }

    // ---- the die

    @Test
    void aRollIsReadInFourDegrees() {
        // against Armour 14 with the bonus of 5 the die must show 9
        assertEquals(Dice.CRIT, Dice.degree(K, 20, 20, 9, false));
        assertEquals(Dice.HIT, Dice.degree(K, 9, 9, 9, false));
        assertEquals(Dice.GRAZE, Dice.degree(K, 8, 8, 9, false));
        assertEquals(Dice.GRAZE, Dice.degree(K, 5, 5, 9, false), "short by 4 still grazes");
        assertEquals(Dice.MISS, Dice.degree(K, 4, 4, 9, false));
        assertEquals(Dice.MISS, Dice.degree(K, 1, 6, 9, false), "a natural 1 misses, whatever the small dice add");
        assertEquals(Dice.GRAZE, Dice.degree(K, 1, 1, 9, true), "a spell never misses outright");
        assertEquals(Dice.CRIT, Dice.degree(K, 20, 12, 30, false), "a natural 20 is a crit, whatever is taken off");
    }

    @Test
    void theOddsAreTheDraftTabs() {
        // "with +5 a blow misses outright 20% of the time against Armour 14 and 30% against the Tank's 16"
        double[] c = Dice.chances(K, 14 - K.BONUS, Dice.NO_RIDER, 0, 0, false);
        assertEquals(0.05, c[0], 1e-12);
        assertEquals(0.55, c[1], 1e-12);
        assertEquals(0.20, c[2], 1e-12);
        assertEquals(0.20, c[3], 1e-12);
        assertEquals(0.30, Dice.chances(K, 16 - K.BONUS, Dice.NO_RIDER, 0, 0, false)[3], 1e-12);
        assertEquals(0.0, Dice.chances(K, 16 - K.BONUS, Dice.NO_RIDER, 0, 0, true)[3], 1e-12, "a spell grazes where a blade would miss");
        // the lower of two dice misses when either shows 4 or less; the higher only when both do
        assertEquals(1.0 - 0.8 * 0.8, Dice.chances(K, 9, Dice.NO_RIDER, -1, 0, false)[3], 1e-12);
        assertEquals(0.2 * 0.2, Dice.chances(K, 9, Dice.NO_RIDER, 1, 0, false)[3], 1e-12);
        // a rider lands when the die alone meets the Ward: Ward 12, so a 12 or more, which is 9 faces of 20
        assertEquals(9 / 20.0, Dice.chances(K, 9, 12, 0, 0, false)[4], 1e-12);
        for (int need = 2; need <= 20; need++) {
            for (int mode = -1; mode <= 1; mode++) {
                for (int small = -1; small <= 2; small++) {
                    double[] x = Dice.chances(K, need, Dice.NO_RIDER, mode, small, false);
                    assertEquals(1.0, x[0] + x[1] + x[2] + x[3], 1e-12, "the four results are every roll");
                }
            }
        }
    }

    @Test
    void aBlowDoesItsPowerAndNothingIsTakenOff() {
        Unit warrior = hero("Warrior", 5), ghoul = foe("Ghoul");
        Skill heavy = D.skill("Heavy Blow");
        Fight f = fight(new Loaded(1).d20(20, 1).d20(9), List.of(warrior), List.of(ghoul));
        assertSame(warrior, next(f));
        assertEquals(Fight.Ask.ORDER, f.asks());
        f.act(Order.skill(heavy, ghoul));
        assertEquals(Fight.Ask.FLIP, f.asks(), "a hero with a flip left is asked before the roll is carried out");
        assertEquals(Dice.HIT, f.roll().readings.get(0).degree, "Armour 14 needs a 9");
        assertEquals(9, f.roll().readings.get(0).need());
        f.flip(-1);
        assertEquals(warrior.power * heavy.mult * warrior.out, full(warrior, ghoul, heavy), 0.0, "Power times the move, and his traits");
        assertEquals(ghoul.maxHp - Stats.round(full(warrior, ghoul, heavy)), ghoul.hp);
        assertEquals(2, warrior.flips, "leaving the dice costs no flip");
    }

    @Test
    void aFlipTurnsTheDieOverAndCostsOne() {
        Unit warrior = hero("Warrior", 5), ghoul = foe("Ghoul");
        Skill heavy = D.skill("Heavy Blow");
        Fight f = fight(new Loaded(1).d20(20, 1).d20(3), List.of(warrior), List.of(ghoul));
        next(f);
        f.act(Order.skill(heavy, ghoul));
        Roll roll = f.roll();
        assertEquals(Dice.MISS, roll.readings.get(0).degree, "a 3 against a 9 falls short by more than 4");
        assertEquals(Dice.HIT, roll.read(K, roll.alt(0)).get(0).degree, "turned over it is an 18");
        f.flip(0);
        assertEquals(18, roll.dice[0]);
        assertEquals(3, roll.flipped);
        assertEquals(1, warrior.flips);
        assertEquals(1, f.result.flips);
        assertEquals(ghoul.maxHp - Stats.round(full(warrior, ghoul, heavy)), ghoul.hp);
    }

    @Test
    void aGrazeDoesHalfAndACritItsMultiple() {
        Unit warrior = hero("Warrior", 5), ghoul = foe("Ghoul");
        Fight f = fight(new Loaded(1).d20(20, 1).d20(6), List.of(warrior), List.of(ghoul));
        next(f);
        f.act(Order.skill(STRIKE, ghoul));
        f.flip(-1);
        assertEquals(ghoul.maxHp - Stats.round(full(warrior, ghoul, STRIKE) * K.GRAZE_DMG), ghoul.hp);
        Unit other = foe("Ghoul");
        Roll roll = new Roll(K, warrior, STRIKE, List.of(other), new Dice.Terms[]{new Dice.Terms(false, 9, Dice.NO_RIDER, 0, 0, 0)}, new int[]{20}, 0, new int[]{0});
        assertEquals(Dice.CRIT, roll.readings.get(0).degree);
        assertEquals(Stats.round(full(warrior, other, STRIKE) * warrior.critPow * K.CRIT_TOP), roll.readings.get(0).damage, "a natural 20");
        Roll lower = new Roll(K, warrior, STRIKE, List.of(other), new Dice.Terms[]{new Dice.Terms(false, 9, Dice.NO_RIDER, 0, 0, 0)}, new int[]{19}, 0, new int[]{0});
        assertEquals(Dice.CRIT, lower.readings.get(0).degree, "his Luck makes a 19 a crit at level 5");
        assertEquals(Stats.round(full(warrior, other, STRIKE) * warrior.critPow), lower.readings.get(0).damage);
    }

    @Test
    void luckLowersTheFaceACritStartsOnAndATwentyDoesAQuarterMore() {
        // Angel's ladder, way B (Dec 12): one face lower for every 3 Luck, from 17 at the most; enemies on a 20 alone
        assertEquals(3, K.LUCK_PER_FACE);
        assertEquals(3, K.CRIT_FACES);
        assertEquals(1.25, K.CRIT_TOP, 0.0);
        assertEquals(19, Dice.critFrom(K, hero("Warrior", 1)));
        assertEquals(18, Dice.critFrom(K, hero("Warrior", 8)));
        assertEquals(17, Dice.critFrom(K, hero("Warrior", 15)));
        assertEquals(19, Dice.critFrom(K, hero("Tank", 3)));
        assertEquals(20, Dice.critFrom(K, hero("Healer", 12)));
        assertEquals(19, Dice.critFrom(K, hero("Healer", 13)));
        assertEquals(20, Dice.critFrom(K, foe("Trork Warrior")), "an enemy crits on a 20 alone");
        // against Armour 14 (a 9 to hit), crits from 17
        assertEquals(Dice.CRIT, Dice.degree(K, 17, 17, 9, false, 17));
        assertEquals(Dice.HIT, Dice.degree(K, 16, 16, 9, false, 17));
        assertEquals(Dice.GRAZE, Dice.degree(K, 17, 7, 9, false, 17), "a high die the small dice bring under the number is no crit");
        assertEquals(Dice.CRIT, Dice.degree(K, 20, 3, 9, false, 17), "a natural 20 is a crit whatever it needed");
        Unit warrior = hero("Warrior", 15);
        assertEquals(warrior.critPow * 1.25, Dice.critMult(K, warrior, 20), 0.0);
        assertEquals(warrior.critPow, Dice.critMult(K, warrior, 17), 0.0);
        // on one die: four crit faces of twenty, one of them a natural 20
        double[] c = Dice.chances(K, 9, Dice.NO_RIDER, 0, 0, false, 17);
        assertEquals(0.20, c[0], 1e-12);
        assertEquals(0.40, c[1], 1e-12);
        assertEquals(0.05, c[7], 1e-12);
        assertEquals(warrior.critPow * (0.15 + 0.05 * 1.25) / 0.20, Dice.critMean(K, warrior, c), 1e-12);
    }

    // ---- ranks and reach

    @Test
    void aBlowReachesTheFrontRankOnlyAndASpellAnyone() {
        Unit tank = hero("Tank", 1), mage = hero("Mage", 1), zombie = foe("Zombie"), archer = foe("Skeleton Archer");
        Fight f = fight(new Loaded(1).d20(20, 19, 1, 1), List.of(tank, mage), List.of(zombie, archer));
        assertSame(tank, next(f));
        assertNotNull(f.problem(Order.skill(STRIKE, archer)), "the archer stands behind the Zombie");
        assertNull(f.problem(Order.skill(STRIKE, zombie)));
        assertEquals(Dice.Reach.SPELL, Dice.reach(K, mage, STRIKE), "a caster's Strike is a bolt");
        assertEquals(List.of(zombie, archer), Dice.cands(K, mage, STRIKE, f.foes));
        zombie.hp = 0;
        assertNull(f.problem(Order.skill(STRIKE, archer)), "with the front rank gone the back rank is the front");
    }

    @Test
    void whatMakesItTwoDiceAndWhatCancels() {
        Unit tank = hero("Tank", 1), mage = hero("Mage", 1);
        Unit zombie = foe("Zombie"), archer = foe("Skeleton Archer"), trork = foe("Trork Warrior"), wolf = foe("Wolf");
        Skill shot = D.skill("Shot"), bite = D.skill("Bite");
        fight(new Loaded(1), List.of(tank, mage), List.of(zombie, archer, trork, wolf));
        Dice.Terms t = Dice.rolled(K, archer, mage, shot, false);
        assertEquals(mage.armour + K.COVER - K.BONUS, t.need(), "a back-rank target has cover from arrows while its front holds");
        assertEquals(0, t.mode());
        assertEquals(tank.armour - K.BONUS, Dice.rolled(K, archer, tank, shot, false).need(), "no cover in the front rank");
        assertEquals(-1, Dice.rolled(K, zombie, tank, bite, true).mode(), "a Guard: the lower die");
        assertEquals(1, Dice.rolled(K, trork, tank, bite, false).mode(), "wild swings: the higher die on its attacks");
        assertEquals(1, Dice.rolled(K, tank, trork, STRIKE, false).mode(), "... and on attacks on it");
        assertEquals(0, Dice.rolled(K, trork, tank, bite, true).mode(), "one reason each way cancels");
        assertEquals(1, Dice.rolled(K, wolf, tank, bite, false).mode(), "a Wolf with another of its side in its rank");
        zombie.hp = 0;
        trork.hp = 0;
        assertEquals(0, Dice.rolled(K, wolf, tank, bite, false).mode(), "a Wolf alone in its rank has no pack");
        wolf.hp = 0;
        assertEquals(-1, Dice.rolled(K, archer, mage, shot, false).mode(), "an arrow loosed from the front rank: the lower die");
        assertEquals(archer.ward - K.BONUS, Dice.rolled(K, mage, archer, D.skill("Fireball"), false).need(), "a spell rolls against Ward");
    }

    @Test
    void aGuardKeepsTheLowerDieAndHalvesTheBlow() {
        Unit tank = hero("Tank", 1), zombie = foe("Zombie");
        Skill bite = D.skill("Bite");
        // the order: the Tank first; then the Zombie's Bite rolls 15 and 12 against a Guard
        Fight f = fight(new Loaded(1).d20(20, 1).d20(15, 12), List.of(tank), List.of(zombie));
        shows(zombie, "Bite", tank);
        next(f);
        f.act(Order.guard());
        assertEquals(zombie.power * bite.mult * K.GUARD_CUT, full(zombie, tank, bite), 0.0);
        next(f);
        // Armour 16 needs an 11: the lower die, 12, hits, for half
        assertEquals(tank.maxHp - Stats.round(zombie.power * bite.mult * K.GUARD_CUT), tank.hp);
    }

    @Test
    void aStaggerWeakensTheNextRollAndIsThenSpent() {
        Unit warrior = hero("Warrior", 5), ghoul = foe("Ghoul");
        Skill shatter = D.skill("Shatter");
        // the Warrior first; his Shatter shows 12, which alone meets the Ghoul's Ward of 12: the rider lands
        Fight f = fight(new Loaded(1).d20(20, 1).d20(12).d20(18, 13), List.of(warrior), List.of(ghoul));
        shows(ghoul, "Bite", warrior);
        next(f);
        f.act(Order.skill(shatter, ghoul));
        f.flip(-1);
        assertTrue(ghoul.stag);
        int before = warrior.hp;
        next(f);
        // the Ghoul keeps its action: the lower of 18 and 13 with 5 off is an 8 against a 9, a graze
        assertEquals(before - Math.max(1, Stats.round(full(ghoul, warrior, D.skill("Bite")) * K.GRAZE_DMG)), warrior.hp);
        assertFalse(ghoul.stag, "the Stagger is used up by the roll it weakened");
        assertEquals(K.STEADY_TURNS, ghoul.steady);
        assertEquals(1, f.result.staggered[Unit.ENEMIES]);
    }

    @Test
    void aRiderNeedsTheDieAloneToMeetTheWard() {
        Unit warrior = hero("Warrior", 5), ghoul = foe("Ghoul");
        Fight f = fight(new Loaded(1).d20(20, 1).d20(11), List.of(warrior), List.of(ghoul));
        next(f);
        f.act(Order.skill(D.skill("Shatter"), ghoul));
        f.flip(-1);
        assertTrue(ghoul.hp < ghoul.maxHp, "an 11 hits Armour 14");
        assertFalse(ghoul.stag, "but it does not meet the Ward of 12");
    }

    // ---- the order

    @Test
    void theOrderIsTheDiePlusSpeedAndAnAmbushPutsTheEnemiesFirst() {
        Unit tank = hero("Tank", 1), warrior = hero("Warrior", 1), zombie = foe("Zombie");
        Fight f = fight(new Loaded(1).d20(10, 8, 10), List.of(tank, warrior), List.of(zombie));
        assertEquals(14, tank.order);
        assertEquals(14, warrior.order);
        assertEquals(14, zombie.order);
        assertEquals(List.of(tank, warrior, zombie), f.order(false), "ties go to the party, then to the earlier seat");
        assertEquals(List.of(zombie, tank, warrior), f.order(true));
        Unit t2 = hero("Tank", 1), z2 = foe("Zombie");
        Fight ambushed = new Fight(K, D, List.of(t2), List.of(z2), new Loaded(2).d20(20, 1), new Supplies(), null, true);
        next(ambushed);
        assertEquals(1, ambushed.result.enemyActions, "in an ambush the enemies act before the party in round 1");
    }

    // ---- class powers

    @Test
    void aTurnHasOneQuickAction() {
        Unit tank = hero("Tank", 1), zombie = foe("Zombie");
        Fight f = fight(new Loaded(1).d20(20, 1), List.of(tank), List.of(zombie));
        tank.hp = 10;
        next(f);
        assertTrue(f.canPower());
        assertTrue(f.power(), "Grit");
        assertEquals(10 + Stats.round(K.GRIT * tank.maxHp), tank.hp);
        assertEquals(K.POWER_USES - 1, tank.uses);
        assertFalse(f.sip(), "the potion would be a second quick action");
        assertFalse(f.power());
        assertEquals(1, f.supplies.potions);
    }

    @Test
    void drawDeepBringsAQuarterOfTheManaBack() {
        Unit mage = hero("Mage", 1), zombie = foe("Zombie");
        Fight f = fight(new Loaded(1).d20(20, 1), List.of(mage), List.of(zombie));
        next(f);
        mage.mana = 1.0;
        assertTrue(f.power());
        assertEquals(1.0 + K.DRAW * mage.maxMana, mage.mana, 0.0);
        assertEquals(1, f.result.powers[UnitDef.Power.DRAW_DEEP.ordinal()]);
    }

    @Test
    void onrushIsDeclaredBeforeTheFirstActionAndIsASecondActionWithNoQuickActionOfItsOwn() {
        Unit warrior = hero("Warrior", 5), zombie = foe("Zombie");
        Fight f = fight(new Loaded(1).d20(20, 1), List.of(warrior), List.of(zombie));
        assertSame(warrior, f.advance());
        assertEquals(Fight.Ask.ONRUSH, f.asks(), "declared as his turn starts (Angel, Dec 11)");
        f.onrush(true);
        assertEquals(K.POWER_USES - 1, warrior.uses);
        assertEquals(1, f.result.powers[UnitDef.Power.ONRUSH.ordinal()]);
        assertEquals(Fight.Ask.ORDER, f.asks());
        assertTrue(f.quickLeft(), "the first action keeps the turn's quick action");
        f.act(Order.guard());
        assertEquals(Fight.Ask.ORDER, f.asks(), "the second action");
        assertSame(warrior, f.waiting());
        assertFalse(f.quickLeft());
        assertFalse(f.sip());
        assertEquals(2, f.result.partyActions);
        f.act(Order.guard());
        assertEquals(Fight.Ask.NONE, f.asks(), "two actions, and his turn is over");
        assertEquals(K.POWER_USES - 1, warrior.uses);
        // declined: one action
        Unit w2 = hero("Warrior", 5);
        Fight g = fight(new Loaded(1).d20(20, 1), List.of(w2), List.of(foe("Zombie")));
        g.advance();
        g.onrush(false);
        g.act(Order.guard());
        assertEquals(Fight.Ask.NONE, g.asks());
        assertEquals(K.POWER_USES, w2.uses);
    }

    @Test
    void anOnrushsSecondActionIsLostWhenTheFirstWinsTheFight() {
        Unit warrior = hero("Warrior", 5), wolf = foe("Wolf");
        Fight f = fight(new Loaded(1).d20(20, 1).d20(15), List.of(warrior), List.of(wolf));
        wolf.hp = 1;
        f.advance();
        f.onrush(true);
        f.act(Order.skill(STRIKE, wolf));
        f.flip(-1);
        assertEquals(0, wolf.hp);
        assertNull(f.advance(), "the fight is won");
        assertTrue(f.result.win);
        assertEquals(1, f.result.partyActions);
        assertEquals(K.POWER_USES - 1, warrior.uses, "the use is spent all the same");
    }

    @Test
    void daybreakHoldsTheUndeadUntilTheyAreHurt() {
        Unit healer = hero("Healer", 1), warrior = hero("Warrior", 1), first = foe("Zombie"), second = foe("Zombie");
        // the order: Healer, Warrior, the Zombies. Her Daybreak shows a 10 against Ward 10 (a 5 is needed): both are held
        // then the Warrior's Strike shows a 12, and so does the freed Zombie's Bite
        Fight f = fight(new Loaded(1).d20(20, 19, 1, 1).d20(10).d20(12).d20(12), List.of(healer, warrior), List.of(first, second));
        assertSame(healer, next(f));
        assertNull(f.problem(Order.power()));
        f.act(Order.power());
        assertEquals(K.DAYBREAK, first.cower);
        assertEquals(K.DAYBREAK, second.cower);
        assertEquals(2, f.result.cowed);
        assertEquals(K.POWER_USES - 1, healer.uses);
        assertSame(warrior, next(f));
        f.act(Order.skill(STRIKE, first));
        f.flip(-1);
        assertTrue(first.hp < first.maxHp);
        assertEquals(0, first.cower, "a creature that cowers is freed the moment it is hurt");
        assertSame(healer, next(f));
        assertEquals(1, f.result.enemyActions, "the freed one acted");
        assertEquals(1, f.result.cowering, "the other spent its turn cowering");
        assertEquals(K.DAYBREAK - 1, second.cower);
        assertNotNull(f.problem(Order.skill(D.skill("Mend"), null)));
    }

    // ---- tricks

    @Test
    void aZombieStandsBackUpUnlessTheDieIsHighOrTheBlowIsFire() {
        Unit warrior = hero("Warrior", 5), zombie = foe("Zombie");
        Fight f = fight(new Loaded(1).d20(20, 1).d20(6), List.of(warrior), List.of(zombie));
        zombie.hp = 5;
        next(f);
        f.act(Order.skill(STRIKE, zombie));
        assertFalse(f.roll().readings.get(0).kills, "a 6 hits Armour 9, and leaves it standing");
        f.flip(-1);
        assertEquals(1, zombie.hp);
        assertEquals(1, f.result.stoodBack);

        Unit w2 = hero("Warrior", 5), z2 = foe("Zombie");
        f = fight(new Loaded(1).d20(20, 1).d20(11), List.of(w2), List.of(z2));
        z2.hp = 5;
        next(f);
        f.act(Order.skill(STRIKE, z2));
        f.flip(-1);
        assertEquals(0, z2.hp, "the die showed 11");
        next(f);
        assertTrue(f.over() && f.result.win);

        Unit mage = hero("Mage", 1), z3 = foe("Zombie");
        // alone, the Mage casts from the front rank: two dice, the lower
        f = fight(new Loaded(1).d20(20, 1).d20(6, 9), List.of(mage), List.of(z3));
        z3.hp = 5;
        next(f);
        f.act(Order.skill(D.skill("Fireball"), z3));
        f.flip(-1);
        assertEquals(0, z3.hp, "fire puts it down for good");
    }

    @Test
    void aBluntBlowCountsDoubleOnASkeletonArcher() {
        Unit tank = hero("Tank", 1), archer = foe("Skeleton Archer"), zombie = foe("Zombie");
        Skill bash = D.skill("Shield Bash");
        assertEquals(tank.power * bash.mult, Dice.damage(K, tank, zombie, bash), 0.0);
        assertEquals(tank.power * bash.mult * K.BLUNT, Dice.damage(K, tank, archer, bash), 0.0);
        assertEquals(tank.power, Dice.damage(K, tank, archer, STRIKE), 0.0, "his Strike is not blunt");
    }

    @Test
    void aGhoulsRendNumbsWhenItsDieMeetsTheWard() {
        Unit warrior = hero("Warrior", 1), ghoul = foe("Ghoul");
        // the Ghoul first; its Rend shows a 14 against Armour 14 (a 9 is needed) and Ward 13
        Fight f = fight(new Loaded(1).d20(1, 20).d20(14).d20(15), List.of(warrior), List.of(ghoul));
        shows(ghoul, "Rend", warrior);
        assertSame(warrior, next(f));
        assertEquals(1, warrior.numb);
        assertNotNull(f.problem(Order.skill(D.skill("Heavy Blow"), ghoul)), "numb: a Strike or a Guard");
        assertNull(f.problem(Order.skill(STRIKE, ghoul)));
        assertNull(f.problem(Order.guard()));
        f.act(Order.skill(STRIKE, ghoul));
        f.flip(-1);
        assertEquals(Fight.Ask.NONE, f.asks(), "no Onrush while numb");
        assertEquals(0, warrior.numb, "it lasts his next turn");
    }

    // ---- the sidestep and the reactions

    @Test
    void aHeavyBlowIsSidesteppedIntoAGraze() {
        Unit mage = hero("Mage", 5), trork = foe("Trork Warrior"), zombie = foe("Zombie");
        Skill swing = D.skill("Heavy Swing"), bite = D.skill("Bite");
        assertEquals(1, mage.sides, "one sidestep for every 5 points of Agility");
        // the Trork first; its wild Heavy Swing keeps the higher of 15 and 6: a hit that would take a third of her health
        Fight f = fight(new Loaded(1).d20(1, 20, 1).d20(15, 6), List.of(mage), List.of(trork, zombie));
        shows(trork, "Heavy Swing", mage);
        double full = full(trork, mage, swing);
        assertTrue(Dice.sidesteps(K, mage, full));
        assertFalse(Dice.sidesteps(K, mage, full(zombie, mage, bite)), "a Bite is not a third of her health");
        zombie.hp = 0;
        next(f);
        assertEquals(mage.maxHp - Math.max(1, Stats.round(full * K.GRAZE_DMG)), mage.hp);
        assertEquals(0, mage.sides);
        assertEquals(1, f.result.sidesteps);
    }

    @Test
    void theTankStepsInOnceARoundAndTheWarriorPaysAClumsyBlowBack() {
        Unit tank = hero("Tank", 1), warrior = hero("Warrior", 1), first = foe("Zombie"), second = foe("Zombie");
        // the Zombies first. The first Bite at the Warrior keeps the lower of 15 and 3 (the Tank steps in): a miss, and
        // clumsy enough for a Payback, whose Strike shows a 10. The second Bite is one die, a 12: a hit
        Fight f = fight(new Loaded(1).d20(1, 1, 20, 20).d20(15, 3).d20(10).d20(12), List.of(tank, warrior), List.of(first, second));
        shows(first, "Bite", warrior);
        shows(second, "Bite", warrior);
        assertSame(warrior, next(f));
        assertEquals(Fight.Ask.FLIP, f.asks(), "his Payback's roll waits for his flip, in the enemy's turn");
        assertSame(STRIKE, f.roll().skill);
        assertEquals(warrior.maxHp, warrior.hp, "the first Bite missed");
        assertEquals(1, f.result.stepIns);
        f.flip(-1);
        assertEquals(first.maxHp - Stats.round(full(warrior, first, STRIKE)), first.hp);
        assertEquals(1, f.result.paybacks);
        next(f);
        assertEquals(warrior.maxHp - Stats.round(full(second, warrior, D.skill("Bite"))), warrior.hp, "the second Bite read one die");
        assertEquals(1, f.result.stepIns);
        assertEquals(1, f.result.paybacks);
    }

    @Test
    void afterglowLandsAPaidSpellAgainAtHalf() {
        Unit tank = hero("Tank", 1), mage = hero("Mage", 1), ghoul = foe("Ghoul");
        Skill fireball = D.skill("Fireball");
        Fight f = fight(new Loaded(1).d20(1, 20, 1).d20(16), List.of(tank, mage), List.of(ghoul));
        assertSame(mage, next(f));
        f.act(Order.skill(fireball, ghoul));
        f.flip(-1);
        int dmg = Stats.round(full(mage, ghoul, fireball));
        assertEquals(ghoul.maxHp - dmg - Stats.round(dmg * K.ECHO), ghoul.hp, "a 16 shows 15 or more");
        assertEquals(1, f.result.afterglows);

        Unit t2 = hero("Tank", 1), m2 = hero("Mage", 1), g2 = foe("Ghoul");
        f = fight(new Loaded(1).d20(1, 20, 1).d20(14), List.of(t2, m2), List.of(g2));
        next(f);
        f.act(Order.skill(fireball, g2));
        f.flip(-1);
        assertEquals(g2.maxHp - dmg, g2.hp, "a 14 does not");
    }

    @Test
    void theHealersVigilMendsAnAllyABlowLeavesLow() {
        Unit tank = hero("Tank", 1), healer = hero("Healer", 1), zombie = foe("Zombie");
        Skill bite = D.skill("Bite");
        // the Zombie first; its Bite shows a 16 against Armour 16 (an 11 is needed)
        Fight f = fight(new Loaded(1).d20(1, 1, 20).d20(16), List.of(tank, healer), List.of(zombie));
        shows(zombie, "Bite", tank);
        int dmg = Stats.round(full(zombie, tank, bite));
        tank.hp = Stats.round(K.VIGIL_AT * tank.maxHp) + dmg - 2;       // the Bite leaves him just under a third
        int left = tank.hp - dmg;
        double mana = healer.maxMana * K.START_MANA;
        assertSame(healer, next(f));
        assertEquals(left + Stats.round(healer.magic * K.VIGIL), tank.hp);
        assertEquals(mana - K.VIGIL_MANA + healer.flow, healer.mana, 1e-9, "it costs her mana; then her own turn's Flow came");
        assertEquals(1, f.result.vigils);
    }

    // ---- elites

    @Test
    void theFiveAffixes() {
        Unit zombie = foe("Zombie");
        int hp = zombie.maxHp;
        assertEquals(Unit.Affix.ARMOURED, Run.affix(K, List.of(zombie), new Rng(1), 1));
        assertEquals(Stats.round(hp * K.ARMOURED), zombie.maxHp);
        assertNull(Run.affix(K, List.of(zombie), new Rng(1), 2), "an enemy takes one affix");

        // swift: 10 more on the order roll
        Unit tank = hero("Tank", 1), swift = foe("Zombie");
        swift.affix = Unit.Affix.SWIFT;
        fight(new Loaded(1).d20(10, 10), List.of(tank), List.of(swift));
        assertEquals(10 + swift.speed + K.SWIFT, swift.order);

        // splitting: dying, it leaves two at a share of its health, which act from the next round
        Unit warrior = hero("Warrior", 5), splitter = foe("Ghoul");
        splitter.affix = Unit.Affix.SPLITTING;
        Fight f = fight(new Loaded(1).d20(20, 1).d20(15), List.of(warrior), List.of(splitter));
        splitter.hp = 1;
        next(f);
        f.act(Order.skill(STRIKE, splitter));
        f.flip(-1);
        assertEquals(3, f.foes.size());
        assertEquals(Math.max(1, Stats.round(K.SPLIT * splitter.maxHp)), f.foes.get(1).hp);
        assertFalse(f.over());

        // vengeful: dying, it hits whoever killed it
        Unit w2 = hero("Warrior", 5), venger = foe("Ghoul");
        venger.affix = Unit.Affix.VENGEFUL;
        f = fight(new Loaded(1).d20(20, 1).d20(15), List.of(w2), List.of(venger));
        venger.hp = 1;
        next(f);
        f.act(Order.skill(STRIKE, venger));
        f.flip(-1);
        assertEquals(w2.maxHp - Math.max(1, Stats.round(K.VENGE * venger.power)), w2.hp);

        // regenerating: a tenth of its health back at its turn's start, if nothing hurt it since its last
        Unit t3 = hero("Tank", 1), regen = foe("Zombie");
        regen.affix = Unit.Affix.REGENERATING;
        f = fight(new Loaded(1).d20(20, 1), List.of(t3), List.of(regen));
        regen.hp = 10;
        next(f);
        f.act(Order.guard());
        next(f);
        assertEquals(10 + Stats.round(K.REGEN * regen.maxHp), regen.hp);
    }

    @Test
    void whatAHeroCarriesByLevel() {
        // the d20 tab, "Sidesteps a rest by level" and flips as half of Luck
        int[] levels = {1, 5, 10, 15};
        int[][] sides = {{0, 0, 1, 1}, {0, 1, 1, 2}, {0, 1, 1, 1}, {0, 1, 1, 1}};
        String[] names = {"Tank", "Warrior", "Mage", "Healer"};
        for (int i = 0; i < names.length; i++) {
            for (int j = 0; j < levels.length; j++) {
                Unit u = hero(names[i], levels[j]);
                assertEquals(sides[i][j], u.sides, names[i] + " at level " + levels[j]);
                assertEquals(u.attrs[Stats.LUCK] / 2, u.flips);
                assertEquals(K.POWER_USES, u.uses);
                assertNotNull(u.classPower);
                assertNotNull(u.reaction);
            }
        }
        int[] wolf = {1, 2, 3, 4};
        for (int j = 0; j < levels.length; j++) {
            Unit u = Unit.ally(K, D.ally("Wolf"), levels[j]);
            assertEquals(wolf[j], u.sides);
            assertEquals(0, u.flips, "allies have no flips");
            assertNull(u.classPower);
            assertTrue(u.pack, "the party's Wolf has the pack as its passive");
        }
        assertEquals(0, foe("Wolf").sides, "enemies have no sidestep");
    }
}
