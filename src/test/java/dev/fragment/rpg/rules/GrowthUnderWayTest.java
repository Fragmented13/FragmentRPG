package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** The server's switch (world.Switches: /rpg rules growth on, off) turned while a journey or a run is under way: a save is read back under the other rules. */
class GrowthUnderWayTest {
    private static final RulesData D = RulesData.defaults();

    private static Rules rules(int growth) {
        Rules k = Rules.before();
        k.set("GROWTH", growth);
        return k;
    }

    private static Journey turned(Journey j, Rules now, List<String> notes) {
        return Journey.fromJson(now, D, JsonParser.parseString(j.toJson().toString()).getAsJsonObject(), notes);
    }

    private static List<List<String>> bars(Journey j) {
        return j.party().stream().filter(u -> u.hero).map(u -> u.kit.stream().map(s -> s.name).toList()).toList();
    }

    /** From every step a journey can be saved at, the other way round from there to its end. */
    @Test
    void aJourneyGoesOnUnderTheOtherRules() {
        Map<Journey.Step, Integer> from = new EnumMap<>(Journey.Step.class);
        int asked = 0;
        for (int growth : new int[]{0, 2}) {
            for (String kind : List.of("coop", "Ranger/Bear+Wolf+Owl", "solo")) {
                for (long seed = 1; seed <= 16; seed++) {
                    Rules was = rules(growth), now = rules(2 - growth);
                    Journey j = JourneySim.journey(was, D, kind, new Rng(seed), null);
                    SimTraveller t = new SimTraveller(was, D);
                    t.foot = growth == 2 && seed % 2 == 1;          // (turned off in the middle of its picks on foot, too)
                    for (int i = 0; i < 9 * seed && j.step() != Journey.Step.OVER; i++) j = t.step(j);
                    if (j.step() == Journey.Step.OVER) continue;
                    from.merge(j.step(), 1, Integer::sum);
                    List<String> notes = new ArrayList<>();
                    Journey k = turned(j, now, notes);
                    String at = kind + " seed " + seed + ", growth " + growth + " to " + (2 - growth) + " at " + j.step() + ", level " + j.run().level() + ": ";
                    if (k.run().level() == j.run().level()) assertEquals(bars(j), bars(k), at + "each hero keeps the bar its player chose");
                    if (growth == 0) assertTrue(notes.get(0).startsWith("this run began before the cards and evolutions"), at + notes);
                    if (j.step() != Journey.Step.PICK) assertEquals(j.step(), k.stands(), at + "it stands where it stood");
                    try {
                        SimTraveller u = new SimTraveller(now, D);
                        u.foot = growth == 0 && seed % 2 == 0;
                        if (growth == 0) {
                            assertEquals(j.looks() + 1, k.looks(), at + "this land's look beside its torn pages");
                            assertEquals(j.run().level() > 1 || j.step() == Journey.Step.PICK, k.step() == Journey.Step.PICK, at + "asked at once, if anything lies behind it");
                        } else if (j.step() != Journey.Step.PICK) {
                            assertEquals(j.step(), k.step(), at);
                        }
                        if (growth == 0 && k.step() == Journey.Step.PICK && j.step() != Journey.Step.PICK) {
                            while (k.step() == Journey.Step.PICK) k = turned(u.step(k), now, new ArrayList<>());       // (saved between two of its questions too)
                            assertEquals(j.step(), k.step(), at + "on from where it stood");
                            assertEquals(j.where(), k.where(), at);
                            int level = j.run().level(), bigs = 0;
                            for (int s = 0; s < k.party().size(); s++) {
                                if (!k.party().get(s).hero) continue;
                                assertEquals(level / 2, k.run().cards(s).values().stream().mapToInt(x -> x).sum(), at + "a card an even level behind it");
                                int forms = k.run().growth().forms(s).size();
                                assertTrue(s == 0 || forms == bigs, at + "as many forms each");
                                bigs = forms;
                            }
                            asked++;
                        }
                        k = u.play(k);
                    } catch (RuntimeException e) {
                        throw new AssertionError(at + e, e);
                    }
                    assertEquals(Journey.Step.OVER, k.step(), at);
                }
            }
        }
        System.out.println("GrowthUnderWayTest: switched at " + from + "; " + asked + " asked for the road behind them, then on from there");
        assertTrue(from.size() > 5 && asked > 20, from.toString());
    }

    /** The first night evolves a spell and the first mini-boss leaves that level's card (RD.FIRST_FORM): the road behind a journey owes them so. */
    @Test
    void theFirstNightIsOwedAsAForm() {
        int asked = 0;
        for (long seed = 1; seed <= 24; seed++) {
            Rules was = rules(0), now = rules(2);
            now.set("RD.FIRST_FORM", 1);
            Journey j = JourneySim.journey(was, D, "coop", new Rng(seed), null);
            SimTraveller t = new SimTraveller(was, D);
            for (int i = 0; i < 6 * seed && j.step() != Journey.Step.OVER; i++) j = t.step(j);
            if (j.step() == Journey.Step.OVER || j.step() == Journey.Step.PICK) continue;
            Journey k = turned(j, now, new ArrayList<>());
            SimTraveller u = new SimTraveller(now, D);
            u.foot = seed % 2 == 0;                 // (a band on foot is asked for the same, hero by hero)
            while (k.step() == Journey.Step.PICK) k = turned(u.step(k), now, new ArrayList<>());
            int level = j.run().level(), passed = j.where().passed(), bigs = 0;
            for (int i = 0; i < passed; i++) if (i % 10 == 5 || i % 10 == 9) bigs++;            // stops 6 and 10 of a land
            String at = "seed " + seed + ", level " + level + ", " + passed + " stops behind: ";
            assertEquals(j.step(), k.step(), at + "on from where it stood");
            assertEquals(level < 2 ? 0 : level / 2 - 1 + (bigs > 0 ? 1 : 0), k.run().cards(0).values().stream().mapToInt(x -> x).sum(), at + "a card an even level but the first, and the first mini-boss's");
            assertEquals(Math.min(5, level < 2 ? 0 : 1 + Math.max(0, bigs - 1)), k.run().growth().forms(0).size(), at + "the first night's form, and one for each big one but the first");
            if (level > 1) asked++;
            assertEquals(Journey.Step.OVER, u.play(k).step(), at);
        }
        assertTrue(asked > 10, asked + " asked");
    }

    /** Saved at the very question after a mini-boss or a boss: that one counts too; after the last boss there is no form to take. */
    @Test
    void theOneJustBeatenCounts() {
        int seen = 0;
        for (long seed = 1; seed <= 12; seed++) {
            Rules was = rules(0), now = rules(2);
            Journey j = JourneySim.journey(was, D, "coop", new Rng(seed), null);
            SimTraveller t = new SimTraveller(was, D);
            int bigs = 0, passed = -1;
            while (j.step() != Journey.Step.OVER) {
                boolean fight = j.step() == Journey.Step.FIGHT, big = j.stage().kind == Stage.Kind.MINI || j.stage().kind == Stage.Kind.BOSS;
                int at = j.where().passed();
                j = t.step(j);
                boolean asks = j.step() == Journey.Step.PICK && j.where().passed() == at;
                if (!fight || !big || at <= passed || !asks && j.where().passed() <= at) continue;       // (lost, or beaten before a lost fight took the band back)
                passed = at;
                bigs++;
                if (!asks) continue;
                Journey k = turned(j, now, new ArrayList<>());
                SimTraveller u = new SimTraveller(now, D);
                for (int left = 200; k.step() == Journey.Step.PICK && k.where().passed() == at && left > 0; left--) k = u.step(k);
                assertEquals(Math.min(bigs, 5), k.run().growth().forms(0).size(), "seed " + seed + ", stop " + at + ": a form for each big one, the last too");
                seen++;
            }
        }
        System.out.println("GrowthUnderWayTest: switched right after " + seen + " big ones");
        assertTrue(seen > 12, seen + " seen");
    }
}
