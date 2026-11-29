package dev.fragment.rpg.rules;

/**
 * What happens in a fight, in the order it happens. The rules decide everything first and say it here; the world classes
 * only play it out. A call comes at the moment of the event, so a listener that plays things later copies what it needs
 * (a unit's health, its shown move) during the call. Every method does nothing unless a listener overrides it.
 */
public interface FightLog {
    /** A listener that ignores everything. */
    FightLog NONE = new FightLog() { };

    default void round(int number) { }

    /** An enemy shows a move: a new one, or one a Taunt has turned onto the taunter. */
    default void shows(Unit enemy, Intent intent) { }

    /** A unit's turn begins, before its upkeep. Not first: a boss's second action of the round, which has no upkeep. */
    default void turn(Unit unit, boolean first) { }

    /** Burn damage at the start of the unit's turn; its health is what is left. */
    default void burn(Unit unit, int damage) { }

    /** A Staggered unit loses this action. */
    default void staggered(Unit unit) { }

    /** A quick sip; the member's health is already raised. */
    default void potion(Unit member) { }

    default void guard(Unit member) { }

    /**
     * A unit starts a skill or a move, before anything it does is told. The target is the one enemy or ally it is used
     * on; null for a skill on everyone, on the unit's own side or on itself.
     */
    default void action(Unit actor, Skill skill, Unit target) { }

    default void miss(Unit attacker, Skill skill, Unit target) { }

    /** The damage is already taken: the target's health and shield are what is left. Soaked is the part a shield took. */
    default void hit(Unit attacker, Skill skill, Unit target, int damage, double soaked, boolean crit) { }

    /** The keyword's roll succeeded. Not applied: a Stagger on a target that is still steady. */
    default void keyword(Unit target, Skill.Keyword keyword, boolean applied) { }

    /** A unit's health reached 0, by a hit or by its Burn. */
    default void fell(Unit unit) { }

    /** The Revival put a fallen member back on its feet, before its heal. */
    default void stoodUp(Unit member) { }

    /** A party heal or the Revival: this much to one ally or to each. */
    default void heal(Unit member, Skill skill, int amount) { }

    default void shield(Unit member, Skill skill, Unit target) { }

    /** A skill with no number of its own took effect: a Bulwark, a cover, a Rally, a Taunt, the Bastion; an enemy's Rally. */
    default void used(Unit unit, Skill skill) { }

    /** An enemy heals the weakest of its side; the target's health is already raised. */
    default void enemyHeal(Unit enemy, Skill skill, Unit target) { }

    /** The fight is over: one side has nobody standing, or the rounds ran out (a loss). */
    default void ended(boolean win) { }
}
