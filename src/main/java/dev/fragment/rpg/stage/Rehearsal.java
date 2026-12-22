package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Choice;
import dev.fragment.rpg.rules.growth.Grew;
import dev.fragment.rpg.rules.growth.Grown;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Move;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Growth's evolutions tried with nobody looking (Rules.GROWTH; Dec 22): one whole fight for a form, stepped question by question as the
 * battle's screen steps it, its cues made as for a client. The hero casts the form whenever the rules let it, with all the mana it
 * takes, and answers every question one way or the other; its three companions Strike, and all four stand on three times their health, or
 * a caster falls before its first turn (this measures no balance). A boot of the server plays all of them
 * ({@code -Dfragment.rpg.forms=1}, world.FormsCheck), and so does a test.
 */
public final class Rehearsal {
    private Rehearsal() { }

    /** The level it is played at, where a hero has all its spells; the answers after which a fight has no end. */
    private static final int LEVEL = 13, MOST = 3000;
    /** Casts after which the hero Strikes, so that a fight comes to its end. */
    private static final int ENOUGH = 6;
    /** So many times its health a member has here. */
    private static final int STANDS = 3;

    /**
     * What came of one form's fight.
     *
     * @param told    what growth told of it, by kind
     * @param ms      how long it would play on the screen, the choosing left out
     * @param fault   what broke, or null
     */
    public record Line(String cls, String spell, String form, boolean won, int rounds, int casts, Map<Grew.What, Integer> told, int cues, long ms, String fault) {
        /** Did the form play, and nothing break? */
        public boolean ok() {
            return fault == null && casts > 0;
        }

        /** The line for the log. */
        public String line() {
            StringBuilder b = new StringBuilder(cls + ", " + spell + " as " + form + ": ");
            if (fault != null) return b.append("FAILED: ").append(fault).toString();
            if (casts == 0) b.append("FAILED: never cast; ");
            b.append(won ? "won" : "lost").append(" in ").append(rounds).append(rounds == 1 ? " round" : " rounds").append(", cast ").append(casts).append(casts == 1 ? " time" : " times");
            if (!told.isEmpty()) {
                b.append(", told");
                told.forEach((k, n) -> b.append(' ').append(k).append(n == 1 ? "" : " x" + n));
            }
            return b.append(", ").append(cues).append(" cues, ").append(ms / 1000).append(" s on the screen").toString();
        }
    }

    /** Every form of the game, class by class. */
    public static List<Growth.Form> forms(RulesData data) {
        List<Growth.Form> out = new ArrayList<>(data.growth().forms());
        List<String> order = List.of("Mage", "Warrior", "Tank", "Healer", "Ranger");
        out.sort(Comparator.comparingInt(f -> order.indexOf(f.cls)));
        return out;
    }

    /** One form's fight, from this seed. k: rules with growth on. */
    public static Line play(Rules k, RulesData data, Growth.Form form, long seed) {
        Map<Grew.What, Integer> told = new TreeMap<>();
        int[] casts = new int[1];
        int cues = 0;
        long ms = 0;
        Fight f = null;
        try {
            List<Unit> party = new ArrayList<>();
            party.add(Unit.hero(k, data.hero(form.cls), LEVEL));
            for (String c : List.of("Tank", "Healer", "Mage", "Warrior")) if (!c.equals(form.cls) && party.size() < 4) party.add(Unit.hero(k, data.hero(c), LEVEL));
            Unit me = party.get(0);
            Grown.Taken taken = new Grown.Taken();
            taken.forms.put(form.base, form.id);
            Grown.put(k, data.growth(), me, taken);
            for (Unit u : party) u.hp = u.maxHp *= STANDS;
            Rng rng = new Rng(seed);
            List<UnitDef> heroes = new ArrayList<>();
            for (Unit u : party) heroes.add(u.def);
            dev.fragment.rpg.rules.Stage room = null;
            for (dev.fragment.rpg.rules.Stage st : Run.plan(k)) if (room == null && st.level >= LEVEL && st.kind == dev.fragment.rpg.rules.Stage.Kind.NORMAL) room = st;
            StagePlayer stage = new StagePlayer(k, Actions.defaults(), null);
            FightLog log = (FightLog) Proxy.newProxyInstance(FightLog.class.getClassLoader(), new Class<?>[]{FightLog.class}, (p, m, a) -> {
                if (m.getName().equals("grew")) told.merge(((Grew) a[0]).what(), 1, Integer::sum);
                if (m.getName().equals("action") && a[0] == me && a[1] instanceof Move s && form.id.equals(s.form)) casts[0]++;
                try {
                    return m.invoke(stage, a);
                } catch (InvocationTargetException e) {
                    throw e.getCause();
                }
            });
            f = new Fight(k, data, party, Run.encounter(k, data, room, rng, Run.scale(k, heroes, List.of())), rng, new Supplies(3), log, false);
            stage.watch(f.party, f.foes);
            int answers = 0;
            for (Unit u = f.advance(); u != null; u = f.advance()) {
                if (++answers > MOST) throw new IllegalStateException("no end after " + MOST + " answers");
                Segment s = stage.take();
                cues += s.cues.size();
                ms += s.length;
                answer(f, u, me, form, casts[0], answers);
            }
            Segment s = stage.take();
            return new Line(form.cls, form.base, form.id, f.result.win, f.result.rounds, casts[0], told, cues + s.cues.size(), ms + s.length, null);
        } catch (RuntimeException | Error e) {
            StackTraceElement at = e.getStackTrace().length > 0 ? e.getStackTrace()[0] : null;
            return new Line(form.cls, form.base, form.id, false, f == null ? 0 : f.result.rounds, casts[0], told, cues, ms, e + (at == null ? "" : " at " + at));
        } finally {
            if (f != null) f.close();
        }
    }

    private static void answer(Fight f, Unit u, Unit me, Growth.Form form, int casts, int turn) {
        switch (f.asks()) {
            case ONRUSH -> f.onrush(true);
            case FLIP -> f.flip(turn % 2 == 0 ? -1 : f.turning() == Fight.Turning.OWN ? 0 : f.turnDie());
            case CHOICE -> {
                Choice c = f.choice();
                f.choose(c.aims() ? c.wise() : turn % 2);
            }
            default -> {
                if (u == me && casts < ENOUGH) {
                    me.mana = me.maxMana;
                    if (me.sig.name.equals(form.base)) me.sigc = 100;
                    Order o = evolved(f, me, form);
                    if (o != null) {
                        if (f.quickProblem(o) == null) f.quick(o);
                        else f.act(o);
                        return;
                    }
                }
                Skill strike = u.kit.get(0);
                for (Unit e : f.foes) {
                    if (f.problem(Order.skill(strike, e)) != null) continue;
                    f.act(Order.skill(strike, e));
                    return;
                }
                f.act(Order.guard());
            }
        }
    }

    /** The form's move aimed at the first it may be aimed at: nobody, an enemy, the most hurt of the band; null if the rules do not let it now. */
    private static Order evolved(Fight f, Unit me, Growth.Form form) {
        List<Skill> moves = new ArrayList<>(me.kit);
        moves.add(me.sig);
        List<Unit> aims = new ArrayList<>();
        aims.add(null);
        aims.addAll(Dice.living(f.foes));
        List<Unit> band = new ArrayList<>(f.party);
        band.sort(Comparator.comparingDouble(p -> p.hp / (double) p.maxHp));
        aims.addAll(band);
        for (Skill s : moves) {
            if (!(s instanceof Move m) || !form.id.equals(m.form)) continue;
            for (Unit t : aims) {
                Order o = Order.skill(s, t);
                if (f.quickProblem(o) == null || f.problem(o) == null) return o;
            }
        }
        return null;
    }
}
