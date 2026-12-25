package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.React;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.List;

/**
 * Where today's rules ask growth: every call into this package from {@link Dice}, {@link Intent} and {@link React} comes
 * through here, and only while Rules.GROWTH is on. None of them changes anything.
 */
public final class Hooks {
    private Hooks() { }

    // ---- (FOES) a creature joins a fight growth plays, leaves it, is felled by its own side

    public static void joins(Unit u, Field f) {
        u.field = f;
        u.notes = new Notes();
    }

    /** It is gone: whoever held its place steps back, and nothing else that waits for a fall happens. */
    public static void leaves(Unit e) {
        Bodies.home(e, e.field);
        e.notes.fell = true;
    }

    public static void falls(Unit e, Unit by) {
        Harm.fallen(e, by, e.field, null);
    }

    /** (THINGS) Does fog stand before the back ranks of the fight this unit is in? */
    public static boolean fog(Unit u) {
        return Gear.fog(u);
    }

    /** (THINGS) How far before everyone a unit's place in this round's order is, beside its number. */
    public static int ahead(Unit u, int round) {
        return Gear.ahead(u, round);
    }

    // ---- what a roll asks

    /** What a move that costs c costs a hero with growth: nothing for a stolen or a freed one; half after a Strike (BEATS 2). */
    public static double cost(Unit u, Skill s, double c) {
        if (s instanceof Move m && m.freeUse) return 0;
        if (c <= 0 || u.notes == null) return c;
        if (u.notes.nextFree) return 0;
        if (Grown.step(u, Own.BEATS) >= 2 && u.notes.did == Notes.Did.STRIKE && s != u.sig) return Math.floor(c / 2);
        return c;
    }

    /** So many faces lower this move's crit starts: for its rings on this body. */
    public static int faces(Unit att, Unit tgt, Skill s) {
        if (!(s instanceof Move m) || m.rings == 0 || att.side != Unit.PARTY || att.notes == null || tgt == null || att.notes.ringed != tgt) return 0;
        return m.rings * att.notes.rings;
    }

    /** Does his Step In cover himself too (STEP_SELF)? */
    public static boolean stepsInForHimself(Unit s) {
        return Grown.own(s, Own.STEP_SELF) != 0;
    }

    public static int number(Unit att, Unit tgt, Dice.Reach r, int number) {
        return Faces.number(att, tgt, r, number);
    }

    public static int reasons(Unit att, Unit tgt, Skill s) {
        return Faces.reasons(att, tgt, s);
    }

    public static int standingDie(Unit att) {
        return Faces.standingDie(att);
    }

    public static double[] odds(Rules k, Unit att, Unit tgt, Skill s, Dice.Terms t) {
        return Faces.odds(k, att, tgt, s, t);
    }

    public static double swelled(Unit att, Skill s) {
        return Throws.swelled(att, s);
    }

    /** The moves an enemy shows as they will come: none from its next action if that is lost. */
    public static List<Intent> will(Unit e) {
        return Turns.will(e);
    }

    /** Those an enemy may aim at: the band without who is hidden or unseen, or all of it if that leaves nobody. */
    public static List<Unit> seen(List<Unit> party) {
        return Turns.seenOnly(party);
    }

    /** May this member's plain Strike set off a reaction: stone fists, or light with PRISM 3? */
    public static boolean strikeReacts(Unit att) {
        Aegis a = Harm.aegis(att);
        return a != null && a.brand != null || att.hero && Grown.step(att, Own.PRISM) >= 3;
    }

    /** Does a hero's light answer this mark (PRISM): a Chill (Icebreak) from 1, a Stagger (Topple) from 2? */
    public static boolean answers(Unit att, Skill.Element e, React r) {
        if (e != Skill.Element.LIGHT || !att.hero) return false;
        int prism = Grown.step(att, Own.PRISM);
        return r == React.ICEBREAK && prism >= 1 || r == React.TOPPLE && prism >= 2;
    }
}
