package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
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
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.TextLog;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Random;
import org.junit.jupiter.api.Test;

/**
 * Growth's second version in a whole run (Rules.GROWTH 2): a card at every even level, a look again a land, a form after a
 * mini-boss and a boss, a trophy; saved and read back anywhere between two fights.
 */
class GrowthRunTest {
    private static final RulesData D = RulesData.defaults();
    private static final Rules K = grown();

    private static Rules grown() {
        Rules k = Rules.play();
        k.set("GROWTH", 2);
        return k;
    }

    private static Run run(String kind, long seed) {
        return new Run(K, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
    }

    /** What is done with the run before each answer: nothing, or through a file and back. */
    private interface Between {
        Run at(Run run);
    }

    private static Run answered(Run r, SimPlayer sim, Between b) {
        while (r.evolving() != null || r.growthOffer() != null || r.learning() != null) {
            r = b.at(r);
            if (r.evolving() != null) {
                var f = sim.form(r, r.evolving());
                r.takeForm(f.spell(), f.form());
            } else if (r.growthOffer() != null) {
                r.takeCard(sim.card(r, r.growthOffer()));
            } else {
                r.leave(sim.leave(r, r.learning()));
            }
        }
        return b.at(r);
    }

    /** A whole run and everything its fights and picks say. */
    private static Run play(Run r, SimPlayer sim, List<String> log, Between b) {
        while (!r.over()) {
            r = b.at(r);
            r.arrive();
            r = answered(r, sim, b);
            Run.Door[] two = r.doors();
            r = b.at(r);
            Fight f = r.enter(two == null ? Run.Door.PLAIN : sim.door(r, two[0], two[1]), new TextLog(log::add));
            f.play(sim);
            r.done(f);
            r = answered(r, sim, b);
            if (r.resting()) {
                r.rest(r.feast() ? Run.Rest.CAMP : sim.rest(r));
                r = answered(r, sim, b);
                sim.drinks(r);
                r = b.at(r);
                r.walk();
            }
            log.addAll(r.notes());
        }
        return r;
    }

    private static Run again(Run r, List<String> lost) {
        String text = r.toJson().toString();
        Run back = Run.fromJson(K, D, JsonParser.parseString(text).getAsJsonObject(), lost);
        assertEquals(text, back.toJson().toString(), "a run read back writes the same text");
        return back;
    }

    private static boolean ofPicks(String line) {
        return line.startsWith("  ") && (line.contains(" at level ") || line.contains(" becomes ") || line.contains(" wears "));
    }

    /** Through a file and back before every answer: the same fights to the last roll, and nothing lost. */
    @Test
    void aRunReadBackAtEveryQuestionGoesOnTheSame() {
        SimPlayer sim = new SimPlayer(K, D);
        List<String> lost = new ArrayList<>();
        int[] read = {0};
        for (String kind : List.of("coop", "solo", "Ranger+Healer/Bear+Wolf")) {
            for (long seed = 1; seed <= 6; seed++) {
                List<String> a = new ArrayList<>(), b = new ArrayList<>();
                Run one = play(run(kind, seed), sim, a, r -> r);
                Run two = play(run(kind, seed), sim, b, r -> {
                    read[0]++;
                    b.addAll(r.notes());            // what was said is not kept in a save: heard first
                    return again(r, lost);
                });
                assertEquals(a.stream().filter(GrowthRunTest::ofPicks).toList(), b.stream().filter(GrowthRunTest::ofPicks).toList(), kind + ", seed " + seed);
                a.removeIf(GrowthRunTest::ofPicks);     // (heard at other times)
                b.removeIf(GrowthRunTest::ofPicks);
                assertEquals(a, b, kind + ", seed " + seed);
                assertEquals(one.cleared(), two.cleared());
                assertEquals(one.minutes(), two.minutes(), 1e-9);
                for (int s = 0; s < one.heroes.size(); s++) {
                    assertEquals(one.growth().cards(s), two.growth().cards(s), kind + ", seed " + seed + ", seat " + s);
                    assertEquals(one.growth().forms(s), two.growth().forms(s));
                }
            }
        }
        assertEquals(List.of(), lost);
        System.out.println("GrowthRunTest: read back " + read[0] + " times");
    }

    /** People pick what they like: any card, any form, any spell to let go, and look again when they may. The run stands it, and its heroes hold what they took. */
    @Test
    void anyPicksMakeARunThatHolds() {
        int offers = 0, looked = 0, knots = 0, fifth = 0;
        for (long seed = 1; seed <= 24; seed++) {
            Random any = new Random(seed);
            SimPlayer sim = new SimPlayer(K, D);
            Run r = run(seed % 3 == 0 ? "Tank+Warrior+Ranger+Healer" : seed % 3 == 1 ? "coop" : "Mage+Healer/Bear+Owl", seed);
            while (!r.over()) {
                r.arrive();
                while (r.evolving() != null || r.growthOffer() != null || r.learning() != null) {
                    if (r.evolving() != null) {
                        Picks.Evolving e = r.evolving();
                        String spell = e.spells().get(any.nextInt(e.spells().size()));
                        List<String> forms = e.forms().get(spell);
                        assertTrue(forms.size() >= 2, spell + " has " + forms);
                        String form = forms.get(any.nextInt(forms.size()));
                        r.takeForm(spell, form);
                        assertEquals(form, r.growth().forms(e.seat()).get(spell));
                    } else if (r.growthOffer() != null) {
                        Picks.Offer o = r.growthOffer();
                        offers++;
                        assertEquals(3, o.cards().size(), "three cards");
                        assertEquals(3, o.cards().stream().distinct().count(), "three different ones: " + o);
                        assertNull(r.doors(), "no door is drawn while a card waits");
                        Run stuck = r;
                        assertThrows(IllegalStateException.class, () -> stuck.enter(Run.Door.PLAIN, null));
                        if (r.growth().looks() > 0 && any.nextInt(3) == 0) {
                            r.lookAgain();
                            looked++;
                            assertEquals(0, r.growth().looks(), "one look a land");
                            for (String c : r.growthOffer().cards()) assertFalse(o.cards().contains(c), "another card than " + o);
                            assertThrows(IllegalStateException.class, r::lookAgain);
                            continue;
                        }
                        int slot = any.nextInt(3), was = r.growth().cards(o.seat()).getOrDefault(o.cards().get(slot), 0);
                        r.takeCard(slot);
                        assertEquals(was + 1, r.growth().cards(o.seat()).get(o.cards().get(slot)));
                        if (D.growth().card(o.cards().get(slot)).knot()) knots++;
                    } else {
                        Run.Learn l = r.learning();
                        Skill gone = l.options().get(any.nextInt(l.options().size()));
                        fifth++;
                        r.leave(gone);
                        assertFalse(l.member().kit.stream().anyMatch(s -> s.name.equals(gone.name)), gone + " is gone");
                        assertEquals(gone != l.learned(), l.member().kit.stream().anyMatch(s -> s.name.equals(l.learned().name)));
                    }
                }
                Run.Door[] two = r.doors();
                Fight f = r.enter(two == null ? Run.Door.PLAIN : two[any.nextInt(2)], null);
                for (int s = 0; s < r.heroes.size(); s++) holds(r, s);
                f.play(sim);
                r.done(f);
                r.settle(sim);
                if (r.resting()) {
                    r.rest(r.feast() ? Run.Rest.CAMP : sim.rest(r));
                    if (r.evolving() != null || r.growthOffer() != null || r.learning() != null) {
                        assertThrows(IllegalStateException.class, r::walk);
                        r.settle(sim);
                    }
                    r.walk();
                }
            }
        }
        System.out.println("GrowthRunTest: " + offers + " offers, " + looked + " looks again, " + knots + " knots taken, " + fifth + " spells let go");
        assertTrue(looked > 20 && knots > 0 && fifth > 20);
    }

    /** A hero as it goes into a fight wears what its seat took. */
    private static void holds(Run r, int s) {
        Unit u = r.party.get(s);
        assertEquals(r.growth().cards(s), u.grown.taken.cards);
        assertEquals(r.growth().forms(s), u.grown.taken.forms);
        assertTrue(u.kit.size() <= 5 && u.kit.get(0).strike, u.name + " carries " + u.kit);
        for (Skill k : u.kit) assertEquals(r.growth().forms(s).get(k.name), ((Move) k).form);
        for (Map.Entry<String, Integer> c : u.grown.taken.cards.entrySet()) {
            Growth.Card card = D.growth().card(c.getKey());
            assertTrue(c.getValue() <= card.cap && card.cls.equals(u.name));
            assertTrue(u.grown.taken.cards.keySet().containsAll(card.needs), "a knot ties two cards held");
        }
    }

    /** A save of before growth loads and goes on with it from its next level; one with growth loads where it is switched off. Each says so. */
    @Test
    void theOtherKindOfSaveLoads() {
        Rules off = Rules.play();
        SimPlayer sim = new SimPlayer(off, D);
        Run old = new Run(off, D, Parties.heroes(D, "coop"), List.of(), new Rng(4), 2);
        while (old.cleared() < 6) {
            Run.Door[] two = old.doors();
            old.settle(sim);
            Fight f = old.enter(two == null ? Run.Door.PLAIN : two[0], null);
            f.play(sim);
            old.done(f);
            old.settle(sim);
            if (old.resting()) {
                old.rest(old.feast() ? Run.Rest.CAMP : sim.rest(old));
                old.settle(sim);
                old.walk();
            }
        }
        List<String> notes = new ArrayList<>(), log = new ArrayList<>();
        Run now = Run.fromJson(K, D, old.toJson(), notes);
        assertEquals(1, notes.size(), notes.toString());
        assertTrue(notes.get(0).contains("from their next level on"));
        assertEquals(Map.of(), now.growth().cards(0));
        SimPlayer grown = new SimPlayer(K, D);
        now = play(now, grown, log, r -> r);
        assertFalse(now.growth().cards(0).isEmpty(), "it takes cards from there on");

        Run r = play(run("coop", 3), grown, log, x -> x);
        notes.clear();
        Run plain = Run.fromJson(off, D, r.toJson(), notes);
        assertNull(plain.growth());
        assertTrue(notes.toString().contains("without the evolutions"), notes.toString());
    }

    /** What the game no longer has is dropped with a note, and the run goes on. */
    @Test
    void whatIsGoneFromTheGameIsDropped() {
        SimPlayer sim = new SimPlayer(K, D);
        List<String> log = new ArrayList<>(), notes = new ArrayList<>();
        JsonObject[] at = {null};
        play(run("coop", 5), sim, log, r -> {
            if (at[0] == null && r.growthOffer() != null) at[0] = r.toJson();
            return r;
        });
        JsonObject o = at[0], g = o.getAsJsonObject("growth");
        g.getAsJsonObject("taken").add("0", JsonParser.parseString("{\"forms\": {\"Taunt\": \"Old Rag\"}, \"cards\": [{\"id\": \"Old Card\", \"step\": 2},"
                + " {\"id\": \"Goad\", \"step\": 9}], \"trophy\": \"Dodo\"}"));
        g.getAsJsonObject("offer").getAsJsonArray("cards").set(1, new com.google.gson.JsonPrimitive("Old Card"));
        Run back = Run.fromJson(K, D, o, notes);
        assertEquals(3, notes.size(), notes.toString());
        assertEquals(Map.of("Goad", 3), back.growth().cards(0));
        assertEquals(Map.of(), back.growth().forms(0));
        assertNull(back.growth().trophy(0));
        assertNotNull(back.growthOffer());
        assertEquals(2, back.growthOffer().cards().size(), "the two that are left");
        assertTrue(play(back, sim, log, x -> x).over());
    }
}
