package dev.fragment.rpg.rules;

import com.google.gson.JsonObject;

import java.util.Locale;

/**
 * One skill or enemy move, as {@code rpg/skills.json} gives it. A field the file leaves out takes the model's default:
 * no cost, an attack with Power × 1.0 on one target, no keyword, 2 turns.
 */
public final class Skill {
    public enum Kind { ATTACK, HEAL, SHIELD, COVER, REVIVE, TAUNT, BULWARK, BASTION, RALLY }

    public enum Target { ONE, ALL, ALLY, ALLIES, SELF }

    public enum Keyword {
        BURN, CHILL, STAGGER, BUFFET;

        /** The word the data files and the fight log use. */
        public final String word = name().toLowerCase(Locale.ROOT);
    }

    public static final String STRIKE = "Strike";

    public final String name;
    public final int cost;
    public final Kind kind;
    /** True: Magic against Ward. False: Power against Guard. */
    public final boolean magic;
    public final double mult;
    public final Target target;
    /** The keyword an attack may leave, with its own chance and how long it lasts; null for none. */
    public final Keyword kw;
    public final double chance;
    /** How long the keyword, the shield, the cover, the Taunt or the Rally lasts. */
    public final int turns;
    /** The attack does more to a target that has this keyword; null for none. */
    public final Keyword payoff;
    /** An enemy move that goes for the party member with the lowest share of health. */
    public final boolean aimWeak;
    /** The free action every unit has. A caster's Strike is a bolt (Stats.baseDamage) and a Strike brings mana. */
    public final boolean strike;

    Skill(JsonObject o) {
        name = Json.str(o, "name", null);
        if (name == null || name.isEmpty()) throw new IllegalArgumentException("a skill has no name: " + o);
        String what = "skill " + name;
        cost = Json.whole(o, "cost", 0);
        kind = Json.word(Kind.class, Json.str(o, "kind", "attack"), what + ": kind");
        String stat = Json.str(o, "stat", "power");
        if (!stat.equals("power") && !stat.equals("magic")) throw new IllegalArgumentException(what + ": stat is \"" + stat + "\"; it can be: power, magic");
        magic = stat.equals("magic");
        mult = Json.num(o, "mult", 1.0);
        target = Json.word(Target.class, Json.str(o, "target", "one"), what + ": target");
        kw = Json.has(o, "kw") ? Json.word(Keyword.class, Json.str(o, "kw", null), what + ": kw") : null;
        chance = Json.num(o, "chance", 0.0);
        turns = Json.whole(o, "turns", 2);
        payoff = Json.has(o, "payoff") ? Json.word(Keyword.class, Json.str(o, "payoff", null), what + ": payoff") : null;
        String aim = Json.str(o, "aim", null);
        if (aim != null && !aim.equals("weak")) throw new IllegalArgumentException(what + ": aim is \"" + aim + "\"; it can be: weak");
        aimWeak = aim != null;
        strike = name.equals(STRIKE);
        boolean fits = switch (kind) {
            case ATTACK -> target == Target.ONE || target == Target.ALL;
            case HEAL -> target == Target.ALLY || target == Target.ALLIES;
            case SHIELD -> target == Target.ALLY;
            case REVIVE, COVER, BASTION, RALLY -> target == Target.ALLIES;
            case TAUNT, BULWARK -> target == Target.SELF;
        };
        if (!fits) {
            throw new IllegalArgumentException(what + ": a " + kind.name().toLowerCase(Locale.ROOT) + " cannot have the target \""
                    + target.name().toLowerCase(Locale.ROOT) + "\"");
        }
    }

    @Override
    public String toString() {
        return name;
    }
}
