package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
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

    static final int GUARD = 6, SIGNATURE = 7, POTION = 8;

    /** Every tick while choosing: the hotbar slot, and the card for it when it changes. */
    static void poll(Battle b, Store<EntityStore> store) {
        Ref<EntityStore> me = b.player.getReference();
        InventoryComponent.Hotbar hb = Hotbars.hotbar(store, me);
        if (hb == null) return;
        int s = hb.getActiveSlot();
        if (s == b.slot) return;
        b.slot = s;
        Unit w = b.fight.waiting();
        BattleUnit m = b.of(w);
        if (m != null) showBar(b, m);
    }

    /** The bar and the card for the member that must choose, with the chosen slot lit. */
    static void showBar(Battle b, BattleUnit m) {
        Unit u = m.unit;
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = 0; i < BattleHud.KEYS; i++) {
            Skill s = skillAt(u, i);
            String name, cost;
            boolean usable;
            if (i == GUARD) {
                name = "Guard";
                cost = "+" + Math.round(b.k.GUARD_FLOW * u.flow) + " mana";
                usable = true;
            } else if (i == POTION) {
                name = "Potion";
                cost = b.supplies.potions + " left";
                usable = b.supplies.potions > 0;
            } else if (i == SIGNATURE) {
                name = u.sig == null ? null : u.sig.name;
                cost = u.sig == null ? null : Math.max(0, u.sigc) + "%";
                usable = u.sig != null && u.sigc >= 100;
            } else {
                name = s == null ? null : s.name;
                cost = s == null ? null : s.cost == 0 ? "free" : s.cost + " mana";
                usable = s != null && s.cost <= u.mana;
            }
            BattleHud.key(cmd, i, name, cost, usable, i == b.slot);
        }
        String[] card = card(b, m, b.slot);
        BattleHud.card(cmd, card[0], card[1], b.note != null ? b.note : card[2]);
        BattleHud.potions(cmd, b.supplies.potions);
        b.hud.send(cmd);
        b.note = null;
    }

    static Skill skillAt(Unit u, int slot) {
        if (slot == SIGNATURE) return u.sig;
        if (slot < 0 || slot >= GUARD) return null;
        return slot < u.kit.size() ? u.kit.get(slot) : null;
    }

    /** The card's three lines for a slot: what it is, what it does, what to do now. */
    static String[] card(Battle b, BattleUnit m, int slot) {
        Unit u = m.unit;
        String who = m.player ? "You" : u.name;
        if (slot == GUARD) return new String[]{"Guard", "Take half damage until your next turn, and draw extra mana.", "Click anywhere to guard."};
        if (slot == POTION) return new String[]{"Potion", "Drink before acting: " + Math.round(b.k.POTION * 100) + "% of your health back. You still act after.",
                b.supplies.potions > 0 ? "Click anywhere to drink." : "No potions left."};
        Skill s = skillAt(u, slot);
        if (s == null) return new String[]{who + ": choose with keys 1 to 9", "1-6 skills, 7 Guard, 8 Signature, 9 potion. Right-click repeats your last order.", ""};
        StringBuilder t = new StringBuilder();
        t.append(s.cost == 0 ? "No mana" : s.cost + " mana").append(" - ");
        switch (s.kind) {
            case ATTACK -> t.append(s.magic ? "Magic" : "Power").append(" x").append(s.mult).append(s.target == Skill.Target.ALL ? " on every enemy" : " on one enemy");
            case HEAL -> t.append("Heals ").append(s.target == Skill.Target.ALLIES ? "the party" : "one ally");
            case SHIELD -> t.append("A shield on one ally");
            case TAUNT -> t.append("Draws every attack for ").append(s.turns).append(" turns");
            case BULWARK -> t.append("A shield on yourself");
            case COVER, BASTION -> t.append("Cuts the damage the party takes");
            case RALLY -> t.append("The party hits harder for ").append(s.turns).append(" turns");
            case REVIVE -> t.append("Brings back the fallen");
        }
        if (s.kw != null) t.append(" - ").append(s.kw.word).append(' ').append(Math.round(s.chance * 100)).append('%');
        if (s.payoff != null) t.append(" - more against ").append(s.payoff.word);
        String how = switch (s.target) {
            case ONE -> "Click an enemy.";
            case ALLY -> "Click a party member.";
            default -> "Click anywhere to use it.";
        };
        if (slot == SIGNATURE && u.sigc < 100) how = "Not charged yet (" + Math.max(0, u.sigc) + "%).";
        else if (s.cost > u.mana) how = "Not enough mana.";
        return new String[]{s.name + (slot == SIGNATURE ? " (Signature)" : ""), t.toString(), how};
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
            InventoryComponent.Hotbar hb = Hotbars.hotbar(store, b.player.getReference());
            int s = hb == null ? 0 : hb.getActiveSlot();
            BattleUnit clicked = b.at(target);
            if (s == POTION) {
                problem = b.sip();
            } else if (s == GUARD) {
                problem = b.order(Order.guard());
            } else {
                Skill skill = skillAt(w, s);
                if (skill == null) {
                    problem = "Choose a skill with the keys 1 to 9 first.";
                } else {
                    Unit aim = null;
                    if (skill.target == Skill.Target.ONE) {
                        if (clicked == null || clicked.unit.side != Unit.ENEMIES || clicked.unit.hp <= 0) {
                            note(b, m, "Click an enemy to use " + skill.name + ".");
                            return;
                        }
                        aim = clicked.unit;
                    } else if (skill.target == Skill.Target.ALLY) {
                        BattleUnit pick = clicked != null ? clicked : m;          // a click on nothing means yourself
                        if (pick.unit.side != Unit.PARTY || pick.unit.hp <= 0) {
                            note(b, m, "Click a party member to use " + skill.name + ".");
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
        b.note = text;
        showBar(b, m);
        SoundCue.sound(b, b.look.sound("miss", null), 0.8f);
    }
}
