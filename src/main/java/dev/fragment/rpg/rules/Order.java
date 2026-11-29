package dev.fragment.rpg.rules;

/** What a party member is told to do with its action. */
public final class Order {
    public enum Kind { GUARD, SKILL }

    public final Kind kind;
    /** A skill from the bar (Strike is one) or the charged Signature. Null for a Guard. */
    public final Skill skill;
    /** An enemy for a skill on one target, a party member for a skill on one ally; null otherwise. */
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

    /** The same order on the same target: what a Repeat gives. */
    public boolean same(Order o) {
        return o != null && kind == o.kind && skill == o.skill && target == o.target;
    }
}
