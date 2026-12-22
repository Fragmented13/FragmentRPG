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

import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/**
 * A run saved at a question of its road and read back goes on as it would have (milestone 2: a run that saves after
 * every stage): whole runs are written to text and read back at every question, and end as Run.play's runs on the
 * same seed do, field for field.
 */
class RunSaveTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    /** The rules the runs here play under: today's, or with the cards on. */
    private static Rules rk = K;

    private static Run run(String kind, long seed) {
        return new Run(rk, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
    }

    /** Through text and back, as a file holds it; the copy writes the same text again. */
    private static Road again(Road road) {
        String text = road.toJson().toString();
        Road back = Road.fromJson(rk, D, JsonParser.parseString(text).getAsJsonObject());
        assertEquals(text, back.toJson().toString(), "a road read back writes the same text");
        return back;
    }

    /** A whole run through the road, saved and read back at every question, choosing as the simulated player does. */
    private static Run savedAtEveryQuestion(String kind, long seed, int[] questions) {
        Road road = new Road(run(kind, seed));
        SimPlayer sim = new SimPlayer(rk, D);
        int steps = 0;
        while (road.step() != Road.Step.OVER) {
            assertTrue(++steps < 1000, "the road goes round in circles");
            if (road.step() != Road.Step.FIGHT) {
                road = again(road);
                questions[0]++;
            }
            one(road, sim);
        }
        return road.run();
    }

    /** One question of the road answered as the simulated player does; at a fight, all of it. */
    private static void one(Road road, SimPlayer sim) {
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
            case CARDS -> assertNull(road.pick(r.growthOffer() != null ? sim.card(r, r.growthOffer()) : sim.card(r, r.cardOffer())));
            case EVOLVE -> assertNull(r.evolving() != null ? SaveScenes.form(road, sim) : road.pick(sim.evolve(r, r.evolution()) ? 0 : 1));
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

    /** With the cards on: read back at every question (a card offer, an evolution too), the run ends as the rules' run. */
    @Test
    void aRunWithTheCardsReadBackAtEveryQuestionEndsAsTheRulesRun() {
        int[] questions = {0};
        rk = OldSavesTest.cards();
        try {
            for (String kind : List.of("coop", "solo")) {
                for (long seed : List.of(1L, 2L, 3L, 74L, 77L)) {
                    Run a = run(kind, seed);
                    a.play(new SimPlayer(rk, D));
                    Run b = savedAtEveryQuestion(kind, seed, questions);
                    String where = kind + ", seed " + seed;
                    assertEquals(a.won(), b.won(), where + ": won");
                    assertEquals(a.cleared(), b.cleared(), where + ": cleared");
                    assertEquals(a.minutes(), b.minutes(), 1e-9, where + ": minutes");
                    assertEquals(a.supplies.potions, b.supplies.potions, where + ": potions");
                    for (int i = 0; i < a.heroes.size(); i++) {
                        assertEquals(a.cards(i), b.cards(i), where + ": seat " + i + "'s cards");
                        assertEquals(a.evolutions(i), b.evolutions(i), where + ": seat " + i + "'s evolutions");
                        assertEquals(a.deedCounts(i), b.deedCounts(i), where + ": seat " + i + "'s deeds");
                        assertEquals(a.knotWait(i), b.knotWait(i), where + ": seat " + i + "'s knot wait");
                    }
                    for (int i = 0; i < a.party.size(); i++) {
                        assertEquals(a.party.get(i).hp, b.party.get(i).hp, where + ": member " + i + "'s health");
                        assertEquals(bar(a.party.get(i)), bar(b.party.get(i)), where + ": member " + i + "'s skills");
                    }
                }
            }
        } finally {
            rk = K;
        }
        assertTrue(questions[0] > 300, questions[0] + " questions read back");
    }

    /** With growth's second version: the same, its cards, forms, knots and looks among what is read back. */
    @Test
    void aRunWithGrowthReadBackAtEveryQuestionEndsAsTheRulesRun() {
        int[] questions = {0};
        rk = Rules.before();
        rk.set("GROWTH", 2);
        try {
            for (String kind : List.of("coop", "solo", "Tank+Warrior+Ranger+Healer")) {
                for (long seed = 1; seed <= 4; seed++) {
                    Run a = run(kind, seed);
                    a.play(new SimPlayer(rk, D));
                    Run b = savedAtEveryQuestion(kind, seed, questions);
                    String where = kind + ", seed " + seed;
                    assertEquals(a.won(), b.won(), where + ": won");
                    assertEquals(a.cleared(), b.cleared(), where + ": cleared");
                    assertEquals(a.level(), b.level(), where + ": level");
                    assertEquals(a.minutes(), b.minutes(), 1e-9, where + ": minutes");
                    assertEquals(a.supplies.potions, b.supplies.potions, where + ": potions");
                    for (int i = 0; i < a.heroes.size(); i++) {
                        assertEquals(a.growth().cards(i), b.growth().cards(i), where + ": seat " + i + "'s cards");
                        assertEquals(a.growth().knotWait(i), b.growth().knotWait(i), where + ": seat " + i + "'s knot wait");
                        assertEquals(a.growth().trophy(i), b.growth().trophy(i), where + ": seat " + i + "'s trophy");
                    }
                    if (!a.won()) for (int i = 0; i < a.heroes.size(); i++) assertEquals(a.growth().forms(i), b.growth().forms(i), where + ": seat " + i + "'s forms");
                    for (int i = 0; i < a.party.size(); i++) assertEquals(a.party.get(i).hp, b.party.get(i).hp, where + ": member " + i + "'s health");
                }
            }
        } finally {
            rk = K;
        }
        assertTrue(questions[0] > 500, questions[0] + " questions read back");
    }

    /** The server's switch turned while a run is under way (/rpg rules growth on, or off): from any question it goes on under the other rules. */
    @Test
    void aRunGoesOnUnderTheOtherRules() {
        Map<Road.Step, Integer> from = new EnumMap<>(Road.Step.class);
        try {
            for (int growth : new int[]{0, 2}) {
                for (String kind : List.of("coop", "solo")) {
                    for (long seed = 1; seed <= 24; seed++) {
                        rk = Rules.before();
                        rk.set("GROWTH", growth);
                        Road road = new Road(run(kind, seed));
                        SimPlayer sim = new SimPlayer(rk, D);
                        for (int i = 0; (i < 4 * seed || road.step() == Road.Step.FIGHT) && road.step() != Road.Step.OVER; i++) one(road, sim);
                        if (road.step() == Road.Step.OVER) continue;
                        from.merge(road.step(), 1, Integer::sum);
                        String at = kind + " seed " + seed + ", growth " + growth + " to " + (2 - growth) + " at " + road.step() + ", level " + road.run().level() + ": ";
                        rk = Rules.before();
                        rk.set("GROWTH", 2 - growth);
                        try {
                            road = Road.fromJson(rk, D, JsonParser.parseString(road.toJson().toString()).getAsJsonObject());
                            sim = new SimPlayer(rk, D);
                            while (road.step() != Road.Step.OVER) one(road, sim);
                        } catch (RuntimeException e) {
                            throw new AssertionError(at + e, e);
                        }
                    }
                }
            }
        } finally {
            rk = K;
        }
        System.out.println("RunSaveTest: growth switched at " + from);
        assertTrue(from.size() > 4, from.toString());
    }

    private static List<String> bar(Unit u) {
        return u.kit.stream().map(s -> s.name + (s.evo == null ? "" : "/" + s.evo)).toList();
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
