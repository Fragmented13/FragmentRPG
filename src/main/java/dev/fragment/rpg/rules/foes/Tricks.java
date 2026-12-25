package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.List;
import java.util.function.ToDoubleFunction;

/**
 * Where the rules, the stage and the interface ask the lands' creatures: every call into this package comes through here, and only while
 * Rules.FOES is on. In the order of a fight; what each does stands with the class that does it.
 */
public final class Tricks {
    private Tricks() { }

    /** A move in hand, and at whom (null: nobody, or several). */
    public record Turn(Skill skill, Unit at) { }

    // ---- a creature is made, a fight starts

    /** Its trick and a fresh state, for every enemy that is made. */
    public static void give(Unit u, Rules k) {
        Foes.Creature kind = k.foes().creature(u.name);
        u.trk = kind != null && k.TRICKS != 0 && u.stage >= k.TRICKS_FROM ? kind.trick() : null;
        u.tk = State.fresh(kind, u.trk);
    }

    /** A fight starts, every unit reset. An Eye looks at whoever has most Threat. */
    public static Ring starts(Fight f, List<Unit> foes, FightLog log) {
        Ring ring = new Ring(f.k, f.data, f.party, foes, f.supplies, log, f.result);
        for (Unit u : f.party) {
            u.ring = ring;
            Between.flowsAgain(u);
        }
        for (Unit e : foes) {
            e.ring = ring;
            e.tk = State.fresh(e.tk.kind, e.trk);
            Next.look(e, false);
        }
        return ring;
    }

    // ---- rounds and turns

    /** Before the moves of a round are shown: the giant that was freed strikes. False: there is none, and nothing happened. */
    public static boolean roundStarts(Ring ring) {
        if (ring.giant == null) return false;
        Between.roundStarts(ring);
        return true;
    }

    /** (A burden from home) So many more come as a round begins, of those the fight began with that are no big ones, in turn; from the first that stands. */
    public static void reinforce(Ring ring, int n) {
        Between.reinforce(ring, n);
    }

    /** Before a unit's upkeep. */
    public static void turnStarts(Unit u) {
        Between.turnStarts(u);
    }

    /** A member's mana flows again, if spores held it back (its turn is over, or it fell as it began). */
    public static void flowsAgain(Unit u) {
        Between.flowsAgain(u);
    }

    /** A member's action is whole, whatever it was; guard: it guarded. */
    public static void moved(Unit u, boolean guard) {
        Between.moved(u, guard);
    }

    /** A member's turn is over. */
    public static void turnEnds(Unit u) {
        Between.turnEnds(u);
    }

    /** After every action, before the falls are told: who was brought low changes. */
    public static void settle(Ring ring) {
        Between.settle(ring);
    }

    /** One creature has fallen. */
    public static void fell(Unit f) {
        Between.fell(f);
    }

    /** Is there room for one more on their side? */
    public static boolean roomLeft(Ring ring) {
        return Between.roomLeft(ring);
    }

    // ---- a creature's action

    /** The move a creature with a trick shows next, and at whom; null: it chooses as today's do. */
    public static Intent shows(Unit e, List<Unit> party, List<Unit> foes, Rng rng) {
        return Next.shows(e, party, foes, rng);
    }

    /** Is this action lost to its own trick? The move it showed waits. */
    public static boolean held(Unit e) {
        return Deeds.held(e);
    }

    /** What its trick makes of the move in hand; null: that was all. */
    public static Turn begins(Unit e, Skill s, Unit at, Rng rng) {
        return Deeds.begins(e, s, at, rng);
    }

    /** The bodies its move on one member reaches. */
    public static List<Unit> along(Unit e, Skill s, Unit at) {
        return Deeds.along(e, s, at);
    }

    /** Its attack is whole. */
    public static void ends(Unit e, Skill s) {
        Deeds.ends(e, s);
    }

    /** Its action is over, whatever became of it. */
    public static void acted(Unit e, Skill s) {
        Deeds.acted(e, s);
    }

    // ---- a roll and a blow

    /** Whom a member's move on one may be aimed at (from today's pool), and which sets one on several may cover. */
    public static List<Unit> reached(Unit u, List<Unit> pool, boolean melee) {
        return Reach.reached(u, pool, melee);
    }

    public static List<List<Unit>> covered(Unit u, List<List<Unit>> sets, boolean melee) {
        return Reach.covered(u, sets, melee);
    }

    /** Of the bodies a member's blade goes on to by itself, whom it reaches past what stands in the way. */
    public static List<Unit> past(Unit u, List<Unit> pool) {
        return Reach.past(u, pool);
    }

    /** Can this body be reached at all: is it not under the ground, while another of its side can be? */
    public static boolean stands(Unit u) {
        return Reach.stands(u);
    }

    /** The reasons for the higher (or the lower) of two dice the tricks add. */
    public static int reasons(Unit att, Unit tgt, Skill s, Dice.Reach r) {
        return Reach.reasons(att, tgt, s, r);
    }

    public static int reading(Rules k, Unit att, Unit tgt, Skill s, int degree) {
        return Reach.reading(k, att, tgt, s, degree);
    }

    public static double[] odds(Rules k, Unit att, Unit tgt, Skill s, double[] c) {
        return Reach.odds(k, att, tgt, s, c);
    }

    /** What a trick does to a blow's damage. */
    public static double factor(Unit att, Unit tgt) {
        return Reach.factor(att, tgt);
    }

    /** One reading of a roll on one body, carried out. main: no splash. */
    public static void landed(Unit att, Unit tgt, Skill s, int degree, boolean main) {
        Blows.landed(att, tgt, s, degree, main);
    }

    /** Does nothing move this body from where it is: under the ground, or rooted? */
    public static boolean fast(Unit t) {
        return Reach.fast(t);
    }

    /** Does he kneel: one action a round, and no Bloodrage till he rises? */
    public static boolean kneels(Unit u) {
        return u.trk == Trick.KNEEL && u.tk.n == 1;
    }

    // ---- what can be asked at any time

    /** The trick's word on its creature's plate now, 22 letters at the most, or null. */
    public static String word(Unit e) {
        return Plates.word(e);
    }

    /** The sentences for this creature as it stands, its numbers filled in; more: the small print for the second look. Null: there is none. */
    public static String says(Rules k, RulesData data, Unit u, boolean more) {
        return Plates.says(k, data, u, more);
    }

    /** The Spider whose thread holds this member: he can aim at nobody else. Null: none. */
    public static Unit tied(Unit p) {
        return Reach.tied(p);
    }

    /** Is an enemy loose in the back rank this member stands in: his shots and spells keep the lower of two dice? */
    public static boolean crowded(Unit p) {
        return !Dice.inFront(p) && Reach.crowded(p);
    }

    /** Is this member in spores: no mana comes to it there? */
    public static boolean inSpores(Unit p) {
        return Reach.inSpores(p);
    }

    /** (LAST) Is this member the only one of its band still standing: it hits harder, and is hit harder? */
    public static boolean last(Unit p) {
        return Reach.last(p);
    }

    /** Does an Eye stare at this member: every enemy keeps the higher of two dice against it? */
    public static boolean stared(Unit p) {
        for (Unit e : p.opp) if (e.hp > 0) return Reach.stared(e, p);
        return false;
    }

    /** Can this blow only graze that creature? */
    public static boolean grazed(Rules k, Unit att, Unit tgt, Skill s) {
        return Reach.grazed(k, att, tgt, s);
    }

    // ---- the simulated player

    /** What hitting this body does beside its damage, in points of damage. c: the odds of the roll. */
    public static double more(Rules k, Unit u, Unit f, Skill s, double[] c) {
        return Worths.more(k, u, f, s, c);
    }

    /** What a guarding member would still take, with what else its guard is good for taken off. */
    public static double guarding(Unit me, List<Unit> foes, ToDoubleFunction<Unit> in, double left) {
        return Worths.guarding(me, foes, in, left);
    }
}
