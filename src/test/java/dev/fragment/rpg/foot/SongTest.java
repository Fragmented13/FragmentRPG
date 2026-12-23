package dev.fragment.rpg.foot;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/** The Singing Stones without a world: what is sung, what a step counts for, and that nobody is hurried. */
class SongTest {
    private static final double DT = 1 / 30.0;

    /** Stands still for so long on a plate (or none, or the round one) and gives what came of it. */
    private static List<Song.Out> stand(Song s, double seconds, int plate, boolean round) {
        List<Song.Out> out = new ArrayList<>();
        for (int i = 0; i < Math.round(seconds / DT); i++) {
            Song.Out o = s.tick(DT, plate, round);
            if (o != Song.Out.NOTHING) out.add(o);
        }
        return out;
    }

    /** Hears the tune from the round plate: the stones in their order. */
    private static List<Integer> hear(Song s) {
        List<Integer> sung = new ArrayList<>();
        for (Song.Out o : stand(s, 9, -1, true)) if (o.sings() >= 0) sung.add(o.sings());
        assertEquals(Song.State.HIS, s.state());
        return sung;
    }

    private static Song.Out step(Song s, int plate) {
        stand(s, 0.4, -1, false);
        List<Song.Out> out = stand(s, 0.3, plate, false);
        assertEquals(1, out.size(), "one step counts once");
        assertEquals(plate, out.getFirst().steps());
        return out.getFirst();
    }

    @Test
    void eachTuneIsTheLastOneAndANoteMore() {
        for (long seed = 1; seed <= 200; seed++) {
            Song s = new Song(seed);
            List<Integer> before = List.of();
            for (int n = 3; n <= 6; n++) {
                s.of(n);
                assertEquals(Song.State.REST, s.state());
                assertTrue(stand(s, 3, -1, false).isEmpty(), "nobody stands on the round plate, nobody sings");
                List<Integer> sung = hear(s);
                assertEquals(n, sung.size());
                assertEquals(before, sung.subList(0, before.size()), "the same tune, a note longer");
                for (int i = 1; i < n; i++) assertNotEquals(sung.get(i - 1), sung.get(i), "a step is always a step to another plate");
                if (n == 3) assertEquals(3, sung.stream().distinct().count());
                before = sung;
                for (int i = 0; i < n; i++) {
                    assertEquals(sung.get(i), s.wants());
                    Song.Out o = step(s, sung.get(i));
                    assertTrue(o.right() && !o.wrong());
                    assertEquals(i == n - 1, o.whole());
                }
            }
        }
    }

    @Test
    void theNotesComeOneByOneNeverTooFast() {
        Song s = new Song(7);
        s.of(6);
        double t = 0, last = -1;
        int n = 0;
        while (s.state() != Song.State.HIS) {
            Song.Out o = s.tick(DT, -1, true);
            t += DT;
            if (o.sings() < 0) continue;
            if (last < 0) assertTrue(t > 0.6 && t < 1.1, "he has a moment to look up: " + t);
            else assertTrue(t - last > 0.6 && t - last < 0.85, "note " + n + " after " + (t - last));
            last = t;
            n++;
        }
        assertEquals(6, n);
        assertTrue(t < 6.5, "six notes are sung in " + t + " s");
    }

    @Test
    void aWrongPlateIsToldAndTheTuneIsHeardAgain() {
        Song s = new Song(3);
        s.of(3);
        List<Integer> sung = hear(s);
        step(s, sung.get(0));
        int wrong = 0;
        while (wrong == sung.get(0) || wrong == sung.get(1)) wrong++;
        Song.Out o = step(s, wrong);
        assertTrue(o.wrong() && !o.right());
        s.again();
        assertFalse(step(s, sung.get(1)).wrong(), "until he has heard it again nothing is asked of him");
        assertEquals(sung, hear(s));
        assertTrue(step(s, sung.get(0)).right());
    }

    @Test
    void aCornerOfAPlateIsNoStepAndThePlateHeIsOnNoneEither() {
        Song s = new Song(3);
        s.of(3);
        List<Integer> sung = hear(s);
        assertTrue(stand(s, 0.09, (sung.get(0) + 1) % 5, false).isEmpty(), "three ticks over a corner");
        assertTrue(step(s, sung.get(0)).right());
        Song.Out back = step(s, sung.get(0));
        assertFalse(back.wrong() || back.right(), "off it and on again is neither");
        assertTrue(step(s, sung.get(1)).right());
    }

    @Test
    void theRoundPlateSingsAgainWheneverHeComesBackToIt() {
        Song s = new Song(11);
        s.of(4);
        List<Integer> sung = hear(s);
        assertTrue(stand(s, 5, -1, true).isEmpty(), "who stays on it is not sung at for ever");
        step(s, sung.get(0));
        assertEquals(sung, hear(s));
        assertEquals(0, s.walked(), "and he begins from the first note");
    }
}
