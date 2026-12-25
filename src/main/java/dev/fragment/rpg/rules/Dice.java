package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;

/**
 * The die and the ranks: whom a move may reach, what its roll needs, how the dice are read and what a blow does.
 * Everything here is a plain function of the units as they stand, so the interface can show a move's odds and its
 * damage before the player commits to it.
 *
 * <p>One d20 by whoever acts, plus Rules.BONUS, against the target's Armour (a blade, a claw, an arrow) or its Ward
 * (a spell). The number or more is a hit, and a crit when its die as it lies shows {@link #critFrom} or more (a party
 * member's Luck lowers it; a natural 20 is a crit whatever it needed, and does Rules.CRIT_TOP times a crit); short by
 * Rules.GRAZE or less is a graze (half the damage, no keyword); anything lower, or a natural 1, is a miss. A spell never misses outright: under a hit it
 * grazes. Nothing is taken off the damage for Armour or Ward and nothing random is added to it.
 */
public final class Dice {
    private Dice() { }

    public static final int MISS = 0, GRAZE = 1, HIT = 2, CRIT = 3;
    /** The fight log's word for each degree. */
    public static final String[] WORD = {"miss", "graze", "hit", "crit"};
    /** In {@link Terms#rneed}: the move has no rider, or is a spell. */
    public static final int NO_RIDER = Integer.MIN_VALUE;

    /**
     * How a move reaches: a blow reaches the enemy's front rank only; an arrow and a spell reach anyone; so does a thrown
     * blade (GROWTH), with no cover against it and no lower die from the front.
     */
    public enum Reach { MELEE, ARROW, SPELL, THROWN }

    /**
     * How one unit's move is rolled against one target. need: the face the die must show, the bonus already taken off.
     * rneed: the face a blade's rider needs (NO_RIDER for none). mode: +1 the higher of two dice, -1 the lower, 0 one
     * die. small: the small dice (0 none, 1 a d4 on, -1 a d4 off, 2 one of each, 3 two on, 4 two on and one off; GROWTH: and 100 x the sides of a die the band is lent). off: what a Stagger takes off.
     */
    public record Terms(boolean spell, int need, int rneed, int mode, int small, int off) { }

    // ---- ranks

    /** The units melee can reach: the living front rank, or everyone left once it is empty. */
    public static List<Unit> front(List<Unit> team) {
        List<Unit> f = new ArrayList<>();
        for (Unit u : team) if (u.hp > 0 && u.stands() == UnitDef.Rank.FRONT) f.add(u);
        if (!f.isEmpty()) return f;
        for (Unit u : team) if (u.hp > 0 && u.at != UnitDef.Rank.AWAY && u.at != UnitDef.Rank.UNDER) f.add(u);
        if (!f.isEmpty()) return f;
        for (Unit u : team) if (u.hp > 0) f.add(u);
        return f;
    }

    /** The living back rank, while a front stands before it; otherwise nobody. */
    public static List<Unit> back(List<Unit> team) {
        List<Unit> b = new ArrayList<>();
        if (!frontStands(team)) return b;
        for (Unit u : team) if (u.hp > 0 && u.stands() == UnitDef.Rank.BACK) b.add(u);
        return b;
    }

    public static boolean frontStands(List<Unit> team) {
        for (Unit u : team) if (u.hp > 0 && u.stands() == UnitDef.Rank.FRONT) return true;
        return false;
    }

    /** Does the unit stand where melee reaches it: in the front rank, or behind a front that is gone? */
    public static boolean inFront(Unit u) {
        return u.stands() == UnitDef.Rank.FRONT || !frontStands(u.team);
    }

    public static Reach reach(Rules k, Unit u, Skill s) {
        if (s.omen) return Reach.SPELL;                 // (B1) an Omen is a spell: read against Ward, it never misses outright
        if (s.magic || (s.strike && bolt(k, u))) return Reach.SPELL;     // a caster's Strike is a bolt
        if (s.strike && u.hero && u.def.strikeReach != null) return Reach.ARROW;     // (R2) a class whose Strike is a shot
        return s.arrow ? Reach.ARROW : s.thrown ? Reach.THROWN : Reach.MELEE;
    }

    /**
     * Is u's Strike a spell (against Ward, a bolt, at STRIKE_MAGIC of its Magic; the model's bolt)? The Mage's rule: when
     * that share of its Magic passes its Power; (S3, Rules.SKALD_SPELL) the Skald's always.
     */
    public static boolean bolt(Rules k, Unit u) {
        return k.STRIKE_MAGIC * u.magic > u.power || (k.SKALD_SPELL != 0 && sings(u));
    }

    /** (S2) Is u a hero whose Verses Refrain spends (the Skald; the model's sings)? */
    public static boolean sings(Unit u) {
        return u.hero && "SKALD".equals(u.def.needs);
    }

    /** (S2) Does a Tempo on u free this skill: one that costs something and no more than Rules.TEMPO_MAX? */
    public static boolean tempoFrees(Rules k, Unit u, Skill s) {
        double c = Param.sparam(u, s, "cost");
        return u.tempo && c > 0 && c <= k.TEMPO_MAX;
    }

    /** (R2) Is u a hero whose shots ignore COVER and carry Kill Draw (the Ranger; the model's shoots)? */
    public static boolean shoots(Unit u) {
        return u.hero && "RANGER".equals(u.def.needs);
    }

    /**
     * (C6) What a move costs u (the model's cost_of): its cost, or nothing for a shot that will spend a Kill Draw's
     * waiting die while u holds Chain of Kills (KILL_FREE). A die a card's edge set (Second Shaft) does not make it free.
     */
    public static double costOf(Rules k, Unit u, Skill s) {
        double c = Param.sparam(u, s, "cost");
        if (k.GROWTH != 0 && u.hero && u.grown != null) c = dev.fragment.rpg.rules.growth.Hooks.cost(u, s, c);      // (GROWTH) freed, or half after a Strike
        if (c != 0 && u.tempo && tempoFrees(k, u, s)) return 0;     // (S2) a Tempo on it: free wherever a cost is read
        if (c != 0 && u.killdraw && u.killfree && Param.param(k, u, "KILL_FREE") != 0 && shoots(u) && s.kind == Skill.Kind.ATTACK
                && reach(k, u, s) == Reach.ARROW) return 0;
        return c;
    }

    /**
     * (C6) Does this enemy's shown move, as the party sees it this round, aim at a back-rank member of the other side (one
     * not in front) or take the back rank in its area? One that shows nothing, or cowers, does not (the model's aims_back).
     */
    public static boolean aimsBack(Rules k, Unit e) {
        if (e.hp <= 0 || e.intents.isEmpty() || e.cower > 0) return false;
        Intent it = e.intents.get(0);
        if (it.skill.kind != Skill.Kind.ATTACK) return false;
        if (it.skill.target == Skill.Target.ALL) {
            for (Unit p : areas(k, e, it.skill, e.opp).get(0)) if (!inFront(p)) return true;
            return false;
        }
        return it.target != null && it.target.hp > 0 && !inFront(it.target);
    }

    /** (R2) A line's second target: the first living back-rank enemy behind a front-rank target (none behind a back one). */
    public static List<Unit> behind(Unit t) {
        if (t.stands() != UnitDef.Rank.FRONT || t.team == null || dev.fragment.rpg.rules.growth.Hooks.fog(t)) return List.of();       // (THINGS)
        for (Unit f : t.team) if (f.hp > 0 && f.stands() == UnitDef.Rank.BACK) return List.of(f);
        return List.of();
    }

    /**
     * (R2) The simulated player's Steady (the model's steady_pays): only on a shot whose roll it makes the higher of two,
     * and only on a shot she pays for, her Signature, or one at a mini-boss or a boss.
     */
    public static boolean steadyPays(Rules k, Unit u, Skill s, Unit t) {
        if (!(s.kind == Skill.Kind.ATTACK && reach(k, u, s) == Reach.ARROW && (Param.sparam(u, s, "cost") > 0 || s == u.sig || t.big))) return false;
        int before = rolled(k, u, t, s, false).mode();
        u.steadied = true;
        int after = rolled(k, u, t, s, false).mode();
        u.steadied = false;
        return after > before;
    }

    /** Whom a move on one target may reach in the other team. A leap lands in the back rank while there is one. */
    public static List<Unit> cands(Rules k, Unit u, Skill s, List<Unit> team) {
        boolean foggy = k.things() && dev.fragment.rpg.rules.growth.Hooks.fog(u);        // (THINGS) nobody reaches a back rank through it
        if (s.leap && !foggy) {
            List<Unit> b = back(team);
            return b.isEmpty() ? front(team) : b;
        }
        boolean melee = reach(k, u, s) == Reach.MELEE;
        List<Unit> pool = melee || foggy ? front(team) : living(team);
        return k.FOES != 0 ? dev.fragment.rpg.rules.foes.Tricks.reached(u, pool, melee) : pool;       // (FOES) a thread, a Tentacle, a door, the ground
    }

    /** Does another living unit of its side share its rank? (When no front stands, everyone left is the front.) */
    public static boolean mates(Unit u) {
        boolean others = false, front = false, same = false;
        for (Unit x : u.team) {
            if (x.hp <= 0 || x == u) continue;
            others = true;
            front |= x.stands() == UnitDef.Rank.FRONT;
            same |= x.stands() == u.stands();
        }
        if (u.stands() == UnitDef.Rank.BACK && !front) return others;
        return same;
    }

    /** The sets of targets a move on several may cover: one set, or two to choose from (a rank of one's choice). */
    public static List<List<Unit>> areas(Rules k, Unit u, Skill s, List<Unit> team) {
        Skill.Area a = s.area;
        if (a == null && reach(k, u, s) == Reach.MELEE) a = Skill.Area.FRONT;
        List<List<Unit>> out = new ArrayList<>(2);
        if (k.things() && dev.fragment.rpg.rules.growth.Hooks.fog(u)) {          // (THINGS) a move on the back rank finds nobody, one on more the front alone
            out.add(a == Skill.Area.BACK && !back(team).isEmpty() ? new ArrayList<>() : front(team));
        } else if (a == null || a == Skill.Area.BOTH) {
            out.add(living(team));
        } else if (a == Skill.Area.FRONT) {
            out.add(front(team));
        } else if (a == Skill.Area.BACK) {
            List<Unit> b = back(team);
            out.add(b.isEmpty() ? front(team) : b);
        } else {
            List<Unit> f = front(team), b = back(team);
            if (!f.isEmpty()) out.add(f);
            if (!b.isEmpty()) out.add(b);
        }
        return k.FOES != 0 ? dev.fragment.rpg.rules.foes.Tricks.covered(u, out, reach(k, u, s) == Reach.MELEE) : out;      // (FOES)
    }

    /** Those of the list still standing, in the list's order. */
    public static List<Unit> living(List<Unit> units) {
        List<Unit> out = new ArrayList<>(units.size());
        for (Unit u : units) if (u.hp > 0) out.add(u);
        return out;
    }

    /** The one with the lowest share of health; the earlier in the list on a tie. Null for an empty list. */
    public static Unit weakest(List<Unit> units) {
        Unit best = null;
        double low = 0.0;
        for (Unit u : units) {
            double share = (double) u.hp / u.maxHp;
            if (best == null || share < low) {
                best = u;
                low = share;
            }
        }
        return best;
    }

    // ---- the die

    /**
     * kept: the die as it lies. face: the die with its small dice. need: the face to meet. frm: the lowest die that is a
     * crit when it hits ({@link #critFrom}); a natural 20 is a crit whatever it needed.
     */
    public static int degree(Rules k, int kept, int face, int need, boolean spell, int frm) {
        if (kept == 20) return CRIT;
        if (kept == 1 && !spell) return MISS;
        if (face >= need) return kept >= frm ? CRIT : HIT;
        return spell || need - face <= k.GRAZE ? GRAZE : MISS;
    }

    /** The same, with a crit on a natural 20 alone (the Healer's Daybreak, which only holds or not). */
    public static int degree(Rules k, int kept, int face, int need, boolean spell) {
        return degree(k, kept, face, need, spell, 20);
    }

    /**
     * The lowest face of att's die that is a crit when it hits (Angel's ladder, Dec 12): an enemy's Rules.CRIT_FROM_FOE;
     * a party member's CRIT_FROM, one face lower for every LUCK_PER_FACE points of its Luck, by CRIT_FACES at the most.
     */
    public static int critFrom(Rules k, Unit att) {
        return critFrom(k, att, null);
    }

    /** critFrom on this target: a dazzled one (E4) is crit DAZZLE_FACE faces lower, never below 16. */
    public static int critFrom(Rules k, Unit att, Unit tgt) {
        return critFrom(k, att, tgt, null);
    }

    /** ... with this move, for what growth gives one move alone. */
    public static int critFrom(Rules k, Unit att, Unit tgt, Skill s) {
        if (att.side == Unit.ENEMIES) return k.CRIT_FROM_FOE;
        int frm = k.CRIT_FROM;
        if (k.LUCK_PER_FACE > 0) frm = Math.min(frm, 20 - Math.min(k.CRIT_FACES, att.attrs[Stats.LUCK] / k.LUCK_PER_FACE));
        double cf = Param.ustat(att, "crit_face", 0);      // a card's faces lower, never below 17
        if (cf != 0) frm = Math.max(17, frm + (int) cf);
        if (tgt != null && tgt.quarry > 0 && k.GROWTH == 0) frm = Math.max(16, frm - (int) k.QUARRY_FACES);     // (R2) a Ranger's quarry
        if (tgt != null && tgt.dazzle > 0) frm = Math.max(16, frm - k.DAZZLE_FACE);
        if (k.GROWTH != 0) frm = Math.max(2, frm - dev.fragment.rpg.rules.growth.Hooks.faces(att, tgt, s));
        return frm;
    }

    /** What a crit of att's does to the damage: a natural 20 does Rules.CRIT_TOP times what a crit on a lower face does. */
    public static double critMult(Rules k, Unit att, int kept) {
        return att.critPow * (kept == 20 ? k.CRIT_TOP : 1.0);
    }

    /** What att's crits do on average, for the odds c ({@link #chances}): the simulated player's sums. */
    public static double critMean(Rules k, Unit att, double[] c) {
        if (k.CRIT_TOP == 1.0 || c[0] <= 0) return att.critPow;
        return att.critPow * ((c[0] - c[7]) + c[7] * k.CRIT_TOP) / c[0];
    }

    /**
     * Whose Step In stands by this target (null: nobody's): the round's first attack on an ally in a Tank's rank. Each
     * party member with the reaction has its own, once a round; the first in seat order that can, stands by (the model's
     * steps_in, Dec 16).
     */
    public static Unit stepsIn(Rules k, Unit att, Unit tgt) {
        if (att.side != Unit.ENEMIES) return null;
        for (Unit s : tgt.steppers) {
            if ((s != tgt || (k.GROWTH != 0 && dev.fragment.rpg.rules.growth.Hooks.stepsInForHimself(s))) && s.at != UnitDef.Rank.AWAY && s.stepsRound < (int) Param.ustat(s, "step_count", 1) && s.hp > 0 && (Param.param(k, s, "STEP_IN") == 2 || s.style == UnitDef.Style.WARDEN || inFront(s) == inFront(tgt))) return s;
        }
        return null;
    }

    /** (WOUNDS) What an enemy's told blow took of a member's health is a deep wound: it cannot be mended before the fight is over. */
    public static void wound(Rules k, Skill s, Unit att, Unit p, int was) {
        if (k.WOUNDS == 0 || !s.omen || att.side != Unit.ENEMIES || p.side != Unit.PARTY || p.hp <= 0 || p.hp >= was) return;
        p.wound = Math.min(p.maxHp - p.hp, p.wound + Stats.round(k.WOUNDS * (was - p.hp)));
    }

    /**
     * (C3) The living party member in a seat next to u's (the party's order is its seats) with the smallest share of its
     * health; a tie, the lower seat. Null if none (the model's beside).
     */
    public static Unit beside(Unit u) {
        if (u.team == null) return null;
        int i = u.team.indexOf(u);
        Unit best = null;
        for (int j = 0; j < u.team.size(); j++) {
            Unit p = u.team.get(j);
            if (Math.abs(j - i) != 1 || p.hp <= 0 || i < 0) continue;
            double a = p.hp / (double) p.maxHp;
            if (best == null || a < best.hp / (double) best.maxHp || (a == best.hp / (double) best.maxHp && p.slot < best.slot)) best = p;
        }
        return best;
    }

    /** Does an Ice Mage stand on the side u fights against? A creature she has chilled then keeps the lower of two dice. */
    public static boolean icy(Unit u) {
        if (u.opp == null) return false;
        for (Unit p : u.opp) if (p.style == UnitDef.Style.ICE && p.hp > 0) return true;
        return false;
    }

    /** The first Ice Mage in seat order who stands against u (whose ICE_LOSE is read), or null: the model's ice_mage. */
    public static Unit iceMage(Unit u) {
        if (u.opp == null) return null;
        for (Unit p : u.opp) if (p.style == UnitDef.Style.ICE && p.hp > 0) return p;
        return null;
    }

    /** Is u's Chill the Ice Mage's: the lower of two dice in place of a d4 off, and its action lost on a low die? */
    public static boolean iced(Unit u) {
        return u.chill > 0 && u.side == Unit.ENEMIES && icy(u);
    }

    /** Does a Crusader stand in tgt's rank, beside it (not tgt itself)? */
    public static boolean crusaderBeside(Unit tgt) {
        return crusaderBy(tgt) != null;
    }

    /** The first Crusader in seat order who stands in tgt's rank, beside it (not tgt itself), or null: the model's crusader_by. */
    public static Unit crusaderBy(Unit tgt) {
        if (tgt.team == null) return null;
        for (Unit p : tgt.team) if (p.style == UnitDef.Style.CRUSADER && p.hp > 0 && p != tgt && inFront(p) == inFront(tgt)) return p;
        return null;
    }

    /** (B1) Does a witch of its side, another unit than itself, chant for it (AURA 1 always, AURA 2 her told Chant)? */
    public static boolean chanted(Unit u) {
        if (u.team == null) return false;
        for (Unit x : u.team) if ((x.aura || x.chantLeft > 0) && x.hp > 0 && x != u) return true;
        return false;
    }

    /** (B1) CHIEF_WILD 2, Bloodrage: the Trork Chieftain swings wild only at or under his enrage share of health. */
    public static boolean bloodrage(Rules k, Unit u) {
        return k.CHIEF_WILD == 2 && u.side == Unit.ENEMIES && u.name.equals(Unit.CHIEFTAIN) && k.TRICKS != 0 && u.stage >= k.TRICKS_FROM
                && u.enrage > 0 && u.hp <= u.enrage * u.maxHp && !(k.FOES != 0 && dev.fragment.rpg.rules.foes.Tricks.kneels(u));      // (FOES) not on his knees
    }

    /** Whoever strikes the Berserker rolls two dice: while he is under BERSERK_AT of his health (or always, or never). */
    public static boolean wildAgainst(Rules k, Unit tgt) {
        return tgt.style == UnitDef.Style.BERSERKER && (Param.param(k, tgt, "BERSERK_BOTH") >= 1 || (Param.param(k, tgt, "BERSERK_BOTH") > 0
                && tgt.hp < Param.param(k, tgt, "BERSERK_AT") * tgt.maxHp));
    }

    /**
     * How att's move is rolled against tgt. Every reason for the higher die and every reason for the lower is counted,
     * and one of each cancels. The lower: the target Guards (or would, with guarding); an arrow or a spell loosed from
     * the front rank; the roller is Staggered; the Tank steps in; the roller is chilled by an Ice Mage. The higher:
     * wild swings, the attacker's or the target's; a Wolf in its pack; the Berserker's, his own and, while he is hurt,
     * against him; the Dawn Priest's Smite after a mend. A Crusader beside the target, and the blows the Juggernaut
     * has taken, raise the number a blow needs.
     */
    public static Terms rolled(Rules k, Unit att, Unit tgt, Skill s, boolean guarding) {
        Reach r = reach(k, att, s);
        boolean spell = r == Reach.SPELL;
        int number = spell ? tgt.ward : tgt.armour;
        if (r == Reach.ARROW && tgt.stands() == UnitDef.Rank.BACK && frontStands(tgt.team) && !shoots(att)) number += k.COVER;
        Unit crusader = !spell && tgt.side == Unit.PARTY ? crusaderBy(tgt) : null;
        if (crusader != null) number += (int) Param.param(k, crusader, "CRUSADE_COVER");
        if (!spell && tgt.style == UnitDef.Style.JUGGERNAUT && tgt.jugh > 0) number += (int) Param.param(k, tgt, "JUG_ARMOUR") * tgt.jugh;
        int mode = 0, off = 0;
        if (guarding || tgt.guard) mode--;
        if (r != Reach.MELEE && r != Reach.THROWN && inFront(att) && !s.omen) mode--;     // (B3) an Omen is no shot from the front rank
        if (att.stag) {
            mode--;
            off = k.STAGGER_OFF;
        }
        if (att.wild || bloodrage(k, att)) mode++;
        if (tgt.wild || bloodrage(k, tgt)) mode++;
        if (att.pack && mates(att)) mode++;
        if (shoots(att) && r == Reach.ARROW && (att.killdraw || att.steadied)) mode++;     // (R2) Kill Draw or Steady: the higher of two
        if (att.anthem) mode++;             // (S2) the Skald's Anthem: this unit's next roll keeps the higher of two
        if (stepsIn(k, att, tgt) != null) mode--;
        if (att.style == UnitDef.Style.BERSERKER) mode++;
        if (wildAgainst(k, tgt)) mode++;
        if (att.style == UnitDef.Style.DAWN && att.dawn && s.smite) mode++;
        boolean ice = iced(att);
        if (ice) mode--;
        if (k.GROWTH != 0) {                // (GROWTH) plates off and on, a phalanx; brave, wild, Clumsy, wary
            number = dev.fragment.rpg.rules.growth.Hooks.number(att, tgt, r, number);
            mode += dev.fragment.rpg.rules.growth.Hooks.reasons(att, tgt, s);
        }
        if (k.FOES != 0) mode += dev.fragment.rpg.rules.foes.Tricks.reasons(att, tgt, s, r);      // (FOES) a stare, a crowded rank, a stuck pick
        boolean chill = att.chill > 0 && !ice;
        int on = (tgt.buffet > 0 ? 1 : 0) + (att.side == Unit.ENEMIES && chanted(att) ? 1 : 0);     // a witch's chant: a d4 on (B1)
        int small = on == 0 ? (chill ? -1 : 0) : on == 1 ? (chill ? 2 : 1) : (chill ? 4 : 3);
        if (k.GROWTH != 0) small += 100 * dev.fragment.rpg.rules.growth.Hooks.standingDie(att);     // (GROWTH) a Rally's or a banner's die
        boolean rider = s.kw != null || (att.numbs && s.rend);
        int rneed = (spell && !s.omen) || !rider ? NO_RIDER : tgt.ward + k.RIDER - k.BONUS + (int) Param.sparam(att, s, "rider_off");
        return new Terms(spell, number - k.BONUS, rneed, Math.max(-1, Math.min(1, mode)), small, off);
    }

    private static final int[] D4_NONE = {0}, D4_ON = {1, 2, 3, 4}, D4_OFF = {-1, -2, -3, -4}, D4_BOTH = new int[16],
            D4_TWO = new int[16], D4_TWO_OFF = new int[64];

    static {
        int i = 0, j = 0, m = 0;
        for (int a = 1; a <= 4; a++) for (int b = 1; b <= 4; b++) {
            D4_BOTH[i++] = a - b;
            D4_TWO[j++] = a + b;                        // (B1) a Buffet's and a chant's d4 on
            for (int c = 1; c <= 4; c++) D4_TWO_OFF[m++] = a + b - c;       // ... and a Chill's off
        }
    }

    /** What the small dice of this code ({@link Terms#small}) may add up to, each way once. */
    public static int[] small(int code) {
        if (code > 4) {                     // (GROWTH) a die the band is lent, beside the others
            int sides = (code + 1) / 100;
            int[] base = small(code - 100 * sides), out = new int[base.length * sides];
            int i = 0;
            for (int a : base) for (int b = 1; b <= sides; b++) out[i++] = a + b;
            return out;
        }
        return switch (code) {
            case 0 -> D4_NONE;
            case 1 -> D4_ON;
            case -1 -> D4_OFF;
            case 2 -> D4_BOTH;
            case 3 -> D4_TWO;
            default -> D4_TWO_OFF;
        };
    }

    /**
     * The odds of one roll, counted face by face: a crit, a hit, a graze, a miss, that a blade's rider lands, a hit and
     * a graze whose die as it lies shows Rules.STAND or more (what puts a Zombie down for good), and a natural 20. frm:
     * the lowest die that is a crit when it hits. Do not change the array: it is kept.
     */
    public static double[] chances(Rules k, int need, int rneed, int mode, int small, boolean spell, int frm) {
        int lent = small > 4 ? (small + 1) / 100 : 0;       // (GROWTH) the sides of a die the band is lent
        long key = ((long) lent << 48) | ((long) frm << 40) | ((long) (need + 512) << 24) | ((long) (rneed == NO_RIDER ? 0 : rneed + 512) << 8)
                | ((mode + 1) << 5) | ((small - 100 * lent + 1) << 1) | (spell ? 1 : 0);
        double[] got = k.odds.get(key);
        if (got != null) return got;
        int[] d4 = small(small);
        int[] n = new int[4];
        int rider = 0, highHit = 0, highGraze = 0, top = 0, kept = 0;
        for (int a = 1; a <= 20; a++) {
            for (int b = 1; b <= (mode == 0 ? 1 : 20); b++) {
                int die = mode == 0 ? a : mode > 0 ? Math.max(a, b) : Math.min(a, b);
                kept++;
                for (int s : d4) {
                    int deg = degree(k, die, die + s, need, spell, frm);
                    n[deg]++;
                    if (die == 20) top++;
                    if (deg >= HIT && rneed != NO_RIDER && (deg == CRIT || die + s >= rneed)) rider++;
                    if (die >= k.STAND) {
                        if (deg == HIT) highHit++;
                        if (deg == GRAZE) highGraze++;
                    }
                }
            }
        }
        double tot = (double) (kept * d4.length);
        got = new double[]{n[CRIT] / tot, n[HIT] / tot, n[GRAZE] / tot, n[MISS] / tot, rider / tot, highHit / tot, highGraze / tot, top / tot};
        k.odds.put(key, got);
        return got;
    }

    /**
     * (C6) The chance that att's move on tgt is a hit or a crit whose die, as it lies, shows lo to hi: a paint row's faces
     * and its "when hit", for the simulated player (the model's hit_in).
     */
    public static double hitIn(Rules k, Unit att, Unit tgt, Skill s, int lo, int hi) {
        Terms t = rolled(k, att, tgt, s, false);
        int frm = critFrom(k, att, tgt), need = t.need + t.off;
        int[] d4 = small(t.small);
        int n = 0, kept = 0;
        for (int a = 1; a <= 20; a++) {
            for (int b = 1; b <= (t.mode == 0 ? 1 : 20); b++) {
                int die = t.mode == 0 ? a : t.mode > 0 ? Math.max(a, b) : Math.min(a, b);
                kept++;
                for (int x : d4) if (lo <= die && die <= hi && degree(k, die, die + x, need, t.spell, frm) >= HIT) n++;
            }
        }
        return n / (double) (kept * d4.length);
    }

    /**
     * (S2) The chance that a Verse turns att's roll on tgt from short to a hit (the model's refrain_chance): it lies 1 to
     * 4 short, a natural 1 that is no spell aside, and the d4 meets it. Counted face by face, as {@link #chances} counts.
     */
    public static double refrainChance(Rules k, Unit att, Unit tgt, Skill s) {
        Terms t = rolled(k, att, tgt, s, false);
        int frm = critFrom(k, att, tgt), need = t.need + t.off;
        long key = (1L << 62) | ((long) frm << 40) | ((long) (need + 512) << 24) | ((t.mode + 1) << 5) | ((t.small + 1) << 1) | (t.spell ? 1 : 0);
        double[] got = k.odds.get(key);
        if (got != null) return got[0];
        int[] d4 = small(t.small);
        double n = 0.0;
        int kept = 0;
        for (int a = 1; a <= 20; a++) {
            for (int b = 1; b <= (t.mode == 0 ? 1 : 20); b++) {
                int die = t.mode == 0 ? a : t.mode > 0 ? Math.max(a, b) : Math.min(a, b);
                kept++;
                for (int x : d4) {
                    int face = die + x, shortBy = need - face;
                    if (degree(k, die, face, need, t.spell, frm) < HIT && !(die == 1 && !t.spell) && shortBy >= 1 && shortBy <= 4) {
                        n += (5 - shortBy) / 4.0;
                    }
                }
            }
        }
        double v = n / (double) (kept * d4.length);
        k.odds.put(key, new double[]{v});
        return v;
    }

    /** (S2) The simulated player's Encore (the model's encore_pays): her pool empty, a mini-boss or a boss or three enemies standing. */
    public static boolean encorePays(Unit u, List<Unit> foes) {
        List<Unit> live = living(foes);
        boolean big = false;
        for (Unit f : live) big |= f.big;
        return u.verses <= 0 && !live.isEmpty() && (big || live.size() >= 3);
    }

    /**
     * (S3, the model's again_chances) The odds of one roll a Verse answers (REFRAIN 2): as {@link #chances}, but a roll
     * that misses or grazes is rolled again, one more d20, and the better of the die as it lies and the new one stands,
     * the small dice as drawn. The same eight odds, counted face by face.
     */
    public static double[] againChances(Rules k, int need, int rneed, int mode, int small, boolean spell, int frm) {
        return againChances(k, need, rneed, mode, small, spell, frm, GRAZE);
    }

    /**
     * (S4) The same with upto, the worst reading answered: GRAZE (a miss or a graze, S3's) or MISS (a miss alone: a Verse
     * held while her pool is not full under REFRAIN_GRAZE 1, or any under 0).
     */
    public static double[] againChances(Rules k, int need, int rneed, int mode, int small, boolean spell, int frm, int upto) {
        long key = (1L << 61) | (upto == MISS ? 1L << 62 : 0L) | ((long) frm << 40) | ((long) (need + 512) << 24) | ((long) (rneed == NO_RIDER ? 0 : rneed + 512) << 8)
                | ((mode + 1) << 5) | ((small + 1) << 1) | (spell ? 1 : 0);
        double[] got = k.odds.get(key);
        if (got != null) return got;
        int[] d4 = small(small);
        int[] n = new int[4];
        int rider = 0, highHit = 0, highGraze = 0, top = 0, kept = 0;
        for (int a = 1; a <= 20; a++) {
            for (int b = 1; b <= (mode == 0 ? 1 : 20); b++) {
                int first = mode == 0 ? a : mode > 0 ? Math.max(a, b) : Math.min(a, b);
                kept++;
                for (int s : d4) {
                    boolean failed = degree(k, first, first + s, need, spell, frm) <= upto;
                    for (int nd = 1; nd <= 20; nd++) {
                        int die = failed ? Math.max(first, nd) : first;
                        int deg = degree(k, die, die + s, need, spell, frm);
                        n[deg]++;
                        if (die == 20) top++;
                        if (deg >= HIT && rneed != NO_RIDER && (deg == CRIT || die + s >= rneed)) rider++;
                        if (die >= k.STAND) {
                            if (deg == HIT) highHit++;
                            if (deg == GRAZE) highGraze++;
                        }
                    }
                }
            }
        }
        double tot = (double) (kept * d4.length * 20);
        got = new double[]{n[CRIT] / tot, n[HIT] / tot, n[GRAZE] / tot, n[MISS] / tot, rider / tot, highHit / tot, highGraze / tot, top / tot};
        k.odds.put(key, got);
        return got;
    }

    /** (S3, the model's odds_again) The odds of att's move on tgt with a Verse answering it if it fails. */
    public static double[] oddsAgain(Rules k, Unit att, Unit tgt, Skill s) {
        return oddsAgain(k, att, tgt, s, GRAZE);
    }

    /** (S4) The same, a Verse answering it if it fails no worse than upto (MISS: if it misses). */
    public static double[] oddsAgain(Rules k, Unit att, Unit tgt, Skill s, int upto) {
        Terms t = rolled(k, att, tgt, s, false);
        return againChances(k, t.need + t.off, t.rneed == NO_RIDER ? NO_RIDER : t.rneed + t.off, t.mode, t.small, t.spell,
                critFrom(k, att, tgt), upto);
    }

    /** The same for a die whose crit is a natural 20 alone. */
    public static double[] chances(Rules k, int need, int rneed, int mode, int small, boolean spell) {
        return chances(k, need, rneed, mode, small, spell, 20);
    }

    /** The odds of att's move on tgt as it would be rolled now ({@link #chances}); a Stagger's 5 off is 5 more to meet. */
    public static double[] odds(Rules k, Unit att, Unit tgt, Skill s, boolean guarding) {
        double[] c = plainOdds(k, att, tgt, s, guarding);
        return k.FOES != 0 ? dev.fragment.rpg.rules.foes.Tricks.odds(k, att, tgt, s, c) : c;       // (FOES) on his knees a hit is a crit; mist takes a graze
    }

    private static double[] plainOdds(Rules k, Unit att, Unit tgt, Skill s, boolean guarding) {
        Terms t = rolled(k, att, tgt, s, guarding);
        if (k.GROWTH != 0) {                // (GROWTH) a die read another way than its number: counted by growth's reading
            double[] odd = dev.fragment.rpg.rules.growth.Hooks.odds(k, att, tgt, s, t);
            if (odd != null) return odd;
        }
        return chances(k, t.need + t.off, t.rneed == NO_RIDER ? NO_RIDER : t.rneed + t.off, t.mode, t.small, t.spell, critFrom(k, att, tgt, s));
    }

    /** The element of u's move (the model's elem): the skill's own; with Rules.ELEMENTS the Healer's Strike is light. */
    public static Skill.Element element(Rules k, Unit u, Skill s) {
        if (u != null && u.aegis != null && u.shield > 0 && u.aegis.brand != null) return u.aegis.brand;       // (GROWTH) stone fists
        if (k != null && k.ELEMENTS != 0 && s.strike && u != null && u.hero && u.name.equals("Healer")) return Skill.Element.LIGHT;
        return s.element;
    }

    /** With Rules.ELEMENTS (the model's weak_to): 1 the target is weak to this move's element, -1 it resists it, 0 neither. */
    public static int weakTo(Rules k, Unit att, Unit tgt, Skill s) {
        if (k == null || k.ELEMENTS == 0 || tgt == null) return 0;
        Skill.Element e = element(k, att, s);
        return e == null ? 0 : tgt.weak.contains(e) ? 1 : tgt.resist.contains(e) ? -1 : 0;
    }

    /** What a full hit does: Power or Magic times the move. Nothing is taken off for Armour or Ward. */
    public static double damage(Rules k, Unit att, Unit tgt, Skill s) {
        double stat = s.magic ? att.magic : att.power;
        if (s.strike && bolt(k, att)) stat = k.STRIKE_MAGIC * att.magic;
        double[] mult = Param.sparts(att, s, "mult");     // the skill's mult as att uses it: its base, then its muls
        double raw = stat * mult[0];
        if (mult[1] != 1.0) raw *= mult[1];
        double taken = Param.ustat(tgt, "taken", 0.0);   // a share less damage taken
        if (taken != 0) raw *= 1.0 - taken;
        if (att.rally > 0) raw *= k.RALLY;
        if (s.payoff != null && tgt.has(s.payoff)) raw *= k.PAYOFF;
        raw *= att.out * tgt.inn;
        if (tgt.coverT > 0) raw *= 1.0 - tgt.cover;
        if (tgt.guard) raw *= k.GUARD_CUT;
        if (tgt.brittle && s.blunt) raw *= k.BLUNT;
        if (att.style == UnitDef.Style.BERSERKER && att.hp < Param.param(k, att, "BERSERK_AT") * att.maxHp) raw *= Param.param(k, att, "BERSERK");
        if (k.GROWTH != 0 && att.side == Unit.PARTY) raw *= dev.fragment.rpg.rules.growth.Hooks.swelled(att, s);     // (GROWTH) for each of a count
        if (k.FOES != 0) raw *= dev.fragment.rpg.rules.foes.Tricks.factor(att, tgt);             // (FOES) a door, iron, stone
        if (att.topcut >= 0) raw *= att.topcut;             // a toppled big enemy's next move (E3)
        if (k.CARDS != 0 && tgt.side == Unit.PARTY && tgt.team != null) {     // (C3) Anchor: a guarding holder's weakest neighbour takes less
            for (Unit h : tgt.team) {
                if (h.guard && h.hp > 0 && Param.param(k, h, "ANCHOR") != 0 && beside(h) == tgt) raw *= 1.0 - Param.param(k, h, "ANCHOR");
            }
        }
        if (k.ELEMENTS != 0 && tgt.resist.contains(element(k, att, s))) raw *= k.RESIST_DMG;     // a resisted element (E2)
        if (k.ELEMENTS != 0 && !tgt.weak.isEmpty() && tgt.weak.contains(element(k, att, s))) raw *= k.WEAK_DMG;  // a weakness (the second draft)
        return raw;
    }

    /**
     * Does the target sidestep a blow of this damage? One that would take Rules.SIDE_AT of its health or more, past any
     * shield, while it has a sidestep left.
     */
    public static boolean sidesteps(Rules k, Unit tgt, double dmg) {
        return tgt.sides > 0 && dmg - tgt.shield >= k.SIDE_AT * tgt.maxHp;
    }

    /** What the move does to the target on average, as it would be rolled now; with guarding, if the target Guarded first. */
    public static double expect(Rules k, Unit att, Unit tgt, Skill s, boolean guarding) {
        double[] c = odds(k, att, tgt, s, guarding);
        double cut = guarding && !tgt.guard ? k.GUARD_CUT : 1.0;
        if (s.omen && k.OMEN_GUARD != 0 && tgt.side == Unit.PARTY && (guarding || tgt.guard)) {   // (B4) it only grazes a Guard
            return damage(k, att, tgt, s) * cut * k.GRAZE_DMG * (c[0] + c[1] + c[2]);
        }
        double crit = critMean(k, att, c);
        boolean gs = k.GUARD_SIDE != 0 && tgt.side == Unit.PARTY && (guarding || tgt.guard) && !tgt.guardSided;
        if (tgt.sides <= 0 && !gs) return damage(k, att, tgt, s) * cut * (c[0] * crit + c[1] + c[2] * k.GRAZE_DMG);
        double full = damage(k, att, tgt, s) * cut, g = k.GRAZE_DMG;        // a blow big enough is sidestepped: it grazes
        return full * (c[0] * (stepsOut(k, tgt, full * crit, gs) ? g : crit) + c[1] * (stepsOut(k, tgt, full, gs) ? g : 1.0) + c[2] * g);
    }

    private static boolean stepsOut(Rules k, Unit tgt, double dmg, boolean gs) {
        return (gs || tgt.sides > 0) && dmg - tgt.shield >= k.SIDE_AT * tgt.maxHp;
    }

    /** GUARD_SIDE: a guarding party member's first blow that would take SIDE_AT of its health grazes, at no cost. */
    public static boolean guardSteps(Rules k, Unit tgt, double dmg) {
        return k.GUARD_SIDE != 0 && tgt.side == Unit.PARTY && tgt.guard && !tgt.guardSided && dmg - tgt.shield >= k.SIDE_AT * tgt.maxHp;
    }

    /** A Zombie brought to 0 stands at 1, unless the blow was fire, light, a crit, or its die showed Rules.STAND or more. */
    public static boolean staysDown(Rules k, Unit tgt, Skill s, int deg, int kept) {
        return !tgt.stands || deg == CRIT || kept >= k.STAND || s.element == Skill.Element.FIRE || s.element == Skill.Element.LIGHT
                || tgt.dazzle > 0;
    }

    /** Does the move's keyword land with this roll? A sure one lands with any blow that lands. */
    public static boolean kwLands(Skill s, boolean spell, int deg, int face, int rneed) {
        return kwLands(null, s, spell, deg, face, rneed);
    }

    /** kwLands with the chance as att uses the skill (the model's kw_lands with att). */
    public static boolean kwLands(Unit att, Skill s, boolean spell, int deg, int face, int rneed) {
        return kwLands(null, att, null, s, spell, deg, face, rneed);
    }

    /**
     * The model's kw_lands with att and tgt: with Rules.ELEMENTS a rider on a weakness lands with any blow that lands, as
     * a sure one does; a resisted element's rider never lands only in the first draft (Rules.RESIST_RIDER).
     */
    public static boolean kwLands(Rules k, Unit att, Unit tgt, Skill s, boolean spell, int deg, int face, int rneed) {
        int w = weakTo(k, att, tgt, s);
        if (w < 0 && k.RESIST_RIDER != 0) return false;
        if (w > 0 || Param.sparam(att, s, "chance") >= 1.0) return deg > MISS;
        if (deg < HIT && !(deg == GRAZE && Param.sparam(att, s, "graze_kw") != 0)) return false;
        return (spell && !s.omen) || deg == CRIT || face >= rneed;
    }
}
