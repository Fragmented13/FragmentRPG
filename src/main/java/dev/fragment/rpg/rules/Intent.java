package dev.fragment.rpg.rules;

import java.util.List;

/** A move an enemy has shown, and how enemies choose their moves and targets. */
public final class Intent {
    public final Skill skill;
    /** Who a single-target attack is aimed at. Null for a move on several, or on the enemy's own side. A Taunt changes it. */
    public Unit target;

    /**
     * (B1) An Omen shown: told is true while it has its wind-up state (the model's omen_state entry); pips: the Brace pips
     * left, brace: the pips it was shown with (0: no pips, a Stagger alone breaks it), wind: the turns of wind-up left,
     * broken: pips or a Stagger broke it, and on its maker's turn it does nothing.
     */
    public boolean told, broken;
    public int pips, brace, wind;

    public Intent(Skill skill, Unit target) {
        this.skill = skill;
        this.target = target;
        if (skill.omen && !skill.firm()) tell();       // (FOES) a firm one cannot be broken
    }

    /** Shown with its wind-up and its Brace pips (the model's choose_intent and Bloat). */
    void tell() {
        told = true;
        broken = false;
        pips = brace = skill.brace;
        wind = skill.wind;
    }

    /** For the checks: an Omen shown with this many pips left (the model's checks set omen_state by hand). */
    public static Intent omen(Skill s, Unit target, int pips) {
        Intent it = new Intent(s, target);
        it.pips = pips;
        return it;
    }

    /** (B1) Is it an Omen still winding (shown, not broken)? */
    public boolean winding() {
        return told && !broken;
    }

    /** (B1) The first of e's shown moves that is an Omen still winding, or null (the model's omen_of). */
    public static Intent omenOf(Unit e) {
        for (Intent it : e.intents) if (it.winding()) return it;
        return null;
    }

    /** (B1) e's shown moves the simulated player reads: a broken Omen is no longer a threat (the model's live_intents). */
    public static List<Intent> live(Unit e) {
        if (e.field != null) return dev.fragment.rpg.rules.growth.Hooks.will(e);       // (GROWTH) nor one its next action will not come to
        boolean any = false;
        for (Intent it : e.intents) any |= it.told && it.broken;
        if (!any) return e.intents;
        List<Intent> out = new java.util.ArrayList<>();
        for (Intent it : e.intents) if (!(it.told && it.broken)) out.add(it);
        return out;
    }

    /**
     * The enemy's next move: one draw among the moves on its list right now, then the target (one more draw, unless a
     * Taunt or the move's aim decides it).
     */
    public static Intent choose(Rules k, RulesData data, Unit e, List<Unit> party, List<Unit> foes, Rng rng) {
        if (e.burstDue) {                   // (B4) Bloat filled: this showing is Burst, told a whole round ahead; no draw
            e.burstDue = false;
            return new Intent(data.skill(BURST), null);
        }
        if (k.FOES != 0) {                  // (FOES) a creature with a trick has its own rhythm; null: it chooses as below
            Intent own = dev.fragment.rpg.rules.foes.Tricks.shows(e, party, foes, rng);
            if (own != null) return own;
        }
        List<UnitDef.Move> ai = e.def.ai;
        if (k.EARTHSPLIT != 0 && e.name.equals(Unit.CHIEFTAIN) || k.AURA == 2 && e.name.equals(Unit.WITCH)) {
            ai = new java.util.ArrayList<>(ai);         // (B1) the moves outside the creature's own list, weight 1, at its end
            if (k.EARTHSPLIT != 0 && e.name.equals(Unit.CHIEFTAIN)) ai.add(new UnitDef.Move(data.skill(EARTHSPLITTER), 1, UnitDef.When.ALWAYS));
            if (k.AURA == 2 && e.name.equals(Unit.WITCH)) ai.add(new UnitDef.Move(data.skill(CHANT), 1, UnitDef.When.LATE));
        }
        boolean rend2 = k.NUMB_ANY != 0 && e.name.equals(Unit.GHOUL);     // (B1) Rend weighs 2 of 4
        UnitDef.Move[] opts = new UnitDef.Move[ai.size()];
        double[] weights = new double[ai.size()];
        int n = 0;
        for (UnitDef.Move m : ai) {
            double w = rend2 && m.skill.rend ? 2 : m.weight;
            if (m.when == UnitDef.When.HURT && !anyHurt(k, foes)) continue;
            if (m.when == UnitDef.When.ONCE && e.once) continue;
            if (m.when == UnitDef.When.LATE && e.stage < k.VOLLEY_FROM) continue;
            if (m.when == UnitDef.When.POUNCE) {
                if (!e.pounces) continue;
                w = k.POUNCE;
            }
            opts[n] = m;
            weights[n++] = w;
        }
        UnitDef.Move m = opts[rng.pick(weights, n)];
        if (m.when == UnitDef.When.ONCE) e.once = true;
        Skill s = m.skill;
        Unit tgt = s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE ? pickTarget(k, e, s, party, rng) : null;
        return new Intent(s, tgt);
    }

    /** (B1) The moves B1 adds to a creature's list, by name, and the Brute's Omen. */
    public static final String EARTHSPLITTER = "Earthsplitter", CHANT = "Chant", BURST = "Burst";

    private static boolean anyHurt(Rules k, List<Unit> foes) {
        for (Unit f : foes) if (f.hp > 0 && f.hp < k.HURT_BELOW * f.maxHp) return true;
        return false;
    }

    /**
     * Whoever Taunts. Otherwise the move's reach decides the rank: a blow goes for the front, an enemy with range (and
     * a leap) for the back rank while there is one. Within the rank the move keeps its own aim: the member with the
     * lowest share of health, or one draw by Threat, counted double for anyone Guarding. Null if nobody stands.
     */
    public static Unit pickTarget(Rules k, Unit e, Skill s, List<Unit> party, Rng rng) {
        return pickTarget(k, e, s, party, rng, false);
    }

    /** ... acting: it is aimed as it acts, not as it is shown ({@link #spread}). */
    public static Unit pickTarget(Rules k, Unit e, Skill s, List<Unit> party, Rng rng, boolean acting) {
        List<Unit> alive = Dice.living(party);
        if (alive.isEmpty()) return null;
        boolean foggy = k.things() && dev.fragment.rpg.rules.growth.Hooks.fog(e);        // (THINGS)
        for (Unit p : alive) if (p.taunt > 0 && (!foggy || Dice.inFront(p))) return p;
        if (k.GROWTH != 0) {                // (GROWTH) who is veiled or away is not aimed at
            party = dev.fragment.rpg.rules.growth.Hooks.seen(party);
            alive = Dice.living(party);
        }
        List<Unit> pool;
        if (!foggy && (s.leap || Dice.reach(k, e, s) != Dice.Reach.MELEE)) {
            pool = Dice.back(party);
            if (pool.isEmpty()) pool = s.leap ? Dice.front(party) : alive;
        } else {
            pool = Dice.front(party);
        }
        pool = spread(k, e, pool, acting);
        if (s.aimWeak) return Dice.weakest(pool);
        double[] weights = new double[pool.size()];
        for (int i = 0; i < weights.length; i++) {
            Unit p = pool.get(i);
            weights[i] = p.threat * (p.guard ? 2.0 : 1.0);
        }
        return pool.get(rng.pick(weights, weights.length));
    }

    /**
     * (Rules.AIM_SPREAD) The pool without whom e's move before this one goes at, while anybody else is in it; for a move that is aimed
     * anew as it acts, without whom the next one shows as well.
     */
    public static List<Unit> spread(Rules k, Unit e, List<Unit> pool, boolean acting) {
        if (k.AIM_SPREAD == 0) return pool;
        Unit first = null, last = null;
        for (Intent it : e.intents) {
            if (it.target == null) continue;
            if (first == null) first = it.target;
            last = it.target;
        }
        if (acting) return without(without(pool, e.aimed), first);
        return without(pool, last != null ? last : e.aimed);
    }

    private static List<Unit> without(List<Unit> pool, Unit x) {
        if (x == null || !pool.contains(x) || pool.size() == 1) return pool;
        List<Unit> out = new java.util.ArrayList<>(pool);
        out.remove(x);
        return out;
    }
}
