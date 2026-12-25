package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.TextLog;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.Fmt;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/**
 * The d20 rules' simulator, with the model's own commands (rules/rules_d20.py) and the model's own output, character
 * for character:
 *
 * <pre>
 *   fights [n=1000]     each kind of stage from full health: win rate, rounds, minutes
 *   runs [n=1000]       whole runs with one, two and three fails allowed
 *   met [n=1000]        the fights of those runs as the party meets them, the dice, the rests
 *   tiers [n=500]       runs cleared at each difficulty tier, by how often the player slips
 *   tune [n=200]        whole runs with two fails allowed, for trying a number
 *   trace [seed=1]      the first boss fight for four heroes, every roll printed
 *   lines [n=300]       one line a run for each party: stages cleared, where it lost, potions bought, minutes
 *   runlog [n=1]        whole runs fight by fight, every roll printed (rules/tools/run_log_d20.py is its twin)
 *   letsgo [n=10000]    which skill a hero lets go when a level brings one past the bar (rules/tools/lets_go_d20.py)
 *   foes                every room of the lands' enemies played whole (rules/tools/run_log_foes_d20.py); seeds=1,2 and party names
 *   journey ...         the journey (ROAD=2): {@link JourneySim}'s commands
 *   home ...            the base of operations: {@link HomeSim}'s commands
 * </pre>
 *
 * Party names choose the parties (coop solo coop-nh solo-nh). A trailing KEY=value, or KIND.key=value as in BOSS.dmg=1.9,
 * changes one rule for that call. From the repository's root: {@code mvn -q test-compile exec:java -Dexec.args="runs 1000"}.
 * "cues N" prints a fight as the stage plays it (since 0.1.32 the stage plays these rules), and "pace n" adds up how
 * long whole runs take to play by those cue lists.
 */
public final class Sim {
    private Sim() { }

    public static void main(String[] argv) {
        if (argv.length > 0 && argv[0].equals("journey")) {       // the journey's own commands: journey runs 1000, journey log seeds=1-50
            JourneySim.main(java.util.Arrays.copyOfRange(argv, 1, argv.length));
            return;
        }
        if (argv.length > 0 && argv[0].equals("home")) {          // the base of operations: home deeds 300, home careers 200
            HomeSim.main(java.util.Arrays.copyOfRange(argv, 1, argv.length));
            return;
        }
        // "play" (or SET=play): the set the game plays, SET=foes: with the new enemies, SET=play070: what it played before growth; laid first, other KEY=value over it
        List<String> said = java.util.Arrays.asList(argv);
        String set = said.contains("play") ? "play" : said.stream().filter(a -> a.startsWith("SET=")).map(a -> a.substring(4)).findFirst().orElse(null);
        Rules k = set == null ? Rules.defaults() : laid(set);
        RulesData data = RulesData.defaults();
        List<String> args = new ArrayList<>(), kinds = new ArrayList<>(), keys = new ArrayList<>();
        long[] seeds = {1, 2};
        for (String a : argv) {
            int eq = a.indexOf('=');
            if (a.equals("play") || a.startsWith("SET=")) continue;
            if (a.startsWith("seeds=")) {           // runlog-set's and foes' seeds: seeds=1,2,3 or 1-40
                seeds = JourneySim.seeds(a.substring(6)).stream().mapToLong(Long::longValue).toArray();
                continue;
            }
            if (eq > 0) {                           // KEY=value, KIND.key=value or TABLE.name=value, as the model's setting()
                if (a.startsWith("FORCE=")) k.set("FORCE", a.substring(6));     // (GROWTH) the one rule that is a word
                else k.set(a.substring(0, eq), Double.parseDouble(a.substring(eq + 1)));
                keys.add(a);
            }
            else if (a.equals("study")) kinds.addAll(Parties.study());
            else if (Parties.has(a)) kinds.add(a);
            else args.add(a);
        }
        String cmd = args.isEmpty() ? "fights" : args.get(0);
        int arg = args.size() > 1 ? Integer.parseInt(args.get(1)) : 0;
        StringBuilder buf = new StringBuilder();
        Consumer<String> out = line -> {
            buf.append(line).append('\n');
            if (buf.length() > 1 << 16) {
                System.out.print(buf);
                buf.setLength(0);
            }
        };
        List<String> two = kinds.isEmpty() ? List.of("coop", "solo") : kinds;
        switch (cmd) {
            case "tune" -> runs(k, data, arg > 0 ? arg : 200, new int[]{2}, two, out);
            case "fights" -> fights(k, data, arg > 0 ? arg : 1000, two, out);
            case "runs" -> runs(k, data, arg > 0 ? arg : 1000, new int[]{1, 2, 3}, two, out);
            case "met" -> met(k, data, arg > 0 ? arg : 1000, two, out);
            case "tiers" -> tiers(k, data, arg > 0 ? arg : 500, kinds.isEmpty() ? List.of("coop", "coop-nh") : kinds, out);
            case "lines" -> lines(k, data, arg > 0 ? arg : 300, kinds.isEmpty() ? Parties.names() : kinds, out);
            case "runlog" -> runlog(k, data, arg > 0 ? arg : 1, kinds.isEmpty() ? Parties.names() : kinds, out);
            case "runlog-trades" -> runlogTrades(k, data, arg > 0 ? arg : 1, out);
            case "runlog-cards" -> runlogCards(k, data, out);
            case "runlog-set" -> runlogSet(k, data, set == null ? "play" : set, String.join(" ", keys), seeds, kinds.isEmpty() ? List.of("coop", "solo") : kinds, out);
            case "foes" -> foes(k, data, String.join(" ", keys), seeds, kinds.isEmpty() ? List.of("coop", "solo") : kinds, out);
            case "cues" -> cues(k, data, arg > 0 ? arg : 1, out);
            case "pace" -> pace(k, data, arg > 0 ? arg : 200, kinds.isEmpty() ? List.of("coop", "solo") : kinds, out);
            case "letsgo" -> letsGo(k, data, arg > 0 ? arg : 10000, out);
            default -> trace(k, data, arg > 0 ? arg : 1, out);
        }
        System.out.print(buf);
        System.out.flush();
    }

    /**
     * A boss fight of four heroes (stage 9), as the stage will play it: every segment between two of the party's
     * answers, with its beats and each beat's cues at their times. For reading a fight's presentation without the game.
     */
    public static void cues(Rules k, RulesData data, long seed, Consumer<String> out) {
        Stage st = Run.plan(k).get(8);
        Rng rng = new Rng(seed);
        List<UnitDef> heroes = Parties.heroes(data, "coop"), allies = Parties.allies(data, "coop");
        List<Unit> party = Run.party(k, heroes, allies, st.level);
        Run.stand(k, party);
        List<Unit> foes = Run.encounter(k, data, st, rng, Run.scale(k, heroes, allies));
        dev.fragment.rpg.stage.StagePlayer stage = new dev.fragment.rpg.stage.StagePlayer(k, dev.fragment.rpg.stage.Actions.defaults(), null);
        Fight f = new Fight(k, data, party, foes, rng, new Supplies(1), stage);
        stage.watch(f.party, f.foes);
        SimPlayer player = new SimPlayer(k, data);
        int total = 0, n = 0;
        while (true) {
            Unit u = f.advance();
            dev.fragment.rpg.stage.Segment seg = stage.take();
            out.accept("segment " + (++n) + ": " + seg.length + " ms" + (u == null ? ", the fight is over" : ", then " + u.name + " answers " + f.asks()));
            for (dev.fragment.rpg.stage.Beat b : seg.beats) out.accept("  beat " + b.name + " " + b.start + ".." + b.end());
            for (String line : seg.lines()) out.accept("    " + line);
            total += seg.length;
            if (u == null) break;
            dev.fragment.rpg.stage.Plays.answer(f, player, u);
        }
        out.accept("played in " + Fmt.f(total / 1000.0, 0, 1) + " s over " + f.result.rounds + " rounds, not counting the time spent choosing");
    }

    /**
     * How long whole runs take to play, by the stage player's own cue lists: the time on screen without the time spent
     * choosing, by kind of fight and by action, beside the model's minutes for a full run.
     */
    public static void pace(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        SimPlayer player = new SimPlayer(k, data);
        dev.fragment.rpg.stage.Actions actions = dev.fragment.rpg.stage.Actions.defaults();
        int total = Run.plan(k).size();
        for (String kind : kinds) {
            List<UnitDef> heroes = Parties.heroes(data, kind), allies = Parties.allies(data, kind);
            Rng rng = new Rng(77);
            long partyMs = 0, enemyMs = 0, otherMs = 0, fullMs = 0, partyActs = 0, enemyActs = 0;
            long[] kindMs = new long[3], kindFights = new long[3];
            double fullModel = 0.0;
            int full = 0;
            for (int i = 0; i < n; i++) {
                Run run = new Run(k, data, heroes, allies, rng, 2);
                long runMs = 0;
                while (!run.over()) {           // Run.play, with a stage player listening to every fight
                    Stage st = run.stage();
                    dev.fragment.rpg.stage.StagePlayer stage = new dev.fragment.rpg.stage.StagePlayer(k, actions, null);
                    run.arrive();
                    run.settle(player);
                    Run.Door[] two = run.doors();
                    Fight f = run.enter(two == null ? Run.Door.PLAIN : player.door(run, two[0], two[1]), stage);
                    stage.watch(f.party, f.foes);
                    f.play(player);
                    dev.fragment.rpg.stage.Segment seg = stage.take();      // the whole fight as one stretch
                    long acts = 0;
                    for (dev.fragment.rpg.stage.Beat b : seg.beats) {
                        if (!b.action) continue;
                        acts += b.length;
                        if (b.unit.side == Unit.PARTY) partyMs += b.length;
                        else enemyMs += b.length;
                    }
                    otherMs += seg.length - acts;
                    runMs += seg.length;
                    kindMs[st.kind.ordinal()] += seg.length;
                    kindFights[st.kind.ordinal()]++;
                    partyActs += f.result.partyActions;
                    enemyActs += f.result.enemyActions;
                    run.done(f);
                    run.settle(player);             // a style's deed asks before the rest
                    if (run.resting()) {
                        run.rest(run.feast() ? Run.Rest.CAMP : player.rest(run));
                        run.settle(player);
                        player.drinks(run);
                        run.walk();
                    }
                }
                if (run.cleared() == total) {
                    full++;
                    fullMs += runMs;
                    fullModel += run.minutes();
                }
            }
            double actsAll = partyActs + enemyActs;
            out.accept(kind + ": " + n + " runs with two fails allowed, as the stage player times them (no choosing counted)");
            out.accept("  a fight plays in " + Fmt.f(kindMs[0] / 1000.0 / Math.max(1, kindFights[0]), 0, 0) + " s (normal), "
                    + Fmt.f(kindMs[1] / 1000.0 / Math.max(1, kindFights[1]), 0, 0) + " s (mini-boss), "
                    + Fmt.f(kindMs[2] / 1000.0 / Math.max(1, kindFights[2]), 0, 0) + " s (boss)");
            out.accept("  a party action plays in " + Fmt.f(partyMs / 1000.0 / Math.max(1, partyActs), 0, 2) + " s and an enemy's in "
                    + Fmt.f(enemyMs / 1000.0 / Math.max(1, enemyActs), 0, 2) + " s; rounds, turn openings, Burn ticks, potions and powers add "
                    + Fmt.f(otherMs / 1000.0 / Math.max(1, actsAll), 0, 2) + " s an action");
            if (full > 0) {
                out.accept("  a full run: " + Fmt.f(fullMs / 60000.0 / full, 0, 1) + " min of fights on screen, where the model counts "
                        + Fmt.f(fullModel / full, 0, 1) + " min with choosing, camps and doors (" + full + " full runs)");
            }
        }
    }

    public static void fights(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        List<Stage> stages = Run.plan(k);
        int[] picks = {1, 4, 5, 9, 13, 14, 18, 22, 23, 27};
        SimPlayer player = new SimPlayer(k, data);
        out.accept(Fmt.pad("party", -8) + " " + Fmt.pad("stage", -22) + " " + Fmt.pad("win%", 5) + " " + Fmt.pad("rounds", 6) + " "
                + Fmt.pad("min", 6) + " " + Fmt.pad("hp left", 7) + " " + Fmt.pad("downs", 6));
        for (String kind : kinds) {
            List<UnitDef> heroes = Parties.heroes(data, kind), allies = Parties.allies(data, kind);
            for (int s : picks) {
                if (s > stages.size()) continue;
                Stage st = stages.get(s - 1);
                Rng rng = new Rng(1000 + s);
                int w = 0, rounds = 0, downs = 0;
                double mins = 0.0, left = 0.0;
                for (int i = 0; i < n; i++) {
                    List<Unit> party = Run.party(k, heroes, allies, st.level);
                    Run.stand(k, party);
                    for (Unit p : party) p.sigc = st.kind == Stage.Kind.BOSS ? 50 : 0;
                    int pots = st.kind == Stage.Kind.NORMAL ? 3 : st.kind == Stage.Kind.MINI ? 4 : 5;
                    List<Unit> foes = Run.encounter(k, data, st, rng, Run.scale(k, heroes, allies));
                    Fight f = new Fight(k, data, party, foes, rng, new Supplies(pots), null);
                    Fight.Result res = f.play(player);
                    if (res.win) w++;
                    rounds += res.rounds;
                    mins += res.minutes(k);
                    downs += res.downs;
                    if (res.win) left += Run.share(party);
                }
                String label = "act " + st.act + " " + st.kind.word + ", level " + st.level;
                out.accept(Fmt.pad(kind, -8) + " " + Fmt.pad(label, -22) + " " + Fmt.f(100.0 * w / n, 5, 1) + " " + Fmt.f((double) rounds / n, 6, 1)
                        + " " + Fmt.f(mins / n, 6, 1) + " " + Fmt.f(100.0 * left / Math.max(1, w), 6, 0) + "% " + Fmt.f((double) downs / n, 6, 2));
            }
        }
    }

    public static void runs(Rules k, RulesData data, int n, int[] allowedList, List<String> kinds, Consumer<String> out) {
        List<Stage> stages = Run.plan(k);
        SimPlayer player = new SimPlayer(k, data);
        int total = stages.size();
        for (String kind : kinds) {
            List<UnitDef> heroes = Parties.heroes(data, kind), allies = Parties.allies(data, kind);
            for (int allowed : allowedList) {
                Rng rng = new Rng(77);
                int[] acts = new int[3];
                double minsFull = 0.0, minsAll = 0.0;
                int[] lost = new int[3];
                Run.Tally b1 = new Run.Tally();
                for (int i = 0; i < n; i++) {
                    Run run = new Run(k, data, heroes, allies, rng, allowed);
                    run.play(player);
                    Run.Tally t = run.tally;
                    b1.omens += t.omens;
                    b1.omenPips += t.omenPips;
                    b1.omenStaggers += t.omenStaggers;
                    b1.omenLanded += t.omenLanded;
                    b1.omenGuarded += t.omenGuarded;
                    b1.omenEaten += t.omenEaten;
                    b1.bloats += t.bloats;
                    b1.chants += t.chants;
                    b1.chantsCut += t.chantsCut;
                    b1.partyActions += t.partyActions;
                    b1.guards += t.guards;
                    b1.verses += t.verses;
                    b1.verseHits += t.verseHits;
                    b1.versesFed += t.versesFed;
                    b1.warChants += t.warChants;
                    b1.tempos += t.tempos;
                    b1.anthems += t.anthems;
                    b1.encores += t.encores;
                    for (int a = 0; a < 4; a++) for (int c = 0; c < 4; c++) b1.verseTurned[a][c] += t.verseTurned[a][c];
                    for (int a = 0; a < 3; a++) if (run.cleared() >= k.ACT_STAGES * (a + 1)) acts[a]++;
                    minsAll += run.minutes();
                    if (run.cleared() == total) minsFull += run.minutes();
                    for (int s : run.lostAt()) lost[stages.get(s - 1).kind.ordinal()]++;
                }
                int tot = Math.max(1, lost[0] + lost[1] + lost[2]);
                out.accept(Fmt.pad(kind, -7) + " fails allowed " + allowed + ": act 1 " + Fmt.f(100.0 * acts[0] / n, 5, 1) + "%  act 2 "
                        + Fmt.f(100.0 * acts[1] / n, 5, 1) + "%  full run " + Fmt.f(100.0 * acts[2] / n, 5, 1) + "%   a full run takes "
                        + Fmt.f(minsFull / Math.max(1, acts[2]), 5, 1) + " min, any run " + Fmt.f(minsAll / n, 5, 1) + "   losses: normal "
                        + Fmt.f(100.0 * lost[0] / tot, 2, 0) + "% mini " + Fmt.f(100.0 * lost[1] / tot, 2, 0) + "% boss "
                        + Fmt.f(100.0 * lost[2] / tot, 2, 0) + "%");
                if (k.SKALD != 0) {             // (S3) the Skald's, a run (Java's alone: the model's runs print no such line)
                    int[][] t = b1.verseTurned;
                    out.accept("        S3, a run: Verses spent " + Fmt.f((double) b1.verses / n, 0, 2) + " (a hit made " + Fmt.f((double) b1.verseHits / n, 0, 2)
                            + "), fed by her hits " + Fmt.f((double) b1.versesFed / n, 0, 2) + "; turned miss>graze " + Fmt.f((double) t[0][1] / n, 0, 2)
                            + " miss>hit " + Fmt.f((double) t[0][2] / n, 0, 2) + " miss>crit " + Fmt.f((double) t[0][3] / n, 0, 2)
                            + " graze>hit " + Fmt.f((double) t[1][2] / n, 0, 2) + " graze>crit " + Fmt.f((double) t[1][3] / n, 0, 2)
                            + "; War Chants " + Fmt.f((double) b1.warChants / n, 0, 2) + " Tempos " + Fmt.f((double) b1.tempos / n, 0, 2)
                            + " Anthems " + Fmt.f((double) b1.anthems / n, 0, 2) + " Encores " + Fmt.f((double) b1.encores / n, 0, 2));
                }
                if (k.omens() || k.AURA == 2 || k.CHIEF_WILD == 2) {      // (B1) what the Omens did, and Guard's share of the party's actions
                    out.accept("        B1, a run: Omens " + Fmt.f((double) b1.omens / n, 0, 2) + " (Bursts " + Fmt.f((double) b1.bloats / n, 0, 2)
                            + "), broken by pips " + Fmt.f((double) b1.omenPips / n, 0, 2) + ", by a Stagger " + Fmt.f((double) b1.omenStaggers / n, 0, 2)
                            + ", landed " + Fmt.f((double) b1.omenLanded / n, 0, 2) + "; blows landed on a Guard " + b1.omenGuarded + " of "
                            + (b1.omenGuarded + b1.omenEaten) + "; Chants " + Fmt.f((double) b1.chants / n, 0, 2) + " (cancelled "
                            + Fmt.f((double) b1.chantsCut / n, 0, 2) + "); Guard " + Fmt.f(100.0 * b1.guards / Math.max(1, b1.partyActions), 0, 1)
                            + "% of party actions");
                }
            }
        }
    }

    /** A row of letsGo: the bar's limit, and what a class lets go in place of classes.json's pick ("" for the new skill). */
    private record Pick(String name, int carry, java.util.Map<String, String> instead, List<String> kinds) { }

    /**
     * Which skill a hero lets go when a level brings one past the bar (Angel, Dec 12): rules/tools/lets_go_d20.py's rows
     * and draws (n runs of a party from one Rng(77), two fails allowed; on 1,000 runs it prints that tool's numbers), on
     * as many runs as the Java rules play in the time. Every class keeps its own pick (classes.json letsGo) in a row that
     * changes another's.
     */
    public static void letsGo(Rules base, RulesData data, int n, Consumer<String> out) {
        List<String> both = List.of("coop", "solo");
        List<Pick> rows = new ArrayList<>();
        java.util.Map<String, String> newest = new java.util.HashMap<>();
        for (UnitDef d : data.heroes()) newest.put(d.name, "");
        rows.add(new Pick("every skill", 0, java.util.Map.of(), both));
        rows.add(new Pick("the newest", base.CARRY, newest, both));
        rows.add(new Pick("LETS_GO", base.CARRY, java.util.Map.of(), both));
        for (String cls : List.of("Tank", "Warrior", "Healer", "Mage")) {
            UnitDef d = data.hero(cls);
            for (Skill x : d.kitAt(15)) {
                if (x.strike || (!d.letsGo.isEmpty() && d.letsGo.get(0) == x)) continue;
                rows.add(new Pick(cls + " " + x.name, base.CARRY, java.util.Map.of(cls, x.name), cls.equals("Mage") ? both : List.of("coop")));
            }
        }
        record Job(int row, String kind) { }
        List<Job> jobs = new ArrayList<>();
        for (int r = 0; r < rows.size(); r++) for (String kind : rows.get(r).kinds()) jobs.add(new Job(r, kind));
        java.util.Map<Job, Double> got = new java.util.concurrent.ConcurrentHashMap<>();
        jobs.parallelStream().forEach(job -> {
            Pick row = rows.get(job.row());
            Rules k = base.copy();
            k.CARRY = row.carry();
            SimPlayer sim = new SimPlayer(k, data);
            Player p = new Player() {
                @Override
                public Quick quick(Fight f, Unit u) {
                    return sim.quick(f, u);
                }

                @Override
                public Order order(Fight f, Unit u) {
                    return sim.order(f, u);
                }

                @Override
                public int flip(Fight f, Roll roll) {
                    return sim.flip(f, roll);
                }

                @Override
                public boolean onrush(Fight f, Unit u) {
                    return sim.onrush(f, u);
                }

                @Override
                public Run.Door door(Run run, Run.Door a, Run.Door b) {
                    return sim.door(run, a, b);
                }

                @Override
                public Run.Rest rest(Run run) {
                    return sim.rest(run);
                }

                @Override
                public void drinks(Run run) {
                    sim.drinks(run);
                }

                @Override
                public Skill leave(Run run, Run.Learn l) {
                    String want = row.instead().get(l.member().name);
                    if (want == null) return sim.leave(run, l);
                    Skill s = want.isEmpty() ? l.learned() : data.skill(want);
                    return l.options().contains(s) ? s : l.learned();
                }
            };
            Rng rng = new Rng(77);
            int won = 0, total = Run.plan(k).size();
            for (int i = 0; i < n; i++) {
                Run run = new Run(k, data, Parties.heroes(data, job.kind()), Parties.allies(data, job.kind()), rng, 2);
                run.play(p);
                if (run.cleared() == total) won++;
            }
            got.put(job, 100.0 * won / n);
        });
        out.accept(n + " runs a row, two fails allowed; the share of runs cleared");
        out.accept(Fmt.pad("lets go", -22) + " " + Fmt.pad("coop", 6) + " " + Fmt.pad("solo", 6));
        for (int r = 0; r < rows.size(); r++) {
            Double c = got.get(new Job(r, "coop")), so = got.get(new Job(r, "solo"));
            out.accept(Fmt.pad(rows.get(r).name(), -22) + " " + Fmt.f(c, 6, 1) + " " + (so == null ? Fmt.pad("", 6) : Fmt.f(so, 6, 1)));
        }
    }

    /** One fight as a run met it. */
    private record Met(Stage st, double healthIn, int potionsIn, Fight.Result res, double minutes, double healthLeft, int drunk, int dice) { }

    private static String f1(double x) {
        return Fmt.f(x, 0, 1);
    }

    private static String f2(double x) {
        return Fmt.f(x, 0, 2);
    }

    /** Fights as a run meets them; then the dice, the ranks, the rests and the doors of those runs. */
    public static void met(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        SimPlayer player = new SimPlayer(k, data);
        int total = Run.plan(k).size();
        UnitDef.Power[] powers = UnitDef.Power.COUNTED.toArray(new UnitDef.Power[0]);
        for (String kind : kinds) {
            List<UnitDef> heroes = Parties.heroes(data, kind), allies = Parties.allies(data, kind);
            Rng rng = new Rng(77);
            List<Met> seen = new ArrayList<>();
            List<Run> full = new ArrayList<>();
            for (int i = 0; i < n; i++) {
                Run run = new Run(k, data, heroes, allies, rng, 2);
                while (!run.over()) {
                    Stage st = run.stage();
                    run.arrive();
                    run.settle(player);
                    Run.Door[] doors = run.doors();
                    Fight f = run.enter(doors == null ? Run.Door.PLAIN : player.door(run, doors[0], doors[1]), null);
                    double in = Run.share(run.party);
                    int pots = run.supplies.potions;
                    Fight.Result res = f.play(player);
                    seen.add(new Met(st, in, pots, res, res.minutes(k), Run.share(run.party), pots - run.supplies.potions, run.spent()));
                    run.done(f);
                    run.settle(player);             // a style's deed asks before the rest
                    if (run.resting()) {
                        run.rest(run.feast() ? Run.Rest.CAMP : player.rest(run));
                        run.settle(player);
                        player.drinks(run);
                        run.walk();
                    }
                }
                if (run.cleared() == total) full.add(run);
            }
            long rep = 0, pa = 0;
            for (Met m : seen) {
                rep += m.res.repeats;
                pa += m.res.partyActions;
            }
            out.accept(kind + ": " + n + " runs with two fails allowed, " + f1(100.0 * full.size() / n) + "% cleared, " + f1(100.0 * rep / pa)
                    + "% of party actions repeat the last order");
            out.accept("  stage   act  fights  won%  rounds   min  health in  health left  potions in  drunk  downs");
            for (int act = 1; act <= 3; act++) {
                for (Stage.Kind sk : Stage.Kind.values()) {
                    List<Met> fs = new ArrayList<>(), won = new ArrayList<>();
                    for (Met m : seen) {
                        if (m.st.act != act || m.st.kind != sk) continue;
                        fs.add(m);
                        if (m.res.win) won.add(m);
                    }
                    int m = fs.size();
                    if (m == 0) continue;
                    long rounds = 0, potsIn = 0, drunk = 0, downs = 0;
                    double[] mins = new double[m], in = new double[m], left = new double[won.size()];
                    for (int i = 0; i < m; i++) {
                        Met x = fs.get(i);
                        rounds += x.res.rounds;
                        potsIn += x.potionsIn;
                        drunk += x.drunk;
                        downs += x.res.downs;
                        mins[i] = x.minutes;
                        in[i] = x.healthIn;
                    }
                    for (int i = 0; i < left.length; i++) left[i] = won.get(i).healthLeft;
                    out.accept("  " + Fmt.pad(sk.word, -6) + " " + Fmt.d(act, 4) + "  " + Fmt.d(m, 6) + "  " + Fmt.f(100.0 * won.size() / m, 4, 1) + "  "
                            + Fmt.f((double) rounds / m, 6, 1) + "  " + Fmt.f(Stats.sum(mins, m) / m, 4, 1) + "  " + Fmt.f(100.0 * Stats.sum(in, m) / m, 8, 0)
                            + "%  " + Fmt.f(100.0 * Stats.sum(left, left.length) / Math.max(1, won.size()), 10, 0) + "%  " + Fmt.f((double) potsIn / m, 10, 1)
                            + "  " + Fmt.f((double) drunk / m, 5, 1) + "  " + Fmt.f((double) downs / m, 5, 2));
                }
            }
            int fights = seen.size();
            String[] who = {"the party's", "the enemies'"};
            for (int side = 0; side < 2; side++) {
                long[] d = new long[4];
                for (Met m : seen) for (int i = 0; i < 4; i++) d[i] += m.res.degrees[side][i];
                double t = Math.max(1, d[0] + d[1] + d[2] + d[3]);
                out.accept("  " + who[side] + " rolls: crit " + f1(100 * d[Dice.CRIT] / t) + "%, hit " + f1(100 * d[Dice.HIT] / t) + "%, graze "
                        + f1(100 * d[Dice.GRAZE] / t) + "%, miss " + f1(100 * d[Dice.MISS] / t) + "%  (" + f1(t / fights) + " a fight)");
            }
            long[] at = new long[2], fell = new long[2], lost = new long[2];
            double[][] hurt = new double[2][fights];
            long flips = 0, diced = 0, ea = 0, strikes = 0, skills = 0, guards = 0, sigs = 0, powerActs = 0;
            long cowed = 0, cowering = 0, stood = 0, numbed = 0, sides = 0, steps = 0, paybacks = 0, glows = 0, vigils = 0;
            long[] pw = new long[powers.length];
            for (int i = 0; i < fights; i++) {
                Fight.Result r = seen.get(i).res;
                for (int j = 0; j < 2; j++) {
                    at[j] += r.aimed[j];
                    hurt[j][i] = r.hurt[j];
                    fell[j] += r.fell[j];
                    lost[j] += r.staggered[j];
                }
                flips += r.flips;
                if (seen.get(i).dice > 0) diced++;
                ea += r.enemyActions;
                strikes += r.strikes;
                skills += r.skills;
                guards += r.guards;
                sigs += r.signatures;
                powerActs += r.powerActions;
                for (int j = 0; j < pw.length; j++) pw[j] += r.powers[j];
                cowed += r.cowed;
                cowering += r.cowering;
                stood += r.stoodBack;
                numbed += r.numbed;
                sides += r.sidesteps;
                steps += r.stepIns;
                paybacks += r.paybacks;
                glows += r.afterglows;
                vigils += r.vigils;
            }
            double[] hurtSum = {Stats.sum(hurt[0], fights), Stats.sum(hurt[1], fights)};
            double hurtAll = Math.max(1.0, Stats.sum(hurtSum, 2));
            long atAll = Math.max(1, at[0] + at[1]);
            out.accept("  enemy attacks read against the front rank " + f1(100.0 * at[0] / atAll) + "%, the back rank " + f1(100.0 * at[1] / atAll)
                    + "%; damage taken in front " + f1(100.0 * hurtSum[0] / hurtAll) + "%, behind " + f1(100.0 * hurtSum[1] / hurtAll) + "%");
            out.accept("  flips used a fight " + f2(flips / (double) fights) + "; fights with an elite or an ambush from the Dungeon's dice "
                    + f1(100.0 * diced / fights) + "%");
            double did = strikes + skills + guards + sigs + powerActs;
            out.accept("  party turns: a skill " + f1(100 * skills / did) + "%, a Strike " + f1(100 * strikes / did) + "%, Guard " + f1(100 * guards / did)
                    + "%, the Signature " + f1(100 * sigs / did) + "%; rolls weakened by a Stagger: the enemies' " + f1(100.0 * lost[1] / Math.max(1, ea))
                    + "% of their turns, the party's " + f1(100.0 * lost[0] / Math.max(1.0, did)) + "%; of those who fell, "
                    + Fmt.f(100.0 * fell[0] / Math.max(1, fell[0] + fell[1]), 0, 0) + "% stood in front");
            double nf = fights;
            out.accept("  class powers used a fight: Grit " + f2(pw[0] / nf) + ", Onrush " + f2(pw[1] / nf) + ", Draw Deep " + f2(pw[2] / nf) + ", Daybreak "
                    + f2(pw[3] / nf) + "; undead a Daybreak cowed " + f2(cowed / nf) + " a fight, enemy turns spent cowering "
                    + f1(100.0 * cowering / Math.max(1, ea + cowering)) + "%");
            out.accept("  tricks a fight: a Zombie stood back up " + f2(stood / nf) + " times, a Rend numbed " + f2(numbed / nf) + " times");
            out.accept("  a fight: sidesteps " + f2(sides / nf) + ", Step In " + f2(steps / nf) + ", Payback " + f2(paybacks / nf) + ", Afterglow "
                    + f2(glows / nf) + ", Vigil " + f2(vigils / nf));
            if (!full.isEmpty()) {
                double m = full.size();
                long camps = 0, breathers = 0, on = 0, food = 0, bought = 0, gained = 0, spent = 0, ambushes = 0;
                long[] doors = new long[Run.Door.values().length], runPw = new long[powers.length];
                for (Run r : full) {
                    camps += r.tally.camps;
                    breathers += r.tally.breathers;
                    on += r.tally.wentOn;
                    food += r.tally.food;
                    bought += r.supplies.bought;
                    gained += r.tally.diceGained;
                    spent += r.tally.diceSpent;
                    ambushes += r.tally.ambushes;
                    for (int j = 0; j < doors.length; j++) doors[j] += r.tally.doors[j];
                    for (int j = 0; j < runPw.length; j++) runPw[j] += r.tally.powers[j];
                }
                out.accept("  a full run: camps " + f1(camps / m) + ", breathers " + f1(breathers / m) + ", went on " + f1(on / m) + "; food found "
                        + f1(food / m) + "; potions bought " + f1(bought / m) + "; fights a level behind " + f1(0 / m) + "; the Dungeon's dice gained "
                        + f1(gained / m) + ", spent " + f1(spent / m) + " (ambushes " + f1(ambushes / m) + ")");
                StringBuilder b = new StringBuilder("  class powers used in a full run: ");
                for (int j = 0; j < powers.length; j++) b.append(j == 0 ? "" : ", ").append(powers[j].label).append(' ').append(f1(runPw[j] / m));
                out.accept(b.toString());
                b = new StringBuilder("  doors taken in a full run: ");
                for (int j = 0; j < doors.length; j++) b.append(j == 0 ? "" : ", ").append(Run.Door.values()[j].word).append(' ').append(f1(doors[j] / m));
                out.accept(b.toString());
            }
        }
    }

    /** Full runs cleared with two fails allowed, at each tier, by a player who slips never, 1 turn in 10 and 1 in 5. */
    public static void tiers(Rules base, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        StringBuilder head = new StringBuilder("tier  enemy damage   ");
        for (int i = 0; i < kinds.size(); i++) head.append(i == 0 ? "" : "   ").append(Fmt.pad(kinds.get(i), -24));
        out.accept(head + "   (never slips / 1 turn in 10 / 1 turn in 5)");
        double[] slips = {0.0, 0.1, 0.2};
        for (int tier = 0; tier <= 4; tier++) {
            StringBuilder cells = new StringBuilder();
            for (int c = 0; c < kinds.size(); c++) {
                String kind = kinds.get(c);
                if (c > 0) cells.append("   ");
                for (int j = 0; j < slips.length; j++) {
                    Rules k = base.copy();
                    k.SLIP = slips[j];
                    k.TIER = tier;
                    SimPlayer player = new SimPlayer(k, data);
                    Rng rng = new Rng(77);
                    int full = 0, total = Run.plan(k).size();
                    for (int i = 0; i < n; i++) {
                        Run run = new Run(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), rng, 2);
                        run.play(player);
                        if (run.cleared() == total) full++;
                    }
                    cells.append(j == 0 ? "" : " / ").append(Fmt.f(100.0 * full / n, 5, 1)).append('%');
                }
            }
            out.accept(Fmt.d(tier, 4) + "  x " + Fmt.f(1.0 + base.TIER_STEP * tier, 0, 2) + "         " + cells);
        }
    }

    /** One line a unit, as the model's "trace" heads a fight. */
    public static String sheet(Unit u) {
        String s = Fmt.pad(u.name, -18) + " L" + u.level + " " + Fmt.pad(u.rank.word, -5) + " hp " + Fmt.d(u.maxHp, 3) + " power " + Fmt.f(u.power, 4, 1)
                + " magic " + Fmt.f(u.magic, 4, 1) + " speed " + Fmt.d(u.speed, 2) + " Armour " + Fmt.d(u.armour, 2) + " Ward " + Fmt.d(u.ward, 2)
                + " mana " + Fmt.d((long) u.maxMana, 3) + " flow " + Fmt.f(u.flow, 4, 1) + " flips " + u.flips;
        if (u.classPower != null) s += " " + u.classPower.label + " " + u.uses;
        if (u.hero) s += (" sidesteps " + u.sides + " " + (u.reaction != null ? u.reaction.label : "")).stripTrailing();
        return s;
    }

    /** The first boss fight for four heroes, roll by roll: the model's "trace". */
    public static void trace(Rules k, RulesData data, long seed, Consumer<String> out) {
        Stage st = Run.plan(k).get(8);
        Rng rng = new Rng(seed);
        List<UnitDef> heroes = Parties.heroes(data, "coop"), allies = Parties.allies(data, "coop");
        List<Unit> party = Run.party(k, heroes, allies, st.level);
        Run.stand(k, party);
        List<Unit> foes = Run.encounter(k, data, st, rng, Run.scale(k, heroes, allies));
        for (Unit u : party) out.accept(sheet(u));
        for (Unit u : foes) out.accept(sheet(u));
        Fight f = new Fight(k, data, party, foes, rng, new Supplies(1), new TextLog(out));
        Fight.Result r = f.play(new SimPlayer(k, data));
        out.accept("{'win': " + (r.win ? "True" : "False") + ", 'rounds': " + r.rounds + ", 'pa': " + r.partyActions + ", 'ea': " + r.enemyActions
                + ", 'downs': " + r.downs + ", 'flips': " + r.flips + "}");
    }

    /**
     * Every room of the lands' enemies (FOES) played whole from full health at the level it is met, roll by roll:
     * rules/tools/run_log_foes_d20.py's lines (give it Rules.before()).
     */
    public static void foes(Rules base, RulesData data, String keys, long[] seeds, List<String> kinds, Consumer<String> out) {
        Rules k = base.copy();
        k.set("FOES", 2);
        for (dev.fragment.rpg.rules.foes.Foes.Room r : k.foes().rooms()) {
            Stage st = roomStage(k, r);
            for (long seed : seeds) {
                for (String kind : kinds) {
                    out.accept("room " + r.id() + ", " + kind + ", seed " + seed + (keys.isEmpty() ? "" : " " + keys));
                    Fight f = roomFight(k, data, r, kind, seed, new TextLog(out));
                    Fight.Result res = f.play(new SimPlayer(k, data));
                    StringBuilder left = new StringBuilder(), did = new StringBuilder();
                    for (Unit p : f.party) left.append(left.length() == 0 ? "" : "/").append(p.hp);
                    res.tricks.forEach((what, n) -> did.append(did.length() == 0 ? "" : ", ").append(what).append(' ').append(n));
                    out.accept("-> " + (res.win ? "won" : "lost") + " in " + res.rounds + " rounds, flips " + res.flips + ", downs " + res.downs + ", potions " + f.supplies.potions
                            + ", health " + left + "; " + (did.length() == 0 ? "no trick" : did));
                }
            }
        }
    }

    /** The stage a room is met at (foes_d20.py's stage_of): a day's first in its land, 1, 4 or 7; the mini-boss 5, the boss 9. */
    static Stage roomStage(Rules k, dev.fragment.rpg.rules.foes.Foes.Room r) {
        int at = switch (r.day()) {
            case "1" -> 0;
            case "2" -> 3;
            case "3" -> 6;
            case "mini" -> 4;
            default -> 8;
        };
        return Run.plan(k).get(9 * (r.land() - 1) + at);
    }

    static Fight roomFight(Rules k, RulesData data, dev.fragment.rpg.rules.foes.Foes.Room r, String kind, long seed, dev.fragment.rpg.rules.FightLog log) {
        Stage st = roomStage(k, r);
        List<UnitDef> heroes = Parties.heroes(data, kind), allies = Parties.allies(data, kind);
        List<Unit> party = Run.party(k, heroes, allies, st.level);
        if (k.grows()) for (Unit p : party) {       // (GROWTH) a hero met outside a run has its moves' plain growth
            if (p.hero) dev.fragment.rpg.rules.growth.Grown.put(k, data.growth(), p, null);
        }
        Run.stand(k, party);
        for (Unit p : party) p.sigc = st.kind == Stage.Kind.BOSS ? 50 : 0;
        int potions = st.kind == Stage.Kind.BOSS ? 5 : st.kind == Stage.Kind.MINI ? 4 : 3;
        List<Unit> foes = dev.fragment.rpg.rules.foes.Foes.stand(k, data, r.foes(), st, Run.scale(k, heroes, allies));
        return new Fight(k, data, party, foes, new Rng(seed), new Supplies(potions), log);
    }

    /** Python's repr of a float: the shortest digits that read back as the same number, which is Java's too. */
    private static String repr(double x) {
        return Double.toString(x);
    }

    /** One line for each of the first n runs of each party, from Rng(77) with two fails allowed. */
    public static void lines(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        SimPlayer player = new SimPlayer(k, data);
        for (String kind : kinds) {
            Rng rng = new Rng(77);
            for (int i = 1; i <= n; i++) {
                Run run = new Run(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), rng, 2);
                run.play(player);
                out.accept(kind + " " + i + " " + run.cleared() + " " + lostAt(run) + " " + run.supplies.bought + " " + repr(run.minutes()));
            }
        }
    }

    private static String lostAt(Run run) {
        StringBuilder lost = new StringBuilder();
        for (int s : run.lostAt()) lost.append(lost.length() == 0 ? "" : ",").append(s);
        return lost.length() == 0 ? "-" : lost.toString();
    }

    /**
     * The first n runs of each party, fight by fight: a line for who goes in and what they carry, the fight's own log,
     * a line for how it ended; then the run's line. For finding where a port and the model part ways.
     */
    public static void runlog(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        runlog(k, data, n, kinds, java.util.Map.of(), out);
    }

    /** The sets of styles rules/tools/run_log_trades_d20.py starts its heroes in, by class. */
    static final java.util.List<java.util.Map.Entry<String, java.util.Map<String, UnitDef.Style>>> TRADE_SETS = java.util.List.of(
            java.util.Map.entry("A", java.util.Map.of("Mage", UnitDef.Style.FIRE, "Warrior", UnitDef.Style.CRUSADER, "Healer", UnitDef.Style.DAWN, "Tank", UnitDef.Style.WARDEN)),
            java.util.Map.entry("B", java.util.Map.of("Mage", UnitDef.Style.ICE, "Warrior", UnitDef.Style.BERSERKER, "Healer", UnitDef.Style.SEER, "Tank", UnitDef.Style.JUGGERNAUT)));

    /**
     * rules/tools/run_log_trades_d20.py's twin: with TRADES=1, a coop and a solo run of each set of styles, every hero
     * starting the run in its set's style (Run.startIn), fight by fight.
     */
    public static void runlogTrades(Rules base, RulesData data, int n, Consumer<String> out) {
        Rules k = base.copy();
        k.set("TRADES", 1);
        for (java.util.Map.Entry<String, java.util.Map<String, UnitDef.Style>> set : TRADE_SETS) {
            StringBuilder head = new StringBuilder("set " + set.getKey() + ", TRADES=1:");
            String[] order = {"Tank", "Warrior", "Mage", "Healer"};
            for (int i = 0; i < order.length; i++) head.append(i == 0 ? " " : ", ").append(order[i]).append(' ').append(set.getValue().get(order[i]).word);
            out.accept(head.toString());
            runlog(k, data, n, List.of("coop", "solo"), set.getValue(), out);
        }
    }

    /** runlog, each hero starting the run in the style its class has in start (none if absent). */
    public static void runlog(Rules k, RulesData data, int n, List<String> kinds, java.util.Map<String, UnitDef.Style> start, Consumer<String> out) {
        SimPlayer player = new SimPlayer(k, data);
        TextLog log = new TextLog(out);
        for (String kind : kinds) {
            Rng rng = new Rng(77);
            for (int i = 1; i <= n; i++) {
                Run run = new Run(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), rng, 2);
                for (int seat = 0; seat < run.heroes.size(); seat++) {
                    UnitDef.Style st = start.get(run.heroes.get(seat).name);
                    if (st != null) run.startIn(run.party.get(seat), st);
                }
                playRunLogged(run, player, out);
                out.accept("run " + kind + " " + i + ": cleared " + run.cleared() + " lost " + lostAt(run) + " bought " + run.supplies.bought
                        + " mins " + repr(run.minutes()));
            }
        }
    }

    /** A whole run fight by fight, with the cards' lines where the model's run log prints them. */
    static void playRunLogged(Run run, SimPlayer player, Consumer<String> out) {
        while (!run.over()) {
            run.arrive();
            run.settle(player);
            Run.Door[] doors = run.doors();
            Run.Door door = doors == null ? Run.Door.PLAIN : player.door(run, doors[0], doors[1]);
            Stage st = run.stage();
            // the fight is made inside enter(), and its first line (the order) comes with it: head it first
            List<String> held = new ArrayList<>();
            for (String line : run.notes()) out.accept(line);     // the cards' offers at the level-up (CARDS)
            Fight f = run.enter(door, new TextLog(held::add));
            f.chooser = player;
            StringBuilder b = new StringBuilder("stage " + st.stage + ":");
            for (Unit p : f.party) b.append(' ').append(p.name).append(' ').append(p.hp).append('/').append(p.maxHp);
            b.append(" |");
            for (int j = 0; j < f.foes.size(); j++) {
                Unit e = f.foes.get(j);
                b.append(j == 0 ? " " : ", ").append(e.name).append(e.affix != null ? " (" + e.affix.word + ")" : "").append(' ').append(e.maxHp);
            }
            b.append(" | potions ").append(run.supplies.potions).append(" food ").append(run.supplies.food).append(" dice ").append(run.dice())
                    .append(f.ambush ? " ambush" : "");
            out.accept(b.toString());
            for (String line : held) out.accept(line);
            held.clear();
            Fight.Result res = playLogged(f, player, held, out);
            out.accept("-> " + (res.win ? "won" : "lost") + " in " + res.rounds + " rounds, flips " + res.flips + ", downs " + res.downs);
            run.done(f);
            run.settle(player);             // a style's deed asks before the rest
            for (String line : run.notes()) out.accept(line);     // the evolutions (CARDS)
            if (run.resting()) {
                run.rest(run.feast() ? Run.Rest.CAMP : player.rest(run));
                run.settle(player);
                for (String line : run.notes()) out.accept(line);     // the offers at a camp's level-up
                player.drinks(run);
                run.walk();
            }
        }
    }

    /**
     * The runs of rules/tools/run_log_cards_d20.py, under what the game played before growth (give it Rules.before()): coop and solo on
     * seeds 77 and 78, four subclasses, coop on 4, 12, 14 and 51.
     */
    public static void runlogCards(Rules k, RulesData data, Consumer<String> out) {
        SimPlayer player = new SimPlayer(k, data);
        Object[][] runs = {{"coop", 77L, java.util.Map.of()}, {"solo", 77L, java.util.Map.of()}, {"coop", 78L, java.util.Map.of()},
                {"solo", 78L, java.util.Map.of()}, {"coop", 77L, TRADE_SETS.get(0).getValue()}, {"coop", 4L, java.util.Map.of()},
                {"coop", 12L, java.util.Map.of()}, {"coop", 14L, java.util.Map.of()}, {"coop", 51L, java.util.Map.of()}};
        for (Object[] x : runs) {
            String kind = (String) x[0];
            @SuppressWarnings("unchecked")
            java.util.Map<String, UnitDef.Style> start = (java.util.Map<String, UnitDef.Style>) x[2];
            StringBuilder head = new StringBuilder("run " + kind + ", seed " + x[1] + ", SET=" + BEFORE);
            for (String c : new String[]{"Tank", "Warrior", "Mage", "Healer"}) if (start.containsKey(c)) head.append(", ").append(c).append(' ').append(start.get(c).word);
            out.accept(head.toString());
            Run run = new Run(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), new Rng((Long) x[1]), 2);
            for (int seat = 0; seat < run.heroes.size(); seat++) {
                UnitDef.Style st = start.get(run.heroes.get(seat).name);
                if (st != null) run.startIn(run.party.get(seat), st);
            }
            playRunLogged(run, player, out);
            out.accept("run " + kind + ": cleared " + run.cleared() + " lost " + lostAt(run) + " bought " + run.supplies.bought + " mins " + repr(run.minutes()));
        }
    }

    /**
     * The runs of rules/tools/run_log_set_d20.py: under k (the set that plays with the keys given laid over it), a coop
     * and a solo run on each seed; keys is how the header names them ("ELEMENTS=1 REACT=1").
     */
    public static void runlogSet(Rules k, RulesData data, String keys, long[] seeds, Consumer<String> out) {
        runlogSet(k, data, BEFORE, keys, seeds, List.of("coop", "solo"), out);
    }

    /** What the game played before growth (Rules.before()), as the model names it: the older fixtures' set. */
    public static final String BEFORE = "play070";

    /** One of the model's sets by its name: play, foes (the game with the new enemies), play070. */
    static Rules laid(String set) {
        if (set.equals(BEFORE)) return Rules.before();
        Rules k = Rules.play();
        if (!set.equals("play")) k.lay(set);
        return k;
    }

    /** runlogSet for these parties (written out or named), in this order (the tool's parties=); set: the name of k's (the tool's SET=). */
    public static void runlogSet(Rules k, RulesData data, String set, String keys, long[] seeds, List<String> kinds, Consumer<String> out) {
        SimPlayer player = new SimPlayer(k, data);
        for (long seed : seeds) {
            for (String kind : kinds) {
                out.accept("run " + kind + ", seed " + seed + ", SET=" + set + " " + keys);
                Run run = new Run(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), new Rng(seed), 2);
                playRunLogged(run, player, out);
                out.accept("run " + kind + ": cleared " + run.cleared() + " lost " + lostAt(run) + " bought " + run.supplies.bought + " mins " + repr(run.minutes()));
            }
        }
    }

    /** Plays a fight whose log collects in held, passing each line on as it comes. */
    private static Fight.Result playLogged(Fight f, SimPlayer player, List<String> held, Consumer<String> out) {
        if (f.k.grows()) {              // (GROWTH) at once: stepped, it plays the same (GrowthFightTest)
            f.play(player);
            for (String line : held) out.accept(line);
            held.clear();
            return f.result;
        }
        for (Unit u = f.advance(); ; u = f.advance()) {
            for (String line : held) out.accept(line);
            held.clear();
            if (u == null) break;
            switch (f.asks()) {
                case ORDER -> {
                    if (f.quickLeft()) {
                        dev.fragment.rpg.rules.Player.Quick q = player.quick(f, u);
                        if (q == dev.fragment.rpg.rules.Player.Quick.POTION) f.sip();
                        else if (q == dev.fragment.rpg.rules.Player.Quick.POWER) f.power();
                    }
                    f.act(player.order(f, u));
                }
                case FLIP -> f.answerFlip(player);
                case ONRUSH -> f.onrush(player.onrush(f, u));
                default -> throw new IllegalStateException();
            }
        }
        return f.result;
    }
}
