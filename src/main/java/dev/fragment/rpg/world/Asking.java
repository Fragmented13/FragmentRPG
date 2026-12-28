package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Page;

/**
 * A question of a journey on the bar, as the road's are in a run (Roadside, which draws it): a key or a click on a cell raises a
 * choice, a click anywhere else takes it. A question shown as a page (stage.Page) takes a choice by its own key again, or a click on
 * it; a right click on a card turns it over for all it says. The camera and the cursor are the journey's (OnFoot).
 */
final class Asking {
    private final OnFoot o;
    Asks what;
    int raised = -1;
    /** The card a second look is taken at (a right click), or -1. */
    private int turned = -1;
    private boolean keyed;
    private String note;
    private int hand = -1;
    /** When the raised choice was raised. */
    private long at;
    /** How often this one was drawn: a motion under way stops when it is drawn anew. */
    private int drawn;
    /** A card is on its way to the middle: nothing else is heard until it is taken. */
    private boolean taking;

    Asking(OnFoot o, Asks what) {
        this.o = o;
        this.what = what;
    }

    void show() {
        show(drawn == 0);
    }

    /** opens: a page that was not there comes in, card after card. */
    private void show(boolean opens) {
        int n = Math.min(what.choices().size(), BattleHud.KEYS);
        if (raised >= n) raised = -1;
        UICommandBuilder cmd = new UICommandBuilder();
        Roadside.ask(cmd, o.kit, o.look, what, raised, turned, note, i -> i < o.band.members.size() ? PageView.seat(o.look, o.kit, o.band.members.get(i)) : null);
        note = null;
        Page page = Roadside.page(o.look, what);
        int mine = ++drawn;
        if (opens && page != null) PageView.enter(cmd, o.kit, page, 0);
        if (opens) o.heard.role(PageView.large(page) ? "deal" : "open");
        o.hud.send(cmd);
        if (opens && page != null) o.runners.add(PageCue.enter(o.kit, page, System.currentTimeMillis(), o.hud::send, () -> o.asking == this && drawn == mine && !taking));
    }

    /** Nothing is raised, and what the page asks for shows itself: a click beside it all, or the number of the spell whose forms stand there. */
    private void point() {
        raised = turned = -1;
        show(false);
        int mine = drawn;
        o.runners.add(PageCue.point(o.kit, Roadside.page(o.look, what), System.currentTimeMillis(), o.hud::send, () -> o.asking == this && drawn == mine && !taking));
    }

    void key(int cell) {
        if (taking || cell < 0 || cell >= Math.min(what.choices().size(), BattleHud.KEYS)) return;
        Page page = Roadside.page(o.look, what);
        long now = System.currentTimeMillis();
        Roadside.Does does = page == null ? Roadside.Does.RAISE : Roadside.does(page, cell, raised, now - at);
        if (does == Roadside.Does.NOTHING) return;
        at = now;
        if (does != Roadside.Does.TAKE && does != Roadside.Does.TURN) o.heard.role(does == Roadside.Does.POINT ? "move" : "raise");
        switch (does) {
            case TAKE -> take();
            case TURN, POINT -> {                       // a spell's forms: nothing is taken yet
                note = what.pick(cell);
                raised = turned = -1;
                if (does == Roadside.Does.TURN) show(true);
                else point();
            }
            default -> {
                raised = cell;
                keyed = true;
                show();
            }
        }
    }

    /** The hotbar slot in the client's hand: a change is a key, where the key binding did not tell of it. */
    void poll(Store<EntityStore> store) {
        int s = Hotbars.activeSlot(store, o.player.getReference());
        if (s < 0) return;
        boolean moved = hand >= 0 && s != hand;
        hand = s;
        if (moved && s != raised) key(s);
    }

    /** A second look at the card under a right click: all it does, in the place of its short line; or back. */
    private void look(float[] point) {
        int card = Roadside.turns(o.kit, o.look, what, point);
        if (card == turned) card = -1;
        if (card == turned) return;
        turned = card;
        o.heard.role("move");
        show(false);
    }

    void click(boolean left, float[] point) {
        if (taking) return;
        if (!left) {
            look(point);
            return;
        }
        int n = Math.min(what.choices().size(), BattleHud.KEYS), cell = Roadside.at(o.kit, o.look, what, point);
        if (Roadside.page(o.look, what) != null) {
            if (cell >= 0) key(cell);
            else point();                                // beside them all: the raised one goes back
            return;
        }
        if (cell >= 0 && (cell != raised || !keyed)) {
            key(cell);
            return;
        }
        if (raised < 0 || !keyed) {
            note = n == 1 ? "Press 1, or click it first" : "Pick one first";
            show();
            return;
        }
        take();
    }

    /** The raised choice is taken; a large card goes to the middle first and stands there a moment. */
    void take() {
        Page p = Roadside.page(o.look, what);
        int goes = PageView.goes(p, raised);
        if (!taking && goes >= 0) {
            if (turned >= 0) {                      // (it goes as it was offered)
                turned = -1;
                show(false);
            }
            taking = true;
            o.heard.role("take");
            o.runners.add(PageCue.take(o.kit, o.look, p, goes, System.currentTimeMillis(), o.calm(), o.hud::send, () -> o.asking == this, this::taken));
            return;
        }
        taken();
    }

    /** The rules are told; refused, the card says why. */
    private void taken() {
        boolean card = taking;              // a large card was heard as it went to the middle
        taking = false;
        String name = what.choices().get(raised).title(), why;
        try {
            why = what.pick(raised);
        } catch (RuntimeException e) {          // the rules refuse what a cell let through: said, never thrown at the world
            Quiet.once("taking " + name, e);
            why = e.getMessage() == null ? "That cannot be done now" : e.getMessage();
        }
        o.log(why == null ? "took \"%s\"" : "refused \"%s\": %s", name, why);
        if (why == null) {
            if (!card) o.heard.role("choose");
            return;
        }
        o.heard.role("no");
        note = why;
        show();
    }
}
