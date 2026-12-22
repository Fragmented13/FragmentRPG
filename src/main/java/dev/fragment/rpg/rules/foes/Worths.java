package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Worth;

import java.util.List;
import java.util.function.ToDoubleFunction;

/** What the tricks are worth to the model's simulated player, in points of damage. It changes nothing. */
final class Worths {
    private Worths() { }

    static double strength(Unit u) {
        return Math.max(u.power, u.magic);
    }

    /** What hitting this body does beside its damage. c: the odds of the roll. */
    static double more(Rules k, Unit u, Unit f, Skill s, double[] c) {
        double hit = c[0] + c[1], lands = hit + c[2], kill = f.hp + f.shield <= Dice.damage(k, u, f, s) ? hit : 0.0, v = 0.0;
        Skill.Element e = Dice.element(k, u, s);
        if (e == Skill.Element.FIRE || e == Skill.Element.STORM) {
            for (Unit x : f.team) if (x.trk == Trick.SPORES && x.tk.left > 0 && x.hp > 0) v += lands * 1.2 * x.tk.left * flowsIn(u.team, "front".equals(x.tk.what));
        }
        if (f.trk == null) return v;
        State t = f.tk;
        switch (f.trk) {
            case THREAD -> {
                if (t.who != null) v += (e == Skill.Element.FIRE ? lands : hit) * 0.3 * strength(t.who);
            }
            case AMONG -> {
                if (f.at == UnitDef.Rank.AMONG) v += hit * 0.3 * sum(u.team, p -> Dice.inFront(p) ? Double.NaN : strength(p));
            }
            case LOOT -> {
                int most = 0;
                for (Unit p : u.team) if (p.hp > 0) most = Math.max(most, p.maxHp);
                if (t.what != null) v += kill * 0.5 * most;
            }
            case DISH -> {
                Unit m = first(f.team, Trick.FEAST);
                if (m != null) v += kill * (m.tk.kind.num("dish") * m.maxHp + 0.3 * m.tk.kind.num("share") * sum(u.team, p -> p.maxHp));
            }
            case HATCHES -> v += kill * 0.8 * strength(f);
            case DOOR -> {
                if (t.left <= 0) break;
                boolean heavy = s.blunt || e == Skill.Element.EARTH, behind = false;
                for (Unit x : f.team) behind |= x.hp > 0 && Reach.back(x);
                v += hit * (heavy ? 0.35 : 0.2) * strength(u) * (behind ? 1.0 : 0.4);
            }
            case IRON -> {
                if (e == Skill.Element.ICE && t.n >= 2) v += hit * Worth.shown(k, f, u.team, true);
            }
            case SPORES -> {
                Unit h = first(f.team, Trick.FED);
                if (h != null) v += kill * (h.tk.kind.num("times") - t.fed) * h.tk.kind.num("feed") * h.maxHp;
            }
            case FED -> {
                if (s.kw != Skill.Keyword.BURN) break;
                int roots = 0;
                for (Unit x : f.team) if (x.hp > 0 && x.trk == Trick.SPORES && x.tk.fed < t.kind.num("times")) roots++;
                v += lands * 0.5 * t.kind.num("feed") * f.maxHp * roots;
            }
            case STONE -> {
                boolean others = false;
                for (Unit x : f.team) others |= x.hp > 0 && x != f;
                if (t.on) v += hit * 0.8 * strength(u);
                else if (f.hp < 0.35 * f.maxHp && others) v -= lands * 0.6 * strength(u);       // it knows to hold back
            }
            default -> { }
        }
        return v;
    }

    private static Unit first(List<Unit> team, Trick trick) {
        for (Unit x : team) if (x.trk == trick && x.hp > 0) return x;
        return null;
    }

    /** The mana that would flow to who stands in this rank. */
    private static double flowsIn(List<Unit> team, boolean front) {
        return sum(team, p -> Dice.inFront(p) != front ? Double.NaN : !Double.isNaN(p.flowWas) && p.flowWas != 0 ? p.flowWas : p.flow);
    }

    /** Over those who stand; NaN: not counted. */
    private static double sum(List<Unit> team, ToDoubleFunction<Unit> of) {
        double[] xs = new double[team.size()];
        int n = 0;
        for (Unit p : team) {
            double x = p.hp > 0 ? of.applyAsDouble(p) : Double.NaN;
            if (!Double.isNaN(x)) xs[n++] = x;
        }
        return Stats.sum(xs, n);
    }

    /**
     * What a guard of me's is worth beside the blows it halves, taken off what it would still take (left): a charge that crashes into it, fire
     * that goes out. in: what each member can expect from the moves shown.
     */
    static double guarding(Unit me, List<Unit> foes, ToDoubleFunction<Unit> in, double left) {
        for (Unit e : foes) {
            if (e.hp <= 0 || e.trk != Trick.LINE || e.intents.isEmpty() || !e.intents.get(0).skill.name.equals("Stampede") || e.intents.get(0).target != me
                    || Intent.omenOf(e) == null) continue;
            double behind = 0.0;
            for (Unit p : Dice.behind(me)) behind += in.applyAsDouble(p);
            left -= behind * 0.5 + 0.8 * strength(e);
        }
        if (me.lit && me.burnT > 0) left -= me.burnT * me.burnD * 1.5;
        return left;
    }
}
