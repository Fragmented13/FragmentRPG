package dev.fragment.rpg.rules;

import dev.fragment.rpg.rules.foes.Tricks;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * A short scene of the lands' creatures, played by the rules with the dice laid out (a face for each die; when none is left, an average
 * one) and told to whoever listens: what /rpg check 21 foes shows is written from these (stage.FoeTakesTest). No turn is played round it,
 * so it holds just the moves its script names.
 */
public final class FoesTakeScene {
    private static final class Laid extends Rng {
        private final ArrayDeque<Integer> q = new ArrayDeque<>();

        Laid() {
            super(1);
        }

        @Override
        public double unit() {
            Integer x = q.poll();
            return x == null ? 0.5 : (x - 0.5) / 20;
        }

        @Override
        public int pick(double[] weights, int n) {
            return 0;
        }

        @Override
        public int pick(int n) {
            return 0;
        }
    }

    public final Fight f;
    public final Rules k;
    private final RulesData data = RulesData.defaults();
    private final Laid rng = new Laid();
    private final FightLog log;

    /** foes: names, a ! behind a big one; log: who listens, made for these rules. */
    public FoesTakeScene(Rules k, int level, List<String> heroes, List<String> foes, Function<Rules, FightLog> log) {
        this.k = k;
        Stage at = null;
        for (Stage s : Run.plan(k)) if (at == null && s.level == level && s.kind == Stage.Kind.NORMAL) at = s;
        List<Unit> party = new ArrayList<>(), theirs = new ArrayList<>();
        for (String n : heroes) {
            Unit u = Unit.hero(k, data.hero(n), level);
            u.flips = u.flipsMax = u.sides = u.sidesMax = u.uses = 0;
            put(u, "reaction", null);
            put(u, "classPower", null);
            u.attrs[Stats.LUCK] = 0;
            party.add(u);
        }
        for (String n : foes) {
            boolean big = n.endsWith("!");
            theirs.add(Unit.enemy(k, data.enemy(big ? n.substring(0, n.length() - 1) : n), at, big ? k.BOSS : k.NORMAL, big, 4));
        }
        this.log = log.apply(k);
        f = new Fight(k, data, party, theirs, rng, new Supplies(3), this.log, false);
        for (Unit u : party) {
            u.mana = u.maxMana;
            u.steppers = u.keepers = List.of();
        }
        for (Unit u : theirs) if (u.trk != null) Tricks.give(u, k);
    }

    private static void put(Unit u, String field, Object to) {
        try {
            java.lang.reflect.Field x = Unit.class.getField(field);
            x.setAccessible(true);
            x.set(u, to);
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException(e);
        }
    }

    public Unit hero(String name) {
        for (Unit u : f.party) if (u.name.equals(name)) return u;
        throw new IllegalArgumentException(name);
    }

    public Unit foe(int i) {
        return f.foes.get(i);
    }

    /** It shows this move, aimed at him (null: at nobody by name); told: a blow it winds up, with so many pips left. */
    public void shows(Unit e, String move, Unit at, boolean told, int pips) {
        Intent it = new Intent(k.foes().move(move), at);
        it.told = told;
        it.pips = pips;
        it.brace = pips;
        it.wind = 0;
        e.intents.clear();
        e.intents.add(it);
        log.shows(e, it);
    }

    /** What every creature shows, told anew: a listener that has only just begun to listen knows nothing of it. */
    public void tells() {
        for (Unit e : f.foes) for (Intent it : e.intents) log.shows(e, it);
    }

    /** A creature's action now: the move it shows. */
    public void acts(Unit e, int... dice) {
        lay(dice);
        log.turn(e, false);
        Tricks.turnStarts(e);
        if (e.hp > 0 && e.skip > 0) e.skip--;
        else if (e.hp > 0) f.enemyNow(e);
        f.fallenNow();
        Tricks.settle(e.ring);
    }

    /** A hero's move now, on these. */
    public void does(Unit u, String move, List<Unit> at, int... dice) {
        lay(dice);
        u.mana = u.maxMana;
        f.actAs(u, move.equals("Guard") ? Order.guard() : Order.skill(u.kit.stream().filter(s -> s.name.equals(move)).findFirst().orElseThrow(() -> new IllegalArgumentException(u.name + " knows no " + move)), at.get(0)));
    }

    public void starts(Unit u) {
        log.turn(u, false);
        Tricks.turnStarts(u);
        f.fallenNow();
    }

    public void ends(Unit u) {
        Tricks.turnEnds(u);
        f.fallenNow();
    }

    public void settles() {
        Tricks.settle(f.foes.get(0).ring);
    }

    public void round() {
        f.roundNow();
    }

    private void lay(int... dice) {
        rng.q.clear();
        for (int d : dice) rng.q.add(d);
    }
}
