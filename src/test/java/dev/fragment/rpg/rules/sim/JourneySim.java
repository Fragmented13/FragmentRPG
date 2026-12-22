package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.JourneyLog;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.TextLog;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/**
 * The journey's simulator, with the set the game plays laid first:
 *
 * <pre>
 *   runs [n=1000]                     clear rate, the land and kind of each loss, minutes
 *   log seeds=1-50 [rolls=1]          whole journeys in words: rules/tools/run_log_journey_d20.py prints the same
 *   told seeds=1                      every call of a journey as the world gets it: the step, the lines, the die, the changes
 *   stream [n=1000]                   n journeys' logs from one Rng(77), for rules/tools/journey_d20.py's tables
 *   runs ... gift=train shut=train    what a thing is worth: laid on every night for nothing (a task, or a word as hurt:0.1),
 *                                     the stations the player never uses itself; against the same without the gift
 * </pre>
 *
 * Party names and KEY=value (RD.KEY=value too) as {@link Sim}'s. {@code mvn -o -q test-compile exec:java
 * -Dexec.args="journey runs 1000"}.
 */
public final class JourneySim {
    private JourneySim() { }

    public static void main(String[] argv) {
        Rules k = Rules.play();
        List<String> args = new ArrayList<>(), kinds = new ArrayList<>(), keys = new ArrayList<>();
        List<Long> seeds = new ArrayList<>(List.of(1L));
        boolean rolls = false;
        String gift = null, shut = "";
        for (String a : argv) {
            int eq = a.indexOf('=');
            if (a.startsWith("seeds=")) seeds = seeds(a.substring(6));
            else if (a.startsWith("rolls=")) rolls = true;
            else if (a.startsWith("gift=")) gift = a.substring(5);
            else if (a.startsWith("shut=")) shut = a.substring(5);
            else if (eq > 0) {
                k.set(a.substring(0, eq), Double.parseDouble(a.substring(eq + 1)));
                keys.add(a);
            } else if (Parties.has(a)) kinds.add(a);
            else args.add(a);
        }
        if (kinds.isEmpty()) kinds.add("coop");
        StringBuilder buf = new StringBuilder();
        Consumer<String> out = line -> {
            buf.append(line).append('\n');
            if (buf.length() > 1 << 16) {
                System.out.print(buf);
                buf.setLength(0);
            }
        };
        int n = args.size() > 1 ? Integer.parseInt(args.get(1)) : 1000;
        switch (args.isEmpty() ? "runs" : args.get(0)) {
            case "log" -> log(k, RulesData.defaults(), seeds, kinds, keys, rolls, out);
            case "told" -> told(k, RulesData.defaults(), seeds, kinds, out);
            case "stream" -> stream(k, RulesData.defaults(), n, kinds, out);
            default -> runs(k, RulesData.defaults(), n, kinds, gift, shut, out);
        }
        System.out.print(buf);
        System.out.flush();
    }

    public static List<Long> seeds(String s) {
        List<Long> out = new ArrayList<>();
        for (String x : s.split(",")) {
            String[] ab = x.split("-");
            for (long i = Long.parseLong(ab[0]); i <= Long.parseLong(ab[ab.length - 1]); i++) out.add(i);
        }
        return out;
    }

    /** A journey for this party, from this generator, its log heard. */
    public static Journey journey(Rules k, RulesData data, String kind, Rng rng, Consumer<String> log) {
        return JourneyLog.heard(k, data, Parties.heroes(data, kind), Parties.allies(data, kind), rng, 2, log);
    }

    private static String end(String kind, Journey j) {
        Journey.End e = j.end();
        StringBuilder lost = new StringBuilder();
        for (int s : e.lostAt()) lost.append(lost.length() == 0 ? "" : ",").append(s);
        return "run " + kind + ": " + (e.won() ? "won" : "lost") + ", " + e.stops() + " stops, lost at " + (lost.length() == 0 ? "-" : lost) + ", minutes " + Double.toString(e.minutes());
    }

    /** Whole journeys in words, character for character the model's. */
    public static void log(Rules k, RulesData data, List<Long> seeds, List<String> kinds, List<String> keys, boolean rolls, Consumer<String> out) {
        SimTraveller t = new SimTraveller(k, data);
        t.log = out;
        if (rolls) t.rolls = () -> new TextLog(out);
        for (long seed : seeds) {
            for (String kind : kinds) {
                out.accept("run " + kind + ", seed " + seed + (keys.isEmpty() ? "" : " " + String.join(" ", keys)));
                out.accept(end(kind, t.play(journey(k, data, kind, new Rng(seed), out))));
            }
        }
    }

    /** Every call's answer, as the world's side gets it. */
    public static void told(Rules k, RulesData data, List<Long> seeds, List<String> kinds, Consumer<String> out) {
        for (long seed : seeds) {
            for (String kind : kinds) {
                SimTraveller t = new SimTraveller(k, data);
                Journey[] j = {journey(k, data, kind, new Rng(seed), null)};
                String[] from = {null};
                t.told = told -> {
                    StringBuilder b = new StringBuilder(from[0] + " -> " + j[0].step() + " | " + String.join(" ", told.lines()));
                    if (told.die() != null) b.append(" | die ").append(told.die().faces()).append(' ').append(told.die().degree());
                    for (Journey.Change c : told.changes()) {
                        b.append(c == told.changes().get(0) ? " | " : ", ").append(c.seat() < 0 ? "" : j[0].party().get(c.seat()).name + " ")
                                .append(c.what().name().toLowerCase(java.util.Locale.ROOT)).append(' ').append(c.from()).append(" to ").append(c.to());
                    }
                    out.accept(b.toString());
                    from[0] = j[0].step().toString();
                };
                out.accept("run " + kind + ", seed " + seed);
                while (j[0].step() != Journey.Step.OVER) {
                    out.accept("  " + j[0].where().line() + ", stop " + (j[0].where().passed() + 1) + " of " + j[0].where().stops() + ", " + j[0].step());
                    from[0] = j[0].step().toString();
                    t.step(j[0]);
                }
                out.accept(String.join(" ", j[0].end().lines()));
            }
        }
    }

    public static void stream(Rules k, RulesData data, int n, List<String> kinds, Consumer<String> out) {
        SimTraveller t = new SimTraveller(k, data);
        t.log = out;
        for (String kind : kinds) {
            Rng rng = new Rng(77);
            for (int i = 1; i <= n; i++) {
                out.accept("run " + kind + ", " + i);
                out.accept(end(kind, t.play(journey(k, data, kind, rng, out))));
            }
        }
    }

    public static void runs(Rules k, RulesData data, int n, List<String> kinds, String gift, String shut, Consumer<String> out) {
        SimTraveller t = new SimTraveller(k, data);
        t.gift = gift;
        for (String s : shut.split(",")) if (!s.isEmpty()) t.shut.add(Journey.Task.valueOf(s.toUpperCase(java.util.Locale.ROOT)));
        for (String kind : kinds) {
            Rng rng = new Rng(77);
            int won = 0;
            int[] lost = new int[27];
            double full = 0.0, all = 0.0;
            for (int i = 0; i < n; i++) {
                Journey.End e = t.play(journey(k, data, kind, rng, null)).end();
                all += e.minutes();
                if (e.won()) {
                    won++;
                    full += e.minutes();
                }
                for (int s : e.lostAt()) lost[s - 1]++;
            }
            int tot = 0;
            for (int x : lost) tot += x;
            StringBuilder b = new StringBuilder();
            for (int land = 0; land < 3; land++) {
                int small = 0;
                for (int p : new int[]{0, 1, 2, 3, 5, 6, 7}) small += lost[9 * land + p];
                b.append(land == 0 ? "" : ", ").append("land ").append(land + 1).append(' ');
                b.append(pct(small, tot)).append('/').append(pct(lost[9 * land + 4], tot)).append('/').append(pct(lost[9 * land + 8], tot));
            }
            out.accept(Fmt.pad(kind, -28) + " " + Fmt.f(100.0 * won / n, 5, 1) + "% of " + n + " cleared; a full run " + Fmt.f(full / Math.max(1, won), 5, 1) + " min, any "
                    + Fmt.f(all / n, 5, 1) + "; losses by fight/mini/boss, %: " + b);
        }
    }

    private static String pct(int x, int tot) {
        return Fmt.f(100.0 * x / Math.max(1, tot), 0, 0);
    }
}
