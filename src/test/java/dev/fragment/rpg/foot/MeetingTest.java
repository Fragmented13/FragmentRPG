package dev.fragment.rpg.foot;

import dev.fragment.rpg.foot.Meeting.Act;
import dev.fragment.rpg.foot.Meeting.Do;
import dev.fragment.rpg.foot.Meeting.Place;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.stage.Saying;
import dev.fragment.rpg.stage.Story;
import dev.fragment.rpg.stage.Voice;
import dev.fragment.rpg.stage.Voice.Memory;
import dev.fragment.rpg.stage.Voice.Said;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The meeting at the gate, walked by scripted feet: who listens, who runs past, who stands still, who has been here before. */
class MeetingTest {
    private static final int TICK = 50, MINE = 2;
    private static final List<List<String>> BANDS = List.of(Arrays.asList("Nell", "Barnaby", null, "Linnet"), Arrays.asList("Otto", "Hester", null, "Cobb"),
            Arrays.asList("Nell", "Hester", null, "Cobb"), Arrays.asList("Otto", "Barnaby", null, "Linnet"));

    /** A player at the gate, and what they saw. */
    private static final class Walk {
        final Memory memory;
        final Voice voice;
        final Meeting gate;
        final Saying saying = new Saying();
        final List<String> heard = new ArrayList<>(), by = new ArrayList<>();
        final Set<Integer> joined = new HashSet<>();
        final List<Integer> turned = new ArrayList<>();
        final Journey journey;
        long now = 1_000_000;
        double on = -8, right;
        private Said shows;

        Walk(List<String> who, Memory m, long seed) {
            memory = m;
            RulesData data = RulesData.defaults();
            journey = new Journey(Rules.before(), data, Parties.heroes(data, "coop"), List.of(), new Rng(seed), 2);
            voice = new Voice(Story.defaults(), m, seed);
            voice.band(journey.party(), who);
            voice.begins(journey, false, now);
            gate = new Meeting(voice, journey.party(), MINE, seed);
        }

        void tick(boolean calm) {
            for (Act a : gate.tick(now, on, right, calm)) {
                if (a.what() == Do.JOIN) assertTrue(joined.add(a.seat()), "seat " + a.seat() + " joins twice");
                if (a.what() == Do.TURN) turned.add(a.seat());
                if (a.what() == Do.CUT) saying.cut(now);
                saying.lay(a.said());
            }
            Said s = saying.at(now);
            if (s != null && s != shows) {
                heard.add(s.text());
                by.add(s.by());
            }
            shows = s;
            now += TICK;
        }

        void stand(int ms) {
            for (int t = 0; t < ms; t += TICK) tick(true);
        }

        void to(double x, double y, double near) {
            while (Math.hypot(x - on, y - right) > near) {
                double d = Math.hypot(x - on, y - right);
                on += (x - on) / d * 0.27;
                right += (y - right) / d * 0.27;
                tick(true);
            }
        }

        /** To one after the other, listening to each. */
        void meetAll() {
            for (int seat : new int[]{0, 1, 3}) {
                Place p = gate.place(seat);
                if (p == null) continue;
                to(p.on(), p.right(), 3);
                stand(11_000);
            }
        }
    }

    /** The land's gate stands 10.5 blocks before him as he arrives (world/Between.GATE), somewhere from 8 to 4 blocks before the middle; its posts and their feet are 1.3 to 3.1 blocks from its middle. */
    @Test
    void nobodyWaitsBehindThePostsOfTheGate() {
        for (double from = -8; from <= -4; from += 0.5) for (Place p : Meeting.PLACES) {
            double gate = from + 10.5;
            if (p.on() <= gate + 0.5) continue;
            double seen = Math.abs(p.right()) * 10.5 / (p.on() - from);
            assertTrue(seen < 1.3 || seen > 3.1, "from " + from + " whoever waits at " + p + " is seen " + seen + " beside the gate's middle");
        }
    }

    @Test
    void whoWalksFromOneToTheNextMeetsThemAll() {
        for (int b = 0; b < BANDS.size(); b++) {
            Walk w = new Walk(BANDS.get(b), Memory.speaking(), b);
            assertEquals("Your band waits at the gate.", w.gate.goal());
            long began = w.now;
            int met = 0;
            for (int seat : new int[]{0, 1, 3}) {
                Place p = w.gate.place(seat);
                w.to(p.on(), p.right(), 3);
                while (!w.joined.contains(seat) || w.now < w.voice.busy()) w.tick(true);
                assertEquals(++met, w.joined.size(), "nobody else has joined yet");
                assertEquals(met == 1 ? "2 more to meet." : met == 2 ? "One more to meet." : null, w.gate.goal());
            }
            w.stand(15_000);
            assertTrue(w.now - began < 60_000, "the whole scene is under a minute: " + (w.now - began) / 1000);
            assertEquals(List.of(0, 1, 3), w.turned);
            List<String> who = BANDS.get(b);
            // each says who they are and falls in; whoever walks already greets the next; then somebody they cannot see
            assertEquals(List.of(who.get(0), who.get(0), who.get(1), who.get(1), who.get(0), who.get(3), who.get(3), who.get(1), "Tally"), w.by.subList(0, 9), w.heard.toString());
            assertEquals("Four strangers. One morning. I didn't call you.", w.heard.get(8));
            assertEquals("I'm Tally. My road. You play against me.", w.heard.get(10));
            assertEquals(11, w.heard.size(), "the rest waits until they walk: " + w.heard);
            // the road: one question after another, as they walk
            for (int i = 0; i < 40; i++) {
                w.to(w.on + 3, 0, 0.5);
                w.stand(1000);
            }
            assertTrue(w.gate.over());
            assertEquals(List.of("What you lost. It's at the far end.", "You get up again. Once."), List.of(w.heard.get(12), w.heard.get(14)));
            assertNotEquals(w.by.get(9), w.by.get(11), "somebody else asks next");
            assertNotEquals(w.by.get(11), w.by.get(13));
            for (String s : w.heard) assertTrue(s.split(" ").length <= 8, "more than eight words: " + s);
        }
    }

    @Test
    void whoReadsOnIsNotKeptWaiting() {
        Walk w = new Walk(BANDS.get(1), Memory.speaking(), 2);
        long began = w.now;
        for (int seat : new int[]{0, 1, 3}) {
            Place p = w.gate.place(seat);
            w.to(p.on(), p.right(), 3);
            for (int i = 0; i < 40 && !(w.joined.contains(seat) && w.now >= w.voice.busy()); i++) {     // F, half a second after every line
                w.stand(500);
                long ms = w.saying.next(w.now);
                if (ms == 0) continue;
                w.voice.sooner(w.now, ms);
                w.gate.sooner(w.now, ms);
            }
            assertTrue(w.joined.contains(seat));
        }
        assertEquals(3, w.joined.size());
        assertEquals(8, w.heard.size(), "every line came up all the same: " + w.heard);
        assertTrue(w.now - began < 14_000, "and the three are met in " + (w.now - began) + " ms");
    }

    @Test
    void whoRunsStraightThroughIsFollowed() {
        for (int b = 0; b < BANDS.size(); b++) {
            Walk w = new Walk(BANDS.get(b), Memory.speaking(), b);
            while (w.on < 14) {             // seven and a half blocks a second, down the middle
                w.on += 0.375;
                w.tick(true);
            }
            assertEquals(Set.of(0, 1, 3), w.joined, "nobody is left at the gate");
            assertNull(w.gate.goal());
            w.stand(9000);
            assertTrue(w.heard.size() <= 6, "nobody holds him up with words: " + w.heard);
            assertTrue(w.by.contains("Tally"), "but the keeper has seen them");
        }
    }

    @Test
    void whoStandsStillIsLeftInPeace() {
        Walk w = new Walk(BANDS.get(0), Memory.speaking(), 1);
        w.stand(60_000);
        assertTrue(w.heard.isEmpty() && w.joined.isEmpty());
        assertEquals("Your band waits at the gate.", w.gate.goal(), "and still knows what to do");
    }

    @Test
    void aFightInTheMiddleOfAQuestion() {
        Walk w = new Walk(BANDS.get(0), Memory.speaking(), 3);
        w.meetAll();
        w.stand(12_000);
        int before = w.heard.size();
        while (w.heard.size() == before) w.to(w.on + 1, 0, 0.5);        // somebody has begun to ask what for
        String asked = w.heard.getLast();
        w.voice.cut(w.now);
        w.gate.cut(w.now);
        w.saying.cut(w.now);
        assertFalse(w.memory.toJson().get("once").toString().contains("tell_what"));
        for (int i = 0; i < 20; i++) w.tick(false);
        assertEquals(before + 1, w.heard.size(), "nothing while it is not calm");
        w.stand(30_000);
        int at = w.heard.indexOf("What you lost. It's at the far end.");
        assertTrue(at > before, "asked again afterwards, and answered: " + w.heard);
        assertNotEquals(asked, w.heard.get(at - 1), "in other words");
    }

    @Test
    void whoKnowsHimJoinsAtOnce() {
        Memory m = Memory.speaking();
        new Walk(BANDS.get(0), m, 1).meetAll();
        m.runs = 1;
        m.last = "lost";
        Walk w = new Walk(BANDS.get(0), m, 2);
        assertEquals("Your band waits at the gate.", w.gate.goal());
        while (w.on < 13) {
            w.on += 0.27;
            w.tick(true);
        }
        assertEquals(3, w.joined.size());
        w.stand(9000);
        assertTrue(w.heard.size() >= 2 && w.heard.size() <= 4, "a word or two and the keeper's: " + w.heard);
        assertEquals("Tally", w.by.getLast());
        assertTrue(w.gate.over(), "and off they go");
    }

    @Test
    void oneFriendAndTwoStrangers() {
        Memory m = Memory.speaking();
        m.runs = 1;
        new Walk(Arrays.asList("Nell", "Barnaby", null, "Linnet"), m, 5).meetAll();
        Walk w = new Walk(Arrays.asList("Nell", "Hester", null, "Cobb"), m, 5);
        Place p = w.gate.place(1);
        w.to(p.on(), p.right(), 3);
        w.stand(12_000);
        assertTrue(w.joined.containsAll(Set.of(0, 1)));
        assertEquals(List.of("Nell", "Hester", "Hester", "Nell"), w.by, "Nell knows him, Hester does not, and Nell says hello to her: " + w.heard);
    }

    /** As it is for everybody since Dec 25: nobody talks who was not asked. He walks from one to the next, they turn to him and come along, and nothing waits for a word. */
    @Test
    void withoutAWordTheyJoinAsHePasses() {
        for (int b = 0; b < BANDS.size(); b++) {
            Memory m = new Memory();
            assertEquals(Voice.Mode.OFF, m.mode, "a new player hears nobody unasked");
            Walk w = new Walk(BANDS.get(b), m, b);
            assertEquals("Your band waits at the gate.", w.gate.goal());
            assertFalse(w.gate.over());
            long began = w.now;
            for (int seat : new int[]{0, 1, 3}) {
                Place p = w.gate.place(seat);
                if (p != null) w.to(p.on(), p.right(), 3);
                w.stand(400);
                assertTrue(w.joined.contains(seat), "they come along at once");
            }
            assertEquals(Set.of(0, 1, 3), new HashSet<>(w.turned));
            assertTrue(w.gate.over(), "nothing more is to come of it: no question is waited for");
            assertNull(w.gate.goal());
            assertTrue(w.now - began < 9000, "the band is together after " + (w.now - began) + " ms");
            for (int i = 0; i < 20; i++) w.to(w.on + 3, 0, 0.5);
            assertTrue(w.heard.isEmpty(), "somebody spoke: " + w.heard);
            assertFalse(m.toJson().get("once").toString().contains("tell_"), "what nobody has told him does not count as told");
        }
        Walk runs = new Walk(BANDS.get(0), new Memory(), 1);
        while (runs.on < 14) {
            runs.on += 0.375;
            runs.tick(true);
        }
        assertEquals(Set.of(0, 1, 3), runs.joined, "whoever runs straight through is followed");
        assertTrue(runs.gate.over() && runs.heard.isEmpty());
    }

    /** What there is to do at the gate is read at a glance. */
    @Test
    void theGoalIsShort() {
        Walk w = new Walk(BANDS.get(0), new Memory(), 1);
        for (int seat : new int[]{0, 1, 3}) {
            assertTrue(w.gate.goal().length() <= Next.LETTERS, w.gate.goal());
            Place p = w.gate.place(seat);
            if (p != null) w.to(p.on(), p.right(), 3);
            w.stand(400);
        }
    }

    @Test
    void theyStandWhereNobodyIsWalkedPast() {
        Walk w = new Walk(BANDS.get(0), Memory.speaking(), 1);
        for (int seat : new int[]{0, 1, 3}) {
            Place p = w.gate.place(seat);
            assertTrue(Math.abs(p.right()) < Meeting.NEAR - 0.5, "down the middle he comes within a word of each");
            assertTrue(p.on() < 11 && p.on() > -5, "before him as he arrives, and on this side of the stones");
        }
        assertNull(w.gate.place(MINE));
    }

    @Test
    void theBandStaysWhoTheyAreWhenTheRulesMakeThemNew() {
        Walk w = new Walk(BANDS.get(0), Memory.speaking(), 1);
        Place p = w.gate.place(0);
        w.to(p.on(), p.right(), 3);
        w.stand(9000);
        RulesData data = RulesData.defaults();
        List<Unit> other = new Journey(Rules.before(), data, Parties.heroes(data, "coop"), List.of(), new Rng(9), 2).party();
        w.voice.band(other, BANDS.get(0));
        w.gate.band(other);
        assertNull(w.gate.place(0), "Nell still walks with him");
        assertEquals("2 more to meet.", w.gate.goal());
    }
}
