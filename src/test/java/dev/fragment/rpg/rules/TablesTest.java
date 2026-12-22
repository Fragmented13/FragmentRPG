package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.Sim;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.rules.sim.Fixtures;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

/**
 * The simulator's tables are the model's saved tables (rules/results/d20, each made by the command its README gives)
 * character for character, which is thousands of whole runs played alike: every door, rest, die and choice. The first
 * 300 runs of each party are also held one by one, and one whole run of each line for line. The clear rates are held
 * within 3 points of the figures in the design doc's d20 tab.
 */
class TablesTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static void same(List<String> want, List<String> got, String what) {
        for (int i = 0; i < Math.min(want.size(), got.size()); i++) assertEquals(want.get(i), got.get(i), what + ", line " + (i + 1));
        assertEquals(want.size(), got.size(), what + ": number of lines");
    }

    private static void same(String file, Consumer<Consumer<String>> command) {
        same(Fixtures.lines("rules", "results", "d20", file), Fixtures.collect(command), file);
    }

    @Test
    void clearRatesAreWithinThreePointsOfTheDraftTab() {
        // "Your calls on styles, as taken" (1,000 runs, Dec 13), two fails allowed: four heroes, one hero with three
        // allies, and each without its healer
        double[] tab = {66.9, 66.6, 66.1, 62.5};
        List<String> lines = Fixtures.collect(out -> Sim.runs(K, D, 1000, new int[]{2}, List.of("coop", "solo", "coop-nh", "solo-nh"), out));
        Pattern p = Pattern.compile("fails allowed 2: .*full run\\s+([0-9.]+)%");
        List<Double> got = new ArrayList<>();
        for (String l : lines) {
            Matcher m = p.matcher(l);
            if (m.find()) got.add(Double.parseDouble(m.group(1)));
        }
        assertEquals(4, got.size());
        for (int i = 0; i < 4; i++) assertTrue(Math.abs(got.get(i) - tab[i]) <= 3.0, "party " + i + ": " + got.get(i) + "% against the tab's " + tab[i] + "%");
    }

    @Test
    void runsWithAHealer() {
        same("runs.txt", out -> Sim.runs(K, D, 1000, new int[]{1, 2, 3}, List.of("coop", "solo"), out));
    }

    @Test
    void runsWithoutAHealer() {
        same("runs_nh.txt", out -> Sim.runs(K, D, 1000, new int[]{1, 2, 3}, List.of("coop-nh", "solo-nh"), out));
    }

    @Test
    void fightsAsARunMeetsThem() {
        same("met.txt", out -> Sim.met(K, D, 1000, List.of("coop", "solo"), out));
    }

    @Test
    void fightsFromFullHealth() {
        same("fights.txt", out -> Sim.fights(K, D, 1000, List.of("coop", "solo"), out));
    }

    @Test
    void tiersForFourHeroes() {
        same("tiers_coop.txt", out -> Sim.tiers(K, D, 500, List.of("coop"), out));
    }

    @Test
    void tiersForOneHeroAndThreeAllies() {
        same("tiers_solo.txt", out -> Sim.tiers(K, D, 500, List.of("solo"), out));
    }

    /** One whole run of each party, fight by fight and roll by roll: rules/tools/run_log_d20.py's output. */
    @Test
    void aWholeRunOfEachPartyIsTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log.txt");
        assertTrue(want.size() > 3000, "the model's run log is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlog(K, D, 1, Parties.names(), out)), "run_log.txt");
    }

    /**
     * Subclasses with their prices (TRADES=1): a coop and a solo run of two sets of styles worn from the run's start,
     * roll by roll: rules/tools/run_log_trades_d20.py's output.
     */
    @Test
    void runsOfSubclassesWithTheirPricesAreTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_trades.txt");
        assertTrue(want.size() > 3000, "the model's run log of subclasses is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlogTrades(K, D, 1, out)), "run_log_trades.txt");
    }

    /**
     * The cards that paint, under what the game played before growth (SET=play070, Rules.before()): coop and solo runs on two seeds, four subclasses, and three seeds where the rarer
     * verbs fire, roll by roll with every offer and evolution: rules/tools/run_log_cards_d20.py's output.
     */
    @Test
    void runsWithTheCardsAreTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_cards.txt");
        assertTrue(want.size() > 5000, "the model's run log of the cards is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlogCards(Rules.before(), D, out)), "run_log_cards.txt");
    }

    /** What the game played before growth (SET=play070): each of the model's first 300 runs for each of the four parties, line for line. */
    @Test
    void everyRunOfTheSetThatPlaysEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_cards.txt");
        assertEquals(1200, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(Rules.before(), D, 300, Parties.names(), out)), "run_lines_cards.txt");
    }

    /** The set that plays with these keys laid over it, KEY=value as the model's setting() takes them. */
    static Rules playWith(String keys) {
        Rules k = Rules.before().copy();
        for (String kv : keys.split(" ")) k.set(kv.substring(0, kv.indexOf('=')), Double.parseDouble(kv.substring(kv.indexOf('=') + 1)));
        return k;
    }

    static final String ELEMENTS = "ELEMENTS=1 REACT=1",
            BALANCE = "SEATS=1 FRONT_STAND=1 BOSS1=0.88 GUARD_SIDE=1 STRIKE_FLOW_BY.Warrior=1.5";

    /** The enemies of three lands: every room played whole by four heroes and by one with allies, roll by roll, what each trick did counted. */
    @Test
    void everyRoomOfTheLandsPlaysAsInTheModel() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_foes.txt");
        assertTrue(want.size() > 5000, "the model's log of the rooms is missing or short");
        same(want, Fixtures.collect(out -> Sim.foes(Rules.before(), D, "", new long[]{1}, List.of("coop", "solo"), out)), "run_log_foes.txt");
    }

    /** ... and the model's first 100 runs through them for the two parties: no room comes twice while another is left. */
    @Test
    void everyRunThroughTheLandsEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_foes.txt");
        assertEquals(200, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(playWith("FOES=2"), D, 100, List.of("coop", "solo"), out)), "run_lines_foes.txt");
    }

    /** The elements (EJ): coop and solo runs on seeds 1 to 3, roll by roll, every reaction, weakness and Dazzle. */
    @Test
    void runsWithTheElementsAreTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_elements.txt");
        assertTrue(want.size() > 5000, "the model's run log of the elements is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlogSet(playWith(ELEMENTS), D, ELEMENTS, new long[]{1, 2, 3}, out)), "run_log_elements.txt");
    }

    /** The elements: the model's first 300 runs for each of the four parties. */
    @Test
    void everyRunWithTheElementsEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_elements.txt");
        assertEquals(1200, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(playWith(ELEMENTS), D, 300, Parties.names(), out)), "run_lines_elements.txt");
    }

    /** The balance keys at the model's starting values, before anything is tuned: a coop and a solo run, roll by roll. */
    @Test
    void runsWithTheBalanceKeysAreTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_balance.txt");
        assertTrue(want.size() > 1000, "the model's run log of the balance keys is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlogSet(playWith(BALANCE), D, BALANCE, new long[]{1}, out)), "run_log_balance.txt");
    }

    /** The balance keys: the model's first 100 runs for each of the four parties. */
    @Test
    void everyRunWithTheBalanceKeysEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_balance.txt");
        assertEquals(400, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(playWith(BALANCE), D, 100, Parties.names(), out)), "run_lines_balance.txt");
    }

    /** The parties of a hero alone that run_lines_lone.txt plays: the weight under 1 (SEAT_LONE, SEAT_HP_LOW). */
    static final List<String> LONE = List.of("Tank/Bear+Wolf+Owl", "Tank/Bear+Bear+Owl", "Warrior/Wolf+Wolf+Owl", "Healer/Bear+Wolf+Owl",
            "Healer/Bear+Bear+Owl");

    /** A hero alone under the set that plays: the model's first 100 runs for each of five companies, line for line. */
    @Test
    void everyRunOfAHeroAloneEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_lone.txt");
        assertEquals(500, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(Rules.before(), D, 100, LONE, out)), "run_lines_lone.txt");
    }

    /** Enemies that ask for an answer (B1, ported in B2), every key on: the Omens, Bloat, Bloodrage, Earthsplitter, the small tricks. */
    static final String BOSSES = "OMEN=1 BLOAT=3 EARTHSPLIT=1 CHIEF_WILD=2 NUMB_ANY=1";
    /** The run log keeps the witch's told Chant too (AURA=2), the only line-for-line hold on its d4 and its round. */
    static final String BOSSES_LOG = BOSSES + " AURA=2";

    /** B1: a coop and a solo run on seeds 1 and 2, roll by roll: Omens that land and break, Bursts, Earthsplitters, Chants. */
    @Test
    void runsWithTheBossesTricksAreTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_bosses.txt");
        assertTrue(want.size() > 5000, "the model's run log of B1 is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlogSet(playWith(BOSSES_LOG), D, BOSSES_LOG, new long[]{1, 2}, out)), "run_log_bosses.txt");
    }

    /** B1: the model's first 100 runs for each of the four parties, every key on. */
    @Test
    void everyRunWithTheBossesTricksEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_bosses.txt");
        assertEquals(400, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(playWith(BOSSES), D, 100, Parties.names(), out)), "run_lines_bosses.txt");
    }

    /** The Ranger (R2), behind her key: a company of hers and a party of four heroes with her in it. */
    static final String RANGER = "RANGER=1";
    static final List<String> RANGERS = List.of("Ranger/Bear+Wolf+Owl", "Tank+Warrior+Ranger+Healer");

    /** The Ranger: her runs on seeds 1 and 2, roll by roll, every Steady, Kill Draw, Follow Shot and Quarry. */
    @Test
    void runsWithTheRangerAreTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_ranger.txt");
        assertTrue(want.size() > 3000, "the model's run log of the Ranger is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlogSet(playWith(RANGER), D, Sim.BEFORE, RANGER, new long[]{1, 2}, RANGERS, out)), "run_log_ranger.txt");
    }

    /** The Ranger: the model's first 100 runs of each of her two parties. */
    @Test
    void everyRunWithTheRangerEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_ranger.txt");
        assertEquals(200, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(playWith(RANGER), D, 100, RANGERS, out)), "run_lines_ranger.txt");
    }

    /** The Skald (S2), behind her key: a company of hers and a party of four heroes with her in it. */
    static final String SKALD = "SKALD=1";
    static final List<String> SKALDS = List.of("Skald/Bear+Wolf+Owl", "Tank+Warrior+Skald+Healer");

    /** The Skald: her runs on seeds 1 and 2, roll by roll, every Refrain, War Chant, Tempo, Anthem and Encore. */
    @Test
    void runsWithTheSkaldAreTheModelsLineForLine() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_skald.txt");
        assertTrue(want.size() > 3000, "the model's run log of the Skald is missing or short");
        same(want, Fixtures.collect(out -> Sim.runlogSet(playWith(SKALD), D, Sim.BEFORE, SKALD, new long[]{1, 2}, SKALDS, out)), "run_log_skald.txt");
    }

    /** The Skald: the model's first 100 runs of each of her two parties. */
    @Test
    void everyRunWithTheSkaldEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines_skald.txt");
        assertEquals(200, want.size());
        same(want, Fixtures.collect(out -> Sim.lines(playWith(SKALD), D, 100, SKALDS, out)), "run_lines_skald.txt");
    }

    /** Each of the model's first 300 runs for each party, one by one: stages cleared, where it lost, potions bought, minutes. */
    @Test
    void everyRunEndsWhereTheModelsDid() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_lines.txt");
        assertEquals(1200, want.size());
        SimPlayer player = new SimPlayer(K, D);
        String kind = null;
        Rng rng = null;
        for (String line : want) {
            String[] f = line.split(" ");
            if (!f[0].equals(kind)) {
                kind = f[0];
                rng = new Rng(77);
            }
            Run run = new Run(K, D, Parties.heroes(D, kind), Parties.allies(D, kind), rng, 2);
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
