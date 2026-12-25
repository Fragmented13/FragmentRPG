package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

/**
 * Who listens to a journey as it is walked. {@link OnFoot} calls it at a few places and goes on whatever it does: it holds nothing
 * up, changes nothing of the rules, and may move the band's bodies only where it says so. All on the land's own thread.
 */
interface JourneyEar {
    /** The band stands round the player, his screen is the journey's, no step has been stood yet. Now a scene at the gate may set them elsewhere. */
    default void begins(OnFoot o) { }

    /** The journey is at a step (again): before anything of it is stood. */
    default void step(OnFoot o) { }

    /** A tick on foot. at: where he stands. calm: no question is open, and nobody has noticed him. */
    default void tick(OnFoot o, Store<EntityStore> store, long now, Vector3d at, boolean calm) { }

    /** F was pressed: true if it was for whoever listens (the next line of a talk), and then for nobody else. */
    default boolean use(OnFoot o) {
        return false;
    }

    /** What to do now, in a few words, or null: the journey's own line stands. */
    default String goal(OnFoot o) {
        return null;
    }

    /** Somebody is saying something, or is about to. */
    default boolean speaks(OnFoot o) {
        return false;
    }

    /** One of the band has something else to do for now (they wait at the gate to be met): nobody sends them anywhere. */
    default boolean holds(OnFoot o, int seat) {
        return false;
    }

    /** The one of this seat calls out to the player where to go: whoever listens may show it, and says so (true): then it stands nowhere else. */
    default boolean calls(OnFoot o, int seat, String line) {
        return false;
    }

    /** At the fire he has walked up to the one of this seat and pressed F: they may say one line. True if they do. */
    default boolean asked(OnFoot o, int seat) {
        return false;
    }

    /** One of the band has just learned something the player chose for them (form: a spell of theirs has become another; else a card): they may say a word. */
    default void learned(OnFoot o, int seat, boolean form) { }

    /** The journey is put away. */
    default void ends(OnFoot o) { }
}
