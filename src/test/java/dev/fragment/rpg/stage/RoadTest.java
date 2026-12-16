package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * A run played through the road is the rules' run: the same seed, the same party and the same choices give the run
 * Run.play gives, stage for stage (the world takes every step the road takes, so this is what a run in the game plays).
 */
class RoadTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    /** Guards every turn and asks for nothing: for fights whose enemies are down before the first order. */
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

    private static Run run(String kind, long seed) {
        return run(K, kind, seed);
    }

    private static Run run(Rules k, String kind, long seed) {
        return new Run(k, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
    }

    static Run byRoad(String kind, long seed, List<String> said) {
        return byRoad(K, kind, seed, said);
    }

    /** Plays a whole run through the road, choosing as the simulated player chooses, as the world plays the fights. */
    static Run byRoad(Rules k, String kind, long seed, List<String> said) {
        Run r = run(k, kind, seed);
        SimPlayer sim = new SimPlayer(k, D);
        Road road = new Road(r);
        int steps = 0;
        while (road.step() != Road.Step.OVER) {
            assertTrue(++steps < 1000, "the road goes round in circles");
            switch (road.step()) {
                case DOORS -> {
                    Run.Door[] two = road.doors();
                    List<Road.Choice> c = road.choices();
                    if (two == null) {
                        assertEquals(1, c.size(), "one way on where no doors stand");
                        assertNull(road.pick(0));
                    } else {
                        assertEquals(2, c.size());
                        Run.Door d = sim.door(r, two[0], two[1]);
                        assertNull(road.pick(d == two[0] ? 0 : 1));
                        assertEquals(d, road.door());
                    }
                }
                case FIGHT -> {
                    Fight f = road.enter(null);
                    for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, sim, u);
                    road.done(f);
                }
                case REST -> {
                    Run.Rest rest = sim.rest(r);
                    assertTrue(r.may(rest));
                    assertNull(road.pick(rest == Run.Rest.CAMP ? 0 : rest == Run.Rest.BREATHER ? 1 : 2));
                }
                case STYLE -> {
                    Run.Offer o = r.offer();
                    List<Road.Choice> c = road.choices();
                    assertEquals(o.styles().size() + 1, c.size(), "a cell for each style offered, and Not now");
                    assertNull(road.pick(o.styles().indexOf(sim.style(r, o))));
                }
                case CARDS -> {
                    dev.fragment.rpg.rules.CardRun.Offer o = r.cardOffer();
                    List<Road.Choice> c = road.choices();
                    assertEquals(o.slots().size(), c.size(), "a cell for each card offered");
                    assertNull(road.pick(sim.card(r, o)));
                }
                case EVOLVE -> {
                    List<Road.Choice> c = road.choices();
                    assertEquals(List.of("Evolve", "Not now"), List.of(c.get(0).name(), c.get(1).name()));
                    assertNull(road.pick(sim.evolve(r, r.evolution()) ? 0 : 1));
                }
                case LEARN -> {
                    Run.Learn l = r.learning();
                    List<Road.Choice> c = road.choices();
                    assertEquals(l.options().size(), c.size());
                    assertEquals(l.learned().name, c.get(c.size() - 1).name(), "the skill just learned is the last cell");
                    assertNull(road.pick(l.options().indexOf(sim.leave(r, l))));
                }
                case DRINKS -> {
                    sim.drinks(r);                  // the player's own picks are a member's cell each (drinkOne)
                    List<Road.Choice> c = road.choices();
                    assertEquals("Walk on", c.get(c.size() - 1).name());
                    assertNull(road.pick(c.size() - 1));
                }
                default -> throw new IllegalStateException();
            }
            if (said != null) said.addAll(road.news());
        }
        return r;
    }

    @Test
    void aRunByTheRoadIsTheRulesRun() {
        for (String kind : List.of("coop", "solo")) {
            for (long seed = 1; seed <= 12; seed++) {
                Run a = run(kind, seed);
                a.play(new SimPlayer(K, D));
                Run b = byRoad(kind, seed, null);
                String where = kind + ", seed " + seed;
                assertEquals(a.won(), b.won(), where + ": won");
                assertEquals(a.cleared(), b.cleared(), where + ": cleared");
                assertEquals(a.lostAt(), b.lostAt(), where + ": lost at");
                assertEquals(a.level(), b.level(), where + ": level");
                assertEquals(a.minutes(), b.minutes(), 1e-9, where + ": minutes");
                assertEquals(a.supplies.potions, b.supplies.potions, where + ": potions");
                assertEquals(a.supplies.food, b.supplies.food, where + ": food");
                assertEquals(a.dice(), b.dice(), where + ": dice");
                Run.Tally x = a.tally, y = b.tally;
                assertArrayEquals(new int[]{x.camps, x.breathers, x.wentOn, x.food, x.diceGained, x.diceSpent, x.ambushes, x.affixes},
                        new int[]{y.camps, y.breathers, y.wentOn, y.food, y.diceGained, y.diceSpent, y.ambushes, y.affixes}, where + ": tally");
                assertArrayEquals(x.doors, y.doors, where + ": doors");
                assertArrayEquals(x.powers, y.powers, where + ": powers");
            }
        }
    }

    /** With the cards (Rules.CARDS) the road asks CARDS and EVOLVE, and a run through it is still the rules' run. */
    @Test
    void aRunWithTheCardsByTheRoadIsTheRulesRun() {
        Rules k = K.copy();
        k.set("CARDS", 1);
        int cards = 0, evolves = 0;
        for (String kind : List.of("coop", "solo")) {
            for (long seed : List.of(1L, 2L, 3L, 4L, 74L, 77L)) {   // coop 74 and 77 evolve (run_log_cards.txt)
                Run a = run(k, kind, seed);
                a.play(new SimPlayer(k, D));
                List<String> said = new java.util.ArrayList<>();
                Run b = byRoad(k, kind, seed, said);
                String where = kind + ", seed " + seed;
                assertEquals(a.won(), b.won(), where + ": won");
                assertEquals(a.cleared(), b.cleared(), where + ": cleared");
                assertEquals(a.level(), b.level(), where + ": level");
                assertEquals(a.minutes(), b.minutes(), 1e-9, where + ": minutes");
                assertEquals(a.supplies.potions, b.supplies.potions, where + ": potions");
                for (int seat = 0; seat < a.heroes.size(); seat++) {
                    assertEquals(a.cards(seat), b.cards(seat), where + ": cards of seat " + seat);
                    assertEquals(a.evolutions(seat), b.evolutions(seat), where + ": evolutions of seat " + seat);
                    assertEquals(a.deedCounts(seat), b.deedCounts(seat), where + ": deeds of seat " + seat);
                }
                for (String s : said) {
                    if (s.contains(": pick a card")) cards++;
                    if (s.contains(" can become ")) evolves++;
                }
            }
        }
        assertTrue(cards > 20, cards + " card questions");
        assertTrue(evolves > 0, "no run evolved a skill");
    }

    /** What the road says on its way: a level, a camp, a feast at an act's boss, a checkpoint, the end. */
    @Test
    void theRoadSaysWhatHappened() {
        boolean feast = false, level = false, end = false, checkpoint = false;
        for (long seed = 1; seed <= 6; seed++) {
            List<String> said = new java.util.ArrayList<>();
            Run r = byRoad("coop", seed, said);
            for (String s : said) {
                feast |= s.startsWith("A feast");
                level |= s.startsWith("Level ");
                checkpoint |= s.startsWith("A checkpoint");
                end |= s.startsWith("The run is");
            }
            assertEquals(r.won() ? "The run is won: the last boss is down" : null,
                    r.won() ? said.get(said.size() - 1) : null, "seed " + seed + ": a won run ends on its word");
        }
        assertTrue(feast && level && end && checkpoint, "feast " + feast + ", level " + level + ", checkpoint " + checkpoint + ", end " + end);
        // what the doors and the Dungeon did on the way in
        boolean trap = false, shrine = false, dice = false;
        for (long seed = 1; seed <= 12; seed++) {
            List<String> said = new java.util.ArrayList<>();
            byRoad("solo", seed, said);
            for (String s : said) {
                trap |= s.startsWith("A trap: ");
                shrine |= s.startsWith("A shrine: ");
                dice |= s.startsWith("The Dungeon spends ");
            }
        }
        assertTrue(trap && shrine && dice, "trap " + trap + ", shrine " + shrine + ", dice " + dice);
    }

    /**
     * A level that brings a hero a fifth skill asks on the road which to let go (Angel, Dec 12): a cell a skill, the new
     * one last; a carried one let go gives its key to the new one; then the next hero's question, then the doors.
     */
    @Test
    void theRoadAsksWhichSkillToLetGo() {
        Run r = run("coop", 3);
        Road road = new Road(r);
        SimPlayer sim = new SimPlayer(K, D);
        List<String> said = new java.util.ArrayList<>();
        int steps = 0;
        while (road.step() != Road.Step.LEARN) {
            assertTrue(++steps < 400 && road.step() != Road.Step.OVER, "no level brought a fifth skill");
            switch (road.step()) {
                case DOORS -> assertNull(road.pick(0));
                case FIGHT -> {
                    Fight f = road.enter(null);
                    for (Unit e : f.foes) {
                        e.affix = null;
                        e.hp = 0;
                    }
                    for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, GUARDS, u);
                    road.done(f);
                }
                case REST -> assertNull(road.pick(2));
                case DRINKS -> assertNull(road.pick(road.choices().size() - 1));
                default -> throw new IllegalStateException();
            }
            said.addAll(road.news());
        }
        assertTrue(said.contains("Tank learns Hold the Line, and the bar holds 4 skills: pick one to let go"), said.toString());
        assertEquals("Let one skill go", road.ask());
        List<Road.Choice> c = road.choices();
        assertEquals(List.of("Shield Bash", "Taunt", "Bulwark", "Slam", "Hold the Line"), c.stream().map(Road.Choice::name).toList());
        assertEquals("new", c.get(4).tag());
        assertEquals(Road.SKILL + "Taunt", c.get(1).picture());
        assertEquals("Tank", c.get(1).kind());
        assertEquals(new Road.Line("Instead", "Hold the Line, on key 3"), c.get(1).lines().get(1));
        for (Road.Choice x : c) for (Road.Line ln : x.lines()) assertTrue(ln.name().length() <= 8, "a card's label holds about 9 letters: " + ln.name());
        assertNull(road.pick(1));
        assertEquals(List.of("Tank lets Taunt go: Hold the Line takes key 3", "Warrior learns Sunder: pick one to let go"), road.news());
        assertEquals(Road.Step.LEARN, road.step());
        assertNull(road.pick(4));                   // the Warrior lets Sunder go: his bar stays
        assertEquals(List.of("Warrior lets Sunder go: the bar stays as it was", "Healer learns Sanctuary: pick one to let go"), road.news());
        assertNull(road.pick(2));
        assertEquals(Road.Step.DOORS, road.step(), "every hero has answered: the doors");
        assertNull(r.learning());
        assertEquals("Sanctuary", r.party.get(3).kit.get(3).name);
    }

    /** A member's cell drinks for that member, and the road walks on by itself when the last potion is gone. */
    @Test
    void aPotionIsForTheMemberPicked() {
        Run r = run("coop", 7);
        Road road = new Road(r);
        // into the first stage and out again with a win, by the rules' own steps
        assertNull(road.pick(0));
        Fight f = road.enter(null);
        for (Unit e : f.foes) {
            e.affix = null;
            e.hp = 0;
        }
        for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, StagePlayerTest.GUARDS, u);
        assertTrue(f.result.win);
        road.done(f);
        assertEquals(Road.Step.REST, road.step());
        r.party.get(1).hp = 10;
        r.party.get(3).hp = 20;
        r.supplies.potions = 1;
        assertNull(road.pick(2), "go on");
        assertEquals(Road.Step.DRINKS, road.step());
        List<Road.Choice> c = road.choices();
        assertEquals(List.of(r.party.get(1).name, r.party.get(3).name, "Walk on"), c.stream().map(Road.Choice::name).toList());
        assertEquals(Math.round(100.0 * 20 / r.party.get(3).maxHp) + "%", c.get(1).tag());
        assertNull(road.pick(1));
        assertEquals(20 + (int) Math.round(K.POTION * r.party.get(3).maxHp), r.party.get(3).hp, "the Healer drank");
        assertEquals(10, r.party.get(1).hp);
        assertEquals(0, r.supplies.potions);
        assertEquals(Road.Step.DOORS, road.step(), "no potion left: the party walks on");
        assertNotNull(road.where());
        assertFalse(road.choices().isEmpty());
    }

    /** A rest that may not be taken is a veiled cell, and picking it says why. */
    @Test
    void aClosedRestSaysWhy() {
        Run r = run("solo", 3);
        Road road = new Road(r);
        assertNull(road.pick(0));
        Fight f = road.enter(null);
        for (Unit e : f.foes) {
            e.affix = null;
            e.hp = 0;
        }
        for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, StagePlayerTest.GUARDS, u);
        road.done(f);
        r.supplies.food = 0;
        List<Road.Choice> c = road.choices();
        assertFalse(c.get(0).open());
        assertEquals("No food left to camp", road.pick(0));
        assertEquals(Road.Step.REST, road.step());
        assertTrue(c.get(1).open(), "a breather is free once");
        assertNull(road.pick(1));
    }
}
