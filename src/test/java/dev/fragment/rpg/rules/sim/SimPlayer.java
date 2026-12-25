package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.Cards;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Player;
import dev.fragment.rpg.rules.React;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricks;

import java.util.ArrayList;
import java.util.List;

/**
 * The simulator's player, a port of the model's (rules/rules_d20.py: choose_action, the flips in attack and daybreak,
 * the quick actions in act, onrush, pick_door, rest and the drinking in run). It reads the enemies' shown moves and
 * the odds of the die, then takes the action worth the most by a handful of plain guesses; on a share SLIP of its
 * actions it slips: a Strike on a random enemy in reach, whatever was best. A test helper, never game code: the
 * numbers in here (0.8, 0.65, 2.5 ...) are the model's guesses about what a move is worth, not rules.
 *
 * <p>Sums go through {@link Stats#sum} where the model uses Python's sum(), and every product keeps the model's
 * order, so that two options the model sees as a tie are a tie here too.
 */
public final class SimPlayer implements Player {
    /** What the member would do if it never slipped. */
    public static final class Choice {
        public final Order order;
        /** The first unit the action is aimed at: the one target, or the first of the rank an attack on several covers. */
        public final Unit first;

        Choice(Order order, Unit first) {
            this.order = order;
            this.first = first;
        }
    }

    private record Blow(double v, double kill, boolean spell, double[] c) { }

    private final Rules k;
    private final RulesData data;

    /** The run's first question: the class it plays alone (the game's default, the Mage). */
    public String heroClass() {
        return "Mage";
    }

    /** The run's first question: who walks with a hero alone, a cell of Road.COMPANIONS (the first: Bear, Wolf, Owl). */
    public int companions() {
        return 0;
    }

    public SimPlayer(Rules k, RulesData data) {
        this.k = k;
        this.data = data;
        growth = k.grows() ? new dev.fragment.rpg.rules.growth.Weigh(k, data) : null;
    }

    /** (GROWTH) A hero's side of growth: its moves weighed, its quick moves, its picks between the fights. Null while Rules.GROWTH is 0. */
    private final dev.fragment.rpg.rules.growth.Weigh growth;

    private boolean grown(Unit u) {
        return growth != null && u.hero && u.grown != null;
    }

    @Override
    public Order quickMove(Fight f, Unit u) {
        return grown(u) ? growth.quick(f, u) : null;
    }

    @Override
    public int card(Run run, dev.fragment.rpg.rules.growth.Picks.Offer offer) {
        return growth.card(run, offer);
    }

    @Override
    public Form form(Run run, dev.fragment.rpg.rules.growth.Picks.Evolving e) {
        return growth.form(run, e);
    }

    /** Grit under GRIT_BELOW of his health; else a potion under QUICK_BELOW; else Draw Deep under DRAW_BELOW of her mana. */
    @Override
    public Quick quick(Fight f, Unit u) {
        if (u.classPower == UnitDef.Power.GRIT && u.uses > 0 && k.GRIT > 0 && u.hp < Param.param(k, u, "GRIT_BELOW") * u.maxHp) return Quick.POWER;
        if (f.supplies.potions > 0 && u.hp < k.QUICK_BELOW * u.maxHp && u.top() - u.hp >= 0.5 * k.POTION * u.maxHp) return Quick.POTION;
        if (k.things() && grown(u) && !f.supplies.belt.isEmpty() && (pour = growth.reachesFor(f, u)) != null) return Quick.BOTTLE;       // (THINGS) or another bottle of the belt
        if (u.classPower == UnitDef.Power.DRAW_DEEP && u.uses > 0 && k.DRAW > 0 && u.mana < Param.param(k, u, "DRAW_BELOW") * u.maxMana) return Quick.POWER;
        if (u.classPower == UnitDef.Power.ENCORE && u.uses > 0
                && (k.REFRAIN == 2 ? encorePays(u, f.foes, f.party) : Dice.encorePays(u, f.foes))) return Quick.POWER;      // (S2, S3)
        return Quick.NONE;
    }

    private Pour pour;

    @Override
    public Pour bottle(Fight f, Unit u) {
        return pour;
    }

    /** The best action, then the slip: one draw for whether, and on a slip one more for the enemy it Strikes ((THINGS) with nothing loaded the turn is gone, and it is loaded again). */
    @Override
    public Order order(Fight f, Unit u) {
        Order o = grown(u) ? growth.choose(f, u).order() : choose(f, u).order;
        if (k.SLIP > 0 && f.rng.unit() < k.SLIP) {
            List<Unit> pool = Dice.cands(k, u, data.strike(), f.foes);
            o = Order.skill(grown(u) ? u.kit.get(0) : data.strike(), pool.get(f.rng.pick(pool.size())));
            if (grown(u) && !growth.free(u)) o = Order.guard();
        }
        // (R2) the Ranger's Steady, as the model's act() takes it: quick, on the shot it makes the higher of two
        if (o.kind == Order.Kind.SKILL && o.skill.kind == Skill.Kind.ATTACK && u.classPower == UnitDef.Power.STEADY && u.uses > 0
                && f.quickLeft()) {
            Unit first = o.skill.target == Skill.Target.ALL ? f.area(u, o.skill, o.target).get(0) : o.target;
            if (Dice.steadyPays(k, u, o.skill, first)) o = o.steadied();
        }
        return o;
    }

    /** What a roll is worth to it: the damage that counts, and a kill above all. */
    private static double worth(List<Roll.Reading> out) {
        double[] xs = new double[out.size()];
        for (int i = 0; i < xs.length; i++) {
            Roll.Reading o = out.get(i);
            xs[i] = Math.min(o.damage, o.target.hp + o.target.shield) + (o.kills ? 1000.0 : 0.0);
        }
        return Stats.sum(xs, xs.length);
    }

    private static int held(List<Roll.Reading> out) {
        int n = 0;
        for (Roll.Reading o : out) if (o.degree >= Dice.HIT) n++;
        return n;
    }

    /**
     * It turns a die over when that kills, or wins FLIP_GAIN of the move's full damage on a skill it paid for or its
     * Signature; for a Daybreak, when one more creature is held.
     */
    @Override
    public int flip(Fight f, Roll roll) {
        if (growth != null) return growth.flip(roll);
        int best = -1;
        if (roll.holds()) {
            int base = held(roll.readings), bestGain = 0;
            for (int i = 0; i < roll.dice.length; i++) {
                int gain = held(roll.read(k, roll.alt(i))) - base;
                if (gain >= 1 && (best < 0 || gain > bestGain)) {
                    best = i;
                    bestGain = gain;
                }
            }
            return best;
        }
        Unit att = roll.actor;
        Skill s = roll.skill;
        double base = worth(roll.readings), bestGain = 0.0;
        double full = Dice.damage(k, att, roll.targets.get(0), s);
        for (int i = 0; i < roll.dice.length; i++) {
            double gain = worth(roll.read(k, roll.alt(i))) - base;
            boolean kills = gain >= 1000.0;
            if ((kills || (gain >= k.FLIP_GAIN * full && (Param.sparam(att, s, "cost") > 0 || s == att.sig))) && (best < 0 || gain > bestGain)) {
                best = i;
                bestGain = gain;
            }
        }
        return best;
    }

    /**
     * The Warrior's Onrush, declared as his turn starts and judged by the action he would take: once a fight, on a blow
     * that is likely to kill or on a skill he pays for; at a mini-boss or a boss, as often as he has it.
     */
    @Override
    public boolean onrush(Fight f, Unit u) {
        if (grown(u)) return growth.onrush(f, u);
        List<Unit> live = Dice.living(f.foes);
        if (live.isEmpty() || (u.surged && !anyBig(live))) return false;
        Choice c = choose(f, u);
        Order o = c.order;
        if (o.kind != Order.Kind.SKILL || o.skill.kind != Skill.Kind.ATTACK) return false;
        if (Param.sparam(u, o.skill, "cost") > 0 || o.skill == u.sig) return true;
        return blow(u, c.first, o.skill).kill >= 0.5;
    }

    /** A shrine when hurt, a treasure when there is room for a potion, an elite when the party is whole and can carry the food. */
    @Override
    public Run.Door door(Run run, Run.Door a, Run.Door b) {
        return want(run, a) >= want(run, b) ? a : b;
    }

    private double want(Run run, Run.Door d) {
        double sh = Run.share(run.party);
        boolean down = anyDown(run.party);
        return switch (d) {
            case SHRINE -> sh < 0.9 ? 3.0 : 1.5;
            case TREASURE -> run.supplies.potions < k.POTIONS_MAX ? 2.0 : 1.0;
            case ELITE -> sh >= 0.75 && !down && run.supplies.food < k.FOOD_MAX ? 2.5 : -1.0;
            case TRAP -> sh >= 0.6 && !down ? 1.2 : 0.5;
            case PLAIN -> 1.0;
        };
    }

    /** After a stage: camp, breather or on. It keeps P_KEEP food back for the camp before the next mini-boss or boss. */
    @Override
    public Run.Rest rest(Run run) {
        double sh = Run.share(run.party);
        boolean down = anyDown(run.party);
        boolean big = run.ahead().kind != Stage.Kind.NORMAL;
        boolean want = down || sh < k.P_CAMP || (big && sh < k.P_BIG);
        int keep = big || down || sh < k.P_DIRE ? 0 : k.P_KEEP;
        if (want && run.supplies.food > keep) return Run.Rest.CAMP;
        if (k.BREATHER != 0 && !run.breathed() && (down || sh < k.P_BREATHE)) return Run.Rest.BREATHER;
        return Run.Rest.ON;
    }

    /** The living drink what they need before walking on: the weakest while under DRINK_BELOW and more than DRINK_KEEP are left. */
    @Override
    public void drinks(Run run) {
        while (run.supplies.potions > k.DRINK_KEEP) {
            Unit p = Dice.weakest(Dice.living(run.party));
            if (p == null) break;       // a fight won with nobody standing (the last enemy burned down after the last member fell)
            if (p.hp >= k.DRINK_BELOW * p.maxHp) break;
            run.drink(p);
        }
    }

    private static boolean anyDown(List<Unit> party) {
        for (Unit p : party) if (p.hp <= 0) return true;
        return false;
    }

    private static boolean anyBig(List<Unit> live) {
        for (Unit f : live) if (f.big) return true;
        return false;
    }

    /** The damage an enemy's shown moves are expected to do (first: of its next attack alone). */
    private double shown(Unit e, List<Unit> party, boolean first) {
        double tot = 0.0;
        for (Intent it : Intent.live(e)) {          // (B1) a broken Omen is no longer a threat
            Skill s = it.skill;
            if (s.kind != Skill.Kind.ATTACK) continue;
            if (s.target == Skill.Target.ALL) {
                List<Unit> g = Dice.areas(k, e, s, party).get(0);
                double[] xs = new double[g.size()];
                for (int i = 0; i < xs.length; i++) xs[i] = Dice.expect(k, e, g.get(i), s, false);
                tot += Stats.sum(xs, xs.length);
            } else if (it.target != null && it.target.hp > 0) {
                tot += Dice.expect(k, e, it.target, s, false);
                if (s.area == Skill.Area.LINE) for (Unit p : Dice.behind(it.target)) tot += Dice.expect(k, e, p, s, false);      // (FOES) a charge: the one behind too
            }
            if (first) break;
        }
        return tot;
    }

    /**
     * (C6) The model's warning_stagger: the chance one of u's own rows that asks "tgt_aims back" and lays a Stagger on its
     * target (when hit) fires on this move at f: its faces at u's rank, a hit or a crit, its skill and reach.
     */
    public double warningStagger(Unit u, Unit f, Skill s) {
        double p = 0.0;
        for (java.util.Map.Entry<String, Integer> e : u.cards.entrySet()) {
            int r = e.getValue();
            for (Cards.Row row : Cards.defaults().card(e.getKey()).paints()) {
                if (!row.on().equals("own") || r < row.from() || !"back".equals(row.tgtAims()) || !row.when().equals("hit")) continue;
                boolean stag = false;
                for (Cards.Verb d : row.verbs()) stag |= d.verb().equals("status") && d.s() != null && d.s().equals(List.of("stagger")) && d.who() == null;
                if (!stag) continue;
                if (row.skill() != null && !row.skill().contains(s.name)) continue;
                if (row.reach() != null && !reachWord(u, s).equals(row.reach())) continue;
                if (!Dice.aimsBack(k, f)) continue;
                p = Math.max(p, Dice.hitIn(k, u, f, s, row.lo(r), row.hi(r)));
            }
        }
        if (s.evo != null) {            // the evolution's rows of this skill, as rows_for reads them (rank 1)
            for (Cards.Row row : Cards.defaults().evo(s.evo).paints()) {
                if (!"back".equals(row.tgtAims()) || !row.when().equals("hit")) continue;
                boolean stag = false;
                for (Cards.Verb d : row.verbs()) stag |= d.verb().equals("status") && d.s() != null && d.s().equals(List.of("stagger")) && d.who() == null;
                if (!stag) continue;
                if (row.skill() != null && !row.skill().contains(s.name)) continue;
                if (row.reach() != null && !reachWord(u, s).equals(row.reach())) continue;
                if (!Dice.aimsBack(k, f)) continue;
                p = Math.max(p, Dice.hitIn(k, u, f, s, row.lo(1), row.hi(1)));
            }
        }
        return p;
    }

    /** The reach a row's "reach" names: melee counts as blade (CardRun's reachWord). */
    private String reachWord(Unit u, Skill s) {
        return switch (Dice.reach(k, u, s)) {
            case SPELL -> "spell";
            case ARROW -> "arrow";
            case MELEE, THROWN -> "blade";
        };
    }

    /** (S3, the model's struck) What a roll of u's on f with the odds c does in damage that counts (blow's sums, no kill). */
    private double struck(Unit u, Unit f, Skill s, double[] c) {
        double full = Dice.damage(k, u, f, s), left = f.hp + f.shield;
        double v = 0.0;
        v += c[0] * Math.min(full * Dice.critMean(k, u, c), left);
        v += c[1] * Math.min(full, left);
        v += c[2] * Math.min(full * k.GRAZE_DMG, left);
        return v;
    }

    /**
     * (S3, the model's verse_gain) What a Verse adds to p's roll on f (REFRAIN 2): the roll's worth with a second die on a
     * failure less its worth without; and the chance the roll fails (a miss or a graze). Returns {gain, chance}.
     */
    public double[] verseGain(Unit p, Unit f, Skill s) {
        double[] c = Dice.odds(k, p, f, s, false);
        return new double[]{struck(p, f, s, Dice.oddsAgain(k, p, f, s)) - struck(p, f, s, c), c[2] + c[3]};
    }

    /** (S4) What a Verse that answers p's roll on f only if it misses adds (odds_again upto MISS): {@code upto} MISS or GRAZE. */
    public double verseGain(Unit p, Unit f, Skill s, int upto) {
        double[] c = Dice.odds(k, p, f, s, false);
        return struck(p, f, s, Dice.oddsAgain(k, p, f, s, upto)) - struck(p, f, s, c);
    }

    /** (S3, the model's turns_after) The other living members in the order they act before u's next turn. */
    static List<Unit> turnsAfter(Unit u, List<Unit> party) {
        List<Unit> after = new ArrayList<>(), before = new ArrayList<>();
        for (Unit p : party) {
            if (p == u || p.hp <= 0) continue;
            boolean later = p.order < u.order || (p.order == u.order && p.slot > u.slot);
            (later ? after : before).add(p);
        }
        java.util.Comparator<Unit> turn = (a, b) -> a.order != b.order ? Integer.compare(b.order, a.order) : Integer.compare(a.slot, b.slot);
        after.sort(turn);
        before.sort(turn);
        after.addAll(before);
        return after;
    }

    /**
     * The model's verse_value: the worth of `gained` more Verses for the Skald u. REFRAIN 2 (S3): each other living member
     * rolls a Strike before her next turn, in turn order, on the enemy where a Verse adds most (verseGain: g, q); a new
     * Verse is worth g of each roll times the chance that between H and H+gained-1 of the rolls before it failed (H: the
     * Verses she holds), and one left after the round the round's gains over its failures (sum g / sum q), counted as the
     * chance fewer than H+j rolls fail, j = 1..gained. REFRAIN 1 (S2): for each other living party member, the chance its
     * Strike on the enemy where it counts most lies short and a Verse lifts it, times what a hit does more than a graze;
     * sorted from the most, the Verses she holds cover the first rolls and the new ones the next.
     */
    public double verseValue(Unit u, List<Unit> party, List<Unit> foes, int gained) {
        if (gained <= 0) return 0.0;
        if (k.REFRAIN == 2 && k.REFRAIN_GRAZE != 2) return verseValueMiss(u, party, foes, gained);
        if (k.REFRAIN == 2) {
            Skill strike = data.strike();
            int held = u.verses;
            List<double[]> rolls = new ArrayList<>();
            for (Unit p : turnsAfter(u, party)) {
                double[] best = null;
                for (Unit e : Dice.cands(k, p, strike, foes)) {
                    if (e.hp <= 0) continue;
                    double[] gq = verseGain(p, e, strike);
                    if (best == null || gq[0] > best[0]) best = gq;
                }
                if (best != null) rolls.add(best);
            }
            double[] dist = {1.0};          // the chance that j of the rolls so far failed
            double spent = 0.0, totG = 0.0, totQ = 0.0;
            for (double[] gq : rolls) {
                double g = gq[0], q = gq[1];
                double room = 0.0;
                for (int j = held; j < Math.min(held + gained, dist.length); j++) room += dist[j];
                spent += g * room;
                totG += g;
                totQ += q;
                double[] next = new double[dist.length + 1];
                for (int j = 0; j < dist.length; j++) {
                    next[j] += dist[j] * (1.0 - q);
                    next[j + 1] += dist[j] * q;
                }
                dist = next;
            }
            double kept = 0.0;
            for (int j = 1; j <= gained; j++) for (int i = 0; i < Math.min(held + j, dist.length); i++) kept += dist[i];
            return spent + (totQ > 0 ? kept * (totG / totQ) : 0.0);
        }
        Skill strike = data.strike();
        List<Double> w = new ArrayList<>();
        for (Unit p : party) {
            if (p == u || p.hp <= 0) continue;
            double best = Double.NEGATIVE_INFINITY;
            boolean any = false;
            for (Unit e : Dice.cands(k, p, strike, foes)) {
                if (e.hp <= 0) continue;
                any = true;
                best = Math.max(best, Dice.refrainChance(k, p, e, strike) * Dice.damage(k, p, e, strike) * (1.0 - k.GRAZE_DMG));
            }
            if (any) w.add(best);
        }
        w.sort(java.util.Collections.reverseOrder());
        int from = Math.min(u.verses, w.size()), to = Math.min(u.verses + gained, w.size());
        double[] xs = new double[Math.max(0, to - from)];
        for (int i = from; i < to; i++) xs[i - from] = w.get(i);
        return Stats.sum(xs, xs.length);
    }

    /**
     * (S4, the model's verse_value_miss) verseValue under REFRAIN_GRAZE 1 or 0, where a Verse held while her pool is not
     * full waits for a miss. Each other living member rolls a Strike before her next turn, in turn order, on the enemy
     * where a Verse that answers a miss adds most (gm; m, the chance it misses; g and q as verseGain). The pool is followed
     * roll by roll as a chance over its counts v: at the pool's most under REFRAIN_GRAZE 1 a Verse is spent with chance q
     * and adds g, else (v > 0) with chance m and adds gm. The worth: the rolls' gain from H + gained less from H, plus the
     * difference in Verses left after the round at sum gm / sum m.
     */
    double verseValueMiss(Unit u, List<Unit> party, List<Unit> foes, int gained) {
        Skill s = data.strike();
        int most = (int) Param.param(k, u, "VERSE_MAX");
        List<double[]> rolls = new ArrayList<>();
        for (Unit p : turnsAfter(u, party)) {
            double[] best = null;
            for (Unit e : Dice.cands(k, p, s, foes)) {
                if (e.hp <= 0) continue;
                double[] c = Dice.odds(k, p, e, s, false);
                double plain = struck(p, e, s, c);
                double gm = struck(p, e, s, Dice.oddsAgain(k, p, e, s, Dice.MISS)) - plain;
                if (best == null || gm > best[0]) best = new double[]{gm, c[3], struck(p, e, s, Dice.oddsAgain(k, p, e, s)) - plain, c[2] + c[3]};
            }
            if (best != null) rolls.add(best);
        }
        double totG = 0.0, totM = 0.0;
        for (double[] r : rolls) {
            totG += r[0];
            totM += r[1];
        }
        double price = totM > 0 ? totG / totM : 0.0;
        double[] a = playPool(rolls, most, u.verses + gained), b = playPool(rolls, most, u.verses);
        return (a[0] - b[0]) + price * (a[1] - b[1]);
    }

    /** (S4) verseValueMiss's pool from a start: {what the rolls gain, the Verses left on average}. */
    private double[] playPool(List<double[]> rolls, int most, int start) {
        double[] dist = new double[most + 1];
        dist[Math.min(start, most)] = 1.0;
        double gain = 0.0;
        for (double[] r : rolls) {
            double gm = r[0], m = r[1], g = r[2], q = r[3];
            double[] next = new double[most + 1];
            next[0] += dist[0];
            for (int v = 1; v <= most; v++) {
                boolean full = v >= most && k.REFRAIN_GRAZE == 1;
                double fire = full ? q : m, worth = full ? g : gm;
                gain += dist[v] * fire * worth;
                next[v - 1] += dist[v] * fire;
                next[v] += dist[v] * (1.0 - fire);
            }
            dist = next;
        }
        double left = 0.0;
        for (int v = 1; v <= most; v++) left += dist[v] * v;
        return new double[]{gain, left};
    }

    /**
     * (S3, the model's encore_pays at REFRAIN 2) Encore when a mini-boss or a boss stands or three enemies do, her pool is
     * not full, and the Verses it fills are worth at least her best Strike now.
     */
    public boolean encorePays(Unit u, List<Unit> foes, List<Unit> party) {
        List<Unit> live = Dice.living(foes);
        int room = (int) Param.param(k, u, "VERSE_MAX") - u.verses;
        if (room <= 0 || live.isEmpty() || !(anyBig(live) || live.size() >= 3)) return false;
        Skill strike = data.strike();
        double turn = 0.0;
        boolean first = true;
        for (Unit e : Dice.cands(k, u, strike, foes)) {
            if (e.hp <= 0) continue;
            double x = attackValue(u, e, strike, true, party);
            if (first || x > turn) turn = x;
            first = false;
        }
        return verseValue(u, party, foes, room) >= turn;
    }

    /** (S3) choose(f, u, true)'s answer: the best option's worth. */
    private double worth;

    /** (S3) The worth tempoValue found, or choose(f, u, true)'s. */
    public double worth() {
        return worth;
    }

    /** (S3) u's best option by worth alone (choose's worthOnly), for the checks. */
    public double worthOf(Fight f, Unit u) {
        choose(f, u, true);
        return worth;
    }

    /**
     * (S3, the model's tempo_value) Tempo (REFRAIN 2): for each other living member without one, the turn it saves, its best
     * option's worth with the Tempo less without (nothing for one that can already pay for its best skill). The member it
     * saves most, or null; its worth in {@link #worth}.
     */
    public Unit tempoValue(Fight f, Unit u) {
        Unit who = null;
        double most = 0.0;
        for (Unit p : f.party) {
            if (p == u || p.hp <= 0 || p.tempo) continue;
            choose(f, p, true);
            double plain = worth;
            p.tempo = true;
            choose(f, p, true);
            double freed = worth;
            p.tempo = false;
            double w = freed - plain;
            if (w > 0 && (who == null || w > most)) {
                who = p;
                most = w;
            }
        }
        worth = who == null ? 0.0 : most;
        return who;
    }

    /** What a Stagger takes from an enemy: the damage its next shown attack loses by the weaker roll. */
    private double staggerWorth(Unit f, List<Unit> party) {
        double now = shown(f, party, true);
        if (now <= 0.0) return 0.4 * Math.max(f.power, f.magic);       // it shows no attack: the Stagger waits for its next roll
        f.stag = true;
        double then = shown(f, party, true);
        f.stag = false;
        return now - then;
    }

    /** What a blow is worth in damage that counts, and the chance that it kills. */
    private Blow blow(Unit u, Unit f, Skill s) {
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
            v *= 1.0 + Param.param(k, u, "ECHO") * (21 - Param.param(k, u, "AFTERGLOW")) / 20.0;      // about what its echo adds, on a die that shows enough
        }
        return new Blow(v, kill, spell, c);
    }

    /** The turns of a skill's keyword as this player values it: with CARDS its holder's, else the skill's own (the model's seen_turns). */
    private double seenTurns(Unit u, Skill s) {
        return k.CARDS != 0 ? Param.sparam(u, s, "turns") : s.turns;
    }

    /** A share more on the heals or shields u makes (a card's "heal", "shield"): 1.0 with none (the model's mend_more, shield_more). */
    private static double more(Unit u, String key) {
        double h = Param.ustat(u, key, 0);
        return h != 0 ? 1.0 + h : 1.0;
    }

    /** A card's free Strike goes at the enemy whose Strike is worth the most (the model's attack_value, the earlier slot on a tie). */
    @Override
    public Unit freeStrike(Fight f, Unit u, List<Unit> pool) {
        Unit best = null;
        double most = 0;
        Skill strike = data.strike();
        for (Unit e : pool) {
            double v = attackValue(u, e, strike, true, u.team);
            if (best == null || v > most || (v == most && e.slot < best.slot)) {
                best = e;
                most = v;
            }
        }
        return best;
    }

    /** wake: count what it costs to free a creature that cowers (not when nothing else is in reach). */
    /** The worth of u's move s on f, as choose reads it (for the checks). */
    public double attackValueOf(Unit u, Unit f, Skill s) {
        return attackValue(u, f, s, true, u.team != null ? u.team : List.of(u));
    }

    private double attackValue(Unit u, Unit f, Skill s, boolean wake, List<Unit> party) {
        if (growth != null) return dev.fragment.rpg.rules.growth.Weigh.attackValue(k, u, f, s, wake);
        Blow b = blow(u, f, s);
        double[] c = b.c;
        double pc = c[0], ph = c[1], pm = c[3], pr = c[4];
        double v = b.v;
        v += b.kill * 0.8 * Math.max(f.power, f.magic);
        if (k.REACT != 0) v += reactWorth(u, f, s, pc, ph);
        if (Dice.weakTo(k, u, f, s) > 0 && Param.sparam(u, s, "cost") > 0) {    // the mana a weakness gives back, at half a point of damage each
            v += (1.0 - pm) * k.WEAK_MANA * Param.sparam(u, s, "cost") * 0.5;
        }
        if (f.cower > 0 && wake) v -= (1.0 - pm - b.kill) * f.cower * 0.7 * Math.max(f.power, f.magic);       // a blow frees it, unless it kills it
        double ownSt = 0.0;             // (C6) the chance its own rider Staggers f, beside which a card's Stagger is counted
        if (s.kw != null) {
            int w = Dice.weakTo(k, u, f, s);
            double ch = w < 0 && k.RESIST_RIDER != 0 ? 0.0 : w > 0 || Param.sparam(u, s, "chance") >= 1.0 ? 1.0 - pm : b.spell ? pc + ph : pr;
            if (k.REACT != 0) v += layWorth(u, f, s, ch);
            if (s.kw == Skill.Keyword.STAGGER && f.steady == 0 && !f.stag) {
                ownSt = ch;
                v += ch * staggerWorth(f, party);
            } else if (s.kw == Skill.Keyword.BURN && f.burnT == 0) {
                v += ch * Math.min(f.hp, k.BURN_MULT * u.magic * seenTurns(u, s));
            } else if (s.kw == Skill.Keyword.CHILL && f.chill == 0) {           // a d4 off its rolls: about an eighth of what it would do
                v += ch * seenTurns(u, s) * 0.125 * Math.max(f.power, f.magic) * f.acts();
            } else if (s.kw == Skill.Keyword.BUFFET && f.buffet == 0) {         // about two more blows a round land on it, each a d4 better
                v += ch * Math.min(f.hp, seenTurns(u, s) * 2.0 * 0.125 * Math.max(u.power, u.magic) * 1.3);
            }
        }
        if (!u.cards.isEmpty() && f.steady == 0 && !f.stag) {     // (C6) Warning Shot: a card's Stagger on an enemy aiming at the back
            double ps = warningStagger(u, f, s);
            if (ps > ownSt) v += (ps - ownSt) * staggerWorth(f, party);
        }
        if (k.FOES != 0) v += Tricks.more(k, u, f, s, c);     // what a hit does to a trick beside its damage
        if (f.aura) {                   // (AURA 1) a witch who chants for the others is the first target
            for (Unit x : f.team) if (x.hp > 0 && x != f) return v * k.P_WITCH;
        }
        return v * (f.def.heals ? 1.15 : 1.0);
    }

    /**
     * (B1) The answer to a shown Omen (the model's omen_answer), in this order: (1) a Stagger on the winding creature,
     * when a skill it can pay for carries one, reaches it, and its rider lands a quarter of the time or more; (2) a blow
     * on it, when the pips left can be taken before it lands by the members still to act, itself included (each counted
     * by its Strike: a hit one pip, a crit's chance twice, a graze nothing). Null: no answer, the usual choice (B4: the
     * forced Guard, once a third step, went).
     */
    private Choice omenAnswer(Unit u, List<Unit> party, List<Unit> foes, Choice[] opt, int count) {
        if (u.numb > 0) return null;
        for (Unit e : foes) {
            Intent it = e.hp > 0 ? Intent.omenOf(e) : null;
            if (it == null) continue;
            for (Skill s : u.kit) {
                if (s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE && s.kw == Skill.Keyword.STAGGER
                        && Param.sparam(u, s, "cost") <= u.mana && Dice.cands(k, u, s, foes).contains(e) && e.steady == 0 && !e.stag
                        && Dice.odds(k, u, e, s, false)[4] >= 0.25) {
                    return new Choice(Order.skill(s, e), e);
                }
            }
            if (it.brace > 0) {
                double pips = 0.0;
                Skill strike = data.strike();
                for (Unit p : u.team) {
                    if (p.hp <= 0 || p.numb != 0) continue;
                    boolean still = p == u || (u.order > e.order ? e.order < p.order && p.order < u.order : p.order < u.order || p.order > e.order);
                    if (!still || !Dice.cands(k, p, strike, foes).contains(e)) continue;
                    double[] c = Dice.odds(k, p, e, strike, false);
                    pips += c[1] + 2.0 * c[0];
                }
                if (pips >= it.pips) {
                    Skill best = null;
                    double most = 0.0;
                    for (Skill s : u.kit) {
                        if (s.kind != Skill.Kind.ATTACK || s.target != Skill.Target.ONE || Param.sparam(u, s, "cost") > u.mana
                                || !Dice.cands(k, u, s, foes).contains(e)) continue;
                        double v = attackValue(u, e, s, true, party);
                        if (best == null || v > most) {
                            best = s;
                            most = v;
                        }
                    }
                    if (best != null) return new Choice(Order.skill(best, e), e);
                }
            }
        }
        return null;     // (B4) no third step: the ordinary choice decides, and its Guard knows an Omen only grazes a Guard
    }

    /** What the reaction u's move would make on f is worth (the model's react_worth, E3). */
    private double reactWorth(Unit u, Unit f, Skill s, double pc, double ph) {
        React rx = React.of(k, u, f, s, null);
        if (rx == null) return 0.0;
        return switch (rx) {
            case ICEBREAK -> ph * Dice.damage(k, u, f, s) * (u.critPow - 1.0);
            case SUNBURST -> (pc + ph) * Math.min(f.hp, f.burnT * Math.max(1.0, f.burnD));
            case TOPPLE -> {
                double meet = Math.max(0.0, Math.min(1.0, (21 - (f.ward + k.RIDER - k.BONUS)) / 20.0));
                yield (pc + ph) * meet * shown(f, u.team, false) * (f.big ? 1.0 - k.TOPPLE_BOSS : 1.0);
            }
            case WILDFIRE -> {
                double sum = 0.0;
                for (Unit o : f.team) if (o != f && o.hp > 0 && o.stands() == f.stands() && o.burnT == 0) sum += Math.min(o.hp, f.burnT * f.burnD);
                yield (pc + ph) * sum;
            }
        };
    }

    /**
     * A primer u's move lays on f is worth something when another party member who acts later this round carries a move
     * that answers it: the chance it lands times half the target's own strength (the model's lay_worth).
     */
    private double layWorth(Unit u, Unit f, Skill s, double ch) {
        List<Skill.Element> want = switch (s.kw) {
            case CHILL -> List.of(Skill.Element.EARTH);
            case BURN -> List.of(Skill.Element.LIGHT, Skill.Element.STORM);
            case STAGGER -> List.of(Skill.Element.STORM);
            default -> null;
        };
        if (want == null || ch <= 0.0) return 0.0;
        boolean primed = switch (s.kw) {
            case CHILL -> f.chill > 0;
            case BURN -> f.burnT > 0;
            default -> f.stag;
        };
        if (primed) return 0.0;
        for (Unit p : u.team) {
            if (p == u || p.hp <= 0 || p.order >= u.order) continue;
            for (Skill x : p.kit) if (x.kind == Skill.Kind.ATTACK && Dice.element(k, p, x) != null && want.contains(Dice.element(k, p, x))) return ch * 0.5 * Math.max(f.power, f.magic);
        }
        return 0.0;
    }

    /** A decent player: reads the enemies' shown moves, then takes the action worth the most. */
    public Choice choose(Fight f, Unit u) {
        return choose(f, u, false);
    }

    /**
     * worthOnly: (S3) the best option by worth alone, before any answer to an Omen or a primer, with no Tempo weighed (the
     * Skald's Tempo asks it of an ally); its worth goes to {@link #worth}.
     */
    private Choice choose(Fight f, Unit u, boolean worthOnly) {
        List<Unit> party = f.party, foes = f.foes;
        List<Unit> allies = Dice.living(party), live = Dice.living(foes);
        int n = party.size();
        // the damage each member can expect from the moves the enemies have shown: in all, from moves aimed at it,
        // and what this member would take of it guarding
        double[] inc = new double[n], one = new double[n];
        double grd = 0.0;
        for (Unit e : foes) {
            if (e.hp <= 0 || e.cower > 0) continue;
            for (Intent it : Intent.live(e)) {
                Skill s = it.skill;
                if (s.kind != Skill.Kind.ATTACK) continue;
                if (s.target == Skill.Target.ALL) {
                    for (Unit p : Dice.areas(k, e, s, party).get(0)) {
                        inc[p.slot] += Dice.expect(k, e, p, s, false);
                        if (p == u) grd += Dice.expect(k, e, p, s, true);
                    }
                } else if (it.target != null && it.target.hp > 0) {
                    Unit t = it.target;
                    double x = Dice.expect(k, e, t, s, false);
                    inc[t.slot] += x;
                    one[t.slot] += x;
                    if (t == u) grd += Dice.expect(k, e, t, s, true);
                    if (s.area == Skill.Area.LINE) for (Unit p : Dice.behind(t)) {      // (FOES) a charge: the one behind too
                        inc[p.slot] += Dice.expect(k, e, p, s, false);
                        if (p == u) grd += Dice.expect(k, e, p, s, true);
                    }
                }
            }
        }
        if (k.FOES != 0) grd = Tricks.guarding(u, foes, p -> inc[p.slot], grd);
        double mine = inc[u.slot];
        int room = u.kit.size() + 4;
        double[] val = new double[room];
        Choice[] opt = new Choice[room];
        @SuppressWarnings("unchecked")
        List<Unit>[] aimed = new List[room];        // whom each attack option strikes (a rank's all), for the reactions
        int count = 0;
        double[] tmp = new double[Math.max(n, foes.size()) + 1];
        double bestLocked = 0.0, lockedCost = 0.0;
        int strikeAt = -1;
        List<Skill> kit = new ArrayList<>();
        if (u.numb > 0) {               // numbed: a Strike or a Guard, nothing else
            for (Skill s : u.kit) if (s.strike) kit.add(s);
        } else {
            kit.addAll(u.kit);
            if (u.sig != null && u.sigc >= 100) kit.add(u.sig);
            if (u.classPower == UnitDef.Power.DAYBREAK && u.uses > 0 && k.DAYBREAK > 0) {
                List<Unit> und = f.turnable();
                if (!und.isEmpty() && (!u.dawned || anyBig(live))) {        // one a fight, unless a big one stands there
                    double v = 0.0;
                    for (Unit x : und) {
                        double[] c = Dice.odds(k, u, x, data.daybreak(), false);
                        v += (c[0] + c[1]) * (k.CARDS != 0 ? Param.param(k, u, "DAYBREAK") : k.DAYBREAK) * 0.65 * shown(x, party, false);
                    }
                    val[count] = v;
                    opt[count++] = new Choice(Order.power(), und.get(0));
                }
            }
        }
        for (Skill s : kit) {
            double v = 0.0;
            Unit tgt = null;
            List<Unit> group = null;
            int m = 0;
            switch (s.kind) {
                case ATTACK -> {
                    if (s.target == Skill.Target.ALL) {
                        for (List<Unit> g : Dice.areas(k, u, s, foes)) {
                            m = 0;
                            for (Unit e : g) tmp[m++] = attackValue(u, e, s, true, party);
                            double x = Stats.sum(tmp, m);
                            Unit first = g.get(0);
                            if (tgt == null || x > v || (x == v && first.slot < tgt.slot)) {
                                v = x;
                                tgt = first;
                                group = g;
                            }
                        }
                    } else {            // the cowering are left alone while anyone else is in reach; if not, one is woken
                        List<Unit> pool = Dice.cands(k, u, s, foes);
                        boolean wake = false;
                        for (Unit e : pool) wake |= e.cower == 0;
                        for (Unit e : pool) {
                            double x = attackValue(u, e, s, wake, party);
                            if (s.area == Skill.Area.LINE) for (Unit b : Dice.behind(e)) x += attackValue(u, b, s, true, party);    // (R2) the line
                            if (tgt == null || x > v) {
                                v = x;
                                tgt = e;
                            }
                        }
                    }
                }
                case HEAL -> {
                    double[] mult = Param.sparts(u, s, "mult");
                    double amt = u.magic * mult[0] * mult[1] * more(u, "heal");
                    if (s.target == Skill.Target.ALLIES) {
                        for (Unit p : allies) tmp[m++] = worthHeal(p, amt, inc);
                        v = Stats.sum(tmp, m);
                    } else {
                        for (Unit p : allies) {
                            double x = worthHeal(p, amt, inc);
                            if (tgt == null || x > v) {
                                v = x;
                                tgt = p;
                            }
                        }
                    }
                }
                case SHIELD -> {
                    double[] mult = Param.sparts(u, s, "mult");
                    double amt = u.magic * mult[0] * mult[1] * more(u, "shield");
                    for (Unit p : allies) {
                        double x = p.shield == 0 ? Math.min(amt, inc[p.slot]) * (doomed(p, inc) ? 2.0 : 1.0) : 0.0;
                        if (tgt == null || x > v) {
                            v = x;
                            tgt = p;
                        }
                    }
                }
                case BULWARK -> v = u.shield == 0 ? Math.min(Param.sparts(u, s, "mult")[0] * u.maxHp * Param.sparts(u, s, "mult")[1] * more(u, "shield"), mine) * (doomed(u, inc) ? 2.0 : 1.0) : 0.0;
                case TAUNT -> {
                    if (u.taunt == 0) {
                        for (Unit p : allies) if (p != u) tmp[m++] = one[p.slot] * (doomed(p, inc) ? 2.0 : 0.6);
                        v = Stats.sum(tmp, m) * 0.7;
                    }
                }
                case COVER -> {
                    boolean covered = false;
                    for (Unit p : allies) covered |= p.coverT > 0;
                    v = !covered ? Stats.sum(inc, n) * Param.sparam(u, s, "mult") * 1.5 : 0.0;
                }
                case BASTION -> v = Stats.sum(inc, n) * Param.sparam(u, s, "mult") * 1.5;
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
                    for (Unit p : allies) tmp[m++] = Math.min(u.magic * Param.sparts(u, s, "mult")[0] * Param.sparts(u, s, "mult")[1] * more(u, "heal"), p.top() - p.hp) * 0.8;
                    v = down + Stats.sum(tmp, m);
                }
                case HOLD -> { }
                case VERSE -> v = verseValue(u, party, foes, Math.min((int) Param.param(k, u, "VERSE_MAX") - u.verses,
                        (int) Param.param(k, u, "CHANT_VERSES")));          // (S2) War Chant: what the Verses it adds are worth
                case TEMPO -> {                 // (S2) Tempo: on the ally whose dearest skill it frees is worth most
                    if (k.REFRAIN == 2) {       // (S3) the turn it saves an ally (tempoValue)
                        if (!worthOnly) {
                            tgt = tempoValue(f, u);
                            v = worth;
                        }
                        break;
                    }
                    double best = 0.0;
                    for (Unit p : allies) {
                        if (p == u || p.tempo) continue;
                        double c = 0;
                        for (Skill x : p.kit) {
                            double cx = Param.sparam(p, x, "cost");
                            if (cx > 0 && cx <= k.TEMPO_MAX && cx > c) c = cx;
                        }
                        double w = 0.5 * c * (p.mana < c ? 2.0 : 1.0);
                        if (c != 0 && (tgt == null || w > best)) {
                            best = w;
                            tgt = p;
                        }
                    }
                    if (tgt != null) v = best;
                }
                case ANTHEM -> {                // (S2) Anthem: two dice on each ally's Strike, and the pool filled
                    v = verseValue(u, party, foes, (int) Param.param(k, u, "VERSE_MAX") - u.verses);
                    Skill strike = data.strike();
                    for (Unit p : allies) {
                        List<Unit> pool = new ArrayList<>();
                        for (Unit e : Dice.cands(k, p, strike, foes)) if (e.hp > 0) pool.add(e);
                        if (pool.isEmpty() || p.anthem) continue;
                        double plain = Double.NEGATIVE_INFINITY, two = Double.NEGATIVE_INFINITY;
                        for (Unit e : pool) plain = Math.max(plain, blow(p, e, strike).v);
                        p.anthem = true;
                        for (Unit e : pool) two = Math.max(two, blow(p, e, strike).v);
                        p.anthem = false;
                        v += two - plain;
                    }
                }
                case MARK -> {                  // (R2) Quarry: on the enemy that will live longest, while none is marked
                    boolean marked = false;
                    for (Unit e : live) marked |= e.quarry > 0;
                    if (!live.isEmpty() && !marked) {
                        for (Unit e : live) {
                            if (tgt == null || e.hp + e.shield > tgt.hp + tgt.shield || (e.hp + e.shield == tgt.hp + tgt.shield && e.slot < tgt.slot)) tgt = e;
                        }
                        double crit = 0.0;
                        for (Unit p : allies) crit += Math.max(p.power, p.magic) * (p.critPow - 1.0);
                        v = (k.QUARRY_FACES / 20.0) * Param.sparam(u, s, "turns") * 0.5 * crit;
                    }
                }
            }
            if (Dice.costOf(k, u, s) <= u.mana) {      // (C6) a shot Chain of Kills makes free is within reach, and she knows it
                if (s.strike) strikeAt = count;
                aimed[count] = s.kind != Skill.Kind.ATTACK ? null : group != null ? group : tgt != null ? List.of(tgt) : List.of();
                val[count] = v;
                boolean several = s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ALL;
                // a skill on a rank of one's choice is ordered by pointing at the rank's first unit
                opt[count++] = new Choice(Order.skill(s, several && s.area != Skill.Area.RANK ? null : tgt), tgt);
            } else if (v > bestLocked) {        // the best skill it cannot pay for yet
                bestLocked = v;
                lockedCost = Dice.costOf(k, u, s);
            }
        }
        double shortBy = lockedCost - u.mana - u.flow;      // what next turn's Flow alone leaves missing
        if (mine > 0) {                 // Guard: attacks on you keep the lower of two dice, and do half
            val[count] = (mine - grd) * (doomed(u, inc) && grd < u.hp + u.shield ? 2.5 : 0.5) + gain(k.GUARD_FLOW * u.flow, bestLocked, shortBy);
            opt[count++] = new Choice(Order.guard(), null);
        }
        if (strikeAt >= 0) val[strikeAt] += gain(k.STRIKE_FLOW * u.flow * Param.ustat(u, "flow", 1.0) * k.STRIKE_FLOW_BY.get(u.name, 1.0), bestLocked, shortBy);
        if (worthOnly) {
            int top = 0;
            for (int i = 1; i < count; i++) if (val[i] > val[top]) top = i;
            worth = val[top];
            return opt[top];
        }
        if (k.omens()) {                // (B1) the answer to a shown Omen comes before the usual choice, unless (B3) that
            int usual = 0;              // choice saves a member
            for (int i = 1; i < count; i++) if (val[i] > val[usual]) usual = i;
            Choice ans = saves(opt[usual], u, inc) ? null : omenAnswer(u, party, foes, opt, count);
            if (ans != null) return ans;
        }
        if (k.REACT != 0 && k.ALLY_ANSWER != 0 && !u.hero && u.numb == 0) {
            // an ally answers a primer when it can, unless a member is under a third and it can mend or guard it
            boolean low = false, uLow = u.hp < u.maxHp / 3.0, helps = false, guards = false;
            for (Unit p : allies) low |= p.hp < p.maxHp / 3.0;
            int ans = -1;
            for (int i = 0; i < count; i++) {
                Order o = opt[i].order;
                if (o.kind == Order.Kind.GUARD) guards = true;
                if (o.kind != Order.Kind.SKILL) continue;
                Skill.Kind sk = o.skill.kind;
                if ((sk == Skill.Kind.HEAL || sk == Skill.Kind.REVIVE || sk == Skill.Kind.SHIELD || sk == Skill.Kind.BULWARK) && val[i] > 0) helps = true;
                if (sk != Skill.Kind.ATTACK || aimed[i] == null) continue;
                boolean reacts = false;
                for (Unit x : aimed[i]) reacts |= React.of(k, u, x, o.skill, null) != null;
                if (reacts && (ans < 0 || val[i] > val[ans])) ans = i;
            }
            helps |= uLow && guards;
            if (ans >= 0 && !(low && helps)) return opt[ans];
        }
        int best = 0;
        for (int i = 1; i < count; i++) if (val[i] > val[best]) best = i;       // the earlier option on a tie
        return opt[best];
    }

    /**
     * (B3, the model's saves) Is this choice the saving of a member, which an answer to an Omen never outranks: a heal or
     * a revival, or a Shield or a Bulwark on a member the shown moves would put down?
     */
    private static boolean saves(Choice c, Unit u, double[] inc) {
        if (c.order.kind != Order.Kind.SKILL) return false;
        Skill.Kind kind = c.order.skill.kind;
        if (kind == Skill.Kind.HEAL || kind == Skill.Kind.REVIVE) return true;
        if (kind == Skill.Kind.SHIELD) return c.order.target != null && doomed(c.order.target, inc);
        if (kind == Skill.Kind.BULWARK) return doomed(u, inc);
        return false;
    }

    /** What mana gained now is worth: a share of the skill it brings into reach. */
    private static double gain(double g, double bestLocked, double shortBy) {
        return shortBy > 0 && g > 0 ? 0.5 * bestLocked * Math.min(1.0, g / shortBy) : 0.0;
    }

    private static boolean doomed(Unit p, double[] inc) {
        return inc[p.slot] >= p.hp + p.shield;
    }

    private static double worthHeal(Unit p, double amt, double[] inc) {
        return Math.min(amt, p.top() - p.hp) * (doomed(p, inc) ? 2.5 : p.hp < 0.5 * p.maxHp ? 1.2 : 0.5);
    }
}
