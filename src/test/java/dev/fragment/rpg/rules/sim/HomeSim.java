package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.home.Tally;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * The base of operations, simulated on the game as it is played (SET=foes, RD.FOE=0.65; KEY=value over it):
 *
 * <pre>
 *   deeds [n=300]        how often each thing Amos counts happens: in a fight (its share of fights with 1, 2, 3 ... of it), and in a land
 * </pre>
 */
public final class HomeSim {
    private HomeSim() { }

    static final String BAND = "Tank+Warrior+Mage+Healer";

    static Rules rules(List<String> args) {
        Rules k = Sim.laid("foes");
        k.set("RD.FOE", 0.65);
        for (String a : args) if (a.indexOf('=') > 0) k.set(a.substring(0, a.indexOf('=')), Double.parseDouble(a.substring(a.indexOf('=') + 1)));
        return k;
    }

    public static void main(String[] argv) {
        List<String> args = Arrays.asList(argv), words = args.stream().filter(a -> a.indexOf('=') < 0).toList();
        int n = words.size() > 1 ? Integer.parseInt(words.get(1)) : 0;
        switch (words.isEmpty() ? "deeds" : words.get(0)) {
            case "deeds" -> deeds(rules(args), n > 0 ? n : 300);
            default -> throw new IllegalArgumentException("home deeds");
        }
    }

    /** How often each thing happens. */
    private static void deeds(Rules k, int n) {
        RulesData data = RulesData.defaults();
        Map<String, List<Integer>> fights = new TreeMap<>(), lands = new TreeMap<>();
        int[] of = new int[2];
        SimTraveller t = new SimTraveller(k, data);
        t.foot = true;
        for (int i = 0; i < n; i++) {
            Map<String, Integer> land = new TreeMap<>();
            int[] at = {1};
            Journey[] j = {JourneySim.journey(k, data, BAND, new Rng(9000 + i), null)};
            j[0].witness(new Tally(what -> {
                boolean fight = what.containsKey("hardest");
                what.forEach((w, m) -> {
                    if (fight) fights.computeIfAbsent(w, x -> new ArrayList<>()).add(m);
                    land.merge(w, m, Tally.MOST.contains(w) ? Math::max : Integer::sum);
                });
                if (fight) of[0]++;
            }));
            while (j[0].step() != Journey.Step.OVER) {
                j[0] = t.step(j[0]);
                if (j[0].step() == Journey.Step.OVER || j[0].where().land() != at[0]) {
                    land.forEach((w, m) -> lands.computeIfAbsent(w, x -> new ArrayList<>()).add(m));
                    land.clear();
                    of[1]++;
                    at[0] = j[0].where().land();
                }
            }
        }
        System.out.println(n + " journeys, " + of[0] + " fights, " + of[1] + " lands; SLIP " + k.SLIP + ". Of a fight: the share with at least so many; of a land: the middle, and the 80th of 100");
        for (String w : Tally.WORDS.keySet()) {
            StringBuilder b = new StringBuilder(String.format(java.util.Locale.ROOT, "%-13s", w));
            List<Integer> f = fights.getOrDefault(w, List.of());
            for (int m : w.equals("hardest") ? new int[]{30, 40, 50, 60, 80, 100, 130} : new int[]{1, 2, 3, 4, 5, 6, 8, 10}) {
                long c = f.stream().filter(x -> x >= m).count();
                if (c > 0) b.append(' ').append(m).append(':').append(Fmt.f(100.0 * c / of[0], 0, c * 100.0 / of[0] < 10 ? 1 : 0));
            }
            List<Integer> l = new ArrayList<>(lands.getOrDefault(w, List.of()));
            while (l.size() < of[1]) l.add(0);
            l.sort(null);
            b.append("   | land ").append(l.get(l.size() / 2)).append(" / ").append(l.get(l.size() * 8 / 10)).append(", in ").append(Fmt.f(100.0 * l.stream().filter(x -> x > 0).count() / of[1], 0, 0)).append("% of lands");
            System.out.println(b);
        }
    }
}
