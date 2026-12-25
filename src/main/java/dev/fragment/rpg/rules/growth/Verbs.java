package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * What a row does to a body (the model's verbs, in its order; {@link Words.Verb}): u whose row it is, t the body, d the verb
 * with its words, b the blow or the moment it is about, src the card's or the form's name.
 */
final class Verbs {
    private Verbs() { }

    private static final List<String> ALL = List.of("all");

    /** The bodies a verb is done to. A verb that names nobody: the enemy the row is about, or the hero itself for a verb of allies. */
    static List<Unit> whom(Unit u, Row.Deed d, Blow b, Field f) {
        Unit t = b.tgt;
        if (d.verb.onWhole()) return java.util.Collections.singletonList(t);
        if (d.who == null) return d.verb.onAllies() ? List.of(u) : t != null ? List.of(t) : List.of();
        int n = d.n(1);
        switch (d.who) {
            case SELF -> {
                return List.of(u);
            }
            case BAND -> {
                return Dice.living(u.team);
            }
            case ALLIES -> {
                return others(u);
            }
            case HURT, HURT_OTHER -> {
                List<Unit> out = d.who == Words.Who.HURT ? Dice.living(u.team) : others(u);
                out.sort(Bodies::hurt);
                return first(out, n);
            }
            case NEIGHBOUR -> {
                List<Unit> near = others(u), all = List.copyOf(near);
                near.removeIf(p -> p.stands() != u.stands());
                Unit p = Bodies.mostHurt(near.isEmpty() ? all : near);
                return p != null ? List.of(p) : List.of();
            }
            case ALLY, LAYER -> {
                return b.ally != null && b.ally.hp > 0 ? List.of(b.ally) : List.of();
            }
            case THREATENED -> {
                Map<Unit, Double> in = Worth.incoming(f.k, u.team, u.opp, u).at();
                List<Unit> out = others(u);
                out.sort((x, y) -> {
                    double a = in.get(x) / x.maxHp, c = in.get(y) / y.maxHp;
                    return a != c ? Double.compare(c, a) : Integer.compare(x.slot, y.slot);
                });
                return first(out, n);
            }
            case ALL -> {
                return Bodies.above(u);
            }
            case FRONT -> {
                List<Unit> out = Bodies.above(u);
                out.removeIf(e -> !Dice.inFront(e));
                return out;
            }
            case NEXT_ALLY -> {                         // (THINGS) whoever of the band comes next and has no such roll waiting
                for (Unit p : after(u)) if (!p.anthem) return List.of(p);
                return List.of();
            }
            case BURNING -> {
                List<Unit> out = Bodies.above(u);
                out.removeIf(e -> e.burnT <= 0);
                return out;
            }
            case ALL_HIT -> {
                return Dice.living(b.cast != null ? b.cast.landed : List.of(t));
            }
            default -> {
                if (t == null) return List.of();
                List<Unit> foes = Bodies.above(u);
                foes.remove(t);
                List<Unit> rest = Bodies.ring(t, foes), here = new ArrayList<>(), away = new ArrayList<>();
                for (Unit e : rest) (e.stands() == t.stands() ? here : away).add(e);
                return switch (d.who) {
                    case OTHERS -> rest;
                    case ANOTHER, NEXT -> first(rest, 1);
                    case RANK -> here;
                    case BESIDE -> first(here, 1);
                    case NEARRANK -> here.isEmpty() ? rest : here;
                    case OTHERRANK -> away;
                    case BEHIND -> t.stands() == UnitDef.Rank.FRONT ? first(away, 1) : List.of();
                    default -> throw new IllegalStateException("nobody is " + d.who);
                };
            }
        }
    }

    /** The other members who stand, in the order they act before u's next turn: those after it this round, then those before it. */
    private static List<Unit> after(Unit u) {
        List<Unit> out = others(u);
        out.sort((a, b) -> {
            boolean x = comes(u, a), y = comes(u, b);
            return x != y ? (x ? -1 : 1) : a.order != b.order ? b.order - a.order : a.slot - b.slot;
        });
        return out;
    }

    private static boolean comes(Unit u, Unit p) {
        return p.order != u.order ? p.order < u.order : p.slot > u.slot;
    }

    private static List<Unit> others(Unit u) {
        List<Unit> out = Dice.living(u.team);
        out.remove(u);
        return out;
    }

    private static List<Unit> first(List<Unit> of, int n) {
        return n < of.size() ? new ArrayList<>(of.subList(0, n)) : of;
    }

    /**
     * What a verb's x is a share of: the damage the blow did (blow); what a full hit of it would do (full); the hero's own
     * Magic or Power, or the larger of them (best); one bite of its Burn; its own full health; its arrows in the body; what a power gave; what the body has
     * lost since the start of the hero's last turn (round).
     */
    private static double basis(Unit u, Unit t, Row.Deed d, Blow b, Field f) {
        return switch (d.of) {
            case "blow" -> b.dmg;
            case "full" -> t.hp > 0 ? Dice.damage(f.k, u, t, b.skl) * b.share : 0.0;
            case "magic" -> u.magic * u.out;
            case "power" -> u.power * u.out;
            case "best" -> Gear.best(u);
            case "bite" -> Harm.bite(f, u);
            case "health" -> u.maxHp;
            case "arrows" -> {
                int n = Math.min(12, t.notes.arrows);
                t.notes.arrows = 0;
                yield n * u.power * u.out;
            }
            case "grit" -> Param.param(f.k, u, "GRIT") * u.maxHp;
            case "round" -> Math.max(0, u.notes.seenLast.getOrDefault(t.slot, t.maxHp) - t.hp - b.lost);
            default -> throw new IllegalStateException("nothing is counted as " + d.of);
        };
    }


    /** One verb on one body. False: it could not be done, and what the row says of that is done in its place. */
    static boolean run(Unit u, Unit t, Row.Deed d, Blow b, Field f, String src) {
        switch (d.verb) {
            case CRIT -> { }                            // read before the damage (Rows.read, PRE)
            case HARM -> Harm.harm(u, t, d.x * basis(u, t, d, b, f) * (d.graze && b.deg == Dice.GRAZE ? 0.5 : 1.0), f, src, "hit", b);
            case STATUS -> {
                if (d.ward && b.kept < t.ward + f.k.RIDER - f.k.BONUS) return true;         // only where the die alone meets this body's Ward
                for (String s : d.s) {
                    if (s.equals("other")) s = b.kept % 2 == 0 ? "chill" : "burn";          // Burn on even, Chill on odd: this one gets the other of the two
                    Harm.give(u, t, s, d.turns(1), f, src);
                }
            }
            case END -> Harm.cleanse(u, t, d.s != null ? d.s : ALL, f, src);
            case TICK -> {
                if (t.hp > 0 && t.burnT > 0) {
                    t.burnT--;
                    Harm.burns(u, t, Math.max(1, Stats.round(t.burnD)), f, src, b);
                }
            }
            case DETONATE -> detonate(u, t, d, b, f, src);
            case SPREAD -> spread(u, t, d, b, f, src);
            case CARRY -> {
                // what is left of a killing blow strikes every other body of that rank for the whole rest, with no roll; nobody there: every body behind
                double left = b.dmg - b.took - b.lost;
                List<Unit> rest = Bodies.above(u), here = new ArrayList<>(rest);
                here.removeIf(e -> e.stands() != t.stands());
                if (!here.isEmpty()) rest = here;
                if (left >= 1 && !rest.isEmpty()) {
                    f.count("carried");
                    for (Unit e : rest) Harm.harm(u, e, left, f, src, "carried", b);
                }
            }
            case ILLS -> ills(u, t, d, b, f, src);
            case AGAIN -> again(u, t, d, b, f, src);
            case STRIKE -> strike(u, t, d, b, f, src);
            case BURST_OUT -> {                         // a blow on every enemy, one roll, x of Power
                Move s = Move.plain(f.data.strike(), src, x -> {
                    x.mult = d.x;
                    x.target = Skill.Target.ALL;
                    x.area = Skill.Area.BOTH;
                    x.thrown = true;
                });
                f.todo.add(() -> {
                    if (u.hp > 0 && Bodies.any(u.opp)) Throws.roll(u, s, Bodies.above(u), 1.0, new Cast(u, s, true), f, 0);
                });
            }
            case ROCKFALL -> rockfall(u, t, d, b, f, src);
            case SWALLOW -> {
                if (t.hp > 0 && !t.big && t.hp < d.x * t.maxHp) {
                    t.hp = 0;
                    t.killer = u;
                    f.count("swallowed");
                    f.tell(What.SWALLOWED, u, src).on(t).say(t.name + " is swallowed");
                    Harm.fallen(t, u, f, b);
                }
            }
            case ROUT -> rout(u, t, d, f, src);
            case SKIP -> Harm.loseTurn(u, t, f, src, null);
            case VOID -> {
                // the move it shows is gone: at its next turn it does nothing, then it shows a new one; a big one keeps it, weaker
                if (t.hp <= 0) return true;
                if (t.big) {
                    Harm.loseTurn(u, t, f, src, null);
                } else {
                    f.wear(t, Mark.VOID, Mark.UNTIL_USED, u, src);
                    f.tell(What.WEARS, u, src).on(t).word(Mark.VOID).n(Mark.UNTIL_USED).say(t.name + "'s blow is broken");
                }
                Intent o = Intent.omenOf(t);
                if (o != null) Harm.breakTold(t, o, u, f, false);
            }
            case FREEZE -> {
                // its next action is lost, or the next hit on it is a crit and frees it; a big one is not held: its next move is weaker, and that hit is a crit all the same
                if (t.hp > 0 && !t.worn.containsKey(Mark.FROZEN)) {
                    wear(u, t, Mark.FROZEN, f, src, t.name + " is shut in ice");
                    if (t.big) t.topcut = f.k.TOPPLE_BOSS;
                }
            }
            case FLOAT -> {
                if (t.hp > 0) {
                    if (t.big) Harm.clumsy(u, t, f, src);
                    else wear(u, t, Mark.FLOAT, f, src, t.name + " floats");
                }
            }
            case HUSH -> {
                if (t.hp > 0) {
                    if (t.big) Harm.loseTurn(u, t, f, src, "falters");
                    else wear(u, t, Mark.HUSH, f, src, t.name + " is hushed");
                }
            }
            case CRACK -> {
                if (t.hp > 0) wear(u, t, Mark.CRACKED, f, src, t.name + "'s die cracks").x(d.turns);
            }
            case TURNCOAT -> {
                if (t.hp > 0) wear(u, t, Mark.TURNCOAT, f, src, t.name + "'s next blow lands on its own side").x(d.x);
            }
            case LANTERN -> {
                // a light on the body, one at a time: a move of a member's that lands on it mends that member for x of her Magic; not the blow that lights it
                if (t.hp > 0) {
                    over(u, Thing.Kind.LANTERN, f);
                    Thing th = new Thing(Thing.Kind.LANTERN, u, d.turns, src);
                    th.body = t;
                    th.x = d.x;
                    th.lit = b.cast;
                    lay(u, th, f, t.name + " is lit");
                }
            }
            case BARB -> {
                // each time it begins an attack it loses x of her Power, for three attacks; a second renews the three, and with max above 1 adds its bite
                if (t.hp > 0) {
                    Mark had = t.worn.get(Mark.BARB);
                    Mark m = wear(u, t, Mark.BARB, f, src, "a barb in " + t.name).x(d.x);
                    m.n = Math.min(d.max != null ? d.max : 1, (had != null ? had.n : 0) + 1);
                    m.left = 3;
                }
            }
            case HEARTH -> {
                if (t.hp > 0 && t.burnT > 0) f.wears(t, Mark.HEARTH, t.burnT + 1, u, src);
            }
            case LINK -> {
                // the target and the other body the cast landed on are nailed together: what one loses to the band's blows, the other loses x of; a lone one keeps the shaft
                if (t == null || t.hp <= 0 || !b.cast.landed.contains(t)) return true;
                Unit o = null;
                for (Unit e : b.cast.landed) if (o == null && e != t && e.hp > 0) o = e;
                over(u, Thing.Kind.LINK, f);
                Thing th = new Thing(Thing.Kind.LINK, u, 1, src);
                th.body = t;
                th.other = o;
                th.x = d.x;
                lay(u, th, f, o != null ? t.name + " and " + o.name + " are nailed together" : "the shaft stays in " + t.name);
            }
            case SHAFT -> {
                // it stays in the target: another hero's next hit on it, or else her next turn, calls lightning on its rank
                if (t != null && b.cast.landed.contains(t)) {
                    Thing th = new Thing(Thing.Kind.SHAFT, u, 1, src);
                    th.body = t;
                    th.x = d.x;
                    th.rank = Bodies.row(t);
                    lay(u, th, f, "the shaft stays in " + t.name);
                }
            }
            case HOLD_DIE -> {
                if (Grown.own(u, Own.HELD_DIE) != 0) Harm.hold(u, t, f, src);
            }
            case GOAD -> {
                if (t.hp <= 0) return true;
                t.goadBy = u;
                t.goadN = Math.max(t.goadN, 1);
                for (Intent it : t.intents) {
                    if (it.skill.kind == Skill.Kind.ATTACK && it.skill.target == Skill.Target.ONE) {
                        it.target = u;
                        break;
                    }
                }
                wear(u, t, Mark.GOADED, f, src, t.name + " is goaded");
            }
            case SHOVE -> {
                return t.stands() != UnitDef.Rank.BACK && Bodies.frontHolds(t) && Bodies.put(u, t, UnitDef.Rank.BACK, f, src);
            }
            case PULL -> {
                return Bodies.frontHolds(t) && Bodies.put(u, t, UnitDef.Rank.FRONT, f, src);
            }
            case HURL -> {                              // into its other rank
                boolean front = t.stands() == UnitDef.Rank.FRONT;
                return !(front && !Bodies.frontHolds(t)) && Bodies.put(u, t, front ? UnitDef.Rank.BACK : UnitDef.Rank.FRONT, f, src);
            }
            case SWAP -> {
                return swap(u, t, f, src);
            }
            case HOLD -> {                              // he holds the body before him: the next enemy blow at him by another is read against it, for x
                if (t.hp > 0) {
                    over(u, Thing.Kind.HELD, f);
                    Thing th = new Thing(Thing.Kind.HELD, u, 1, src);
                    th.body = t;
                    th.x = d.x;
                    lay(u, th, f, "he holds " + t.name + " before him");
                }
            }
            case PIPS -> pips(u, t, d, b, f, src);
            case PLATE -> {
                // its Armour n lower for the fight, his own 1 higher (three at most); max plates an enemy; none left: a Buffet
                if (t.hp <= 0) return true;
                if (t.notes.plates >= d.max) {
                    Harm.give(u, t, "buffet", 2, f, src);
                    return true;
                }
                t.notes.plates++;
                t.notes.bared += d.n;
                if (u.notes.plates < 3) u.notes.plates++;
                f.count("plate");
                int its = t.armour - t.notes.bared, his = u.armour + u.notes.plates;
                f.tell(What.PLATE, u, src).on(t).n(its).m(his).say(t.name + "'s Armour is " + its + ", his " + his);
            }
            case REAP -> {
                // x of the last wound this enemy dealt goes back to who took it (fallen: the most hurt), once
                Notes.Wound w = t.notes.wound;
                t.notes.wound = null;
                if (w == null || w.lost() <= 0) return true;
                Unit p = w.who().hp > 0 ? w.who() : Bodies.mostHurt(u.team);
                int n = Stats.round(w.lost() * d.x), was = p.hp;
                Harm.mend(f, u, p, n, 0);
                f.count("reaped");
                f.tell(What.MENDED, u, src).on(p).other(t).n(p.hp - was).m(p.hp).word("wound").say(p.name + " takes " + n + " back (" + p.hp + ")");
            }
            case STEAL -> steal(u, t, d, f, src);
            case DISARM -> {
                if (t.hp > 0) {
                    if (t.big) Harm.loseTurn(u, t, f, src, "'s claws go numb");
                    else wear(u, t, Mark.BARE, f, src, t.name + "'s next blow is a weak one").x(d.x);
                }
            }
            case WILD -> f.wears(t, Mark.WILD, 1, u, src);
            case TROPHY -> {
                Growth.Trophy tr = f.growth.trophy(t.name);
                if (tr != null && u.grown != null) {
                    u.grown.taken.trophy = t.name;
                    f.count("trophy");
                    f.tell(What.TROPHY, u, src).on(u).other(t).word(tr.name).say("he wears " + tr.name);
                }
            }
            case COWER -> {
                if (t.hp > 0 && !t.notes.truce) {
                    t.notes.truce = true;
                    t.cower = Math.max(t.cower, 1);
                    f.count("truce");
                    f.tell(What.HOLDS_BACK, u, src).on(t).say(t.name + " holds back");
                }
            }
            case MEND -> {
                if (t.hp > 0) {
                    Harm.restore(u, t, Stats.round(d.x * basis(u, t, d, b, f) * Harm.mendMore(u)), f, src);
                    if (d.cleanse != null) Harm.cleanse(u, t, d.cleanse, f, src);
                }
            }
            case SHIELD -> {
                if (t.hp > 0) {
                    double amt = d.x * basis(u, t, d, b, f) * Harm.shieldMore(u);
                    Harm.shield(u, t, amt, d.turns, src, null);
                    f.tell(What.SHIELDED, u, src).on(t).n(Stats.round(amt)).say(t.name + " is shielded");
                }
            }
            case MANA -> {                              // x of what the move cost, or of one of the member's own turns of Flow
                double got = d.x(1.0) * (d.of.equals("flow") ? t.flow : b.cast != null ? b.cast.paid : 0.0);
                if (t.hp > 0 && got > 0) {
                    t.mana = Math.min(t.maxMana, t.mana + got);
                    f.tell(What.MANA, u, src).on(t).n((int) got).say(t.name + ": " + (int) got + " mana back");
                }
            }
            case OWE -> {
                if (t.hp > 0 && Faces.owe(t, d.n)) f.tell(What.OWED, u, src).on(t).n(d.n).say(t.name + " adds a d" + d.n + " to its next roll");
            }
            case KEEN -> {
                if (t.hp > 0 && !t.anthem) {
                    t.anthem = true;
                    f.tell(What.KEEN, u, src).on(t).say(t.name + "'s next roll is keen");
                }
            }
            case FLIP -> {
                if (t.flips < (d.max != null ? d.max : t.flipsMax)) {
                    t.flips++;
                    f.tell(What.FLIP_BACK, u, src).on(t).say(t.name + " has a flip back");
                }
            }
            case SIDE -> {
                if (t.hp > 0 && t.sides <= t.sidesMax) {
                    t.sides++;
                    f.tell(What.SIDESTEP_BACK, u, src).on(t).say(t.name + " has a sidestep more");
                }
            }
            case STONE -> {
                if (t.notes.stones < 3) {
                    t.notes.stones++;
                    f.tell(What.STONE, u, src).on(t).n(t.notes.stones).say("a stone circles him (" + t.notes.stones + ")");
                }
            }
            case SIG -> {
                if (b.skl != u.sig) {
                    t.sigc = Math.min(100, t.sigc + d.n);
                    f.tell(What.CHARGE, u, src).on(t).n(t.sigc).say(t.name + "'s Signature fills to " + t.sigc);
                }
            }
            case FREE -> {                              // its next move that costs mana is free, if this one was paid for
                if (b.cast == null || b.cast.paid > 0) {
                    t.notes.nextFree = true;
                    f.tell(What.FREE_MOVE, u, src).on(t).say(t.name + "'s next move is free");
                }
            }
            case SCAR -> {                              // the face that hit him is cut into his shield for the fight
                if (u.notes.scars.add(b.kept)) {
                    f.count("scar");
                    f.tell(What.SCAR, u, src).on(u).n(b.kept).say("a " + b.kept + " is cut into his shield");
                }
            }
            case TURN_FRONT -> turnFront(u, t, f, src);
            case LAST -> {
                // behind everyone for the rest of the fight (behind those nailed there before it); if it has not acted yet this round, it acts at the round's end
                if (t.hp > 0 && !t.worn.containsKey(Mark.NAILED)) {
                    f.wear(t, Mark.NAILED, Mark.UNTIL_USED, u, src);
                    f.nailed++;
                    t.order = -100 - f.nailed;
                    t.notes.late = f.round;
                    f.count("nailed last");
                    f.tell(What.WEARS, u, src).on(t).word(Mark.NAILED).n(Mark.UNTIL_USED).say(t.name + " acts last from now on");
                }
            }
            // (THINGS) what only a thing does
            case ACT -> Gear.act(u, t, d, f, src);
            case HIDE -> Gear.hide(u, t, d, f, src);
            case FIRST -> Gear.first(u, t, f, src);
            case TAUNT -> Gear.taunt(u, t, d, f, src);
            case EMPTY -> Gear.empty(u, t, f, src);
            case IGNITE -> Gear.ignite(u, t, d, f, src);
            case FORESEE -> Harm.hold(u, t, f, src);
            case STORE -> Gear.store(u, d, b, f, src);
            case GULP -> Gear.gulp(u, t, f);
            case FILL -> Gear.fill(u, t, f, src);
            case FOG -> Gear.fog(u, d, f, src);
            case ROUSE -> Gear.rouse(u, t, d, f, src);
        }
        return true;
    }

    /** A mark that lasts until it is used, told with this line. */
    private static Mark wear(Unit u, Unit t, String name, Field f, String src, String says) {
        Mark m = f.wear(t, name, Mark.UNTIL_USED, u, src);
        f.tell(What.WEARS, u, src).on(t).word(name).n(Mark.UNTIL_USED).say(says);
        return m;
    }

    private static void lay(Unit u, Thing th, Field f, String says) {
        f.lay(u, th);
        f.tell(What.LAID, u, th.src).thing(th).on(th.body).other(th.other).rank(th.rank).n(th.turns).say(says);
    }

    /** What u has laid of this kind is over: one at a time. */
    private static void over(Unit u, Thing.Kind kind, Field f) {
        for (Thing th : new ArrayList<>(u.things)) if (th.kind == kind) f.ends(th, 0);
    }

    /**
     * All the Burn a body has left lands at once, and x of that on each other body of its rank, with no roll; the move that asks
     * for it lays no new Burn on who has just burst.
     */
    private static void detonate(Unit u, Unit t, Row.Deed d, Blow b, Field f, String src) {
        if (t.hp <= 0 || t.burnT <= 0) return;
        int n = Harm.burnLeft(t) * Math.max(1, Stats.round(t.burnD));
        List<Unit> near = Dice.living(t.team);
        near.removeIf(e -> e == t || e.stands() != t.stands());
        t.burnT = 0;
        if (b.cast != null) b.cast.unlit.add(t);
        Harm.burns(u, t, n, f, src, b);
        if (d.x(0) != 0) for (Unit e : near) Harm.harm(u, e, n * d.x, f, src, "hit", b);
    }

    /** The Burn of the body the moment is about goes on to this one: its flames and its turns, so many at the least. */
    private static void spread(Unit u, Unit t, Row.Deed d, Blow b, Field f, String src) {
        Unit x = b.tgt;
        boolean was = t.burnT > 0;
        t.burnT = Math.max(Math.max(t.burnT, x.burnT), Math.max(x.notes.burn0, d.turns(1) + Grown.step(u, Own.BURN_MORE)));
        t.burnD = Math.max(Math.max(t.burnD, x.burnD), f.k.BURN_MULT * u.magic * u.out);
        t.burnBy = u.slot;
        Harm.burned(u, t, was, f);
        f.count("spread:" + src);
        f.tell(What.BURN_JUMPS, u, src).on(t).other(x).say("the Burn jumps to " + t.name);
    }

    /**
     * Every ill the body had before the blow ends, and each breaks as a blow of its own: x of Power, a new die against its
     * Armour, no element, no status. When it falls, the rest are lost.
     */
    private static void ills(Unit u, Unit t, Row.Deed d, Blow b, Field f, String src) {
        for (int i = 0; i < Harm.ILLS.size(); i++) {
            if ((b.before & 1 << i) == 0) continue;
            if (t.hp <= 0 || u.hp <= 0) return;
            String s = Harm.ILLS.get(i);
            if (!s.equals("stagger") || !b.rider) Harm.clear(t, List.of(s));       // the Stagger this blow has laid stays on
            f.count("ill broken");
            f.tell(What.ILL_BREAKS, u, src).on(t).word(s).say(t.name + "'s " + s + " breaks");
            Move x = Move.plain(f.data.strike(), src, m -> m.mult = d.x);
            Cast c = new Cast(u, x, true);
            c.pips = b.cast != null ? b.cast.pips : 0;
            Throws.roll(u, x, List.of(t), 1.0, c, f, 0);
        }
    }

    /**
     * The move is cast again, free, with a new die: at "who" (another: the next in ring order this cast has not touched, or
     * nobody; next: the next one, or the same), with solo at this body alone, else at the same place. max: so many times a cast,
     * whatever rows of this card or form ask for it.
     */
    private static void again(Unit u, Unit t, Row.Deed d, Blow b, Field f, String src) {
        Cast c = b.cast;
        if (c == null || c.asked.getOrDefault(src, 0) >= (d.max != null ? d.max : 1)) return;
        Place pl = c.place;
        if (d.who != null && t != null) {
            boolean another = d.who == Words.Who.ANOTHER;
            Unit near = null;
            for (Unit e : Bodies.ring(t, Dice.cands(f.k, u, c.s, u.opp))) if (near == null && e != t && (!another || !c.touched.contains(e))) near = e;
            if (near == null && another) return;
            pl = Place.body(near != null ? near : t);
        } else if (d.solo) {
            pl = Place.body(t);
        }
        c.asked.merge(src, 1, Integer::sum);
        c.again.add(new Cast.Again(src, pl, d.x(1.0), d.solo));
    }

    /**
     * A free Strike by p (or its spell of that name) when the move in hand is whole, for x of it; at "foe": the enemy the row is
     * about; else where it is worth most. A free blow calls no other.
     */
    private static void strike(Unit u, Unit p, Row.Deed d, Blow b, Field f, String src) {
        if (b.cast != null && b.cast.free) return;
        Cast.Free x = new Cast.Free(p, src, d.x(1.0), "foe".equals(d.at) ? b.tgt : null, d.skill != null ? d.skill : Skill.STRIKE, d.thrown, d.element);
        if (b.cast != null && b.cast.u == u) {
            for (Cast.Free a : b.cast.strikers) if (a.p() == p && a.src().equals(src)) return;
            b.cast.strikers.add(x);
        } else {
            f.todo.add(() -> Throws.freeBlow(f, x));
        }
    }

    /**
     * Every loose stone he holds flies, when the move is whole: x of Power each, earth, a die of its own, no Stagger: at the one
     * he bashed, then at the others in seat order, round again. He may keep them: the simulated player throws two or more.
     */
    private static void rockfall(Unit u, Unit t, Row.Deed d, Blow b, Field f, String src) {
        int n = u.notes.stones;
        if (n == 0 || b.cast.free) return;
        if (f.asks.choose(new Choice(Choice.Kind.STONES, u, src, t, n, n, List.of(), n >= 2 ? 1 : 0)) != 1) return;
        u.notes.stones = 0;
        f.count("stones thrown", n);
        f.tell(What.STONES_FLY, u, src).on(t).n(n).say(n + " stones fly");
        Move s = Move.plain(f.data.strike(), src, x -> {
            x.mult = d.x;
            x.element = Skill.Element.EARTH;
            x.blunt = true;
            x.thrown = true;
            x.dice = n;
        });
        f.todo.add(() -> Throws.volley(u, s, Place.body(t), 1.0, new Cast(u, s, true), f));
    }

    /**
     * The body rolls its d20 once a fight: on n or less it runs. It counts as beaten and as nobody's kill: no row of a kill or a
     * fall is read, a told blow goes with it.
     */
    private static void rout(Unit u, Unit t, Row.Deed d, Field f, String src) {
        if (t.hp <= 0 || t.notes.dared) return;
        t.notes.dared = true;
        int k = Harm.itsDie(t, f);
        boolean runs = k <= d.n;
        f.tell(What.DARES, u, src).on(t).n(k).word(runs ? "runs" : "stays").say(t.name + " rolls " + k + ": " + (runs ? "it runs" : "it stays"));
        if (!runs) return;
        f.count("ran");
        t.hp = 0;
        t.killer = null;
        t.gone = true;
        t.notes.fell = true;
        Bodies.home(t, f);
    }

    /**
     * It changes places with one of the back rank, in seat order: it walks back, the other loses nothing and steps home when it
     * is back. With nobody behind it is thrown back alone.
     */
    private static boolean swap(Unit u, Unit t, Field f, String src) {
        Unit o = null;
        for (Unit e : t.team) if (o == null && e.stands() == UnitDef.Rank.BACK && Bodies.mayMove(e)) o = e;
        if (t.stands() != UnitDef.Rank.FRONT || !Bodies.mayMove(t) || (o == null && !Bodies.frontHolds(t))) return false;
        Bodies.put(u, t, UnitDef.Rank.BACK, f, src);
        if (o != null) {
            o.at = o.rank == UnitDef.Rank.FRONT ? null : UnitDef.Rank.FRONT;
            if (o.at != null) f.wear(o, Mark.STANDS_IN, Mark.UNTIL_USED, u, src).place = t;
            f.tell(What.STANDS_IN, u, src).on(o).other(t).rank(UnitDef.Rank.FRONT).say(o.name + " stands in the front rank");
        }
        return true;
    }

    /** So many pips more off a told blow, two a cast at the most. */
    private static void pips(Unit u, Unit t, Row.Deed d, Blow b, Field f, String src) {
        Intent o = t.hp > 0 ? Intent.omenOf(t) : null;
        int n = b.cast != null ? Math.min(d.n, 2 - b.cast.pips) : d.n;
        if (o == null || o.brace <= 0 || n <= 0) return;
        if (b.cast != null) b.cast.pips += n;
        o.pips -= n;
        f.tell(What.PIPS, u, src).on(t).n(n).word(o.skill.name).say(n + " more off " + t.name + "'s " + o.skill.name);
        if (o.pips <= 0) Harm.breakTold(t, o, u, f, true);
    }

    /**
     * He takes the move it shows; it is left with bare hands: x of a plain blow at the same target. A big one keeps it, weaker.
     * The stolen move waits for a quick action of his ({@link Band#loot}).
     */
    private static void steal(Unit u, Unit t, Row.Deed d, Field f, String src) {
        Intent it = t.intents.isEmpty() ? null : t.intents.get(0);
        if (it == null || t.hp <= 0 || t.notes.robbed == it) return;
        t.notes.robbed = it;
        u.notes.loot = Band.loot(f, it.skill);
        f.count("stolen");
        f.tell(What.STOLEN, u, src).on(t).word(it.skill.name).say("he takes " + t.name + "'s " + it.skill.name);
        Intent o = Intent.omenOf(t);
        if (t.big) Harm.loseTurn(u, t, f, src, "is robbed");
        else if (o != null) Harm.breakTold(t, o, u, f, false);
        else f.wears(t, Mark.BARE, Mark.UNTIL_USED, u, src).x(d.x);
    }

    /** Its shown blow at one turns to the front-rank hero with the most health. */
    private static void turnFront(Unit u, Unit t, Field f, String src) {
        Unit p = null;
        for (Unit x : Dice.front(u.team)) if (p == null || x.hp > p.hp || (x.hp == p.hp && x.slot < p.slot)) p = x;
        Intent it = t.intents.isEmpty() ? null : t.intents.get(0);
        if (t.hp <= 0 || p == null || it == null || it.skill.kind != Skill.Kind.ATTACK || it.skill.target != Skill.Target.ONE || it.target == p) return;
        it.target = p;
        t.goadBy = p;
        t.goadN = Math.max(t.goadN, 1);
        f.tell(What.TURNS_TO, u, src).on(t).other(p).say(t.name + " turns to " + p.name);
    }
}
