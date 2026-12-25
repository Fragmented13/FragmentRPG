package dev.fragment.rpg.rules;

import java.util.List;

/**
 * What happens in a fight, in the order it happens. The rules decide everything first and say it here; the world
 * classes only play it out. A call comes at the moment of the event, so a listener that plays things later copies what
 * it needs (a unit's health, its shown move) during the call. Every method does nothing unless a listener overrides it.
 */
public interface FightLog {
    /** A listener that ignores everything. */
    FightLog NONE = new FightLog() { };

    /** Two who listen to one fight; either may be null. What the second throws is the caller's too: it must not. */
    static FightLog both(FightLog a, FightLog b) {
        if (a == null || b == null) return a == null ? b : a;
        return (FightLog) java.lang.reflect.Proxy.newProxyInstance(FightLog.class.getClassLoader(), new Class<?>[]{FightLog.class}, (proxy, m, args) -> {
            if (m.getDeclaringClass() == Object.class) return m.getName().equals("equals") ? (Object) (proxy == args[0]) : m.invoke(a, args);
            try {
                m.invoke(a, args);
                m.invoke(b, args);
            } catch (java.lang.reflect.InvocationTargetException e) {
                throw e.getCause();
            }
            return null;
        });
    }

    /** The order is rolled: those who stand, first to last. In an ambush the enemies all act first in round 1. */
    default void begins(List<Unit> order, boolean ambush) { }

    /** The same, told with how the enemies were met (the journey). The rules call this one; by default it tells the other. */
    default void begins(List<Unit> order, Met met) {
        begins(order, met == Met.CAUGHT);
    }

    /** A member starts the fight with something that waited for it (the journey): it already has it. Told before {@link #begins}. */
    default void starts(Unit member, Opening.Start with) { }

    default void round(int number) { }

    /** An enemy shows a move: a new one, or one a Taunt has turned onto the taunter. */
    default void shows(Unit enemy, Intent intent) { }

    /** A unit's turn begins, before its upkeep. Not first: a boss's second action of the round, which has no upkeep. */
    default void turn(Unit unit, boolean first) { }

    /** A regenerating elite that nothing hurt since its last turn; its health is already raised. */
    default void regenerates(Unit unit) { }

    /** Burn damage at the start of the unit's turn; its health is what is left. */
    default void burn(Unit unit, int damage) { }

    /** A creature a Daybreak holds spends this turn cowering. */
    default void cowers(Unit unit) { }

    /** A quick sip; the member's health is already raised. */
    default void potion(Unit member) { }

    /** A class power is spent: Grit and Draw Deep have already mended; an Onrush opens a second action; a Daybreak's roll follows. */
    default void power(Unit member, UnitDef.Power power) { }

    default void guard(Unit member) { }

    /**
     * A unit starts a skill or a move, before anything it does is told. The target is the one enemy or ally it is used
     * on; null for a skill on several, on the unit's own side or on itself.
     */
    default void action(Unit actor, Skill skill, Unit target) { }

    /** The dice of a move as they lie, after any flip, before what they do to each target is told. */
    default void rolled(Roll roll) { }

    default void miss(Roll roll, Roll.Reading reading) { }

    /**
     * A graze, a hit or a crit. The damage is already taken: the target's health and shield are what is left. Soaked is
     * the part a shield took. Sidestepped: the reading was a hit or a crit, and the target stepped out of it into a graze.
     */
    default void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped) { }

    /**
     * The same, told with whether the Crusader smote with it (it does Rules.SMITE more, as light). The rules call this
     * one; by default it tells the five-word {@link #hit}.
     */
    default void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped, boolean smitten) {
        hit(roll, reading, damage, soaked, sidestepped);
    }

    /** A creature an Ice Mage has chilled rolled Rules.ICE_LOSE or less: frozen in its swing, its action is lost. */
    default void frozen(Roll roll) { }

    /** The Seer placed one of her kept dice on an enemy's next roll, the move it shows. */
    default void placed(Unit seer, int die, Unit enemy, Intent shown) { }

    /** A burning creature the Fire Mage killed passed its Burn on to another of its side. */
    default void spreads(Unit from, Unit to) { }

    /** A spell's die showed one of its caster's style's set faces: the Fire Mage's burns, the Ice Mage's chills. */
    default void byFace(Unit caster, Unit target, Skill.Keyword keyword, int face) { }

    /** A Daybreak's roll read against one undead: it cowers, or it stands. */
    default void held(Roll roll, Roll.Reading reading, boolean cowers) { }

    /** The keyword landed. Not applied: a Stagger on a target that is still steady. */
    default void keyword(Unit target, Skill.Keyword keyword, boolean applied) { }

    /** A Ghoul's Rend numbed the member: its next turn is a Strike or a Guard. */
    default void numbed(Unit member) { }

    /** A Zombie brought to 0 by a low die stands back up at 1. */
    default void standsBack(Unit unit) { }

    /** The Healer's Vigil mended a member a blow left low; its health is already raised. */
    default void vigil(Unit healer, Unit member, int amount) { }

    /** The Mage's Afterglow: her spell lands again on the target; its health is what is left. */
    default void afterglow(Unit mage, Unit target, int damage) { }

    /**
     * (R5) The same, with the card (or evolution) whose row fired it (Spark Tap), for the stage, which says its name; null
     * for the Mage's own reaction. The rules call this one; by default it tells the three-word {@link #afterglow}, so the
     * text log is unchanged.
     */
    default void afterglow(Unit mage, Unit target, int damage, String card) {
        afterglow(mage, target, damage);
    }

    /**
     * (R5) A card's Burn tick (the paint verb "tick": Scorch, Magma Tide) took this much of the target's health at once;
     * its health is what is left. Told after the card's own painted line; nothing is drawn and no log line is written.
     */
    default void ticked(Unit holder, String card, Unit target, int damage) { }

    /**
     * (R5) A card's row lifted the holder's mark from the target (the paint verb "unmark": Grudge). Nothing is drawn and
     * no log line is written.
     */
    default void unmarked(Unit holder, String card, Unit target) { }

    /** The Warrior answers a clumsy attack: his Strike at the attacker follows. */
    default void payback(Unit warrior, Unit attacker) { }

    /** A unit is down for good in this fight: a party member, or an enemy whose dying is played now. */
    default void fell(Unit unit) { }

    /** A vengeful elite, dying, hit whoever killed it; that member's health is what is left. */
    default void vengeance(Unit dying, Unit killer, int damage) { }

    /** A splitting elite left two smaller ones, already in the fight. */
    default void split(Unit dying, List<Unit> left) { }

    /** The Revival put a fallen member back on its feet, before its heal. */
    default void stoodUp(Unit member) { }

    /** A heal by a party member: one ally or all of them, each by this amount at most. */
    default void heal(Unit member, Skill skill, int amount) { }

    default void shield(Unit member, Skill skill, Unit target) { }

    /** A skill with no number of its own took effect: a Bulwark, a cover, a Rally, a Taunt, the Bastion; an enemy's Rally. */
    default void used(Unit unit, Skill skill) { }

    /** An enemy heals the weakest of its side; the target's health is already raised. */
    default void enemyHeal(Unit enemy, Skill skill, Unit target) { }

    /** The fight is over: one side has nobody standing, or the rounds ran out (a loss). */
    default void ended(boolean win) { }

    /** A blow as it landed, with what the cards painted on it: a hit read as a crit, a share more (0 for none). */
    default void hit(Roll roll, Roll.Reading reading, int damage, double soaked, boolean sidestepped, boolean smitten, boolean paintedCrit, double more) {
        hit(roll, reading, damage, soaked, sidestepped, smitten);
    }

    /** A card's row fired (paint): its holder, the card (or evolution), and what happened ("Zombie burns for 6 now"). */
    default void painted(Unit holder, String card, String what) { }

    /** A card's skip took this unit's action. */
    default void skips(Unit unit) { }

    /** A card's free Strike, played when the move is whole. */
    default void freeStrike(Unit striker) { }

    /**
     * (R4) The same, with the card (or evolution) whose row queued it, for the stage, which says it over the striker. The
     * rules call this one; by default it tells the one-word {@link #freeStrike(Unit)}, so the text log is unchanged.
     */
    default void freeStrike(Unit striker, String card) {
        freeStrike(striker);
    }

    /** A blow on a weakness gave back this much of the move's cost (Rules.ELEMENTS, once a move). */
    default void weakness(Unit attacker, double back) { }

    /** A reaction (E3): its name, the seat that laid the primer, the one who struck, the target. */
    default void reaction(React r, String laid, Unit striker, Unit target) { }

    /**
     * A blow that landed on a weakness (w 1) or into a resist (w -1), with Rules.ELEMENTS: for the stage, which says it
     * over the target. Told once a blow and target, after its hit; nothing is drawn and no log line is written.
     */
    default void element(Unit attacker, Unit target, int w) { }

    /** Sunburst: all the Burn left lands at once. */
    default void burst(Unit target, int damage) { }

    /** The Healer's light Strike left Dazzle (E4). */
    default void dazzled(Unit target) { }

    /** hit, with a reaction's crit (Icebreak: the word is "crit") and a guard's free sidestep (GUARD_SIDE). */
    default void hit(Roll roll, Roll.Reading r, int damage, double soaked, boolean sidestepped, boolean smitten, boolean paintedCrit,
                     double more, boolean reactedCrit, boolean guarded) {
        hit(roll, r, damage, soaked, sidestepped || guarded, smitten, paintedCrit, more);
    }

    /** (R2) The Ranger's Steady on this turn's shot. */
    default void steady(Unit ranger) { }

    /** (R2) Her Quarry laid on an enemy. */
    default void quarry(Unit ranger, Skill skill, Unit target) { }

    /** (R2) Kill Draw: a killing shot's cost back, her next shot the higher of two. */
    default void killDraw(Unit ranger, double back) { }

    /** (R2) A Follow Shot: her Strike at a foe a blow left under FOLLOW_AT of its health. */
    default void followShot(Unit ranger) { }

    /** (S2) The Skald's Refrain: her d4 on a party roll, whether it made a hit, the Verses she has left. */
    default void refrain(Unit skald, int d4, boolean hit, int left) { }

    /**
     * (S3) The Skald's Refrain rolls a party roll again (REFRAIN 2): the second die, whether it stands for any target,
     * the Verses she has left.
     */
    default void refrainAgain(Unit skald, int die, boolean stands, int left) { }

    /** (S3) A hit or a crit of hers adds a Verse (VERSE_ON_HIT): her pool as it stands after. */
    default void verseFed(Unit skald, int verses) { }

    /** (S2) War Chant or Anthem sung, Encore taken: her pool as it stands after. */
    default void verses(Unit skald, String what, int verses) { }

    /** (B1) A blow took the last of an Omen's pips, or a Stagger landed on its maker: it is broken, and the maker Buffeted. */
    default void omenBroken(Unit enemy, Intent omen) { }

    /** (B1) A broken Omen's turn comes: its maker does nothing. */
    default void omenFizzles(Unit enemy, Intent omen) { }

    /** (B1) An Omen with more than one turn of wind-up left: it waits a turn more, still shown. */
    default void windsUp(Unit enemy, Intent omen) { }

    /** (B1, B4) Bloat: the Aberrant Brute's pips reached Rules.BLOAT; his next showing will be Burst (the move he shows stays). */
    default void bloats(Unit brute) { }

    /** (B1) The witch's Chant holds: her side adds a d4 to its rolls until her next turn. */
    default void chants(Unit witch, Skill chant) { }

    /** (B1) A Stagger on the witch cancelled her Chant (the Stagger is spent). */
    default void chantCut(Unit witch, Skill chant) { }

    /** (GROWTH) What a card, a form or a trophy did, beside what is told above. */
    default void grew(dev.fragment.rpg.rules.growth.Grew e) { }

    /** (FOES) What one of the lands' creatures did, or what was done to its trick, beside what is told above. */
    default void tricked(dev.fragment.rpg.rules.foes.Tricked e) { }
}
