package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

/**
 * The player's input while a party member waits for its order (prompt P2, point 3; the Motion tab's Inputs). The
 * hotbar is empty for the fight: keys 1 to 6 pick the member's skills, 7 Guard, 8 its Signature, 9 a potion (a quick
 * sip, after which the member still acts). A left-click on a unit aims and confirms; a skill that needs no target goes
 * on any left-click. A right-click repeats the member's last order if the rules still allow it. The player commands
 * every member of the party, allies too.
 */
final class Input {
    private Input() { }

    static final int GUARD = Deck.GUARD, SIGNATURE = Deck.SIGNATURE, POTION = Deck.POTION;

    /** Every tick while choosing: the hotbar slot, and the card for it when it changes. */
    static void poll(Battle b, Store<EntityStore> store) {
        int s = Hotbars.activeSlot(store, b.player.getReference());
        if (s < 0 || s == b.slot) return;
        if (b.slot >= 0) b.keyed = true;
        b.slot = s;
        Unit w = b.fight.waiting();
        BattleUnit m = b.of(w);
        if (m != null) showBar(b, m);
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

    /** A click while a member waits. left: aim and confirm; right: repeat. */
    static void click(Battle b, boolean left, Ref<EntityStore> target, Store<EntityStore> store) {
        if (b.state != Battle.State.CHOOSING) return;
        Unit w = b.fight.waiting();
        BattleUnit m = b.of(w);
        if (m == null) return;
        String problem;
        if (!left) {
            Order last = b.fight.lastOrder(w);
            problem = last == null ? "Nothing to repeat yet." : b.order(last);
        } else {
            int s = Math.max(0, Hotbars.activeSlot(store, b.player.getReference()));
            BattleUnit clicked = b.at(target);
            if (!b.keyed && (s == POTION || s == GUARD || s == SIGNATURE)) {
                // the cell is raised only because that slot was in the player's hand before the fight: a first click
                // must not drink a potion or spend the turn on Guard
                note(b, m, "Choose with a key first");
                return;
            }
            if (s == POTION) {
                problem = b.sip();
            } else if (s == GUARD) {
                problem = b.order(Order.guard());
            } else {
                Skill skill = skillAt(w, s);
                if (skill == null) {
                    problem = "Choose a skill with the keys 1 to 9 first";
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
                    }
                    problem = b.order(Order.skill(skill, aim));
                }
            }
        }
        if (problem != null) note(b, m, problem);
    }

    private static void note(Battle b, BattleUnit m, String text) {
        // the rules' own reasons start small ("not enough mana for Fireball"): on the card they start a line
        b.note = text == null || text.isEmpty() ? text : Character.toUpperCase(text.charAt(0)) + text.substring(1);
        showBar(b, m);
        SoundCue.sound(b, b.look.sound("miss", null), 0.8f);
    }
}
