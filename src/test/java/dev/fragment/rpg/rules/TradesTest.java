package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.sim.Parties;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Subclass prices (the model's TRADE, Rules.TRADES): a hero that starts a run in a style pays its price under TRADES=1,
 * and is the style alone under TRADES=0. The whole runs are held to the model by TablesTest (run_log_trades.txt).
 */
class TradesTest {
    private static final RulesData D = RulesData.defaults();

    private static Rules rules(int trades) {
        Rules k = Rules.defaults().copy();
        k.set("TRADES", trades);
        return k;
    }

    private static Run coop(Rules k) {
        return new Run(k, D, Parties.heroes(D, "coop"), Parties.allies(D, "coop"), new Rng(1), 2);
    }

    private static Unit hero(Run run, String name) {
        for (Unit u : run.party) if (u.name.equals(name)) return u;
        throw new IllegalArgumentException(name);
    }

    @Test
    void eachPriceAsTheModelHasIt() {
        Run run = coop(rules(1));
        Unit tank = hero(run, "Tank"), warrior = hero(run, "Warrior"), mage = hero(run, "Mage"), healer = hero(run, "Healer");
        int armour = warrior.armour;
        run.startIn(tank, UnitDef.Style.JUGGERNAUT);
        run.startIn(warrior, UnitDef.Style.BERSERKER);
        run.startIn(mage, UnitDef.Style.ICE);
        run.startIn(healer, UnitDef.Style.SEER);
        tank = hero(run, "Tank");
        warrior = hero(run, "Warrior");
        mage = hero(run, "Mage");
        healer = hero(run, "Healer");
        assertNull(tank.classPower, "the Juggernaut gives up Grit");
        assertEquals(0, tank.uses);
        assertEquals(armour - 2, warrior.armour, "the Berserker, 2 Armour");
        assertTrue(mage.kit.contains(D.skill("Frost Bolt")), "the Ice Mage learns Frost Bolt at level 1");
        assertFalse(mage.def.kitAt(20).contains(D.skill("Fireball")), "and never Fireball");
        assertEquals(0, healer.flipsMax, "the Seer has no flips");
        assertEquals(0, healer.flips);
        assertSame(UnitDef.Style.SEER, healer.style);
        assertSame(UnitDef.Style.SEER, run.started(3));
    }

    @Test
    void theCrusaderGivesUpPaybackAndHisCoverIsOne() {
        Rules k = rules(1);
        Run run = coop(k);
        Unit warrior = hero(run, "Warrior");
        run.startIn(warrior, UnitDef.Style.CRUSADER);
        warrior = hero(run, "Warrior");
        assertNull(warrior.reaction, "no Payback");
        assertEquals(1.0, Param.param(k, warrior, "CRUSADE_COVER"), "his cover, worn");
        assertEquals(k.CRUSADE_COVER, Param.param(k, hero(run, "Tank"), "CRUSADE_COVER"), "another's is the class number");
    }

    @Test
    void withoutTradesAStyleStartedIsTheStyleAlone() {
        Rules k = rules(0);
        Run run = coop(k);
        Unit mage = hero(run, "Mage"), warrior = hero(run, "Warrior");
        List<Skill> kit = mage.kit;
        run.startIn(mage, UnitDef.Style.ICE);
        run.startIn(warrior, UnitDef.Style.CRUSADER);
        assertSame(mage, hero(run, "Mage"), "the same member");
        assertEquals(kit, mage.kit);
        assertSame(UnitDef.Style.ICE, mage.style);
        assertEquals(UnitDef.Reaction.PAYBACK, warrior.reaction);
        assertEquals(k.CRUSADE_COVER, Param.param(k, warrior, "CRUSADE_COVER"));
    }

    @Test
    void aSubclassRunIsSavedAndReadBack() {
        Rules k = rules(1);
        Run run = coop(k);
        run.startIn(hero(run, "Healer"), UnitDef.Style.SEER);
        Run back = Run.fromJson(k, D, run.toJson());
        assertSame(UnitDef.Style.SEER, back.started(3));
        assertEquals(0, hero(back, "Healer").flipsMax);
        assertEquals(run.toJson(), back.toJson());
    }
}
