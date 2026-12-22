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
 * The elements as the stage tells them (EJ item 5): a reaction's name over the one who struck, where a painted card's
 * line shows, and Dazzle as a word and the plate's tag. Coop runs of the set that plays with ELEMENTS and REACT on.
 */
class ElementCueTest {
    @Test
    void aReactionIsSaidOverTheStrikerAndDazzleOnThePlate() {
        Rules k = Rules.before().copy();
        k.set("ELEMENTS", 1);
        k.set("REACT", 1);
        RulesData d = RulesData.defaults();
        Set<String> words = new TreeSet<>(), tags = new TreeSet<>();
        for (long seed = 1; seed <= 3; seed++) {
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
                    for (Cue c : stage.take().cues) {
                        if (c.word != null) words.add(c.word);
                        if (c.kind == Cue.Kind.PLATE && c.text != null) tags.add(c.text);
                    }
                }
                road.done(f);
            }
        }
        assertTrue(words.stream().anyMatch(w -> w.equals("Icebreak") || w.equals("Sunburst") || w.equals("Topple") || w.equals("Wildfire")),
                "no reaction said: " + words);
        assertTrue(words.contains("Dazzled"), "no Dazzle said");
        assertTrue(tags.contains("dazzled"), "no Dazzle on a plate: " + tags);
    }
}
