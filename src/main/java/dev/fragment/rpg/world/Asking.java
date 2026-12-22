package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Asks;

/**
 * A question of a journey on the bar, as the road's are in a run (Roadside, which draws it): a key or a click on a cell raises a
 * choice, a click anywhere else takes it. The camera and the cursor are the journey's (OnFoot).
 */
final class Asking {
    private final OnFoot o;
    Asks what;
    int raised = -1;
    private boolean keyed;
    private String note;
    private int hand = -1;

    Asking(OnFoot o, Asks what) {
        this.o = o;
        this.what = what;
    }

    void show() {
        int n = Math.min(what.choices().size(), BattleHud.KEYS);
        if (raised >= n) raised = -1;
        UICommandBuilder cmd = new UICommandBuilder();
        Roadside.draw(cmd, o.kit, o.look, what, raised, note);
        note = null;
        o.hud.send(cmd);
    }

    void key(int cell) {
        if (cell < 0 || cell >= Math.min(what.choices().size(), BattleHud.KEYS)) return;
        raised = cell;
        keyed = true;
        show();
    }

    /** The hotbar slot in the client's hand: a change is a key, where the key binding did not tell of it. */
    void poll(Store<EntityStore> store) {
        int s = Hotbars.activeSlot(store, o.player.getReference());
        if (s < 0) return;
        boolean moved = hand >= 0 && s != hand;
        hand = s;
        if (moved && s != raised) key(s);
    }

    void click(boolean left, float[] point) {
        if (!left) return;
        int n = Math.min(what.choices().size(), BattleHud.KEYS), cell = Roadside.cellAt(point, n);
        if (cell >= 0 && (cell != raised || !keyed)) {
            key(cell);
            return;
        }
        if (raised < 0 || !keyed) {
            note = n == 1 ? "Press 1, or click the cell first" : "Choose with a key or a click on a cell first";
            show();
            return;
        }
        take();
    }

    /** The raised choice is taken; refused, the card says why. */
    void take() {
        String name = what.choices().get(raised).title(), why;
        try {
            why = what.pick(raised);
        } catch (RuntimeException e) {          // the rules refuse what a cell let through: said, never thrown at the world
            Quiet.once("taking " + name, e);
            why = e.getMessage() == null ? "That cannot be done now" : e.getMessage();
        }
        o.log(why == null ? "took \"%s\"" : "refused \"%s\": %s", name, why);
        if (why == null) return;
        note = why;
        show();
    }
}
