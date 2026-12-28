package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.FightLog;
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
 *   tune [n=400] [bands] [moves] [short]   how hard the game is, for the five bands of four different classes or those named
 *                                     (Tank+Warrior+Mage+Healer): what a blow takes of each class, rounds, falls, clear rate, minutes,
 *                                     where journeys end; then a table, a line a band (short: the table alone;
 *                                     from=6000: other journeys than the first)
 *   hits [n=60] [bands] [moves]       rules/tools/hits_d20.py's own lines, on its seeds
 *   pace [n=400] [bands] [short] [moves]  how long its fights last, by land and kind (fight, elite, mini, boss): rounds, segments and seconds as the world
 *                                     counts them, how much the big one has left when it stands alone, what the band loses; moves: who still stood at the
 *                                     end of each fight of 20 rounds or more, with the journey's seed for "log ... rolls=1"
 *   log seeds=1-50 [rolls=1]          whole journeys in words: rules/tools/run_log_journey_d20.py prints the same
 *   told seeds=1                      every call of a journey as the world gets it: the step, the lines, the die, the changes
 *   stream [n=1000]                   n journeys' logs from one Rng(77), for rules/tools/journey_d20.py's tables
 *   grid FILE [n=100]                 many settings in one go, a line each: "name|band;band|KEY=value KEY=value": how many of n journeys a band
 *                                     are cleared, how many fights each loses, how far it comes
 *   runs ... gift=train shut=train    what a thing is worth: laid on every night for nothing (a task, or a word as hurt:0.1),
 *                                     the stations the player never uses itself; against the same without the gift
 * </pre>
 *
 * Party names and KEY=value (RD.KEY=value too) as {@link Sim}'s; SET=foes: the game with the new enemies, SET=play070: as it was before growth. {@code mvn -o -q test-compile exec:java
 * -Dexec.args="journey runs 1000"}.
 */
public final class JourneySim {
    private JourneySim() { }

    public static void main(String[] argv) {
        Rules k = Sim.laid(List.of(argv).stream().filter(a -> a.startsWith("SET=")).map(a -> a.substring(4)).findFirst().orElse("play"));
        List<String> args = new ArrayList<>(), kinds = new ArrayList<>(), keys = new ArrayList<>();
        List<Long> seeds = new ArrayList<>(List.of(1L));
        boolean rolls = false, moves = false, brief = false;
        String gift = null, shut = "";
        for (String a : argv) {
            int eq = a.indexOf('=');
            if (a.startsWith("SET=")) continue;
            if (a.startsWith("seeds=")) seeds = seeds(a.substring(6));
            else if (a.startsWith("rolls=")) rolls = true;
            else if (a.equals("moves")) moves = true;
            else if (a.equals("short")) brief = true;
            else if (a.startsWith("from=")) first = Long.parseLong(a.substring(5));
            else if (a.startsWith("gift=")) gift = a.substring(5);
            else if (a.startsWith("shut=")) shut = a.substring(5);
            else if (eq > 0) {
                Sim.set(k, a);
                keys.add(a);
            } else if (Parties.has(a)) kinds.add(a);
            else args.add(a);
        }
        boolean tunes = args.contains("tune") || args.contains("pace");
        if (kinds.isEmpty()) kinds.addAll(tunes ? FIVE : List.of("coop"));
        StringBuilder buf = new StringBuilder();
        Consumer<String> out = line -> {
            buf.append(line).append('\n');
            if (buf.length() > 1 << 16) {
                System.out.print(buf);
                buf.setLength(0);
            }
        };
        int n = args.size() > 1 && !args.get(0).equals("grid") ? Integer.parseInt(args.get(1)) : 1000;
        switch (args.isEmpty() ? "runs" : args.get(0)) {
            case "log" -> log(k, RulesData.defaults(), seeds, kinds, keys, rolls, out);
            case "told" -> told(k, RulesData.defaults(), seeds, kinds, out);
            case "tune" -> tune(k, RulesData.defaults(), args.size() > 1 ? n : 400, kinds, keys, moves, brief, out);
            case "hits" -> hits(k, RulesData.defaults(), args.size() > 1 ? n : 60, kinds, moves, out);
            case "pace" -> pace(k, RulesData.defaults(), args.size() > 1 ? n : 400, kinds, keys, moves, brief, out);
            case "stream" -> stream(k, RulesData.defaults(), n, kinds, out);
            case "grid" -> grid(k, RulesData.defaults(), args.get(1), args.size() > 2 ? Integer.parseInt(args.get(2)) : 100);
            default -> runs(k, RulesData.defaults(), n, kinds, gift, shut, out);
        }
        System.out.print(buf);
        System.out.flush();
    }

    /** Many settings, a line of the file each, over the rules given; a line of the table as soon as it is played. */
    private static void grid(Rules base, RulesData data, String file, int n) {
        System.out.println(Fmt.pad("setting", -44) + " cleared        lost fights  stops   by band");
        List<String> lines;
        try {
            lines = java.nio.file.Files.readAllLines(java.nio.file.Path.of(file));
        } catch (java.io.IOException e) {
            throw new IllegalStateException(e);
        }
        for (String line : lines) {
            if (line.isBlank() || line.startsWith("#")) continue;
            String[] w = line.split("\\|");
            Rules k = base.copy();
            if (w.length > 2) for (String key : w[2].trim().split(" +")) if (!key.isEmpty()) Sim.set(k, key);
            int all = 0, won = 0, lost = 0, stops = 0;
            StringBuilder by = new StringBuilder();
            for (String band : w[1].trim().split(";")) {
                int its = 0;
                SimTraveller t = new SimTraveller(k, data);
                for (int i = 0; i < n; i++) {
                    Journey.End e = t.play(journey(k, data, band, new Rng(first + i), null)).end();
                    if (e.won()) its++;
                    lost += e.losses();
                    stops += e.stops();
                }
                won += its;
                all += n;
                by.append(' ').append(Fmt.f(100.0 * its / n, 3, 0));
            }
            double p = won / (double) all;
            System.out.println(Fmt.pad(w[0].trim(), -44) + " " + Fmt.f(100 * p, 5, 1) + "% +-" + Fmt.f(100 * Math.sqrt(p * (1 - p) / all), 0, 1) + "  " + Fmt.f(lost / (double) all, 5, 2) + "       "
                    + Fmt.f(stops / (double) all, 5, 1) + "  " + by);
            System.out.flush();
        }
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
        log(k, data, seeds, kinds, keys, rolls, false, out);
    }

    /** foot: the band is asked hero by hero (the model's foot=1). */
    public static void log(Rules k, RulesData data, List<Long> seeds, List<String> kinds, List<String> keys, boolean rolls, boolean foot, Consumer<String> out) {
        SimTraveller t = new SimTraveller(k, data);
        t.foot = foot;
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

    // ---- how hard it is

    /** Every four of the five classes. */
    static final List<String> FIVE = List.of("Tank+Warrior+Mage+Healer", "Tank+Warrior+Ranger+Healer", "Tank+Ranger+Mage+Healer", "Warrior+Ranger+Mage+Healer", "Tank+Warrior+Ranger+Mage");
    /** What the numbers are set for (Dec 22). */
    private static final String WANTED = "85 to 90% cleared; a plain blow takes 28 to 33% of the Mage; from full to down in one round in at most 2% of fights";
    /** The seed of the first journey measured (hits_d20.py's; from=6000: others than those). */
    private static long first = 4000;

    /** So many journeys of one band, one seed each, measured. */
    private static Hits measure(Rules k, RulesData data, int n, String kind, Consumer<Journey.End> end) {
        Hits h = new Hits(k);
        SimTraveller t = new SimTraveller(k, data);
        t.rolls = h::fight;
        for (int i = 0; i < n; i++) {
            Journey.End e = t.play(journey(k, data, kind, new Rng(first + i), null)).end();
            h.ran(e.won());
            end.accept(e);
        }
        return h;
    }

    public static void hits(Rules k, RulesData data, int n, List<String> kinds, boolean moves, Consumer<String> out) {
        for (String kind : kinds) measure(k, data, n, kind, e -> { }).show(kind, moves, out);
    }

    /** What tuning reads, for each band and then in a table: the share of a hero's health one blow takes is the middle of all of them (the 95th of 100). */
    public static void tune(Rules k, RulesData data, int n, List<String> kinds, List<String> keys, boolean moves, boolean brief, Consumer<String> out) {
        List<String> table = new ArrayList<>();
        out.accept(n + " journeys a band, seeds " + first + " to " + (first + n - 1) + ", the set the game plays" + (keys.isEmpty() ? "" : " with " + String.join(" ", keys)));
        for (String kind : kinds) {
            int[] won = new int[1], ends = new int[27];
            double[] minutes = new double[2];
            Hits h = measure(k, data, n, kind, e -> {
                minutes[1] += e.minutes();
                if (e.won()) {
                    won[0]++;
                    minutes[0] += e.minutes();
                } else {
                    ends[e.lostAt().get(e.lostAt().size() - 1) - 1]++;
                }
            });
            double p = won[0] / (double) n;
            String cleared = Fmt.f(100 * p, 5, 1) + "%", noise = Fmt.f(100 * Math.sqrt(p * (1 - p) / n), 0, 1), min = Fmt.f(minutes[0] / Math.max(1, won[0]), 0, 0);
            String[] land = new String[3];
            for (int i = 0; i < 3; i++) land[i] = Fmt.f(100.0 * java.util.Arrays.stream(ends, 9 * i, 9 * i + 9).sum() / n, 0, 1);
            if (!brief) {
                h.show(kind, moves, out);
                List<String> at = new ArrayList<>();
                List<Integer> stops = new ArrayList<>();
                for (int s = 0; s < 27; s++) if (ends[s] > 0) stops.add(s);
                stops.sort((a, b) -> ends[b] - ends[a]);
                for (int s : stops) at.add((s / 9 + 1) + "." + (s % 9 + 1) + (s % 9 + 1 == k.BOSS_AT ? " boss" : s % 9 + 1 == k.MINI_AT ? " mini" : "") + " " + Fmt.f(100.0 * ends[s] / (n - won[0]), 0, 0) + "%");
                out.accept("  cleared " + cleared.strip() + " (noise " + noise + "); a cleared journey " + min + " min, any " + Fmt.f(minutes[1] / n, 0, 0) + "; " + Fmt.f(h.fightsARun(), 0, 1)
                        + " fights a journey, " + Fmt.f(h.fellAFight(), 0, 2) + " falls a fight; ends in land 1/2/3: " + String.join("/", land) + "%"
                        + (at.isEmpty() ? "" : "; ends at " + String.join(", ", at.subList(0, Math.min(6, at.size())))));
            }
            StringBuilder mage = new StringBuilder(), least = new StringBuilder();
            String soft = kind.contains("Mage") || kind.equals("coop") ? "Mage" : "Healer";
            for (int i = 1; i <= 3; i++) {
                mage.append(i == 1 ? "" : "/").append(share(h.blow(i, false, soft, 0.5)));
                least.append(i == 1 ? "" : "/").append(share(h.blow(i, true, soft, 0.5)));
            }
            table.add("%s %s +-%s  %s  %s  %s  %s  %s  %s  %s".formatted(Fmt.pad(kind, -28), cleared, noise, Fmt.pad(min, 4), Fmt.pad(String.join("/", land), 13), Fmt.pad(mage + " " + soft, 15),
                    Fmt.pad(least.toString(), 10), Fmt.pad(Fmt.f(h.quick(), 0, 1) + "%", 9), Fmt.pad(Fmt.f(h.fellAFight(), 0, 2), 6),
                    Fmt.f(h.rounds(0), 0, 1) + "/" + Fmt.f(h.rounds(1), 0, 1) + "/" + Fmt.f(h.rounds(2), 0, 1)));
        }
        out.accept(Fmt.pad("band", -28) + " cleared        min  ends 1/2/3 %   a plain blow %  a told one  full-down  falls  rounds day/mini/boss");
        table.forEach(out);
        out.accept("wanted: " + WANTED);
    }

    /** One fight told to two listeners. */
    private static FightLog both(FightLog a, FightLog b) {
        return (FightLog) java.lang.reflect.Proxy.newProxyInstance(JourneySim.class.getClassLoader(), new Class<?>[]{FightLog.class}, (proxy, m, args) -> {
            if (m.getName().equals("equals")) return proxy == args[0];
            if (m.getName().equals("hashCode")) return System.identityHashCode(proxy);
            if (m.getName().equals("toString")) return a + " and " + b;
            m.invoke(a, args);
            m.invoke(b, args);
            return null;
        });
    }

    /** How long the fights last: a table a band, then all bands in one; short: that one alone; moves: each fight of 20 rounds or more, and who still stood at its end. */
    public static void pace(Rules k, RulesData data, int n, List<String> kinds, List<String> keys, boolean moves, boolean brief, Consumer<String> out) {
        out.accept(n + " journeys a band, seeds " + first + " to " + (first + n - 1) + ", " + Fmt.f(Paces.SECONDS, 0, 1) + " s a segment" + (keys.isEmpty() ? "" : ", with " + String.join(" ", keys)));
        Paces all = new Paces();
        int cleared = 0;
        for (String kind : kinds) {
            Paces p = new Paces();
            Hits h = new Hits(k);
            SimTraveller t = new SimTraveller(k, data);
            t.rolls = () -> both(p.fight(), h.fight());
            Journey[] j = new Journey[1];
            t.seat = (m, who) -> p.seat(m, j[0].where().land(), who);
            int won = 0;
            for (int i = 0; i < n; i++) {
                j[0] = journey(k, data, kind, new Rng(first + i), null);
                p.journey = kind + " seeds=" + (first + i);
                if (t.play(j[0]).end().won()) won++;
            }
            cleared += won;
            String soft = kind.contains("Mage") || kind.equals("coop") ? "Mage" : "Healer";
            out.accept(kind + ": " + Fmt.f(100.0 * won / n, 0, 1) + "% cleared; a plain blow takes " + share(h.blow(1, false, soft, 0.5)) + "/" + share(h.blow(2, false, soft, 0.5)) + "/"
                    + share(h.blow(3, false, soft, 0.5)) + "% of the " + soft + "; from full to down in one round in " + Fmt.f(h.quick(), 0, 1) + "% of fights");
            if (!brief) p.show(out);
            if (moves) p.longest.forEach(x -> out.accept("  " + x));
            for (int l = 0; l < 3; l++) for (int x = 0; x < Paces.KINDS.length; x++) all.rows[l][x].lay(p.rows[l][x]);
        }
        if (kinds.size() > 1 || brief) {
            out.accept("all " + kinds.size() + " bands: " + Fmt.f(100.0 * cleared / n / kinds.size(), 0, 1) + "% cleared");
            all.show(out);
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

    /** NaN: nothing of the kind was seen. */
    private static String share(double x) {
        return Double.isNaN(x) ? "-" : Fmt.f(x, 0, 0);
    }

    private static String pct(int x, int tot) {
        return Fmt.f(100.0 * x / Math.max(1, tot), 0, 0);
    }
}
