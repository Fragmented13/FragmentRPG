package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * Whole fights with growth by lot: a band with forms and cards drawn at random, against creatures drawn at random, played by
 * somebody who gives any order the rules allow and any answer they take. The same seed plays the same fight, stepped as a game
 * steps it or answered at once.
 */
final class Rolling implements Player {
    static final List<String> CLASSES = List.of("Mage", "Warrior", "Healer", "Tank", "Ranger");
    static final RulesData DATA = RulesData.defaults();

    private final Random pick;
    private Asks.Act next;

    Rolling(long seed) {
        pick = new Random(seed);
    }

    static Rules rules() {
        Rules k = Rules.before();
        k.set("GROWTH", 2);
        return k;
    }

    /** Four of the five classes, each with a form on some of its spells and some cards. */
    static List<Unit> band(Rules k, Random r, int level) {
        List<String> names = new ArrayList<>(CLASSES);
        java.util.Collections.shuffle(names, r);
        List<Unit> out = new ArrayList<>();
        Growth g = DATA.growth();
        for (String name : names.subList(0, 4)) {
            Unit u = Unit.hero(k, DATA.hero(name), level);
            Grown.Taken t = new Grown.Taken();
            for (String spell : Growth.spellsOf(u.def)) {
                List<Growth.Form> forms = g.formsOf(spell);
                if (!forms.isEmpty() && r.nextInt(3) > 0) t.forms.put(spell, forms.get(r.nextInt(forms.size())).id);
            }
            for (Growth.Card c : g.cardsOf(name)) if (r.nextInt(3) == 0) t.cards.put(c.id, 1 + r.nextInt(c.cap));
            if (name.equals("Warrior") && r.nextInt(3) == 0) {
                List<Growth.Trophy> all = new ArrayList<>(g.trophies());
                t.trophy = all.get(r.nextInt(all.size())).id;
            }
            Grown.put(k, g, u, t);
            u.hp = u.maxHp;
            u.flips = u.flipsMax;
            u.sides = u.sidesMax;
            u.uses = u.usesMax;
            u.sigc = r.nextInt(3) == 0 ? 100 : 0;
            out.add(u);
        }
        return out;
    }

    static List<Unit> foes(Rules k, Random r, int level) {
        List<UnitDef> all = new ArrayList<>(DATA.enemies());
        int act = 1 + r.nextInt(3), n = 1 + r.nextInt(5);
        boolean big = r.nextInt(3) == 0;
        List<Unit> out = new ArrayList<>();
        for (int i = 0; i < n; i++) {
            boolean lead = big && i == 0;
            Unit e = Unit.enemy(k, all.get(r.nextInt(all.size())), stage(act, level), lead ? r.nextBoolean() ? k.BOSS : k.MINIBOSS : k.NORMAL, lead, 4);
            if (!lead && r.nextInt(6) == 0) {
                Unit.Affix[] a = Unit.Affix.values();
                e.affix = a[r.nextInt(a.length)];
            }
            out.add(e);
        }
        return out;
    }

    private static Stage stage(int act, int level) {
        try {
            var c = Stage.class.getDeclaredConstructors()[0];
            c.setAccessible(true);
            return (Stage) c.newInstance(9 * act, act, 9, Stage.Kind.NORMAL, level);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }

    static Fight fight(long seed, FightLog log) {
        Random r = new Random(seed);
        Rules k = rules();
        int level = 1 + r.nextInt(15);
        List<Unit> band = band(k, r, level);
        return new Fight(k, DATA, band, foes(k, r, level), new Rng(seed), new Supplies(r.nextInt(4)), log, r.nextInt(4) == 0);
    }

    // ---- what it does

    private <T> T any(List<T> of) {
        return of.get(pick.nextInt(of.size()));
    }

    private static List<Unit> aims(Fight f) {
        List<Unit> out = new ArrayList<>(f.party);
        out.addAll(f.foes);
        out.add(null);
        return out;
    }

    /** Whatever the waiting member may do now, any of it: something quick one time in three, else an action. */
    private Asks.Act act(Fight f, Unit u) {
        if (f.quickLeft() && pick.nextInt(3) == 0) {
            List<Asks.Act> may = new ArrayList<>();
            if (f.supplies.potions > 0) may.add(Asks.Act.SIP);
            if (f.canPower()) may.add(Asks.Act.POWER);
            for (Order q : f.quicks()) {
                if (q.kind == Order.Kind.POWER) may.add(Asks.Act.quick(q));
                else for (Unit t : aims(f)) {
                    Order o = Order.skill(q.skill, t);
                    if (f.quickProblem(o) == null) may.add(Asks.Act.quick(o));
                }
            }
            if (!may.isEmpty()) return any(may);
        }
        List<Order> may = new ArrayList<>();
        if (f.problem(Order.power()) == null) may.add(Order.power());
        List<Skill> kit = new ArrayList<>(u.kit);
        kit.add(u.sig);
        for (Skill s : kit) for (Unit t : aims(f)) {
            Order o = Order.skill(s, t);
            if (f.problem(o) == null) may.add(o);
        }
        if (may.isEmpty() || pick.nextInt(12) == 0) return Asks.Act.order(Order.guard());
        Order o = any(may);
        return Asks.Act.order(pick.nextInt(3) == 0 && o.kind == Order.Kind.SKILL ? o.steadied() : o);
    }

    /** Steps the fight to its end as a game does; or so many answers of it. */
    int step(Fight f, int most) {
        int n = 0;
        while (n < most) {
            Unit u = f.advance();
            if (u == null) return n;
            n++;
            switch (f.asks()) {
                case ORDER -> {
                    Asks.Act a = act(f, u);
                    switch (a.kind()) {
                        case SIP -> f.sip();
                        case POWER -> f.power();
                        case QUICK -> f.quick(a.order());
                        case ORDER -> f.act(a.order());
                    }
                }
                case FLIP -> f.answerFlip(this);
                case ONRUSH -> f.onrush(onrush(f, u));
                case CHOICE -> f.choose(choose(f, f.choice()));
                default -> throw new IllegalStateException();
            }
        }
        return n;
    }

    @Override
    public Quick quick(Fight f, Unit u) {
        next = act(f, u);
        return next.kind() == Asks.Act.Kind.SIP ? Quick.POTION : next.kind() == Asks.Act.Kind.POWER ? Quick.POWER : Quick.NONE;
    }

    @Override
    public Order quickMove(Fight f, Unit u) {
        return next.kind() == Asks.Act.Kind.QUICK ? next.order() : null;
    }

    @Override
    public Order order(Fight f, Unit u) {
        Asks.Act a = next != null && next.kind() == Asks.Act.Kind.ORDER ? next : act(f, u);
        next = null;
        return a.order();
    }

    @Override
    public int flip(Fight f, Roll r) {
        return pick.nextInt(3) == 0 ? pick.nextInt(r.dice.length) : -1;
    }

    @Override
    public boolean turn(Fight f, Roll r, Unit holder, int die) {
        return pick.nextBoolean();
    }

    @Override
    public boolean onrush(Fight f, Unit u) {
        return pick.nextInt(3) == 0;
    }

    @Override
    public int choose(Fight f, Choice c) {
        return c.aims() ? pick.nextInt(c.bodies().size() + 1) - 1 : pick.nextInt(2);
    }
}
