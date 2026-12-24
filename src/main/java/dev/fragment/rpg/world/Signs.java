package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

/**
 * The names that hang in the world: over a station, a chest, a way's mouth, somebody of the road, one of the band. They are for
 * finding things by: read from afar, gone before the thing itself (the line on the screen names it there), and gone altogether
 * while he looks through another camera than his own eyes. Their letters are as large in the world as a head: on Dec 23 "Linnet"
 * stood across half the picture of a boss's entrance, and "Tally" over the whole pot.
 */
final class Signs {
    private Signs() { }

    /** Nearer than this a name goes, farther than that it comes again; beyond FAR it is too small to be read. */
    static final double GOES = 4.2, COMES = 5, FAR = 34;

    /** Whether a name shows at a distance, shown or not a moment ago. */
    static boolean shows(boolean shown, double off) {
        return off >= (shown ? GOES : COMES) && off <= FAR;
    }

    /** What stands over it now. eye: where he looks from, or null when he looks through another camera; text: its name, or null for none. */
    static void put(Store<EntityStore> store, Ref<EntityStore> ref, Vector3d at, String text, Vector3d eye) {
        put(store, ref, at, text, eye, 1);
    }

    /** ... near: at how much of a name's nearness it goes: a single sign over a head covers nothing and may stay longer. */
    static void put(Store<EntityStore> store, Ref<EntityStore> ref, Vector3d at, String text, Vector3d eye, double near) {
        if (ref == null || !ref.isValid()) return;
        try {
            Nameplate n = store.ensureAndGetComponent(ref, Nameplate.getComponentType());
            boolean shown = !n.getText().isEmpty();
            double off = eye == null ? 0 : eye.distance(at);
            n.setText(text != null && eye != null && shows(shown, off > FAR ? off : off / near) ? text : "");
        } catch (RuntimeException e) {
            Quiet.once("a name in the world", e);
        }
    }
}
