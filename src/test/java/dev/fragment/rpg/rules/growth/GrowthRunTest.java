package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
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
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.Sim;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HexFormat;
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
        Rules k = Rules.before();
        k.set("GROWTH", 2);
        return k;
    }

    private static Run run(String kind, long seed) {
        return new Run(K, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
    }

    /**
     * 160 whole runs of the simulated player, every line of their logs the model's (rules/tools/growth_runs_d20.py): coop and solo on
     * fifty seeds, six other bands on ten. A run that differs is written beside the reports, to be held to the model's.
     */
    @Test
    void wholeRunsPlayAsInTheModel() throws Exception {
        asInTheModel("growth_runs.txt", "run_log_set_d20.py SET=play070 GROWTH=2", (kind, seed, log) -> Sim.runlogSet(K, D, Sim.BEFORE, "GROWTH=2", new long[]{seed}, List.of(kind), log::add));
    }

    /** 80 whole journeys roll by roll, the same way; what the forms and trophies say is put last, as the game asks for a form after the pay. */
    @Test
    void wholeJourneysPlayAsInTheModel() throws Exception {
        asInTheModel("growth_journeys.txt", "run_log_journey_d20.py SET=play070 GROWTH=2 rolls=1", (kind, seed, log) -> {
            List<String> all = new ArrayList<>();
            JourneySim.log(K, D, List.of(seed), List.of(kind), List.of("GROWTH=2"), true, all::add);
            log.addAll(formsLast(all));
        });
    }

    /** The band on foot, asked hero by hero (Journey.first): 21 whole journeys, roll by roll, those the model's _hero_by_hero plays. */
    @Test
    void theBandOnFootIsAskedAsInTheModel() throws Exception {
        Rules k = grown();
        k.set("RD.FIRST_FORM", 1);
        asInTheModel("growth_on_foot.txt", "run_log_journey_d20.py SET=play070 GROWTH=2 RD.FIRST_FORM=1 rolls=1 foot=1", (kind, seed, log) -> {
            List<String> all = new ArrayList<>();
            JourneySim.log(k, D, List.of(seed), List.of(kind), List.of("GROWTH=2", "RD.FIRST_FORM=1"), true, true, all::add);
            log.addAll(picksLast(all));
        });
    }

    /** A log with what the forms and trophies say put last. */
    static List<String> formsLast(List<String> all) {
        return last(all, "  [A-Z][\\w ]*(: .* becomes | wears | places a point: | takes a deep breath ).*");
    }

    /** The same, and with it what is said of the cards: with FIRST_FORM the first mini-boss leaves some, and the game asks for them after the pay as well. */
    static List<String> picksLast(List<String> all) {
        return last(all, "  [A-Z][\\w ]*(: .* becomes | wears | places a point: | takes a deep breath ).*|  [A-Z][\\w ]* at level \\d+: .*, (takes .* \\d|looks again)");
    }

    private static List<String> last(List<String> all, String what) {
        java.util.regex.Pattern p = java.util.regex.Pattern.compile(what);
        List<String> out = new ArrayList<>(all.size()), last = new ArrayList<>();
        for (String x : all) (p.matcher(x).matches() ? last : out).add(x);
        out.addAll(last);
        return out;
    }

    interface Played {
        void play(String kind, long seed, List<String> log);
    }

    static void asInTheModel(String file, String tool, Played by) throws Exception {
        List<String> bad = new ArrayList<>();
        int lines = 0;
        for (String want : Fixtures.lines("rules", "results", "d20", file)) {
            String[] w = want.split(" ", 5);
            List<String> log = new ArrayList<>();
            by.play(w[0], Long.parseLong(w[1]), log);
            lines += log.size();
            byte[] sum = MessageDigest.getInstance("SHA-256").digest(String.join("\n", log).getBytes(StandardCharsets.UTF_8));
            String hash = HexFormat.of().formatHex(sum).substring(0, 16);
            if (log.size() == Integer.parseInt(w[2]) && hash.equals(w[3])) continue;
            Path f = Files.write(Files.createDirectories(Fixtures.root().resolve("target")).resolve(file.replace(".txt", "_") + w[0].replaceAll("[^A-Za-z]", "_") + "_" + w[1] + ".txt"), log);
            bad.add(want + "\n    here " + log.size() + " " + hash + ", written to " + f + "; the model's: python3 rules/tools/" + tool + " seeds=" + w[1] + " parties=" + w[0]);
        }
        assertTrue(bad.isEmpty(), bad.size() + " runs differ:\n  " + String.join("\n  ", bad.subList(0, Math.min(5, bad.size()))));
        System.out.println("GrowthRunTest: " + file + " played as in the model, " + lines + " lines");
    }

    /** Offers to 600 heroes made by lot: the deal, two looks again, the wait for a knot, the simulated player's pick: draw for draw. */
    @Test
    void offersAreDealtAsInTheModel() {
        int none = 0, again = 0;
        for (String line : Fixtures.lines("rules", "results", "d20", "growth_offers.jsonl")) {
            JsonObject o = JsonParser.parseString(line).getAsJsonObject();
            int lv = o.get("lv").getAsInt();
            Unit u = Unit.hero(K, D.hero(o.get("cls").getAsString()), lv - 1);
            Rng rng = new Rng(o.get("seed").getAsLong());
            Picks p = new Picks(K, D.growth(), rng, () -> List.of(u));
            JsonObject t = new JsonObject(), all = new JsonObject(), w = new JsonObject(), save = new JsonObject();
            t.add("forms", o.get("forms"));
            JsonArray cards = new JsonArray();
            for (JsonElement c : o.getAsJsonArray("cards")) {
                JsonObject x = new JsonObject();
                x.add("id", c.getAsJsonArray().get(0));
                x.add("step", c.getAsJsonArray().get(1));
                cards.add(x);
            }
            t.add("cards", cards);
            all.add("0", t);
            w.add("0", o.get("wait"));
            save.add("taken", all);
            save.add("knotWait", w);
            save.addProperty("looks", 2);
            List<String> lost = new ArrayList<>();
            p.read(save, lost);
            assertTrue(lost.isEmpty(), lost.toString());
            p.dress(u, 0);
            p.levels(lv - 1, lv);
            JsonArray deals = o.getAsJsonArray("deals");
            for (int i = 0; i < deals.size(); i++) {
                if (i > 0) {
                    p.lookAgain();
                    again++;
                }
                JsonArray d = deals.get(i).getAsJsonArray();
                List<String> want = Move.words(d.get(0));
                assertEquals(want, p.offer() == null ? List.of() : p.offer().cards(), line);
                assertEquals(d.get(1).getAsInt(), p.knotWait(0), line);
            }
            if (!o.has("takes")) {
                assertNull(p.offer(), line);
                none++;
                continue;
            }
            assertEquals(o.get("takes").getAsString(), p.offer().cards().get(new Weigh(K, D).card(p, p.offer(), rng)), line);
        }
        System.out.println("GrowthRunTest: offers as in the model, " + again + " looks again, " + none + " heroes with nothing left to take");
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
        if (r.resting()) {              // (read from a save at a camp's level)
            r = answered(r, sim, b);
            r.walk();
        }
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

    private static void same(List<String> a, List<String> b, String where) {
        for (int i = 0; i < Math.max(a.size(), b.size()); i++) {
            String x = i < a.size() ? a.get(i) : "(over)", y = i < b.size() ? b.get(i) : "(over)";
            if (!x.equals(y)) throw new AssertionError(where + ", line " + (i + 1) + ":\n  " + String.join("\n  ", a.subList(Math.max(0, i - 4), Math.min(a.size(), i + 1))) + "\n and read back\n  " + y);
        }
    }

    private static boolean ofPicks(String line) {
        return line.startsWith("  ") && !line.startsWith("   ") && (line.contains(" at level ") || line.contains(" becomes ") || line.contains(" wears "));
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
                List<String> pa = a.stream().filter(GrowthRunTest::ofPicks).toList(), pb = b.stream().filter(GrowthRunTest::ofPicks).toList();
                a.removeAll(pa);                // (what the picks say is heard at other times)
                b.removeAll(pb);
                same(a, b, kind + ", seed " + seed);
                same(pa, pb, kind + ", seed " + seed + ", the picks");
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
        Rules off = Rules.before();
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
