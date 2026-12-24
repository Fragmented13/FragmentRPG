package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;

import java.util.ArrayList;
import java.util.List;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/**
 * The lands' own enemies play since 0.8.3, and journeys were saved before that (Angel's of Dec 23, at the beginning of the second land): such a one is
 * read back, stands where it stood with what the band had, and goes on to its end among the new ones.
 */
class FoesUnderWayTest {
    private static final RulesData D = RulesData.defaults();
    /** The numbers of the set that 0.8.0 to 0.8.2 played (the model's play082) where today's are others. */
    private static final Object[][] WAS = {{"MINIBOSS.hp", 2.25}, {"MINIBOSS.enrage", 0.0}, {"BOSS.hp", 3.6}, {"BOSS.enrage", 0.5}, {"BLOAT", 3}};

    @Test
    void aJourneySavedAmongTheOldOnesGoesOnAmongTheNew() {
        Rules was = Rules.play(), now = Rules.play();
        for (Object[] w : WAS) was.set((String) w[0], ((Number) w[1]).doubleValue());
        now.lay("foes");
        assertEquals("0 2", was.FOES + " " + now.FOES);
        TreeSet<String> met = new TreeSet<>();
        int turned = 0;
        for (long seed = 1; seed <= 24; seed++) {
            Journey j = JourneySim.journey(was, D, "coop", new Rng(seed), null);
            SimTraveller t = new SimTraveller(was, D);
            int stop = seed % 3 == 0 ? 10 : (int) (seed * 7 % 27);                // the beginning of the second land, and anywhere
            while (j.step() != Journey.Step.OVER && (j.where().passed() < stop || j.step() == Journey.Step.PICK)) j = t.step(j);
            if (j.step() == Journey.Step.OVER) continue;
            String at = "seed " + seed + " at " + j.where() + ", " + j.step() + ": ";
            Journey k = Journey.fromJson(now, D, JsonParser.parseString(j.toJson().toString()).getAsJsonObject(), new ArrayList<>());
            assertEquals(j.where(), k.where(), at);
            assertEquals(j.step(), k.step(), at);
            for (int s = 0; s < j.party().size(); s++) {
                assertEquals(j.party().get(s).kit.stream().map(x -> x.name).toList(), k.party().get(s).kit.stream().map(x -> x.name).toList(), at);
                assertEquals(j.run().cards(s), k.run().cards(s), at);
                assertEquals(j.party().get(s).hp, k.party().get(s).hp, at);
            }
            turned++;
            SimTraveller u = new SimTraveller(now, D);
            u.seat = (m, p) -> {
                for (Unit f : m.foes()) met.add(f.name);
                return p;
            };
            try {
                k = u.play(k);
            } catch (RuntimeException e) {
                throw new AssertionError(at + e, e);
            }
            assertEquals(Journey.Step.OVER, k.step(), at);
        }
        assertTrue(turned >= 20, turned + " journeys were still under way");
        assertTrue(met.containsAll(List.of("Goblin Scrapper", "Goblin Lobber", "Goblin Miner", "Magma Toad", "Feastmaster")), "met: " + met);
    }
}
