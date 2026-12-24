package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.List;

/** Whom a move may be aimed at while the tricks stand, and how a die and a blow are read on a creature that has one. It changes nothing. */
final class Reach {
    private Reach() { }

    // ---- where bodies stand

    /** Can this body be reached at all? Not under the ground, while another of its side can. */
    static boolean stands(Unit u) {
        if (!under(u)) return true;
        for (Unit x : u.team) if (x.hp > 0 && !under(x)) return false;
        return true;
    }

    private static boolean under(Unit u) {
        return u.at == UnitDef.Rank.UNDER;
    }

    private static boolean among(Unit u) {
        return u.at == UnitDef.Rank.AMONG;
    }

    /** The Spider whose thread holds this member, if it still does. */
    static Unit tied(Unit u) {
        if (u.tied != null && (u.tied.hp <= 0 || u.tied.tk.who != u)) u.tied = null;
        return u.tied;
    }

    private static List<Unit> inTheWay(List<Unit> team) {
        List<Unit> out = new ArrayList<>(0);
        for (Unit x : team) if (x.trk == Trick.WAY && x.hp > 0 && Next.inFrontRank(x)) out.add(x);
        return out;
    }

    /**
     * Whom a member's move on one may be aimed at, from today's own pool: a tied member the Spider alone; blades the Tentacle in the way, else
     * also whoever stands among the band; nobody under the ground; nobody in a back rank behind a door.
     */
    static List<Unit> reached(Unit u, List<Unit> pool, boolean melee) {
        if (u.side != Unit.PARTY || pool.isEmpty()) return pool;
        if (tied(u) != null) return List.of(u.tied);
        if (melee) {
            List<Unit> way = inTheWay(pool);
            if (!way.isEmpty()) return way;
            List<Unit> out = pool;
            for (Unit x : pool.get(0).team) {
                if (x.hp <= 0 || !among(x) || pool.contains(x)) continue;
                if (out == pool) out = new ArrayList<>(pool);
                out.add(x);
            }
            return out;
        }
        boolean door = false, under = false;
        for (Unit x : pool) {
            door |= x.trk == Trick.DOOR && x.tk.left > 0 && Next.inFrontRank(x);        // (a leap never asks here)
            under |= under(x);
        }
        if (!door && !under) return pool;
        List<Unit> out = new ArrayList<>(pool);
        out.removeIf(x -> !stands(x));
        if (door) out.removeIf(x -> !Dice.inFront(x) && !among(x));
        return out;
    }

    /** The sets of bodies a member's move on several may cover: a tied one's the Spider alone, blades' the Tentacle alone; nobody under the ground. */
    static List<List<Unit>> covered(Unit u, List<List<Unit>> sets, boolean melee) {
        if (u.side != Unit.PARTY) return sets;
        if (tied(u) != null) return List.of(List.of(u.tied));
        if (melee) {
            List<Unit> way = inTheWay(u.opp);
            if (!way.isEmpty()) return List.of(way);
        }
        boolean under = false;
        for (List<Unit> g : sets) for (Unit x : g) under |= under(x);
        if (!under) return sets;
        List<List<Unit>> out = new ArrayList<>(2);
        for (List<Unit> g : sets) {
            List<Unit> up = new ArrayList<>(g);
            up.removeIf(x -> !stands(x));
            if (!up.isEmpty()) out.add(up);
        }
        return out.isEmpty() ? sets : out;
    }

    /**
     * Of the bodies a member's blade goes on to by itself (a splash, a swing through), whom it reaches: the Tentacle in the way stops it. A
     * thread binds whom a hero aims at, not what his blow does then.
     */
    static List<Unit> past(Unit u, List<Unit> pool) {
        List<Unit> way = u.side == Unit.PARTY ? inTheWay(u.opp) : List.of();
        if (way.isEmpty()) return pool;
        List<Unit> out = new ArrayList<>(pool);
        out.retainAll(way);
        return out;
    }

    /** Is an enemy loose in the back rank this member stands in? */
    static boolean crowded(Unit u) {
        if (u.opp != null) for (Unit x : u.opp) if (among(x) && x.hp > 0) return true;
        return false;
    }

    /** Is this member in spores: no mana comes to it there? */
    static boolean inSpores(Unit p) {
        for (Unit e : p.opp) if (e.trk == Trick.SPORES && e.tk.left > 0 && e.hp > 0 && "front".equals(e.tk.what) == Dice.inFront(p)) return true;
        return false;
    }

    /** Does an Eye on u's side stare at this member? */
    static boolean stared(Unit u, Unit p) {
        if (u.team != null) for (Unit x : u.team) if ((x.trk == Trick.STARE || x.trk == Trick.WITHIN) && x.hp > 0 && x.tk.who == p) return true;
        return false;
    }

    // ---- the die

    /** The reasons for two dice a trick adds, on top of those today's rules count. */
    static int reasons(Unit att, Unit tgt, Skill s, Dice.Reach r) {
        int more = 0;
        if (att.side == Unit.PARTY) {
            if ((r == Dice.Reach.ARROW || r == Dice.Reach.SPELL) && !s.omen && !Dice.inFront(att) && crowded(att)) more--;
            if (tgt.trk == Trick.STUCK && tgt.tk.on) more++;
        } else if (tgt.side == Unit.PARTY) {
            if (stared(att, tgt)) more++;
            if (s instanceof Act a && a.close && Dice.inFront(att)) more++;             // today's rules took one off for a spell from the front rank
        }
        return more;
    }

    /** What a hide learns of a blow: its element, or else whether it was a blade, an arrow or a spell. */
    static String kindOf(Rules k, Unit att, Skill s) {
        Skill.Element e = Dice.element(k, att, s);
        if (e != null) return e.word();
        return switch (Dice.reach(k, att, s)) {
            case MELEE, THROWN -> "blade";
            case ARROW -> "arrow";
            case SPELL -> "spell";
        };
    }

    /** Can this blow only graze it: a blade or an arrow into mist, or a kind its hide knows? */
    static boolean grazed(Rules k, Unit att, Unit tgt, Skill s) {
        if (tgt.trk == Trick.MIST) return !tgt.tk.on && Dice.reach(k, att, s) != Dice.Reach.SPELL;
        return tgt.trk == Trick.LEARNS && tgt.tk.what != null && tgt.tk.what.equals(kindOf(k, att, s));
    }

    private static boolean onHisKnees(Unit tgt) {
        return tgt.trk == Trick.KNEEL && tgt.tk.n == 1;
    }

    /** A roll as the creature's trick has it read. */
    static int reading(Rules k, Unit att, Unit tgt, Skill s, int degree) {
        if (att.side != Unit.PARTY || tgt.trk == null) return degree;
        if (degree == Dice.HIT && onHisKnees(tgt)) return Dice.CRIT;
        return degree > Dice.GRAZE && grazed(k, att, tgt, s) ? Dice.GRAZE : degree;
    }

    /** The same for the odds of a roll ({@link Dice#chances}: crit, hit, graze, miss, rider, high hit, high graze, a natural 20). */
    static double[] odds(Rules k, Unit att, Unit tgt, Skill s, double[] c) {
        if (att.side != Unit.PARTY || tgt.trk == null) return c;
        if (onHisKnees(tgt)) return new double[]{c[0] + c[1], 0.0, c[2], c[3], c[4], c[5], c[6], c[7]};
        if (grazed(k, att, tgt, s)) return new double[]{0.0, 0.0, c[0] + c[1] + c[2], c[3], 0.0, 0.0, c[5] + c[6], 0.0};
        return c;
    }

    /** What a trick does to a blow's damage; and what being the last of the band does. */
    static double factor(Unit att, Unit tgt) {
        Unit p = att.side == Unit.PARTY ? att : tgt;
        double x = p.side == Unit.PARTY && last(p) ? p.ring.k.LAST : 1.0;
        if (att.side != Unit.PARTY || tgt.trk == null) return x;
        return switch (tgt.trk) {
            case DOOR -> tgt.tk.left > 0 ? x * tgt.tk.kind.num("cut") : x;
            case IRON -> x * tgt.tk.kind.heat(tgt.tk.n);
            case STONE -> tgt.tk.on ? x : x * tgt.tk.kind.num("cut");
            default -> x;
        };
    }

    /** (LAST) Is this member the only one of its band still standing, the others felled in this fight? */
    static boolean last(Unit p) {
        return p.ring != null && p.ring.last == p;
    }

    /** Does nothing move this body from where it is: under the ground, or rooted? */
    static boolean fast(Unit t) {
        return under(t) || t.tk != null && t.tk.kind != null && t.tk.kind.rooted();
    }

    static boolean back(Unit x) {
        return x.stands() == UnitDef.Rank.BACK;
    }
}
