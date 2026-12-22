package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertSame;

import dev.fragment.rpg.rules.CardRun;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.SimPlayer;

import org.junit.jupiter.api.Test;

/**
 * FRONT_STAND survives a card pick (EU item 3): a party of two back-rank heroes puts its sturdiest in front with
 * FRONT_ARMOUR more Armour, and a card taken on the road (a restat) keeps that Armour.
 */
class FrontStandTest {
    @Test
    void theFrontsArmourSurvivesACardPick() {
        Rules k = Rules.before().copy();
        k.set("FRONT_STAND", 1);
        RulesData d = RulesData.defaults();
        Road road = null;
        for (long seed = 1; seed <= 40 && road == null; seed++) {
            road = SaveScenes.until(SaveScenes.road(k, d, "Mage+Healer/", seed), new SimPlayer(k, d),
                    r -> r.step() == Road.Step.CARDS && r.run().party.get(r.run().cardOffer().seat()).rank == UnitDef.Rank.FRONT);
        }
        assertNotNull(road, "the road reaches a card offer");
        Unit front = road.run().party.get(road.run().cardOffer().seat());
        assertEquals(k.FRONT_ARMOUR, front.stood);
        int before = front.armour;
        CardRun.Offer o = road.run().cardOffer();
        int other = o.slots().indexOf(o.taken()) == 0 ? 1 : 0;      // a pick other than the simulated player's: a restat
        assertEquals(null, road.pick(other));
        Unit after = road.run().party.get(road.run().party.indexOf(front));
        assertSame(front, after);
        assertEquals(UnitDef.Rank.FRONT, after.rank);
        assertEquals(Math.round(dev.fragment.rpg.rules.Param.ustat(after, "armour", after.baseArmour)) + k.FRONT_ARMOUR, after.armour,
                "the card's Armour and the front's: " + before + " before");
    }
}
