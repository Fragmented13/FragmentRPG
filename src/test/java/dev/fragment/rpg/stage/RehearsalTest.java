package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.growth.Growth;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/** What a boot plays with no client (world.FormsCheck), rehearsed: every evolution is cast in a whole fight and its cues are made. */
class RehearsalTest {
    @Test
    void everyEvolutionPlaysThroughAWholeFight() {
        Rules k = Rules.before();
        k.set("GROWTH", 2);
        RulesData data = RulesData.defaults();
        int before = Fight.alive(), n = 0;
        List<String> bad = new ArrayList<>();
        for (Growth.Form f : Rehearsal.forms(data)) {
            Rehearsal.Line l = Rehearsal.play(k, data, f, 1000 + n++);
            if (!l.ok()) bad.add(l.line());
            assertTrue(l.line().length() < 400, l.line());
        }
        assertEquals(data.growth().forms().size(), n);
        assertTrue(bad.isEmpty(), bad.size() + " fail:\n  " + String.join("\n  ", bad));
        assertEquals(before, Fight.alive(), "no thread is left behind");
        System.out.println("RehearsalTest: " + Rehearsal.play(k, data, data.growth().form("Meteor"), 1000).line());
    }
}
