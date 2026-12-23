package dev.fragment.rpg.foot;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/** The Lantern Fox without a world: who keeps up is shown everything, who does not has lost it, and nobody is hurried between two legs. */
class ChaseTest {
    private static final double DT = 1 / 30.0;

    /** Four legs of 24 blocks each, each beginning five blocks past the last one's end. */
    private static List<List<Trailing.Point>> legs() {
        List<List<Trailing.Point>> out = new ArrayList<>();
        for (int l = 0; l < 4; l++) {
            List<Trailing.Point> way = new ArrayList<>();
            for (int k = 0; k <= 12; k++) way.add(new Trailing.Point(29 * l + 2 * k, 10 + Math.max(0, 3 - Math.abs(k - 6)), k % 2));
            out.add(way);
        }
        return out;
    }

    /** One who runs after it at a pace; at the end of a leg he takes a rest first. Gives what was said, and how long it took. */
    private static List<Chase.Said> follow(Chase c, double pace, double rest, double[] time) {
        List<Chase.Said> said = new ArrayList<>();
        double x = -12, z = 0, tired = 0;
        for (int i = 0; i < 30 * 240 && c.state() != Chase.State.IN && c.state() != Chase.State.GONE; i++) {
            Chase.Said s = c.tick(DT, x, c.y, z);
            time[0] += DT;
            if (s != Chase.Said.NOTHING) said.add(s);
            if (s == Chase.Said.GIVES) tired = rest;
            tired -= DT;
            double d = c.off(x, z);
            if (tired > 0 || d < 1.2) continue;
            x += (c.x - x) / d * pace * DT;
            z += (c.z - z) / d * pace * DT;
        }
        return said;
    }

    @Test
    void whoKeepsUpIsShownEverything() {
        for (double pace : new double[]{5.2, 5.6, 7}) {
            Chase c = new Chase(legs());
            double[] t = {0};
            List<Chase.Said> said = follow(c, pace, 0, t);
            assertEquals(3, said.stream().filter(s -> s == Chase.Said.GIVES).count(), pace + ": " + said);
            assertEquals(Chase.Said.IN, said.getLast());
            assertEquals(4, said.stream().filter(s -> s == Chase.Said.OFF).count());
            assertTrue(t[0] > 20 && t[0] < 60, "a minute at the most: " + t[0]);
        }
    }

    @Test
    void itWaitsAsLongAsHeLikesBetweenTwoLegs() {
        Chase c = new Chase(legs());
        assertEquals(Chase.Said.IN, follow(c, 6, 25, new double[1]).getLast());
        Chase still = new Chase(legs());
        for (int i = 0; i < 30 * 60; i++) assertEquals(Chase.Said.NOTHING, still.tick(DT, -12, 10, 0), "nobody comes near: it sits");
        assertEquals(Chase.State.SITS, still.state());
    }

    @Test
    void whoStandsStillHasLostIt() {
        Chase c = new Chase(legs());
        List<Chase.Said> said = new ArrayList<>();
        double t = 0;
        while (c.state() != Chase.State.GONE) {
            Chase.Said s = c.tick(DT, -3, 10, 0);
            if (s != Chase.Said.NOTHING) said.add(s);
            t += DT;
            assertTrue(t < 30);
        }
        assertEquals(List.of(Chase.Said.OFF, Chase.Said.LOOKS, Chase.Said.GONE), said);
        assertTrue(t > 11, "it goes slower for who is far behind, and looks round for him: " + t);
        assertEquals(Chase.Said.NOTHING, c.tick(DT, c.x, c.y, c.z), "and that is that");
    }

    @Test
    void underItIsNotNear() {
        Chase c = new Chase(legs());
        c.at(1);
        assertEquals(1, c.leg());
        assertEquals(Chase.Said.NOTHING, c.tick(DT, c.x, c.y - 4, c.z), "he stands under the bridge it sits on");
        assertEquals(Chase.Said.OFF, c.tick(DT, c.x + 2, c.y - 1, c.z));
    }

    @Test
    void itsWayIsWalkedWhole() {
        Chase c = new Chase(legs());
        double high = 0;
        c.tick(DT, c.x, c.y, c.z);
        while (c.state() == Chase.State.RUNS) {
            double x = c.x, z = c.z, y = c.y;
            c.tick(DT, c.x - 2, c.y, c.z);
            assertTrue(Math.hypot(c.x - x, c.z - z) < 0.2 && Math.abs(c.y - y) < 0.2, "never a jump");
            high = Math.max(high, c.y);
        }
        assertTrue(high > 12.8, "over the top of it: " + high);
        assertEquals(24, c.x, 0.05);
        assertTrue(c.run > 26);
    }
}
