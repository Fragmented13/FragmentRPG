package dev.fragment.rpg.rules.growth;

import java.util.Locale;
import java.util.Set;

/**
 * The words a growth file may use (the model's {@code rules/growth.py}, section 1), each with what it means. A file with a
 * word that is not here is refused whole ({@link Growth}). The fields a move may have are in {@link Move}, a hero's own
 * numbers in {@link Own}.
 */
public final class Words {
    private Words() { }

    /** An enum constant as the file writes it. */
    static String word(Enum<?> e) {
        return e.name().toLowerCase(Locale.ROOT);
    }

    /** The constant of this word, or null for none. */
    static <E extends Enum<E>> E find(Class<E> type, String word) {
        if (word != null) for (E e : type.getEnumConstants()) if (word(e).equals(word)) return e;
        return null;
    }

    /**
     * Where a move's dice go. ROUND: the target, then the next enemies in ring order, round again; ONE: all at the target,
     * and once it has fallen at the next; SIDES: all at the target, each with another neighbour splashed.
     */
    public enum Spread { ROUND, ONE, SIDES }

    /** Which other bodies a splash reaches: the next beside; the rank; the next behind; the other rank; all; whoever has an ill; (THINGS) whoever aims at him alone. */
    public enum Splash { BESIDE, RANK, BEHIND, OTHER, ALL, ILL, AIMING }

    /** What lies under a rank. */
    public enum Ground {
        FIRE, ICE, LIGHT, BROKEN;

        public final String word = word(this);
    }

    /** What a swelling move counts: blows the band took since the caster's last turn; hits on the body since it was laid. */
    public enum Swells { STRUCK, HITS }

    /**
     * A word that holds for the band, or for the one who took it. HAVEN: the first blow at each a turn that would hit only
     * grazes; VEIL: one rank is out of sight; SHARED: a blow at one is split over all; UNDYING: nobody can fall; BEHIND_ME:
     * every blow comes at him; ANSWER: whom a shut face saved strikes back; ABLAZE: every spell of hers lights Afterglow;
     * GIANT: his blows at one strike a rank, half as large again; AWAY: he is out of reach.
     */
    public enum Stance {
        HAVEN, VEIL, SHARED, UNDYING, BEHIND_ME, ANSWER, ABLAZE, GIANT, AWAY;

        public final String word = word(this);
    }

    /** What a move leaves beside the band. */
    public enum Leaves { BEAST, WALL, BANNER, SNARE, WATCH, DIE, FRIEND }

    /** What a quarry does: a 1 or a 2 at it crits; the pack's: a hit calls her arrow; the trail's: Flow; the bounty's: flips. */
    public enum Quarry {
        LOW, PACK, TRAIL, BOUNTY;

        public final String word = word(this);
    }

    /** What a card or a form may lay on a body. */
    public enum Status {
        BURN, CHILL, BUFFET, STAGGER, DAZZLE, CLUMSY;

        public final String word = word(this);
    }

    /**
     * When a row is read. Of a blow of the hero's, on each body its roll reaches: ANY, LANDS (a graze or more), HIT (a hit or
     * a crit), CRIT, GRAZE, MISS, KILL. Of a whole move: CAST (before its first roll), WHOLE. Of the fight: TURN (the hero's
     * turn starts), STRUCK (an enemy's hit or crit at the hero), SPARED (its graze or miss), ALLY_SPARED, FALLS (an enemy
     * falls, whatever felled it), COMBO (the hero's move set off a reaction between seats), REACT (its reaction fired), POWER
     * (its class power was used), SIDESTEP, STONE, GUARD, BITE (a Burn of the hero's bites), SPRUNG (an enemy fell into the
     * hero's pit); (THINGS) START (the fight begins, before the enemies show a move), ROUND (each round, their moves shown), SPELL
     * (a move that is no Strike is whole), FRIEND_FALLS (another of the band falls).
     */
    public enum When {
        ANY, LANDS, HIT, CRIT, GRAZE, MISS, KILL, CAST, WHOLE, TURN, STRUCK, SPARED, ALLY_SPARED, FALLS, COMBO, REACT, POWER,
        SIDESTEP, STONE, GUARD, BITE, SPRUNG, START, ROUND, SPELL, FRIEND_FALLS;

        /** A moment of a move's; the others are the fight's. */
        boolean ofMove() {
            return ordinal() <= WHOLE.ordinal();
        }
    }

    /** Faces by word, beside [lo, hi]: a face two of the cast's dice show; even; odd; one of the hero's gold faces. */
    enum Faces { PAIR, EVEN, ODD, GOLD }

    /** What a row may ask beside its moment ({@link Row.Cond}). */
    static final Set<String> IFS = Set.of("skill", "reach", "tgt_status", "tgt_big", "tgt_told", "tgt_aims", "tgt_full", "alone",
            "lone_rank", "no_back", "splash", "worn", "self_under", "times", "once", "hit_before", "mine", "closed", "missed",
            "goaded", "guards", "taunts", "shield_took", "scar", "rider", "nth", "same", "felled");

    /** How often a row may fire. */
    enum Once { CAST, TURN, ROUND, FIGHT }

    /** On whom a verb is done, seen from the body the row is about ({@link Verbs#whom}). */
    enum Who {
        BESIDE, NEXT, RANK, NEARRANK, BEHIND, OTHERRANK, OTHERS, ANOTHER, ALL, ALL_HIT, BURNING, FRONT, SELF, HURT, HURT_OTHER, NEIGHBOUR,
        BAND, ALLIES, ALLY, LAYER, THREATENED, NEXT_ALLY;

        /** Does it name enemies? */
        boolean enemies() {
            return ordinal() <= FRONT.ordinal();
        }
    }

    /** What a row does, each with the arguments it takes ({@link Verbs} says what each means). */
    enum Verb {
        CRIT, HARM("x", "of", "graze"), STATUS("s", "turns", "ward"), END("s"), TICK, DETONATE("x"), SPREAD("turns"), CARRY, ILLS("x"),
        AGAIN("x", "max", "solo"), STRIKE("x", "skill", "at", "reach", "element"), BURST_OUT("x"), ROCKFALL("x"), SWALLOW("x"),
        ROUT("n"), SKIP, VOID, FREEZE, FLOAT, HUSH, CRACK("turns"), TURNCOAT("x"), LANTERN("x", "turns"), BARB("x", "max"), HEARTH,
        LINK("x"), SHAFT("x"), HOLD_DIE, GOAD, SHOVE, PULL, HURL, SWAP, HOLD("x"), PIPS("n"), PLATE("n", "max"), REAP("x"), STEAL("x"),
        DISARM("x"), WILD, TROPHY, COWER, MEND("x", "of", "n", "cleanse"), SHIELD("x", "of", "turns", "n"), MANA("x", "of"), OWE("n"), KEEN,
        FLIP("max"), SIDE, STONE, SIG("n"), FREE, SCAR, TURN_FRONT, LAST,
        // (THINGS) what only a thing does (Gear); the last four are bottles'
        ACT("quick", "n"), HIDE("n"), FIRST, TAUNT("turns"), EMPTY, IGNITE("x", "turns"), FORESEE, STORE("x", "max", "n"), GULP, FILL, FOG("turns"), ROUSE("x");

        final Set<String> args;

        Verb(String... args) {
            this.args = Set.of(args);
        }

        /** Done to the hero itself when the row names nobody. */
        boolean onAllies() {
            return switch (this) {
                case MEND, SHIELD, MANA, OWE, KEEN, FLIP, SIDE, STONE, SIG, STRIKE, FREE, SCAR, WILD, ACT, HIDE, FIRST, TAUNT, EMPTY, STORE -> true;
                default -> false;
            };
        }

        /** Of the move, or choosing its own bodies: done once. */
        boolean onWhole() {
            return switch (this) {
                case AGAIN, CARRY, BURST_OUT, ROCKFALL -> true;
                default -> false;
            };
        }
    }

    /** The longest a form's line and a card's step may be, for a phone. */
    static final int LINE = 60, STEP_LINE = 44;
}
