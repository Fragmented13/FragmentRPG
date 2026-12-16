package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.sim.Parties;

import java.util.List;
import org.junit.jupiter.api.Test;

/** The balance keys of the review's second section (the model's check_d20, "the balance keys"), each neutral by default. */
class BalanceKeysTest {
    static final RulesData D = RulesData.defaults();

    static Rules rules(String... keys) {
        return ElementsTest.rules(keys);
    }

    static double scale(Rules k, String kind) {
        return Run.scale(k, Parties.heroes(D, kind), Parties.allies(D, kind));
    }

    @Test
    void seats() {
        assertEquals(List.of(4.0, 1.0), List.of(scale(rules(), "coop"), scale(rules(), "solo")), "SEATS=0: the heroes, as today");
        Rules k = rules("SEATS", "1");
        assertEquals(4.0, scale(k, "coop"), 1e-9);
        assertEquals(2.8, scale(k, "solo"), 1e-9);
        Stage st = new Stage(9, 1, 9, Stage.Kind.BOSS, 5);
        double base = Unit.enemy(rules(), D.enemy("Trork Chieftain"), st, k.BOSS, true, 1).power;
        double solo = Unit.enemy(k, D.enemy("Trork Chieftain"), st, k.BOSS, true, scale(k, "solo")).power;
        assertEquals(1 + 0.223 * 1.8, solo / base, 1e-3);
        assertEquals(3.2, scale(rules("SEATS", "1", "SEAT_W.Wolf", "0.9"), "solo"), 1e-9, "an ally of a kind the table names weighs that");
        Rules lone = rules("SEATS", "1", "SEAT_LONE.Mage/Bear+Owl+Wolf", "1.08");
        assertEquals(1.08, scale(lone, "solo"), 1e-9, "a hero alone with a company the table names takes its number");
        assertEquals(4.0, scale(lone, "coop"), 1e-9);
        assertEquals(1.0, scale(lone, "solo-nh"), 1e-9, "a company the table does not name weighs a plain 1 while the table is in use");
        assertEquals(2.8, scale(rules("SEATS", "1"), "solo-nh"), 1e-9, "with no table: the weights' sum");
        Rules low = rules("SEATS", "1", "SEAT_HP_LOW", "0.5");
        int whole = Unit.enemy(low, D.enemy("Trork Chieftain"), st, low.BOSS, true, 1).maxHp;
        assertEquals(0.7, Unit.enemy(low, D.enemy("Trork Chieftain"), st, low.BOSS, true, 0.4).maxHp / (double) whole, 0.011,
                "under a weight of 1 the enemies lose health by SEAT_HP_LOW");
        assertEquals(1 + 3 * low.COOP_HP, Unit.enemy(low, D.enemy("Trork Chieftain"), st, low.BOSS, true, 4).maxHp / (double) whole, 0.011);
    }

    @Test
    void theFirstBoss() {
        Stage one = new Stage(9, 1, 9, Stage.Kind.BOSS, 5), two = new Stage(18, 2, 9, Stage.Kind.BOSS, 10);
        Rules k = rules("BOSS1", "0.88"), plain = rules();
        double base = Unit.enemy(plain, D.enemy("Trork Chieftain"), one, plain.BOSS, true, 1).power;
        assertEquals(0.88, Unit.enemy(k, D.enemy("Trork Chieftain"), one, k.BOSS, true, 1).power / base, 2e-3);
        assertEquals(Unit.enemy(plain, D.enemy("Trork Chieftain"), two, plain.BOSS, true, 1).power,
                Unit.enemy(k, D.enemy("Trork Chieftain"), two, k.BOSS, true, 1).power, 1e-9, "the second act's is untouched");
    }

    @Test
    void theFront() {
        List<UnitDef> backs = List.of(D.hero("Mage"), D.hero("Healer"));
        List<Unit> off = Run.party(rules(), backs, List.of(), 5);
        Run.stand(rules(), off);
        assertEquals(List.of(UnitDef.Rank.BACK, UnitDef.Rank.BACK), List.of(off.get(0).rank, off.get(1).rank));
        Rules k = rules("FRONT_STAND", "1");
        List<Unit> on = Run.party(k, backs, List.of(), 5);
        Run.stand(k, on);
        int sturdy = on.get(1).maxHp > on.get(0).maxHp ? 1 : 0;
        assertEquals(UnitDef.Rank.FRONT, on.get(sturdy).rank);
        assertEquals(backs.get(sturdy).armour + 2, on.get(sturdy).armour);
    }

    @Test
    void aGuardsFreeSidestep() {
        Rules k = rules("GUARD_SIDE", "1");
        Unit w = Unit.hero(k, D.hero("Warrior"), 9);
        w.reset(k);
        w.sides = 0;
        assertFalse(Dice.guardSteps(k, w, w.maxHp), "not guarding");
        w.guard = true;
        assertTrue(Dice.guardSteps(k, w, w.maxHp), "a heavy blow on a guard grazes");
        assertFalse(Dice.guardSteps(k, w, 1), "a light one does not");
        w.guardSided = true;
        assertFalse(Dice.guardSteps(k, w, w.maxHp), "once a Guard");
        w.guardSided = false;
        assertFalse(Dice.guardSteps(rules(), w, w.maxHp), "off");
    }

    @Test
    void theWarriorsStrikeFlow() {
        Rules k = rules("STRIKE_FLOW_BY.Warrior", "1.5");
        assertEquals(1.5, k.STRIKE_FLOW_BY.get("Warrior", 1.0));
        assertEquals(1.0, k.STRIKE_FLOW_BY.get("Mage", 1.0));
        assertEquals(1.0, rules().STRIKE_FLOW_BY.get("Warrior", 1.0), "the copy is its own");
    }
}
