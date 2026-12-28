package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Asks;
import dev.fragment.rpg.stage.Page;
import dev.fragment.rpg.stage.Road;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntFunction;

/**
 * A run's road on the screen (step 4 of the plan, Dec 12; basic looks, Angel's "Art after the game"). Between two
 * fights of a run the party stands on the arena, the turn rail and the enemies' plates are gone, and the road's
 * question takes the skill bar: one cell a choice (a door, a rest, a member's potion, the way on), centred on the bar
 * and keyed 1 to n, its card beside it, the stage and the question on the ribbon, and what the party carries (food,
 * potions, the Dungeon's dice) at the card's foot. A key, or a click on a cell, raises a choice and shows its card; a
 * click anywhere else, or a second click on the raised cell, takes it (as a move that needs no target goes in a fight).
 * Nothing here is new to the client: the bar's own cells, moved and hidden by the seven properties the code sets.
 * A question that has a page ({@link Asks#page}: a pick, a lesson, an event, a station) is drawn as one by PageView, in the bar's
 * place, unless look.json's kit.pages says no; there a choice is taken by its own key or a click on it, never by a click beside it.
 */
final class Roadside {
    private Roadside() { }

    /**
     * The kit's picture for a choice: a skill's own, as its cell on the bar has it (a skill with no picture yet shows the
     * Strike's, as there); else look.json kit.road's (the kit's stand-ins until the art pass paints the road's own).
     */
    static String piece(Kit kit, Look look, Road.Choice c) {
        String pic = c.picture();
        if (pic != null && pic.startsWith(Road.SKILL)) {
            String key = look.moveKey(c.kind(), pic.substring(Road.SKILL.length()));     // a let-go's kind is its unit's name
            return key != null && kit.has("Skill_" + key) ? "Skill_" + key : "Skill_Strike";
        }
        String p = look.roadPiece(pic);
        return kit.has(p) ? p : "Skill_Lock";
    }

    /** The left edge of choice j of n on the bar: the n cells centred on the bar's panel, as far apart as the skills'. */
    static int left(Kit kit, int j, int n) {
        Places.At a = kit.places.at("RpgK0"), c = kit.places.at("RpgK1");
        int pitch = c.left() - a.left();
        return (kit.places.at("RpgBar").w() - (n * a.w() + (n - 1) * (pitch - a.w()))) / 2 + pitch * j;
    }

    /** How long a raised choice of a page waits before the same key takes it: one press can tell of itself twice (a key, and the slot in the hand). */
    static final long AGAIN = 300;

    /** The page a question is shown as, or null: on the bar. */
    static Page page(Look look, Asks road) {
        return look.pages() ? road.page() : null;
    }

    /** The question as a page, or on the bar with its card and the ribbon; whichever it was before is taken away. */
    static void ask(UICommandBuilder cmd, Kit kit, Look look, Asks road, int raised, String note, IntFunction<PageView.Seat> seats) {
        ask(cmd, kit, look, road, raised, -1, note, seats);
    }

    /** turned: the card of a page that a second look is taken at, or -1. */
    static void ask(UICommandBuilder cmd, Kit kit, Look look, Asks road, int raised, int turned, String note, IntFunction<PageView.Seat> seats) {
        Page page = page(look, road);
        BattleHud.who(cmd, kit, null, null, null);
        BattleHud.barShown(cmd, page == null);
        BattleHud.cardShown(cmd, page == null);
        if (page == null) {
            if (look.pages()) PageView.hide(cmd);
            draw(cmd, kit, look, road, raised, note);
            return;
        }
        BattleHud.ribbon(cmd, kit, null, null, null);
        PageView.draw(cmd, kit, look, page, raised, turned, note, seats);
    }

    /** The choice a click's point is on, on the page or on the bar; -1 for none. */
    static int at(Kit kit, Look look, Asks road, float[] point) {
        Page page = page(look, road);
        if (page == null) return cellAt(kit, point, Math.min(road.choices().size(), BattleHud.KEYS));
        double[] p = point == null ? null : Pointer.on(point, Places.Side.MIDDLE);
        return p == null ? -1 : PageView.at(kit, page, p[0], p[1]);
    }

    /** The card of a page a point is on that a second look can be taken at, or -1. */
    static int turns(Kit kit, Look look, Asks road, float[] point) {
        Page page = page(look, road);
        double[] p = page == null || point == null ? null : Pointer.on(point, Places.Side.MIDDLE);
        return p == null ? -1 : PageView.turns(kit, page, p[0], p[1]);
    }

    /** Whether a choice only turns the page (another spell's forms): it is taken as it is raised. */
    static boolean turns(Page page, int choice) {
        return page instanceof Page.Cards c && choice >= 0 && choice < c.tabs().size();
    }

    /** What a number does to a page; a click on a choice is its number. */
    enum Does {
        /** Nothing: the same press told a second time, by the hotbar's slot after the key. */
        NOTHING,
        /** That choice is raised. */
        RAISE,
        /** The raised choice is taken. */
        TAKE,
        /** Another spell's forms are shown. */
        TURN,
        /** That spell's forms stand there already: they are pointed out, for the page goes on by one of them only. */
        POINT
    }

    /** What the number of a choice does. since: how long ago the last number did something, ms. */
    static Does does(Page page, int choice, int raised, long since) {
        if (turns(page, choice)) return choice != ((Page.Cards) page).tab() ? Does.TURN : since > AGAIN ? Does.POINT : Does.NOTHING;
        return choice != raised ? Does.RAISE : since > AGAIN ? Does.TAKE : Does.NOTHING;
    }

    /** The road's question as it stands, for the player (Battle's note, if one is waiting, in the card's last line). */
    static void show(Battle b) {
        Page page = page(b.look, b.road);
        show(b, page != null && !page.equals(b.roadPage));
    }

    /** opens: a page that was not there comes in, card after card. */
    private static void show(Battle b, boolean opens) {
        Road road = b.road;
        if (b.roadRaised >= Math.min(road.choices().size(), BattleHud.KEYS)) b.roadRaised = -1;
        UICommandBuilder cmd = new UICommandBuilder();
        ask(cmd, b.kit, b.look, road, b.roadRaised, b.roadTurned, b.note, i -> i < b.party.size() ? PageView.seat(b.look, b.kit, b.party.get(i)) : null);
        b.note = null;
        b.bannerUntil = -1;                 // a Victory still on its way off must not take the road's words with it
        Page page = page(b.look, road);
        b.roadPage = page;
        int mine = ++b.roadDrawn;
        if (opens) PageView.enter(cmd, b.kit, page, 0);
        b.hud.send(cmd);
        if (opens) b.runners.add(PageCue.enter(b.kit, page, System.currentTimeMillis(), b.hud::send, () -> b.state == Battle.State.ROAD && b.roadDrawn == mine && !b.roadTaking));
    }

    /** Nothing is raised, and what the page asks for shows itself: a click beside it all, or the number of the spell whose forms stand there. */
    private static void point(Battle b) {
        b.roadRaised = b.roadTurned = -1;
        show(b, false);
        int mine = b.roadDrawn;
        b.runners.add(PageCue.point(b.kit, b.roadPage, System.currentTimeMillis(), b.hud::send, () -> b.state == Battle.State.ROAD && b.roadDrawn == mine && !b.roadTaking));
    }

    /**
     * The cells (the raised one up), the card (the raised choice's, the first one's while none is), the ribbon: what
     * show sends, apart from a Battle so that the interface's test runs it on every question of whole runs.
     */
    static void draw(UICommandBuilder cmd, Kit kit, Look look, Asks road, int raised, String note) {
        List<Road.Choice> all = road.choices();
        int n = Math.min(all.size(), BattleHud.KEYS);
        for (int i = 0; i < BattleHud.KEYS; i++) {
            BattleHud.show(cmd, "#RpgK" + i, i < n);
            if (i >= n) continue;
            Road.Choice c = all.get(i);
            BattleHud.cell(cmd, kit, i, new BattleHud.Cell(piece(kit, look, c), c.open(), c.tag(), BattleHud.INK, c.name(), null, -1), i == raised);
            BattleHud.cellAt(cmd, kit, i, left(kit, i, n), i == raised);
        }
        if (n > 0) {
            Road.Choice c = all.get(raised >= 0 && raised < n ? raised : 0);
            BattleHud.Card card = BattleHud.Card.plain(piece(kit, look, c), c.title(), says(c));
            BattleHud.card(cmd, kit, note != null ? card.refused(note) : card, false);
        }
        BattleHud.ribbon(cmd, kit, null, road.where(), road.ask());
    }

    /** What a choice says, its lines in a row: "The back row. Power: Steady." A card's own text needs no label before it. */
    static String says(Road.Choice c) {
        StringBuilder b = new StringBuilder();
        for (Road.Line l : c.lines()) {
            String s = l.name() == null || l.name().isEmpty() || l.name().equals(c.title()) ? l.value() : l.name() + ": " + l.value();
            if (s == null || s.isEmpty()) continue;
            if (!b.isEmpty()) b.append(".?!".indexOf(b.charAt(b.length() - 1)) >= 0 ? " " : ". ");
            b.append(s);
        }
        return b.toString();
    }

    /** The bar's cells back where the fight draws them: every one shown. */
    static void hide(UICommandBuilder cmd, Kit kit) {
        for (int i = 0; i < BattleHud.KEYS; i++) {
            BattleHud.show(cmd, "#RpgK" + i, true);
            BattleHud.cellAt(cmd, kit, i, kit.places.at("RpgK" + i).left(), false);
        }
    }

    /** A number key (a key binding of ours, or the hotbar's slot changing): that choice is raised and its card shown. */
    static void key(Battle b, int cell) {
        if (b.state != Battle.State.ROAD || b.roadTaking || cell < 0 || cell >= b.road.choices().size()) return;
        Page page = page(b.look, b.road);
        long now = System.currentTimeMillis();
        Does does = page == null ? Does.RAISE : does(page, cell, b.roadRaised, now - b.roadAt);
        if (does == Does.NOTHING) return;
        b.roadAt = now;
        switch (does) {
            case TAKE -> take(b);
            case TURN, POINT -> {
                b.note = b.road.pick(cell);
                b.roadRaised = b.roadTurned = -1;
                if (does == Does.TURN) show(b, true);
                else point(b);
            }
            default -> {
                b.roadRaised = cell;
                b.roadKeyed = true;
                show(b);
            }
        }
    }

    /** The hotbar slot in the client's hand, every tick on the road: a change is a key (the game reports a key so). */
    static void poll(Battle b, Store<EntityStore> store) {
        int s = Hotbars.activeSlot(store, b.player.getReference());
        if (s < 0) return;
        boolean moved = b.handHeld >= 0 && s != b.handHeld;
        b.handHeld = s;
        if (moved) key(b, s);
    }

    /**
     * A click on the road. Left on a cell: that choice is raised (a second click on it takes it); left anywhere else:
     * the raised choice is taken. A right click on a page's card turns it over for all it says, or back.
     */
    static void click(Battle b, boolean left, float[] point) {
        if (b.state != Battle.State.ROAD || b.roadTaking) return;
        if (!left) {
            int card = turns(b.kit, b.look, b.road, point);
            if (card == b.roadTurned) card = -1;
            if (card == b.roadTurned) return;
            b.roadTurned = card;
            show(b, false);
            return;
        }
        int n = Math.min(b.road.choices().size(), BattleHud.KEYS);
        int cell = at(b.kit, b.look, b.road, point);
        if (page(b.look, b.road) != null) {
            if (cell >= 0) key(b, cell);
            else point(b);                          // beside them all: the raised one goes back
            return;
        }
        if (cell >= 0 && (cell != b.roadRaised || !b.roadKeyed)) {
            b.roadRaised = cell;
            b.roadKeyed = true;
            show(b);
            return;
        }
        if (b.roadRaised < 0 || !b.roadKeyed) {
            b.note = n == 1 ? "Press 1, or click it first" : "Pick one first";
            show(b);
            return;
        }
        take(b);
    }

    /** The raised choice is taken; a large card goes to the middle first and stands there a moment. */
    static void take(Battle b) {
        Page p = page(b.look, b.road);
        int goes = PageView.goes(p, b.roadRaised);
        if (goes >= 0) {
            if (b.roadTurned >= 0) {                // (it goes as it was offered)
                b.roadTurned = -1;
                show(b, false);
            }
            b.roadTaking = true;
            b.runners.add(PageCue.take(b.kit, b.look, p, goes, System.currentTimeMillis(), b.options.reduced, b.hud::send, () -> b.state == Battle.State.ROAD, () -> taken(b)));
            return;
        }
        taken(b);
    }

    /** The road goes on, or says why it cannot. */
    private static void taken(Battle b) {
        b.roadTaking = false;
        b.roadTurned = -1;
        b.roadPage = null;
        String why = b.road.pick(b.roadRaised);
        if (why != null) {
            b.note = why;
            show(b);
            return;
        }
        b.roadStepped(System.currentTimeMillis());
    }

    /** The choice of n a click's point is on, or -1 (the point as Input.cellAt reads it: -1 to +1 across the picture). */
    static int cellAt(Kit kit, float[] point, int n) {
        if (point == null) return -1;
        double[] p = Pointer.on(point, Places.Side.MIDDLE);
        for (int j = 0; j < n; j++) {
            int[] r = kit.places.screen("RpgK" + j);
            r[0] += left(kit, j, n) - kit.places.at("RpgK" + j).left();
            r[1] -= BattleHud.CELL_UP;
            r[3] += BattleHud.CELL_UP;
            if (Input.in(r, p[0], p[1])) return j;
        }
        return -1;
    }
}
