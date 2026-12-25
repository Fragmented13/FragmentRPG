package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** A hero's action as growth has it: what it costs, moves on the band, the quick action, the class powers (the model's section 11). */
final class Band {
    private Band() { }

    // ---- what a move costs

    /**
     * The health a move costs with the mana she has: half a point for each point of mana missing, rounded up; -1 if she may not
     * (OVERDRAW: once a fight, then always; never her last point).
     */
    static int bloodPrice(Unit u, double cost) {
        int w = Grown.step(u, Own.OVERDRAW);
        if (cost <= u.mana || w == 0 || w < 2 && u.notes != null && u.notes.overdrawn) return -1;
        int hp = (int) ((cost - u.mana) / 2.0 + 0.999);
        return u.hp > hp ? hp : -1;
    }

    /** A move is paid for: its mana, or what is missing of it in health. What it cost, in mana. */
    static double pay(Unit u, Skill s, Field f) {
        double c = Dice.costOf(f.k, u, s);
        int hp = bloodPrice(u, c);
        if (c > 0) {
            u.notes.nextFree = false;
        } else if (u.notes.nextFree && Param.sparam(u, s, "cost") > 0 && !Learned.onTheHouse(u, s)) {
            u.notes.nextFree = false;
            f.count("freed");
        }
        if (hp < 0) {
            u.mana -= c;
            return c;
        }
        u.mana = 0.0;
        u.hp -= hp;
        u.notes.overdrawn = true;
        f.count("overdraw");
        f.tell(What.PAID_BLOOD, u, Grown.cardOf(u, Own.OVERDRAW)).on(u).n(hp).m(u.hp).say(hp + " health for the mana missing (" + u.hp + " left)");
        if (Grown.step(u, Own.OVERDRAW) >= 3) u.anthem = true;
        double stone = Grown.own(u, Own.STONE_BLOOD);
        if (stone != 0) {
            u.shield += stone * hp;
            u.shieldT = Math.max(u.shieldT, 2);
            f.tell(What.SHIELDED, u, Grown.cardOf(u, Own.STONE_BLOOD)).on(u).n((int) u.shield).say("a shield of " + (int) u.shield + " stands round her");
        }
        return c;
    }

    // ---- a hero's action

    /**
     * A hero's action as growth has it: what it costs, the move, and what waited for it to be whole. group: the bodies of a move
     * on several (null: a move on one, or on nobody); one: the body, or the first of the group. steady: she declares her Steady.
     */
    static void play(Unit u, Move s, List<Unit> group, Unit one, boolean steady, Field f) {
        if (s == u.sig) {
            u.sigc = -f.k.SIG_PER_ACTION;
            if (Grown.own(u, Own.HALF_CUP) != 0) u.sigc += 50;          // (POINTS) half of it stays
        }
        f.count("cast:" + s.label());
        f.log.action(u, s, group != null ? null : one);
        double paid = pay(u, s, f);
        if (f.k.points()) s = Learned.spellCast(u, s, f);
        if (s.strike) u.mana = Math.min(u.maxMana, u.mana + f.k.STRIKE_FLOW * u.flow * Param.ustat(u, "flow", 1.0) * f.k.STRIKE_FLOW_BY.get(u.name, 1.0));
        beats(u, s, Param.sparam(u, s, "cost") > 0, f);
        if (s.kind == Skill.Kind.ATTACK) {
            if (steady) {                       // Steady: quick, this turn's shot keeps the higher of two
                u.uses--;
                u.steadied = true;
                f.fight.result.steadies++;
                f.log.steady(u);
            }
            inARow(u, s, group != null ? null : one);
            Cast c = Throws.use(u, s, group, one, f, paid);
            bothDice(u, s, c, f);
            u.steadied = false;
            nextTime(u, s, c, f);
            if (s.strike && Grown.own(u, Own.BEATS) != 0 && u.notes.before == Notes.Did.SPELL && Bodies.any(u.opp)) {
                f.tell(What.SWINGS_AGAIN, u, Grown.cardOf(u, Own.BEATS)).on(one).say("the Strike swings again");
                List<Unit> tg = Throws.targetsAt(f, u, s, Place.body(one));
                if (!tg.isEmpty()) Throws.roll(u, s, tg, 0.5, new Cast(u, s, true), f, 0);
            }
        } else {
            support(u, s, group, one, f, paid);
        }
        if (f.k.points()) Learned.struckOut(u, s, f);
        f.whole();
    }

    /** The rhythm of Strike and spell (BEATS): what he did before, and from step 3 the count of actions each of another kind than the last; his Signature breaks it. */
    private static void beats(Unit u, Move s, boolean paid, Field f) {
        int w = Grown.step(u, Own.BEATS);
        if (w == 0) return;
        Notes n = u.notes;
        Notes.Did now = s == u.sig ? Notes.Did.NOTHING : s.strike ? Notes.Did.STRIKE : Notes.Did.SPELL;
        n.before = n.did;
        if (w >= 3) n.beat = now == Notes.Did.NOTHING ? 0 : now != n.before ? n.beat % 4 + 1 : 1;
        n.did = now != Notes.Did.SPELL || paid ? now : Notes.Did.NOTHING;
    }

    /** A Guard breaks the rhythm. */
    static void outOfStep(Unit u) {
        u.notes.did = u.notes.before = Notes.Did.NOTHING;
        u.notes.beat = 0;
    }

    /** Rings on an enemy: one for each use in a row of a move that counts them at the same body, three at the most; another body wipes them; his other moves leave them. */
    private static void inARow(Unit u, Move s, Unit t) {
        if (s.rings == 0) return;
        if (u.notes.ringed != t) {
            u.notes.ringed = t;
            u.notes.rings = 0;
        }
        u.notes.nextRing = true;
    }

    /** The die she did not keep flies as an arrow of its own, for half, at the same enemy (BOTH_DICE: on Steady; then on any two dice; if both arrows hit, Steady's use comes back): the shot as it was cast, with a borrowed light. */
    private static void bothDice(Unit u, Move s, Cast c, Field f) {
        int w = Grown.step(u, Own.BOTH_DICE);
        if (s.rings != 0 && u.notes.nextRing) {
            u.notes.nextRing = false;
            u.notes.rings = Math.min(3, u.notes.rings + 1);
        }
        if (w == 0 || c.other == 0 || c.rolls != 1 || !(u.steadied || w >= 2)) return;
        List<Unit> tg = c.place != null ? Throws.targetsAt(f, u, s, c.place) : List.of();
        if (tg.isEmpty() || Dice.reach(f.k, u, s) != Dice.Reach.ARROW) return;
        f.count("both dice");
        String src = Grown.cardOf(u, Own.BOTH_DICE);
        f.tell(What.BOTH_DICE, u, src).n(c.other).on(tg.get(0)).say("the " + c.other + " flies too");
        Cast c2 = new Cast(u, c.s, true);
        c2.die = c.other;
        Move bare = c.s.with(d -> {
            d.splash = 0.0;
            d.rows = List.of();
        });
        Throws.roll(u, bare, List.of(tg.get(0)), 0.5, c2, f, 0);
        if (w >= 3 && u.steadied && c.hits > 0 && c2.hits > 0 && u.uses < u.usesMax) {
            u.uses++;
            f.tell(What.POWER_KEPT, u, src).on(u).word("Steady").say("Steady is ready again");
        }
    }

    /** A shot that hit nobody gives its mana back; then her next shot is keen; then a graze counts as a miss (NEXT_TIME). */
    private static void nextTime(Unit u, Move s, Cast c, Field f) {
        int w = Grown.step(u, Own.NEXT_TIME);
        if (w == 0 || c.rolls == 0 || Dice.reach(f.k, u, s) != Dice.Reach.ARROW || c.hits > 0 || c.grazes > 0 && w < 3) return;
        f.count("next time");
        if (c.paid != 0) {
            u.mana = Math.min(u.maxMana, u.mana + c.paid);
            f.tell(What.MANA, u, Grown.cardOf(u, Own.NEXT_TIME)).on(u).n((int) c.paid).say((int) c.paid + " mana back");
        }
        if (w >= 2) u.anthem = true;
    }

    // ---- mends

    /**
     * A mend lands on an ally and, with a splash, on those in the seats beside it (the one with the smaller share of health; both
     * with splash_n 2) at that share; an ill leaves each, if the move ends one; whoever it reached may be warned (WARY).
     */
    static void mendOn(Unit u, Move s, Unit p, double amt, Field f, String src) {
        amt += s.plus;
        mendOne(u, s, p, amt, f, src);
        if (s.splash == 0) return;
        List<Unit> near = Dice.living(p.team);
        near.removeIf(x -> x == p || Math.abs(x.slot - p.slot) != 1);
        near.sort(Bodies::hurt);
        int n = s.splashN != 0 ? s.splashN : 1;
        for (int i = 0; i < near.size() && i < n; i++) mendOne(u, s, near.get(i), amt * s.splash, f, src);
    }

    private static void mendOne(Unit u, Move s, Unit x, double amt, Field f, String src) {
        if (x.hp <= 0) return;
        int was = x.hp;
        Harm.mend(f, u, x, Stats.round(amt), s.overheal);
        f.count("mend:" + src, x.hp - was);
        f.tell(What.MENDED, u, src).on(x).n(x.hp - was).m(x.hp).say(x.name + " mended (" + x.hp + ")");
        if (!s.cleanse.isEmpty()) Harm.cleanse(u, x, s.cleanse, f, src);
        if (s.kind == Skill.Kind.HEAL && Grown.step(u, Own.WARY) >= (s.target == Skill.Target.ALLY ? 1 : 3)) Hits.warn(u, x, f);
    }

    /**
     * A mend that is rolled for: a d20 of hers with every rule of one (two dice for a reason, a d4 off for a Chill, 5 for a
     * Stagger, what she is owed on), which she may flip; pip of her Magic for each point, 1 to 20 at the ends; a natural 1 mends
     * nothing; on her crit face or more the whole band is mended as much.
     */
    private static void hopeful(Unit u, Move s, Unit p, Field f) {
        Rules k = f.k;
        int mode = (u.anthem ? 1 : 0) + Faces.keen(u) - (u.stag ? 1 : 0);
        int kept = Throws.kept(mode != 0 ? new int[]{f.rng.d20(), f.rng.d20()} : new int[]{f.rng.d20()}, mode);
        int small = -(u.chill > 0 ? f.rng.d4() : 0);
        if (u.d4Owed) small += f.rng.d4();
        small += Faces.diceOn(u, f) - (u.stag ? k.STAGGER_OFF : 0);
        u.anthem = u.d4Owed = false;
        Attack.spent(f, u);
        double amt = s.pip * u.magic * Harm.mendMore(u);
        if (kept <= 10 && Faces.turns(f, u, s.form, null, kept, kept <= 6 && p.top() - p.hp > amt * kept)) {
            f.tell(What.FLIPPED, u, s.form).n(kept).m(21 - kept).say("flips a " + kept);
            kept = 21 - kept;
        }
        int n = kept == 1 ? 0 : Math.max(1, Math.min(20, kept + small));
        f.tell(What.MEND_ROLL, u, s.form).n(kept).m(n).say("a " + kept + (n != kept ? " for " + n : ""));
        if (n == 0) return;
        if (kept >= Dice.critFrom(k, u)) {
            Move whole = s.with(d -> d.splash = 0.0);
            for (Unit x : Dice.living(u.team)) mendOn(u, whole, x, amt * n, f, s.form);
        } else {
            mendOn(u, s, p, amt * n, f, s.form);
        }
    }

    /** Is what the last blow took from the ally still hers to give back: since her own last turn ended? */
    static boolean fresh(Unit u, Unit p) {
        return p.notes.last != null && p.notes.last.when() >= u.notes.ended;
    }

    /**
     * What the last blow took from the ally since her own last turn ended is given back, never less than the move's own mend; if
     * that blow felled it, it stands up with the health it had.
     */
    private static void undo(Unit u, Move s, Unit p, Field f) {
        double amt = u.magic * s.mult * Harm.mendMore(u);
        Notes.Last last = p.notes.last;
        boolean fresh = fresh(u, p);
        if (p.hp <= 0) {
            p.stand(Math.max(1, fresh ? last.before() : 1));
            Harm.up(p);
            f.count("undone");
            f.tell(What.STANDS_UP, u, s.form).on(p).n(p.hp).say(p.name + " stands up as if it never fell (" + p.hp + ")");
            if (Grown.own(u, Own.WARY) != 0) Hits.warn(u, p, f);
            return;
        }
        if (fresh && last.lost() > amt) {
            amt = last.lost();
            f.count("undone");
        }
        p.notes.last = null;
        mendOn(u, s, p, amt, f, s.form);
    }

    /**
     * A mend, by its fields: rolled for (pip); taking the last blow back (undo); sharing the band's health out first (even); on
     * one or on all, with a rank's ground lit beside it; coming again on later turns, three such at the most; and a share of what
     * it truly mended dealt to their side, evenly, one roll of light against Ward (sears).
     */
    private static void heals(Unit u, Move s, List<Unit> group, Unit one, Field f) {
        String src = s.label();
        if (s.kind == Skill.Kind.REVIVE) {
            for (Unit p : u.team) {
                if (p.hp > 0) continue;
                p.stand(Stats.round(f.k.REVIVE_HP * p.maxHp));
                Harm.up(p);
                f.log.stoodUp(p);
                f.note("    " + p.name + " stands up (" + p.hp + ")");
            }
        }
        List<Unit> band = Dice.living(u.team);
        int was = 0;
        for (Unit p : band) was += p.hp;
        if (u.style == UnitDef.Style.DAWN) u.dawn = true;
        if (s.pip != 0) {
            hopeful(u, s, one, f);
        } else if (s.undo) {
            undo(u, s, one, f);
        } else {
            if (s.ground != null) {
                Unit at = group.get(0);
                for (Thing th : Field.things(u.team, Thing.Kind.GROUND)) if (th.ground == s.ground) f.ends(th, 0);
                Thing th = Throws.ground(u, s, Bodies.row(at), at.side);
                f.lay(u, th);
                f.tell(What.LAID, u, src).thing(th).rank(th.rank).n(th.turns).say(s.ground.word + " on " + (at.side == Unit.PARTY ? "your " : "their ") + Bodies.row(at).word + " rank");
            }
            if (s.even) {
                int most = 0;
                for (Unit p : band) most += p.maxHp;
                double x = was / (double) most;
                f.count("evened");
                for (Unit p : band) p.hp = Math.max(1, Math.min(p.top(), Stats.round(x * p.maxHp)));
                int share = (int) Math.rint(100 * x);
                f.tell(What.EVENED, u, src).n(share).say("the band's health is shared out: " + share + "% each");
            }
            double amt = (s.magic ? u.magic : u.power) * s.mult * Harm.mendMore(u);
            for (Unit p : s.target == Skill.Target.ALLIES ? band : List.of(one)) mendOn(u, s, p, amt, f, src);
        }
        if (s.lasts != 0) {
            Thing least = null;
            int mine = 0;
            for (Thing th : u.things) {
                if (th.kind != Thing.Kind.CAST || !th.src.equals(src)) continue;
                mine++;
                if (least == null || th.turns < least.turns) least = th;
            }
            if (mine >= 3) f.ends(least, 0);
            Thing th = new Thing(Thing.Kind.CAST, u, s.lasts, src);
            th.s = s.with(d -> {
                d.lasts = 0;
                d.mult = s.mult * s.lastsX;
            });
            f.lay(u, th);
            f.tell(What.LAID, u, src).thing(th).n(th.turns).quiet();
        }
        f.note("  " + u.name + " " + src);
        List<Unit> live = Bodies.above(u);
        if (s.then != null && !live.isEmpty()) Throws.then(u, s, f);
        int now = 0;
        for (Unit p : band) now += p.hp;
        double n = (now - was) * s.sears;
        if (!live.isEmpty() && n > 0) {
            Move x = Move.plain(f.data.strike(), src, d -> {
                d.mult = n / live.size() / u.magic / u.out;
                d.magic = true;
                d.element = Skill.Element.LIGHT;
                d.target = Skill.Target.ALL;
                d.area = Skill.Area.BOTH;
            });
            Throws.roll(u, x, live, 1.0, new Cast(u, x, true), f, 0);
        }
    }

    // ---- moves on the band

    /**
     * A move on the band, or one that rolls against nobody: a mend, a shield, shut faces, a taunt, a rally, a mark, a watch, a
     * pit, a call, the Revival, as today's rules play them, with what growth's fields add.
     */
    static void support(Unit u, Move s, List<Unit> group, Unit one, Field f, double paid) {
        String src = s.label();
        List<Unit> allies = Dice.living(u.team);
        Cast c = new Cast(u, s, false);
        c.paid = paid;
        c.place = group == null && one != null ? Place.body(one) : null;
        switch (s.kind) {
            case HEAL, REVIVE -> heals(u, s, group, one, f);
            case SHIELD -> {
                if (s.hold != 0) {
                    Mark m = f.wears(one, Mark.WAITS, Mark.UNTIL_USED, u, src).x(s.hold);
                    m.left = s.turns;
                    m.leftover = s.leftover != 0;
                    m.stead = s.stead;
                    m.wander = s.wander;
                } else {
                    double amt = u.magic * s.mult * Harm.shieldMore(u) + s.plus;
                    Harm.shield(u, one, amt, s.turns, src, s);
                    f.log.shield(u, s, one);
                    if (s.shareShield != 0 && s.shareTo == Move.Share.BAND) {
                        for (Unit p : allies) {
                            if (p == one) continue;
                            Harm.shield(u, p, amt * s.shareShield, s.turns, src, s);
                            f.tell(What.SHIELDED, u, src).on(p).n(Stats.round(amt * s.shareShield)).quiet();
                        }
                    }
                }
                if (s.hold != 0) f.note("  " + u.name + " " + src + " on " + one.name);
            }
            case BULWARK -> {
                double amt = s.mult * u.maxHp * Harm.shieldMore(u) + s.plus;
                if (s.shareTo == Move.Share.POOL) {
                    for (Thing th : Field.things(u.team, Thing.Kind.POOL)) f.ends(th, 0);
                    Thing th = new Thing(Thing.Kind.POOL, u, s.turns, src);
                    th.amt = amt;
                    f.lay(u, th);
                    f.tell(What.LAID, u, src).thing(th).n((int) amt).quiet();
                } else {
                    Harm.shield(u, u, amt, s.turns, src, s);
                }
                f.log.used(u, s);
            }
            case RALLY, PROVOKE, WATCH, SNARE, COVER, SHUT, TAUNT -> {
                f.log.used(u, s);
                if (s.kind == Skill.Kind.RALLY && s.mult != 0 && s.leaves == null) {
                    for (Unit p : allies) f.wears(p, Mark.LENT, s.turns + (p != u ? 1 : 0), u, src).x((int) s.mult);
                }
                if (s.kind == Skill.Kind.PROVOKE) for (Unit e : Bodies.above(u)) {
                    if (e.big) goadedByAll(u, s, f);
                    else Turns.hasty(e, u, s.mult, f, src);
                }
            }
            case MARK -> markOn(u, s, one, f);
            default -> throw new IllegalArgumentException(s.name + " is no move on the band");
        }
        if (s.shutBy != null) shut(u, s, f);
        if (s.kind == Skill.Kind.TAUNT || s.taunts != 0) goadedByAll(u, s, f);
        if (s.stance != null) {
            Throws.takeStance(u, s, s.stance == Words.Stance.VEIL && group != null && !group.isEmpty() ? group.get(0).stands() : null, f);
            if (s.stance == Words.Stance.AWAY) {
                u.at = UnitDef.Rank.AWAY;
                f.tell(What.RUNS_OUT, u, src).on(u).quiet();
            }
        }
        if (s.leaves != null) leave(u, s, f);
        Throws.moment(u, s, Words.When.WHOLE, c, f);
        for (Cast.Free x : c.strikers) f.todo.add(() -> Throws.freeBlow(f, x));
    }

    /** A taunt: for the move's turns every enemy blow at one comes at him, the shown ones too; with jeer they are Clumsy. */
    private static void goadedByAll(Unit u, Move s, Field f) {
        int n = (s.taunts != 0 ? s.taunts : s.turns) + (int) Param.ustat(u, "taunt", 0);
        u.taunt = Math.max(u.taunt, n);
        if (s.jeer) f.wears(u, Mark.JEER, n, u, s.label());
        for (Unit e : u.opp) {
            if (e.hp > 0) for (Intent it : e.intents) {
                if (it.skill.kind == Skill.Kind.ATTACK && it.skill.target == Skill.Target.ONE && it.target != u) {
                    it.target = u;
                    f.log.shows(e, it);
                }
            }
        }
    }

    /**
     * Faces of the enemies' dice are shut: a number, one for each of its turns, his own die rolled now (the best of shut_dice and
     * WALL_DICE more; he may flip it), or none yet and then the highest rolled at him. Laid again while the like stands: a number
     * rolled keeps the higher.
     */
    private static void shut(Unit u, Move s, Field f) {
        String src = s.label();
        Thing old = null;
        for (Thing th : u.things) if (old == null && th.kind == Thing.Kind.SHUT && th.src.equals(src)) old = th;
        int n = 0;
        List<Integer> rows = new ArrayList<>(0);
        switch (s.shutBy) {
            case ROLL -> {
                int[] ds = new int[s.shutDice + Grown.step(u, Own.WALL_DICE)];
                for (int i = 0; i < ds.length; i++) ds[i] = f.rng.d20();
                f.tell(What.DICE, u, src).faces(ds.clone()).quiet();
                n = Arrays.stream(ds).max().orElse(0);
                int low = Arrays.stream(ds).min().orElse(0);
                if (21 - low > n && Faces.turns(f, u, src, null, low, n <= 9)) {
                    f.tell(What.FLIPPED, u, src).n(low).m(21 - low).quiet();
                    n = 21 - low;
                }
                if (old != null && s.shutBeaten) n = Math.max(n, old.n);
            }
            case FACES -> {
                n = s.shut[0];
                for (int i = 1; i < s.shut.length; i++) rows.add(s.shut[i]);
            }
            case HIGHEST -> { }
        }
        if (old != null) f.ends(old, 0);
        Thing th = new Thing(Thing.Kind.SHUT, u, s.shutBeaten ? 99 : s.turns, src);
        th.n = n;
        th.band = s.shutBand;
        th.x = s.crash;
        th.next.addAll(rows);
        th.wall = s.shutBeaten ? Thing.Wall.BEATEN : s.shutBy == Move.Shuts.HIGHEST ? Thing.Wall.HIGHEST : Thing.Wall.PLAIN;
        f.lay(u, th);
        f.tell(What.FACES_SHUT, u, src).thing(th).n(n).word(s.shutBand ? "band" : "him")
                .say(n != 0 ? "faces 1 to " + n + " do nothing to " + (s.shutBand ? "the band" : "him") : "each die at him must beat the one before");
    }

    /** A quarry is marked: one at a time (MARK_COUNT 2: the next in its rank too, else the healthiest other). */
    private static void markOn(Unit u, Move s, Unit t, Field f) {
        for (Unit e : u.opp) if (e.quarryBy == u.slot) e.quarry = 0;
        Hits.setMark(u, t, s.turns, s.mark, s.label(), f);
        if (Grown.own(u, Own.MARK_COUNT) < 2) return;
        List<Unit> others = Bodies.above(u);
        others.remove(t);
        Unit near = null, best = null;
        for (Unit e : Bodies.ring(t, others)) {
            if (near == null && e.stands() == t.stands()) near = e;
            if (best == null || e.hp > best.hp || (e.hp == best.hp && e.slot < best.slot)) best = e;
        }
        Unit e = near != null ? near : best;
        if (e != null) Hits.setMark(u, e, s.turns, s.mark, s.label(), f);
    }

    // ---- what a move leaves beside the band

    /** The last enemy that fell, never a big one, stands up as a friend: a plain blow with its own strength at x of it. */
    static void befriend(Thing th, Field f) {
        Unit e = null;
        for (Unit x : f.gone) if (!x.big) e = x;
        if (e == null) return;
        Unit u = th.by, by = e;
        boolean magic = e.magic > e.power;
        th.s = Move.plain(f.data.strike(), e.name, d -> {
            d.mult = th.x * (magic ? by.magic : by.power) * by.out / ((magic ? u.magic : u.power) * u.out);
            d.magic = magic;
            d.thrown = by.rank == UnitDef.Rank.BACK;
        });
        th.name = e.name;
    }

    /**
     * What a move leaves beside the band: a beast that strikes as its owner's turn starts, a wall of stone, a banner, a pit, a
     * watch, a die for the band, a friend (the last enemy that fell). A second of the kind takes the first one's place.
     */
    static void leave(Unit u, Move s, Field f) {
        Move.Leaves w = s.leaves;
        String src = s.label();
        Thing.Kind kind = switch (w.what()) {
            case BEAST, FRIEND -> Thing.Kind.BEAST;
            case WALL -> Thing.Kind.WALL;
            case BANNER -> Thing.Kind.BANNER;
            case SNARE -> Thing.Kind.SNARE;
            case WATCH -> Thing.Kind.WATCH;
            case DIE -> Thing.Kind.DIE;
        };
        for (Thing th : new ArrayList<>(u.things)) if (th.kind == kind) f.ends(th, 0);
        Thing th = new Thing(kind, u, w.turns(), src);
        th.n = w.n() != null ? w.n() : 1;
        th.x = w.x();
        th.name = src;
        String says;
        switch (w.what()) {
            case BEAST -> {
                th.s = Move.plain(f.data.strike(), src, d -> {
                    d.mult = th.x;
                    d.magic = true;
                    d.element = Skill.Element.FIRE;
                    d.kw = w.n() != null && w.n() != 0 ? Skill.Keyword.BURN : null;
                });
                says = src + " stands beside the band";
            }
            case FRIEND -> {
                befriend(th, f);
                says = th.s != null ? th.name + " stands beside the band" : "the next that falls gets up";
            }
            case WATCH -> {
                th.s = s.with(d -> {
                    d.kind = Skill.Kind.ATTACK;
                    d.target = Skill.Target.ONE;
                    d.leaves = null;
                });
                says = "whoever moves is shot";
            }
            case DIE -> {
                int[] ds = new int[w.n() != null ? w.n() : 1];
                for (int i = 0; i < ds.length; i++) ds[i] = f.rng.d20();
                f.tell(What.DICE, u, src).faces(ds.clone()).quiet();
                th.n = Arrays.stream(ds).max().orElse(0);
                if (th.n <= 10 && Faces.turns(f, u, src, null, th.n, th.n <= 9)) {
                    f.tell(What.FLIPPED, u, src).n(th.n).m(21 - th.n).quiet();
                    th.n = 21 - th.n;
                }
                says = "the band's die is a " + th.n;
            }
            case WALL -> says = "a wall stands before your front rank";
            case BANNER -> says = "the banner lends a d" + th.n;
            case SNARE -> says = "a pit opens before the band";
            default -> throw new IllegalStateException();
        }
        f.lay(u, th);
        f.tell(What.LAID, u, src).thing(th).n(th.n).word(th.name).say(says);
    }

    /**
     * A creature's move in his hands: its own share of his Power, against Armour, storm; a blade's in front, what was shot, thrown
     * or cast at anyone, with no lower die; a sweep on their front rank, a volley on either, a burst on all; a howl or a chant is
     * a plain Rally; a mend mends the most hurt.
     */
    static Move loot(Field f, Skill it) {
        if (it.kind != Skill.Kind.ATTACK && it.kind != Skill.Kind.HEAL) {
            return f.growth.move("Rally", java.util.Map.of(), java.util.Map.of(), "Warrior").with(d -> {
                d.freeUse = true;
                d.quick = 0;
            });
        }
        return Move.plain(f.data.strike(), it.name, d -> {
            d.mult = it.mult;
            d.element = Skill.Element.STORM;
            d.freeUse = true;
            if (it.kind == Skill.Kind.HEAL) {
                d.kind = Skill.Kind.HEAL;
                d.target = Skill.Target.ALLY;
                d.element = null;
                return;
            }
            boolean far = it.magic || it.arrow || it.thrown || it.leap || it.omen;
            d.target = it.target;
            d.thrown = far;
            d.kw = it.kw == Skill.Keyword.CHILL ? Skill.Keyword.CHILL : null;
            d.chance = 0.5;
            if (it.target == Skill.Target.ALL) {
                d.area = it.area == Skill.Area.FRONT ? Skill.Area.FRONT : it.area == Skill.Area.BACK ? Skill.Area.RANK : far ? Skill.Area.BOTH : Skill.Area.FRONT;
                d.thrown = true;
            }
        });
    }

    // ---- class powers

    /** After a class power (Grit, Draw Deep; Daybreak's own does it itself): its rows, then what waited. */
    static void powered(Unit u, Field f) {
        if (u.hp > 0) Rows.event(u, Words.When.POWER, new Blow(u, null, null, null), f);
        f.whole();
    }

    /** How many a Daybreak's roll holds. */
    private static int held(List<Roll.Reading> out) {
        int n = 0;
        for (Roll.Reading o : out) if (o.degree >= Dice.HIT) n++;
        return n;
    }

    /** The die of a Daybreak the simulated player would turn: the one that holds most, when that is more than now; -1 for none. */
    static int wiseDawn(Rules k, Roll r) {
        int base = held(r.readings), best = -1, most = 0;
        for (int i = 0; i < r.dice.length; i++) {
            int n = held(r.read(k, r.alt(i)));
            if (best < 0 || n > most) {
                best = i;
                most = n;
            }
        }
        return most > base ? best : -1;
    }

    /**
     * The Healer's Daybreak with growth: one roll read against every enemy's Ward: an undead it hits cowers, a living one is
     * dazzled till her next turn is over. Draws as today's: the d20, a second if a body makes it two, her Chill's d4, then the
     * Buffet d4 of each; she may flip.
     */
    static void daybreak(Unit u, List<Unit> targets, Field f) {
        Rules k = f.k;
        Fight.Result res = f.fight.result;
        Move s = Move.full(f.data.daybreak());
        int first = f.rng.d20();
        Dice.Terms[] ts = new Dice.Terms[targets.size()];
        boolean two = false;
        for (int i = 0; i < ts.length; i++) {
            ts[i] = Dice.rolled(k, u, targets.get(i), s, false);
            two |= ts[i].mode() != 0;
        }
        int[] dice = two ? new int[]{first, f.rng.d20()} : new int[]{first};
        int chill = u.chill > 0 ? f.rng.d4() : 0, bless = u.d4Owed ? f.rng.d4() : 0;
        bless += Faces.diceOn(u, f);
        u.d4Owed = false;
        int[] buffs = new int[ts.length];
        for (int i = 0; i < buffs.length; i++) buffs[i] = targets.get(i).buffet > 0 ? f.rng.d4() : 0;
        Roll r = new Roll(k, u, s, targets, ts, dice, chill, bless, buffs, null);
        if (u.flips > 0) {
            int die = f.asks.flip(r);
            if (die >= 0) {
                r.flipped = r.dice[die];
                r.dice = r.alt(die);
                r.readings = r.read(k, r.dice);
                u.flips--;
                res.flips++;
            }
        }
        f.log.rolled(r);
        Cast c = new Cast(u, s, false);
        int undead = 0;
        for (Roll.Reading o : r.readings) if (o.degree >= Dice.HIT && o.target.undead) undead++;
        if (undead >= 2) res.deeds.add(UnitDef.Style.DAWN);
        for (Roll.Reading o : r.readings) {
            Unit t = o.target;
            boolean held = o.degree >= Dice.HIT;
            res.degrees[Unit.PARTY][held ? Dice.HIT : Dice.GRAZE]++;
            if (held) {
                c.landed.add(t);
                if (t.undead) {
                    t.cower = (int) Param.param(k, u, "DAYBREAK");
                    res.cowed++;
                } else {
                    t.dazzle = Math.max(t.dazzle, 2);
                    t.dazzleBy = u.slot;
                }
            }
            f.log.held(r, o, held && t.undead);
            if (held && !t.undead) f.tell(What.STATUS, u, s.name).on(t).word("dazzle").n(2).quiet();
        }
        u.anthem = false;
        Attack.spent(f, u);
        Rows.event(u, Words.When.POWER, new Blow(u, null, s, c), f);
        f.whole();
    }

    // ---- the quick action

    /** A potion thrown: at an enemy one roll against Ward, light, as much as it would mend of her own full health on a hit. */
    static final String POTION = dev.fragment.rpg.rules.Fight.THROWN;

    static Move potion(Unit u, Field f) {
        return Move.plain(f.data.strike(), POTION, d -> {
            d.magic = true;
            d.element = Skill.Element.LIGHT;
            d.mult = f.k.POTION * u.maxHp / u.magic / u.out;
            d.freeUse = true;
        });
    }

    /** Is there a potion she may throw: one of the band's, or from step 3 the first each fight, which is not spent? */
    static boolean mayThrow(Unit u, Field f) {
        int w = Grown.step(u, Own.THROW_POTION);
        return w > 0 && (f.fight.supplies.potions > 0 || w >= 3 && !u.notes.threw);
    }

    /** A potion of the band's thrown at an ally, or from step 2 at an enemy. */
    static void throwPotion(Unit u, Unit t, Field f) {
        boolean free = Grown.step(u, Own.THROW_POTION) >= 3 && !u.notes.threw;
        u.notes.threw = true;
        if (!free) f.fight.supplies.potions--;
        f.count("potion thrown");
        String src = Grown.cardOf(u, Own.THROW_POTION);
        if (t.side == Unit.PARTY) {
            Harm.restore(u, t, Stats.round(f.k.POTION * t.maxHp), f, src);
            return;
        }
        f.note(u, src, "a potion at " + t.name);
        Move s = potion(u, f);
        Throws.roll(u, s, List.of(t), 1.0, new Cast(u, s, true), f, 0);
        f.whole();
    }

    /** A stolen move is used, as the quick action. */
    static void useLoot(Unit u, Move s, List<Unit> group, Unit one, Field f) {
        u.notes.loot = null;
        f.count("loot used");
        f.log.action(u, s, group != null ? null : one);
        f.note("  " + u.name + " strikes with the stolen " + s.name);
        if (s.kind == Skill.Kind.ATTACK) Throws.use(u, s, group, one, f, 0.0);
        else support(u, s, group, one, f, 0.0);
        f.whole();
    }

    /** A move with a quick use left this fight is used as the quick action. */
    static void quick(Unit u, Move s, List<Unit> group, Unit one, Field f) {
        u.notes.quick.merge(s.name, 1, Integer::sum);
        f.count("quick:" + s.label());
        f.log.action(u, s, group != null ? null : one);
        double paid = pay(u, s, f);
        support(u, f.k.points() ? Learned.spellCast(u, s, f) : s, group, one, f, paid);
        if (Grown.own(u, Own.QUICK_SELF) != 0 && s.kind == Skill.Kind.SHIELD && one != u) {
            double amt = 0.5 * u.magic * s.mult * Harm.shieldMore(u);
            Harm.shield(u, u, amt, s.turns, s.label(), s);
            f.tell(What.SHIELDED, u, s.label()).on(u).n(Stats.round(amt)).quiet();
        }
        f.whole();
    }

    /** May this move be the quick action now: has it a use left this fight? */
    static boolean mayQuick(Unit u, Move s) {
        return s.quick != 0 && s.kind != Skill.Kind.ATTACK && u.notes.quick.getOrDefault(s.name, 0) < s.quick;
    }
}
