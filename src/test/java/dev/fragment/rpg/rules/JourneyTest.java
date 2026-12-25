package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.rules.sim.SimTraveller;
import dev.fragment.rpg.stage.Road;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;

/**
 * The journey (ROAD 2) is the model's, line for line; it can be saved after any call and comes back the same; its picks through the road's
 * cells are its picks; every word fits the screen; and each place's hand, each station and each way to meet a pack does what it says, on
 * dice loaded for it.
 */
class JourneyTest {
    private static final RulesData D = RulesData.defaults();
    private static final String RANGER = "Tank+Warrior+Ranger+Healer";
    private static final int TANK = 0, WARRIOR = 1, MAGE = 2, HEALER = 3;

    // ================================================================================= the model's journeys

    private static void same(List<String> want, List<String> have) {
        for (int i = 0; i < Math.min(want.size(), have.size()); i++) assertEquals(want.get(i), have.get(i), "line " + (i + 1));
        assertEquals(want.size(), have.size());
    }

    /** Fifty whole journeys in words: rules/tools/run_log_journey_d20.py's output. */
    @Test
    void theRunLogIsTheModels() {
        same(Fixtures.lines("rules", "traces", "d20", "run_log_journey.txt"),
                Fixtures.collect(out -> JourneySim.log(Rules.before(), D, JourneySim.seeds("1-50"), List.of("coop"), List.of(), false, out)));
    }

    @Test
    void everyRollIsTheModels() {
        same(Fixtures.lines("rules", "traces", "d20", "run_log_journey_rolls.txt"),
                Fixtures.collect(out -> JourneySim.log(Rules.before(), D, JourneySim.seeds("1,2"), List.of("coop"), List.of(), true, out)));
    }

    // ================================================================================= whole journeys

    private static Journey read(Rules k, Journey j) {
        List<String> notes = new ArrayList<>();
        Journey out = Journey.fromJson(k, D, JsonParser.parseString(j.toJson().toString()).getAsJsonObject(), notes);
        assertEquals(List.of(), notes);
        assertEquals(j.toJson().toString(), out.toJson().toString());
        return out;
    }

    /** The set the game plays, with growth's second version. */
    private static Rules grown() {
        Rules k = Rules.before();
        k.set("GROWTH", 2);
        k.set("RD.PLACES", 2);
        return k;
    }

    /** One journey is played through; its twin is written to a string and read back after every single call, and in the middle of every fight. */
    @Test
    void savedAfterEveryCallItIsTheSameJourney() {
        savedAfterEveryCall(Rules.before(), 6, false);
    }

    /** With growth too: its cards, its looks, its forms, a fight on a thread of its own. */
    @Test
    void savedAfterEveryCallAJourneyWithGrowthIsTheSame() {
        savedAfterEveryCall(grown(), 4, false);
    }

    /** ... of a band on foot, who is asked hero by hero: whoever still has something to learn, and the cards that lay before them, are in the save. */
    @Test
    void savedAfterEveryCallABandOnFootIsTheSame() {
        savedAfterEveryCall(onFoot(), 3, true);
    }

    /** The set the game plays, its first night's form too. */
    private static Rules onFoot() {
        Rules k = grown();
        k.set("RD.FIRST_FORM", 1);
        return k;
    }

    /** ... and with attribute points, asked by the seats and hero by hero: whoever has one to place, how many, and where they all went. */
    @Test
    void savedAfterEveryCallABandThatPlacesPointsIsTheSame() {
        savedAfterEveryCall(points(), 2, false);
        savedAfterEveryCall(points(), 2, true);
    }

    /** The new enemies' set with attribute points. */
    private static Rules points() {
        Rules k = Rules.play();
        k.lay("foes");
        k.set("POINTS", 1);
        return k;
    }

    private static void savedAfterEveryCall(Rules k, int seeds, boolean foot) {
        for (String kind : List.of("coop", RANGER, "solo")) {
            for (long seed = 1; seed <= seeds; seed++) {
                SimTraveller one = new SimTraveller(k, D), two = new SimTraveller(k, D);
                one.foot = two.foot = foot;
                two.each = j -> read(k, j);
                Journey a = JourneySim.journey(k, D, kind, new Rng(seed), null), b = JourneySim.journey(k, D, kind, new Rng(seed), null);
                while (a.step() != Journey.Step.OVER) {
                    if (b.step() == Journey.Step.FIGHT) {
                        String was = b.toJson().toString();
                        Fight f = b.fight(null);
                        for (int i = 0; i < 25 && !f.over() && f.asks() == Fight.Ask.NONE; i++) f.advance();
                        assertEquals(was, b.toJson().toString(), "a fight in hand is saved as before its first roll");
                        f.close();
                        b = read(k, b);
                    }
                    a = one.step(a);
                    b = two.step(b);
                    assertEquals(a.toJson().toString(), b.toJson().toString(), kind + " seed " + seed + " " + a.step());
                }
                assertEquals(a.end(), b.end());
            }
        }
    }

    /** The picks answered as the player answers them, cell by cell, are the same journey; and every cell has its words. */
    @Test
    void thePicksThroughTheRoadAreTheSamePicks() {
        throughTheRoad(Rules.before(), false);
    }

    @Test
    void growthsPicksThroughTheRoadAreTheSamePicks() {
        throughTheRoad(grown(), false);
    }

    @Test
    void thePicksOfABandOnFootThroughTheRoadAreTheSamePicks() {
        throughTheRoad(onFoot(), true);
    }

    @Test
    void thePointsThroughTheRoadAreTheSamePoints() {
        throughTheRoad(points(), false);
        throughTheRoad(points(), true);
    }

    /**
     * On foot, after the first mini-boss: night has fallen before the first answer, each has two cards and is asked for both in a row, and the road of one hero is
     * over when that hero is through. Somebody who is left alone for a while finds the same cards. Nothing of it is left in the save.
     */
    @Test
    void onFootEachIsAskedForAllOfItInARow() {
        Rules k = onFoot();
        Journey j = null;
        SimTraveller t = new SimTraveller(k, D);
        for (long seed = 1; j == null || j.step() == Journey.Step.OVER; seed++) {
            j = JourneySim.journey(k, D, "coop", new Rng(seed), null);
            while (j.step() != Journey.Step.OVER && !(j.step() == Journey.Step.PICK && j.run().growthOffer() != null)) j = t.step(j);
        }
        assertEquals(Journey.Pick.CARD, j.pick());
        assertNull(j.after(), "the mini-boss still lies there");
        assertEquals(3, j.run().level());
        Journey.Told told = j.first(2);
        assertTrue(String.join(" ", told.lines()).startsWith("Night falls."), told.lines().toString());
        assertEquals(Journey.Step.NIGHT, j.after());
        assertEquals(List.of(0, 1, 2, 3), j.waiting());
        assertEquals(2, j.asked());
        List<String> hers = j.run().growthOffer().cards();
        j.first(1);
        List<String> his = j.run().growthOffer().cards();
        j = read(k, j);
        j.first(2);
        assertEquals(hers, j.run().growthOffer().cards());
        for (int seat : new int[]{2, 1, 3, 0}) {
            j.first(seat);
            if (seat == 1) assertEquals(his, j.run().growthOffer().cards());
            Road road = Road.picks(j, seat);
            for (int level = 3; level <= 4; level++) {
                assertEquals(Road.Step.CARDS, road.step());
                assertEquals(level, j.run().growthOffer().level());
                assertEquals(1, road.news().stream().filter(s -> s.contains("reached level")).count(), "one question is said, this hero's own");
                assertNull(road.pick(0));
            }
            assertEquals(Road.Step.OVER, road.step());
            assertTrue(road.news().stream().noneMatch(s -> s.contains("reached level " + 3)), "nobody else's question is said");
            assertFalse(j.waiting().contains(seat));
            if (seat != 0) assertEquals(3, j.run().level(), "the band is a level up when the last has picked");
        }
        assertEquals(Journey.Step.NIGHT, j.step());
        assertEquals(4, j.run().level());
        for (int s = 0; s < 4; s++) assertEquals(2, j.run().cards(s).values().stream().mapToInt(Integer::intValue).sum());
        assertFalse(j.toJson().getAsJsonObject("run").getAsJsonObject("growth").has("first"));
        read(k, j);
    }

    private static void throughTheRoad(Rules k, boolean foot) {
        Map<Road.Step, Integer> asked = new EnumMap<>(Road.Step.class);
        for (String kind : List.of("coop", RANGER)) {
            for (long seed = 1; seed <= 12; seed++) {
                List<String> direct = new ArrayList<>(), roads = new ArrayList<>();
                SimTraveller one = new SimTraveller(k, D), two = new SimTraveller(k, D);
                one.foot = two.foot = foot;
                one.play(JourneySim.journey(k, D, kind, new Rng(seed), direct::add));
                two.byRoad = true;
                two.questions = road -> {
                    asked.merge(road.step(), 1, Integer::sum);
                    List<Road.Choice> all = road.choices();
                    assertTrue(all.size() >= 1 && all.size() <= 9, road.step() + " has " + all.size() + " cells");
                    for (Road.Choice c : all) {
                        assertTrue(c.open() && !c.name().isEmpty() && !c.title().isEmpty() && !c.todo().isEmpty(), c.toString());
                        assertTrue(c.lines().size() <= 4, c.toString());
                        for (Road.Line l : c.lines()) assertTrue(l.value().length() <= Road.CARD_TEXT, l.toString());
                    }
                    assertTrue(road.carried().length() <= Road.CARD_TEXT, road.carried());
                    for (String s : road.news()) assertTrue(s.length() <= 110, s);
                    assertFalse(road.ask().isEmpty() || road.where().isEmpty());
                    assertThrows(IllegalStateException.class, road::toJson);
                };
                two.play(JourneySim.journey(k, D, kind, new Rng(seed), roads::add));
                same(direct, roads);
            }
        }
        assertTrue(asked.keySet().containsAll(EnumSet.of(Road.Step.CARDS, Road.Step.EVOLVE, Road.Step.LESSON)), asked.toString());
    }

    /** What the screens are given fits them: seven lines of sixty letters at most from a call (one or two as a rule), and no record without its words. */
    @Test
    void everyWordFitsTheScreen() {
        fits(Rules.before());
    }

    /** (GROWTH) A tester's jump gives each hero what the road would have: a card an even level, a form a mini-boss and boss passed. */
    @Test
    void aJumpWithGrowthGivesItsCardsAndForms() {
        for (long seed = 1; seed <= 10; seed++) {
            Journey j = JourneySim.journey(grown(), D, "coop", new Rng(seed), null);
            j.jump(3, 1, 1);
            assertEquals(Journey.Step.WALK, j.step());
            assertEquals(11, j.run().level());
            assertEquals(1, j.looks(), "this land's look");
            for (int s = 0; s < 4; s++) {
                assertEquals(5, j.run().cards(s).values().stream().mapToInt(x -> x).sum(), "levels 2 to 10");
                assertEquals(4, j.run().growth().forms(s).size(), "two lands' mini-bosses and bosses");
                assertEquals(j.run().growth().forms(s), j.party().get(s).grown.taken.forms);
                assertEquals(5, j.party().get(s).kit.size());
            }
        }
    }

    @Test
    void everyWordFitsTheScreenWithGrowth() {
        fits(grown());
    }

    private static void fits(Rules k) {
        TreeMap<Integer, String> longest = new TreeMap<>();
        for (String kind : List.of("coop", RANGER, "solo")) {
            for (long seed = 101; seed <= 140; seed++) {
                SimTraveller t = new SimTraveller(k, D);
                t.told = told -> {
                    assertTrue(told.lines().size() <= Journey.LINES, String.join(" | ", told.lines()));
                    for (String s : told.lines()) longest.put(s.length(), s);
                    for (Journey.Change c : told.changes()) assertTrue(c.from() != c.to(), c.toString());
                };
                Journey j = JourneySim.journey(k, D, kind, new Rng(seed), null);
                while (j.step() != Journey.Step.OVER) {
                    look(j, longest);
                    j = t.step(j);
                }
                for (String s : j.end().lines()) longest.put(s.length(), s);
            }
        }
        assertTrue(longest.lastKey() <= Journey.LINE, longest.lastEntry().toString());
    }

    /** A sentence that says what something does (Angel, Dec 21): whole sentences, no percentage, no longer than a friend would talk. */
    private static void plain(String s, int most) {
        assertFalse(s.isBlank() || s.contains("%") || s.contains("null") || s.contains("NaN"), s);
        assertTrue(s.length() <= most, s.length() + ": " + s);
        assertTrue(s.endsWith(".") && (Character.isUpperCase(s.charAt(0)) || Character.isDigit(s.charAt(0))), s);
    }

    private static void look(Journey j, TreeMap<Integer, String> longest) {
        List<String> all = new ArrayList<>(List.of(j.where().line(), j.where().name()));
        if (j.step() == Journey.Step.PLACE) all.add(j.todo());               // "One more chest, or go?"
        else plain(j.todo(), 61);
        switch (j.step()) {
            case WALK -> {
                Journey.Ahead a = j.ahead();
                all.addAll(List.of(a.name(), a.look()));
                if (a.kind().pack()) {
                    assertEquals(a.hidden(), a.foes().isEmpty(), "who lies in wait is not shown");
                    assertEquals(a.hidden(), a.may().equals(List.of(Met.CAUGHT)));
                    if (a.doing() != null) all.add(a.doingLine());
                }
            }
            case FORK -> {
                Journey.Fork f = j.fork();
                assertTrue(f.ways().size() >= 2 && f.ways().size() <= 4, f.ways().size() + " ways");
                Set<Journey.Kind> kinds = EnumSet.noneOf(Journey.Kind.class);
                for (Journey.Way w : f.ways()) {
                    assertTrue(kinds.add(w.kind()), "two ways of a kind");
                    all.addAll(List.of(w.sign(), w.mouth()));
                    if (w.kind() == Journey.Kind.EVENT && f.shown()) assertTrue(String.join(" ", w.lines()).length() <= 170, w.lines().toString());    // their own words
                    else plain(String.join(" ", w.lines()), 170);
                    if (w.pay() != null) all.add(w.pay());
                    if (w.find() != null) all.add(w.find());
                    assertTrue(w.lines().size() <= 4 && w.lines().stream().allMatch(x -> x.length() <= Journey.TEXT), w.lines().toString());
                    assertEquals(f.shown() && w.kind().pack(), w.foes() != null);
                }
            }
            case PLACE -> {
                Journey.Place p = j.place();
                all.addAll(List.of(p.name(), p.ask()));
                plain(p.line(), 125);
                for (Journey.Thing t : p.things()) {
                    all.add(t.name());
                    plain(t.touch(), 125);
                    if (!t.may()) all.add(t.why());
                }
            }
            case EVENT -> {
                Journey.Scene s = j.event();
                all.add(s.name());
                all.addAll(s.lines());
                assertTrue(s.answers().stream().anyMatch(Journey.Answer::open), s.id());
                for (Journey.Answer a : s.answers()) {
                    all.add(a.text());
                    plain(a.does(), 210);
                    assertEquals(a.rolls(), !a.more().isEmpty());
                    for (String m : a.more()) plain(m, 210);
                    if (!a.open()) all.add(a.why());
                }
            }
            case NIGHT -> {
                Journey.Night n = j.night();
                assertEquals(6, n.stations().size());
                for (Journey.Station s : n.stations()) {
                    all.add(s.name());
                    plain(s.line(), 125);
                    if (!s.open()) all.add(s.why());
                    for (Journey.Seat x : s.seats()) {
                        if (x.may()) plain(x.line(), 125);
                        else all.add(x.why());
                    }
                }
                for (Journey.Sleeper x : n.free()) plain(x.line(), 125);
                for (Journey.Good x : n.goods()) plain(x.line(), 125);
                plain(n.way(), Journey.LINE);
            }
            default -> { }
        }
        for (String s : all) {
            assertNotNull(s);
            assertFalse(s.isBlank(), j.step() + " " + all);
            longest.put(s.length(), s);
        }
    }

    // ================================================================================= loaded dice

    /** A journey and the dice it rolls. */
    private record Here(Journey j, Loaded dice) { }

    private static Here journey(String kind, long seed) {
        return journey(Rules.before(), kind, seed);
    }

    private static Here journey(Rules k, String kind, long seed) {
        Loaded dice = new Loaded(seed);
        return new Here(new Journey(k, D, Parties.heroes(D, kind), Parties.allies(D, kind), dice, 2), dice);
    }

    /** The first seed whose journey, set down at a stop, is as wanted. */
    private static Here find(String kind, int land, int day, int stop, Predicate<Journey> wanted) {
        for (long seed = 1; seed < 4000; seed++) {
            Here h = journey(kind, seed);
            h.j.jump(land, day, stop);
            if (wanted.test(h.j)) return h;
        }
        throw new IllegalStateException("no such journey");
    }

    private static Here place(String id, String kind) {
        Here h = find(kind, 1, 1, 3, j -> id.equals(j.ahead().id()));
        h.j.arrive();
        assertEquals(id, h.j.place().id());
        return h;
    }

    /** One of the places that came on Dec 22 (RD.PLACES=2). */
    private static Here since(String id) {
        Rules k = Rules.before();
        k.set("RD.PLACES", 2);
        for (long seed = 1; seed < 4000; seed++) {
            Here h = journey(k, "coop", seed);
            h.j.jump(1, 1, 3);
            if (!id.equals(h.j.ahead().id())) continue;
            h.j.arrive();
            return h;
        }
        throw new IllegalStateException("no such journey");
    }

    private static Unit p(Here h, int seat) {
        return h.j.party().get(seat);
    }

    private static int gold(Here h) {
        return h.j.purse().gold();
    }

    /** A pack beaten: the fight handed back as won (its enemies struck down by hand). */
    private static Journey.Told win(Journey j) {
        Fight f = j.fight(null);
        for (Unit u : f.foes) {
            u.hp = u.maxHp = 1;
            u.power = u.magic = 0;
        }
        f.play(new SimPlayer(j.k, D));
        assertTrue(f.over() && f.result.win);
        return j.fought(f);
    }

    private static Journey.Told lose(Journey j) {
        Fight f = j.fight(null);
        for (Unit u : f.foes) {
            u.hp = u.maxHp = 99999;
            u.power = u.magic = 9999;
        }
        f.play(new SimPlayer(j.k, D));
        assertTrue(f.over() && !f.result.win);
        return j.fought(f);
    }

    // ---- the Sleeping Camp

    @Test
    void aChestUnderFifteenIsHeardAndTheThirdNoiseWakesThem() {
        Here h = place("camp", "coop");
        int g = gold(h);
        h.dice.d20(15);
        Journey.Told t = h.j.touch("near", TANK);
        assertEquals(List.of(List.of(15), "quiet"), List.of(t.die().faces(), t.die().degree()));
        assertEquals(0, h.j.place().meter());
        assertEquals(g + 10, gold(h));
        h.dice.d20(14);
        t = h.j.touch("middle", TANK);
        assertEquals("heard", t.die().degree());
        assertEquals(1, h.j.place().meter());
        h.j.slip(TANK);
        assertEquals(2, h.j.place().meter());
        assertEquals(Journey.Step.PLACE, h.j.step());
        g = gold(h);
        h.dice.d20(1);
        h.j.touch("far", TANK);
        assertEquals(Journey.Step.FIGHT, h.j.step());
        assertTrue(gold(h) >= g + 20, "the chest in hand is taken all the same");
        assertEquals(Met.CAUGHT, h.j.meeting().met());
        assertEquals(3, h.j.meeting().foes().size());
        for (Unit u : h.j.meeting().foes()) assertTrue(RoadBook.defaults().places.get("camp").foes().contains(u.name), u.name);
        assertEquals(0, h.dice.left());
    }

    @Test
    void lightHandsKeepTheHigherOfTwo() {
        Here h = place("camp", RANGER);
        h.dice.d20(3, 17);
        Journey.Told t = h.j.touch("near", MAGE);           // the Ranger sits there
        assertEquals(List.of(3, 17), t.die().faces());
        assertEquals(17, t.die().kept());
        assertEquals("quiet", t.die().degree());
        assertEquals(0, h.j.place().meter());
    }

    @Test
    void whoStrikesTheCampFirstTakesWhatIsLeft() {
        Here h = place("camp", "coop");
        h.dice.d20(20);
        h.j.touch("near", WARRIOR);
        int g = gold(h);
        assertTrue(h.j.place().mayStrike());
        h.j.strike(2, WARRIOR);
        assertEquals(Met.AMBUSH, h.j.meeting().met());
        Fight f = h.j.fight(null);
        assertTrue(f.foes.get(2).stag, "the one struck staggers");
        for (Unit u : f.foes) u.hp = u.maxHp = 1;
        f.play(new SimPlayer(h.j.k, D));
        h.j.fought(f);
        assertTrue(gold(h) >= g + 20 + (int) h.j.n("PAY_FIGHT"), "the chief's chest and the fight's pay");
    }

    @Test
    void whoLeavesTheCampKeepsWhatWasTaken() {
        Here h = place("camp", "coop");
        h.dice.d20(20);
        h.j.touch("near", TANK);
        int g = gold(h);
        h.j.leave();
        assertEquals(g, gold(h));
        assertEquals(Journey.Step.NIGHT, picked(h.j).step(), "the camp was the day's last stop");
        assertEquals(3, h.j.where().passed());
    }

    // ---- the Old Seam

    @Test
    void fiveSwingsAndTheRoofAnswersTwice() {
        Here h = place("seam", "coop");
        int g = gold(h);
        h.dice.d20(6, 14);
        Journey.Told t = h.j.touch("thin", MAGE);
        assertEquals("good", t.die().degree());
        assertEquals(1, h.j.place().things().get(0).have());
        assertEquals(4, h.j.place().swings());
        h.j.touch("thin", MAGE);
        assertEquals(g + 8, gold(h));
        assertTrue(h.j.place().things().get(0).open());
        h.dice.d20(15);
        t = h.j.touch("thick", TANK);
        assertEquals("rich", t.die().degree());
        assertEquals(3, h.j.place().things().get(1).have(), "a strong hero digs for two, and one more from fifteen");
        int hp = p(h, TANK).hp;
        h.dice.d20(5);
        t = h.j.touch("thick", TANK);
        assertEquals("roof", t.die().degree());
        assertEquals(hp - Stats.round(0.1 * p(h, TANK).maxHp), p(h, TANK).hp);
        assertEquals(1, h.j.place().meter());
        h.dice.d20(2);
        h.j.touch("thick", TANK);
        assertEquals(Met.CAUGHT, h.j.meeting().met());
        for (Unit u : h.j.meeting().foes()) assertTrue(RoadBook.defaults().places.get("seam").foes().contains(u.name), u.name);
    }

    @Test
    void afterFiveSwingsTheSeamIsDone() {
        Here h = place("seam", "coop");
        h.dice.d20(10, 10, 10, 10, 10);
        for (int i = 0; i < 5; i++) h.j.touch("deep", MAGE);
        assertEquals(0, h.j.place().swings());
        assertEquals(5, h.j.place().things().get(2).have());
        assertFalse(h.j.place().things().get(2).may());
        assertThrows(IllegalArgumentException.class, () -> h.j.touch("deep", MAGE));
        h.j.leave();
        assertEquals(Journey.Step.NIGHT, picked(h.j).step());
    }

    // ---- the Watch Ruin

    @Test
    void theRuinsWaysItsFallsAndItsView() {
        Here h = place("ruin", "coop");
        assertTrue(h.j.place().choosesWay());
        h.j.wayUp(false);
        int g = gold(h);
        h.j.touch("ledge", WARRIOR);
        assertEquals(g + 8, gold(h));
        assertFalse(h.j.place().mayStrike(), "the patrol is out of reach from here");
        int hp = p(h, WARRIOR).hp;
        h.j.slip(WARRIOR);
        assertEquals(hp - Stats.round(0.15 * p(h, WARRIOR).maxHp), p(h, WARRIOR).hp);
        assertEquals(1, h.j.place().meter());
        assertThrows(IllegalArgumentException.class, () -> h.j.touch("top", WARRIOR), "one ledge after the other");
        h.j.touch("loft", WARRIOR);
        h.j.touch("top", WARRIOR);
        assertTrue(h.j.place().mayStrike());
        h.j.leave();
        // the next pack knows nothing of the band, and the next fork shows all, over the night too
        Journey j = picked(h.j);
        j.dawn();
        assertEquals(Journey.Kind.FIGHT, j.ahead().kind());
        assertTrue(j.ahead().unseen());
        assertEquals(List.of(Met.SEEN, Met.AMBUSH), j.ahead().may());
        j.arrive(Met.SEEN, -1, -1);
        win(j);
        j = picked(j);
        j.arrive();
        assertTrue(j.fork().shown());
    }

    @Test
    void theLongWayUpMakesTheBandLateAtItsFire() {
        Here a = place("ruin", "coop"), b = place("ruin", "coop");
        a.j.wayUp(false);
        b.j.wayUp(true);
        for (Here h : List.of(a, b)) {
            h.j.party().forEach(u -> u.hp = u.maxHp / 2);
            h.j.leave();
        }
        // the ruin is day 1's last stop: the dusk mends half of what is lacking, or a quarter
        Journey ja = picked(a.j), jb = picked(b.j);
        assertEquals(Journey.Step.NIGHT, ja.step());
        assertTrue(ja.party().get(TANK).hp > jb.party().get(TANK).hp, ja.party().get(TANK).hp + " against " + jb.party().get(TANK).hp);
    }

    // ---- the Singing Stones, the Lantern Fox

    @Test
    void onlyTheThreeOldPlacesAreDealtWithoutTheKey() {
        for (long seed = 1; seed < 60; seed++) {
            Here h = journey("coop", seed);
            h.j.jump(1, 1, 3);
            if (h.j.ahead().kind() == Journey.Kind.PLACE) assertTrue(List.of("camp", "seam", "ruin").contains(h.j.ahead().id()), h.j.ahead().id());
        }
    }

    @Test
    void theStonesAreSungBackOneTuneAfterTheOther() {
        Here h = since("stones");
        assertFalse(h.j.place().mayStrike(), "the dead lie under the ring");
        assertFalse(h.j.place().choosesWay());
        assertThrows(IllegalArgumentException.class, () -> h.j.touch("four", MAGE), "one tune after the other");
        int g = gold(h);
        h.j.touch("three", MAGE);
        assertEquals(g + 8, gold(h));
        List<Integer> hp = h.j.party().stream().map(u -> u.hp).toList();
        Journey.Told t = h.j.slip(MAGE);
        assertEquals(1, h.j.place().meter());
        assertEquals(hp, h.j.party().stream().map(u -> u.hp).toList(), "a wrong note costs nothing but the hum");
        assertEquals(List.of("That was the wrong stone. One more wakes the dead."), t.lines());
        h.j.touch("four", MAGE);
        g = gold(h);
        h.j.slip(MAGE);
        assertEquals(Met.CAUGHT, h.j.meeting().met());
        for (Unit u : h.j.meeting().foes()) assertTrue(List.of("Zombie", "Skeleton Archer").contains(u.name), u.name);
        win(h.j);
        assertEquals(g + 18, gold(h), "a fight's pay and the gold under the ring; the two tunes that were not sung stay silent");
    }

    @Test
    void whoFallsBehindHasLostTheFox() {
        Here h = since("fox");
        int g = gold(h);
        h.j.touch("root", MAGE);
        h.j.slip(MAGE);
        assertEquals(Journey.Step.PLACE, h.j.step(), "nobody wakes for it");
        assertEquals(g + 8, gold(h), "what it has shown him so far is his");
        assertFalse(h.j.place().things().get(1).may());
        assertThrows(IllegalArgumentException.class, () -> h.j.touch("log", MAGE));
        assertThrows(IllegalStateException.class, () -> h.j.slip(MAGE));
        h.j.leave();
        assertEquals(Journey.Step.NIGHT, picked(h.j).step());
    }

    @Test
    void theDenIsWonNotFound() {
        Here h = since("fox");
        for (String t : List.of("root", "log", "bush")) h.j.touch(t, MAGE);
        assertFalse(h.j.place().mayStrike());
        assertTrue(h.j.place().things().get(3).touch().startsWith("Wolves live in here, and they are awake."), h.j.place().things().get(3).touch());
        int g = gold(h);
        h.j.touch("den", MAGE);
        assertEquals(Met.SEEN, h.j.meeting().met(), "they are awake, and see him come");
        assertEquals(List.of("Wolf", "Wolf", "Wolf"), h.j.meeting().foes().stream().map(u -> u.name).toList());
        read(h.j.k, h.j);                               // saved at the mouth of the den it is the same fight
        win(h.j);
        assertTrue(gold(h) >= g + 30, "a fight's pay and what lay there: " + gold(h) + " after " + g);
    }

    /** Past any pick, by the simulated player. */
    private static Journey picked(Journey j) {
        SimTraveller t = new SimTraveller(j.k, D);
        while (j.step() == Journey.Step.PICK) j = t.step(j);
        return j;
    }

    // ---- a cart, a shrine

    private static Here way(Journey.Kind kind) {
        Here h = find("coop", 1, 1, 2, j -> {
            j.arrive();
            return j.fork().ways().stream().anyMatch(w -> w.kind() == kind);
        });
        int i = 0;
        while (h.j.fork().ways().get(i).kind() != kind) i++;
        h.j.take(i);
        assertEquals(kind, h.j.ahead().kind());
        h.j.arrive();
        return h;
    }

    @Test
    void theCartSellsFortyPercentCheaper() {
        Here h = way(Journey.Kind.TRADER);
        assertEquals("Not enough gold", h.j.sells(Journey.Ware.POTION));
        h.j.word(Word.of("gold", 100), -1, -1);
        int before = gold(h);
        int cost = Stats.round(h.j.n("P_POTION") * 0.6);
        assertEquals(cost, h.j.price(Journey.Ware.POTION));
        h.j.touch("potion", TANK);
        assertEquals(before - cost, gold(h));
        assertEquals(1, h.j.purse().potions());
        h.j.touch("redraw", TANK);
        assertEquals(1, h.j.purse().redraws());
        h.j.leave();
        assertEquals(2, h.j.where().passed());
    }

    @Test
    void theShrineIsKneltAtOrRobbedOnce() {
        Here h = way(Journey.Kind.SHRINE);
        p(h, TANK).hp = 30;
        int lack = p(h, TANK).maxHp - 30;
        String said = h.j.place().things().get(0).touch();
        Journey.Told t = h.j.touch("kneel", TANK);
        int got = t.changes().stream().filter(c -> c.what() == Journey.What.HEALTH).mapToInt(c -> c.to() - c.from()).sum();
        assertEquals("You get " + got + " health back between you.", said);
        assertEquals(List.of(said), t.lines());
        assertEquals(30 + Math.min(lack, Stats.round(h.j.n("SHRINE") * p(h, TANK).maxHp)), p(h, TANK).hp);
        assertThrows(IllegalArgumentException.class, () -> h.j.touch("bowl", TANK));
        Here o = way(Journey.Kind.SHRINE);
        int g = gold(o), dice = o.j.purse().dice();
        o.j.touch("bowl", TANK);
        assertEquals(List.of(g + 20, dice + 1), List.of(gold(o), o.j.purse().dice()));
    }

    // ---- an event

    /** What an answer says before it is taken is what it does, in this hero's own numbers. */
    @Test
    void anAnswerSaysWhatItDoes() {
        Here h = find("coop", 1, 3, 1, j -> "cart".equals(j.ahead().id()));
        h.j.arrive();
        Journey.Answer heave = h.j.event().answers().get(0);
        int best = heave.best(), lose = Stats.round(0.15 * p(h, best).maxHp), mage = Stats.round(0.15 * p(h, MAGE).maxHp);
        assertTrue(heave.fits().contains(best), "one of the strong heaves");
        assertEquals("Roll 10 or more: you get 30 gold. Lower: the " + p(h, best).name + " loses " + lose + " health. The next enemies lie in wait and strike first.", heave.does());
        assertTrue(heave.more().contains("The Tank and the Warrior roll two dice and keep the better."), heave.more().toString());
        assertTrue(h.j.does(0, MAGE).contains("the Mage loses " + mage + " health"), h.j.does(0, MAGE));
        assertTrue(h.j.more(0, MAGE).get(3).startsWith("Somebody else may help: 1 to 4 more on the die"), h.j.more(0, MAGE).toString());
        int was = p(h, MAGE).hp;
        h.dice.d20(2);
        Journey.Told t = h.j.answer(0, MAGE, -1);
        assertEquals("miss", t.die().degree());
        assertEquals(was - mage, p(h, MAGE).hp);
        assertTrue(String.join(" ", t.lines()).startsWith("It goes badly. The Mage loses " + mage + " health. The next enemies lie in wait and strike first."), t.lines().toString());
    }

    // ---- the night

    private static Here night() {
        Here h = journey("coop", 5);
        h.j.jumpNight(1, 1);
        assertEquals(Journey.Step.NIGHT, h.j.step());
        assertEquals(6, h.j.night().stations().size());
        return h;
    }

    /** The day is over: the line says so and where to go; at the fire the next one says what a hero may do; then where dawn is. */
    @Test
    void theNightSaysWhereToGoAndWhatToDo() {
        Here h = place("camp", "coop");
        p(h, TANK).hp -= 20;
        Journey.Told t = h.j.leave();
        assertEquals("Night falls. The fire is lit up ahead: go to it.", t.lines().get(0));
        assertEquals("It gives 10 health back between you. You reach level 2.", t.lines().get(1));
        Journey j = picked(h.j);
        assertEquals(t.lines().get(0), j.night().way());
        assertEquals("Each hero does one thing before dawn: sleep, or one of these.", j.todo());
        for (int s = 0; s < 4; s++) j.sleep(s);
        assertEquals("Everyone has a task. Take the road out: it is dawn.", j.todo());
        for (Journey.Station s : j.night().stations()) assertEquals("Everyone has a task tonight", s.why());
        j.dawn();
        assertTrue(j.todo().startsWith("Enemies ahead") || j.ahead().hidden(), j.todo());
    }

    @Test
    void whoSleepsMendsAndHasAFlipMore() {
        Here h = night();
        p(h, MAGE).hp = 7;
        int flips = p(h, MAGE).flips;
        h.j.sleep(MAGE);
        assertEquals(p(h, MAGE).maxHp, p(h, MAGE).hp);
        assertEquals(flips + 1, p(h, MAGE).flips);
        assertThrows(IllegalArgumentException.class, () -> h.j.sleep(MAGE), "one thing a night");
    }

    @Test
    void whoWorksDoesNotMendAndTheRestSleepAtDawn() {
        Here h = night();
        for (Unit u : h.j.party()) u.hp = 9;
        h.j.send(TANK, Journey.Task.SCOUT);
        assertThrows(IllegalArgumentException.class, () -> h.j.send(WARRIOR, Journey.Task.SCOUT), "one hero a station");
        int dice = h.j.purse().dice();
        h.j.dawn();
        assertEquals(9, p(h, TANK).hp);
        for (int s : new int[]{WARRIOR, MAGE, HEALER}) assertEquals(p(h, s).maxHp, p(h, s).hp);
        assertEquals(dice + 1, h.j.purse().dice(), "nobody watched: the road gains a die");
        // scouted: the first pack is met unseen, and the day's fork shows all
        assertTrue(h.j.ahead().unseen());
        h.j.arrive(Met.AMBUSH, 0, WARRIOR);
        win(h.j);
        Journey j = picked(h.j);
        j.arrive();
        assertTrue(j.fork().shown());
        assertTrue(j.fork().ways().stream().filter(w -> w.kind().pack()).allMatch(w -> w.foes() != null && w.doingLine() != null));
    }

    @Test
    void aWatchKeepsTheRoadsDieAway() {
        Here h = night();
        int dice = h.j.purse().dice();
        h.j.send(TANK, Journey.Task.WATCH);
        h.j.dawn();
        assertEquals(dice, h.j.purse().dice());
    }

    @Test
    void theMealIsAFoodAndMendsAllAfterTheFirstWonFight() {
        Here h = night();
        int food = h.j.purse().food();
        h.j.send(HEALER, Journey.Task.COOK);
        assertEquals(food - 1, h.j.purse().food());
        h.j.dawn();
        for (int fight = 0; fight < 2; fight++) {
            Journey j = fight == 0 ? h.j : to(picked(h.j), 5);
            if (fight == 0) j.arrive(Met.SEEN, -1, -1);
            Fight f = j.fight(null);
            for (Unit u : f.foes) {
                u.hp = u.maxHp = 1;
                u.power = u.magic = 0;
            }
            f.play(new SimPlayer(j.k, D));
            for (Unit u : j.party()) u.hp = 10;
            j.fought(f);
            Unit tank = j.party().get(TANK);
            if (j.step() == Journey.Step.WALK) assertEquals(10 + (fight == 0 ? Stats.round(j.n("COOK") * tank.maxHp) : 0), tank.hp, "fight " + fight);
        }
    }

    @Test
    void aBossLeavesAFeastAndTheMealKeeps() {
        Here h = journey("coop", 6);
        h.j.jumpNight(1, 3);
        h.j.send(TANK, Journey.Task.COOK);
        h.j.dawn();
        h.j.arrive(Met.SEEN, -1, -1);
        win(h.j);
        Journey j = picked(h.j);
        assertEquals(10, j.where().passed());
        j = to(j, 11);
        Fight f = j.fight(null);
        for (Unit u : f.foes) u.hp = u.maxHp = 1;
        f.play(new SimPlayer(j.k, D));
        for (Unit u : j.party()) u.hp = 10;
        j.fought(f);
        assertEquals(10 + Stats.round(j.n("COOK") * j.party().get(TANK).maxHp), j.party().get(TANK).hp);
    }

    @Test
    void withoutFoodThePotStaysCold() {
        Here h = night();
        h.j.run().supplies.food = 0;
        Journey.Station pot = h.j.night().stations().stream().filter(s -> s.task() == Journey.Task.COOK).findFirst().orElseThrow();
        assertFalse(pot.open());
        assertNotNull(pot.why());
        assertThrows(IllegalArgumentException.class, () -> h.j.send(TANK, Journey.Task.COOK));
    }

    @Test
    void sharpenedBladesKeepTheHigherOfTwoOnTheFirstRollOfEveryFightThatDay() {
        Here h = night();
        h.j.send(WARRIOR, Journey.Task.SHARPEN);
        h.j.dawn();
        h.j.arrive(Met.SEEN, -1, -1);
        Fight f = h.j.fight(null);
        assertTrue(f.party.stream().allMatch(u -> u.anthem), "every hero's, whoever sharpened");
        for (Unit u : f.foes) u.hp = u.maxHp = 1;
        f.play(new SimPlayer(h.j.k, D));
        h.j.fought(f);
        // to the day's mini-boss, still sharp; a night later, not
        Journey j = to(h.j, 6);
        assertTrue(read(j.k, j).fight(null).party.get(WARRIOR).anthem);
        win(j);
        j = picked(j);
        assertEquals(Journey.Step.NIGHT, j.step());
        j.dawn();
        j = to(j, 8);
        assertFalse(j.fight(null).party.get(WARRIOR).anthem);
    }

    /** On to the fight at this stop of land 1, every fight before it won by hand. */
    private static Journey to(Journey j, int stop) {
        SimTraveller t = new SimTraveller(j.k, D);
        while (j.step() != Journey.Step.FIGHT || j.where().passed() + 1 < stop) {
            if (j.step() == Journey.Step.FIGHT) win(j);
            else j = t.step(j);
        }
        return j;
    }

    @Test
    void twoWhoTalkTurnADieForEachOtherAllDay() {
        Here h = night();
        h.j.talk(MAGE, HEALER);
        assertEquals(1, h.j.bond(MAGE, HEALER));
        assertEquals(1, h.j.bond(HEALER, MAGE));
        h.j.dawn();
        int mage = p(h, MAGE).flips, warrior = p(h, WARRIOR).flips, more = (int) h.j.n("TALK");
        h.j.arrive(Met.SEEN, -1, -1);
        Fight f = h.j.fight(null);
        assertEquals(mage + more, f.party.get(MAGE).flips);
        assertEquals(warrior, f.party.get(WARRIOR).flips);
        for (Unit u : f.foes) u.hp = u.maxHp = 1;
        f.play(new SimPlayer(h.j.k, D));
        int spent = mage + more - h.j.party().get(MAGE).flips;
        h.j.fought(f);
        assertEquals(Math.min(mage, mage + more - spent), p(h, MAGE).flips, "the friend's flips go first, and do not stay");
    }

    @Test
    void theTrainingPostTakesACardAStepFurther() {
        Here h = find("coop", 1, 3, 1, j -> true);
        Journey j = picked(h.j);
        SimTraveller t = new SimTraveller(j.k, D);
        while (j.step() != Journey.Step.NIGHT || j.lessons().isEmpty()) {
            if (j.step() == Journey.Step.FIGHT) {
                win(j);
                continue;
            }
            j = t.step(j);
        }
        Journey.Lesson l = j.lessons().get(0);
        assertEquals(l.to() - 1, j.run().cards(l.seat()).get(l.card()));
        j.train(l.seat(), l.card());
        assertEquals(l.to(), j.run().cards(l.seat()).get(l.card()));
    }

    // ---- meeting a pack; losing

    /** A mini-boss and a boss stand in sight and see the band come; what makes the next pack blind to it waits for a pack of the road. */
    @Test
    void aBossAlwaysStandsInSight() {
        for (long seed = 1; seed <= 20; seed++) {
            Journey mini = journey("coop", seed).j;
            mini.jump(1, 2, 3);
            mini.word(Word.of("caught", 0), -1, -1);
            mini.sight();
            Journey boss = journey("coop", seed).j;
            boss.jumpNight(1, 3);
            boss.send(TANK, Journey.Task.SCOUT);
            boss.dawn();
            for (Journey j : List.of(mini, boss)) {
                assertEquals(j == mini ? Journey.Kind.MINI : Journey.Kind.BOSS, j.ahead().kind());
                assertEquals(List.of(Met.SEEN), j.ahead().may());
                assertFalse(j.ahead().hidden() || j.ahead().unseen() || j.ahead().foes().isEmpty());
            }
            if (seed > 3) continue;
            boss.arrive(Met.SEEN, -1, -1);
            win(boss);
            boss = picked(boss);
            assertEquals(Journey.Kind.FIGHT, boss.ahead().kind());
            assertTrue(boss.ahead().unseen(), "the scout's word served the next land's first pack");
        }
    }

    @Test
    void anElitePaysAFindAndALesson() {
        Here h = find("coop", 1, 2, 2, j -> {
            j.arrive();
            return j.fork().ways().stream().anyMatch(w -> w.kind() == Journey.Kind.ELITE) && !j.lessons().isEmpty();
        });
        int i = 0;
        while (h.j.fork().ways().get(i).kind() != Journey.Kind.ELITE) i++;
        int g = gold(h);
        h.j.take(i);
        assertTrue(h.j.ahead().foes().stream().anyMatch(u -> u.affix != null));
        h.j.arrive(h.j.ahead().may().get(0), -1, -1);
        win(h.j);
        assertTrue(gold(h) >= g + (int) h.j.n("PAY_ELITE"));
        assertEquals(Journey.Pick.LESSON, h.j.pick());
        Journey.Lesson l = h.j.lessons().get(0);
        h.j.learn(l.seat(), l.card());
        assertEquals(l.to(), h.j.run().cards(l.seat()).get(l.card()));
    }

    @Test
    void whoIsMetHowActsFirst() {
        for (Met met : Met.values()) {
            Here h = journey("coop", 11);
            if (h.j.ahead().hidden()) continue;
            h.j.arrive(met, met == Met.AMBUSH ? 1 : -1, met == Met.AMBUSH ? WARRIOR : -1);
            Fight f = h.j.fight(null);
            assertEquals(met, f.met);
            List<Unit> order = f.orderOf(1);
            if (met != Met.SEEN) assertEquals(met == Met.AMBUSH, order.get(0).side == f.party.get(0).side, met + " " + order);
            assertEquals(met == Met.AMBUSH, f.foes.get(1).stag);
        }
    }

    @Test
    void aLossWakesAtTheLastFireAndTheSecondEndsTheRun() {
        Here h = journey("coop", 3);
        h.j.jumpNight(1, 1);
        h.j.word(Word.of("gold", 40), -1, -1);
        h.j.send(TANK, Journey.Task.WATCH);
        h.j.dawn();
        int food = h.j.purse().food();
        h.j.arrive(Met.SEEN, -1, -1);
        Journey.Told t = lose(h.j);
        assertEquals(List.of("The band falls. You wake at your last fire.", "Lose once more, and the run is over."), t.lines());
        assertEquals(Journey.Step.NIGHT, h.j.step());
        assertEquals(6, h.j.night().stations().stream().filter(s -> s.open() || s.task() == Journey.Task.TRAIN).count(), "every task is there to choose again");
        assertEquals(food, h.j.purse().food());
        assertEquals(0, gold(h), "gold found since the fire was lit is gone with the day");
        for (Unit u : h.j.party()) assertTrue(u.hp > 0);
        assertEquals(0, h.j.lossesLeft());
        h.j.dawn();
        h.j.arrive(Met.SEEN, -1, -1);
        lose(h.j);
        assertEquals(Journey.Step.OVER, h.j.step());
        assertFalse(h.j.end().won());
        assertEquals(2, h.j.end().losses());
        assertNull(h.j.pick());
    }

    @Test
    void aLossBeforeAnyFireWakesAtTheLandsGate() {
        Here h = journey("coop", 4);
        h.j.arrive(Met.SEEN, -1, -1);
        if (h.j.step() == Journey.Step.FIGHT) lose(h.j);
        assertEquals(Journey.Step.WALK, h.j.step());
        assertEquals(0, h.j.where().passed());
    }

    /** The run's first question comes before the journey: a hero that starts in a style keeps it through levels, saves and a loss. */
    @Test
    void aJourneyBeginsFromTheRunsFirstQuestion() {
        Rules k = Rules.before();
        Run run = new Run(k, D, Parties.heroes(D, "coop"), Parties.allies(D, "coop"), new Rng(8), 2);
        Road road = Road.first(run, EnumSet.of(UnitDef.Style.FIRE), 2);
        while (road.step() != Road.Step.DOORS) assertNull(road.pick(road.step() == Road.Step.START ? 1 : 0));
        Journey j = new Journey(road.run(), Set.of());
        assertEquals(UnitDef.Style.FIRE, j.party().get(MAGE).style);
        j.jumpNight(1, 2);
        assertEquals(UnitDef.Style.FIRE, j.party().get(MAGE).style);
        j = read(k, j);
        j.dawn();
        SimTraveller t = new SimTraveller(k, D);
        while (j.step() != Journey.Step.FIGHT) j = t.step(j);
        lose(j);
        assertEquals(UnitDef.Style.FIRE, j.party().get(MAGE).style);
        Journey fresh = new Journey(k, D, Parties.heroes(D, "coop"), Parties.allies(D, "coop"), new Rng(8), 2);
        while (fresh.step() != Journey.Step.FIGHT) fresh = t.step(fresh);
        lose(fresh);
        assertThrows(IllegalArgumentException.class, () -> new Journey(spent(k), Set.of()));
    }

    private static Run spent(Rules k) {
        Run r = new Run(k, D, Parties.heroes(D, "coop"), Parties.allies(D, "coop"), new Rng(1), 2);
        Run.Door[] two = r.doors();
        Fight f = r.enter(two == null ? Run.Door.PLAIN : two[0], null);
        for (Unit u : f.foes) u.hp = u.maxHp = 1;
        f.play(new SimPlayer(k, D));
        r.done(f);
        return r;
    }
}
