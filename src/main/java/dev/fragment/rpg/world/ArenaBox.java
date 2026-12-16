package dev.fragment.rpg.world;

/**
 * The ground a fight may use, as a square on the world's x and z around the player's feet, so that two fights never
 * stand one inside the other (the review of Dec 16, F8). Plain geometry, for the test.
 *
 * <p>The square reaches {@link #REACH} blocks every way: a formation spans under 20 blocks end to end (RanksTest holds
 * it) and the player stands inside it, so every seat of a fight lies within 20 blocks of the feet, whichever way it
 * faces and whatever a run's next door brings. Two fights are refused when their squares cross.
 */
record ArenaBox(String world, double minX, double minZ, double maxX, double maxZ) {
    /** How far a fight's seats can lie from the player's feet, in blocks. */
    static final double REACH = 20;

    static ArenaBox around(String world, double x, double z) {
        return new ArenaBox(world, x - REACH, z - REACH, x + REACH, z + REACH);
    }

    /** True if the two share ground: the same world and squares that overlap (touching edges do not). */
    boolean crosses(ArenaBox o) {
        return o != null && world.equals(o.world) && minX < o.maxX && o.minX < maxX && minZ < o.maxZ && o.minZ < maxZ;
    }

    /** The first of these boxes this one crosses, or null. */
    static ArenaBox firstCrossed(ArenaBox mine, Iterable<ArenaBox> running) {
        for (ArenaBox b : running) if (mine.crosses(b)) return b;
        return null;
    }
}
