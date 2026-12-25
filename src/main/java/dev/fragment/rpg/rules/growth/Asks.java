package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Unit;

import java.util.List;

/**
 * Whoever decides for the party while growth plays a fight ({@link Rounds}): the rules stop here for every answer. In a game
 * that waits for its player, the fight's own thread hands over and sleeps until the answer is there
 * ({@link dev.fragment.rpg.rules.Fight#asks}); a simulated player answers at once.
 */
public interface Asks {
    /** What a waiting member does: something quick before its action (a potion, another bottle, a quick class power, a quick move), or its action. */
    record Act(Kind kind, Order order, Treasure.Item bottle, Unit at) {
        public enum Kind { SIP, BOTTLE, POWER, QUICK, ORDER }

        public static final Act SIP = new Act(Kind.SIP, null, null, null), POWER = new Act(Kind.POWER, null, null, null);

        /** (THINGS) at: an enemy of the rank it is thrown at, one of the fallen, or null. */
        public static Act bottle(Treasure.Item x, Unit at) {
            return new Act(Kind.BOTTLE, null, x, at);
        }

        public static Act quick(Order o) {
            return new Act(Kind.QUICK, o, null, null);
        }

        public static Act order(Order o) {
            return new Act(Kind.ORDER, o, null, null);
        }
    }

    /** The member's next step. quick: the turn's quick action is still to be had. */
    Act act(Unit u, boolean quick);

    /** The Warrior's turn starts: does he declare his Onrush? */
    boolean onrush(Unit u);

    /** A hero with a flip left has rolled: the index of the die to turn over, or -1. */
    int flip(Roll r);

    /** A flip on another's roll (Second Sight; an enemy's die): does the holder turn the die offered? */
    boolean turn(Roll r, Unit holder, int die, Fight.Turning whose);

    /** Something else only the player decides ({@link Choice}). */
    int choose(Choice c);

    /** At whom a free blow goes that names nobody. */
    Unit freeBlow(Unit p, Move s, List<Unit> pool);

    /** A member's action is over and nothing is asked: whoever steps the fight may look at it. */
    default void pause() { }
}
