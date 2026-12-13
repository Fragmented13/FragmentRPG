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

    private Order(Kind kind, Skill skill, Unit target) {
        this.kind = kind;
        this.skill = skill;
        this.target = target;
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
