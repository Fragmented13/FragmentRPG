package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

/** The run's own rules ("The run" in the rules tab), with fights decided by hand so nothing here depends on luck. */
class RunTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static final Player GUARDS = new Player() {
        @Override
        public boolean sip(Fight fight, Unit member) {
            return false;
        }

        @Override
        public Order order(Fight fight, Unit member) {
            return Order.guard();
        }
    };

    private static Run run(long seed) {
        return new Run(K, D, List.of(D.hero("Tank"), D.hero("Warrior"), D.hero("Mage"), D.hero("Healer")), List.of(), new Rng(seed), 2);
    }

    /** Wins the current stage: the enemies are already down when the first order is given. */
    private static Fight win(Run run) {
        Fight f = run.next(null);
        for (Unit e : f.foes) e.hp = 0;
        f.play(GUARDS);
        assertTrue(f.result.win);
        return f;
    }

    private static Fight lose(Run run) {
        Fight f = run.next(null);
        for (Unit p : f.party) p.hp = 0;
        f.play(GUARDS);
        assertFalse(f.result.win);
        return f;
    }

    @Test
    void aRunStartsWithNoGearAndNoPotions() {
        Run run = run(1);
        assertEquals(0, run.supplies.potions);
        assertEquals(1, run.stage().stage);
        for (Unit p : run.party) {
            assertEquals(1, p.level);
            assertEquals(0, Unit.gear(K, p.level));
            assertEquals(p.maxHp, p.hp);
        }
    }

    @Test
    void anEventFollowsStageOneAndACampStageTwo() {
        Run run = run(1);
        Fight f = win(run);
        Unit tank = run.party.get(0), mage = run.party.get(2);
        tank.hp = 0;                        // anyone down gets up at 25% health
        mage.hp = 5;
        run.done(f, null);
        assertEquals(2, run.stage().stage);
        assertTrue(run.lastStop() != Run.Stop.CAMP);
        int up = Stats.round(0.25 * tank.maxHp);
        if (run.lastStop() == Run.Stop.EVENT_SPRING) {      // one event in five is a spring that heals 30%
            assertEquals(up + Stats.round(0.3 * tank.maxHp), tank.hp);
            assertEquals(5 + Stats.round(0.3 * mage.maxHp), mage.hp);
            assertEquals(0, run.supplies.potions);
        } else {
            assertEquals(up, tank.hp);
            assertEquals(5, mage.hp);
            assertEquals(run.lastStop() == Run.Stop.EVENT_CACHE ? 1 : 0, run.supplies.potions);      // one in five holds a potion
        }

        f = win(run);
        tank.hp = 0;
        run.done(f, null);                  // a camp: up at 25%, then the rest heals everyone in full; the trader sells up to 3
        assertEquals(Run.Stop.CAMP, run.lastStop());
        for (Unit p : run.party) assertEquals(p.maxHp, p.hp);
        assertTrue(run.supplies.potions >= 3 && run.supplies.potions <= 4);
        assertEquals(3, run.supplies.bought);
    }

    @Test
    void theEventsOutcomesComeAboutAsOftenAsTheTabSays() {
        int spring = 0, cache = 0, n = 4000;
        Run run = run(9);
        for (int i = 0; i < n; i++) {
            Run r = new Run(K, D, run.heroes, run.allies, run.rng, 2);     // one stream of draws for all of them
            Fight f = win(r);
            r.done(f, null);
            if (r.lastStop() == Run.Stop.EVENT_SPRING) spring++;
            if (r.lastStop() == Run.Stop.EVENT_CACHE) cache++;
        }
        assertEquals(0.2, spring / (double) n, 0.03);
        assertEquals(0.2, cache / (double) n, 0.03);
    }

    @Test
    void thePartyHoldsFivePotionsAtMost() {
        Run run = run(2);
        for (int i = 0; i < 6; i++) run.done(win(run), null);
        assertEquals(5, run.supplies.potions);
        assertTrue(run.supplies.bought >= 4 && run.supplies.bought <= 5, "bought " + run.supplies.bought);
    }

    @Test
    void thePartyLevelsUpAndKeepsItsShareOfHealth() {
        Run run = run(3);
        run.done(win(run), null);
        run.done(win(run), null);           // the camp after stage 2 heals in full; stage 3 is level 2
        Unit tank = run.party.get(0);
        tank.hp = tank.maxHp / 2;
        tank.sigc = 60;
        double before = run.minutes();
        Fight f = run.next(null);
        Unit grown = run.party.get(0);
        assertEquals(2, grown.level);
        assertEquals(Math.max(1, Stats.round((double) (grown.maxHp * (tank.maxHp / 2)) / tank.maxHp)), grown.hp);
        assertEquals(60, grown.sigc);
        assertEquals(before + 0.33, run.minutes(), 1e-9);   // 20 seconds a level-up
        assertThrows(IllegalStateException.class, () -> run.next(null), "one fight at a time");
        for (Unit e : f.foes) e.hp = 0;
        f.play(GUARDS);
        run.done(f, null);
    }

    @Test
    void aLossGoesBackToTheCheckpointAndTheSecondEndsTheRun() {
        Run run = run(4);
        for (int i = 0; i < 4; i++) run.done(win(run), null);       // stages 1 to 4
        Fight mini = win(run);                                       // stage 5, the mini-boss
        run.party.get(1).hp = 7;
        run.party.get(2).sigc = 80;
        run.done(mini, null);                                        // a camp, then the checkpoint
        assertEquals(6, run.stage().stage);
        int potions = run.supplies.potions;
        for (Unit p : run.party) assertEquals(p.maxHp, p.hp);

        run.done(win(run), null);                                    // stage 6, then lose stage 7
        run.supplies.potions = 0;
        run.done(lose(run), null);
        assertEquals(1, run.fails());
        assertFalse(run.over());
        assertEquals(6, run.stage().stage, "back to the stage after the mini-boss");
        assertEquals(potions, run.supplies.potions, "with the potions it had there");
        assertEquals(run.stage().level, run.party.get(0).level);
        for (Unit p : run.party) assertEquals(p.maxHp, p.hp, "and the health it had there");
        assertEquals(80, run.party.get(2).sigc, "and the Signature charge");

        run.done(lose(run), null);
        assertTrue(run.over());
        assertFalse(run.won());
        assertEquals(5, run.cleared());
        assertEquals(List.of(7, 6), run.lostAt());
        assertNull(run.stage());
        assertThrows(IllegalStateException.class, () -> run.next(null));
    }

    @Test
    void aLossBeforeAnyCheckpointStartsTheRunAgain() {
        Run run = run(5);
        run.done(win(run), null);
        run.done(win(run), null);
        run.done(lose(run), null);
        assertEquals(1, run.stage().stage);
        assertEquals(0, run.supplies.potions);
        assertEquals(1, run.party.get(0).level);
    }

    @Test
    void theLastBossEndsTheRun() {
        Run run = run(6);
        for (int i = 0; i < 27; i++) {
            assertEquals(i + 1, run.stage().stage);
            Fight f = win(run);
            run.done(f, null);
            if (run.stages.get(i).kind == Stage.Kind.BOSS) for (Unit p : run.party) assertEquals(p.maxHp, p.hp);
        }
        assertTrue(run.over());
        assertTrue(run.won());
        assertEquals(27, run.cleared());
        assertEquals(15, run.party.get(0).level);
    }

    @Test
    void aPotionBetweenFightsGivesFortyPercent() {
        Run run = run(7);
        Unit mage = run.party.get(2);
        assertFalse(run.drink(mage), "none to drink");
        run.supplies.potions = 2;
        mage.hp = 1;
        assertTrue(run.drink(mage));
        assertEquals(1 + Stats.round(0.4 * mage.maxHp), mage.hp);
        assertEquals(1, run.supplies.potions);
    }
}
