package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/** The run's own rules (doors, food, rests, the Dungeon's dice, the checkpoint), with fights decided by hand. */
class RunTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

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

    /** Through the first door offered, or the plain way in. */
    private static Fight enter(Run run) {
        Run.Door[] doors = run.doors();
        return run.enter(doors == null ? Run.Door.PLAIN : doors[0], null);
    }

    /** Every enemy is down, and leaves nothing as it falls. */
    private static void fell(Fight f) {
        for (Unit e : f.foes) {
            e.affix = null;
            e.hp = 0;
        }
    }

    /** Wins the current stage: the enemies are already down when the first order is given. */
    private static void win(Run run) {
        Fight f = enter(run);
        fell(f);
        f.play(GUARDS);
        assertTrue(f.result.win);
        run.done(f);
    }

    private static void lose(Run run) {
        Fight f = enter(run);
        for (Unit p : f.party) p.hp = 0;
        f.play(GUARDS);
        assertFalse(f.result.win);
        run.done(f);
    }

    private static void walkOn(Run run, Run.Rest rest) {
        run.rest(rest);
        run.walk();
    }

    private static List<String> names(Unit u) {
        List<String> out = new java.util.ArrayList<>();
        for (Skill s : u.kit) out.add(s.name);
        return out;
    }

    /** Every hero with a skill past the bar lets the new one go. */
    private static void keepBars(Run run) {
        while (run.learning() != null) run.leave(run.learning().learned());
    }

    /** Wins stages, the party going on (or feasting), until the stage with this number is the next. */
    private static void reach(Run run, int stage) {
        while (run.stage().stage < stage) {
            run.doors();
            keepBars(run);
            win(run);
            run.rest(run.feast() ? Run.Rest.CAMP : Run.Rest.ON);
            keepBars(run);
            run.walk();
        }
    }

    /**
     * A hero carries four skills beside its Strike (Angel, Dec 12): the level that brings a fifth asks which to let go,
     * the new one too, and the new one takes the key of the one let go. Nobody goes in until every hero has answered.
     */
    @Test
    void aFifthSkillAsksWhichToLetGo() {
        Run run = run(3);
        reach(run, 16);
        assertEquals(8, run.level());
        assertNull(run.learning());
        Run.Door[] doors = run.doors();             // stage 16 is level 9: Hold the Line, Sunder, Sanctuary
        assertEquals(9, run.level());
        Run.Learn tank = run.learning();
        assertEquals("Tank", tank.member().name);
        assertEquals("Hold the Line", tank.learned().name);
        assertEquals(List.of("Shield Bash", "Taunt", "Bulwark", "Slam", "Hold the Line"), tank.options().stream().map(s -> s.name).toList());
        assertThrows(IllegalStateException.class, () -> run.enter(doors == null ? Run.Door.PLAIN : doors[0], null));
        assertThrows(IllegalArgumentException.class, () -> run.leave(D.skill("Strike")));
        run.leave(D.skill("Taunt"));
        assertEquals(List.of("Strike", "Shield Bash", "Hold the Line", "Bulwark", "Slam"), names(run.party.get(0)));
        assertEquals("Warrior", run.learning().member().name);
        run.leave(D.skill("Sunder"));               // the new one let go: the bar stays as it was
        assertEquals(List.of("Strike", "Heavy Blow", "Cleave", "Shatter", "Rally"), names(run.party.get(1)));
        assertEquals("Healer", run.learning().member().name);
        run.leave(D.skill("Mend"));
        assertEquals(List.of("Strike", "Sanctuary", "Smite", "Circle", "Ward"), names(run.party.get(3)));
        assertNull(run.learning());
        assertEquals(List.of("Strike", "Frost Bolt", "Explosion", "Lava Wave", "Earth Armor"), names(run.party.get(2)), "the Mage has room yet");
        win(run);
        walkOn(run, Run.Rest.ON);
        assertEquals(List.of("Strike", "Shield Bash", "Hold the Line", "Bulwark", "Slam"), names(run.party.get(0)), "the pick holds");
        // a loss goes back to the checkpoint after stage 14, at level 8: the picks are taken back, and asked again
        lose(run);
        assertEquals(15, run.stage().stage);
        assertEquals(8, run.level());
        assertEquals(List.of("Strike", "Shield Bash", "Taunt", "Bulwark", "Slam"), names(run.party.get(0)));
        win(run);
        walkOn(run, Run.Rest.ON);
        run.doors();
        assertEquals("Tank", run.learning().member().name);
    }

    /** A level a camp brings asks there, and the party does not walk on until the hero has answered. */
    @Test
    void aCampsLevelAsksBeforeThePartyWalksOn() {
        Run run = run(5);
        reach(run, 18);
        win(run);                                   // act 2's boss: its feast is level 11's camp
        assertTrue(run.feast());
        run.rest(Run.Rest.CAMP);
        assertEquals(11, run.level());
        Run.Learn mage = run.learning();
        assertEquals("Mage", mage.member().name);
        assertEquals("Black Hole", mage.learned().name);
        assertThrows(IllegalStateException.class, run::walk);
        run.leave(D.skill("Explosion"));
        assertEquals(List.of("Strike", "Frost Bolt", "Black Hole", "Lava Wave", "Earth Armor"), names(run.party.get(2)));
        run.walk();
    }

    /** A hero met at a level outside a run carries what its class lets go by (classes.json letsGo; rules_d20.LETS_GO). */
    @Test
    void aHeroMetOutsideARunCarriesItsClassesPick() {
        assertEquals(List.of("Strike", "Heavy Blow", "Cleave", "Shatter", "Sunder"), names(Unit.hero(K, D.hero("Warrior"), 9)));
        assertEquals(List.of("Strike", "Frost Bolt", "Explosion", "Lava Wave", "Earth Armor"), names(Unit.hero(K, D.hero("Mage"), 10)));
        assertEquals(List.of("Strike", "Frost Bolt", "Black Hole", "Lava Wave", "Earth Armor"), names(Unit.hero(K, D.hero("Mage"), 15)));
        for (UnitDef d : D.heroes()) {
            for (int level = 1; level <= 15; level++) {
                Unit u = Unit.hero(K, d, level);
                assertEquals(u.kit.size() <= 1 + K.CARRY, true, d.name + " at " + level + " carries " + names(u));
                assertEquals("Strike", u.kit.get(0).name);
            }
        }
    }

    @Test
    void aRunStartsWithTwoFoodNoPotionsAndNoDice() {
        Run run = run(1);
        assertEquals(27, run.stages.size());
        assertEquals(K.FOOD_START, run.supplies.food);
        assertEquals(0, run.supplies.potions);
        assertEquals(0, run.dice());
        assertEquals(1, run.stage().stage);
        for (Unit p : run.party) {
            assertEquals(1, p.level);
            assertEquals(p.maxHp, p.hp);
        }
    }

    @Test
    void aNormalStageHasTwoDoorsAndABigOneHasNone() {
        Run run = run(1);
        Run.Door[] doors = run.doors();
        assertNotNull(doors);
        assertEquals(2, doors.length);
        assertEquals(doors[0], run.doors()[0], "the doors are drawn once");
        boolean other = false;
        for (Run.Door d : Run.Door.values()) {
            if (d != doors[0] && d != doors[1]) {
                other = true;
                assertThrows(IllegalArgumentException.class, () -> run.enter(d, null));
            }
        }
        assertTrue(other);
        for (int i = 0; i < 4; i++) {
            win(run);
            walkOn(run, Run.Rest.ON);
        }
        assertEquals(Stage.Kind.MINI, run.stage().kind);
        assertNull(run.doors());
    }

    @Test
    void aCampCostsAFoodAndGivesEverythingBack() {
        Run run = run(2);
        win(run);
        assertTrue(run.resting());
        Unit tank = run.party.get(0), warrior = run.party.get(1);
        tank.hp = 0;
        warrior.hp = 5;
        warrior.flips = 0;
        warrior.uses = 0;
        int food = run.supplies.food;
        assertTrue(run.may(Run.Rest.CAMP));
        run.rest(Run.Rest.CAMP);
        assertEquals(food - 1, run.supplies.food);
        assertEquals(K.DICE_PER_CAMP, run.dice(), "the Dungeon gains a die");
        assertEquals(Math.min(K.POTIONS_MAX, K.POTION_BUY), run.supplies.potions, "the trader");
        for (Unit p : run.party) {
            assertEquals(p.maxHp, p.hp, "the fallen stand, and everyone is whole");
            assertEquals(p.flipsMax, p.flips);
            assertEquals(p.usesMax, p.uses);
        }
        run.walk();
        assertEquals(2, run.stage().stage);
    }

    @Test
    void oneBreatherBetweenTwoCampsAndGoingOnMendsNothing() {
        Run run = run(3);
        win(run);
        Unit tank = run.party.get(0), mage = run.party.get(2);
        tank.hp = 0;
        mage.hp = 5;
        run.rest(Run.Rest.ON);
        assertEquals(0, tank.hp, "the fallen stay down");
        assertEquals(5, mage.hp);
        run.walk();
        win(run);
        tank = run.party.get(0);
        mage = run.party.get(2);
        int hurt = mage.hp;
        assertTrue(run.may(Run.Rest.BREATHER));
        run.rest(Run.Rest.BREATHER);
        assertEquals(Math.min(tank.maxHp, Stats.round(K.GETUP * tank.maxHp) + Stats.round(K.BREATHER_HEAL * tank.maxHp)), tank.hp, "the fallen get up");
        assertEquals(Math.min(mage.maxHp, hurt + Stats.round(K.BREATHER_HEAL * mage.maxHp)), mage.hp);
        assertEquals(K.FOOD_START, run.supplies.food, "a breather costs nothing");
        run.walk();
        win(run);
        assertFalse(run.may(Run.Rest.BREATHER), "one between two camps");
        assertThrows(IllegalArgumentException.class, () -> run.rest(Run.Rest.BREATHER));
        walkOn(run, Run.Rest.CAMP);
        win(run);
        assertTrue(run.may(Run.Rest.BREATHER));
    }

    @Test
    void withoutFoodThereIsNoCamp() {
        Run run = run(4);
        win(run);
        run.supplies.food = 0;
        assertFalse(run.may(Run.Rest.CAMP));
        assertTrue(run.may(Run.Rest.ON));
    }

    @Test
    void anActsBossLeavesAFeastAndTheDungeonSpendsAllItsDiceThere() {
        Run run = run(5);
        for (int s = 1; s <= 8; s++) {
            int had = run.supplies.food;
            boolean elite = run.doors() != null && run.doors()[0] == Run.Door.ELITE;
            win(run);
            if (s == 5) assertEquals(Math.min(K.FOOD_MAX, had + K.FOOD_BIG), run.supplies.food, "a mini-boss leaves a food");
            else if (!elite) assertEquals(had, run.supplies.food, "a normal fight leaves none");
            walkOn(run, run.may(Run.Rest.CAMP) && s % 2 == 0 ? Run.Rest.CAMP : Run.Rest.ON);
        }
        assertEquals(Stage.Kind.BOSS, run.stage().kind);
        int dice = run.dice();
        assertTrue(dice > 0 || run.tally.diceSpent > 0, "camps gave the Dungeon dice");
        Fight f = enter(run);
        assertEquals(dice, run.spent(), "all it has left");
        assertEquals(0, run.dice());
        fell(f);
        f.play(GUARDS);
        run.done(f);
        assertTrue(run.feast());
        assertFalse(run.may(Run.Rest.ON));
        int food = run.supplies.food;
        run.rest(Run.Rest.CAMP);
        assertEquals(food, run.supplies.food, "a feast costs no food");
        assertEquals(0, run.dice());
        run.walk();
        assertEquals(10, run.stage().stage);
        assertEquals(6, run.party.get(0).level, "the camp is where the next stage's level comes");
    }

    @Test
    void aLossGoesBackToTheCheckpointAndTheSecondEndsTheRun() {
        Run run = run(6);
        for (int s = 1; s <= 5; s++) {
            win(run);
            walkOn(run, Run.Rest.ON);
        }
        assertEquals(6, run.stage().stage);
        int potions = run.supplies.potions, food = run.supplies.food;
        win(run);
        walkOn(run, Run.Rest.ON);
        lose(run);
        assertEquals(1, run.fails());
        assertFalse(run.over());
        assertEquals(6, run.stage().stage, "back to after the mini-boss");
        assertEquals(potions, run.supplies.potions);
        assertEquals(food, run.supplies.food);
        lose(run);
        assertTrue(run.over());
        assertFalse(run.won());
        assertEquals(List.of(7, 6), run.lostAt());
        assertEquals(5, run.cleared());
    }

    @Test
    void anElitesDoorPutsAnAffixOnAnEnemyAndLeavesAFood() {
        for (long seed = 1; seed < 200; seed++) {
            Run run = run(seed);
            Run.Door[] doors = run.doors();
            if (doors[0] != Run.Door.ELITE && doors[1] != Run.Door.ELITE) continue;
            Fight f = run.enter(Run.Door.ELITE, null);
            int marked = 0;
            for (Unit e : f.foes) if (e.affix != null) marked++;
            assertTrue(marked >= 1);
            fell(f);
            f.play(GUARDS);
            run.done(f);
            assertEquals(Math.min(K.FOOD_MAX, K.FOOD_START + K.FOOD_ELITE), run.supplies.food);
            return;
        }
        throw new AssertionError("no seed under 200 offers an elite's door at stage 1");
    }

    @Test
    void aShrineMendsATreasureHoldsAPotionAndATrapHurtsOneSide() {
        boolean shrine = false, treasure = false, trap = false;
        for (long seed = 1; seed < 400 && !(shrine && treasure && trap); seed++) {
            Run run = run(seed);
            Run.Door[] doors = run.doors();
            for (Run.Door d : doors) {
                if (d == Run.Door.SHRINE && !shrine) {
                    shrine = true;
                    Unit tank = run.party.get(0);
                    tank.hp = 10;
                    run.enter(d, null);
                    assertEquals(10 + Stats.round(K.SHRINE_HEAL * tank.maxHp), tank.hp);
                    break;
                }
                if (d == Run.Door.TREASURE && !treasure) {
                    treasure = true;
                    Fight f = run.enter(d, null);
                    fell(f);
                    f.play(GUARDS);
                    run.done(f);
                    assertEquals(1, run.supplies.potions);
                    break;
                }
                if (d == Run.Door.TRAP && !trap) {
                    trap = true;
                    Fight f = run.enter(d, null);
                    int partyHurt = 0, foesHurt = 0;
                    for (Unit p : f.party) if (p.hp < p.maxHp) partyHurt++;
                    for (Unit e : f.foes) if (e.hp < e.maxHp) foesHurt++;
                    assertTrue((partyHurt == f.party.size() && foesHurt == 0) || (foesHurt == f.foes.size() && partyHurt == 0), "one side, all of it");
                    break;
                }
            }
        }
        assertTrue(shrine && treasure && trap);
    }

    /** A fight can be won with nobody standing (the last enemy burns down after the last member fell): nobody drinks then. */
    @Test
    void nobodyStandingDrinksNothing() {
        Run run = run(1);
        for (Unit p : run.party) p.hp = 0;
        int potions = run.supplies.potions;
        new dev.fragment.rpg.rules.sim.SimPlayer(K, D).drinks(run);
        assertEquals(potions, run.supplies.potions);
    }
}
