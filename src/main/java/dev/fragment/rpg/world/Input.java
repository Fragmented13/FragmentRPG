package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;

/**
 * The player's input while a party member waits for its order (prompt P2, point 3; the Motion tab's Inputs; the d20
 * board of Dec 11 and Angel's word on it). The hotbar is empty for the fight: keys 1 to 5 pick the member's skills,
 * 6 its class power, 7 Guard, 8 its Signature, 9 a potion (a quick sip, after which the member still acts). A cell
 * can be clicked as well as keyed (Angel, Dec 11: "i would like to be able to have the option to also click on
 * them"): the click's point on the screen is read against the bar's cells (check 19, Dec 12). A left-click on a unit
 * aims and confirms; a move that needs no target goes on a left-click anywhere, or on a second click on its cell. A
 * right-click repeats the member's last order if the rules still allow it. While a flip is offered, a left-click
 * keeps the dice and a right-click turns the die over. The player commands every member of the party, allies too.
 */
final class Input {
    private Input() { }

    static final int POWER = Deck.POWER, GUARD = Deck.GUARD, SIGNATURE = Deck.SIGNATURE, POTION = Deck.POTION;

    /**
     * Every tick while choosing: the hotbar slot in the client's hand. When it changes (a key), that cell is raised and
     * its card shown. A click may have raised another cell meanwhile: the key of the slot already in the client's hand
     * then sends nothing, so that cell is raised again by a click (the game reports a key only when it changes the slot).
     */
    static void poll(Battle b, Store<EntityStore> store) {
        int s = Hotbars.activeSlot(store, b.player.getReference());
        if (s < 0) return;
        boolean moved = b.handHeld >= 0 && s != b.handHeld;
        b.handHeld = s;
        if (b.flipDie >= 0) return;                         // a flip is offered: the keys wait for its answer
        if (moved) b.keyed = true;
        if (b.slot >= 0 && !moved) return;                  // nothing new: the raised cell stays
        b.slot = s;
        BattleUnit m = b.of(b.fight.waiting());
        if (m != null) showBar(b, m);
    }

    /**
     * A number key, as a key binding of ours sends it (FragmentRPG_Cell1 to 9, 0.8.1): that cell is raised and its card
     * shown, as a slot change raises it, and also when its slot is already in the client's hand (a click had raised
     * another). A flip on offer is answered by a click, so the keys wait for it as poll's do.
     */
    static void key(Battle b, int cell, Store<EntityStore> store) {
        if (b.fight == null || b.flipDie >= 0 || cell < 0 || cell >= BattleHud.KEYS) return;
        BattleUnit m = b.of(b.fight.waiting());
        if (m == null) return;
        b.keyed = true;
        b.slot = cell;
        showBar(b, m);
    }

    /** The bar and the card for the member that must choose, with the chosen slot raised. */
    static void showBar(Battle b, BattleUnit m) {
        Unit u = m.unit;
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, b.kit, i, b.deck.cell(u, i, b.supplies.potions), i == b.slot);
        BattleHud.Card c = b.deck.card(u, m.player, b.slot, b.supplies.potions);
        if (b.note != null) c = new BattleHud.Card(c.piece(), c.title(), c.kind(), c.lines(), b.note, "");     // why the last click did nothing
        BattleHud.card(cmd, b.kit, c);
        b.hud.send(cmd);
        b.note = null;
    }

    static Skill skillAt(Unit u, int slot) {
        return Deck.skillAt(u, slot);
    }

    /**
     * The bar's cell a click's point is on, or -1. The point is the game's picture in units, x from -1 at the left to
     * +1 at the right and y from -1 at the top to +1 at the bottom (check 19, Dec 12), laid on the 1920 by 1080 the
     * interface is drawn for.
     */
    static int cellAt(float[] point) {
        if (point == null) return -1;
        double px = (point[0] + 1) / 2 * 1920, py = (point[1] + 1) / 2 * 1080;
        int top = 1080 - BattleHud.BAR_H + BattleHud.CELL_TOP;
        for (int i = 0; i < BattleHud.KEYS; i++) {
            int left = (1920 - BattleHud.BAR_W) / 2 + BattleHud.cellLeft(i);
            if (px >= left && px < left + BattleHud.CELL && py >= top && py < top + BattleHud.CELL) return i;
        }
        return -1;
    }

    /** A click while a member waits. left: aim and confirm (or raise the cell clicked); right: repeat. point: on the screen. */
    static void click(Battle b, boolean left, Ref<EntityStore> target, Store<EntityStore> store, float[] point) {
        if (b.state != Battle.State.CHOOSING) return;
        Unit w = b.fight.waiting();
        BattleUnit m = b.of(w);
        if (m == null) return;
        if (b.flipDie >= 0) {               // the flip's answer
            b.flip(!left);
            return;
        }
        String problem;
        if (!left) {
            Order last = b.lastOrders.get(w);
            problem = last == null ? "Nothing to repeat yet." : b.order(last);
            if (problem != null) note(b, m, problem);
            return;
        }
        int cell = b.barUp ? cellAt(point) : -1;
        if (cell >= 0) {
            boolean second = cell == b.slot && b.keyed;
            b.slot = cell;
            b.keyed = true;
            if (!second) {                  // a click on a cell raises it, as its key would
                showBar(b, m);
                return;
            }
            target = null;                  // a second click on its cell: the move goes as a click on nothing sends it
        }
        int s = b.slot >= 0 ? b.slot : Math.max(0, Hotbars.activeSlot(store, b.player.getReference()));
        BattleUnit clicked = b.at(target);
        if (!b.keyed && (s == POTION || s == GUARD || s == SIGNATURE || s == POWER)) {
            // the cell is raised only because that slot was in the player's hand before the fight: a first click
            // must not drink a potion or spend the turn on Guard
            note(b, m, "Choose with a key or a click on a cell first");
            return;
        }
        if (s == POTION) {
            problem = b.sip();
        } else if (s == GUARD) {
            problem = b.order(Order.guard());
        } else if (s == POWER) {
            problem = b.power();
        } else {
            Skill skill = skillAt(w, s);
            if (skill == null) {
                problem = "Choose a move with the keys 1 to 9, or click its cell";
            } else {
                Unit aim = null;
                if (skill.target == Skill.Target.ONE) {
                    if (clicked == null || clicked.unit.side != Unit.ENEMIES || clicked.unit.hp <= 0) {
                        note(b, m, "Click an enemy to use " + b.deck.shown(w, skill));
                        return;
                    }
                    aim = clicked.unit;
                } else if (skill.target == Skill.Target.ALLY) {
                    BattleUnit pick = clicked != null ? clicked : m;          // a click on nothing means yourself
                    if (pick.unit.side != Unit.PARTY || pick.unit.hp <= 0) {
                        note(b, m, "Click a party member to use " + b.deck.shown(w, skill));
                        return;
                    }
                    aim = pick.unit;
                } else if (skill.target == Skill.Target.ALL && skill.kind == Skill.Kind.ATTACK && clicked != null
                        && clicked.unit.side == Unit.ENEMIES && clicked.unit.hp > 0) {
                    aim = clicked.unit;     // a move on one rank: the rank of the enemy clicked
                }
                problem = b.order(Order.skill(skill, aim));
            }
        }
        if (problem != null) note(b, m, problem);
    }

    /**
     * A hero rolled, and turning one die over reads better (Flips.worth): the card shows both faces and what each would
     * do, the ribbon asks, and the fight waits for a click (the d20 board, point 2; a basic look until the art pass).
     */
    static void offerFlip(Battle b, BattleUnit m, Roll r, int die) {
        long now = System.currentTimeMillis();
        if (!b.barUp) PanelCue.barUp(b, m, now);           // a Payback's roll, in an enemy's turn
        int[] alt = r.alt(die);
        List<BattleHud.Line> lines = new ArrayList<>();
        lines.add(new BattleHud.Line("Rolled", Flips.says(b.k, r, r.readings, r.dice), BattleHud.INK));
        lines.add(new BattleHud.Line("Flipped", Flips.says(b.k, r, r.read(b.k, alt), alt), Deck.GREEN));
        lines.add(new BattleHud.Line("Flips", r.actor.flips + " left until a camp", BattleHud.SIG));
        String piece = b.deck.skillPiece(b.deck.shown(r.actor, r.skill));
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, b.kit, new BattleHud.Card(piece, "Flip", r.actor.name + "'s die", lines, "Left keeps, right flips", ""));
        b.hud.send(cmd);
        PanelCue.ribbon(b, "Flip " + r.dice[die] + " to " + alt[die] + "?", now, 120_000);
        b.plugin.info("fight %s: %s may flip a %d to a %d", Long.toHexString(b.startedAt), r.actor.name, r.dice[die], alt[die]);
    }

    private static void note(Battle b, BattleUnit m, String text) {
        // the rules' own reasons start small ("not enough mana for Fireball"): on the card they start a line
        b.note = text == null || text.isEmpty() ? text : Character.toUpperCase(text.charAt(0)) + text.substring(1);
        showBar(b, m);
        SoundCue.sound(b, b.look.sound("miss", null), 0.8f);
    }
}
