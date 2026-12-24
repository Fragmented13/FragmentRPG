package dev.fragment.rpg.stage;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** What flies from one body to another (Dec 21): when each leaves and lands, its way, its tail, and a body that moves or goes meanwhile. */
class MotesTest {
    private static final double[] HERE = {-4, 0.5, 1.1}, THERE = {4, -1, 0.9};

    @Test
    void soManyLeaveOneAfterAnotherAndEachLandsOnce() {
        Motes m = Motes.load();
        Motes.Look light = m.looks().get("light");
        int[] landed = {0};
        assertTrue(m.send("light", HERE, THERE, 3, 0, 1000, () -> landed[0]++));
        assertFalse(m.send("no such thing", HERE, THERE, 1, 0, 0, null));
        long last = 1000 + m.last("light", 3, 0);
        assertEquals(1000 + 2L * light.gap() + light.ms(), last);
        assertEquals(1, heads(m, 1000).size(), "the first leaves at once");
        assertEquals(3, heads(m, 1000 + 2L * light.gap()).size());
        for (long t = 1000; t < last; t += 33) m.at(t, who -> (double[]) who);
        assertEquals(2, landed[0], "the third is still on its way");
        for (int i = 0; i < 3; i++) m.at(last + i, who -> (double[]) who);
        assertEquals(3, landed[0], "each lands once");
        assertTrue(m.any());
        assertTrue(m.at(last + light.off(), who -> (double[]) who).isEmpty() && !m.any(), "and nothing is left in the air");
    }

    private static List<Motes.Spot> heads(Motes m, long t) {
        return m.at(t, who -> (double[]) who).stream().filter(s -> s.behind() == 0).toList();
    }

    @Test
    void itLeavesOneBodyAndLandsOnTheOtherOverAnArcWithItsTailBehindIt() {
        Motes m = Motes.load();
        for (Motes.Look l : m.looks().values()) {
            m.clear();
            m.send(l.word(), HERE, THERE, 1, 0, 0, null);
            double[] at = heads(m, 0).get(0).at();
            for (int i = 0; i < 3; i++) assertEquals(HERE[i], at[i], 1e-9, l.word() + " starts in the one");
            double before = -99, high = 0;
            for (long t = 0; t <= l.ms(); t += 10) {
                double[] p = heads(m, t).get(0).at();
                assertTrue(p[0] >= before - 0.12, l.word() + " goes on toward the other");
                before = p[0];
                high = Math.max(high, p[2]);
                for (Motes.Spot s : m.at(t, who -> (double[]) who)) {
                    if (s.behind() == 0) continue;
                    assertTrue(s.at()[0] <= p[0] + 0.12 && s.size() < 1 && s.size() > 0.2, l.word() + "'s tail follows, smaller");
                }
            }
            assertTrue(high > 1.1 + 0.5 * l.arc(), l.word() + " rises over the straight way: " + high);
            double[] end = heads(m, l.ms()).get(0).at();
            for (int i = 0; i < 3; i++) assertEquals(THERE[i], end[i], 1e-9, l.word() + " lands in the other");
            assertTrue(heads(m, l.ms()).get(0).landed());
            assertTrue(l.ms() >= 250 && l.ms() <= 900 && l.tail() <= 6, l.word() + " is quick, and few enough to draw");
        }
    }

    @Test
    void itLandsWhereTheBodyIsThenAndWhereItWasIfItIsGone() {
        Motes m = Motes.load();
        Object from = new Object(), to = new Object();
        double[] place = THERE.clone();
        boolean[] there = {true};
        Motes.Where where = who -> who == from ? HERE : there[0] ? place : null;
        m.send("blood", from, to, 1, 500, 0, null);
        m.at(0, where);
        place[0] = 6;                                               // it was thrown back while the drop was in the air
        assertEquals(6, m.at(500, where).get(0).at()[0], 1e-9);
        m.clear();
        m.send("blood", from, to, 1, 500, 1000, null);
        m.at(1100, where);
        there[0] = false;                                           // it fell
        assertEquals(6, m.at(1500, where).get(0).at()[0], 1e-9);
        m.clear();
        m.send("blood", from, to, 1, 500, 2000, null);              // and nothing leaves for a body that is not there
        assertTrue(m.at(2100, where).isEmpty() && !m.any());
    }
}
