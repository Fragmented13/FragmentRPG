package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import org.junit.jupiter.api.Test;

import java.util.List;

/** Who is marked, and how (Dec 24): whose turn it is, whom a move is aimed at, whom a told blow will reach and who winds it up. */
class MarkedTest {
    private static final Rules K = Rules.play();
    private static final RulesData D = RulesData.defaults();
    private final Unit mage = Unit.hero(K, D.hero("Mage"), 1), tank = Unit.hero(K, D.hero("Tank"), 1), wolf = Unit.enemy(K, D.enemy("Wolf"), Run.plan(K).get(0), K.NORMAL, false, 1);

    private static Cue mark(String what, Unit u, Unit by, int lasts) {
        return new Cue(0, Cue.Kind.MARK, what, u, by, lasts, Double.NaN, Double.NaN, null, null);
    }

    @Test
    void everythingItPutsOnIsThere() {
        Wear w = Wear.load(false);
        for (String word : List.of(Marked.TURN, Marked.AIMED, Marked.FRIEND, Marked.WARNED, Marked.WINDING, Marked.DIZZY)) assertTrue(w.looks().containsKey(word), word);
        assertEquals(Marked.HOT_STILL, w.looks().get(Marked.WARNED).steps());
        assertEquals(Marked.NOW, w.looks().get(Marked.WINDING).steps());
    }

    @Test
    void theRingGoesFromOneToTheNext() {
        Wear w = Wear.load(false);
        Marked m = new Marked(w, u -> u, false);
        m.mark(mark("ring", mage, null, 0), 0);
        assertEquals(List.of(Marked.TURN), w.keys(mage));
        m.mark(mark("ring", wolf, null, 0), 500);
        assertEquals(List.of(), w.keys(mage));
        assertEquals(List.of(Marked.TURN), w.keys(wolf));
        long since = w.worn(500).stream().filter(x -> x.who == wolf).findFirst().orElseThrow().since;
        m.mark(mark("ring", wolf, null, 0), 900);               // it acts again: the ring stays as it lies
        assertEquals(since, w.worn(900).stream().filter(x -> x.who == wolf).findFirst().orElseThrow().since);
        assertEquals(500, w.began(w.worn(700).get(w.worn(700).size() - 1), 700));
        m.mark(mark("clear", null, null, 0), 2000);
        assertEquals(List.of(), w.keys(wolf));
    }

    @Test
    void theGemHangsUntilTheBlowLandsAndSaysIfItIsABlowOrHelp() {
        Wear w = Wear.load(false);
        Marked m = new Marked(w, u -> u, false);
        m.mark(mark("target", tank, wolf, 1300), 1000);
        m.mark(mark("target", wolf, mage, 0), 1000);
        assertEquals(Marked.AIMED, w.worn(1100).get(0).look.word(), "a wolf aims at him: red gold, though he is one of the band");
        assertEquals(Marked.AIMED, w.worn(1100).get(1).look.word());
        assertEquals(1, w.worn(2250).stream().filter(x -> !x.leaving()).count(), "one a cue says nothing of goes by itself");
        assertTrue(w.worn(2310).stream().allMatch(Wear.Worn::leaving));
        assertEquals(0, w.worn(4000).size());
        m.mark(mark("target", tank, mage, 800), 5000);
        assertEquals(Marked.FRIEND, w.worn(5100).get(0).look.word(), "what a friend sends is blue and white");
    }

    @Test
    void theRimTightensGoesWhiteAndLetsGo() {
        for (boolean calm : new boolean[]{false, true}) {
            Wear w = Wear.load(calm);
            Marked m = new Marked(w, u -> u, calm);
            m.clip(wolf, "told", 0);
            m.mark(mark("threat", tank, wolf, 0), 0);
            assertEquals(1, w.count(tank, Marked.WARNED));
            assertEquals(1, w.count(wolf, Marked.WINDING));
            for (int i = 2; i < 6; i++) {
                m.mark(mark("ring", i % 2 == 0 ? mage : tank, null, 0), 1000 * i);
                assertEquals(Math.min(3, i), w.count(tank, Marked.WARNED));
            }
            m.clip(wolf, "windup", 9000);
            assertEquals(calm ? 1 : 2, w.count(wolf, Marked.WINDING), "its turn: quicker, but not for one with motion reduced");
            m.mark(mark("hot", tank, wolf, 0), 9500);
            assertEquals(calm ? 5 : 4, w.count(tank, Marked.WARNED));
            m.mark(mark("safe", tank, wolf, 0), 10_000);
            assertEquals(List.of(Marked.TURN), w.keys(tank));
            m.clip(wolf, "ease", 10_600);
            assertEquals(List.of(), w.keys(wolf));
        }
    }

    @Test
    void aBrokenBlowLeavesItsMakerDizzyAndTheFallenWearNothing() {
        Wear w = Wear.load(false);
        Marked m = new Marked(w, u -> u, false);
        m.clip(wolf, "told", 0);
        m.mark(mark("threat", tank, wolf, 0), 0);
        m.mark(mark("threat", mage, wolf, 0), 0);
        m.clip(wolf, "broken", 500);
        assertEquals(List.of(Marked.DIZZY), w.keys(wolf));
        m.mark(mark("safe", tank, wolf, 0), 500);
        assertEquals(List.of(), w.keys(tank));
        m.clip(mage, "down", 700);
        assertEquals(List.of(), w.keys(mage));
        m.clip(wolf, "rise", 900);
        assertEquals(List.of(), w.keys(wolf));
    }
}
