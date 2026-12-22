package dev.fragment.rpg.foot;

/**
 * Which clearing of a land a stop, a camp and a fork's mouths stand at. A land has a gate (0), ten stops over four days
 * (three a day, then the boss at dawn) and three camps, in the order they are walked: fourteen clearings. In a land with
 * fewer a camp shares the clearing of the stop before it. A fork's mouths stand at the way out of the clearing before
 * its stop, and what the chosen way leads to stands at the stop's own.
 */
public final class Stops {
    private Stops() { }

    /** Stops of a land, and stops of a day before the last. */
    public static final int LAND = 10, DAY = 3;

    /** The clearings a land needs to give every camp its own. */
    public static final int WHOLE = 1 + LAND + 3;

    /** The clearing of a land's stop i (0 to 9), of so many clearings. */
    public static int stop(int i, int clearings) {
        return Math.min(clearings - 1, 1 + i + (clearings >= WHOLE ? i / DAY : 0));
    }

    /** The clearing the band leaves for stop i: where it stands while that stop is still ahead, and where a fork's mouths are. */
    public static int before(int i, int clearings) {
        return Math.max(0, stop(i, clearings) - 1);
    }

    /** The camp after which stop i is the next (3, 6 or 9). */
    public static int night(int next, int clearings) {
        return clearings >= WHOLE ? stop(next, clearings) - 1 : stop(Math.max(1, next) - 1, clearings);
    }

    /** Whether a night's camp has a clearing of its own. */
    public static boolean apart(int clearings) {
        return clearings >= WHOLE;
    }
}
