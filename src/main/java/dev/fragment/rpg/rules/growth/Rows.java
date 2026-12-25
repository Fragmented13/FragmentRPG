package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.List;

/** The rows of cards and forms: is it a row's moment, does what it asks hold, and then what it does (the model's section 8). */
final class Rows {
    private Rows() { }

    /** Does the die as it lies show one of the row's faces? */
    static boolean faces(Row r, int kept, Cast c, Unit u) {
        if (r.faces == null) return r.lo <= kept && kept <= r.hi;
        return switch (r.faces) {
            case EVEN -> kept % 2 == 0;
            case ODD -> kept % 2 != 0;
            case PAIR -> c != null && c.pairs.contains(kept);
            case GOLD -> Faces.gold(u, kept);
        };
    }

    /** Is this the row's moment on a blow: the die on its faces, and the reading it asks for? */
    static boolean happens(Row r, Blow b) {
        if (!faces(r, b.kept, b.cast, b.u)) return false;
        return switch (r.when) {
            case ANY -> true;
            case LANDS -> b.deg >= Dice.GRAZE;
            case HIT -> b.deg >= Dice.HIT;
            case CRIT -> b.deg == Dice.CRIT;
            case GRAZE -> b.deg == Dice.GRAZE;
            case MISS -> b.deg == Dice.MISS;
            case KILL -> b.kill;
            default -> false;
        };
    }

    /** The conditions that can be read before a roll as after it: about the hero, the body, and who else stands. */
    static boolean now(Rules k, Row.Cond c, Unit u, Unit t) {
        if (t != null) {
            if (c.big != null && t.big != c.big || c.told && Intent.omenOf(t) == null) return false;
            if (c.aims && !Dice.aimsBack(k, t)) return false;
            if (c.worn != null && !t.worn.containsKey(c.worn) || c.loneRank != null && Bodies.loneInRank(t) != c.loneRank) return false;
        } else if (c.asksBody()) {
            return false;
        }
        if (c.alone != null && (Bodies.count(u.opp) <= 1) != c.alone) return false;
        if (c.noBack != null) {
            boolean back = false;
            for (Unit e : u.opp) back |= e.hp > 0 && e.stands() == UnitDef.Rank.BACK;
            if (!back != c.noBack) return false;
        }
        return !(c.under != null && u.hp >= c.under * u.maxHp || c.guards && !u.guard || c.taunts && u.taunt <= 0);
    }

    /**
     * What must hold for a row beside its moment. "nth" counts every time the rest holds; "times" and "once" are read last,
     * and spent by a row that fires (rows with the same word under "same" spend one between them).
     */
    static boolean holds(Row r, Unit u, Blow b, Field f) {
        Row.Cond c = r.cond;
        if (!c.any) return true;
        Unit t = b.tgt;
        if (!now(f.k, c, u, t)) return false;
        if (c.anyStatus && b.before == 0 || (c.status & ~b.before) != 0) return false;
        if (c.full && !b.full || c.rider && !b.rider || c.missed && b.deg != Dice.MISS) return false;
        if (c.closed && (b.shut == null || b.shut == Faces.SCAR) || c.scar && b.shut != Faces.SCAR || c.shieldTook && b.took <= 0) return false;
        if (c.goaded && !(t != null && t.worn.containsKey(Mark.GOADED) && t.goadBy == u)) return false;
        if (c.felled && b.by != u) return false;
        if (c.hitBefore && (b.cast == null || !b.cast.struck.contains(t))) return false;
        if (c.mine && (t == null || t.burnBy != u.slot && t.notes.litBy != u)) return false;
        if (c.nth != null && !u.notes.nth.merge(r.key, 1, Integer::sum).equals(c.nth)) return false;
        if (c.times != null) {
            if (u.notes.times.getOrDefault(r.key, 0) >= c.times) return false;
            u.notes.times.merge(r.key, 1, Integer::sum);
        }
        if (c.once == Words.Once.CAST) return b.cast != null && b.cast.fired.add(r.onceKey());
        if (c.once != null) {
            int mark = switch (c.once) {
                case ROUND -> f.round;
                case TURN -> f.turn;
                default -> 1;
            };
            Integer was = u.painted.put(r.onceKey(), mark);
            return was == null || was != mark;
        }
        return true;
    }

    /** Which rows of a move are read: those that make a hit a crit, before the damage; every other; those of a kill. */
    enum Phase { PRE, POST, KILL }

    /**
     * The rows of a hero's move read on one body. A row that says splash is a splash's alone; every other is read on a splash
     * only if the splash reacts as a blow. A row fires once a body and roll. Is a hit a crit?
     */
    static boolean read(Unit u, Blow b, Phase phase, Field f) {
        boolean crit = false;
        Move m = b.move();
        for (Row r : m.rows) {
            if (r.when == Words.When.CAST || r.when == Words.When.WHOLE || (r.when == Words.When.KILL) != (phase == Phase.KILL) || b.fired.contains(r.key)) continue;
            if (b.main ? r.cond.splash : !r.cond.splash && !m.splashReacts) continue;
            if ((r.deeds.get(0).verb == Words.Verb.CRIT) != (phase == Phase.PRE) || !happens(r, b) || !holds(r, u, b, f)) continue;
            b.fired.add(r.key);
            if (phase == Phase.PRE) {
                crit = true;
                f.count("fired:" + r.src);
                if (f.k.things() && f.data.treasure().item(r.src) != null) f.tell(Grew.What.THING, u, r.src).on(b.tgt).word("crit").say("a crit");
            } else {
                act(u, r, b, f);
            }
        }
        return crit;
    }

    /** A moment of the fight (not of a roll of u's): the hero's rows of it, its cards' in the order taken, then its forms'. */
    static void event(Unit u, Words.When when, Blow b, Field f) {
        event(u, when, b, f, false);
    }

    /** ... tookOnly: only those that ask for a shield's soaking. */
    static void event(Unit u, Words.When when, Blow b, Field f, boolean tookOnly) {
        if (!u.hero || u.grown == null) return;
        List<Row> rows = u.grown.rows(when);
        for (Row r : rows) {
            if ((!tookOnly || r.cond.shieldTook) && faces(r, b.kept, b.cast, u) && holds(r, u, b, f)) act(u, r, b, f);
        }
    }

    /** What a row does, verb by verb. */
    static void act(Unit u, Row r, Blow b, Field f) {
        f.count("fired:" + r.src);
        for (Row.Deed d : r.deeds) run(u, d, b, f, r.src);
    }

    /**
     * One verb on each body its "who" names. "big": what it does to a mini-boss or a boss in its place; "alone": what it does
     * where it could not be done (nowhere to be thrown, too lately moved).
     */
    private static void run(Unit u, Row.Deed d, Blow b, Field f, String src) {
        for (Unit t : Verbs.whom(u, d, b, f)) {
            List<Row.Deed> instead;
            if (d.big != null && t != null && t.big) instead = d.big;
            else if (!Verbs.run(u, t, d, b, f, src)) instead = d.alone;
            else continue;
            for (Row.Deed x : instead) Verbs.run(u, t, x, b, f, src);
        }
    }
}
