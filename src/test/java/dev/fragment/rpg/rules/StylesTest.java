package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The eight styles worked by hand on loaded dice (the d20 tab, "What a hero carries: styles", with Angel's four calls
 * of Dec 13): each style's rule in a fight, the deeds that open them, and the run's event that asks, with "Not now".
 */
class StylesTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final Skill STRIKE = D.strike();

    private static Unit hero(String name, int level, UnitDef.Style style) {
        Unit u = Unit.hero(K, D.hero(name), level);
        u.style = style;
        return u;
    }

    private static Unit foe(String name) {
        return Unit.enemy(K, D.enemy(name), Run.plan(K).get(0), K.NORMAL, false, 1);
    }

    private static Fight fight(Loaded dice, List<Unit> party, List<Unit> foes) {
        return new Fight(K, D, party, foes, dice, new Supplies(1), null);
    }

    private static void shows(Unit enemy, String move, Unit target) {
        enemy.intents.clear();
        enemy.intents.add(new Intent(D.skill(move), target));
    }

    /** Plays on to the next member who must decide, and leaves any roll as it lies. */
    private static Unit next(Fight f) {
        Unit u = f.advance();
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
        return u;
    }

    private static void lies(Fight f) {
        if (f.asks() == Fight.Ask.FLIP) f.flip(-1);
    }

    @Test
    void eachClassHasItsTwoStyles() {
        assertEquals(List.of(UnitDef.Style.FIRE, UnitDef.Style.ICE), D.hero("Mage").styles);
        assertEquals(List.of(UnitDef.Style.BERSERKER, UnitDef.Style.CRUSADER), D.hero("Warrior").styles);
        assertEquals(List.of(UnitDef.Style.DAWN, UnitDef.Style.SEER), D.hero("Healer").styles);
        assertEquals(List.of(UnitDef.Style.WARDEN, UnitDef.Style.JUGGERNAUT), D.hero("Tank").styles);
        assertTrue(D.ally("Wolf").styles.isEmpty(), "an ally has none");
    }

    @Test
    void eachHitOnTheJuggernautIsAnArmourForTheFightThreeAtMost() {
        Unit tank = hero("Tank", 9, UnitDef.Style.JUGGERNAUT), zombie = foe("Zombie");
        Skill bite = D.skill("Bite");
        // the Zombie first: its Bite shows a 19, a hit
        Fight f = fight(new Loaded(1).d20(1, 20).d20(19), List.of(tank), List.of(zombie));
        shows(zombie, "Bite", tank);
        int bare = Dice.rolled(K, zombie, tank, bite, false).need();
        assertSame(tank, next(f));
        assertEquals(1, tank.jugh);
        assertEquals(bare + K.JUG_ARMOUR, Dice.rolled(K, zombie, tank, bite, false).need(), "a blow needs one more now");
        assertEquals(1, tank.blows, "a hit counted toward the Juggernaut's deed, five in a fight");
        tank.jugh = K.JUG_MAX;
        assertEquals(bare + K.JUG_ARMOUR * K.JUG_MAX, Dice.rolled(K, zombie, tank, bite, false).need());
    }

    @Test
    void theBerserkerRollsTwoDiceAndWhoeverStrikesHimDoesOnlyWhileHeIsUnderHalf() {
        Unit warrior = hero("Warrior", 9, UnitDef.Style.BERSERKER), zombie = foe("Zombie");
        fight(new Loaded(1), List.of(warrior), List.of(zombie));
        Skill bite = D.skill("Bite");
        double whole = Dice.damage(K, warrior, zombie, STRIKE);
        assertEquals(1, Dice.rolled(K, warrior, zombie, STRIKE, false).mode(), "his own: the higher of two");
        assertEquals(0, Dice.rolled(K, zombie, warrior, bite, false).mode(), "at full health, one die at him (Angel, Dec 13)");
        warrior.hp = warrior.maxHp / 2 - 1;
        assertEquals(1, Dice.rolled(K, zombie, warrior, bite, false).mode(), "under half: two dice at him too");
        assertEquals(whole * K.BERSERK, Dice.damage(K, warrior, zombie, STRIKE), 1e-9, "and his blows do a quarter more");
    }

    @Test
    void aCreatureTheIceMageChilledKeepsTheLowerDieAndLosesItsActionOnALowOne() {
        Unit tank = hero("Tank", 9, null), mage = hero("Mage", 9, UnitDef.Style.ICE), zombie = foe("Zombie");
        // the Zombie first, chilled: its Bite keeps the lower of 3 and 17, draws no Chill d4, and is lost
        Loaded dice = new Loaded(1).d20(1, 1, 20).d20(3, 17).d4(4);
        Fight f = fight(dice, List.of(tank, mage), List.of(zombie));
        zombie.chill = 2;
        shows(zombie, "Bite", tank);
        Dice.Terms t = Dice.rolled(K, zombie, tank, D.skill("Bite"), false);
        assertEquals(-1, t.mode());
        assertEquals(0, t.small(), "no d4 off: the lower die in its place");
        next(f);
        assertEquals(tank.maxHp, tank.hp);
        assertEquals(1, f.result.frozen);
        assertEquals(1, dice.left(), "no Chill d4 was drawn");
    }

    @Test
    void theFireMagesAndTheIceMagesSetFacesBurnAndChill() {
        Skill frost = D.skill("Frost Bolt"), fireball = D.skill("Fireball");
        // a caster's Strike is a bolt, a spell: the Ice Mage's 14 chills, the Fire Mage's 13 burns, a 16 does neither
        int[][] cases = {{14, 1, 0}, {16, 0, 0}};
        for (int[] c : cases) {
            Unit tank = hero("Tank", 1, null), mage = hero("Mage", 1, UnitDef.Style.ICE), ghoul = foe("Ghoul");
            Fight f = fight(new Loaded(1).d20(1, 20, 1).d20(c[0]), List.of(tank, mage), List.of(ghoul));
            assertSame(mage, next(f));
            f.act(Order.skill(STRIKE, ghoul));
            lies(f);
            assertTrue(ghoul.hp > 0);
            assertEquals(c[1] * frost.turns, ghoul.chill, "an Ice Mage's " + c[0]);
            assertEquals(c[1], f.result.faceChills);
        }
        Unit tank = hero("Tank", 1, null), mage = hero("Mage", 1, UnitDef.Style.FIRE), ghoul = foe("Ghoul");
        Fight f = fight(new Loaded(1).d20(1, 20, 1).d20(13), List.of(tank, mage), List.of(ghoul));
        next(f);
        f.act(Order.skill(STRIKE, ghoul));
        lies(f);
        assertEquals(fireball.turns, ghoul.burnT, "a Fire Mage's 13 burns as a Fireball does");
        assertEquals(K.BURN_MULT * mage.magic * mage.out, ghoul.burnD, 1e-9);
        assertEquals(1, f.result.faceBurns);
    }

    @Test
    void aBurningCreatureTheFireMageKillsPassesItsBurnOn() {
        Unit tank = hero("Tank", 9, null), mage = hero("Mage", 9, UnitDef.Style.FIRE), first = foe("Ghoul"), second = foe("Ghoul");
        Fight f = fight(new Loaded(1).d20(1, 20, 1, 1).d20(10), List.of(tank, mage), List.of(first, second));
        first.burnT = 2;
        first.burnD = 7.0;
        first.hp = 1;
        assertSame(mage, next(f));
        f.act(Order.skill(STRIKE, first));
        lies(f);
        assertEquals(0, first.hp);
        assertEquals(2, second.burnT);
        assertEquals(7.0, second.burnD, 1e-9);
        assertEquals(1, f.result.spreads);
        assertTrue(f.result.deeds.isEmpty(), "a Strike is no fire spell: no Fire Mage's deed, which she has anyway");
    }

    @Test
    void theCrusaderSmitesOnceAFightAndCoversWhoeverStandsBesideHim() {
        Unit tank = hero("Tank", 1, null), warrior = hero("Warrior", 1, UnitDef.Style.CRUSADER);
        Unit boss = Unit.enemy(K, D.enemy("Trork Chieftain"), Run.plan(K).get(8), K.BOSS, true, 1);
        Skill chop = D.skill("Bite");
        // the Warrior first; his Strike at the boss shows the face under his crits: a hit, and a big one is smitten
        int die = Math.min(19, Dice.critFrom(K, warrior) - 1);
        Fight f = fight(new Loaded(1).d20(1, 20, 1).d20(die), List.of(tank, warrior), List.of(boss));
        assertEquals(tank.armour + K.CRUSADE_COVER - K.BONUS, Dice.rolled(K, boss, tank, chop, false).need(), "beside him: +2 Armour");
        assertEquals(warrior.armour - K.BONUS, Dice.rolled(K, boss, warrior, chop, false).need(), "not himself");
        assertTrue(die >= Dice.rolled(K, warrior, boss, STRIKE, false).need(), "the test's die must be a plain hit");
        assertSame(warrior, next(f));
        f.act(Order.skill(STRIKE, boss));
        lies(f);
        int hit = Stats.round(Dice.damage(K, warrior, boss, STRIKE));
        assertEquals(boss.maxHp - Stats.round(hit * (1.0 + K.SMITE)), boss.hp);
        assertTrue(warrior.smote);
        assertEquals(1, f.result.smites);
    }

    @Test
    void theSeerPlacesALowKeptDieOnTheWorstShownBlowAndAHighOneIsHerOwnRoll() {
        Unit tank = hero("Tank", 9, null), healer = hero("Healer", 9, UnitDef.Style.SEER), zombie = foe("Zombie");
        Supplies sup = new Supplies(1);
        sup.kept(1).addAll(List.of(18, 3));          // the Healer's seat
        // the Healer first, then the Zombie; it shows a Bite at the Tank
        Fight f = new Fight(K, D, List.of(tank, healer), List.of(zombie), new Loaded(1).d20(1, 20, 15), sup, null);
        shows(zombie, "Bite", tank);
        assertSame(healer, next(f));
        assertEquals(3, zombie.fate, "the 3 lies on the Zombie's Bite");
        assertEquals(List.of(18), sup.kept(1));
        f.act(Order.skill(STRIKE, zombie));
        if (f.asks() == Fight.Ask.FLIP) assertArrayEquals(new int[]{18}, f.roll().dice, "her 18 is her roll: nothing is drawn");
        lies(f);
        assertTrue(sup.kept(1).isEmpty());
        assertSame(tank, next(f));                  // the Zombie's Bite was the 3: a miss
        assertEquals(tank.maxHp, tank.hp);
        assertEquals(0, zombie.fate);
        assertEquals(2, f.result.fates);
        assertEquals(1, f.result.placed);
    }

    @Test
    void aMendOwesTheDawnPriestTwoDiceOnHerNextSmite() {
        Unit tank = hero("Tank", 9, null), healer = hero("Healer", 9, UnitDef.Style.DAWN), zombie = foe("Zombie");
        Skill smite = D.skill("Smite"), mend = D.skill("Mend");
        Fight f = fight(new Loaded(1).d20(1, 20, 1), List.of(tank, healer), List.of(zombie));
        healer.mana = healer.maxMana;
        assertEquals(0, Dice.rolled(K, healer, zombie, smite, false).mode());
        assertSame(healer, next(f));
        tank.hp = tank.maxHp / 2;
        f.act(Order.skill(mend, tank));
        assertTrue(healer.dawn);
        assertEquals(1, Dice.rolled(K, healer, zombie, smite, false).mode(), "her next Smite: the higher of two");
        assertEquals(0, Dice.rolled(K, healer, zombie, STRIKE, false).mode(), "a Smite only");
    }

    @Test
    void theWardensStepInCoversEitherRank() {
        Unit tank = hero("Tank", 9, null), mage = hero("Mage", 9, null), zombie = foe("Zombie");
        fight(new Loaded(1), List.of(tank, mage), List.of(zombie));
        assertNull(Dice.stepsIn(K, zombie, mage), "the Mage stands in the back rank");
        tank.style = UnitDef.Style.WARDEN;
        assertSame(tank, Dice.stepsIn(K, zombie, mage));
    }

    // ---- the run's event

    private static final Player GUARDS = new Player() {
        @Override
        public Quick quick(Fight fight, Unit member) {
            return Quick.NONE;
        }

        @Override
        public Order order(Fight fight, Unit member) {
            return Order.guard();
        }

        @Override
        public int flip(Fight fight, Roll roll) {
            return -1;
        }

        @Override
        public boolean onrush(Fight fight, Unit member) {
            return false;
        }
    };

    private static Run run(long seed) {
        return new Run(K, D, List.of(D.hero("Tank"), D.hero("Warrior"), D.hero("Mage"), D.hero("Healer")), List.of(), new Rng(seed), 2);
    }

    /** Wins the stage in hand, its enemies down from the start; these deeds as if they were done in it. */
    private static void win(Run run, UnitDef.Style... deeds) {
        Run.Door[] doors = run.doors();
        while (run.learning() != null) run.leave(run.learning().learned());
        Fight f = run.enter(doors == null ? Run.Door.PLAIN : doors[0], null);
        for (Unit e : f.foes) {
            e.affix = null;
            e.hp = 0;
        }
        f.play(GUARDS);
        for (UnitDef.Style d : deeds) f.result.deeds.add(d);
        run.done(f);
    }

    private static void walkOn(Run run, Run.Rest rest) {
        run.rest(run.feast() ? Run.Rest.CAMP : rest);
        while (run.learning() != null) run.leave(run.learning().learned());
        run.walk();
    }

    @Test
    void aDeedFromActTwoAsksAndNotNowWaitsForTheNextDeed() {
        Run run = run(5);
        win(run, UnitDef.Style.CRUSADER);                       // stage 1: too early, nothing is offered
        assertNull(run.offer());
        walkOn(run, Run.Rest.ON);
        while (run.stage().stage < K.STYLE_FROM) {
            win(run);
            walkOn(run, Run.Rest.ON);
        }
        win(run, UnitDef.Style.CRUSADER, UnitDef.Style.BERSERKER, UnitDef.Style.FIRE);
        Run.Offer warrior = run.offer();
        assertEquals("Warrior", warrior.member().name);
        assertEquals(List.of(UnitDef.Style.BERSERKER, UnitDef.Style.CRUSADER), warrior.styles(), "both deeds: both offered, in the class's order");
        assertThrows(IllegalStateException.class, () -> run.rest(Run.Rest.ON), "the event asks before the rest");
        assertThrows(IllegalArgumentException.class, () -> run.become(UnitDef.Style.FIRE));
        run.become(null);                                       // not now
        Run.Offer mage = run.offer();
        assertEquals("Mage", mage.member().name);
        run.become(UnitDef.Style.FIRE);
        assertNull(run.offer());
        assertNull(warrior.member().style);
        assertEquals(UnitDef.Style.FIRE, mage.member().style);
        walkOn(run, Run.Rest.ON);
        win(run, UnitDef.Style.FIRE, UnitDef.Style.CRUSADER);   // the Mage has hers: only the Warrior is asked again
        assertEquals(List.of(UnitDef.Style.CRUSADER), run.offer().styles());
        assertSame(run.party.get(1), run.offer().member());
        run.become(UnitDef.Style.CRUSADER);
        assertNull(run.offer());
        assertEquals(1, run.tally.styles[UnitDef.Style.CRUSADER.ordinal()]);
    }

    @Test
    void theSeersDeedIsAThirdCampFromActTwoAndSheRollsHerTwoDiceAtOnce() {
        Run run = run(7);
        while (run.stage().stage < K.STYLE_FROM) {
            win(run);
            walkOn(run, Run.Rest.ON);
        }
        run.supplies.food = K.FOOD_MAX;
        for (int camp = 1; camp <= 3; camp++) {
            win(run);
            assertEquals(camp - 1, run.campsForStyles());
            run.rest(Run.Rest.CAMP);
            while (run.learning() != null) run.leave(run.learning().learned());
            if (camp < 3) {
                assertNull(run.offer());
                run.walk();
            }
        }
        Run.Offer o = run.offer();
        assertEquals("Healer", o.member().name);
        assertEquals(List.of(UnitDef.Style.SEER), o.styles());
        assertThrows(IllegalStateException.class, run::walk, "the event asks before the party walks on");
        assertTrue(run.supplies.kept(run.party.indexOf(o.member())).isEmpty());
        run.become(UnitDef.Style.SEER);
        assertEquals(2, run.supplies.kept(run.party.indexOf(o.member())).size(), "a Seer made at a camp rolls her two dice at once");
        run.walk();
    }

    @Test
    void aStyleTakenAfterTheCheckpointIsLostWithTheFightAndAStartingStyleIsKept() {
        Run run = run(9);
        Unit tank = run.party.get(0);
        run.startIn(tank, UnitDef.Style.WARDEN);
        assertThrows(IllegalArgumentException.class, () -> run.startIn(run.party.get(1), UnitDef.Style.SEER));
        while (run.stage().stage < K.STYLE_FROM) {
            win(run, UnitDef.Style.JUGGERNAUT);                 // the Tank has his: never asked
            walkOn(run, Run.Rest.ON);
        }
        win(run, UnitDef.Style.CRUSADER, UnitDef.Style.JUGGERNAUT);
        assertSame(run.party.get(1), run.offer().member());
        run.become(UnitDef.Style.CRUSADER);
        assertNull(run.offer());
        walkOn(run, Run.Rest.ON);
        Fight f = run.enter(run.doors() == null ? Run.Door.PLAIN : run.doors()[0], null);
        for (Unit p : f.party) p.hp = 0;
        f.play(GUARDS);
        run.done(f);                                            // lost: back to the checkpoint, stage 9's
        assertNull(run.party.get(1).style, "taken after the checkpoint: gone with the fight");
        assertEquals(UnitDef.Style.WARDEN, run.party.get(0).style);
    }
}
