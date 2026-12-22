package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * How hard the enemies hit and how long a fight lasts, measured on whole journeys: {@code rules/tools/hits_d20.py}, line for line. By land and
 * class, what one full hit takes of a hero's full health (a hit that is no graze and no crit, on a hero who does not guard), of a plain blow and
 * of a told one: the middle of all such blows, and behind it the 95th of 100. "In one round": the fights in which a hero fell within one round
 * of having 90 of 100 or more of its health. "The same again": how many of an enemy's blows at one hero go at the one its last went at.
 */
final class Hits {
    static final List<String> CLASSES = List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald");
    private static final double HIGH = 0.9;
    static final String[] KINDS = {"normal", "mini", "boss"};

    /** So many numbers, packed. */
    private static final class Numbers {
        private double[] xs = new double[64];
        private int n;
        private boolean sorted;

        void add(double x) {
            if (n == xs.length) xs = Arrays.copyOf(xs, 2 * n);
            xs[n++] = x;
            sorted = false;
        }

        /** The one so far up among them; 0 for none. */
        double at(double q) {
            if (n == 0) return 0;
            if (!sorted) Arrays.sort(xs, 0, n);
            sorted = true;
            return xs[Math.min(n - 1, (int) (q * n))];
        }
    }

    /** One move of one creature, at each class. */
    private record Blow(String enemy, String move, boolean told) { }

    /** All that was seen in one land. */
    private static final class Land {
        int fights, quick;
        final int[] of = new int[3], rounds = new int[3], fell = new int[3], won = new int[3];
        final Numbers[][] blows = new Numbers[2][CLASSES.size()];
        final double[] most = new double[2];
        final int[] far = new int[CLASSES.size()];
        int aims, again, shots;
        final Map<Blow, Numbers[]> moves = new LinkedHashMap<>();
    }

    private final Rules k;
    private final Land[] lands = {new Land(), new Land(), new Land()};
    private int runs, cleared, lost;

    Hits(Rules k) {
        this.k = k;
    }

    /** A journey is over. */
    void ran(boolean won) {
        runs++;
        if (won) cleared++;
    }

    // ---- one fight

    /** A listener for one fight: whatever it is told, it first looks at who stands. */
    FightLog fight() {
        return (FightLog) Proxy.newProxyInstance(Hits.class.getClassLoader(), new Class<?>[]{FightLog.class}, new Seen());
    }

    private final class Seen implements InvocationHandler {
        private List<Unit> party;
        private Land land;
        private int kind, rounds, fell, quick;
        private double t;
        private double[] high;
        private boolean[] up;
        private final Map<Unit, Unit> last = new IdentityHashMap<>();

        @Override
        public Object invoke(Object proxy, Method m, Object[] a) {
            switch (m.getName()) {
                case "begins" -> {
                    if (party == null) begins(a[0]);
                }
                case "round" -> rounds = (Integer) a[0];
                case "turn" -> {
                    look();
                    if ((Boolean) a[1]) {                   // its upkeep comes: the clock goes on by its share of a round
                        Unit u = (Unit) a[0];
                        t += 1.0 / Math.max(1, Dice.living(u.team).size() + Dice.living(u.opp).size());
                    }
                }
                case "rolled" -> {
                    look();
                    if (((Roll) a[0]).actor.side == Unit.ENEMIES) attack((Roll) a[0]);
                }
                case "ended" -> {
                    look();
                    ended((Boolean) a[0]);
                }
                case "equals" -> {
                    return proxy == a[0];
                }
                case "hashCode" -> {
                    return System.identityHashCode(proxy);
                }
                case "toString" -> {
                    return "Hits";
                }
                default -> look();
            }
            return null;
        }

        private void begins(Object order) {
            Unit foe = null;
            for (Object x : (List<?>) order) {
                Unit u = (Unit) x;
                if (u.side == Unit.PARTY) party = u.team;
                else foe = u;
            }
            if (party == null || foe == null) throw new IllegalStateException("a fight with nobody on one side");
            land = lands[(foe.stage - 1) / 9];
            int at = (foe.stage - 1) % 9 + 1;
            kind = at == k.BOSS_AT ? 2 : at == k.MINI_AT ? 1 : 0;
            high = new double[party.size()];
            up = new boolean[party.size()];
            for (int i = 0; i < up.length; i++) {
                high[i] = -9;
                up[i] = party.get(i).hp > 0;
            }
        }

        private void look() {
            if (party == null) return;
            for (int i = 0; i < up.length; i++) {
                Unit p = party.get(i);
                if (p.hp >= HIGH * p.maxHp) high[i] = t;
                boolean now = p.hp > 0;
                if (up[i] && !now) {
                    fell++;
                    if (t - high[i] <= 1.0) quick++;
                }
                up[i] = now;
            }
        }

        private void attack(Roll r) {
            Skill s = r.skill;
            int told = s.omen ? 1 : 0;
            for (Unit p : r.targets) {
                int c = p.side == Unit.PARTY ? CLASSES.indexOf(p.name) : -1;
                if (c < 0) continue;
                boolean guard = p.guard;
                int cover = p.coverT;
                p.guard = false;
                p.coverT = 0;
                double x = Dice.damage(k, r.actor, p, s) / p.maxHp;
                p.guard = guard;
                p.coverT = cover;
                add(land.blows[told], c, x);
                land.most[told] = Math.max(land.most[told], x);
                add(land.moves.computeIfAbsent(new Blow(r.actor.name, s.name, s.omen), b -> new Numbers[CLASSES.size()]), c, x);
            }
            if (s.target != Skill.Target.ONE || r.targets.isEmpty() || r.targets.get(0).side != Unit.PARTY) return;
            Unit p = r.targets.get(0);
            boolean others = false;
            for (Unit x : party) others |= x.hp > 0 && x != p;
            land.aims++;
            if (others && last.get(r.actor) == p) land.again++;
            if (Dice.reach(k, r.actor, s) != Dice.Reach.MELEE) {
                land.shots++;                   // (at an ally too)
                if (CLASSES.contains(p.name)) land.far[CLASSES.indexOf(p.name)]++;
            }
            last.put(r.actor, p);
        }

        private static void add(Numbers[] by, int c, double x) {
            if (by[c] == null) by[c] = new Numbers();
            by[c].add(x);
        }

        private void ended(boolean win) {
            land.fights++;
            land.of[kind]++;
            land.rounds[kind] += rounds;
            land.fell[kind] += fell;
            if (win) land.won[kind]++;
            else lost++;
            if (quick > 0) land.quick++;
        }
    }

    // ---- what it says

    private static String pct(double x, int width) {
        return Fmt.f(100 * x, width, 0);
    }

    /** hits_d20.py's own lines; moves: each move besides, the hardest first. */
    void show(String band, boolean moves, Consumer<String> out) {
        out.accept(band + ", " + runs + " runs: " + Fmt.f(100.0 * cleared / runs, 0, 1) + "% cleared, " + Fmt.f(lost / (double) runs, 0, 2) + " fights lost a run");
        List<Integer> names = new ArrayList<>();
        for (int c = 0; c < CLASSES.size(); c++) {
            boolean any = false;
            for (Land l : lands) for (Numbers[] by : l.blows) any |= by[c] != null;
            if (any) names.add(c);
        }
        for (int i = 0; i < 3; i++) {
            Land l = lands[i];
            if (l.fights == 0) continue;
            out.accept("  land " + (i + 1) + "   " + l.fights + " fights");
            for (int told = 0; told < 2; told++) {
                List<String> row = new ArrayList<>();
                for (int c : names) {
                    Numbers v = l.blows[told][c];
                    row.add(CLASSES.get(c) + (v != null && v.n > 4 ? " " + pct(v.at(0.5), 2) + "% (" + pct(v.at(0.95), 2) + ")" : " -"));
                }
                out.accept("    " + Fmt.pad(told == 0 ? "a plain blow takes" : "a told blow takes", -20) + " " + String.join("  ", row) + "   the most " + pct(l.most[told], 0) + "%");
            }
            List<String> row = new ArrayList<>();
            String[] words = {"day", "mini-boss", "boss"};
            for (int x = 0; x < 3; x++) {
                double m = l.of[x];
                if (m > 0) row.add(words[x] + " " + Fmt.f(l.rounds[x] / m, 0, 1) + " rounds, " + Fmt.f(l.fell[x] / m, 0, 2) + " down, " + pct(l.won[x] / m, 0) + "% won");
            }
            out.accept("    a fight              " + String.join(";  ", row));
            List<String> at = new ArrayList<>();
            for (int c : names) if (l.far[c] > 0) at.add(CLASSES.get(c) + " " + pct(l.far[c] / (double) l.shots, 0) + "%");
            out.accept("    from full to down    in one round: " + Fmt.f(100.0 * l.quick / l.fights, 0, 1) + "% of fights;   the same again: "
                    + pct(l.again / (double) Math.max(1, l.aims), 0) + "% of blows at one hero;   from range at " + String.join(", ", at));
            if (moves) moves(l, names, out);
        }
    }

    private static void moves(Land l, List<Integer> names, Consumer<String> out) {
        List<Map.Entry<Blow, Numbers[]>> all = new ArrayList<>(l.moves.entrySet());
        Map<Blow, Double> hard = new HashMap<>();
        for (Map.Entry<Blow, Numbers[]> e : all) hard.put(e.getKey(), Arrays.stream(e.getValue()).filter(v -> v != null).mapToDouble(v -> v.at(0.5)).max().orElse(0));
        all.sort((a, b) -> Double.compare(hard.get(b.getKey()), hard.get(a.getKey())));
        for (Map.Entry<Blow, Numbers[]> e : all) {
            List<String> row = new ArrayList<>();
            for (int c : names) if (e.getValue()[c] != null) row.add(CLASSES.get(c) + " " + pct(e.getValue()[c].at(0.5), 2) + "%");
            Blow b = e.getKey();
            out.accept("      " + Fmt.pad(b.enemy, -20) + " " + Fmt.pad(b.move, -16) + " " + Fmt.pad(b.told ? "told" : "", -5) + " " + String.join("  ", row));
        }
    }

    // ---- for a table

    /** The fights in which a hero went from 90 of 100 or more of its health to nothing in one round, of 100. */
    double quick() {
        int n = 0, of = 0;
        for (Land l : lands) {
            n += l.quick;
            of += l.fights;
        }
        return 100.0 * n / Math.max(1, of);
    }

    /** What a blow takes of this class in that land: the one so far up among them; NaN for none. */
    double blow(int land, boolean told, String cls, double q) {
        Numbers v = lands[land - 1].blows[told ? 1 : 0][CLASSES.indexOf(cls)];
        return v == null ? Double.NaN : 100 * v.at(q);
    }

    double rounds(int kind) {
        int n = 0, of = 0;
        for (Land l : lands) {
            n += l.rounds[kind];
            of += l.of[kind];
        }
        return n / (double) Math.max(1, of);
    }

    double fightsARun() {
        return Arrays.stream(lands).mapToInt(l -> l.fights).sum() / (double) runs;
    }

    double fellAFight() {
        return Arrays.stream(lands).mapToInt(l -> Arrays.stream(l.fell).sum()).sum() / (double) Math.max(1, Arrays.stream(lands).mapToInt(l -> l.fights).sum());
    }
}
