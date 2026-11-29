package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.sim.Fixtures;
import dev.fragment.rpg.sim.RulesSim;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

/**
 * Prompt P1, test c, and more than it asked: the simulator's tables are the model's saved tables (rules/results, each
 * made by the command its README gives) character for character, which is thousands of whole runs played alike. The
 * clear rates are also held within 3 points of the figures in the design doc's Rules v0 tab.
 */
class TablesTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static void same(String file, Consumer<Consumer<String>> command) {
        List<String> want = Fixtures.lines("rules", "results", file);
        List<String> got = Fixtures.collect(command);
        for (int i = 0; i < Math.min(want.size(), got.size()); i++) assertEquals(want.get(i), got.get(i), file + ", line " + (i + 1));
        assertEquals(want.size(), got.size(), file + ": number of lines");
    }

    private static List<Double> fullRunsWithTwoFails(List<String> lines) {
        Pattern p = Pattern.compile("fails allowed 2: .*full run\\s+([0-9.]+)%");
        List<Double> out = new ArrayList<>();
        for (String l : lines) {
            Matcher m = p.matcher(l);
            if (m.find()) out.add(Double.parseDouble(m.group(1)));
        }
        return out;
    }

    @Test
    void clearRatesAreWithinThreePointsOfTheRulesTab() {
        // "Full runs cleared", the row "2, your rule": four heroes, one hero with three allies, and each without its healer
        double[] tab = {66.0, 66.9, 30.8, 61.1};
        List<String> lines = Fixtures.collect(out -> RulesSim.runs(K, D, 1000, new int[]{2}, List.of("coop", "solo", "coop-nh", "solo-nh"), out));
        List<Double> got = fullRunsWithTwoFails(lines);
        assertEquals(4, got.size());
        for (int i = 0; i < 4; i++) assertTrue(Math.abs(got.get(i) - tab[i]) <= 3.0, "party " + i + ": " + got.get(i) + "% against the tab's " + tab[i] + "%");
    }

    @Test
    void runsWithAHealer() {
        same("runs.txt", out -> RulesSim.runs(K, D, 1000, new int[]{1, 2, 3}, List.of("coop", "solo"), out));
    }

    @Test
    void runsWithoutAHealer() {
        same("runs_nh.txt", out -> RulesSim.runs(K, D, 1000, new int[]{1, 2, 3}, List.of("coop-nh", "solo-nh"), out));
    }

    @Test
    void fightsAsARunMeetsThem() {
        same("met.txt", out -> RulesSim.met(K, D, 1000, List.of("coop", "solo"), out));
    }

    @Test
    void fightsFromFullHealth() {
        same("fights.txt", out -> RulesSim.fights(K, D, 1000, List.of("coop", "solo"), out));
    }

    @Test
    void tiersWithAHealer() {
        same("tiers_coop.txt", out -> RulesSim.tiers(K, D, 500, List.of("coop"), out));
    }

    @Test
    void tiersWithoutAHealer() {
        same("tiers_nh.txt", out -> RulesSim.tiers(K, D, 500, List.of("coop-nh"), out));
    }

    /** Each of the model's first 300 runs for each party, one by one: stages cleared, where it lost, potions bought, minutes. */
    @Test
    void everyRunEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "run_lines.txt");
        assertEquals(1200, want.size());
        dev.fragment.rpg.sim.SimPlayer player = new dev.fragment.rpg.sim.SimPlayer(K, D);
        String kind = null;
        Rng rng = null;
        for (String line : want) {
            String[] f = line.split(" ");
            if (!f[0].equals(kind)) {
                kind = f[0];
                rng = new Rng(77);
            }
            Run run = new Run(K, D, dev.fragment.rpg.sim.Parties.heroes(D, kind), dev.fragment.rpg.sim.Parties.allies(D, kind), rng, 2);
            run.play(player);
            StringBuilder lost = new StringBuilder();
            for (int s : run.lostAt()) lost.append(lost.length() == 0 ? "" : ",").append(s);
            String where = kind + " run " + f[1];
            assertEquals(Integer.parseInt(f[2]), run.cleared(), where + ": stages cleared");
            assertEquals(f[3], lost.length() == 0 ? "-" : lost.toString(), where + ": lost at");
            assertEquals(Integer.parseInt(f[4]), run.supplies.bought, where + ": potions bought");
            assertEquals(Double.parseDouble(f[5]), run.minutes(), 0.0, where + ": minutes");
        }
    }
}
