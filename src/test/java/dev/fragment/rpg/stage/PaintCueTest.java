package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/**
 * A card that paints is said where a reaction's line is (C2, Dec 16): a word over its holder, "Mage's Scorch". Whole
 * runs of the set the game plays, through the road with the stage player listening to every fight. Which seed shows
 * which card moves whenever the set is retuned, so the test plays seeds in order until three different cards were
 * said (it asked for seed 4's Frostbite until 0.2.1's retune).
 */
class PaintCueTest {
    @Test
    void aPaintedCardIsSaidOverItsHolder() {
        Rules k = Rules.before();
        RulesData d = RulesData.defaults();
        Set<String> words = new TreeSet<>();
        for (long seed = 1; seed <= 40 && said(words) < 3; seed++) {
            Road road = new Road(new Run(k, d, Parties.heroes(d, "coop"), Parties.allies(d, "coop"), new Rng(seed), 2));
            SimPlayer sim = new SimPlayer(k, d);
            int steps = 0;
            while (road.step() != Road.Step.OVER && ++steps < 2000) {
                if (road.step() != Road.Step.FIGHT) {
                    SaveScenes.step(road, sim);
                    continue;
                }
                StagePlayer stage = new StagePlayer(k, Actions.defaults(), null);
                Fight f = road.enter(stage);
                stage.watch(f.party, f.foes);
                for (Unit u = f.advance(); u != null; u = f.advance()) {
                    Plays.answer(f, sim, u);
                    for (Cue c : stage.take().cues) if (c.word != null) words.add(c.word);
                }
                for (Cue c : stage.take().cues) if (c.word != null) words.add(c.word);
                road.done(f);
            }
        }
        assertTrue(words.stream().anyMatch(w -> w.matches("(Tank|Warrior|Mage|Healer)'s [A-Z].*")), "no card said: " + words);
        assertTrue(said(words) >= 3, "fewer than three different cards were said in 40 runs: " + words);
    }

    private static long said(Set<String> words) {
        return words.stream().filter(w -> w.matches("(Tank|Warrior|Mage|Healer)'s [A-Z].*")).count();
    }
}
