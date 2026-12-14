package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * A run saved at a question of its road and read back goes on as it would have (milestone 2: a run that saves after
 * every stage): whole runs are written to text and read back at every question, and end as Run.play's runs on the
 * same seed do, field for field.
 */
class RunSaveTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static Run run(String kind, long seed) {
        return new Run(K, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
    }

    /** Through text and back, as a file holds it; the copy writes the same text again. */
    private static Road again(Road road) {
        String text = road.toJson().toString();
        Road back = Road.fromJson(K, D, JsonParser.parseString(text).getAsJsonObject());
        assertEquals(text, back.toJson().toString(), "a road read back writes the same text");
        return back;
    }

    /** A whole run through the road, saved and read back at every question, choosing as the simulated player does. */
    private static Run savedAtEveryQuestion(String kind, long seed, int[] questions) {
        Road road = new Road(run(kind, seed));
        SimPlayer sim = new SimPlayer(K, D);
        int steps = 0;
        while (road.step() != Road.Step.OVER) {
            assertTrue(++steps < 1000, "the road goes round in circles");
            if (road.step() != Road.Step.FIGHT) {
                road = again(road);
                questions[0]++;
            }
            Run r = road.run();
            switch (road.step()) {
                case DOORS -> {
                    Run.Door[] two = road.doors();
                    assertNull(road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1));
                }
                case STYLE -> {
                    Run.Offer o = r.offer();
                    List<Road.Choice> c = road.choices();
                    assertEquals(o.styles().size() + 1, c.size(), "a cell for each style offered, and Not now");
                    assertNull(road.pick(o.styles().indexOf(sim.style(r, o))));
                }
                case LEARN -> {
                    Run.Learn l = r.learning();
                    assertNull(road.pick(l.options().indexOf(sim.leave(r, l))));
                }
                case FIGHT -> {
                    Fight f = road.enter(null);
                    for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, sim, u);
                    road.done(f);
                }
                case REST -> {
                    Run.Rest rest = sim.rest(r);
                    assertNull(road.pick(rest == Run.Rest.CAMP ? 0 : rest == Run.Rest.BREATHER ? 1 : 2));
                }
                case DRINKS -> {
                    sim.drinks(r);
                    List<Road.Choice> c = road.choices();
                    assertNull(road.pick(c.size() - 1));
                }
                default -> throw new IllegalStateException();
            }
            road.news();
        }
        return road.run();
    }

    @Test
    void aRunReadBackAtEveryQuestionEndsAsTheRulesRun() {
        int[] questions = {0};
        for (String kind : List.of("coop", "solo")) {
            for (long seed = 1; seed <= 12; seed++) {
                Run a = run(kind, seed);
                a.play(new SimPlayer(K, D));
                Run b = savedAtEveryQuestion(kind, seed, questions);
                String where = kind + ", seed " + seed;
                assertEquals(a.won(), b.won(), where + ": won");
                assertEquals(a.cleared(), b.cleared(), where + ": cleared");
                assertEquals(a.lostAt(), b.lostAt(), where + ": lost at");
                assertEquals(a.level(), b.level(), where + ": level");
                assertEquals(a.minutes(), b.minutes(), 1e-9, where + ": minutes");
                assertEquals(a.supplies.potions, b.supplies.potions, where + ": potions");
                assertEquals(a.supplies.food, b.supplies.food, where + ": food");
                assertEquals(a.supplies.bought, b.supplies.bought, where + ": bought");
                assertEquals(a.dice(), b.dice(), where + ": dice");
                Run.Tally x = a.tally, y = b.tally;
                assertArrayEquals(new int[]{x.camps, x.breathers, x.wentOn, x.food, x.diceGained, x.diceSpent, x.ambushes, x.affixes},
                        new int[]{y.camps, y.breathers, y.wentOn, y.food, y.diceGained, y.diceSpent, y.ambushes, y.affixes}, where + ": tally");
                assertArrayEquals(x.doors, y.doors, where + ": doors");
                assertArrayEquals(x.powers, y.powers, where + ": powers");
                for (int i = 0; i < a.party.size(); i++) {
                    assertEquals(a.party.get(i).hp, b.party.get(i).hp, where + ": member " + i + "'s health");
                    assertEquals(a.party.get(i).kit, b.party.get(i).kit, where + ": member " + i + "'s skills");
                }
            }
        }
        assertTrue(questions[0] > 1000, questions[0] + " questions read back");
    }

    /** A road is saved at a question, never in a fight, and a file of another shape is refused, not misread. */
    @Test
    void aFightIsNotSavedAndAnotherShapeIsRefused() {
        Road road = new Road(run("coop", 4));
        assertNull(road.pick(0));
        if (road.step() != Road.Step.FIGHT) assertNull(road.pick(0));
        assertEquals(Road.Step.FIGHT, road.step());
        assertThrows(IllegalStateException.class, road::toJson);
        Fight f = road.enter(null);
        assertThrows(IllegalStateException.class, () -> road.run().toJson());
        for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, new SimPlayer(K, D), u);
        road.done(f);
        JsonObject o = road.toJson();
        o.getAsJsonObject("run").addProperty("v", Run.SAVE_VERSION + 1);
        assertThrows(IllegalArgumentException.class, () -> Road.fromJson(K, D, o));
    }
}
