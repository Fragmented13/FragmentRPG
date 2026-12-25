package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;
import java.util.function.ToDoubleFunction;

/**
 * The simulated player's side of growth (Rules.GROWTH), a port of section 12 of the model's rules/growth.py: every move of a hero
 * at its best place, in points of damage that count, the quick moves of its turn, and its picks between the fights. A test helper,
 * never game code: its numbers are the model's guesses about what a move is worth, no rules. Sums keep the model's order.
 */
public final class Weigh {
    /** What a move is worth at its best place, and that place: a group, one body, or neither. */
    private record At(double v, List<Unit> group, Unit one) {
        Unit first() {
            return group != null ? group.get(0) : one;
        }
    }

    private static final At NOTHING = new At(0.0, null, null);

    /** One of a hero's options: what it is worth, the order, where it goes. */
    public record Option(double v, Order order, Unit first) { }

    private final Rules k;
    private final RulesData data;
    private final Map<Move, Move> noStatus = new ConcurrentHashMap<>(), shots = new ConcurrentHashMap<>();

    public Weigh(Rules k, RulesData data) {
        this.k = k;
        this.data = data;
    }

    // ---- small sums

    private static <T> double sum(List<T> of, ToDoubleFunction<T> f) {
        double[] xs = new double[of.size()];
        int n = 0;
        for (T x : of) xs[n++] = f.applyAsDouble(x);
        return Stats.sum(xs, n);
    }

    private static List<Unit> where(List<Unit> of, java.util.function.Predicate<Unit> p) {
        List<Unit> out = new ArrayList<>();
        for (Unit x : of) if (p.test(x)) out.add(x);
        return out;
    }

    private static double strong(Unit u) {
        return Math.max(u.power, u.magic);
    }

    private double damage(Unit u, Unit e, Skill s) {
        return Dice.damage(k, u, e, s);
    }

    private double[] odds(Unit u, Unit e, Skill s) {
        return Dice.odds(k, u, e, s, false);
    }

    private double bite(Unit u) {
        return Harm.bite(u.field, u);
    }

    private double shownNext(Unit e) {
        return Worth.shown(k, e, e.opp, true);
    }

    /** What an enemy's next action is expected to do: its shown attack, or a share of its strength if it shows none. */
    private double turnWorth(Unit e) {
        if (Turns.idle(e) || e.cower > 0) return 0.0;
        double v = shownNext(e);
        return v > 0 ? v : 0.5 * strong(e);
    }

    private double lostWorth(Unit e) {
        return turnWorth(e) * (e.big ? 1.0 - k.TOPPLE_BOSS : 1.0);
    }

    /** How much of a blow that lands a turn from now still finds somebody. */
    private double standingLater(Unit u) {
        int left = 0;
        for (Unit e : u.opp) if (e.hp > 0) left += e.hp;
        double round = sum(Dice.living(u.team), p -> 1.1 * strong(p));
        return Math.max(0.15, Math.min(0.9, 0.45 * left / Math.max(1.0, round)));
    }

    /** What a mend of the most hurt member is worth. */
    private double mendWorth(Unit u, double amt) {
        Unit p = Bodies.mostHurt(u.team);
        return p == null ? 0.0 : Math.min(amt, p.top() - p.hp) * (p.hp < 0.5 * p.maxHp ? 1.2 : 0.5);
    }

    // ---- rows

    /** The chance that a row's moment and faces come up on this roll: from the plain odds, the faces as a share of twenty. */
    private double chance(Row r, Unit u, Unit e, Move s) {
        double[] c = odds(u, e, s);
        double part = r.faces == null ? (r.hi - r.lo + 1) / 20.0 : switch (r.faces) {
            case EVEN, ODD -> 0.5;
            case PAIR -> 0.4;
            case GOLD -> 0.0;
        };
        if (r.when == Words.When.KILL) return Worth.blow(k, u, e, s).kill();
        double p = switch (r.when) {
            case LANDS -> c[0] + c[1] + c[2];
            case HIT -> c[0] + c[1];
            case CRIT -> c[0];
            case GRAZE -> c[2];
            case MISS -> c[3];
            default -> 1.0;
        };
        if (r.cond.rider) p = Math.min(p, c[0] + c[1] * Math.max(0.0, Math.min(1.0, (21 - e.ward) / 14.0)));
        boolean top = r.faces == null && r.hi == 20;
        return part < 1.0 && (r.when == Words.When.HIT || r.when == Words.When.LANDS) && top ? Math.min(p, part) : p * part;
    }

    /** The conditions of a row that can be read before the roll. */
    private boolean mayHold(Row r, Unit u, Unit e, int ills) {
        Row.Cond c = r.cond;
        if (!Rows.now(k, c, u, e)) return false;
        if (c.anyStatus && ills == 0 || (c.status & ~ills) != 0) return false;
        return !(c.full && e.hp < e.maxHp || c.times != null && u.notes.times.getOrDefault(r.key, 0) >= c.times
                || c.once == Words.Once.FIGHT && u.painted.getOrDefault(r.key, 0) == 1);
    }

    /** What a move's rows are worth on this body. */
    private double rowsWorth(Unit u, Unit e, Move s) {
        double v = 0.0;
        int ills = Harm.ills(e);
        for (Row r : s.rows) {
            if (!mayHold(r, u, e, ills)) continue;
            double w = sum(r.deeds, d -> deed(u, d, d.who, e, s));
            if (w != 0) v += (r.when == Words.When.CAST || r.when == Words.When.WHOLE ? 1.0 : chance(r, u, e, s)) * w;
        }
        return v;
    }

    /** What a verb is worth on this body, or on those it names. */
    private double deed(Unit u, Row.Deed d, Words.Who who, Unit e, Move s) {
        if (d.big != null && e.big) return sum(d.big, x -> deed(u, x, x.who, e, s));
        if (who != null && who.enemies() && !d.verb.onWhole()) {
            return sum(Verbs.whom(u, d, new Blow(u, e, s, null, 0), u.field), x -> deed(u, d, null, x, s));
        }
        if (d.alone != null && !d.alone.isEmpty() && worth(u, d, e, s) <= 0.0) return sum(d.alone, x -> deed(u, x, x.who, e, s));
        int n = who == Words.Who.BAND ? u.team.size() : who == Words.Who.ALLIES ? u.team.size() - 1 : who == Words.Who.HURT ? d.n(1) : 1;
        return worth(u, d, e, s) * n;
    }

    private double worth(Unit u, Row.Deed d, Unit e, Move s) {
        double x = d.x(0.0);
        return switch (d.verb) {
            case HARM -> harm(u, d, e, s);
            case STATUS -> status(u, d, e);
            case SHOVE, PULL, HURL, SWAP -> moved(d, e);
            case CRIT -> (u.critPow - 1.0) * Math.min(e.hp, damage(u, e, s));
            case SKIP, VOID -> lostWorth(e);
            case FREEZE -> e.worn.containsKey(Mark.FROZEN) ? 0.0 : 0.9 * lostWorth(e);
            case FLOAT -> e.intents.isEmpty() || e.intents.get(0).skill.kind != Skill.Kind.ATTACK || Dice.reach(k, e, e.intents.get(0).skill) != Dice.Reach.MELEE ? 0.0 : lostWorth(e);
            case HUSH -> e.intents.isEmpty() || Dice.reach(k, e, e.intents.get(0).skill) == Dice.Reach.MELEE ? 0.0 : lostWorth(e);
            case CRACK -> e.worn.containsKey(Mark.CRACKED) ? 0.0 : 0.55 * turnWorth(e) * d.turns(0);
            case TURNCOAT -> e.worn.containsKey(Mark.TURNCOAT) ? 0.0 : 1.3 * turnWorth(e);
            case LANTERN -> {
                boolean lit = false;
                for (Thing th : u.things) lit |= th.kind == Thing.Kind.LANTERN && th.body == e;
                yield lit ? 0.0 : 2.0 * mendWorth(u, x * u.magic);
            }
            case BARB -> e.worn.containsKey(Mark.BARB) ? 0.0 : Math.min(e.hp, 2.0 * x * u.power * u.out);
            case HOLD_DIE -> Grown.own(u, Own.HELD_DIE) != 0 && e.fate == 0 ? 0.15 * turnWorth(e) + 0.1 * u.magic : 0.0;
            case TICK -> e.burnT > 0 ? 0.5 * Math.min(e.hp, e.burnD) : 0.0;
            case DETONATE -> {
                if (e.burnT <= 0) yield 0.0;
                int beside = 0;
                for (Unit o : e.team) if (o != e && o.hp > 0 && o.stands() == e.stands()) beside++;
                yield Math.min(e.hp, e.burnT * e.burnD) * (0.4 + x * beside);
            }
            case SPREAD -> bite(u);
            case CARRY -> 0.4 * damage(u, e, s);
            case ILLS -> 0.75 * x * u.power * u.out * Integer.bitCount(Harm.ills(e));
            case AGAIN -> d.who == Words.Who.ANOTHER && Bodies.count(u.opp) <= 1 ? 0.0 : 0.6 * damage(u, e, s) * d.x(1.0);
            case STRIKE -> 0.6 * Math.max(u.power, 0.6 * u.magic) * d.x(1.0);
            case SWALLOW -> e.big ? 0.0 : 0.25 * x * e.maxHp + 0.3 * strong(e);
            case ROUT -> e.big || e.notes.dared ? 0.0 : d.n(0) / 20.0 * (e.hp + strong(e));
            case PLATE -> (e.notes.plates < d.max ? 0.12 * Math.min(e.hp, 5.0 * u.power) : 0.0) + 0.1 * u.power;
            case REAP -> {
                int lost = e.notes.wound == null ? 0 : e.notes.wound.lost();
                yield mendWorth(u, x * lost) + 0.1 * x * lost;
            }
            case STEAL -> 0.5 * lostWorth(e) + (!e.intents.isEmpty() && u.notes.loot == null ? 0.8 * e.intents.get(0).skill.mult * u.power : 0.0);
            case TROPHY -> u.grown.taken.trophy == null && u.field.growth.trophy(e.name) != null ? 0.3 * u.power : 0.0;
            case HOLD -> e.big ? 0.0 : 0.5 * Worth.incoming(k, u.team, u.opp, u).at().get(u);
            case SHAFT -> {
                int in = 0;
                for (Unit o : e.team) if (o.hp > 0 && o.stands() == e.stands()) in++;
                yield 0.75 * x * u.power * in;
            }
            case LINK -> x * 1.2 * u.power;
            case PIPS -> 0.3 * turnWorth(e);
            case GOAD -> 0.15 * turnWorth(e);
            case LAST -> e.worn.containsKey(Mark.NAILED) ? 0.0 : 0.25 * turnWorth(e);
            case COWER -> e.notes.truce ? 0.0 : 0.25 * turnWorth(e);
            case TURN_FRONT -> 0.25 * turnWorth(e);
            case HEARTH -> 2.0 * mendWorth(u, bite(u));
            case MEND -> mendWorth(u, x * (d.of.equals("blow") ? 0.7 * damage(u, e, s) : basis(u, d)));
            case SHIELD -> 0.6 * x * (d.of.equals("blow") ? 0.7 * damage(u, e, s) : basis(u, d));
            case IGNITE -> Math.max(0.0, Math.min(e.hp, x * Gear.best(u) * d.turns) - e.burnT * e.burnD);
            case STORE -> mendWorth(u, 0.7 * x * damage(u, e, s));
            case OWE -> 0.03 * d.n(0) * strong(u);
            case KEEN -> 0.3 * strong(u);
            case SIDE -> 0.5 * u.power;
            case STONE -> 0.6 * u.power;
            case FLIP -> 0.4 * strong(u);
            case SIG -> 0.01 * d.n(0) * u.power;
            case MANA -> 0.4 * (d.of.equals("flow") ? u.flow : s.cost);
            case ROCKFALL -> u.notes.stones > 1 ? 0.7 * x * u.power * u.notes.stones : 0.0;
            case BURST_OUT -> 0.7 * x * u.power * Bodies.count(u.opp);
            default -> 0.0;
        };
    }

    /** What a verb's x is a share of, where that is the hero's own. */
    private double basis(Unit u, Row.Deed d) {
        return switch (d.of) {
            case "magic" -> u.magic * u.out;
            case "power" -> u.power * u.out;
            case "best" -> Gear.best(u);
            case "bite" -> bite(u);
            case "health" -> u.maxHp;
            case "grit" -> Param.param(k, u, "GRIT") * u.maxHp;
            default -> throw new IllegalArgumentException(d.of);
        };
    }

    private double harm(Unit u, Row.Deed d, Unit e, Move s) {
        return switch (d.of) {
            case "blow" -> Math.min(e.hp, d.x * damage(u, e, s) * 0.8);
            case "full" -> Math.min(e.hp, d.x * damage(u, e, s) * 1.0);
            case "arrows" -> Math.min(e.hp, d.x * Math.min(12, e.notes.arrows) * u.power * u.out);
            case "round" -> Math.min(e.hp, d.x * Math.max(0, u.notes.seenLast.getOrDefault(e.slot, e.maxHp) - e.hp));
            default -> Math.min(e.hp, d.x * basis(u, d));
        };
    }

    private double status(Unit u, Row.Deed d, Unit e) {
        double v = 0.0;
        int t = d.turns(1);
        for (String st : d.s) {
            switch (st) {
                case "burn", "other" -> v += Math.max(0.0, Math.min(e.hp, bite(u) * t) - e.burnT * e.burnD) + (e.burnT > 0 && Grown.own(u, Own.BURN_FLAMES) > 1 ? 0.4 * bite(u) : 0.0);
                case "chill" -> v += e.chill == 0 ? t * 0.125 * strong(e) * e.acts() : 0.0;
                case "buffet" -> v += e.buffet == 0 ? Math.min(e.hp, t * 2.0 * 0.125 * strong(u) * 1.3) : 0.0;
                case "stagger" -> v += e.steady != 0 || e.stag ? 0.0 : u.field.groundUnder(e, Words.Ground.BROKEN) != null ? lostWorth(e) : Worth.stagger(k, e, u.team);
                case "clumsy" -> v += e.worn.containsKey(Mark.CLUMSY) ? 0.0 : 0.35 * turnWorth(e);
                case "dazzle" -> v += 0.05 * strong(u) * t;
                default -> { }
            }
        }
        return v;
    }

    private double moved(Row.Deed d, Unit e) {
        if (e.big || !Bodies.mayMove(e)) return 0.0;
        boolean front = e.stands() == UnitDef.Rank.FRONT, back = e.stands() == UnitDef.Rank.BACK;
        if ((d.verb == Words.Verb.SHOVE || d.verb == Words.Verb.SWAP) && !front) return 0.0;
        if (d.verb == Words.Verb.PULL && (!back || !Bodies.frontHolds(e))) return 0.0;
        double v = d.verb == Words.Verb.SWAP || Bodies.frontHolds(e) ? turnWorth(e) : 0.0;
        return v + (back ? 0.3 * strong(e) : 0.0);
    }

    // ---- an attack

    /** What a blow of this move on an enemy is worth at a share of its size. */
    private double worthAt(Unit u, Unit e, Move s, double share, boolean wake) {
        Move x = s.scaled(share);
        if (s.kwOn == UnitDef.Rank.FRONT && e.stands() != UnitDef.Rank.FRONT) x = noStatus.computeIfAbsent(x, m -> m.with(d -> d.kw = null));
        double v;
        if (s.againstDie) {
            double d = damage(u, e, x) * u.critPow;
            v = 0.55 * (Math.min(e.hp, d) + (d >= e.hp ? 0.8 * strong(e) : 0.0));
        } else {
            v = Worth.attack(k, u, e, x, wake);
        }
        if (e.worn.containsKey(Mark.FROZEN) && !e.big) {
            double[] c = odds(u, e, x);
            v += c[1] * damage(u, e, x) * (u.critPow - 1.0) - (c[0] + c[1]) * shownNext(e);
        }
        return v;
    }

    /** What one blow of a move is worth on a body, at a share of it. */
    private interface Per {
        double of(Unit e, double share);
    }

    /** What a whole use of an attack is worth at a place: its rolls, extras, passes, spins and splash, its rows, what it leaves and how late it lands. */
    private double attack(Unit u, Move s, Place place, Per per) {
        List<Unit> live = Bodies.above(u);
        int n = Math.max(1, s.dice);
        double v = 0.0;
        for (int i = 0; i <= (n == 1 ? s.extra.length : 0); i++) {
            double sh = i == 0 ? 1.0 : s.extra[i - 1];
            Place pl = i == 0 ? place : Throws.nextPlace(u.field, u, s, place, i);
            if (pl == null) break;
            List<Unit> tg = Throws.targetsAt(u.field, u, s, pl);
            if (n > 1) {
                int m = n;
                for (double x : s.extra) m += (int) (n * x);
                List<Unit> ring = s.spread == Words.Spread.ROUND && !tg.isEmpty() ? Bodies.ring(tg.get(0), Dice.cands(k, u, s, u.opp)) : tg.subList(0, Math.min(1, tg.size()));
                for (int j = 0; j < ring.size(); j++) {
                    Unit e = ring.get(j);
                    int blows = m / ring.size() + (j < m % ring.size() ? 1 : 0);
                    double one = blows != 0 ? per.of(e, s.each) : 0.0;
                    v += Math.min(blows * one, Math.max(one, e.hp + 0.8 * strong(e)));
                }
                if (s.splash != 0 && !tg.isEmpty()) v += s.splash * sum(Throws.splashed(u.field, u, s, tg, 0), x -> per.of(x, s.each));
                continue;
            }
            for (Unit e : tg) v += per.of(e, sh * (e.stands() == UnitDef.Rank.BACK ? s.back : 1.0)) * s.passes;
            if (s.splash != 0 && !tg.isEmpty()) v += sum(Throws.splashed(u.field, u, s, tg, 0), x -> per.of(x, sh * s.splash) * 0.9);
        }
        if (s.spin != 0) v += 0.65 * sum(live, e -> per.of(e, s.spinX));
        if (s.otherSide) v *= 1.1;
        if (s.pairs) v *= 1.25;
        double late = standingLater(u);
        Unit at = place.isBody() ? place.body() : null;
        if (s.rings != 0 && at != null) v += s.rings / 20.0 * (u.critPow - 1.0) * Math.min(at.hp, 1.5 * damage(u, at, s)) * late;       // the next shots at it crit the more easily
        if (s.lasts != 0) v *= 1.0 + 0.8 * s.lasts * s.lastsX * late;
        if (s.shock != 0) v *= 1.0 + s.shock * late;
        if (s.perch && at != null) v += (at.hp < 1.5 * damage(u, at, s) ? 0.6 : 0.3) * 0.75 * damage(u, at, s) * (live.size() > 1 ? 1 : 0);
        if (s.swell != null && s.swell.by() == Words.Swells.HITS) v *= 1.0 + s.swell.x() * Math.min(s.swell.max(), 0.7 * Bodies.count(u.team));
        if (s.ground != null) {
            UnitDef.Rank r = at != null ? Bodies.row(at) : place.rank();
            List<Unit> on = where(live, e -> r == null || s.groundBoth || e.stands() == r);
            v += 0.8 * s.groundT * sum(on, e -> s.ground == Words.Ground.FIRE ? Math.min(e.hp, s.groundX * u.magic * u.out)
                    : (s.ground == Words.Ground.ICE ? s.groundX / 20.0 : 0.1) * turnWorth(e));
        }
        if (s.then != null) v += sum(live, e -> 0.7 * s.then.mult() * u.magic * u.out);
        if (s.leaves != null) v += leaves(u, s, live);
        if (s.stance == Words.Stance.ABLAZE) v += 1.5 * u.magic;
        return v * (s.later != 0 ? late : s.coil != 0 ? 0.95 : 1.0);
    }

    private double leaves(Unit u, Move s, List<Unit> live) {
        Move.Leaves w = s.leaves;
        switch (w.what()) {
            case BEAST -> {
                return 0.75 * w.x() * u.magic * u.out * w.turns() * standingLater(u);
            }
            case FRIEND -> {
                return 0.6 * w.x() * 25.0 * w.turns() * standingLater(u);
            }
            case WALL, SNARE -> {
                List<Unit> of = where(live, e -> !Turns.idle(e) && !e.intents.isEmpty() && e.intents.get(0).skill.kind == Skill.Kind.ATTACK
                        && Dice.reach(k, e, e.intents.get(0).skill) == Dice.Reach.MELEE);
                double[] blades = of.stream().mapToDouble(e -> -Worth.shown(k, e, u.team, true)).sorted().map(x -> -x).toArray();
                return Stats.sum(blades, Math.min(blades.length, w.n())) * 0.9 + (w.what() == Words.Leaves.WALL || blades.length == 0 ? 0.0 : w.x() * u.power * u.out);
            }
            case WATCH -> {
                Move shot = shots.computeIfAbsent(s, m -> m.with(d -> d.kind = Skill.Kind.ATTACK));
                return sum(live, e -> Worth.attack(k, u, e, shot, true) + 0.3 * turnWorth(e));
            }
            case BANNER -> {
                if (!Field.things(u.team, Thing.Kind.BANNER).isEmpty()) return 0.0;
                double[] xs = new double[w.turns()];
                for (int i = 0; i < xs.length; i++) xs[i] = lent(u, w.n() + 2 * i, 1);
                return Stats.sum(xs, xs.length);
            }
            default -> {
                return Field.things(u.team, Thing.Kind.DIE).isEmpty() ? 0.3 * sum(Dice.living(u.team), p -> 1.3 * strong(p)) : 0.0;     // a die for the band
            }
        }
    }

    /** What a die on the band's rolls is worth: half its sides and half a point in twenty of what each blow does. */
    private double lent(Unit u, double sides, int turns) {
        return (sides + 1) / 40.0 * turns * sum(Dice.living(u.team), p -> 1.4 * strong(p));
    }

    /** The best place for an attack and what it is worth there. */
    private At best(Unit u, Move of, List<Unit> foes) {
        Move s = u.field != null && (of.borrowed || of.strike && Grown.step(u, Own.SPARKS) != 0) ? Throws.asCast(u, of, u.field, true) : of;
        boolean wake = s.target != Skill.Target.ONE;
        List<Unit> pool = Dice.cands(k, u, s, foes);
        if (!wake) for (Unit e : pool) wake |= e.cower == 0;
        boolean wakes = wake;
        Map<Unit, Map<Double, Double>> memo = new IdentityHashMap<>();
        Per per = (e, share) -> {
            Map<Double, Double> of1 = memo.computeIfAbsent(e, x -> new java.util.HashMap<>());
            Double got = of1.get(share);
            if (got == null) of1.put(share, got = worthAt(u, e, s, share, wakes) + (s.rows.isEmpty() ? 0.0 : rowsWorth(u, e, s) * Math.min(1.0, 0.5 + 0.5 * share)));
            return got;
        };
        At best = null;
        if (s.target == Skill.Target.ALL) {
            for (List<Unit> g : Dice.areas(k, u, s, foes)) {
                if (g.isEmpty()) continue;
                double v = attack(u, s, Throws.placeOf(u.field, u, s, g, null), per);
                if (best == null || v > best.v || v == best.v && g.get(0).slot < best.first().slot) best = new At(v, g, null);
            }
        } else {
            for (Unit e : pool) {
                double v = attack(u, s, Place.body(e), per);
                if (best == null || v > best.v || v == best.v && e.slot < best.one.slot) best = new At(v, null, e);
            }
        }
        return best != null ? best : NOTHING;
    }

    // ---- a move on the band

    private static boolean doomed(Unit p, Worth.Incoming in) {
        return in.at().get(p) >= p.hp + p.shield;
    }

    /** The one it is worth most on, the earlier seat on a tie. */
    private static At most(List<Unit> of, Function<Unit, Double> worth) {
        At best = null;
        for (Unit p : of) {
            double v = worth.apply(p);
            if (best == null || v > best.v || v == best.v && p.slot < best.one.slot) best = new At(v, null, p);
        }
        return best != null ? best : NOTHING;
    }

    /** How much more a shield with traits is worth than a plain one of its size. */
    private static double traits(Move s) {
        return 1.0 + 1.2 * s.burst + 0.1 * (s.stead != 0 ? 1 : 0) + 0.35 * (s.brand != null ? 1 : 0) + 0.6 * s.soak + 0.35 * s.brave + 0.15 * s.leftover + 0.25 * s.wander + 2.0 * s.grow;
    }

    private static double on(Unit p, double a, Worth.Incoming in) {
        if (p.hp <= 0) return 0.0;
        double v = Math.min(a, p.top() - p.hp) * (doomed(p, in) ? 2.5 : p.hp < 0.5 * p.maxHp ? 1.2 : 0.5);
        return a >= 1.0 && Gear.dying(p) ? v + 0.6 * p.maxHp : v;              // (THINGS) his last turn: a mend, and it is not
    }

    /** What a mend is worth, and on whom. */
    private At heal(Unit u, Move s, List<Unit> party, List<Unit> foes, Worth.Incoming in) {
        double amt = u.magic * s.mult * Harm.mendMore(u);
        double late = standingLater(u);
        List<Unit> allies = Dice.living(party), live = Dice.living(foes);
        if (s.ground != null) {
            double now = sum(allies, p -> on(p, amt, in));
            At best = new At(0.0, allies, null);
            for (int side = 0; side < 2; side++) {
                for (UnitDef.Rank r : new UnitDef.Rank[]{UnitDef.Rank.FRONT, UnitDef.Rank.BACK}) {
                    List<Unit> g = where(side == 0 ? allies : live, x -> x.stands() == r);
                    double a = s.groundX * u.magic;
                    boolean ours = side == 0;
                    double v = now + sum(g, x -> ours ? on(x, a, in) + 0.8 * Math.min(a, 0.4 * in.at().get(x)) : Math.min(x.hp, a * u.out)) * (1.0 + 0.8 * (s.groundT - 1) * late);
                    if (!g.isEmpty() && v > best.v) best = new At(v, g, null);
                }
            }
            return best;
        }
        if (s.kind == Skill.Kind.REVIVE) {
            double v = sum(where(party, p -> p.hp <= 0), p -> 0.6 * p.maxHp) + sum(allies, p -> Math.min(amt, p.top() - p.hp) * 0.8);
            if (s.stance == Words.Stance.UNDYING) v += 0.3 * s.turns * sum(where(allies, p -> doomed(p, in)), p -> p.maxHp);
            if (s.leaves != null) v += leaves(u, s, List.of());
            if (s.sears != 0) v += 0.7 * s.sears * sum(allies, p -> Math.min(amt, p.top() - p.hp));
            return new At(v, null, null);
        }
        if (s.target == Skill.Target.ALLIES) {
            double v = sum(allies, p -> on(p, amt, in));
            if (s.even) {
                double hp = 0, most = 0;
                for (Unit p : allies) {
                    hp += p.hp;
                    most += p.maxHp;
                }
                double x = hp / most;
                for (Unit p : allies) {
                    double d = x * p.maxHp - p.hp;
                    v += d > 0 ? d * (doomed(p, in) ? 2.5 : p.hp < 0.5 * p.maxHp ? 1.2 : 0.5) : 0.5 * d;
                }
            }
            if (s.then != null) v += sum(live, e -> 0.7 * s.then.mult() * u.magic * u.out);
            return new At(v, null, null);
        }
        return most(s.undo ? party : allies, p -> {
            double a = s.pip != 0 ? s.pip * u.magic * 10.5 : amt;
            if (s.undo) {
                boolean fresh = Band.fresh(u, p);
                if (p.hp <= 0) return fresh && p.notes.fell ? 0.6 * p.maxHp : 0.0;
                return on(p, fresh ? Math.max(a, p.notes.last.lost()) : a, in) - 3.0;
            }
            double v = on(p, a, in);
            if (s.lasts != 0) v += 0.8 * s.lasts * late * s.lastsX * Math.max(on(p, a, in), 0.5 * a);
            if (s.splash != 0) {
                double[] near = where(allies, x -> x != p && Math.abs(x.slot - p.slot) == 1).stream().mapToDouble(x -> -on(x, a * s.splash, in)).sorted().map(x -> -x).toArray();
                v += Stats.sum(near, Math.min(near.length, s.splashN != 0 ? s.splashN : 1));
            }
            return v;
        });
    }

    /** What a move on the band is worth, and on whom. */
    private At support(Unit u, Move s, List<Unit> party, List<Unit> foes, Worth.Incoming in) {
        List<Unit> allies = Dice.living(party), live = Dice.living(foes);
        double due = sum(party, p -> in.at().get(p));
        switch (s.kind) {
            case HEAL, REVIVE -> {
                return heal(u, s, party, foes, in);
            }
            case SHIELD -> {
                double amt = u.magic * s.mult * Harm.shieldMore(u);
                if (s.hold != 0) return most(allies, p -> p.worn.containsKey(Mark.WAITS) ? 0.0 : 0.65 * in.at().get(p) * (doomed(p, in) ? 2.0 : 1.0));
                double x = traits(s);
                At t = most(allies, p -> p.shield == 0 ? Math.min(amt, in.at().get(p)) * (doomed(p, in) ? 2.0 : 1.0) * x : 0.0);
                double v = t.v;
                if (s.shareShield != 0 && s.shareTo == Move.Share.BAND) v += sum(where(allies, p -> p != t.one && p.shield == 0), p -> Math.min(amt * s.shareShield, in.at().get(p)));
                return new At(v, null, t.one);
            }
            case BULWARK -> {
                double amt = s.mult * u.maxHp * Harm.shieldMore(u);
                if (s.shareTo == Move.Share.POOL) {
                    boolean doom = !where(allies, p -> doomed(p, in)).isEmpty();
                    return new At(Field.things(party, Thing.Kind.POOL).isEmpty() ? Math.min(amt, due) * (doom ? 1.5 : 1.0) : 0.0, null, null);
                }
                double v = u.shield < 0.5 * amt ? Math.min(amt, in.at().get(u)) * (doomed(u, in) ? 2.0 : 1.0) * traits(s) : 0.0;
                return new At(v * (s.shutBy != null ? 1.4 : 1.0), null, null);
            }
            case TAUNT, SHUT -> {
                return new At(taunt(u, s, party, allies, live, in), null, null);
            }
            case PROVOKE -> {
                double v = 0.0;
                for (Unit e : live) {
                    if (e.big) v += 0.2 * turnWorth(e);
                    else if (!Turns.idle(e) && e.cower == 0 && Intent.omenOf(e) == null) v += turnWorth(e) - 0.35 * s.mult * strong(e);
                }
                return new At(u.hp > 0.35 * u.maxHp ? v : 0.0, null, null);
            }
            case RALLY -> {
                double v = s.leaves != null ? leaves(u, s, live) : u.worn.containsKey(Mark.LENT) || s.mult == 0 ? 0.0 : lent(u, s.mult, s.turns);
                for (Row r : s.rows) {                  // a cry: every other hero's free Strike
                    boolean cry = false;
                    for (Row.Deed d : r.deeds) cry |= d.verb == Words.Verb.STRIKE;
                    if (!cry) continue;
                    List<Double> xs = new ArrayList<>();
                    for (Row.Deed d : r.deeds) for (Unit p : allies) if (p != u) xs.add(0.6 * d.x(1.0) * 1.2 * Math.max(p.power, 0.6 * p.magic));
                    v += sum(xs, x -> x);
                }
                return new At(v, null, null);
            }
            case MARK -> {
                boolean marked = false;
                for (Unit e : live) marked |= e.quarry > 0;
                if (live.isEmpty() || marked) return new At(0.0, null, live.isEmpty() ? null : live.get(0));
                Unit t = most(live, e -> e.hp + e.shield).one;
                double blows = sum(allies, Weigh::strong), n = s.turns * (0.6 + 0.4 * (Grown.own(u, Own.MARK_COUNT) >= 2 ? 1 : 0));
                n *= Math.max(0.4, Math.min(1.0, t.hp / Math.max(1.0, 2.0 * blows)));       // it must live to be worth it
                return new At(switch (s.mark) {
                    case LOW -> 0.3 * n * blows;
                    case PACK -> 0.6 * n * 1.4 * u.power * (allies.size() - 1) * 0.6;
                    case TRAIL -> 0.7 * n * sum(allies, p -> p.flow);
                    case BOUNTY -> 1.1 * u.power * (t.big ? 3 : 1);
                }, null, t);
            }
            case WATCH, SNARE -> {
                return new At(Field.things(party, s.kind == Skill.Kind.WATCH ? Thing.Kind.WATCH : Thing.Kind.SNARE).isEmpty() ? leaves(u, s, live) : 0.0, null, null);
            }
            case COVER -> {
                return cover(u, s, allies, live, due, in);
            }
            default -> {
                return NOTHING;
            }
        }
    }

    private double taunt(Unit u, Move s, List<Unit> party, List<Unit> allies, List<Unit> live, Worth.Incoming in) {
        double mine = in.at().get(u), one = sum(party, p -> in.one().get(p));
        double others = sum(where(allies, p -> p != u), p -> in.one().get(p) * (doomed(p, in) ? 2.0 : 0.6));
        double v = 0.0;
        if (s.kind == Skill.Kind.TAUNT || s.taunts != 0) v = u.taunt == 0 ? others * 0.7 : 0.0;
        if (s.jeer) v += 0.3 * one;
        double p = s.shutBy == Move.Shuts.FACES ? 0.9 : 0.5 + 0.12 * (s.shutDice + Grown.own(u, Own.WALL_DICE) - 1);
        boolean wall = false;
        for (Thing th : u.things) wall |= th.kind == Thing.Kind.SHUT;
        if (s.shutBy != null && !wall) {
            if (s.shutBand) v += p * sum(allies, x -> in.at().get(x) * (doomed(x, in) ? 1.8 : 1.0));
            else if (s.stance == Words.Stance.BEHIND_ME || s.taunts != 0) v += p * one * (s.taunts != 0 ? 1.0 : 1.4);
            else v += 0.4 * mine;
        }
        v *= 1.0 + (s.taunts != 0 ? 0.45 * (s.turns - 1) : s.shutBeaten ? 0.5 : 0.0) * standingLater(u);
        if (s.stance == Words.Stance.ANSWER) v += p * sum(where(allies, x -> in.at().get(x) > 0), x -> 0.6 * Math.max(x.power, 0.6 * x.magic));
        for (Row r : s.ev) {                    // whoever fails at him: about four in ten of those who show a blow at one
            if (r.when != Words.When.SPARED) continue;
            List<Double> xs = new ArrayList<>();
            for (Unit e : live) if (turnWorth(e) > 0) for (Row.Deed d : r.deeds) xs.add(deed(u, d, d.who, e, s));
            v += 0.4 * sum(xs, x -> x);
        }
        return v + (s.stance == Words.Stance.AWAY || s.stance == Words.Stance.GIANT ? 0.4 * u.power : 0.0) + 3.0 * s.crash * u.maxHp / 2.0;
    }

    private At cover(Unit u, Move s, List<Unit> allies, List<Unit> live, double due, Worth.Incoming in) {
        for (Thing th : u.things) if (th.by == u && th.kind == Thing.Kind.STANCE) return NOTHING;
        boolean doom = !where(allies, p -> doomed(p, in)).isEmpty();
        double haven = s.haven || s.stance == Words.Stance.HAVEN ? 0.4 * due * (doom ? 1.5 : 1.0) : 0.0;
        if (s.stance == Words.Stance.SHARED) {          // what the light takes, and that no one body takes a whole blow
            double x = 0.25 + s.stanceX / (allies.size() + s.stanceX);
            return new At(x * due * (doom ? 1.8 : 1.0) + (1.0 - x) * haven, null, null);
        }
        if (s.stance == Words.Stance.VEIL) {            // the blows at one that strike at nothing this round
            ToDoubleFunction<Unit> at = p -> in.one().get(p) * (doomed(p, in) ? 2.0 : 1.0);
            List<Unit> front = where(allies, p -> p.stands() == UnitDef.Rank.FRONT), back = where(allies, p -> p.stands() == UnitDef.Rank.BACK);
            List<Unit> g = sum(back, at) > sum(front, at) ? back : front;
            if (g.size() == allies.size() || g.isEmpty()) return NOTHING;
            return new At(0.6 * sum(g, at) + 0.5 * haven, g, null);     // (next round all go at the others)
        }
        double v = haven;
        for (Row r : s.rows) for (Row.Deed d : r.deeds) if (d.verb == Words.Verb.COWER) v += sum(live, e -> deed(u, d, null, e, s));
        return new At(v, null, null);
    }

    /** What a Daybreak is worth: for each undead the turns it would cower, for a living one a dazzle; and its rows. */
    private double dawn(Unit u, List<Unit> party, List<Unit> foes) {
        double v = 0.0;
        for (Unit e : Dice.living(foes)) {
            double[] c = odds(u, e, data.daybreak());
            v += (c[0] + c[1]) * (e.undead && e.cower == 0 ? Param.param(k, u, "DAYBREAK") * 0.65 * Worth.shown(k, e, party, false) : 0.1 * u.magic);
        }
        for (Row r : u.grown.rows(Words.When.POWER)) {
            List<Double> xs = new ArrayList<>();
            for (Row.Deed d : r.deeds) if (d.verb == Words.Verb.MEND) xs.add(mendWorth(u, d.x * u.magic) * 2.0);
            v += sum(xs, x -> x);
        }
        return v;
    }

    // ---- its action

    private At weigh(Unit u, Move s, List<Unit> party, List<Unit> foes, Worth.Incoming in) {
        return s.kind == Skill.Kind.ATTACK ? best(u, s, foes) : support(u, s, party, foes, in);
    }

    private static Order order(Move s, At at) {
        if (s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ALL) return Order.skill(s, s.area == Skill.Area.RANK ? at.first() : null);
        return Order.skill(s, at.first());
    }

    /**
     * The action worth the most: every move at its best place, the Signature when it is full, the class power, a Guard. A spell it
     * cannot pay for counts if it may be paid in health and is worth twice that. Before it, the answer to a shown Omen.
     */
    public Option choose(Fight f, Unit u) {
        List<Unit> party = f.party, foes = f.foes, live = Dice.living(foes);
        Worth.Incoming in = Worth.incoming(k, party, foes, u);
        double mine = in.at().get(u);
        List<Option> opts = new ArrayList<>();
        double bestLocked = 0.0, lockedCost = 0.0;
        int strikeAt = -1;
        List<Move> kit = new ArrayList<>();
        for (Skill s : u.kit) kit.add((Move) s);
        if (u.sig != null && u.sigc >= 100) kit.add((Move) u.sig);
        if (u.numb > 0) {
            kit = kit.subList(0, 1);
        } else if (u.classPower == UnitDef.Power.DAYBREAK && u.uses > 0 && Grown.own(u, Own.DAWN_QUICK) == 0) {
            boolean und = false, big = false;
            for (Unit e : live) {
                und |= e.undead && e.cower == 0;
                big |= e.big;
            }
            if (und && (!u.dawned || big)) opts.add(new Option(dawn(u, party, foes), Order.power(), live.get(0)));
        }
        for (Move s : kit) {
            if (!free(u, s)) continue;
            At at = weigh(u, s, party, foes, in);
            double c = Dice.costOf(k, u, s);
            int hp = Band.bloodPrice(u, c);
            if (c <= u.mana || hp >= 0 && at.v > 2.0 * hp && mine < u.hp - hp) {
                if (s.strike) strikeAt = opts.size();
                if (at.v > 0 || s.kind == Skill.Kind.ATTACK) opts.add(new Option(at.v - (hp > 0 ? 2.0 * hp : 0.0), order(s, at), at.first()));
            } else if (at.v > bestLocked) {
                bestLocked = at.v;
                lockedCost = c;
            }
        }
        double shortBy = lockedCost - u.mana - u.flow;
        if (mine > 0 || opts.isEmpty()) {
            boolean doomed = mine >= u.hp + u.shield;
            opts.add(new Option((mine - in.guarding()) * (doomed && in.guarding() < u.hp + u.shield ? 2.5 : 0.5) + gain(k.GUARD_FLOW * u.flow, bestLocked, shortBy), Order.guard(), null));
        }
        if (strikeAt >= 0) {
            Option o = opts.get(strikeAt);
            opts.set(strikeAt, new Option(o.v + gain(k.STRIKE_FLOW * u.flow * Param.ustat(u, "flow", 1.0) * k.STRIKE_FLOW_BY.get(u.name, 1.0), bestLocked, shortBy), o.order, o.first));
        }
        Option best = opts.get(0);
        for (Option o : opts) if (o.v > best.v) best = o;           // the earlier on a tie
        if (k.omens() && !guards(best) && !saves(best, u, in)) {
            Option answer = omen(u, foes);
            if (answer != null) return answer;
        }
        return best;
    }

    private static double gain(double g, double bestLocked, double shortBy) {
        return shortBy > 0 && g > 0 ? 0.5 * bestLocked * Math.min(1.0, g / shortBy) : 0.0;
    }

    private static boolean guards(Option o) {
        if (o.order.kind != Order.Kind.SKILL) return false;
        Skill.Kind kind = o.order.skill.kind;
        return kind == Skill.Kind.SHUT || kind == Skill.Kind.COVER || kind == Skill.Kind.TAUNT;
    }

    /** Is this option the saving of a member, which an answer to an Omen never outranks? */
    private static boolean saves(Option o, Unit u, Worth.Incoming in) {
        if (o.order.kind != Order.Kind.SKILL) return false;
        return switch (o.order.skill.kind) {
            case HEAL, REVIVE -> true;
            case SHIELD -> o.first != null && doomed(o.first, in);
            case BULWARK -> doomed(u, in);
            default -> false;
        };
    }

    /** May its Strike be a turn's action now? */
    public boolean free(Unit u) {
        return free(u, (Move) u.kit.get(0));
    }

    /** May this move be a turn's action now? Not one that is a quick action only, no second blow wound up while the last one still waits to fall, (THINGS) nor a shot before it is loaded again. */
    private static boolean free(Unit u, Move s) {
        if (s.quick >= 99 || s.strike && u.notes.empty) return false;
        if (s.coil != 0) for (Thing th : u.things) if (th.kind == Thing.Kind.COIL) return false;
        return true;
    }

    /** The answer to a shown Omen: a Stagger that breaks it, or a blow when the pips left can be taken before it lands. Null for none. */
    private Option omen(Unit u, List<Unit> foes) {
        if (u.numb > 0) return null;
        Skill strike = data.strike();
        for (Unit e : foes) {
            Intent it = e.hp > 0 ? Intent.omenOf(e) : null;
            if (it == null) continue;
            for (Skill s : u.kit) {
                if (free(u, (Move) s) && s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE && s.kw == Skill.Keyword.STAGGER && Param.sparam(u, s, "cost") <= u.mana
                        && Dice.cands(k, u, s, foes).contains(e) && e.steady == 0 && !e.stag && odds(u, e, s)[4] >= 0.25) return new Option(0.0, Order.skill(s, e), e);
            }
            if (it.brace <= 0) continue;
            double pips = 0.0;
            for (Unit p : u.team) {
                if (p.hp <= 0 || p.numb != 0) continue;
                boolean still = p == u || (u.order > e.order ? e.order < p.order && p.order < u.order : p.order < u.order || p.order > e.order);
                if (!still || !Dice.cands(k, p, strike, foes).contains(e)) continue;
                double[] c = odds(p, e, strike);
                pips += c[1] + 2.0 * c[0];
            }
            if (pips < it.pips) continue;
            Skill best = null;
            double most = 0.0;
            for (Skill s : u.kit) {
                if (!free(u, (Move) s) || s.kind != Skill.Kind.ATTACK || s.target != Skill.Target.ONE || Param.sparam(u, s, "cost") > u.mana || !Dice.cands(k, u, s, foes).contains(e)) continue;
                double v = Worth.attack(k, u, e, s, true);
                if (best == null || v > most) {
                    best = s;
                    most = v;
                }
            }
            if (best != null) return new Option(most, Order.skill(best, e), e);
        }
        return null;
    }

    /** Declares he his Onrush? Once a fight, on a blow that is likely to kill or a skill he pays for; at a big one, or with Hot Blood, as often as he has it. */
    public boolean onrush(Fight f, Unit u) {
        List<Unit> live = Dice.living(f.foes);
        boolean big = false;
        for (Unit e : live) big |= e.big;
        if (live.isEmpty() || u.surged && !big && Grown.own(u, Own.HOT_BLOOD) == 0) return false;
        Option o = choose(f, u);
        if (o.order.kind != Order.Kind.SKILL || o.order.skill.kind != Skill.Kind.ATTACK) return false;
        return Param.sparam(u, o.order.skill, "cost") > 0 || o.order.skill == u.sig || Worth.blow(k, u, o.first, o.order.skill).kill() >= 0.5;
    }

    // ---- something quick before it

    /**
     * (THINGS) The bottle it opens that is no potion, or null (the model's reaches_for). In the belt's order, the first it finds worth it: whoever has fallen
     * stands up while the fight is not nearly won; its mana when it can pay for nothing; a rank that would burn for twice what it does itself, or whose shown
     * blows a Stagger would weaken by as much as it does itself; fog when what is shown at their back rank would take a third of somebody there.
     */
    public Player.Pour reachesFor(Fight f, Unit u) {
        List<Unit> party = f.party, live = Dice.living(f.foes);
        double left = sum(live, e -> e.hp + e.shield), own = Gear.best(u);
        for (String name : new java.util.LinkedHashSet<>(f.supplies.belt)) {
            Treasure.Item x = data.treasure().item(name);
            Row.Deed d = x.deeds.get(0);
            Unit at = null;
            boolean go;
            switch (d.verb) {
                case ROUSE -> {
                    if (left > 3.0 * own) for (Unit p : party) {
                        if (p.hp > 0 || p.at == UnitDef.Rank.AWAY) continue;
                        if (at == null || (p.hero != at.hero ? p.hero : p.maxHp > at.maxHp)) at = p;
                    }
                    go = at != null;
                }
                case FILL -> {
                    double least = Double.MAX_VALUE;
                    for (Skill s : u.kit) if (Dice.costOf(k, u, s) > 0) least = Math.min(least, Dice.costOf(k, u, s));
                    go = least < Double.MAX_VALUE && u.mana < least && left > 4.0 * own;
                }
                case FOG -> {
                    Map<Unit, Double> one = Worth.incoming(k, party, f.foes, u).one();
                    boolean hurt = false, front = false;
                    for (Unit p : party) hurt |= !Dice.inFront(p) && p.hp > 0 && one.get(p) >= p.maxHp / 3.0;
                    for (Unit e : live) front |= Dice.inFront(e);
                    go = hurt && front;
                }
                default -> {
                    boolean burns = d.verb == Words.Verb.IGNITE;
                    double most = -1.0;
                    for (UnitDef.Rank r : new UnitDef.Rank[]{UnitDef.Rank.FRONT, UnitDef.Rank.BACK}) {
                        List<Unit> on = where(Bodies.above(u), e -> e.stands() == r);
                        double w = burns ? sum(on, e -> Math.max(0.0, Math.min(e.hp, d.turns * d.x * own) - e.burnT * e.burnD))
                                : sum(where(on, e -> e.steady == 0 && !e.stag), e -> Worth.stagger(k, e, party));
                        if (w <= most) continue;
                        most = w;
                        at = on.isEmpty() ? null : on.get(0);
                    }
                    go = at != null && most >= (burns ? 2.0 : 1.0) * own;
                }
            }
            if (go) return new Player.Pour(x, Rounds.aimed(x) ? at : null);
        }
        return null;
    }

    /** A stolen move; Daybreak, when it is quick; a potion thrown; a move with a quick use left, if it is worth its mana. Null for none. */
    public Order quick(Fight f, Unit u) {
        if (u.numb > 0) return null;
        List<Unit> party = f.party, foes = f.foes;
        Worth.Incoming in = Worth.incoming(k, party, foes, u);
        if (u.notes.loot != null) {
            At at = weigh(u, u.notes.loot, party, foes, in);
            if (at.v > 0) return order(u.notes.loot, at);
        }
        if (Grown.own(u, Own.DAWN_QUICK) != 0 && u.classPower == UnitDef.Power.DAYBREAK && u.uses > 0 && dawn(u, party, foes) > 0.4 * u.magic) return Order.power();
        Unit t = thrownAt(f, u);
        if (t != null) return Order.skill(Band.potion(u, u.field), t);
        for (Skill x : u.kit) {
            Move s = (Move) x;
            double c = Dice.costOf(k, u, s);
            if (!Band.mayQuick(u, s) || c > u.mana) continue;
            At at = support(u, s, party, foes, in);
            if (at.v >= manaWorth(u, c, foes) * c) return order(s, at);
        }
        return null;
    }

    /** At whom she throws a potion: an ally under four tenths of its health; from step 2 an enemy it would fell. */
    private Unit thrownAt(Fight f, Unit u) {
        if (!Band.mayThrow(u, u.field)) return null;
        List<Unit> low = where(f.party, p -> p.hp > 0 && p.hp < k.QUICK_BELOW * p.maxHp && p != u);
        if (!low.isEmpty()) return Bodies.mostHurt(low);
        if (Grown.step(u, Own.THROW_POTION) < 2) return null;
        Move s = Band.potion(u, u.field);
        Unit best = null;
        for (Unit e : Dice.living(Dice.cands(k, u, s, f.foes))) {
            if (Worth.blow(k, u, e, s).kill() < 0.5) continue;
            if (best == null || e.power + e.magic > best.power + best.magic || e.power + e.magic == best.power + best.magic && e.slot < best.slot) best = e;
        }
        return best;
    }

    /** The least a quick use is worth to it for each point of mana. */
    private static final double QUICK_WORTH = 0.8;

    /** What a point of mana is worth to it just now. */
    private double manaWorth(Unit u, double c, List<Unit> foes) {
        Move dear = null;
        double most = 0.0;
        for (Skill x : u.kit) {
            if (x.kind != Skill.Kind.ATTACK || x.cost <= 0 || x.cost > u.mana) continue;
            double v = best(u, (Move) x, foes).v;
            if (dear == null || v > most) {
                dear = (Move) x;
                most = v;
            }
        }
        if (dear == null || u.mana - c >= dear.cost) return QUICK_WORTH;
        return Math.max(QUICK_WORTH, (most - best(u, (Move) u.kit.get(0), foes).v) / dear.cost);
    }

    /** The die of its own roll it turns over, or -1. */
    public int flip(Roll r) {
        return r.holds() ? Band.wiseDawn(k, r) : Attack.wiseFlip(k, r);
    }

    /** What a blow of anyone's is worth on an enemy while growth is played (the model's attack_value). */
    public static double attackValue(Rules k, Unit u, Unit e, Skill s, boolean wake) {
        return Worth.attack(k, u, e, s, wake);
    }

    // ---- between the fights

    /** The card it takes of those offered: one draw, by their weights. */
    public int card(Run run, Picks.Offer o) {
        return card(run.growth(), o, run.rng);
    }

    int card(Picks picks, Picks.Offer o, Rng rng) {
        double[] w = new double[o.cards().size()];
        Map<String, Integer> got = picks.cards(o.seat());
        for (int i = 0; i < w.length; i++) {
            Growth.Card c = data.growth().card(o.cards().get(i));
            w[i] = (c.knot() ? k.PICK_KNOT : 1) * (got.containsKey(c.id) ? k.PICK_HELD : 1) * c.weight;
        }
        return rng.pick(w, w.length);
    }

    /** The form it takes: one draw for the spell, one for its form. */
    public Player.Form form(Run run, Picks.Evolving e) {
        List<String> spells = e.spells();
        String spell = spells.get(run.rng.pick(spells.size()));
        List<String> forms = e.forms().get(spell);
        double[] w = new double[forms.size()];
        for (int i = 0; i < w.length; i++) w[i] = data.growth().form(forms.get(i)).weight;
        return new Player.Form(spell, forms.get(run.rng.pick(w, w.length)));
    }
}
