package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.List;

/**
 * What things do in a fight (Rules.THINGS): the verbs only a thing has, the moments a fight has for them, and the bottles of the belt. The twin of
 * sections 3 to 5 of the reference model's {@code rules/things.py}. Everything else a thing does is said in the words cards are said in, and done where
 * theirs is.
 *
 * <p>What a thing did is told with its own name as the event's source ({@link Grew#src}), whichever kind of event it is; {@link What#THING} is for what no
 * other kind tells.
 */
final class Gear {
    private Gear() { }

    /** A hero's own strength, whatever its class: the larger of Power and Magic. */
    static double best(Unit u) {
        return Math.max(u.power, u.magic) * u.out;
    }

    /** One of a thing's own doings, for {@link Grew}: {@code word} says which, as {@link What#THING} lists them. */
    private static Grew.Note told(Field f, Unit u, String src, String word) {
        return f.tell(What.THING, u, src).on(u).word(word);
    }

    /** A thing has done its work once more, for the tallies. */
    private static void fired(Field f, String src) {
        f.count("thing:" + src);
    }

    // ================================================================================= the verbs only a thing has ({@link Verbs#run} calls them)

    /** It acts when the move in hand is whole, beside its own turn, n times; quick: with a quick action of its own before the first. */
    static void act(Unit u, Unit p, Row.Deed d, Field f, String src) {
        int n = d.n(1);
        if (p.hp <= 0 || !Bodies.any(u.opp)) return;
        f.tell(What.ACTS_NOW, u, src).on(p).n(n).say(p.name + " acts at once" + (n == 2 ? ", twice" : ""));
        f.todo.add(() -> f.rounds.actNow(p, n, d.quick));
    }

    /** Nobody aims at it until its n-th move that rolls at an enemy ({@link #shows}). */
    static void hide(Unit u, Unit p, Row.Deed d, Field f, String src) {
        f.wear(p, Mark.UNSEEN, Mark.UNTIL_USED, u, src).n = d.n(1);
        f.tell(What.WEARS, u, src).on(p).word(Mark.UNSEEN).n(Mark.UNTIL_USED).say("nobody aims at " + p.name);
    }

    /** Its place in the order is before everyone's, in round 1 too when the enemies open it. */
    static void first(Unit u, Unit p, Field f, String src) {
        int most = Integer.MIN_VALUE;
        for (Unit x : f.party) most = Math.max(most, x.order);
        for (Unit x : f.foes) most = Math.max(most, x.order);
        p.order = most + 1;
        p.notes.first = true;
        told(f, u, src, "first").on(p).say(p.name + " goes first");
    }

    /** Every blow at one goes at it, for so many of its turns. */
    static void taunt(Unit u, Unit p, Row.Deed d, Field f, String src) {
        p.taunt = Math.max(p.taunt, d.turns);
        told(f, u, src, "taunt").on(p).n(d.turns).say("they all aim at " + p.name);
    }

    static void empty(Unit u, Unit p, Field f, String src) {
        p.mana = 0.0;
        told(f, u, src, "empty").on(p).say(p.name + " has no mana");
    }

    /** A Burn as large as its bearer hits, whatever its class: x of the larger of its Power and its Magic a turn. */
    static void ignite(Unit u, Unit t, Row.Deed d, Field f, String src) {
        if (t.hp <= 0) return;
        boolean was = t.burnT > 0;
        t.burnT = Math.max(t.burnT, d.turns + Grown.step(u, Own.BURN_MORE));
        t.burnD = Math.max(t.burnD, d.x * best(u));
        t.burnBy = u.slot;
        f.tell(What.STATUS, u, src).on(t).word("burn").n(t.burnT).say(t.name + ": burn");
        Harm.laid(u, t, "burn", was, f);
    }

    /** x of what the blow did waits for the next mend ({@link #rings}), the last few blows alone; it will go to so many of the band. */
    static void store(Unit u, Row.Deed d, Blow b, Field f, String src) {
        List<Double> kept = u.notes.bell;
        kept.add(d.x * b.dmg);
        while (kept.size() > d.max) kept.remove(0);
        u.notes.bellSrc = src;
        u.notes.bellN = d.n(1);
        int waits = (int) sum(kept);
        told(f, u, src, "stores").n(waits).say(waits + " waits for the next heal");
    }

    private static double sum(List<Double> of) {
        double[] xs = new double[of.size()];
        for (int i = 0; i < xs.length; i++) xs[i] = of.get(i);
        return Stats.sum(xs, xs.length);
    }

    /** What a potion mends (Rules.POTION), of whoever drinks. */
    static void gulp(Unit u, Unit p, Field f) {
        Harm.mend(f, u, p, Stats.round(f.k.POTION * p.maxHp), 0);
    }

    static void fill(Unit u, Unit p, Field f, String src) {
        double had = p.mana;
        p.mana = p.maxMana;
        f.tell(What.MANA, u, src).on(p).n((int) (p.mana - had)).say(p.name + ": " + (int) p.mana + " mana");
    }

    /** Until its owner's next turn nobody of either side reaches a back rank that has a front ({@link #fog(Unit)}). */
    static void fog(Unit u, Row.Deed d, Field f, String src) {
        Thing th = f.lay(u, new Thing(Thing.Kind.FOG, u, d.turns, src));
        f.tell(What.LAID, u, src).thing(th).n(d.turns).say("fog before both back rows");
    }

    /** One of the fallen stands again. */
    static void rouse(Unit u, Unit p, Row.Deed d, Field f, String src) {
        if (p.hp > 0) return;
        p.stand(Math.max(1, Stats.round(d.x * p.maxHp)));
        Harm.up(p);
        f.tell(What.STANDS_UP, u, src).on(p).n(p.hp).say(p.name + " stands up (" + p.hp + ")");
    }

    // ================================================================================= the moments of a fight

    /** The fight begins, the order rolled, before the enemies show their first moves: the heroes' rows of start, in seat order. */
    static void starts(Field f) {
        everyHero(f, Words.When.START);
    }

    /** A round begins, the enemies' moves shown: the rows of round. (What the band carries works whether its bearer stands or not.) */
    static void rounds(Field f) {
        everyHero(f, Words.When.ROUND);
    }

    private static void everyHero(Field f, Words.When when) {
        for (Unit u : f.party) if (u.hero && u.grown != null) Rows.event(u, when, new Blow(u, null, null, null), f);
    }

    /** How far before everyone a unit's place in this round's order is, beside its number. */
    static int ahead(Unit u, int round) {
        return round == 1 && u.notes != null && u.notes.first ? 2000 : 0;
    }

    /** (RUSH) How many actions more this turn has: one in the first round. */
    static int rushes(Unit u, int round, Field f) {
        if (round != 1 || !u.hero || Grown.step(u, Own.RUSH) == 0) return 0;
        String src = Grown.cardOf(u, Own.RUSH);
        fired(f, src);
        f.tell(What.ONE_MORE, u, src).on(u).say("two actions");
        return 1;
    }

    /** (RUSH 1) Does it sit out this turn: that of the second round? */
    static boolean rests(Unit u, int round, Field f) {
        if (round != 2 || !u.hero || Grown.step(u, Own.RUSH) != 1) return false;
        told(f, u, Grown.cardOf(u, Own.RUSH), "rests").say("no turn this round");
        return true;
    }

    /** A member rolls at an enemy (c: the use of a move): a cloak that hides it from sight for so many moves counts it, once, and falls with the last. */
    static void shows(Unit u, Cast c, Field f) {
        Mark w = u.worn.get(Mark.UNSEEN);
        if (w == null || w.turns < Mark.UNTIL_USED || w.cast == c) return;
        w.n--;
        w.cast = c;
        if (w.n > 0) return;
        u.worn.remove(Mark.UNSEEN);
        f.tell(What.SHEDS, u, w.src).on(u).word(Mark.UNSEEN).n(1).say(u.name + " can be seen");
    }

    /** Is a move this enemy shows aimed at this member alone? */
    static boolean aimsAt(Unit e, Unit u) {
        for (Intent it : e.intents) if (it.skill.kind == Skill.Kind.ATTACK && it.skill.target == Skill.Target.ONE && it.target == u) return true;
        return false;
    }

    /** A Strike as his action: what it is struck with is counted; a shot must be loaded again. */
    static void uses(Unit u, Move s, Field f) {
        if (!s.strike) return;
        if (s.weapon != null) fired(f, s.weapon);
        if (Grown.step(u, Own.LOADED) != 0) u.notes.empty = true;
    }

    /** Any other move loads it. */
    static void loads(Unit u, Field f) {
        if (!u.notes.empty) return;
        u.notes.empty = false;
        told(f, u, Grown.cardOf(u, Own.LOADED), "loaded").say("loaded again");
    }

    /** A move that is no Strike has been used, by the turn's action or its quick one: it loads a shot, and the rows of spell are read. */
    static void spell(Unit u, Move s, Field f) {
        if (s.strike || u.hp <= 0) return;
        loads(u, f);
        Rows.event(u, Words.When.SPELL, new Blow(u, null, s, null), f);
    }

    /** (SPARKS) His turn starts: so many sparks more, those of four turns at most. */
    static void spark(Unit u, Field f) {
        int more = Grown.step(u, Own.SPARKS), n = Math.min(4 * more, u.notes.sparks + more);
        if (n <= u.notes.sparks) return;
        u.notes.sparks = n;
        told(f, u, Grown.cardOf(u, Own.SPARKS), "sparks").n(n).say(n + (n == 1 ? " spark" : " sparks"));
    }

    /** The Strike as it throws the sparks he has: so many dice (one at the least), each at the share the thing names. quiet: it is only weighed. */
    static Move sparks(Unit u, Move s, boolean quiet) {
        int n = Math.max(1, u.notes.sparks);
        if (!quiet) u.notes.sparks = 0;
        return s.with(d -> {
            d.dice = n;
            if (n == 1) d.mult = s.mult * s.each;
        });
    }

    /**
     * A mend of hers is done: what her Strikes have stored goes with it, to the one it was for; of a mend for several (p null) to the most hurt. With a
     * great bell the others have as much, the most hurt first.
     */
    static void rings(Unit u, Unit at, Field f) {
        if (u.notes.bell.isEmpty()) return;
        double kept = sum(u.notes.bell);
        u.notes.bell.clear();
        Unit p = at != null && at.hp > 0 ? at : Bodies.mostHurt(u.team);
        List<Unit> to = Dice.living(u.team);
        to.remove(p);
        to.sort(Bodies::hurt);
        to.add(0, p);
        for (Unit x : to.subList(0, Math.min(to.size(), u.notes.bellN))) Harm.restore(u, x, Stats.round(kept * Harm.mendMore(u)), f, u.notes.bellSrc);
    }

    /** A member has fallen: the others' rows of it, in seat order. */
    static void friendFalls(Unit t, Unit by, Field f) {
        for (Unit h : t.team) {
            if (h == t || !h.hero || h.hp <= 0 || h.grown == null) continue;
            Blow x = new Blow(h, null, null, null).ally(t);
            x.by = by;
            Rows.event(h, Words.When.FRIEND_FALLS, x, f);
        }
    }

    // ---- one more turn

    /**
     * (LAST_ACT) What would fell him leaves him one turn first, once a fight: he stands at 1, and nothing fells him until that turn is over. It comes when
     * the move in hand is whole; now: a Burn brought him down as his own turn began, and that is the one.
     */
    static boolean catches(Unit t, Field f, boolean now) {
        Notes.Candle w = t.notes.candle;
        int turns = Grown.step(t, Own.LAST_ACT);
        if (!t.hero || w == Notes.Candle.OUT || w == Notes.Candle.WHOLE && turns == 0) return false;
        t.hp = 1;
        t.killer = null;
        if (w != Notes.Candle.WHOLE) return true;
        String src = Grown.cardOf(t, Own.LAST_ACT);
        t.notes.candle = now ? Notes.Candle.NOW : Notes.Candle.LIT;
        fired(f, src);
        f.tell(What.CAUGHT, t, src).on(t).n(turns).word("candle").say((turns == 1 ? "one more turn" : "two more turns") + " first (1 left)");
        if (!now) f.todo.add(() -> {
            f.rounds.actNow(t, turns, true);
            burnsDown(t, f, false);
        });
        return true;
    }

    /** Is this the turn he was left, not mended yet? */
    static boolean dying(Unit p) {
        return p.hp == 1 && p.notes != null && (p.notes.candle == Notes.Candle.LIT || p.notes.candle == Notes.Candle.NOW);
    }

    /** The turn he was left is over (own: it was the one of the order). Who was not mended in it falls now, unless the fight is won. */
    static void burnsDown(Unit p, Field f, boolean own) {
        if (p.notes.candle != (own ? Notes.Candle.NOW : Notes.Candle.LIT)) return;
        int turns = Grown.step(p, Own.LAST_ACT);
        if (own && turns > 1) f.rounds.actNow(p, turns - 1, true);
        p.notes.candle = Notes.Candle.OUT;
        if (p.hp != 1 || !Bodies.any(p.opp)) return;
        p.hp = 0;
        told(f, p, Grown.cardOf(p, Own.LAST_ACT), "out").say("it goes out");
        Harm.fallen(p, null, f, null);
        f.whole();
    }

    // ---- how a roll is read

    /** (ALL_CRIT) The roll is settled: were hits of it read as crits for a ring's sake? Told once a roll for whoever wears it. */
    static void glass(Roll r, Field f) {
        Unit att = r.actor;
        List<Unit> told = new ArrayList<>(0);
        for (Roll.Reading o : r.readings) {
            Unit h = att.side == Unit.PARTY ? att : o.target;
            int w = Grown.step(h, Own.ALL_CRIT);
            if (o.degree != Dice.CRIT || w == 0 || h != att && w != 1 || told.contains(h)
                    || Dice.degree(f.k, o.kept, o.face, o.terms.need(), o.terms.spell(), Dice.critFrom(f.k, att, o.target, r.skill)) != Dice.HIT) continue;
            told.add(h);
            String src = Grown.cardOf(h, Own.ALL_CRIT);
            fired(f, src);
            told(f, h, src, "crit").on(o.target).say(h == att ? "a crit" : "a crit at " + h.name);
        }
    }

    /** (CROWN) The first blow of a fight that would take SIDE_AT of a member's health or more, past its shield, does nothing. */
    static boolean crowned(Unit t, int dmg, Field f) {
        if (f.crowned || dmg - t.shield < f.k.SIDE_AT * t.maxHp) return false;
        Unit h = null;
        for (Unit x : t.team) if (h == null && x.hero && Grown.step(x, Own.CROWN) != 0) h = x;
        if (h == null) return false;
        f.crowned = true;
        String src = Grown.cardOf(h, Own.CROWN);
        fired(f, src);
        told(f, h, src, "crown").on(t).n(dmg).say(dmg + " at " + t.name + " does nothing");
        return true;
    }

    /** Does fog stand before the back ranks of the fight this unit is in? */
    static boolean fog(Unit u) {
        List<Unit> band = u.side == Unit.PARTY ? u.team : u.opp;
        if (band != null) for (Unit h : band) {
            if (h.hp > 0) for (Thing th : h.things) if (th.kind == Thing.Kind.FOG) return true;
        }
        return false;
    }

    // ================================================================================= bottles

    /** A red one, drunk (it is off the belt already): the potion the rules have always had, told as it always was. */
    static void sip(Unit u, Field f) {
        Treasure.Item x = f.data.treasure().red();
        fired(f, x.id);
        Blow b = new Blow(u, null, null, null);
        for (Row.Deed d : x.deeds) Verbs.run(u, u, d, b, f, x.id);
        f.log.potion(u);
        share(u, x, f);
    }

    /** Any other bottle, as the turn's quick action. rank: the one it is thrown at; fallen: whom it is for; else null. */
    static void open(Unit u, Treasure.Item x, UnitDef.Rank rank, Unit fallen, Field f) {
        Hoard.off(f.fight.supplies, x);
        fired(f, x.id);
        told(f, u, x.id, "opens").on(fallen != null ? fallen : u).rank(rank).line("  " + u.name + " " + x.id);
        List<Unit> on = List.of(u);
        if (x.aim == Treasure.Aim.ROW) {
            on = Bodies.above(u);
            on.removeIf(e -> e.stands() != rank);
        } else if (x.aim == Treasure.Aim.FALLEN) {
            on = List.of(fallen);
        }
        Blow b = new Blow(u, null, null, null);
        for (Row.Deed d : x.deeds) for (Unit t : on) Verbs.run(u, t, d, b, f, x.id);
        if (x.aim == Treasure.Aim.SELF) share(u, x, f);
        f.whole();
    }

    /** (SHARE_DRINK) What he drinks, the friend who needs it most has too: health for the most hurt, mana for whoever has least of its own; 2: every friend. */
    private static void share(Unit u, Treasure.Item x, Field f) {
        int w = Grown.step(u, Own.SHARE_DRINK);
        if (w == 0) return;
        String src = Grown.cardOf(u, Own.SHARE_DRINK);
        List<Unit> near = Dice.living(u.team);
        near.remove(u);
        for (Row.Deed d : x.deeds) {
            if (d.verb == Words.Verb.GULP && !near.isEmpty()) {
                for (Unit p : w > 1 ? near : List.of(Bodies.mostHurt(near))) {
                    int was = p.hp;
                    gulp(u, p, f);
                    f.tell(What.MENDED, u, src).on(p).n(p.hp - was).m(p.hp).say(p.name + " drinks too (" + p.hp + ")");
                }
                fired(f, src);
            } else if (d.verb == Words.Verb.FILL) {
                List<Unit> dry = new ArrayList<>(near);
                dry.removeIf(p -> p.maxMana <= 0);
                if (w == 1 && dry.size() > 1) {
                    Unit least = null;
                    for (Unit p : dry) if (least == null || p.mana / p.maxMana < least.mana / least.maxMana) least = p;
                    dry = List.of(least);
                }
                for (Unit p : dry) fill(u, p, f, src);
                fired(f, src);
            }
        }
    }
}
