package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Unit;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.function.Consumer;

/**
 * How long the fights of whole journeys last, by land and by kind: rounds; segments, as the world counts them for its log's line at a fight's
 * end (the opening, then one for each answer the fight waits for: an order, a die turned or left, a quick move, an Onrush, a choice; what
 * the enemies do until the next answer is in it); the enemies' own turns; how much health the big one has left when the last of its friends
 * falls, and the rounds from there on; the told blows of a fight that landed and those that were broken; what the band loses. {@code journey pace}.
 */
final class Paces {
    /** His own rate on Dec 23: 1,204 s for the 215 segments of six fights. */
    static final double SECONDS = 5.6;
    static final String[] KINDS = {"fight", "elite", "mini", "boss"};

    /** So many numbers. */
    static final class Numbers {
        private double[] xs = new double[64];
        int n;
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

        double mean() {
            double s = 0;
            for (int i = 0; i < n; i++) s += xs[i];
            return s / Math.max(1, n);
        }
    }

    /** All fights of one kind in one land. */
    static final class Row {
        int won, falls, fell, landed, broken;
        final Numbers rounds = new Numbers(), segments = new Numbers(), theirs = new Numbers(), left = new Numbers(), alone = new Numbers(),
                hurt = new Numbers(), health = new Numbers();

        void lay(Row r) {
            won += r.won;
            falls += r.falls;
            fell += r.fell;
            landed += r.landed;
            broken += r.broken;
            Numbers[] a = {rounds, segments, theirs, left, alone, hurt, health}, b = {r.rounds, r.segments, r.theirs, r.left, r.alone, r.hurt, r.health};
            for (int i = 0; i < a.length; i++) for (int x = 0; x < b[i].n; x++) a[i].add(b[i].xs[x]);
        }
    }

    final Row[][] rows = new Row[3][KINDS.length];
    private int land, kind, asked;
    /** The fights that took LONG rounds or more: where, how they ended, and who still stood then with how much health. */
    final List<String> longest = new ArrayList<>();
    static final int LONG = 20;
    /** The journey they belong to, in the words of its command. */
    String journey = "";

    Paces() {
        for (Row[] of : rows) for (int i = 0; i < of.length; i++) of[i] = new Row();
    }

    /** Sits between the fight and its player, and counts what it is asked. */
    Player seat(Journey.Meeting m, int land, Player p) {
        this.land = land - 1;
        kind = switch (m.kind()) {
            case ELITE -> 1;
            case MINI -> 2;
            case BOSS -> 3;
            default -> 0;
        };
        asked = 1;                              // the opening
        return (Player) Proxy.newProxyInstance(Paces.class.getClassLoader(), new Class<?>[]{Player.class}, (proxy, method, a) -> {
            Object got;
            try {
                got = method.invoke(p, a);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
            switch (method.getName()) {
                case "order", "flip", "turn", "choose" -> asked++;
                case "quick" -> asked += got == Player.Quick.NONE ? 0 : 1;
                case "quickMove" -> asked += got == null ? 0 : 1;
                case "onrush" -> asked += (Boolean) got ? 1 : 0;
                default -> { }
            }
            return got;
        });
    }

    FightLog fight() {
        return (FightLog) Proxy.newProxyInstance(Paces.class.getClassLoader(), new Class<?>[]{FightLog.class}, new Seen());
    }

    private final class Seen implements InvocationHandler {
        private List<Unit> party, foes;
        private Unit big;
        private int rounds, theirs, falls, alone, landed, broken;
        private boolean lonely;
        private double left = -1, hurt;
        private double[] had;

        @Override
        public Object invoke(Object proxy, Method m, Object[] a) {
            switch (m.getName()) {
                case "begins" -> {
                    if (party == null) begins((List<?>) a[0]);
                }
                case "round" -> {
                    look();
                    rounds = (Integer) a[0];
                    if (lonely) alone++;
                }
                case "turn" -> {
                    look();
                    if (((Unit) a[0]).side == Unit.ENEMIES) theirs++;
                }
                case "rolled" -> {
                    look();
                    Roll r = (Roll) a[0];
                    if (r.actor.side == Unit.ENEMIES && r.skill.omen) landed++;
                }
                case "omenBroken" -> {
                    look();
                    broken++;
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
                    return "Paces";
                }
                default -> look();
            }
            return null;
        }

        private void begins(List<?> order) {
            for (Object x : order) {
                Unit u = (Unit) x;
                if (u.side == Unit.PARTY) party = u.team;
                else foes = u.team;
            }
            for (Unit u : foes) if (u.big) big = u;
            had = new double[party.size()];
            for (int i = 0; i < had.length; i++) had[i] = Math.max(0, party.get(i).hp);
        }

        private void look() {
            if (party == null) return;
            for (int i = 0; i < had.length; i++) {
                Unit p = party.get(i);
                double now = Math.max(0, p.hp);
                if (now < had[i]) hurt += (had[i] - now) / p.maxHp / had.length;
                if (now <= 0 && had[i] > 0) falls++;
                had[i] = now;
            }
            if (big == null || big.hp <= 0) return;
            for (Unit f : foes) if (f != big && f.hp > 0) {
                lonely = false;
                return;
            }
            if (!lonely && left < 0) left = big.hp / (double) big.maxHp;
            lonely = true;
        }

        private void ended(boolean win) {
            if (rounds >= LONG) longest.add(journey + ", land " + (land + 1) + " " + KINDS[kind] + ": " + (win ? "won" : "lost") + " in " + rounds + " rounds | " + up(foes) + " | " + up(party));
            Row r = rows[land][kind];
            r.rounds.add(rounds);
            r.segments.add(asked);
            r.theirs.add(theirs);
            r.hurt.add(hurt);
            if (big != null) {
                r.left.add(Math.max(0, left));
                r.alone.add(alone);
                r.health.add(big.maxHp);
            }
            if (win) r.won++;
            r.falls += falls;
            r.landed += landed;
            r.broken += broken;
            if (falls > 0) r.fell++;
        }
    }

    private static String up(List<Unit> of) {
        StringBuilder b = new StringBuilder();
        for (Unit u : of) if (u.hp > 0) b.append(b.length() == 0 ? "" : ", ").append(u.name).append(' ').append(u.hp).append('/').append(u.maxHp);
        return b.length() == 0 ? "nobody" : b.toString();
    }

    // ---- what it says

    private static String three(Numbers v, int dec) {
        return Fmt.f(v.at(0.5), 0, dec) + "/" + Fmt.f(v.at(0.8), 0, dec) + "/" + Fmt.f(v.at(0.95), 0, dec);
    }

    static String head() {
        return Fmt.pad("", -12) + "  fights   won  rounds 50/80/95  segments 50/80/95  seconds 50/95  their turns  falls  fell in  the band loses  the big one: health, left when alone 50/80, rounds alone 50/95, told blows landed+broken a fight";
    }

    static String line(String name, Row r) {
        int n = Math.max(1, r.rounds.n);
        String s = Fmt.pad(name, -12) + Fmt.d(r.rounds.n, 8) + Fmt.f(100.0 * r.won / n, 6, 1) + "  " + Fmt.pad(three(r.rounds, 0), -15) + "  " + Fmt.pad(three(r.segments, 0), -17) + "  "
                + Fmt.pad(Fmt.f(SECONDS * r.segments.at(0.5), 0, 0) + "/" + Fmt.f(SECONDS * r.segments.at(0.95), 0, 0), -13) + "  " + Fmt.pad(Fmt.f(r.theirs.at(0.5), 0, 0), 11) + "  "
                + Fmt.f(r.falls / (double) n, 5, 2) + Fmt.f(100.0 * r.fell / n, 8, 0) + "%  " + Fmt.pad(Fmt.f(100 * r.hurt.mean(), 0, 0) + "%", 14);
        if (r.health.n > 0) s += "  " + Fmt.f(r.health.at(0.5), 0, 0) + ", " + Fmt.f(100 * r.left.at(0.5), 0, 0) + "/" + Fmt.f(100 * r.left.at(0.8), 0, 0) + "%, " + Fmt.f(r.alone.at(0.5), 0, 0) + "/" + Fmt.f(r.alone.at(0.95), 0, 0)
                + ", " + Fmt.f(r.landed / (double) n, 0, 1) + "+" + Fmt.f(r.broken / (double) n, 0, 1);
        return s;
    }

    void show(Consumer<String> out) {
        out.accept(head());
        for (int l = 0; l < 3; l++) for (int i = 0; i < KINDS.length; i++) if (rows[l][i].rounds.n > 0) out.accept(line("land " + (l + 1) + " " + KINDS[i], rows[l][i]));
    }
}
