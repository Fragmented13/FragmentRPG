package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.Sim;

import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;

/**
 * Attribute points in whole runs and whole journeys of the simulated player, against the new enemies: every line of their logs, every roll among
 * them, is the model's ({@code rules/tools/points_runs_d20.py}): each class's plan, each of the six attributes alone, an even spread, the tile that
 * stands ready, points brought along from before the run; by the seats and on foot.
 */
class PointsRunTest {
    private static final RulesData D = Rolling.DATA;

    private interface Played {
        void play(Rules k, List<String> keys, String kind, long seed, List<String> log);
    }

    private static Rules rules(String over) {
        Rules k = Rules.play();
        k.lay("foes");
        k.set("POINTS", 1);
        int eq = over.indexOf('=');
        if (over.startsWith("PLACE=")) k.set("PLACE", over.substring(eq + 1));
        else if (eq > 0) k.set(over.substring(0, eq), Double.parseDouble(over.substring(eq + 1)));
        return k;
    }

    private static void asInTheModel(String file, String tool, Played by) throws Exception {
        List<String> bad = new ArrayList<>();
        int lines = 0;
        for (String want : Fixtures.lines("rules", "results", "d20", file)) {
            String[] w = want.split(" ", 6);
            List<String> log = new ArrayList<>();
            by.play(rules(w[0]), w[0].equals("plan") ? List.of("POINTS=1") : List.of("POINTS=1", w[0]), w[1], Long.parseLong(w[2]), log);
            log = GrowthRunTest.picksLast(log);
            lines += log.size();
            byte[] sum = MessageDigest.getInstance("SHA-256").digest(String.join("\n", log).getBytes(StandardCharsets.UTF_8));
            String hash = HexFormat.of().formatHex(sum).substring(0, 16);
            if (log.size() == Integer.parseInt(w[3]) && hash.equals(w[4])) continue;
            Path f = Files.write(Files.createDirectories(Fixtures.root().resolve("target")).resolve(file.replace(".txt", "_") + (w[0] + "_" + w[1]).replaceAll("[^A-Za-z0-9]", "_") + "_" + w[2] + ".txt"), log);
            bad.add(want + "\n    here " + log.size() + " " + hash + ", written to " + f + "; the model's: python3 rules/tools/" + tool + " SET=foes POINTS=1 "
                    + (w[0].equals("plan") ? "" : w[0]) + " seeds=" + w[2] + " parties=" + w[1]);
        }
        assertTrue(bad.isEmpty(), bad.size() + " runs differ:\n  " + String.join("\n  ", bad.subList(0, Math.min(5, bad.size()))));
        System.out.println("PointsRunTest: " + file + " played as in the model, " + lines + " lines");
    }

    @Test
    void wholeRunsPlayAsInTheModel() throws Exception {
        asInTheModel("points_runs.txt", "run_log_set_d20.py", (k, keys, kind, seed, log) -> Sim.runlogSet(k, D, "foes", String.join(" ", keys), new long[]{seed}, List.of(kind), log::add));
    }

    @Test
    void wholeJourneysPlayAsInTheModel() throws Exception {
        asInTheModel("points_journeys.txt", "run_log_journey_d20.py rolls=1", (k, keys, kind, seed, log) -> JourneySim.log(k, D, List.of(seed), List.of(kind), keys, true, log::add));
    }

    @Test
    void theBandOnFootPlacesAsInTheModel() throws Exception {
        asInTheModel("points_on_foot.txt", "run_log_journey_d20.py rolls=1 foot=1", (k, keys, kind, seed, log) -> JourneySim.log(k, D, List.of(seed), List.of(kind), keys, true, true, log::add));
    }
}
