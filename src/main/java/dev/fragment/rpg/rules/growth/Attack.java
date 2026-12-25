package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.React;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricks;

import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;

/**
 * One roll of a move against its targets, as growth plays it: the twin of the model's {@code rules_d20.attack} with GROWTH
 * on, in its order. (Without growth {@link Fight} rolls and carries out an attack as it always has.) What it calls around a
 * blow is {@link Hits}; how a die is read is {@link Faces}. The cards of Rules.CARDS are never dealt with growth, and the
 * Skald has no growth: neither is read here.
 */
final class Attack {
    private Attack() { }

    /** A Stagger is used up by the roll it weakened; the unit is steady for a while after. */
    static void spent(Field f, Unit u) {
        if (!u.stag) return;
        u.stag = false;
        u.steady = f.k.STEADY_TURNS;
        f.fight.result.staggered[u.side]++;
    }

    /** A crit, a hit or a graze of this move at t, at this body's share: never under 1. */
    private static int hurt(Rules k, Unit att, Unit t, Skill s, double degree, double share) {
        return Math.max(1, Stats.round(Dice.damage(k, att, t, s) * degree * share));
    }

    /** What a roll as it lies does to each target. way: which rank reads the die as it lies, for a move read both ways (-1: the better). */
    private static List<Roll.Reading> outcome(Rules k, Unit att, List<Unit> targets, Skill s, Dice.Terms[] terms, int[] dice, int chill, int bless,
                                              int[] buffs, Cast c, int way) {
        int[] sides = s.readsBothSides() ? Faces.otherWay(k, att, targets, s, dice, chill, bless, buffs, terms, way) : null;
        List<Roll.Reading> out = new ArrayList<>(targets.size());
        for (int i = 0; i < targets.size(); i++) {
            Unit t = targets.get(i);
            Dice.Terms x = terms[i];
            int kept = x.mode() == 0 || dice.length < 2 ? dice[0] : x.mode() > 0 ? Math.max(dice[0], dice[1]) : Math.min(dice[0], dice[1]);
            if (sides != null) kept = sides[i + 1];
            int face = kept - chill + bless + buffs[i] - x.off();
            int deg = Faces.reading(k, att, t, s, kept, Dice.degree(k, kept, face, x.need(), x.spell(), Dice.critFrom(k, att, t, s)));
            if (k.FOES != 0) deg = Tricks.reading(k, att, t, s, deg);        // (FOES)
            int times = Faces.times(att, t, s, kept);
            double raw = Dice.damage(k, att, t, s) * (times >= 0 ? times : deg == Dice.CRIT ? Dice.critMult(k, att, kept) : deg == Dice.HIT ? 1.0
                    : deg == Dice.GRAZE ? k.GRAZE_DMG : 0.0);
            double share = c != null ? c.share(t) : 1.0;
            if (c != null) raw *= share;
            int dmg = deg > Dice.MISS ? Math.max(1, Stats.round(raw)) : 0;
            Roll.Reading r = new Roll.Reading(t, x, kept, face, deg, dmg, dmg >= t.hp + t.shield && Dice.staysDown(k, t, s, deg, kept));
            r.share = share;
            r.splash = c != null && att.side == Unit.PARTY && !c.mains.contains(t);
            out.add(r);
        }
        return out;
    }

    /**
     * Rolls s against these targets and carries it out. Draws: the d20, unless a die is given; a second one if a target makes
     * it two dice; the attacker's Chill d4; a chant's; one it is owed; the die it is lent and those it is owed; then the
     * Buffet d4 of each target that has one. A hero may then flip one of its dice. cast: the use of a move this roll belongs
     * to: each body's share, which are splashes, what counts once a cast (null: an enemy's plain blow, or an ally's move).
     */
    static void attack(Field f, Unit att, List<Unit> targets, Skill as, boolean free, Cast cast) {
        Rules k = f.k;
        Fight.Result res = f.fight.result;
        Skill s = as;
        if (att.side == Unit.PARTY && cast == null) {       // a member's roll that comes without growth's words: a use of its move
            cast = new Cast(att, Move.full(as), free);
            cast.mains = Collections.newSetFromMap(new IdentityHashMap<>());
            cast.mains.addAll(targets);
            cast.landedOn = List.copyOf(targets);
            cast.paid = free ? 0.0 : Dice.costOf(k, att, as);
            s = cast.s;
        }
        Cast held = att.cast;
        att.cast = cast;
        final Cast c = cast;
        final Skill skl = s;
        boolean shaky = att.stag;               // a Stagger that comes as it strikes is not spent by this roll
        boolean shot = Dice.shoots(att) && Dice.reach(k, att, skl) == Dice.Reach.ARROW;     // a Ranger's shot: Kill Draw's terms
        double paid = c == null ? Dice.costOf(k, att, skl) : c.paid;
        boolean costs = c == null ? Param.sparam(att, skl, "cost") > 0 : c.paid > 0;
        List<Unit> steps = new ArrayList<>(1);          // whose Step Ins stand by this roll, each once
        for (Unit t : targets) {
            Unit by = Dice.stepsIn(k, att, t);
            if (by == null || steps.contains(by)) continue;
            steps.add(by);
            if (by.stepsRound == 0 && Param.param(k, by, "STEP_SHIELD") != 0) {        // Shield Wall: his first cover this round
                t.shield = Math.max(t.shield, Param.param(k, by, "STEP_SHIELD") * by.maxHp * Harm.shieldMore(by));
                t.shieldT = Math.max(t.shieldT, 1);
                f.log.painted(by, "Shield Wall", t.name + " is shielded");
            }
        }
        Dice.Terms[] terms = new Dice.Terms[targets.size()];           // the roll's terms, read once, before a Step In is spent
        boolean two = false;
        for (int i = 0; i < terms.length; i++) {
            terms[i] = Dice.rolled(k, att, targets.get(i), skl, false);
            two |= terms[i].mode() != 0;
        }
        if (shot && att.killdraw) att.killdraw = att.killfree = false;           // spent by the shot it sits on
        att.anthem = false;                     // a keen roll is spent by the roll it sits on
        boolean given = Faces.takeDie(att, targets, skl, c, f);          // a die its move or the band has set: it is not flipped,
        given |= skl instanceof Move m && m.passes > 1;                   // nor one that is read both ways
        int fate = att.fate;
        if (fate == 0 && att.style == UnitDef.Style.SEER && att.kept != null && !att.kept.isEmpty() && Collections.max(att.kept) >= Param.param(k, att, "SEER_HIGH")) {
            fate = Collections.max(att.kept);       // the Seer's kept die, high enough to be her own roll
            att.kept.remove(Integer.valueOf(fate));
        }
        int[] dice, over = null;
        if (fate != 0) {                        // a die placed on this roll is the roll: nothing is drawn for it
            att.fate = 0;
            dice = new int[]{fate};
            res.fates++;
        } else {
            int first = f.rng.d20();
            dice = two ? new int[]{first, f.rng.d20()} : new int[]{first};
            if (k.points()) over = Learned.turnsOver(att, dice, f);         // (POINTS) a low die on its other side
        }
        int chill = att.chill > 0 && !Dice.iced(att) ? f.rng.d4() : 0;
        int bless = att.side == Unit.ENEMIES && Dice.chanted(att) ? f.rng.d4() : 0;
        if (att.style == UnitDef.Style.DAWN && att.dawn && skl.smite) res.dawnSmites++;
        if (att.d4Owed) {                       // a card's d4, drawn with the roll it sits on
            att.d4Owed = false;
            bless += f.rng.d4();
        }
        if (att.side == Unit.PARTY) bless += Faces.diceOn(att, f);       // the die it is lent, then each it is owed
        int[] buffs = new int[terms.length];
        for (int i = 0; i < buffs.length; i++) buffs[i] = targets.get(i).buffet > 0 ? f.rng.d4() : 0;
        int[] way = {-1};
        final int blessed = bless;
        Roll r = new Roll(k, att, skl, targets, terms, dice, chill, bless, buffs, ds -> outcome(k, att, targets, skl, terms, ds, chill, blessed, buffs, c, way[0]));
        r.free = free;
        r.over = over;
        Hits.spent(att, targets, f);
        for (Unit step : steps) {               // the round's first attack on another party member: read, and so used
            step.stepped = true;
            step.stepsRound++;
            step.steps++;
            res.stepIns++;
            if (step.steps >= 3) res.deeds.add(UnitDef.Style.WARDEN);
        }
        if (att.hero && att.flips > 0 && !given) {
            int die = f.asks.flip(r);
            if (die >= 0) {
                turn(k, r, die);
                att.flips--;
                res.flips++;
                Faces.flipped(att, r.flipped, f);
            }
        }
        if (k.CARDS != 0 && att.side == Unit.PARTY && r.flipped == 0 && !given) secondSight(f, r);
        if (skl.readsBothSides()) {
            way[0] = sides(f, r, chill, bless);
            r.readings = r.read(k, r.dice);
        }
        f.log.rolled(r);
        boolean lost = false;                   // the action is lost: no blow
        if (Dice.iced(att) && r.readings.get(0).kept <= Param.param(k, Dice.iceMage(att), "ICE_LOSE")) {
            res.frozen++;
            f.log.frozen(r);
            lost = true;
        } else {
            if (att.side == Unit.ENEMIES) Faces.turned(r, f);           // a flip of a hero's on it
            Faces.rolledOn(r, targets, c, f);
            lost = att.side == Unit.ENEMIES && Hits.slips(att, r.readings.get(0).kept, f);       // ice under its feet
        }
        List<Unit> pays = new ArrayList<>(0);           // whose Paybacks answer
        IdentityHashMap<Unit, Integer> did = new IdentityHashMap<>();           // what the roll did to each, for an Afterglow
        List<Unit[]> called = new ArrayList<>(0);       // the Follow Shots it calls
        boolean glow = !lost && att.reaction == UnitDef.Reaction.AFTERGLOW && costs && r.readings.get(0).terms.spell() && !(c != null && c.glowed) && Hits.glows(k, r);
        boolean weakHit = false;
        if (!lost) for (Roll.Reading o : r.readings) weakHit |= strike(f, r, o, c, steps, pays, did, called);
        if (weakHit && costs && !(c != null && c.fed)) {        // a weakness gives back a share of the move's cost, once a move
            if (c != null) c.fed = true;
            double back = k.WEAK_MANA * Param.sparam(att, skl, "cost");
            att.mana = Math.min(att.maxMana, att.mana + back);
            res.weakMana++;
            f.log.weakness(att, back);
        }
        if (att.style == UnitDef.Style.DAWN && skl.smite) att.dawn = false;
        if (shaky) spent(f, att);
        if (glow) {                             // the spell lands again on whom it struck, at a share of what it did
            res.afterglows++;
            if (c != null) c.glowed = true;
            if (k.ECHO > 0) {
                for (Roll.Reading o : r.readings) {
                    Unit t = o.target;
                    if (o.degree == Dice.MISS || t.hp <= 0) continue;
                    int more = Math.max(1, Stats.round(did.getOrDefault(t, o.damage) * Hits.echoShare(k, att)));
                    Harm.deal(t, more, att);
                    f.log.afterglow(att, t, more);
                    if (t.hp == 0 && !Dice.staysDown(k, t, skl, o.degree, o.kept)) {
                        t.hp = 1;
                        t.killer = null;
                        res.stoodBack++;
                    }
                    Hits.echoed(att, t, skl, o.degree, o.kept, more, c, f);
                }
                Hits.echoMore(r, did, c, f);
            }
        }
        for (Unit h : pays) Hits.payback(h, att, f);            // whoever answers this attack, when it is whole
        if (shot && !(c != null && c.drawn)) {                  // Kill Draw: the shot's cost back, and her next shot keeps the higher of two
            boolean killed = false;
            for (Unit t : targets) killed |= t.hp == 0 && t.killer == att;
            if (killed) {
                if (c != null) c.drawn = true;
                double back = k.KILL_DRAW * paid;               // (what it cost: a free shot gives none)
                att.mana = Math.min(att.maxMana, att.mana + back);
                att.killdraw = att.killfree = true;
                res.killDraws++;
                f.log.killDraw(att, back);
            }
        }
        for (Unit[] x : called) {               // Follow Shot: a Strike of hers at the foe, on its own d20, when the move in hand is whole
            Unit by = x[0], at = x[1];
            if (by.hp <= 0 || at.hp <= 0 || !Dice.cands(k, by, f.data.strike(), by.opp).contains(at)) continue;
            res.follows++;
            f.todo.add(() -> Hits.follow(by, at, f, FOLLOW_SHOT));
        }
        att.cast = held;
    }

    private static final String FOLLOW_SHOT = "Follow Shot";

    /** Die i of the roll is turned over. */
    private static void turn(Rules k, Roll r, int i) {
        r.flipped = r.dice[i];
        r.dice = r.alt(i);
        r.readings = r.read(k, r.dice);
    }

    /** What the simulated player sees in a roll: the damage that counts, and a kill above all. */
    static double worth(List<Roll.Reading> out) {
        double[] xs = new double[out.size()];
        for (int i = 0; i < xs.length; i++) {
            Roll.Reading o = out.get(i);
            xs[i] = Math.min(o.damage, o.target.hp + o.target.shield) + (o.kills ? 1000.0 : 0.0);
        }
        return Stats.sum(xs, xs.length);
    }

    /** The die of this roll the simulated player would turn over: one that kills, or wins FLIP_GAIN of the move's damage on a move that costs something, or on the Signature; -1: none. */
    static int wiseFlip(Rules k, Roll r) {
        Unit att = r.actor;
        double base = worth(r.readings), full = Dice.damage(k, att, r.targets.get(0), r.skill), most = 0.0;
        boolean dear = Param.sparam(att, r.skill, "cost") > 0 || r.skill == att.sig;
        int best = -1;
        for (int i = 0; i < r.dice.length; i++) {
            double gain = worth(r.read(k, r.alt(i))) - base;
            if ((gain >= 1000.0 || (gain >= k.FLIP_GAIN * full && dear)) && (best < 0 || gain > most)) {
                best = i;
                most = gain;
            }
        }
        return best;
    }

    /** Second Sight: another member's flip on this roll, offered where the simulated player would take it. */
    private static void secondSight(Field f, Roll r) {
        Unit att = r.actor;
        for (Unit h : att.team) {
            if (h == att || h.hp <= 0 || h.flips <= 0 || h.allyFlipsUsed >= (int) Param.param(f.k, h, "ALLY_FLIPS")) continue;
            int die = wiseFlip(f.k, r);
            if (die < 0) continue;
            if (!f.asks.turn(r, h, die, Fight.Turning.ALLY)) return;
            int was = r.dice[die];
            h.flips--;
            h.allyFlipsUsed++;
            f.fight.result.flips++;
            f.log.painted(h, "Second Sight", att.name + "'s " + was + " becomes a " + (21 - was));
            r.flippedBy = h;
            turn(f.k, r, die);
            if (Param.param(f.k, h, "ALLY_FLIP_D4") != 0) att.d4Owed = true;
            Faces.flipped(h, was, f);
            return;
        }
    }

    /** A move whose die one rank reads and the other reads the other side of: which way round is the caster's choice, once the die lies there. */
    private static int sides(Field f, Roll r, int chill, int bless) {
        boolean front = false, back = false;
        for (Unit t : r.targets) {
            front |= t.stands() == UnitDef.Rank.FRONT;
            back |= t.stands() == UnitDef.Rank.BACK;
        }
        Dice.Terms[] ts = new Dice.Terms[r.targets.size()];
        for (int i = 0; i < ts.length; i++) ts[i] = r.readings.get(i).terms;
        int wise = Faces.otherWay(f.k, r.actor, r.targets, r.skill, r.dice, chill, bless, r.buffs, ts, -1)[0];
        if (!front || !back) return wise;
        return f.asks.choose(new Choice(Choice.Kind.SIDES, r.actor, r.skill.label(), null, r.dice[0], 21 - r.dice[0], List.of(), wise));
    }

    /** One body's reading of the roll, carried out. Did the blow land on a weakness? */
    private static boolean strike(Field f, Roll r, Roll.Reading o, Cast c, List<Unit> steps, List<Unit> pays, IdentityHashMap<Unit, Integer> did, List<Unit[]> called) {
        Rules k = f.k;
        Fight.Result res = f.fight.result;
        Unit att = r.actor, t = o.target;
        Skill s = r.skill;
        int deg = o.degree, dmg = o.damage, kept = o.kept;
        boolean wasStag = t.stag, member = t.side == Unit.PARTY, enemy = att.side == Unit.ENEMIES;
        if (k.points() && enemy && deg >= Dice.HIT && Learned.dodges(t, att, s, dmg, f)) {          // (POINTS) a sidestep out of all of it
            res.sidesteps++;
            o = o.missed();
            deg = Dice.MISS;
            dmg = 0;
        }
        if (s.omen && deg > Dice.MISS) {        // an Omen landing: guarded or eaten
            if (t.guard) res.omenGuarded++;
            else res.omenEaten++;
        }
        double share = o.share;
        Blow b = Hits.blow(f, r, o, c);
        for (Unit h : steps) Hits.reacted(h, new Blow(h, att, s, null).read(deg, kept, 0).ally(t), f);        // a Step In that covers this roll
        res.degrees[att.side][deg]++;
        if (member) res.aimed[Dice.inFront(t) ? 0 : 1]++;
        if (enemy && member) {
            Unit h = Hits.payer(t, kept, f);
            if (h != null && !pays.contains(h)) pays.add(h);
        }
        if (deg == Dice.MISS) {
            f.log.miss(r, o);
            Hits.missed(att, b, f);
            if (k.FOES != 0) Tricks.landed(att, t, s, deg, b.main);         // (FOES)
            return false;
        }
        boolean counts = s instanceof Move m && m.read == Move.Reads.COUNT;
        boolean crit = false, guarded = false, side = false, light = false;
        Hits.Before first = Hits.before(att, b, f);             // what makes a hit a crit or adds a share, read before the damage
        if (first.crit() && deg == Dice.HIT) {
            deg = Dice.CRIT;
            crit = true;
            if (!counts) dmg = hurt(k, att, t, s, Dice.critMult(k, att, kept), share);
        }
        React rx = deg >= Dice.HIT && (b.main || s instanceof Move m && m.splashReacts) ? React.of(k, att, t, s, kept) : null;      // decided on the blow as it is read
        String laid = null;
        int layer = -1;
        boolean keeps = false;                  // the reaction does not use up the ill
        if (rx != null) {
            layer = rx.by(t);
            laid = React.seatName(att.team, layer);
            keeps = Hits.keepsIll(att, t, rx, f);
            res.reactions.merge(rx, 1, Integer::sum);
            if (rx == React.ICEBREAK) {         // the hit is read as a crit; the Chill is spent
                if (deg == Dice.HIT) {
                    if (!counts) dmg = hurt(k, att, t, s, Dice.critMult(k, att, kept), share);
                    deg = Dice.CRIT;
                    crit = true;
                }
                if (!keeps) t.chill = 0;
            }
        }
        if (s.omen && k.OMEN_GUARD != 0 && deg >= Dice.HIT && member && t.guard) {          // an Omen only grazes a Guard
            deg = Dice.GRAZE;
            dmg = hurt(k, att, t, s, k.GRAZE_DMG, share);
            guarded = true;
        } else if (enemy && deg >= Dice.HIT && member && Hits.havened(t, f)) {
            deg = Dice.GRAZE;
            dmg = hurt(k, att, t, s, k.GRAZE_DMG, share);
            o.haven = true;
        } else if (deg >= Dice.HIT && Dice.guardSteps(k, t, dmg)) {         // a guard's free sidestep
            t.guardSided = true;
            res.sidesteps++;
            deg = Dice.GRAZE;
            dmg = hurt(k, att, t, s, k.GRAZE_DMG, share);
            guarded = true;
        } else if (deg >= Dice.HIT && member && dmg - t.shield >= k.SIDE_AT * t.maxHp && Hits.saver(t) != null) {       // a stone before it, its own sidestep, or a neighbour's
            Hits.saves(t, att, f);
            res.sidesteps++;
            deg = Dice.GRAZE;
            dmg = hurt(k, att, t, s, k.GRAZE_DMG, share);
            side = true;
        }
        if (att.style == UnitDef.Style.CRUSADER && !att.smote && deg >= Dice.HIT) {
            int smote = Stats.round(dmg * (1.0 + Param.param(k, att, "SMITE")));
            double left = t.hp + t.shield;
            if (deg == Dice.CRIT || t.big || (dmg < left && left <= smote)) {       // he smites a crit, a big one, or a blow the smite makes a kill
                att.smote = light = true;
                dmg = smote;
                res.smites++;
            }
        }
        if (first.more() != 0) dmg = Math.max(1, Stats.round(dmg * (1.0 + first.more())));
        b.deg = deg;
        b.dmg = dmg;
        did.put(t, dmg);
        if (t.style == UnitDef.Style.JUGGERNAUT && deg >= Dice.HIT) t.jugh = Math.min((int) Param.param(k, t, "JUG_MAX"), t.jugh + 1);
        if (t.mayBe(UnitDef.Style.JUGGERNAUT) && deg >= Dice.HIT && ++t.blows >= 5) res.deeds.add(UnitDef.Style.JUGGERNAUT);
        boolean burning = t.burnT > 0;
        int wasHp = t.hp;
        if (member) res.hurt[Dice.inFront(t) ? 0 : 1] += Math.min(dmg, t.hp + t.shield);
        if (s.omen) res.omenDmg += dmg;
        Hits.land(t, dmg, att, b, f);
        Dice.wound(k, s, att, t, wasHp);
        if (!member && t.hp > 0) {              // Follow Shot: a foe left under FOLLOW_AT of its health
            for (Unit x : t.opp) {
                double at = Param.param(k, x, "FOLLOW_AT");
                if (x.reaction == UnitDef.Reaction.FOLLOW_SHOT && x.hp > 0 && !x.followed && at > 0 && wasHp >= at * t.maxHp && at * t.maxHp > t.hp) {
                    x.followed = Hits.follows(x);
                    called.add(new Unit[]{x, t});
                    break;
                }
            }
        }
        t.sigc = Math.min(100, t.sigc + k.SIG_PER_HIT);
        f.log.hit(r, o, dmg, b.took, side, light, false, 0.0, crit, guarded);
        int weak = Dice.weakTo(k, att, t, s);
        if (weak != 0) f.log.element(att, t, weak);             // for the stage: the blow landed on a weakness or into a resist
        if (k.FOES != 0) Tricks.landed(att, t, s, deg, b.main);             // (FOES) what the blow does to a trick
        if (rx != null) {
            f.log.reaction(rx, laid, att, t);
            if (rx == React.SUNBURST && t.hp > 0) {             // all the Burn that is left lands now; the Burn is spent
                int n = Harm.burnLeft(t) * Math.max(1, Stats.round(t.burnD));
                t.hp = Math.max(0, t.hp - n);
                if (!keeps) t.burnT = 0;
                if (t.hp == 0) t.killer = att;
                f.log.burst(t, n);
            } else if (rx == React.TOPPLE) {                    // the Stagger is spent; it loses its next action
                t.stag = keeps;
                if (t.big) {
                    t.topcut = k.TOPPLE_BOSS;
                } else {
                    t.skip = Math.max(t.skip, 1);
                    res.toppled++;
                }
            } else if (rx == React.WILDFIRE) {                  // every other enemy in its rank gets the same Burn
                for (Unit x : t.team) {
                    if (x == t || x.hp <= 0 || x.stands() != t.stands()) continue;
                    x.burnT = Math.max(x.burnT, t.burnT);
                    x.burnD = Math.max(x.burnD, t.burnD);
                    x.burnBy = t.burnBy;
                }
            }
            Hits.combo(att, t, layer, s, c, f);
        }
        if (enemy && t.hp > 0) vigil(f, att, t);
        if (t.hp == 0 && !light && !Dice.staysDown(k, t, s, deg, kept)) {
            t.hp = 1;
            t.killer = null;
            res.stoodBack++;
            f.log.standsBack(t);
        }
        if (k.points() && !enemy) Learned.finish(att, t, deg, f);           // (POINTS) whom a hit leaves with next to nothing, it fells
        if (t.hp == 0 && !member && t.chill > 0) res.deeds.add(UnitDef.Style.ICE);
        if (t.hp == 0 && att.hero) {
            if (att.mayBe(UnitDef.Style.FIRE) && s.element == Skill.Element.FIRE) res.deeds.add(UnitDef.Style.FIRE);
            if (att.mayBe(UnitDef.Style.CRUSADER) && t.undead) res.deeds.add(UnitDef.Style.CRUSADER);
            if (att.style == UnitDef.Style.FIRE && burning) passOn(f, t);
        }
        if (t.hp == 0) Hits.killed(att, b, f);
        if (att.numbs && s.rend && t.hp > 0 && deg >= Dice.HIT && (k.NUMB_ANY != 0 || deg == Dice.CRIT || o.face >= o.terms.rneed())) {
            t.numb = 1;
            res.numbed++;
            f.log.numbed(t);
        }
        boolean weakHit = weak > 0, spell = o.terms.spell();
        if (s.kw != null && t.hp > 0 && Dice.kwLands(k, att, t, s, spell, deg, o.face, o.terms.rneed()) && Hits.brings(b)) {
            boolean lit = t.burnT > 0, applied = true;
            switch (s.kw) {             // applied again, a keyword takes the longer time and the stronger Burn
                case BURN, CHILL, BUFFET -> Harm.lay(f, att, t, s.kw.word, (int) Param.sparam(att, s, "turns"));
                case STAGGER -> {
                    applied = t.steady == 0;
                    if (applied) {
                        t.stag = true;
                        t.stagBy = att.slot;
                    }
                }
                case DAZZLE -> { }      // a borrowed light: laid below
            }
            f.log.keyword(t, s.kw, applied);
            if (!member) Harm.laid(att, t, s.kw.word, lit, f);
        }
        if (!b.main) {                          // a splash brings no subclass's status and takes no pip
            Hits.after(att, b, f);
            return weakHit;
        }
        if (att.style == UnitDef.Style.FIRE && spell && t.hp > 0 && Param.param(k, att, "FIRE_FROM") <= kept && kept <= Param.param(k, att, "FIRE_TO")) {
            Harm.lay(f, att, t, "burn", f.data.skill("Fireball").turns);        // her die's set faces: this spell burns too
            res.faceBurns++;
            f.log.byFace(att, t, Skill.Keyword.BURN, kept);
        }
        if (att.style == UnitDef.Style.ICE && spell && t.hp > 0 && Param.param(k, att, "ICE_FROM") != 0 && Param.param(k, att, "ICE_FROM") <= kept && kept <= Param.param(k, att, "ICE_TO")) {
            Harm.lay(f, att, t, "chill", f.data.skill("Frost Bolt").turns);     // ... or chills
            res.faceChills++;
            f.log.byFace(att, t, Skill.Keyword.CHILL, kept);
        }
        if (!member && t.hp > 0 && k.omens()) braces(f, att, t, deg, spell, wasStag, c);
        if (k.ELEMENTS != 0 && att.hero && att.name.equals("Healer") && s.strike && t.hp > 0 && (weak >= 0 || k.RESIST_RIDER == 0)
                && (weak > 0 || deg >= Dice.HIT && (deg == Dice.CRIT || o.face >= t.ward + k.RIDER - k.BONUS))) {
            t.dazzle = Math.max(t.dazzle, k.DAZZLE_TURNS);              // her light Strike's rider
            t.dazzleBy = att.slot;
            res.dazzles++;
            f.log.dazzled(t);
        }
        Hits.after(att, b, f);
        return weakHit;
    }

    /** A Healer's Vigil: a blow that leaves an ally low is answered with a mend, by the first in seat order whose Vigil is ready. */
    private static void vigil(Field f, Unit att, Unit t) {
        Rules k = f.k;
        Unit h = null;
        for (Unit x : t.keepers) {
            if (h == null && x != t && Param.param(k, x, "VIGIL") > 0 && !x.vigiled && x.hp > 0 && t.hp < Param.param(k, x, "VIGIL_AT") * t.maxHp
                    && x.mana >= Param.param(k, x, "VIGIL_MANA")) h = x;
        }
        if (h == null) return;
        h.vigiled = true;
        h.mana -= Param.param(k, h, "VIGIL_MANA");
        double[] v = Param.pparts(k, h, "VIGIL");
        int amt = Stats.round(h.magic * v[0] * v[1]);
        Harm.mend(f, h, t, amt, 0);
        if (h.style == UnitDef.Style.DAWN) h.dawn = true;
        f.fight.result.vigils++;
        f.log.vigil(h, t, amt);
        Hits.vigil(h, t, att, f);
    }

    /** A burning creature the Fire Mage killed passes its Burn to the next in its rank, or to the first that stands. */
    private static void passOn(Field f, Unit dead) {
        Unit near = null, any = null;
        for (Unit x : dead.team) {
            if (x.hp <= 0) continue;
            if (any == null) any = x;
            if (near == null && x.stands() == dead.stands()) near = x;
        }
        if (near == null) near = any;
        if (near == null) return;
        near.burnT = Math.max(near.burnT, dead.burnT);
        near.burnD = Math.max(near.burnD, dead.burnD);
        near.burnBy = dead.burnBy;              // the spread Burn is still hers
        f.fight.result.spreads++;
        f.log.spreads(dead, near);
    }

    /**
     * A blow on an enemy that winds up a told one, after its rider: a hit takes a pip from it, a crit two, one cast two at the
     * most; all gone or a Stagger that landed in this blow: it breaks. Then the Aberrant Brute's Bloat.
     */
    private static void braces(Field f, Unit att, Unit t, int deg, boolean spell, boolean wasStag, Cast c) {
        Rules k = f.k;
        Intent it = Intent.omenOf(t);
        if (it != null) {
            int took = deg == Dice.CRIT ? 2 : deg == Dice.HIT ? 1 : 0;
            if (c != null) {
                took = Math.min(took, 2 - c.pips);
                c.pips += took;
            }
            it.pips -= took;
            boolean stag = t.stag && !wasStag;
            if (it.brace > 0 && it.pips <= 0 || stag) Harm.breakTold(t, it, att, f, !stag);
        }
        if (k.BLOAT == 0 || !t.name.equals(Unit.BRUTE) || spell || deg < Dice.HIT || t.burstDue) return;
        for (Intent i : t.intents) if (i.skill.name.equals(Intent.BURST)) return;
        t.bloat += deg == Dice.CRIT ? 2 : 1;
        if (t.bloat >= k.BLOAT) {               // the move he shows stays; Burst is his next showing
            t.bloat = 0;
            t.burstDue = true;
            f.fight.result.bloats++;
            f.log.bloats(t);
        }
    }
}
