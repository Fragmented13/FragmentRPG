package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.VoiceRun;
import dev.fragment.rpg.rules.sim.VoiceRun.Heard;
import dev.fragment.rpg.rules.sim.VoiceRun.Whole;
import dev.fragment.rpg.stage.Voice.Kind;
import dev.fragment.rpg.stage.Voice.Memory;
import dev.fragment.rpg.stage.Voice.Mode;
import dev.fragment.rpg.stage.Voice.Said;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Who speaks and when, over whole runs as they would be seen (VoiceRun looks at the screen every tick): one voice at a time,
 * nobody twice within ten seconds, never over a told blow or a boss's scene, no line twice in a run, a talk only for two who are
 * there and awake, and fewer words for a player who has walked often.
 */
class VoiceTest {
    private static final List<String> NELL = Arrays.asList("Nell", "Barnaby", null, "Linnet"), OTTO = Arrays.asList("Otto", "Hester", null, "Cobb");

    /** Whole runs of players new to the road: three on foot, one of the older kind. */
    private static final List<Whole> RUNS = new ArrayList<>();
    private static Memory walked;

    @BeforeAll
    static void play() {
        walked = Memory.speaking();
        RUNS.add(VoiceRun.walk("coop", NELL, walked, 1, null));
        RUNS.add(VoiceRun.walk("coop", OTTO, Memory.speaking(), 2, null));
        RUNS.add(VoiceRun.walk("coop", OTTO, Memory.speaking(), 7, null));
        RUNS.add(VoiceRun.play("coop", List.of("Nell", "Hester", "Quince", "Linnet"), Memory.speaking(), 3, null));
    }

    private static boolean toAndFro(Heard h) {
        return h.said().kind() == Kind.TALK;
    }

    @Test
    void somebodySpeaksAndNotAllTheTime() {
        for (Whole w : RUNS) {
            double every = w.clock() / 1000.0 / w.lines().size();
            assertTrue(w.lines().size() > 40 && every > 20 && every < 60, w.lines().size() + " lines, one every " + every + " s");
            long his = w.lines().stream().filter(h -> h.said().unit() == null).count();
            assertTrue(his * 2 < w.lines().size() * 1.2, "the keeper says " + his + " of " + w.lines().size());
        }
    }

    @Test
    void oneVoiceAtATime() {
        for (Whole w : RUNS) {
            for (int i = 1; i < w.lines().size(); i++) {
                Heard a = w.lines().get(i - 1), b = w.lines().get(i);
                assertTrue(b.from() >= a.to(), a + " and " + b);
                if (!toAndFro(a) && !toAndFro(b)) assertTrue(b.from() - a.to() >= 200, "no breath between " + a.said().text() + " and " + b.said().text());
            }
        }
    }

    @Test
    void nobodySpeaksTwiceInTenSeconds() {
        for (Whole w : RUNS) {
            Map<String, Heard> last = new HashMap<>();
            for (Heard h : w.lines()) {
                Heard was = last.put(h.said().by(), h);
                if (was == null || toAndFro(h) && toAndFro(was)) continue;
                assertTrue(h.from() - was.from() >= 10_000, h.said().by() + " says \"" + was.said().text() + "\" and " + (h.from() - was.from()) + " ms later \"" + h.said().text() + "\"");
            }
        }
    }

    @Test
    void noLineTwiceInARun() {
        for (Whole w : RUNS) {
            Set<String> seen = new HashSet<>();
            for (Heard h : w.lines()) assertTrue(seen.add(h.said().by() + ": " + h.said().text()), h.said().by() + " says twice: " + h.said().text());
        }
    }

    @Test
    void neverOverAToldBlow() {
        int blows = 0;
        for (Whole w : RUNS) {
            blows += w.told().size();
            for (long[] t : w.told()) for (Heard h : w.lines()) assertFalse(h.from() < t[1] && h.to() > t[0], h.said().by() + " speaks over a told blow: " + h.said().text());
        }
        assertTrue(blows > 12, "only " + blows + " told blows were looked at");
    }

    @Test
    void aLineInAFightIsReadAtAGlance() {
        for (Story.Hero h : Story.defaults().heroes()) h.barks().forEach((k, all) -> {
            for (Story.Line l : all) assertTrue(l.text().length() <= 60, h.name() + ": " + l.text());
        });
        Story.defaults().told().forEach((k, all) -> {
            for (Story.Line l : all.lines()) assertTrue(l.text().length() <= 60, k + ": " + l.text());
        });
        for (Whole w : RUNS) for (Heard h : w.lines()) {
            if (h.round() == 0) continue;
            assertTrue(h.said().ms() >= 1100 + 40 * h.said().text().length(), "too short to read: " + h.said().text());
            assertTrue(h.said().ms() <= 6000, "stays too long: " + h.said().text());
        }
    }

    // ---- a boss's scene (rpg/moments.json: beats named "scene ...", and cues of their own kind)

    private static Journey journey() {
        RulesData data = RulesData.defaults();
        return new Journey(Rules.before(), data, Parties.heroes(data, "coop"), List.of(), new Rng(4), 2);
    }

    private static Beat beat(String name, Unit unit, int start, int length) {
        return new Beat(name, unit, null, start, length, -1);
    }

    private static Cue start() {
        return new Cue(0, Cue.Kind.PANEL, "strip", null, null, 0, Double.NaN, Double.NaN, "round 1", null);
    }

    @Test
    void neverOverABossesScene() {
        Journey j = journey();
        for (long seed = 0; seed < 40; seed++) {
            Voice v = new Voice(Story.defaults(), Memory.speaking(), seed);
            v.band(j.party(), NELL);
            Unit boss = Journeys.foe(j);
            v.opens(dev.fragment.rpg.rules.Stage.Kind.BOSS, 9, 3, List.of(), "forest", false, List.of(boss), 100_000);
            Segment scene = new Segment(List.of(start()), List.of(beat("scene enters-boss " + boss.name, boss, 0, 5200)), 5200);
            List<Said> all = v.speak(scene, 100_000);
            Saying s = new Saying();
            s.lay(all);
            for (long t = 100_000; t < 105_200; t += 50) assertNull(s.at(t), "over the boss's coming in");
            boolean after = false;
            for (long t = 105_200; t < 112_000; t += 50) after |= s.at(t) != null;
            assertTrue(after, "the keeper has a word for a boss, once it has come in (seed " + seed + ")");
        }
    }

    @Test
    void aSceneCutsOffWhoeverSpeaks() {
        Saying s = new Saying();
        s.lay(new Said(Kind.BARK, "Nell", null, "I'm fine.", null, 3000, "low", 1000));
        s.lay(new Said(Kind.BARK, "Barnaby", null, "Oh! Sorry!", null, 1500, "crit", 4500));
        assertNotNull(s.at(1500));
        s.lay(new Said(Kind.HUSH, null, null, "", null, 3500, "hush", 2000));
        assertNotNull(s.at(1990));
        assertNull(s.at(2000), "hushed");
        assertNull(s.at(3000), "it does not come back");
        assertNull(s.at(4700), "nor does what would have begun meanwhile");
        s.lay(new Said(Kind.BARK, "Linnet", null, "Shoo.", null, 1500, "move", 6000));
        assertNotNull(s.at(6100), "after it one may speak again");
        s = new Saying();
        s.lay(new Said(Kind.HUSH, null, null, "", null, 3500, "hush", 2000));
        s.lay(new Said(Kind.BARK, "Nell", null, "I'm fine.", null, 3000, "low", 2500));
        assertNull(s.at(2600), "laid while nothing may be said");
    }

    @Test
    void anOrdinaryFightsOpeningIsNobodysScene() {
        List<int[]> none = Voice.scenes(new Segment(List.of(start()), List.of(beat("scene opens", null, 0, 2000)), 2000));
        assertTrue(none.isEmpty());
        List<int[]> won = Voice.scenes(new Segment(List.of(start()), List.of(beat("scene won-boss", null, 500, 4000)), 5000));
        assertEquals(1, won.size());
        assertEquals(4500, won.get(0)[1]);
    }

    // ---- the talks

    /** A stand-in for an enemy of the first fight ahead. */
    private static final class Journeys {
        static Unit foe(Journey j) {
            return j.ahead().foes().getFirst();
        }
    }

    @Test
    void aTalkIsForTwoWhoAreThereAndAwake() {
        Journey j = journey();
        Voice v = new Voice(Story.defaults(), Memory.speaking(), 1);
        v.band(j.party(), NELL);
        Unit nell = j.party().get(0), barnaby = j.party().get(1), me = j.party().get(2), linnet = j.party().get(3);
        assertTrue(v.talk(nell, barnaby, List.of(nell, linnet), 0).isEmpty(), "Barnaby sleeps");
        assertTrue(v.talk(nell, nell, j.party(), 0).isEmpty(), "with herself");
        Unit stranger = journey().party().get(1);
        assertTrue(v.talk(nell, stranger, List.of(nell, stranger), 0).isEmpty(), "somebody of another band");
        int hp = barnaby.hp;
        barnaby.hp = 0;
        assertTrue(v.talk(nell, barnaby, j.party(), 0).isEmpty(), "Barnaby is down");
        barnaby.hp = hp;
        List<Said> talk = v.talk(barnaby, nell, List.of(nell, barnaby), 0);
        assertFalse(talk.isEmpty());
        Set<String> who = new HashSet<>();
        long at = 0;
        for (Said s : talk) {
            who.add(s.by());
            assertTrue(s.at() >= at, "one after the other");
            at = s.end();
        }
        assertEquals(Set.of("Nell", "Barnaby"), who);
        assertTrue(v.talk(barnaby, nell, List.of(nell, barnaby), at).stream().noneMatch(s -> s.trigger().equals(talk.get(0).trigger())), "never the same talk again");
        List<Said> me2 = v.talk(me, linnet, List.of(me, linnet), at + 60_000);
        assertFalse(me2.isEmpty(), "one of them may talk to the player");
        assertTrue(me2.stream().allMatch(s -> s.by().equals("Linnet")), "who only listens");
    }

    @Test
    void whoSitsByTheFireTalksAndNobodyElse() {
        Journey j = journey();
        for (long seed = 0; seed < 60; seed++) {
            Voice v = new Voice(Story.defaults(), Memory.speaking(), seed);
            v.band(j.party(), OTTO);
            Unit otto = j.party().get(0), hester = j.party().get(1), me = j.party().get(2);
            for (Said s : v.fire(List.of(otto, hester, me), 0)) assertTrue(s.by().equals("Otto") || s.by().equals("Hester") || s.by().equals("Tally"), s.by() + " is asleep: " + s.text());
            assertTrue(v.fire(List.of(me), 0).isEmpty(), "the player alone");
            assertTrue(v.fire(List.of(), 0).isEmpty(), "nobody");
        }
    }

    @Test
    void everyPairThatCanSitTogetherHasTwoTalks() {
        List<Story.Hero> all = new ArrayList<>(Story.defaults().heroes());
        for (Story.Hero a : all) {
            for (Story.Hero b : all) {
                if (a.cls().equals(b.cls())) continue;
                long n = Story.defaults().talks().stream().filter(t -> !t.end() && t.who().size() == 2 && t.who().contains(a.name()) && t.who().contains(b.name())).count();
                assertEquals(2, n, a.name() + " and " + b.name());
            }
            assertEquals(2, Story.defaults().talks().stream().filter(t -> t.who().contains("you") && t.who().contains(a.name())).count(), a.name() + " and the player");
        }
    }

    @Test
    void aTalkBrokenOffCountsAsNeverHad() {
        Journey j = journey();
        Memory m = Memory.speaking();
        Voice v = new Voice(Story.defaults(), m, 1);
        v.band(j.party(), NELL);
        List<Said> talk = v.talk(j.party().get(0), j.party().get(1), j.party(), 10_000);
        v.cut(5_000);
        assertEquals(talk.get(0).text(), v.talk(j.party().get(0), j.party().get(1), j.party(), 10_000).get(0).text());
    }

    @Test
    void readAheadTheNextLineComesAtOnce() {
        Saying s = new Saying();
        s.lay(List.of(new Said(Kind.TALK, "Nell", null, "One.", null, 2000, "talk", 0), new Said(Kind.TALK, "Otto", null, "Two.", null, 2000, "talk", 2250),
                new Said(Kind.TALK, "Nell", null, "Three.", null, 2000, "talk", 4500)));
        assertEquals("One.", s.at(500).text());
        assertEquals(1750, s.next(500), "the second was to begin at 2250");
        assertEquals("Two.", s.at(500).text());
        assertTrue(s.next(600) > 0);
        assertEquals("Three.", s.at(650).text());
        assertTrue(s.next(700) > 0);
        assertNull(s.at(750));
        assertEquals(0, s.next(800), "nothing to read");
        assertTrue(s.empty());
    }

    @Test
    void aTalkWaitsWhileAQuestionIsOpen() {
        Saying s = new Saying();
        s.lay(List.of(new Said(Kind.TALK, "Nell", null, "One.", null, 2000, "talk", 0), new Said(Kind.TALK, "Otto", null, "Two.", null, 2000, "talk", 2250)));
        long t = 1000;
        for (; t < 21_000; t += 33) s.hold(t, 33);          // twenty seconds of choosing
        assertNull(s.at(t), "the first is over");
        assertTrue(s.goesOn(t));
        assertNotNull(s.at(t + 1500), "and the second comes when it would have");
        assertEquals("Two.", s.at(t + 1500).text());
    }

    @Test
    void whoThinksLongIsToldSoNowAndThen() {
        Journey j = journey();
        Voice v = new Voice(Story.defaults(), Memory.speaking(), 3);
        v.band(j.party(), NELL);
        int said = 0;
        long last = 0;
        for (long t = 0; t < 600_000; t += 50) {            // ten minutes over one order
            Said s = v.idle(t, t);
            if (s == null) continue;
            assertTrue(t >= 28_000, "not before he has had time to think: " + t);
            assertTrue(last == 0 || t - last >= 40_000, "and not again at once");
            assertEquals("Tally", s.by());
            last = t;
            said++;
        }
        assertEquals(3, said, "three times a run at most");
    }

    // ---- over the runs

    @Test
    void quieterForOneWhoHasWalkedOften() {
        Memory often = Memory.speaking();
        often.runs = 25;
        for (String n : NELL) if (n != null) often.walks.put(n, 12);
        Whole late = VoiceRun.walk("coop", NELL, often, 1, null), first = RUNS.get(0);
        double was = first.lines().size() / (first.clock() / 60000.0), is = late.lines().size() / (late.clock() / 60000.0);
        assertTrue(is < was * 0.72, String.format("%.2f lines a minute in the first run, %.2f in the 26th", was, is));
        assertTrue(late.lines().size() > 25, "but not silent: " + late.lines().size());
    }

    @Test
    void theNextRunBeginsWithWhatWasNotHeard() {
        Memory m = Memory.fromJson(walked.toJson());
        Set<String> before = new HashSet<>();
        for (Heard h : RUNS.get(0).lines()) if (h.said().kind() == Kind.KEEPER) before.add(h.said().text());
        Whole second = VoiceRun.walk("coop", NELL, m, 11, null);
        long his = second.lines().stream().filter(h -> h.said().kind() == Kind.KEEPER).count();
        long again = second.lines().stream().filter(h -> h.said().kind() == Kind.KEEPER && before.contains(h.said().text())).count();
        assertTrue(again * 4 <= his, again + " of the keeper's " + his + " lines had been heard the run before");
        assertTrue(second.lines().stream().noneMatch(h -> h.said().trigger().equals("near")), "nobody he has walked with is a stranger to him");
    }

    @Test
    void whatThePlayerWantsToHear() {
        Memory off = Memory.speaking(), few = Memory.speaking();
        off.mode = Mode.OFF;
        few.mode = Mode.BOSSES;
        assertEquals(0, VoiceRun.walk("coop", NELL, off, 1, null).lines().size());
        assertEquals(1, off.runs, "the run still counts");
        Whole w = VoiceRun.walk("coop", NELL, few, 1, null);
        assertTrue(w.lines().size() > 5 && w.lines().size() < RUNS.get(0).lines().size() / 2, w.lines().size() + " lines with bosses only");
        assertTrue(w.lines().stream().noneMatch(VoiceTest::toAndFro), "no talks, no meeting");
    }

    /** Nobody talks unasked (Angel, Dec 25, 11:43): so it is for a new player, and for everybody who had them on before; whoever asks for them gets them back. */
    @Test
    void theVoicesAreOffUntilSomebodyAsksForThem() {
        Memory fresh = new Memory();
        assertEquals(Mode.OFF, fresh.mode);
        assertEquals(0, VoiceRun.walk("coop", OTTO, fresh, 2, null).lines().size(), "not a word from the first step to the last");
        assertEquals(1, fresh.runs, "the run counts all the same");
        com.google.gson.JsonObject his = Memory.speaking().toJson();
        his.addProperty("v", 1);                                    // (his own file, as 0.9.0 wrote it)
        his.addProperty("runs", 4);
        assertEquals(Mode.OFF, Memory.fromJson(his).mode, "an older file does not bring them back");
        assertEquals(4, Memory.fromJson(his).runs, "and loses nothing else");
        his.remove("v");
        assertEquals(Mode.OFF, Memory.fromJson(his).mode);
        assertEquals(Mode.ALL, Memory.fromJson(Memory.speaking().toJson()).mode, "a tester who has said /rpg voice on keeps them");
        assertEquals(Mode.ALL, Mode.of("on"));
        assertNull(Mode.of("loud"));
    }

    /** Whoever is walked up to at the fire and asked says one line, as often as he asks, with the voices off: a short one, and none again before all of theirs were heard. */
    @Test
    void whoeverIsAskedHasAWord() {
        for (List<String> who : List.of(OTTO, NELL)) {
            Memory m = new Memory();
            Voice v = new Voice(Story.defaults(), m, 4);
            RulesData data = RulesData.defaults();
            Journey j = new Journey(Rules.before(), data, Parties.heroes(data, "coop"), List.of(), new Rng(4), 2);
            v.band(j.party(), who);
            long now = 1_000_000;
            for (int seat = 0; seat < j.party().size(); seat++) {
                if (who.get(seat) == null) {
                    assertNull(v.asked(j.party().get(seat), "camp", now), "the player's own hero has no lines");
                    continue;
                }
                List<String> said = new ArrayList<>();
                for (int i = 0; i < 9; i++) {
                    Said s = v.asked(j.party().get(seat), "camp", now += 400);
                    assertNotNull(s, who.get(seat) + " has nothing to say the " + (i + 1) + ". time");
                    assertEquals(who.get(seat), s.by());
                    assertEquals(now, s.at(), "at once");
                    assertTrue(s.text().length() <= 60, s.text());
                    said.add(s.text());
                }
                int all = new HashSet<>(said).size();
                assertTrue(all >= 3, said.toString());
                assertEquals(all, new HashSet<>(said.subList(0, all)).size(), "one came again before all were heard: " + said);
            }
        }
    }

    @Test
    void aMemoryIsKeptWhole() {
        String s = walked.toJson().toString();
        assertEquals(s, Memory.fromJson(walked.toJson()).toJson().toString());
        assertTrue(walked.runs == 1 && walked.said.size() > 40 && !walked.once.isEmpty() && !walked.met.isEmpty());
        com.google.gson.JsonObject newer = walked.toJson();
        newer.addProperty("later", 7);
        newer.addProperty("wins", "a word");
        Memory read = Memory.fromJson(newer);
        assertEquals(7, read.toJson().get("later").getAsInt(), "what a newer game wrote is kept");
        assertEquals(walked.said, read.said, "one field that cannot be read costs nothing else");
    }

    @Test
    void theClientCanDrawEveryLetter() {
        List<String> all = new ArrayList<>();
        for (Story.Hero h : Story.defaults().heroes()) h.barks().values().forEach(v -> v.forEach(l -> all.add(l.text())));
        Story.defaults().told().values().forEach(v -> v.lines().forEach(l -> all.add(l.text())));
        Story.defaults().talks().forEach(t -> t.lines().forEach(l -> all.add(l.text())));
        assertTrue(all.size() > 1000);
        for (String s : all) assertTrue(s.matches("[\\x20-\\x7e]{1,60}"), s);
    }
}
