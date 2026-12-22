package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;

import java.util.List;

/**
 * Something only the player decides, asked in the middle of a move ({@link dev.fragment.rpg.rules.Fight#choice}). An answer
 * is a number ({@link dev.fragment.rpg.rules.Fight#choose}): 0 no, 1 yes; where {@link #bodies} are to be chosen from, the
 * index of one, or -1 for none of them.
 *
 * @param kind   what is asked
 * @param who    the hero who decides
 * @param src    the card, form or spell it is about
 * @param foe    the enemy it is about; null for none
 * @param face   the die it is about
 * @param turned what that die would show turned over
 * @param bodies whom one may choose
 * @param wise   the answer the simulated player gives: what the rules take when nobody is asked
 */
public record Choice(Kind kind, Unit who, String src, Unit foe, int face, int turned, List<Unit> bodies, int wise) {
    public enum Kind {
        /** A die that is no attack roll lies there (a spin's, a throw's, a contest's, a mend's, a wall's, the band's): turn it over, for a flip? */
        TURN,
        /** Another die lies open (the band's; {@link #foe}: the one that hangs over it): take it for this roll in place of rolling? */
        TAKE,
        /** The blow he has wound up: let it fall now on {@link #face}, on whom? -1: it waits a turn more. */
        FALL,
        /** Throw his loose stones ({@link #face}: how many)? */
        STONES,
        /** Which of their ranks reads the die as it lies, and which its other side? 0: the front, 1: the back. */
        SIDES
    }

    /** Is one of the bodies the answer? */
    public boolean aims() {
        return kind == Kind.FALL;
    }
}
