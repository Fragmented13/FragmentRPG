package dev.fragment.rpg.rules;

/** What a party member is told to do with its action. */
public final class Order {
    /** POWER: a class power that is the member's action (the Healer's Daybreak). The quick ones go through Fight.power(). */
    public enum Kind { GUARD, SKILL, POWER }

    public final Kind kind;
    /** A skill from the bar (Strike is one) or the charged Signature. Null for a Guard or a power. */
    public final Skill skill;
    /**
     * An enemy for a skill on one target, a party member for a skill on one ally. For a skill on a rank of one's
     * choice: any enemy of the rank meant (null: the first it may cover). Null otherwise.
     */
    public final Unit target;
    /** (R2) The Ranger's Steady with this shot: quick, its roll keeps the higher of two. */
    public final boolean steady;

    private Order(Kind kind, Skill skill, Unit target) {
        this(kind, skill, target, false);
    }

    private Order(Kind kind, Skill skill, Unit target, boolean steady) {
        this.kind = kind;
        this.skill = skill;
        this.target = target;
        this.steady = steady;
    }

    /** This order with the Ranger's Steady declared on it (the fight takes it if she may). */
    public Order steadied() {
        return new Order(kind, skill, target, true);
    }

    public static Order guard() {
        return new Order(Kind.GUARD, null, null);
    }

    public static Order skill(Skill skill, Unit target) {
        if (skill == null) throw new IllegalArgumentException("no skill");
        return new Order(Kind.SKILL, skill, target);
    }

    public static Order power() {
        return new Order(Kind.POWER, null, null);
    }
}
