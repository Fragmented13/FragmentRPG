package dev.fragment.rpg.rules;

import java.util.List;

/** A move an enemy has shown, and how enemies choose their moves and targets. */
public final class Intent {
    public final Skill skill;
    /** Who a single-target attack is aimed at. Null for a move on everyone, or on the enemy's own side. A Taunt changes it. */
    public Unit target;

    Intent(Skill skill, Unit target) {
        this.skill = skill;
        this.target = target;
    }

    /**
     * The enemy's next move: one draw among the moves on its list right now, then the target (one more draw, unless a
     * Taunt or the move's aim decides it).
     */
    static Intent choose(Rules k, Unit e, List<Unit> party, List<Unit> foes, Rng rng) {
        List<UnitDef.Move> ai = e.def.ai;
        UnitDef.Move[] opts = new UnitDef.Move[ai.size()];
        double[] weights = new double[ai.size()];
        int n = 0;
        for (UnitDef.Move m : ai) {
            if (m.when == UnitDef.When.HURT && !anyHurt(k, foes)) continue;
            if (m.when == UnitDef.When.ONCE && e.once) continue;
            opts[n] = m;
            weights[n++] = m.weight;
        }
        UnitDef.Move m = opts[rng.pick(weights, n)];
        if (m.when == UnitDef.When.ONCE) e.once = true;
        Skill s = m.skill;
        Unit tgt = s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE ? pickTarget(e, s, party, rng) : null;
        return new Intent(s, tgt);
    }

    private static boolean anyHurt(Rules k, List<Unit> foes) {
        for (Unit f : foes) if (f.hp > 0 && f.hp < k.HURT_BELOW * f.maxHp) return true;
        return false;
    }

    /**
     * Whoever Taunts. Otherwise, for a move that aims at the weak, the party member with the lowest share of health.
     * Otherwise one draw by Threat, counted double for anyone Guarding. Null if nobody stands.
     */
    static Unit pickTarget(Unit e, Skill s, List<Unit> party, Rng rng) {
        List<Unit> alive = Fight.living(party);
        if (alive.isEmpty()) return null;
        for (Unit p : alive) if (p.taunt > 0) return p;
        if (s.aimWeak) return Fight.weakest(alive);
        double[] weights = new double[alive.size()];
        for (int i = 0; i < weights.length; i++) {
            Unit p = alive.get(i);
            weights[i] = p.threat * (p.guard ? 2.0 : 1.0);
        }
        return alive.get(rng.pick(weights, weights.length));
    }
}
