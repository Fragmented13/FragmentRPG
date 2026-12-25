package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.List;

/**
 * What 3, 6 and 10 points of an attribute teach a hero, in a fight (Rules.POINTS; {@link dev.fragment.rpg.rules.points.Points} has the points
 * themselves): the twin of the fight hooks of the model's {@code rules/points.py}, called by the attack, the band's moves and the rounds, each
 * in its place. Every one of them reads a number of the hero's own ({@link Own}), so that without points nothing happens here.
 */
public final class Learned {
    private Learned() { }

    /**
     * The last word on what a full hit does: what a move brings on top (plus) and a streak; what a member who has no spells keeps off of one;
     * half to who is too stubborn.
     */
    public static double felt(Rules k, Unit att, Unit tgt, Skill s, double raw) {
        if (att.side == Unit.PARTY) return raw + (s instanceof Move m ? m.plus : 0) + (att.notes == null ? 0 : att.notes.streak);
        if (tgt.mail != 0 && Dice.reach(k, att, s) == Dice.Reach.SPELL) raw = Math.max(0.25 * raw, raw - tgt.mail);
        if (tgt.hp < 0.5 * tgt.maxHp && Grown.own(tgt, Own.STUBBORN) != 0) raw *= 0.5;
        return raw;
    }

    /** A die as it falls: a low one of a hero with TURNS_OVER lies on its other side (a 1 is a 20). The faces that turned; none: null. */
    static int[] turnsOver(Unit att, int[] dice, Field f) {
        int n = att.hero ? Grown.step(att, Own.TURNS_OVER) : 0;
        if (n == 0) return null;
        int[] over = null;
        for (int i = 0; i < dice.length; i++) {
            if (dice[i] > n) continue;
            over = over == null ? new int[1] : java.util.Arrays.copyOf(over, over.length + 1);
            over[over.length - 1] = dice[i];
            dice[i] = 21 - dice[i];
            f.count("turned over");
        }
        return over;
    }

    /** Does a blow at a member miss it whole: one it would sidestep, by a sidestep of its own with CLEAN? It is used up. */
    static boolean dodges(Unit t, Unit att, Skill s, int dmg, Field f) {
        if (t.side != Unit.PARTY || !t.hero || Grown.own(t, Own.CLEAN) == 0 || dmg - t.shield < f.k.SIDE_AT * t.maxHp || Dice.guardSteps(f.k, t, dmg)) return false;
        Hits.Saver by = Hits.saver(t);
        if (by == null || by.stone() || s.omen && f.k.OMEN_GUARD != 0 && t.guard) return false;
        Hits.saves(t, att, f);
        f.count("dodged");
        f.tell(What.LEARNED, by.by(), Grown.cardOf(t, Own.CLEAN)).on(t).word("Not there").say(t.name + " is not there any more");
        return true;
    }

    /** A hit that leaves an enemy with FINISH health or less fells it. */
    static void finish(Unit att, Unit t, int deg, Field f) {
        int n = att.hero ? Grown.step(att, Own.FINISH) : 0;
        if (n == 0 || deg < Dice.HIT || t.side != Unit.ENEMIES || t.hp <= 0 || t.hp > n) return;
        int left = t.hp;
        t.hp = 0;
        t.killer = att;
        f.count("finished");
        f.tell(What.HARM, att, Grown.cardOf(att, Own.FINISH)).on(t).n(left).m(0).word("hit").say(t.name + " falls");
    }

    /** An enemy fell to a hero's blow: a streak grows; the move, when it is whole, is followed by a free Strike. */
    static void killed(Unit att, Blow b, Field f) {
        if (!att.hero || b.tgt.side != Unit.ENEMIES) return;
        int n = Grown.step(att, Own.STREAK);
        if (n != 0) {
            att.notes.streak += n;
            f.count("streak");
            f.tell(What.LEARNED, att, Grown.cardOf(att, Own.STREAK)).on(att).n(att.notes.streak).word("+" + att.notes.streak + " a hit").say("his hits do " + att.notes.streak + " more");
        }
        if (Grown.own(att, Own.NEXT) == 0 || b.cast.free) return;
        String src = Grown.cardOf(att, Own.NEXT);
        for (Cast.Free x : b.cast.strikers) if (x.src().equals(src)) return;
        b.cast.strikers.add(new Cast.Free(att, src, 1.0, null, Skill.STRIKE, false, null));
    }

    /**
     * The actions a hero's turn has on top: with THIRD one in every third round (first: asked before its first action); with HOT_HAND one after
     * an action with a crit, once a turn.
     */
    static int moreActions(Unit u, int round, boolean first, Field f) {
        if (!u.hero || u.grown == null || u.hp <= 0) return 0;
        boolean crit = u.notes.critNow;
        u.notes.critNow = false;
        if (first) {
            int n = Grown.step(u, Own.THIRD);
            if (n == 0 || round % n != 0) return 0;
            f.count("third wind");
            f.tell(What.ONE_MORE, u, Grown.cardOf(u, Own.THIRD)).on(u).say("two actions this round");
            return 1;
        }
        if (!crit || Grown.own(u, Own.HOT_HAND) == 0 || u.notes.hotHand == f.turn) return 0;
        u.notes.hotHand = f.turn;
        f.count("hot hand");
        f.tell(What.ONE_MORE, u, Grown.cardOf(u, Own.HOT_HAND)).on(u).say("one more action");
        return 1;
    }

    /** A fight starts: with EARLY that share of the mana at the least. */
    static void fightStarts(Unit u) {
        double x = Grown.own(u, Own.EARLY);
        if (x != 0) u.mana = Math.max(u.mana, x * u.maxMana);
    }

    /** A member's turn starts, its flow in: what the wells of the band give (every hero's with WELL who stands). */
    static void turnStarts(Unit u) {
        double n = 0;
        for (Unit h : u.team) if (h.hero && h.hp > 0) n += Grown.own(h, Own.WELL);
        if (n != 0) u.mana = Math.min(u.maxMana, u.mana + n);
    }

    /** A move that costs mana by itself (whatever makes it free now), and no stolen one. */
    static boolean isSpell(Unit u, Skill s) {
        return !(s instanceof Move m && m.freeUse) && s != u.sig && Param.sparam(u, s, "cost") > 0;
    }

    /** Is this spell free, being the second, the fourth ... of the fight (HOUSE)? */
    public static boolean onTheHouse(Unit u, Skill s) {
        return Grown.own(u, Own.HOUSE) != 0 && u.notes != null && u.notes.spells % 2 == 1 && isSpell(u, s);
    }

    /** The spell as he casts it: with FRESH and another one before it, so much more in it (plus). For the simulated player's sums too: nothing is told. */
    public static Move fresh(Unit u, Move s) {
        double n = Grown.own(u, Own.FRESH);
        if (n == 0 || !isSpell(u, s) || u.notes != null && s.name.equals(u.notes.lastSpell)) return s;
        return s.with(d -> d.plus += n);
    }

    /** A spell is paid for: it counts, and with SKIN a shield stands round him. The move as it is cast now ({@link #fresh}). */
    static Move spellCast(Unit u, Move s, Field f) {
        if (!isSpell(u, s)) return s;
        if (onTheHouse(u, s)) {
            f.count("on the house");
            f.tell(What.LEARNED, u, Grown.cardOf(u, Own.HOUSE)).on(u).word("Free").say("this one is free");
        }
        Move now = fresh(u, s);
        if (now != s) f.count("fresh");
        u.notes.spells++;
        u.notes.lastSpell = s.name;
        int n = Grown.step(u, Own.SKIN);
        if (n != 0) {
            f.count("skin");
            if (u.shield < n) {
                Harm.shield(u, u, n, 1, Grown.cardOf(u, Own.SKIN), null);
                f.tell(What.SHIELDED, u, Grown.cardOf(u, Own.SKIN)).on(u).n(n).say("a shield of " + n);
            }
        }
        return now;
    }

    /** His Strike is done: with MOVING the next blow at him keeps the lower of two dice. */
    static void struckOut(Unit u, Skill s, Field f) {
        if (!s.strike || Grown.own(u, Own.MOVING) == 0 || u.hp <= 0) return;
        f.wear(u, Mark.WARY, 1, u, Grown.cardOf(u, Own.MOVING));
        f.count("moving");
        f.tell(What.WEARS, u, Grown.cardOf(u, Own.MOVING)).on(u).word(Mark.WARY).n(1).say("he is hard to hit");
    }

    /** He guards: with DUG_IN so much health back. */
    static void guards(Unit u, Field f) {
        int n = Grown.step(u, Own.DUG_IN);
        if (n != 0 && u.hp > 0) Harm.restore(u, u, n, f, Grown.cardOf(u, Own.DUG_IN));
    }

    /** A fight is won: whoever has BREATH and stands gets so much health back. Who did. */
    public static List<Unit> afterFight(List<Unit> party) {
        List<Unit> out = new java.util.ArrayList<>(0);
        for (Unit u : party) {
            int n = u.hero && u.grown != null && u.hp > 0 ? Grown.step(u, Own.BREATH) : 0;
            if (n == 0 || u.hp >= u.maxHp) continue;
            u.hp = Math.min(u.maxHp, u.hp + n);
            out.add(u);
        }
        return out;
    }

    // ---- what the simulated player makes of it

    /** What a Guard mends (DUG_IN). */
    public static double guardWorth(Unit u) {
        double n = Grown.own(u, Own.DUG_IN);
        return n != 0 ? Math.min(n, u.top() - u.hp) * (u.hp < 0.5 * u.maxHp ? 1.2 : 0.5) : 0.0;
    }

    /** The shield a spell puts round him (SKIN): what it would stop of what comes at him. */
    public static double spellWorth(Unit u, Skill s, double mine) {
        double n = Grown.own(u, Own.SKIN);
        return n != 0 && u.shield < n && isSpell(u, s) ? 0.8 * Math.min(n, mine) : 0.0;
    }

    /** A Strike that makes the next blow at him roll low: a quarter of what comes at him. */
    public static double strikeWorth(Unit u, double mine) {
        return Grown.own(u, Own.MOVING) != 0 && !u.worn.containsKey(Mark.WARY) ? 0.25 * mine : 0.0;
    }
}
