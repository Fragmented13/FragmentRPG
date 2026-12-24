package dev.fragment.rpg.foot;

import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;
import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The chart of a journey as it is walked: its places, what became of them, a fall and the way back, a save. */
class ChartTest {
    private static final RulesData DATA = RulesData.defaults();
    private static final Rules K = Rules.play(), HARD = Rules.play();

    static {
        HARD.set("ACT_DMG", 1.5);                           // bands that fall now and then
    }

    private interface At {
        void at(Journey j, Chart c, int fellAt);
    }

    /** A journey charted from its first step to its end; fellAt: where the band last fell, counted through all lands, or -1. */
    private static void walk(Rules k, long seed, At each) {
        SimTraveller t = new SimTraveller(k, DATA);
        Journey[] now = {JourneySim.journey(k, DATA, "coop", new Rng(seed), null)};
        Chart c = new Chart();
        t.told = x -> c.told(now[0], x);
        int was = -1, fell = -1, left = now[0].lossesLeft();
        while (now[0].step() != Journey.Step.OVER) {
            int at = now[0].where().passed();
            if (now[0].lossesLeft() < left) fell = was;
            else if (at > fell) fell = -1;
            left = now[0].lossesLeft();
            was = at;
            c.sees(now[0]);
            each.at(now[0], c, fell);
            now[0] = t.step(now[0]);
        }
    }

    @Test
    void theSheetHasAPlaceForEverythingALandHas() {
        Set<Integer> all = new HashSet<>();
        for (int i = 0; i < Stops.LAND; i++) assertTrue(all.add(Chart.place(i)));
        for (int n = 0; n < 3; n++) assertTrue(all.add(Chart.fire(n)));
        assertEquals(Stops.LAND + 3, all.size());
        assertFalse(all.contains(0), "the gate is nobody's");
        assertEquals(Chart.END, Chart.place(Stops.LAND - 1));
        assertEquals(List.of(4, 8, 12), List.of(Chart.fire(0), Chart.fire(1), Chart.fire(2)));
    }

    /** Who falls wakes at the last fire: what lay between is unknown again, and the place where they fell has its mark until they are past it. */
    @Test
    void aFallIsMarkedAndTheRoadAfterTheFireIsUnknownAgain() {
        int[] falls = new int[2];
        for (long seed = 1; seed <= 25; seed++) walk(HARD, seed, (j, c, fell) -> {
            Chart.Sheet s = c.sheet(j);
            int here = j.where().passed();
            for (int i = 0; i < Stops.LAND; i++) {
                Chart.Place p = s.places().get(Chart.place(i) - 1);
                int stop = (s.land() - 1) * Stops.LAND + i;
                if (stop < here) assertNotNull(p.fate());
                else if (stop == fell) {
                    assertEquals(Chart.Fate.LOST, p.fate(), "they fell here");
                    falls[stop == here ? 0 : 1]++;
                } else assertNull(p.fate(), "nothing has become of it yet");
                if (stop > here) assertTrue(p.piece().equals(Chart.UNKNOWN) || i == Stops.LAND - 1 && p.piece().equals(Chart.BOSS), p.piece());
            }
        });
        System.out.println("ChartTest: sheets with a fall at the stop in hand, and at one farther on: " + falls[0] + ", " + falls[1]);
        assertTrue(falls[0] + falls[1] > 0, "nobody of twenty-five bands ever fell: nothing was tested");
    }

    /** What a stop is said to have brought is what the purse gained there. */
    @Test
    void whatAStopBroughtIsWhatThePurseGained() {
        int[] seen = new int[1];
        for (long n = 1; n <= 30; n++) {
            long seed = n;
            int[] at = {-1}, gold = {0}, falls = {0};
            boolean[] dark = {false};
            walk(K, seed, (j, c, fell) -> {
                int now = j.where().passed();
                if (fell >= 0) falls[0]++;
                if (now > at[0] && at[0] >= 0 && falls[0] == 0 && at[0] % Stops.LAND != Stops.LAND - 1) {
                    Chart.Place p = c.sheet(j).places().get(Chart.place(at[0] % Stops.LAND) - 1);
                    int got = p.got().stream().filter(g -> g.good().equals("gold")).mapToInt(Chart.Got::n).sum(), by = j.purse().gold() - gold[0];
                    if (p.got().size() < 2 || got > 0) assertEquals(Math.max(0, by), got, "seed " + seed + " stop " + at[0] + ": " + p);
                    seen[0]++;
                }
                boolean night = j.step() == Journey.Step.NIGHT || j.step() == Journey.Step.PICK && j.after() == Journey.Step.NIGHT;
                if (now != at[0] || night || dark[0]) gold[0] = j.purse().gold();       // (what is bought at a fire is not the next stop's; a stop's own pay is in by nightfall)
                at[0] = now;
                dark[0] = night;
            });
        }
        assertTrue(seen[0] > 300, seen[0] + " stops");
    }

    /** At a fork all its ways are on the sheet; once one is taken, the others stay beside it. */
    @Test
    void theWaysNotTakenStayOnTheSheet() {
        int[] forks = new int[2];
        walk(K, 3, (j, c, fell) -> {
            Chart.Sheet s = c.sheet(j);
            Chart.Place p = s.places().get(s.to() - 1);
            if (j.step() == Journey.Step.FORK) {
                assertTrue(s.split());
                assertEquals("fork", p.piece());
                assertEquals(j.fork().ways().size(), p.others().size());
                forks[0]++;
            }
            for (Chart.Place q : s.places()) if (q.fate() != null && q.others().size() > 0) {
                assertFalse(q.others().contains(q.piece()), "a way of a fork is never two of a kind: " + q);
                forks[1]++;
            }
        });
        assertTrue(forks[0] >= 6 && forks[1] > forks[0], forks[0] + " forks, " + forks[1]);
    }

    /** At a fire the day behind it still has its name: the clouds over the next one go at dawn. */
    @Test
    void theDayIsOverAtDawnAndNotAtTheFire() {
        int[] nights = new int[1];
        walk(K, 4, (j, c, fell) -> {
            Chart.Sheet s = c.sheet(j);
            if (j.step() == Journey.Step.NIGHT) {
                assertEquals(j.where().day() - 1, s.day());
                assertEquals(Chart.fire(s.day() - 1), s.to());
                nights[0]++;
            } else if (j.step() != Journey.Step.PICK) assertEquals(j.where().day(), s.day());
        });
        assertTrue(nights[0] >= 3);
    }

    @Test
    void whatCannotBeReadIsAnEmptyChart() {
        assertEquals(new Chart().toJson(), Chart.of(null).toJson());
        JsonObject bad = new JsonObject();
        bad.addProperty("stops", "none");
        assertEquals(new Chart().toJson(), Chart.of(bad).toJson());
        // a journey saved before there was a map: what lies behind has no piece, and nothing breaks
        walk(K, 5, (j, c, fell) -> {
            if (j.where().passed() != 5) return;
            Chart late = new Chart();
            late.sees(j);
            Chart.Sheet s = late.sheet(j);
            assertNull(s.places().getFirst().piece());
            assertEquals(Chart.Fate.PAST, s.places().getFirst().fate());
            assertNotNull(Chart.line(j));
        });
    }
}
