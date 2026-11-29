package dev.fragment.rpg.sim;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;

/**
 * The simulator's player, a port of the model's choose_action: it reads the enemies' shown moves, then takes the action
 * worth the most by a handful of plain guesses. It sips a potion under QUICK_BELOW of its health, and on a share SLIP of
 * its turns it slips: a Strike on a random enemy, whatever was best. A test helper, never game code: the numbers in
 * here (0.8, 1.2, 2.5 ...) are the model's guesses about what a move is worth, not rules.
 *
 * <p>Sums go through {@link Stats#sum} and every product keeps the model's order, so that two options the model sees as
 * a tie are a tie here too.
 */
public final class SimPlayer implements Player {
    private final Rules k;
    private final RulesData data;

    public SimPlayer(Rules k, RulesData data) {
        this.k = k;
        this.data = data;
    }

    @Override
    public boolean sip(Fight f, Unit u) {
        return f.supplies.potions > 0 && u.hp < k.QUICK_BELOW * u.maxHp;
    }

    /** The best action, then the slip: one draw for whether, and on a slip one more for the enemy it Strikes. */
    @Override
    public Order order(Fight f, Unit u) {
        Order best = choose(f, u);
        if (k.SLIP > 0 && f.rng.unit() < k.SLIP) {
            List<Unit> live = Fight.living(f.foes);
            return Order.skill(data.strike(), live.get(f.rng.pick(live.size())));
        }
        return best;
    }

    /** Between fights the weakest member drinks while under DRINK_BELOW of its health and more than DRINK_KEEP are left. */
    @Override
    public void rest(Run run) {
        while (run.supplies.potions > k.DRINK_KEEP) {
            Unit p = Fight.weakest(run.party);
            if (p.hp >= k.DRINK_BELOW * p.maxHp) break;
            run.drink(p);
        }
    }

    /** What the member would do if it never slipped. */
    public Order choose(Fight f, Unit u) {
        List<Unit> party = f.party, foes = f.foes;
        List<Unit> allies = Fight.living(party), live = Fight.living(foes);
        int n = party.size();
        // the damage each party member can expect from the moves the enemies have shown: in all, and from moves aimed at it
        double[] inc = new double[n], one = new double[n];
        for (Unit e : foes) {
            if (e.hp <= 0 || e.stag) continue;
            for (Intent it : e.intents) {
                Skill s = it.skill;
                if (s.kind != Skill.Kind.ATTACK) continue;
                if (s.target == Skill.Target.ALL) {
                    for (Unit p : party) if (p.hp > 0) inc[p.slot] += Stats.expect(k, e, p, s);
                } else if (it.target != null && it.target.hp > 0) {
                    double x = Stats.expect(k, e, it.target, s);
                    inc[it.target.slot] += x;
                    one[it.target.slot] += x;
                }
            }
        }
        double mine = inc[u.slot];
        double[] val = new double[u.kit.size() + 2];
        Order[] ord = new Order[val.length];
        int count = 0;
        double[] tmp = new double[Math.max(n, foes.size())];
        double bestLocked = 0.0, lockedCost = 0.0;
        int strikeAt = -1;
        List<Skill> kit = new ArrayList<>(u.kit);
        if (u.sig != null && u.sigc >= 100) kit.add(u.sig);
        for (Skill s : kit) {
            double v = 0.0;
            Unit tgt = null;
            int m = 0;
            switch (s.kind) {
                case ATTACK -> {
                    if (s.target == Skill.Target.ALL) {
                        for (Unit e : live) tmp[m++] = attackValue(u, e, s);
                        v = Stats.sum(tmp, m);
                    } else {
                        for (Unit e : live) {
                            double x = attackValue(u, e, s);
                            if (tgt == null || x > v) {
                                v = x;
                                tgt = e;
                            }
                        }
                    }
                }
                case HEAL -> {
                    double amt = u.magic * s.mult;
                    if (s.target == Skill.Target.ALLIES) {
                        for (Unit p : allies) tmp[m++] = worth(p, amt, inc);
                        v = Stats.sum(tmp, m);
                    } else {
                        for (Unit p : allies) {
                            double x = worth(p, amt, inc);
                            if (tgt == null || x > v) {
                                v = x;
                                tgt = p;
                            }
                        }
                    }
                }
                case SHIELD -> {
                    double amt = u.magic * s.mult;
                    for (Unit p : allies) {
                        double x = p.shield == 0 ? Math.min(amt, inc[p.slot]) * (doomed(p, inc) ? 2.0 : 1.0) : 0.0;
                        if (tgt == null || x > v) {
                            v = x;
                            tgt = p;
                        }
                    }
                }
                case BULWARK -> v = u.shield == 0 ? Math.min(s.mult * u.maxHp, mine) * (doomed(u, inc) ? 2.0 : 1.0) : 0.0;
                case TAUNT -> {
                    if (u.taunt == 0) {
                        for (Unit p : allies) if (p != u) tmp[m++] = one[p.slot] * (doomed(p, inc) ? 2.0 : 0.6);
                        v = Stats.sum(tmp, m) * 0.7;
                    }
                }
                case COVER -> {
                    boolean covered = false;
                    for (Unit p : allies) covered |= p.coverT > 0;
                    v = !covered ? Stats.sum(inc, n) * s.mult * 1.5 : 0.0;
                }
                case BASTION -> v = Stats.sum(inc, n) * s.mult * 1.5;
                case RALLY -> {
                    boolean rallied = false;
                    for (Unit p : allies) rallied |= p.rally > 0;
                    int left = 0;
                    for (Unit e : live) left += e.hp;
                    if (!rallied && left > 40) {
                        for (Unit p : allies) tmp[m++] = 1.2 * Math.max(p.power, p.magic);
                        v = 0.2 * s.turns * Stats.sum(tmp, m);
                    }
                }
                case REVIVE -> {
                    for (Unit p : party) if (p.hp <= 0) tmp[m++] = 0.6 * p.maxHp;
                    double down = Stats.sum(tmp, m);
                    m = 0;
                    for (Unit p : allies) tmp[m++] = Math.min(u.magic * s.mult, p.maxHp - p.hp) * 0.8;
                    v = down + Stats.sum(tmp, m);
                }
            }
            if (s.cost <= u.mana) {
                if (s.strike) strikeAt = count;
                val[count] = v;
                ord[count++] = Order.skill(s, tgt);
            } else if (v > bestLocked) {        // the best skill it cannot pay for yet
                bestLocked = v;
                lockedCost = s.cost;
            }
        }
        double shortBy = lockedCost - u.mana - u.flow;      // what next turn's Flow alone leaves missing
        if (mine > 0) {
            val[count] = mine * k.GUARD_CUT * (doomed(u, inc) && mine * k.GUARD_CUT < u.hp + u.shield ? 2.5 : 0.5)
                    + gain(k.GUARD_FLOW * u.flow, bestLocked, shortBy);
            ord[count++] = Order.guard();
        }
        if (strikeAt >= 0) val[strikeAt] += gain(k.STRIKE_FLOW * u.flow, bestLocked, shortBy);
        int best = 0;
        for (int i = 1; i < count; i++) if (val[i] > val[best]) best = i;       // the earlier option on a tie
        return ord[best];
    }

    /** What mana gained now is worth: a share of the skill it brings into reach. */
    private static double gain(double g, double bestLocked, double shortBy) {
        return shortBy > 0 && g > 0 ? 0.5 * bestLocked * Math.min(1.0, g / shortBy) : 0.0;
    }

    private static boolean doomed(Unit p, double[] inc) {
        return inc[p.slot] >= p.hp + p.shield;
    }

    private static double worth(Unit p, double amt, double[] inc) {
        return Math.min(amt, p.maxHp - p.hp) * (doomed(p, inc) ? 2.5 : p.hp < 0.5 * p.maxHp ? 1.2 : 0.5);
    }

    private double attackValue(Unit u, Unit f, Skill s) {
        double e = Stats.expect(k, u, f, s);
        double v = Math.min(e, f.hp + f.shield);
        if (e >= f.hp + f.shield) v += 0.8 * f.power;           // a kill takes its hits out of the round
        if (s.kw != null) {
            double ch = Stats.kwChance(k, u, f, s);
            if (s.kw == Skill.Keyword.STAGGER && f.steady == 0 && !f.stag) {
                v += ch * 1.2 * f.power;
            } else if (s.kw == Skill.Keyword.BURN && f.burnT == 0) {
                v += ch * Math.min(f.hp, k.BURN_MULT * u.magic * s.turns);
            } else if (s.kw == Skill.Keyword.CHILL && f.chill == 0) {
                v += ch * 2.0;
                v += ch * s.turns * (1.0 - k.CHILL_OUT) * Math.max(f.power, f.magic) * f.acts();
            } else if (s.kw == Skill.Keyword.BUFFET && f.buffet == 0) {
                v += ch * Math.min(f.hp, s.turns * 2.0 * k.BUFFET_CUT * 0.5 * (f.guardStat + f.ward));
            }
        }
        return v * (f.def.heals ? 1.15 : 1.0);
    }
}
