package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.React;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricks;

import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/**
 * What a shown move and a blow are worth in points of damage that count, as the reference model's player counts them (its
 * incoming, shown, blow, attack_value). The rules need it where a card names "the one worth most" or "the most threatened",
 * and for the answer a {@link Choice} calls wise.
 */
public final class Worth {
    private Worth() { }

    /** What each member can expect from the moves the enemies have shown: in all, from moves aimed at it alone; and what one of them would take guarding. */
    public record Incoming(Map<Unit, Double> at, Map<Unit, Double> one, double guarding) { }

    public static Incoming incoming(Rules k, List<Unit> party, List<Unit> foes, Unit me) {
        Map<Unit, Double> in = new IdentityHashMap<>(), one = new IdentityHashMap<>();
        for (Unit p : party) {
            in.put(p, 0.0);
            one.put(p, 0.0);
        }
        double grd = 0.0;
        for (Unit e : foes) {
            if (e.hp <= 0 || e.cower > 0) continue;
            for (Intent it : Intent.live(e)) {
                Skill s = it.skill;
                if (s.kind != Skill.Kind.ATTACK) continue;
                if (s.target == Skill.Target.ALL) {
                    for (Unit p : Dice.areas(k, e, s, party).get(0)) {
                        in.merge(p, Dice.expect(k, e, p, s, false), Double::sum);
                        if (p == me) grd += Dice.expect(k, e, p, s, true);
                    }
                } else if (it.target != null && it.target.hp > 0) {
                    double x = Dice.expect(k, e, it.target, s, false);
                    in.merge(it.target, x, Double::sum);
                    one.merge(it.target, x, Double::sum);
                    if (it.target == me) grd += Dice.expect(k, e, it.target, s, true);
                    if (s.area == Skill.Area.LINE) for (Unit p : Dice.behind(it.target)) {      // (FOES) a charge: the one behind too
                        in.merge(p, Dice.expect(k, e, p, s, false), Double::sum);
                        if (p == me) grd += Dice.expect(k, e, p, s, true);
                    }
                }
            }
        }
        if (k.FOES != 0 && me != null) grd = Tricks.guarding(me, foes, in::get, grd);        // (FOES) a charge that crashes into it, a fire that goes out
        return new Incoming(in, one, grd);
    }

    /** The damage an enemy's shown moves are expected to do (first: of its next attack alone). */
    public static double shown(Rules k, Unit e, List<Unit> party, boolean first) {
        double tot = 0.0;
        for (Intent it : Intent.live(e)) {
            Skill s = it.skill;
            if (s.kind != Skill.Kind.ATTACK) continue;
            if (s.target == Skill.Target.ALL) {
                List<Unit> g = Dice.areas(k, e, s, party).get(0);
                double[] xs = new double[g.size()];
                for (int i = 0; i < xs.length; i++) xs[i] = Dice.expect(k, e, g.get(i), s, false);
                tot += Stats.sum(xs, xs.length);
            } else if (it.target != null && it.target.hp > 0) {
                tot += Dice.expect(k, e, it.target, s, false);
                if (s.area == Skill.Area.LINE) for (Unit p : Dice.behind(it.target)) tot += Dice.expect(k, e, p, s, false);      // (FOES)
            }
            if (first) break;
        }
        return tot;
    }

    /** What a Stagger takes from an enemy: the damage its next shown attack loses by the weaker roll. */
    static double stagger(Rules k, Unit f, List<Unit> party) {
        double now = shown(k, f, party, true);
        if (now <= 0.0) return 0.4 * Math.max(f.power, f.magic);       // it shows no attack: the Stagger waits for its next roll
        f.stag = true;
        double then = shown(k, f, party, true);
        f.stag = false;
        return now - then;
    }

    /** A blow in damage that counts, the chance that it kills, is it a spell, the odds of its roll. */
    record Hit(double v, double kill, boolean spell, double[] c) { }

    static Hit blow(Rules k, Unit u, Unit f, Skill s) {
        double[] c = Dice.odds(k, u, f, s, false);
        boolean spell = Dice.reach(k, u, s) == Dice.Reach.SPELL;
        double pc = c[0], ph = c[1], pg = c[2];
        double full = Dice.damage(k, u, f, s), left = f.hp + f.shield;
        boolean low = f.stands && s.element != Skill.Element.FIRE && s.element != Skill.Element.LIGHT;     // a low die leaves a Zombie standing
        double v = 0.0, kill = 0.0;
        double d = full * Dice.critMean(k, u, c);
        v += pc * Math.min(d, left);
        if (d >= left) kill += pc;
        d = full;
        v += ph * Math.min(d, left);
        if (d >= left) kill += low ? c[5] : ph;
        d = full * k.GRAZE_DMG;
        v += pg * Math.min(d, left);
        if (d >= left) kill += low ? c[6] : pg;
        if (u.reaction == UnitDef.Reaction.AFTERGLOW && spell && Param.sparam(u, s, "cost") > 0 && k.ECHO > 0) {
            v *= 1.0 + Param.param(k, u, "ECHO") * (21 - Param.param(k, u, "AFTERGLOW")) / 20.0;       // about what its echo adds, on a die that shows enough
        }
        return new Hit(v, kill, spell, c);
    }

    /** A move's status counts for so many turns: its own, of an endless one four. */
    private static double turns(Unit u, Skill s) {
        return Math.min(Harm.BURN_LEFT, Param.sparam(u, s, "turns"));
    }

    /** What a blow of u's on f is worth. wake: count what it costs to free a creature that cowers (not when nothing else is in reach). */
    static double attack(Rules k, Unit u, Unit f, Skill s, boolean wake) {
        Hit b = blow(k, u, f, s);
        double[] c = b.c;
        double pc = c[0], ph = c[1], pm = c[3], pr = c[4], strong = Math.max(f.power, f.magic);
        double v = b.v;
        v += b.kill * 0.8 * strong;
        if (k.REACT != 0) v += reacts(k, u, f, s, pc, ph);
        int w = Dice.weakTo(k, u, f, s);
        if (w > 0 && Param.sparam(u, s, "cost") > 0) v += (1.0 - pm) * k.WEAK_MANA * Param.sparam(u, s, "cost") * 0.5;    // the mana a weakness gives back
        if (f.cower > 0 && wake) v -= (1.0 - pm - b.kill) * f.cower * 0.7 * strong;       // a blow frees it, unless it kills it
        if (s.kw != null) {
            double ch = w < 0 && k.RESIST_RIDER != 0 ? 0.0 : w > 0 || Param.sparam(u, s, "chance") >= 1.0 ? 1.0 - pm : b.spell ? pc + ph : pr;
            if (k.REACT != 0) v += lays(k, u, f, s, ch);
            if (s.kw == Skill.Keyword.STAGGER && f.steady == 0 && !f.stag) {
                v += ch * stagger(k, f, u.team);
            } else if (s.kw == Skill.Keyword.BURN && f.burnT == 0) {
                v += ch * Math.min(f.hp, k.BURN_MULT * u.magic * turns(u, s));
            } else if (s.kw == Skill.Keyword.CHILL && f.chill == 0) {           // a d4 off its rolls: about an eighth of what it would do
                v += ch * turns(u, s) * 0.125 * strong * f.acts();
            } else if (s.kw == Skill.Keyword.BUFFET && f.buffet == 0) {         // about two more blows a round land on it, each a d4 better
                v += ch * Math.min(f.hp, turns(u, s) * 2.0 * 0.125 * Math.max(u.power, u.magic) * 1.3);
            }
        }
        if (k.FOES != 0) v += Tricks.more(k, u, f, s, c);         // (FOES) what a hit does to a trick beside its damage
        if (f.aura) {                   // a witch who chants for the others is the first target
            for (Unit x : f.team) if (x.hp > 0 && x != f) return v * k.P_WITCH;
        }
        return v * (f.def.heals ? 1.15 : 1.0);
    }

    /** What the reaction u's move would make on f is worth. */
    private static double reacts(Rules k, Unit u, Unit f, Skill s, double pc, double ph) {
        React rx = React.of(k, u, f, s, null);
        if (rx == null) return 0.0;
        return switch (rx) {
            case ICEBREAK -> ph * Dice.damage(k, u, f, s) * (u.critPow - 1.0);
            case SUNBURST -> (pc + ph) * Math.min(f.hp, Harm.burnLeft(f) * Math.max(1.0, f.burnD));
            case TOPPLE -> {
                double meet = Math.max(0.0, Math.min(1.0, (21 - (f.ward + k.RIDER - k.BONUS)) / 20.0));
                yield (pc + ph) * meet * shown(k, f, u.team, false) * (f.big ? 1.0 - k.TOPPLE_BOSS : 1.0);
            }
            case WILDFIRE -> {
                double[] xs = new double[f.team.size()];
                int n = 0;
                for (Unit o : f.team) if (o != f && o.hp > 0 && o.stands() == f.stands() && o.burnT == 0) xs[n++] = Math.min(o.hp, f.burnT * f.burnD);
                yield (pc + ph) * Stats.sum(xs, n);
            }
        };
    }

    /**
     * A status u's move lays on f is worth something when another member who acts later this round carries a move that answers
     * it: the chance it lands times half the target's own strength.
     */
    private static double lays(Rules k, Unit u, Unit f, Skill s, double ch) {
        List<Skill.Element> want = switch (s.kw) {
            case CHILL -> List.of(Skill.Element.EARTH);
            case BURN -> List.of(Skill.Element.LIGHT, Skill.Element.STORM);
            case STAGGER -> List.of(Skill.Element.STORM);
            default -> null;
        };
        if (want == null || ch <= 0.0 || f.has(s.kw)) return 0.0;
        for (Unit p : u.team) {
            if (p == u || p.hp <= 0 || p.order >= u.order) continue;
            for (Skill x : p.kit) {
                Skill.Element e = x.kind == Skill.Kind.ATTACK ? Dice.element(k, p, x) : null;
                if (e != null && want.contains(e)) return ch * 0.5 * Math.max(f.power, f.magic);
            }
        }
        return 0.0;
    }

    /** The enemy of the pool a free Strike of p's is worth most at, the earlier slot on a tie. */
    static Unit best(Rules k, Unit p, Skill s, List<Unit> pool) {
        Unit t = null;
        double most = 0;
        for (Unit e : pool) {
            double v = attack(k, p, e, s, true);
            if (t == null || v > most || (v == most && e.slot < t.slot)) {
                t = e;
                most = v;
            }
        }
        return t;
    }
}
