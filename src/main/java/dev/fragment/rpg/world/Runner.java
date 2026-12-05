package dev.fragment.rpg.world;

/** Something that plays over several ticks once a cue has started it: a dash, a bolt's trail, a bar filling in steps. */
interface Runner {
    /** Called every tick on the world thread. False once it has finished. */
    boolean run(long now);

    /**
     * The fight is stopped while this still runs: whatever it put into the world goes now (a prop and its lamp, a
     * bolt on its way). Most runners only move what the fight takes away itself, and do nothing here.
     */
    default void drop() { }
}
