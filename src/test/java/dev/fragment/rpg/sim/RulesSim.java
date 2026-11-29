package dev.fragment.rpg.sim;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.TextLog;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/**
 * The simulator, with the model's own commands and the model's own output, character for character:
 *
 * <pre>
 *   fights [n=2000]     each kind of stage at each act's levels, from full health: win rate, rounds, minutes
 *   runs [n=2000]       whole runs with one, two and three fails allowed
 *   met [n=1000]        the fights of those runs as the party meets them: health and potions going in
 *   tiers [n=500]       runs cleared at each difficulty tier, by how often the player slips
 *   tune [n=200]        whole runs with two fails allowed, for trying a number
 *   trace [seed=1]      the first boss fight for four heroes, every action printed
 * </pre>
 *
 * Party names choose the parties (coop solo coop-nh solo-nh). A trailing KEY=value, or KIND.key=value as in BOSS.dmg=1.6,
 * changes one rule for that call. From the repository's root:
 * {@code mvn -q test-compile exec:java -Dexec.args="runs 1000"}.
 */
public final class RulesSim {
    private RulesSim() { }

    public static void main(String[] argv) {
        Rules k = Rules.defaults();
        RulesData data = RulesData.defaults();
        List<String> args = new ArrayList<>(), kinds = new ArrayList<>();
        for (String a : argv) {
            int eq = a.indexOf('=');
            if (eq > 0) k.set(a.substring(0, eq), Double.parseDouble(a.substring(eq + 1)));
            else if (Parties.has(a)) kinds.add(a);
            else args.add(a);
        }
        String cmd = args.isEmpty() ? "fights" : args.get(0);
        int arg = args.size() > 1 ? Integer.parseInt(args.get(1)) : 0;
        Consumer<String> out = System.out::println;
        List<String> two = kinds.isEmpty() ? List.of("coop", "solo") : kinds;
        switch (cmd) {
            case "tune" -> runs(k, data, arg > 0 ? arg : 200, new int[]{2}, two, out);
            case "fights" -> fights(k, data, arg > 0 ? arg : 2000, two, out);
            case "runs" -> runs(k, data, arg > 0 ? arg : 2000, new int[]{1, 2, 3}, two, out);
            case "met" -> met(k, data, arg > 0 ? arg : 1000, two, out);
            case "tiers" -> tiers(k, data, arg > 0 ? arg : 500, kinds.isEmpty() ? List.of("coop", "coop-nh") : kinds, out);
            default -> trace(k, data, arg > 0 ? arg : 1, out);
        }
    }

    public static void fights(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        List<Stage> stages = Run.plan(k);
        int[] picks = {1, 4, 5, 9, 13, 14, 18, 22, 23, 27};
        SimPlayer player = new SimPlayer(k, data);
        out.accept(Fmt.pad("party", -6) + " " + Fmt.pad("stage", -22) + " " + Fmt.pad("win%", 5) + " " + Fmt.pad("rounds", 6) + " "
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
                    for (Unit p : party) p.sigc = st.kind == Stage.Kind.BOSS ? 50 : 0;
                    int pots = st.kind == Stage.Kind.NORMAL ? 3 : st.kind == Stage.Kind.MINI ? 4 : 5;
                    Fight f = new Fight(k, party, Run.encounter(k, data, st, rng, heroes.size()), rng, new Supplies(pots), null);
                    Fight.Result res = f.play(player);
                    if (res.win) w++;
                    rounds += res.rounds;
                    mins += res.minutes(k);
                    downs += res.downs;
                    if (res.win) left += health(party);
                }
                String label = "act " + st.act + " " + st.kind.word + ", level " + st.level;
                out.accept(Fmt.pad(kind, -6) + " " + Fmt.pad(label, -22) + " " + Fmt.f(100.0 * w / n, 5, 1) + " " + Fmt.f((double) rounds / n, 6, 1)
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
                for (int i = 0; i < n; i++) {
                    Run run = new Run(k, data, heroes, allies, rng, allowed);
                    run.play(player);
                    for (int a = 0; a < 3; a++) if (run.cleared() >= k.ACT_STAGES * (a + 1)) acts[a]++;
                    minsAll += run.minutes();
                    if (run.cleared() == total) minsFull += run.minutes();
                    for (int s : run.lostAt()) lost[stages.get(s - 1).kind.ordinal()]++;
                }
                int tot = Math.max(1, lost[0] + lost[1] + lost[2]);
                out.accept(Fmt.pad(kind, -5) + " fails allowed " + allowed + ": act 1 " + Fmt.f(100.0 * acts[0] / n, 5, 1) + "%  act 2 "
                        + Fmt.f(100.0 * acts[1] / n, 5, 1) + "%  full run " + Fmt.f(100.0 * acts[2] / n, 5, 1) + "%   a full run takes "
                        + Fmt.f(minsFull / Math.max(1, acts[2]), 5, 1) + " min, any run " + Fmt.f(minsAll / n, 5, 1) + "   losses: normal "
                        + Fmt.f(100.0 * lost[0] / tot, 2, 0) + "% mini " + Fmt.f(100.0 * lost[1] / tot, 2, 0) + "% boss "
                        + Fmt.f(100.0 * lost[2] / tot, 2, 0) + "%");
            }
        }
    }

    /** One fight as a run met it. */
    private record Met(Stage st, double healthIn, int potionsIn, Fight.Result res, double minutes, double healthLeft, int drunk) { }

    public static void met(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        SimPlayer player = new SimPlayer(k, data);
        for (String kind : kinds) {
            List<UnitDef> heroes = Parties.heroes(data, kind), allies = Parties.allies(data, kind);
            Rng rng = new Rng(77);
            List<Met> seen = new ArrayList<>();
            for (int i = 0; i < n; i++) {
                Run run = new Run(k, data, heroes, allies, rng, 2);
                while (!run.over()) {
                    Stage st = run.stage();
                    Fight f = run.next(null);
                    double in = health(run.party);
                    int pots = run.supplies.potions;
                    Fight.Result res = f.play(player);
                    seen.add(new Met(st, in, pots, res, res.minutes(k), health(run.party), pots - run.supplies.potions));
                    run.done(f, player);
                }
            }
            long rep = 0, pa = 0;
            for (Met m : seen) {
                rep += m.res.repeats;
                pa += m.res.partyActions;
            }
            out.accept(kind + ": " + n + " runs with two fails allowed, " + Fmt.f(100.0 * rep / pa, 0, 1) + "% of party actions repeat the last order");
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

    /** The first boss fight for four heroes, action by action: the model's "trace". */
    public static void trace(Rules k, RulesData data, long seed, Consumer<String> out) {
        Stage st = Run.plan(k).get(8);
        Rng rng = new Rng(seed);
        List<UnitDef> heroes = Parties.heroes(data, "coop"), allies = Parties.allies(data, "coop");
        List<Unit> party = Run.party(k, heroes, allies, st.level);
        List<Unit> foes = Run.encounter(k, data, st, rng, heroes.size());
        List<Unit> all = new ArrayList<>(party);
        all.addAll(foes);
        for (Unit u : all) {
            out.accept(Fmt.pad(u.name, -18) + " L" + u.level + " hp " + Fmt.d(u.maxHp, 3) + " power " + Fmt.f(u.power, 4, 1) + " magic "
                    + Fmt.f(u.magic, 4, 1) + " speed " + Fmt.d((long) u.speed, 2) + " guard " + Fmt.f(u.guardStat, 4, 1) + " ward " + Fmt.f(u.ward, 4, 1)
                    + " mana " + Fmt.d((long) u.maxMana, 3) + " flow " + Fmt.f(u.flow, 4, 1));
        }
        Fight f = new Fight(k, party, foes, rng, new Supplies(1), new TextLog(out));
        Fight.Result r = f.play(new SimPlayer(k, data));
        out.accept("{'win': " + (r.win ? "True" : "False") + ", 'rounds': " + r.rounds + ", 'pa': " + r.partyActions + ", 'ra': " + r.allyActions
                + ", 'ea': " + r.enemyActions + ", 'downs': " + r.downs + ", 'rep': " + r.repeats + "}");
    }

    /** The party's health as one share: all health left over all health. */
    public static double health(List<Unit> party) {
        int hp = 0, max = 0;
        for (Unit p : party) {
            hp += p.hp;
            max += p.maxHp;
        }
        return (double) hp / max;
    }
}
