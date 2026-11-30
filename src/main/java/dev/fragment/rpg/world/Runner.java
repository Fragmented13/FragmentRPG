package dev.fragment.rpg.world;

/** Something that plays over several ticks once a cue has started it: a dash, a bolt's trail, a bar filling in steps. */
interface Runner {
    /** Called every tick on the world thread. False once it has finished. */
    boolean run(long now);
}
