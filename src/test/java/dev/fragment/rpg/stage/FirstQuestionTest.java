package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.EnumSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

/** The run's first question (Dec 16): the class, as what each hero starts, who walks with a hero alone. */
class FirstQuestionTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static Road road(String kind, Set<UnitDef.Style> unlocked) {
        return Road.first(new Run(K, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(5), 2), unlocked);
    }

    /** Through text and back, as a file holds it: the same question, the same cells. */
    private static Road again(Road r) {
        String text = r.toJson().toString();
        Road back = Road.fromJson(K, D, JsonParser.parseString(text).getAsJsonObject());
        assertEquals(text, back.toJson().toString());
        assertEquals(r.step(), back.step());
        assertEquals(r.choices(), back.choices());
        return back;
    }

    @Test
    void aHeroAloneIsAskedItsClassAsWhatItStartsAndWhoWalksWithIt() {
        Road r = road("solo", EnumSet.of(UnitDef.Style.WARDEN));
        assertEquals(Road.Step.CLASS, r.step());
        assertEquals(List.of("Tank", "Warrior", "Mage", "Healer"), r.choices().stream().map(Road.Choice::name).toList());
        r = again(r);
        assertNull(r.pick(0));                              // the Tank
        assertEquals(Road.Step.START, r.step(), "the Warden is unlocked");
        List<Road.Choice> c = r.choices();
        assertEquals(List.of("Tank", "Warden", "Juggernaut"), c.stream().map(Road.Choice::name).toList());
        assertTrue(c.get(1).open());
        assertFalse(c.get(2).open(), "the Juggernaut is not unlocked");
        assertEquals("Locked: " + Road.deed(UnitDef.Style.JUGGERNAUT), r.pick(2), "a locked style cannot be taken");
        assertEquals(Road.Step.START, r.step());
        r = again(r);
        assertNull(r.pick(1));
        assertEquals(Road.Step.COMPANIONS, r.step());
        assertEquals(4, r.choices().size());
        r = again(r);
        assertNull(r.pick(1));                              // Wolf, Wolf, Owl
        assertTrue(r.takeRecast(), "the party changed: the world lays it out again");
        assertFalse(r.takeRecast(), "read once");
        Run run = r.run();
        assertEquals(List.of("Tank"), run.heroes.stream().map(d -> d.name).toList());
        assertEquals(List.of("Wolf", "Wolf", "Owl"), run.allies.stream().map(d -> d.name).toList());
        assertSame(UnitDef.Style.WARDEN, run.party.get(0).style, "started as startIn does");
        assertSame(UnitDef.Style.WARDEN, run.started(0));
        assertEquals(Road.Step.DOORS, r.step());
    }

    @Test
    void nothingUnlockedSkipsTheStartAndFourHeroesAreAskedNothingElse() {
        Road solo = road("solo", Set.of());
        assertEquals(Road.Step.CLASS, solo.step());
        assertNull(solo.pick(2));                           // the Mage
        assertEquals(Road.Step.COMPANIONS, solo.step(), "no style unlocked: no START");
        assertNull(solo.pick(0));                           // Bear, Wolf, Owl: as today
        assertFalse(solo.takeRecast(), "the same party as today's");
        assertEquals(Road.Step.DOORS, solo.step());
        Road coop = road("coop", Set.of());
        assertEquals(Road.Step.DOORS, coop.step(), "four heroes, nothing unlocked: straight to the doors");
        Road some = road("coop", EnumSet.of(UnitDef.Style.SEER));
        assertEquals(Road.Step.START, some.step(), "only the Healer is asked");
        assertEquals(List.of("Healer", "Dawn Priest", "Seer"), some.choices().stream().map(Road.Choice::name).toList());
        assertNull(some.pick(0));                           // the plain class
        assertEquals(Road.Step.DOORS, some.step());
        assertNull(some.run().started(3));
    }

    @Test
    void theRoadFromTheFirstQuestionPlaysToTheEnd() {
        for (String kind : List.of("solo", "coop")) {
            Road r = road(kind, EnumSet.allOf(UnitDef.Style.class));
            assertNotNull(r.step());
            assertTrue(SaveScenes.playOut(r, new SimPlayer(K, D)) > 10);
            assertTrue(r.run().over(), kind);
        }
    }
}
