package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.TreeSet;

/**
 * The die (the model's section 6): dice given, dice read another way, faces that are shut, gold or blank, dice added to a
 * roll.
 */
final class Faces {
    private Faces() { }

    /** What {@link #shutBy} answers when a scar shuts the face. */
    static final Thing SCAR = new Thing(Thing.Kind.SHUT, null, 0, null);

    // ---- a roll's terms

    /** Reasons for the higher of two dice that growth gives a roll: a brave shield, a trophy's two wild turns. */
    static int keen(Unit att) {
        Aegis a = att.side == Unit.PARTY ? Harm.aegis(att) : null;
        return (a != null && a.brave != 0 ? 1 : 0) + (att.worn.containsKey(Mark.WILD) ? 1 : 0);
    }

    /**
     * Reasons for the lower of two dice that growth gives an enemy's roll: it is Clumsy; the one it strikes at alone taunts
     * it, or goads it, so that it would be; the one it strikes at is wary.
     */
    static int clumsyNow(Unit att, Unit tgt, Skill s) {
        int n = att.worn.containsKey(Mark.CLUMSY) ? 1 : 0;
        if (tgt.side == Unit.PARTY) {
            if (s.target == Skill.Target.ONE && tgt.taunt > 0 && tgt.worn.containsKey(Mark.JEER)) n++;
            if (tgt.worn.containsKey(Mark.WARY)) n++;
            if (att.worn.containsKey(Mark.GOADED) && att.goadBy == tgt && Grown.own(tgt, Own.GOAD_CLUMSY) > 0) n++;
        }
        return n;
    }

    /** The number to meet: plates off an enemy's Armour, plates on his; behind one who guards, his Armour, and his Ward (GUARD_PHALANX). */
    static int number(Unit att, Unit tgt, Dice.Reach r, int number) {
        boolean spell = r == Dice.Reach.SPELL;
        if (att.side == Unit.PARTY) return number - (!spell && tgt.notes != null ? tgt.notes.bared : 0);
        if (tgt.side == Unit.PARTY) {
            if (!spell && tgt.notes != null) number += tgt.notes.plates;
            for (Unit h : tgt.team) {
                int g = h.guard && h != tgt && h.hp > 0 ? Grown.step(h, Own.GUARD_PHALANX) : 0;
                if (g != 0 && (g >= 2 || Dice.inFront(h) == Dice.inFront(tgt)) && (!spell || g >= 2)) number = Math.max(number, spell ? h.ward : h.armour);
            }
        }
        return number;
    }

    /** The reasons for two dice: more for the higher, less for the lower. */
    static int reasons(Unit att, Unit tgt, Skill s) {
        if (att.side == Unit.PARTY) return keen(att);
        return (tgt.worn.containsKey(Mark.WILD) ? 1 : 0) - clumsyNow(att, tgt, s);
    }

    // ---- dice added

    /** The sides of the die a Rally or a banner lends a member's every attack roll (the larger of the two; 0: none). */
    static int standingDie(Unit att) {
        if (att.side != Unit.PARTY) return 0;
        Mark lent = att.worn.get(Mark.LENT);
        int n = lent != null ? (int) lent.x : 0;
        if (att.team != null) for (Unit u : att.team) {
            if (u.hp > 0) for (Thing th : u.things) if (th.kind == Thing.Kind.BANNER) n = Math.max(n, th.n);
        }
        return n;
    }

    /** The dice added to a member's roll, after a card's d4: the lent one, then each it is owed, in the order given. */
    static int diceOn(Unit att, Field f) {
        int out = 0, sides = standingDie(att);
        if (sides != 0) out += f.rng.die(sides);
        for (int s : att.notes.owed) out += f.rng.die(s);
        att.notes.owed.clear();
        return out;
    }

    /** A die a member adds to its next roll; one of a size waits at a time. Was there room for it? */
    static boolean owe(Unit p, int sides) {
        if (sides == 4) {
            boolean got = !p.d4Owed;
            p.d4Owed = true;
            return got;
        }
        if (p.notes.owed.contains(sides)) return false;
        p.notes.owed.add(sides);
        return true;
    }

    // ---- faces that are gold, or do nothing

    /** The faces that are gold on a member's die: his own, and those another shares with the band (his last three). */
    static List<Integer> goldOf(Unit att) {
        List<Integer> out = new ArrayList<>(att.gold);
        if (att.team != null) for (Unit h : att.team) {
            if (h != att && !h.gold.isEmpty() && h.hp > 0 && Grown.own(h, Own.GOLD_SHARED) != 0) out.addAll(h.gold.subList(Math.max(0, h.gold.size() - 3), h.gold.size()));
        }
        return out;
    }

    static boolean gold(Unit att, int face) {
        if (att.gold.contains(face)) return true;
        if (att.team != null) for (Unit h : att.team) {
            if (h != att && !h.gold.isEmpty() && h.hp > 0 && Grown.own(h, Own.GOLD_SHARED) != 0
                    && h.gold.subList(Math.max(0, h.gold.size() - 3), h.gold.size()).contains(face)) return true;
        }
        return false;
    }

    /** What shuts this face of an enemy's die for a member: a wall of faces over it (never a 20), or a scar ({@link #SCAR}); or null. */
    static Thing shutBy(Unit t, int kept) {
        for (Unit h : t.team) {
            if (h.hp <= 0) continue;
            for (Thing th : h.things) if (th.kind == Thing.Kind.SHUT && (th.band || h == t) && kept <= th.n && kept != 20) return th;
            int w = Grown.step(h, Own.SCARS);
            if (w != 0 && h.notes != null && h.notes.scars.contains(kept) && (h == t || w >= 3 || (w == 2 && Dice.inFront(h) == Dice.inFront(t)))) return SCAR;
        }
        return null;
    }

    // ---- how a die is read

    /** A quarry's 1 and 2 (Quarry as it is) are crits for the whole band. */
    private static boolean low(Unit att, Unit t, int kept) {
        return att.side == Unit.PARTY && t.side == Unit.ENEMIES && t.quarry > 0 && kept <= 2 && t.notes != null && t.notes.mark == Words.Quarry.LOW;
    }

    /**
     * How a die as it lies is read where growth reads it another way: the degree. A member's: halves; a count; a quarry's 1
     * and 2, his own gold faces, a contest won and a pair are crits whatever they needed. An enemy's: a cracked die's 11 to
     * 20 do nothing (a big one's and a told blow graze); under a watch it can only graze; a shut face does nothing.
     */
    static int reading(Rules k, Unit att, Unit t, Skill s, int kept, int deg) {
        if (att.side == Unit.PARTY) {
            Move.Reads way = s instanceof Move m ? m.read : null;
            Cast c = att.cast;
            if (way == Move.Reads.HALVES) deg = kept >= 11 ? Dice.CRIT : Dice.MISS;
            else if (way == Move.Reads.COUNT) deg = kept >= Dice.critFrom(k, att, t, s) ? Dice.CRIT : Dice.HIT;
            if (low(att, t, kept) || gold(att, kept) || (c != null && (c.forced || (deg > Dice.MISS && c.pairs.contains(kept))))
                    || deg == Dice.HIT && Grown.step(att, Own.ALL_CRIT) != 0) deg = Dice.CRIT;
            return deg;
        }
        if (!att.worn.isEmpty()) {
            if (kept >= 11 && att.worn.containsKey(Mark.CRACKED)) deg = att.big || s.omen ? Math.min(deg, Dice.GRAZE) : Dice.MISS;
            if (att.worn.containsKey(Mark.PINNED)) deg = Math.min(deg, Dice.GRAZE);
        }
        if (t.side == Unit.PARTY && deg > Dice.MISS && shutBy(t, kept) != null) deg = Dice.MISS;
        if (deg == Dice.HIT && Grown.step(t, Own.ALL_CRIT) == 1) deg = Dice.CRIT;
        return deg;
    }

    /** How many times a counting move lands on this face; -1 for a move that does not count. */
    static int times(Unit att, Unit t, Skill s, int kept) {
        if (att.side != Unit.PARTY || !(s instanceof Move m) || m.read != Move.Reads.COUNT) return -1;
        return low(att, t, kept) ? 20 : kept;
    }

    /**
     * Other side: one rank reads the die, the other its other side; which way round is the caster's choice once the die lies
     * there: by default the one that does more. {the rank that reads it as it lies (0 front, 1 back), then the die each
     * body reads}; way -1: the better.
     */
    static int[] otherWay(Rules k, Unit att, List<Unit> targets, Skill s, int[] dice, int chill, int bless, int[] buffs, Dice.Terms[] ts, int way) {
        int[] best = null;
        double most = 0;
        for (int rank = 0; rank < 2; rank++) {
            if (way >= 0 && way != rank) continue;
            int[] ks = new int[targets.size() + 1];
            ks[0] = rank;
            double v = 0.0;
            for (int i = 0; i < targets.size(); i++) {
                Unit t = targets.get(i);
                Dice.Terms x = ts[i];
                int face = x.mode() == 0 || dice.length < 2 ? dice[0] : x.mode() > 0 ? Math.max(dice[0], dice[1]) : Math.min(dice[0], dice[1]);
                if (t.stands() != (rank == 0 ? dev.fragment.rpg.rules.UnitDef.Rank.FRONT : dev.fragment.rpg.rules.UnitDef.Rank.BACK)) face = 21 - face;
                ks[i + 1] = face;
                int deg = Dice.degree(k, face, face - chill + bless + buffs[i] - x.off(), x.need(), x.spell(), Dice.critFrom(k, att, t, s));
                v += Math.min(t.hp + t.shield, Dice.damage(k, att, t, s) * (deg == Dice.CRIT ? att.critPow : deg == Dice.HIT ? 1.0 : deg == Dice.GRAZE ? k.GRAZE_DMG : 0.0));
            }
            if (best == null || v > most) {
                best = ks;
                most = v;
            }
        }
        return best;
    }

    /** What is odd about a roll, beside its terms: the key its odds are kept under. */
    private record Odd(int fate, Move.Reads read, boolean low, List<Integer> gold, int cracked, boolean pinned, TreeSet<Integer> shut, boolean allCrit,
                       int need, int rneed, int mode, int small, boolean spell, int frm) { }

    /** The eight odds of a roll with something odd about it, counted face by face through {@link #reading}; null: the plain odds hold. */
    static double[] odds(Rules k, Unit att, Unit tgt, Skill s, Dice.Terms t) {
        boolean low = false;
        List<Integer> gold = List.of();
        Move.Reads read = null;
        int cracked = 0;
        boolean pinned = false, allCrit;
        TreeSet<Integer> shut = null;
        if (att.side == Unit.PARTY) {
            read = s instanceof Move m ? m.read : null;
            low = tgt.side == Unit.ENEMIES && tgt.quarry > 0 && tgt.notes != null && tgt.notes.mark == Words.Quarry.LOW;
            gold = goldOf(att);
            allCrit = Grown.step(att, Own.ALL_CRIT) != 0;
            if (att.fate == 0 && read == null && !low && gold.isEmpty() && !allCrit) return null;
            Collections.sort(gold);
        } else {
            cracked = att.worn.containsKey(Mark.CRACKED) ? att.big || s.omen ? 2 : 1 : 0;
            pinned = att.worn.containsKey(Mark.PINNED);
            if (tgt.side == Unit.PARTY && tgt.team != null) {
                boolean any = false;
                for (Unit h : tgt.team) any |= !h.things.isEmpty() || h.notes != null && !h.notes.scars.isEmpty();
                if (any) {
                    shut = new TreeSet<>();
                    for (int face = 1; face <= 20; face++) if (shutBy(tgt, face) != null) shut.add(face);
                    if (shut.isEmpty()) shut = null;
                }
            }
            allCrit = tgt.side == Unit.PARTY && Grown.step(tgt, Own.ALL_CRIT) == 1;
            if (att.fate == 0 && cracked == 0 && !pinned && shut == null && !allCrit) return null;
        }
        int frm = Dice.critFrom(k, att, tgt, s), need = t.need() + t.off(), rneed = t.rneed() == Dice.NO_RIDER ? Dice.NO_RIDER : t.rneed() + t.off();
        Odd key = new Odd(att.fate, read, low, gold, cracked, pinned, shut, allCrit, need, rneed, t.mode(), t.small(), t.spell(), frm);
        double[] got = k.odd().get(key);
        if (got != null) return got;
        int[] small = Dice.small(t.small());
        int[] n = new int[4];
        int rider = 0, hh = 0, hg = 0, top = 0, kepts = 0;
        for (int a = 1; a <= (att.fate != 0 ? 1 : 20); a++) {
            for (int b = 1; b <= (att.fate != 0 || t.mode() == 0 ? 1 : 20); b++) {
                int face = att.fate != 0 ? att.fate : t.mode() == 0 ? a : t.mode() > 0 ? Math.max(a, b) : Math.min(a, b);
                kepts++;
                for (int x : small) {
                    int deg = reading(k, att, tgt, s, face, Dice.degree(k, face, face + x, need, t.spell(), frm));
                    n[deg]++;
                    if (face == 20) top++;
                    if (deg >= Dice.HIT && rneed != Dice.NO_RIDER && (deg == Dice.CRIT || face + x >= rneed)) rider++;
                    if (face >= k.STAND) {
                        if (deg == Dice.HIT) hh++;
                        if (deg == Dice.GRAZE) hg++;
                    }
                }
            }
        }
        double tot = (double) (kepts * small.length);
        got = new double[]{n[Dice.CRIT] / tot, n[Dice.HIT] / tot, n[Dice.GRAZE] / tot, n[Dice.MISS] / tot, rider / tot, hh / tot, hg / tot, top / tot};
        k.odd().put(key, got);
        return got;
    }

    // ---- dice given

    /** The degree this open die would have on a roll, its terms as they are now. */
    private static int degreeOf(Field f, Unit att, Unit t, Skill s, int face) {
        Dice.Terms x = Dice.rolled(f.k, att, t, s, false);
        return reading(f.k, att, t, s, face, Dice.degree(f.k, face, face - x.off(), x.need(), x.spell(), Dice.critFrom(f.k, att, t, s)));
    }

    /**
     * Would the simulated player take this open die for a roll in place of its own? For a crit always; for a hit when it pays
     * for the move and would hit less than seven times in ten.
     */
    private static boolean tempting(Field f, Unit att, Unit t, Skill s, int deg) {
        if (deg == Dice.CRIT) return true;
        if (deg != Dice.HIT) return false;
        double[] c = Dice.odds(f.k, att, t, s, false);
        return c[0] + c[1] < 0.7 && (Param.sparam(att, s, "cost") > 0 || s == att.sig);
    }

    /**
     * Before a member's roll: the face it is given, if any; then nothing is drawn for it and it is not flipped. The cast's own
     * (a coiled blow, a thrown handful, a turned die); else, if the hero takes it, the band's open die, once a hero; else a
     * die held over an enemy (HELD_DIE), which that enemy then rolls afresh. Was one given?
     */
    static boolean takeDie(Unit att, List<Unit> group, Skill s, Cast c, Field f) {
        if (c == null || att.side != Unit.PARTY || att.fate != 0) return false;
        if (c.die != 0) {
            att.fate = c.die;
            c.die = 0;
            return true;
        }
        if (!att.hero || c.rolls > 1) return false;
        for (Thing th : Field.things(att.team, Thing.Kind.DIE)) {
            if (th.used.contains(att.slot) || !takes(f, att, group.get(0), s, th.n, null, th.src)) continue;
            th.used.add(att.slot);
            att.fate = th.n;
            f.count("die taken");
            f.tell(What.DIE_TAKEN, th.by, th.src).on(att).n(th.n).thing(th).say(att.name + " takes the " + th.n);
            return true;
        }
        boolean may = false;
        for (Unit h : att.team) may |= h.hp > 0 && Grown.step(h, Own.HELD_DIE) >= (h == att ? 2 : 3);
        if (!may) return false;
        Unit e = null;
        for (Unit x : att.opp) if (x.hp > 0 && x.fate != 0 && x.notes.held != null && (e == null || x.fate > e.fate || (x.fate == e.fate && x.slot < e.slot))) e = x;
        if (e == null || !takes(f, att, group.get(0), s, e.fate, e, e.notes.held)) return false;
        att.fate = e.fate;
        e.fate = 0;
        String src = e.notes.held;
        e.notes.held = null;
        f.count("die stolen");
        f.tell(What.DIE_TAKEN, att, src).on(att).other(e).n(att.fate).say("takes " + e.name + "'s " + att.fate + " for this roll");
        return true;
    }

    /** Asked when the die would hit: does the hero take it? */
    private static boolean takes(Field f, Unit att, Unit t, Skill s, int face, Unit from, String src) {
        int deg = degreeOf(f, att, t, s, face);
        if (deg < Dice.HIT) return false;
        return f.asks.choose(new Choice(Choice.Kind.TAKE, att, src, from, face, 21 - face, List.of(), tempting(f, att, t, s, deg) ? 1 : 0)) == 1;
    }

    /** A die that is no attack roll lies there: does the hero turn it over? wise: what the simulated player does. Spends the flip. */
    static boolean turns(Field f, Unit u, String src, Unit foe, int face, boolean wise) {
        if (u.flips <= 0 || f.asks.choose(new Choice(Choice.Kind.TURN, u, src, foe, face, 21 - face, List.of(), wise ? 1 : 0)) != 1) return false;
        u.flips--;
        f.fight.result.flips++;
        return true;
    }

    /** A hero flipped a member's die: the face it turned away. With FLIP_FATE a low one is the next roll of the enemy with the heaviest shown blow. */
    static void flipped(Unit who, int face, Field f) {
        if (Grown.own(who, Own.FLIP_FATE) == 0 || face > 10) return;
        Unit e = null;
        double most = 0;
        for (Unit x : who.opp) {
            if (x.hp <= 0 || x.fate != 0) continue;
            double v = Worth.shown(f.k, x, who.team, true);
            if (e == null || v > most || (v == most && x.slot < e.slot)) {
                e = x;
                most = v;
            }
        }
        if (e == null) return;
        String src = Grown.cardOf(who, Own.FLIP_FATE);
        e.fate = face;
        e.notes.held = src;
        f.count("die handed on");
        f.tell(What.DIE_HELD, who, src).on(e).n(face).say(e.name + "'s next die is the " + face);
    }

    /**
     * An enemy's roll as it is read: a hero with FOE_FLIP and a flip left may turn its die over, once a fight (offered when
     * that makes a miss of a blow that would fell, or take a fifth of a member's health). With FLIP_FATE the high face is the
     * most hurt other member's next roll.
     */
    static void turned(Roll r, Field f) {
        Roll.Reading o0 = r.readings.get(0);
        Unit att = r.actor, t = o0.target;
        if (o0.degree < Dice.HIT || t.side != Unit.PARTY || r.skill.omen) return;
        for (Unit h : att.opp) {
            if (h.hp <= 0 || !h.hero || h.flips <= 0 || h.notes.foeFlip || Param.param(f.k, h, "FOE_FLIP") == 0) continue;
            int was = o0.kept, die = -1;
            int[] alt = r.dice.clone();
            for (int i = 0; i < alt.length; i++) {
                if (alt[i] != was) continue;
                alt[i] = 21 - was;
                if (die < 0) die = i;
            }
            List<Roll.Reading> now = r.read(f.k, alt);
            int deg = now.get(0).degree;
            if (deg > Dice.GRAZE || deg >= o0.degree || !(o0.damage >= t.hp + t.shield || o0.damage >= 0.2 * t.maxHp)) continue;
            if (!f.asks.turn(r, h, die, Fight.Turning.FOE)) continue;
            h.flips--;
            h.notes.foeFlip = true;
            f.fight.result.flips++;
            f.count("enemy die flipped");
            f.tell(What.DIE_TURNED, h, Grown.cardOf(h, "FOE_FLIP")).on(att).n(was).m(21 - was).say(att.name + "'s " + was + " becomes a " + (21 - was));
            if (Grown.own(h, Own.FLIP_FATE) != 0 && was > 10) {
                Unit p = null;
                for (Unit x : h.team) if (x.hp > 0 && x.fate == 0 && x != h && (p == null || Bodies.hurt(x, p) < 0)) p = x;
                if (p != null) {
                    p.fate = was;
                    f.count("die handed on");
                    f.tell(What.DIE_HELD, h, Grown.cardOf(h, Own.FLIP_FATE)).on(p).n(was).say(p.name + "'s next die is the " + was);
                }
            }
            r.dice = alt;
            r.readings = now;
            return;
        }
    }

    /**
     * A roll as it is settled, after any flip, before its blows are dealt: what the dice themselves set off. A member's: the
     * cast keeps the die that lay there and the one it did not keep; a miss turns faces gold (GOLD); a face that is
     * somebody's lucky number calls a bolt (LUCKY). An enemy's: a wall that counts remembers its number, a wall it beats
     * falls, a cracked die has a roll less; a lucky number may be called.
     */
    static void rolledOn(Roll r, List<Unit> group, Cast c, Field f) {
        Unit att = r.actor;
        int kept = r.readings.get(0).kept;
        if (att.side == Unit.PARTY) {
            if (c != null) {
                c.last = kept;
                if (c.first == 0) c.first = kept;
                c.other = 0;
                if (r.dice.length > 1) {
                    if (r.dice[0] == kept) c.other = r.dice[1];
                    else if (r.dice[1] == kept) c.other = r.dice[0];
                }
            }
            if (att.hero) paintGold(att, r.readings, f);
            if (att.hero && f.k.things()) Gear.shows(att, c, f);
        } else {
            Mark cracked = att.worn.get(Mark.CRACKED);
            att.notes.blank = cracked != null && kept >= 11 && r.readings.get(0).degree == Dice.MISS;
            if (cracked != null) {
                cracked.x -= 1;
                if (cracked.x <= 0) f.shed(att, Mark.CRACKED, 0);
            }
            boolean members = false;
            for (Unit t : group) members |= t.side == Unit.PARTY;
            for (Unit h : att.opp) {
                for (Thing th : new ArrayList<>(h.things)) {
                    if (th.kind != Thing.Kind.SHUT || !(group.contains(h) || (th.band && members))) continue;
                    if (th.wall == Thing.Wall.HIGHEST) {
                        if (kept > th.n) {
                            th.n = kept;
                            f.tell(What.COUNTS, h, th.src).thing(th).on(att).n(kept).quiet();
                        }
                    } else if (th.wall == Thing.Wall.BEATEN && (kept > th.n || kept == 20)) {
                        f.ends(th, 1);
                        f.count("wall beaten");
                        f.tell(What.WALL_BEATEN, h, th.src).on(att).n(kept).say(att.name + "'s " + kept + " beats the wall");
                    }
                }
            }
        }
        lucky(att, kept, c, f);
    }

    /**
     * A missed face, and the two beside it (for a 1: 1, 2 and 3; for a 20: 18 to 20), turn gold on his die; from step 2 a
     * grazed one turns its own. Six at most: the oldest fades.
     */
    private static void paintGold(Unit u, List<Roll.Reading> out, Field f) {
        int w = Grown.step(u, Own.GOLD);
        if (w == 0) return;
        int[] now = {};
        Roll.Reading o = null;
        for (Roll.Reading x : out) if (o == null && x.degree == Dice.MISS) o = x;
        if (o != null) {
            int m = Math.max(2, Math.min(19, o.kept));
            now = new int[]{m - 1, m, m + 1};
        } else if (w >= 2) {
            for (Roll.Reading x : out) if (o == null && x.degree == Dice.GRAZE) o = x;
            if (o != null) now = new int[]{o.kept};
        }
        boolean any = false;
        List<Integer> had = List.copyOf(u.gold);
        for (int face : now) {
            if (had.contains(face)) continue;
            u.gold.add(face);
            any = true;
        }
        if (!any) return;
        while (u.gold.size() > 6) u.gold.remove(0);
        f.count("gold");
        List<Integer> all = new ArrayList<>(u.gold);
        Collections.sort(all);
        StringBuilder b = new StringBuilder();
        for (int face : all) b.append(b.isEmpty() ? "" : ", ").append(face);
        f.tell(What.GOLD, u, Grown.cardOf(u, Own.GOLD)).on(u).faces(all.stream().mapToInt(i -> i).toArray()).line("    " + u.name + "'s gold faces: " + b);
    }

    static final double LUCKY_BOLT = 0.8;
    static final String LUCKY_NAME = "Lucky Bolt", LUCKY_AGAIN = "lucky number";

    /**
     * Lucky numbers: the first face a hero with one rolls in a fight is hers. Each later roll that shows it (from step 3 the
     * faces beside it too) by a member (from step 2 by an enemy) calls a bolt when the move is whole: LUCKY_BOLT of her
     * Magic, fire, at the enemy with the least health, reading that same face; a bolt calls none. With LUCKY_SPELL, on her
     * own roll of a spell she paid for, the spell comes again in place of the bolt.
     */
    private static void lucky(Unit att, int kept, Cast c, Field f) {
        if (c != null && c.s != null && c.s.name.equals(LUCKY_NAME)) return;
        for (Unit h : att.side == Unit.PARTY ? att.team : att.opp) {
            int w = h.hero && h.hp > 0 ? Grown.step(h, Own.LUCKY) : 0;
            if (w == 0) continue;
            int n = h.notes.number;
            if (n == 0) {
                if (h == att) {
                    h.notes.number = kept;
                    f.tell(What.NUMBER, h, Grown.cardOf(h, Own.LUCKY)).on(h).n(kept).line("    " + h.name + "'s lucky number is " + kept);
                }
                continue;
            }
            if ((att.side == Unit.ENEMIES && w < 2) || Math.abs(kept - n) > (w >= 3 ? 1 : 0)) continue;
            f.count("lucky");
            if (h == att && Grown.own(h, Own.LUCKY_SPELL) != 0 && c != null && c.paid > 0 && c.fired.add("jackpot")) {
                c.again.add(new Cast.Again(LUCKY_AGAIN, c.place, 1.0, false));
            } else {
                f.todo.add(() -> luckyBolt(h, kept, f));
            }
        }
    }

    private static void luckyBolt(Unit h, int face, Field f) {
        if (h.hp <= 0 || !Bodies.any(h.opp)) return;
        Unit e = null;
        for (Unit x : Bodies.above(h)) if (e == null || x.hp < e.hp || (x.hp == e.hp && x.slot < e.slot)) e = x;
        f.tell(What.LUCKY, h, Grown.cardOf(h, Own.LUCKY)).on(h).other(e).line("    " + h.name + "'s lucky number: a free bolt");
        Move s = Move.plain(f.data.strike(), LUCKY_NAME, d -> {
            d.mult = LUCKY_BOLT;
            d.magic = true;
            d.element = Skill.Element.FIRE;
        });
        Cast c = new Cast(h, s, true);
        c.die = face;
        Throws.roll(h, s, List.of(e), 1.0, c, f, 0);
    }
}
