package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.sim.Parties;
import dev.fragment.rpg.sim.SimPlayer;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Prompt P2, point 8: a segment's cues fire on the right ticks, in order. The world side plays a segment by asking the
 * schedule once a tick for the cues that are due; here the ticks are simulated at the server's rates, also with a
 * clock that stutters, and every cue of whole fights has to come out once, in order, on the first tick at or after its
 * time.
 */
class CueScheduleTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    /** Every segment of a boss fight, as the stage player writes them. */
    private static List<Segment> fight(long seed) {
        Stage st = Run.plan(K).get(8);
        Rng rng = new Rng(seed);
        List<UnitDef> heroes = Parties.heroes(D, "coop"), allies = Parties.allies(D, "coop");
        List<Unit> party = Run.party(K, heroes, allies, st.level);
        StagePlayer stage = new StagePlayer(K, Actions.defaults(), null);
        Fight f = new Fight(K, party, Run.encounter(K, D, st, rng, heroes.size()), rng, new Supplies(1), stage);
        stage.watch(f.party, f.foes);
        SimPlayer player = new SimPlayer(K, D);
        List<Segment> out = new ArrayList<>();
        while (true) {
            Unit u = f.advance();
            out.add(stage.take());
            if (u == null) return out;
            if (player.sip(f, u)) f.sip();
            f.act(player.order(f, u));
        }
    }

    @Test
    void everyCueFiresOnceInOrderOnTheFirstTickAtOrAfterItsTime() {
        for (int tickMs : new int[]{33, 50}) {
            for (long seed = 1; seed <= 5; seed++) {
                for (Segment seg : fight(seed)) {
                    CueSchedule s = new CueSchedule(seg);
                    List<Cue> got = new ArrayList<>();
                    for (long tick = 0; !s.done(tick * tickMs); tick++) {
                        for (Cue c : s.due(tick * tickMs)) {
                            assertEquals(CueSchedule.tickOf(c.at, tickMs), tick, "the cue " + c + " came on the wrong tick");
                            got.add(c);
                        }
                        assertTrue(tick < 100000, "the segment never ended");
                    }
                    assertEquals(seg.cues, got, "every cue once, in the segment's order");
                }
            }
        }
    }

    @Test
    void aStutteringClockLosesNothingAndRepeatsNothing() {
        Rng jitter = new Rng(9);
        for (Segment seg : fight(3)) {
            CueSchedule s = new CueSchedule(seg);
            List<Cue> got = new ArrayList<>();
            long t = 0;
            while (!s.done(t)) {
                t += (long) (jitter.unit() * 120);              // ticks late, early, or several in one
                long asked = jitter.unit() < 0.1 ? t - 40 : t;    // now and then a clock that reads back
                got.addAll(s.due(asked));
            }
            assertEquals(seg.cues, got);
        }
    }

    @Test
    void theSegmentLastsItsLength() {
        for (Segment seg : fight(2)) {
            CueSchedule s = new CueSchedule(seg);
            s.due(seg.length - 1);
            assertFalse(seg.length > 0 && s.done(seg.length - 1), "done before its length");
            s.due(seg.length);
            assertTrue(s.done(seg.length));
        }
        assertEquals(0, CueSchedule.tickOf(0, 33));
        assertEquals(1, CueSchedule.tickOf(1, 33));
        assertEquals(1, CueSchedule.tickOf(33, 33));
        assertEquals(2, CueSchedule.tickOf(34, 33));
    }
}
