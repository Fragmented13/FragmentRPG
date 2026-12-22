package dev.fragment.rpg.stage;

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
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * What the player is told of B1 (ported in B2), with the shipped HUD's pieces alone: an Omen's name said over its maker
 * as it is shown and "winds up 3" on its plate, "Broken" said and on the plate, Bloat's count and Burst, Bloodrage, the
 * witch's Chant as a move's name and "chanting". With every key off, a whole fight writes none of these words.
 */
class OmenCueTest {
    static final RulesData D = RulesData.defaults();

    /** Every cue of fights at this stage (1-based) under these keys, seeds 1 to n, as "WHAT unit text/word". */
    static List<String> cues(Rules k, int stage, int n) {
        List<String> out = new ArrayList<>();
        Stage st = Run.plan(k).get(stage - 1);
        for (long seed = 1; seed <= n; seed++) {
            Rng rng = new Rng(seed);
            List<UnitDef> heroes = Parties.heroes(D, "coop"), allies = Parties.allies(D, "coop");
            List<Unit> party = Run.party(k, heroes, allies, st.level);
            Run.stand(k, party);
            List<Unit> foes = Run.encounter(k, D, st, rng, Run.scale(k, heroes, allies));
            StagePlayer stage1 = new StagePlayer(k, Actions.defaults(), null);
            Fight f = new Fight(k, D, party, foes, rng, new Supplies(1), stage1);
            stage1.watch(f.party, f.foes);
            SimPlayer player = new SimPlayer(k, D);
            while (true) {
                Unit u = f.advance();
                for (Cue c : stage1.take().cues) {
                    out.add(c.kind + " " + c.what + " " + (c.unit == null ? "-" : c.unit.name) + " " + (c.word != null ? c.word : c.text));
                }
                if (u == null) break;
                Plays.answer(f, player, u);
            }
        }
        return out;
    }

    static Rules with(String... kv) {
        Rules k = Rules.before().copy();
        for (String x : kv) k.set(x.substring(0, x.indexOf('=')), Double.parseDouble(x.substring(x.indexOf('=') + 1)));
        return k;
    }

    static boolean has(List<String> cues, String line) {
        return cues.contains(line);
    }

    @Test
    void earthsplitterIsSaidWindsUpAndBreaks() {
        List<String> c = cues(with("EARTHSPLIT=1", "CHIEF_WILD=2"), 9, 12);
        assertTrue(has(c, "NUMBER word Trork Chieftain Earthsplitter"), "its name said over him as it is shown");
        assertTrue(has(c, "PLATE keyword-on Trork Chieftain winds up 3"), "his plate says it winds up, with the pips left");
        assertTrue(has(c, "PLATE keyword-on Trork Chieftain winds up 2") || has(c, "PLATE keyword-on Trork Chieftain winds up 1"),
                "the pips go down as hits land");
        assertTrue(has(c, "NUMBER word Trork Chieftain Broken"), "Broken said over him");
        assertTrue(has(c, "PLATE keyword-on Trork Chieftain broken"));
        assertTrue(has(c, "PLATE keyword-on Trork Chieftain bloodrage"), "Bloodrage on his plate while it holds");
    }

    @Test
    void bloatCountsAndBurstIsShownAndSaid() {
        List<String> c = cues(with("BLOAT=3"), 5, 8);
        assertTrue(has(c, "PLATE keyword-on Aberrant Brute bloat 1/3"), "his plate counts the Bloat");
        assertTrue(has(c, "NUMBER word Aberrant Brute Bloated"), "B4: the hit that fills it says Bloated over him");
        assertTrue(has(c, "PLATE keyword-on Aberrant Brute bloated"), "and his plate says it while Burst is due");
        assertTrue(has(c, "PLATE intent Aberrant Brute Burst"), "then Burst is shown, a whole round ahead");
        assertTrue(has(c, "NUMBER word Aberrant Brute Burst"), "its name said over him as it is shown");
        assertTrue(has(c, "PLATE keyword-on Aberrant Brute winds up 2"), "and his plate says it winds up, two pips");
    }

    @Test
    void theChantIsAToldMove() {
        List<String> c = new ArrayList<>();
        for (int stage = 10; stage <= 17 && !has(c, "PANEL skill-name Trork Doctor Witch Chant"); stage++) c.addAll(cues(with("AURA=2"), stage, 6));
        assertTrue(c.stream().anyMatch(x -> x.startsWith("PLATE intent Trork Doctor Witch Chant")), "Chant is her shown move");
        assertTrue(has(c, "PANEL skill-name Trork Doctor Witch Chant"), "its name as it is used");
        assertTrue(has(c, "PLATE keyword-on Trork Doctor Witch chanting"), "and her plate says it holds");
    }

    @Test
    void withEveryKeyOffNoneOfItsWordsIsWritten() {
        Rules off = with("OMEN=0", "BLOAT=0", "EARTHSPLIT=0", "CHIEF_WILD=0", "NUMB_ANY=0");     // the played set has them on since 0.4.0
        List<String> c = cues(off, 9, 4);
        c.addAll(cues(off, 5, 4));
        for (String x : c) {
            if (x.startsWith("CLIP ")) continue;            // the name of a clip's file is nothing a player reads
            for (String w : List.of("winds up", "broken", "Broken", "bloat", "Bloated", "bloodrage", "chanting", "Earthsplitter", "Burst")) {
                assertTrue(!x.contains(w), x);
            }
        }
    }
}
