package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Choice;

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
        if (b.asking()) return;                             // a flip is offered: the keys wait for its answer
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
        if (b.state == Battle.State.ROAD) {             // a run between two fights: the road's question (Roadside)
            Roadside.key(b, cell);
            return;
        }
        if (!listens(b.state)) return;                  // a key queued before the fight stopped draws no bar (F6)
        if (b.fight == null || b.asking() || cell < 0 || cell >= BattleHud.KEYS) return;
        BattleUnit m = b.of(b.fight.waiting());
        if (m == null) return;
        b.keyed = true;
        b.slot = cell;
        showBar(b, m);
    }

    /**
     * Whether a fight in this state takes a click or a key at all: not once it has stopped (DONE), when its HUD is gone
     * (the review of Dec 16, F6). In every other state input goes where it went before.
     */
    static boolean listens(Battle.State s) {
        return s != Battle.State.DONE;
    }

    /** The bar and the card for the member that must choose, with the chosen slot raised. */
    static void showBar(Battle b, BattleUnit m) {
        Unit u = m.unit;
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, b.kit, i, b.deck.cell(u, i, b.supplies.potions), i == b.slot);
        BattleHud.Card c = b.k.ELEMENTS != 0 ? b.deck.card(u, m.player, b.slot, b.supplies.potions, b.fight.foes)
                : b.deck.card(u, m.player, b.slot, b.supplies.potions);
        if (b.note != null) c = new BattleHud.Card(c.piece(), c.title(), c.kind(), c.lines(), b.note, "");     // why the last click did nothing
        BattleHud.card(cmd, b.kit, c);
        if (b.k.ELEMENTS != 0) {        // the plates say Weak or Resists for the attack raised (none: as they were)
            Skill s = skillAt(u, b.slot);
            b.raised = s != null && s.kind == Skill.Kind.ATTACK && b.slot != Deck.POWER ? s : null;
            b.raisedBy = b.raised != null ? u : null;
            b.drawFoes(cmd);
        }
        b.hud.send(cmd);
        b.note = null;
    }

    /**
     * With Rules.ELEMENTS, a click on an enemy's plate that would aim nothing (no move chosen yet, or a move for the
     * party raised) shows that enemy's card where a move's card shows (Deck.foeCard: its Weak and Resists); the next key
     * or cell shows the move's card again. True if it did.
     */
    static boolean foeCard(Battle b, BattleUnit plate) {
        if (b.k.ELEMENTS == 0 || plate == null || plate.unit.side != Unit.ENEMIES || plate.unit.hp <= 0) return false;
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, b.kit, b.deck.foeCard(plate.unit));
        b.hud.send(cmd);
        return true;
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

    /**
     * The unit of a side (Unit.PARTY or ENEMIES) a click's point is on, by the picture the camera gives
     * (BattleCamera.picture) and each unit's box at its seat (lying, if it is down), as Stage sees them; of boxes that
     * overlap, the one whose middle the point is nearest; null if none. Where the game names no creature (a click
     * beside one) or one of the wrong side, this reads the point itself.
     */
    static BattleUnit unitAt(Battle b, float[] point, int side) {
        if (point == null || b.arena == null || b.camera.lens() == null) return null;
        double[] pic = b.camera.picture(System.currentTimeMillis());
        if (pic == null) return null;
        double yaw = pic[3], pitch = pic[4];
        org.joml.Vector3d eye = new org.joml.Vector3d(pic[0], pic[1], pic[2]);
        org.joml.Vector3d at = new org.joml.Vector3d(eye.x - Math.sin(yaw) * Math.cos(pitch), eye.y + Math.sin(pitch), eye.z - Math.cos(yaw) * Math.cos(pitch));
        double[] e = b.arena.lane(eye), a = b.arena.lane(at);
        double[] eyeLane = {e[0], e[1], eye.y - b.arena.middle.y}, atLane = {a[0], a[1], at.y - b.arena.middle.y};
        double px = (point[0] + 1) / 2 * 1920, py = (point[1] + 1) / 2 * 1080;
        BattleUnit best = null;
        double nearest = Double.POSITIVE_INFINITY;
        for (BattleUnit u : b.all()) {
            if (u.unit.side != side || u.place == null || (!u.player && !u.live())) continue;
            dev.fragment.rpg.stage.Stage.Seat seat = u.down ? dev.fragment.rpg.stage.Stage.lying(u.place) : u.place;
            double[] r = dev.fragment.rpg.stage.Stage.onScreen(seat, eyeLane, atLane, b.camera.lens(), 1920, 1080);
            if (r == null) continue;
            if (px < r[0] - PICK_SLACK || px > r[2] + PICK_SLACK || py < r[1] - PICK_SLACK || py > r[3] + PICK_SLACK) continue;
            // a box is a little larger than its creature on the screen, so of two the point is on, the one whose
            // middle it is nearer, measured in each box's own size, is the one meant
            double dx = (px - (r[0] + r[2]) / 2) / Math.max(1, r[2] - r[0]), dy = (py - (r[1] + r[3]) / 2) / Math.max(1, r[3] - r[1]);
            double off = dx * dx + dy * dy;
            if (off < nearest) {
                best = u;
                nearest = off;
            }
        }
        return best;
    }

    /**
     * The unit whose plate a click's point is on: an enemy's docked plate down the right edge, or a party member's row
     * at the bottom left (as BattleHud lays them), or null. A plate is a large mark that stands still, and it is clicked
     * wherever its unit stands (0.1.39 to 0.1.42: clicks on two wolves went missing, never reaching the server, while
     * a notification of Windows stood on the screen; with it gone every click arrived, 0.1.44's log).
     */
    static BattleUnit plateAt(Battle b, float[] point) {
        if (point == null) return null;
        double px = (point[0] + 1) / 2 * 1920, py = (point[1] + 1) / 2 * 1080;
        List<BattleHud.Foe> list = new ArrayList<>();
        List<BattleUnit> who = new ArrayList<>();
        for (BattleUnit u : b.foes) {
            list.add(new BattleHud.Foe(u.unit.name, u.unit.level, u.shownHp, u.unit.maxHp, u.lossNow, u.unit == b.acting || u.unit == b.aimed,
                    null, null, b.tag(u), !u.fallen));
            who.add(u);
        }
        int[][] rects = BattleHud.foeRects(list);
        for (int i = 0; i < rects.length; i++) {
            int[] r = rects[i];
            if (r != null && px >= r[0] && px < r[0] + r[2] && py >= r[1] && py < r[1] + r[3]) return who.get(i);
        }
        for (int i = 0; i < b.party.size() && i < BattleHud.PARTY_ROWS; i++) {
            int[] r = BattleHud.partyRect(i);
            if (px >= r[0] && px < r[0] + r[2] && py >= r[1] && py < r[1] + r[3]) return b.party.get(i);
        }
        return null;
    }

    /** How far outside a unit's box on the screen a click still counts as on it, px of 1080. */
    static final double PICK_SLACK = 8;

    /** A click while a member waits. left: aim and confirm (or raise the cell clicked); right: repeat. point: on the screen. */
    static void click(Battle b, boolean left, Ref<EntityStore> target, Store<EntityStore> store, float[] point) {
        if (b.state == Battle.State.ROAD) {
            Roadside.click(b, left, point);
            return;
        }
        if (b.state != Battle.State.CHOOSING) {
            refused(b, null, "the fight is " + b.state.name().toLowerCase(java.util.Locale.ROOT) + ", nobody is asked to choose");
            return;
        }
        Unit w = b.fight.waiting();
        BattleUnit m = b.of(w);
        if (m == null) {
            refused(b, null, "nobody waits for an order");
            return;
        }
        if (b.flipDie >= 0) {               // the flip's answer
            b.flip(!left);
            return;
        }
        if (b.asking()) {                   // (GROWTH) a choice's
            Choice c = b.fight.choice();
            int with = left ? 0 : 1;
            if (c.aims()) {
                BattleUnit on = plateAt(b, point) != null ? plateAt(b, point) : b.at(target) != null ? b.at(target) : unitAt(b, point, Unit.ENEMIES);
                with = !left ? -1 : c.bodies().size() == 1 ? 0 : on == null ? -1 : c.bodies().indexOf(on.unit);
                if (left && with < 0) {
                    offerChoice(b, m, c);
                    return;
                }
            }
            b.choice(with);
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
        BattleUnit named = b.at(target), clicked = named;
        BattleUnit plate = plateAt(b, point);
        if (plate != null) clicked = plate;                 // a click on a plate aims at its unit, wherever it stands
        if (!b.keyed && (s == POTION || s == GUARD || s == SIGNATURE || s == POWER)) {
            // the cell is raised only because that slot was in the player's hand before the fight: a first click
            // must not drink a potion or spend the turn on Guard
            if (foeCard(b, plate)) return;
            note(b, m, "Choose with a key or a click on a cell first");
            return;
        }
        if (s == POTION) {
            if (clicked != null && b.throwAt(clicked.unit)) return;     // (GROWTH) a card throws it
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
                // the game names the first entity it meets on its way from the camera, which can be a member standing
                // in front of the enemy aimed at, or nothing on a click beside a creature: a move for one side takes a
                // unit of that side under the point, read against the picture
                int side = skill.target == Skill.Target.ALLY ? Unit.PARTY
                        : skill.target == Skill.Target.ONE || skill.target == Skill.Target.ENEMY || skill.kind == Skill.Kind.ATTACK ? Unit.ENEMIES : -1;
                if (side >= 0 && (clicked == null || clicked.unit.side != side)) {
                    BattleUnit under = unitAt(b, point, side);
                    if (under != null) clicked = under;
                }
                b.plugin.info("fight %s: a click for %s at %s: the game named %s, taken as %s", Long.toHexString(b.startedAt), skill.name,
                        point == null ? "no point" : String.format("%.3f %.3f", point[0], point[1]), named == null ? "nothing" : named.unit.name,
                        clicked == null ? "nothing" : clicked.unit.name);
                if (skill.target == Skill.Target.ONE || skill.target == Skill.Target.ENEMY) {     // (R3) Quarry is aimed as an attack is
                    if (clicked == null || clicked.unit.side != Unit.ENEMIES || clicked.unit.hp <= 0) {
                        note(b, m, "Click an enemy to use " + b.deck.shown(w, skill));
                        return;
                    }
                    aim = clicked.unit;
                } else if (skill.target == Skill.Target.ALLY) {
                    BattleUnit pick = clicked != null ? clicked : m;          // a click on nothing means yourself
                    if (pick.unit.side != Unit.PARTY || pick.unit.hp <= 0) {
                        if (foeCard(b, plate)) return;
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
        String piece = b.deck.skillPiece(r.actor, b.deck.shown(r.actor, r.skill));
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, b.kit, new BattleHud.Card(piece, "Flip", r.actor.name + "'s die", lines, "Left keeps, right flips", ""));
        b.hud.send(cmd);
        PanelCue.ribbon(b, "Flip " + r.dice[die] + " to " + alt[die] + "?", now, 120_000);
        b.plugin.info("fight %s: %s may flip a %d to a %d", Long.toHexString(b.startedAt), r.actor.name, r.dice[die], alt[die]);
    }

    /**
     * (C3) Second Sight or Thread Turner asks the holder: "Turn Bear's die with your flip?" With the flip's own pieces: its
     * card (the die as it lies and turned, the holder's flips) and the ribbon's two lines (the card's name, the question).
     * A refusal keeps the die. In an enemy's turn it waits as a Payback's flip does.
     */
    static void offerTurn(Battle b, BattleUnit m, Roll r, int die, boolean foe) {
        long now = System.currentTimeMillis();
        if (!b.barUp) PanelCue.barUp(b, m, now);
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, b.kit, turnCard(b.k, b.deck, r, m.unit, die, foe));
        b.hud.send(cmd);
        PanelCue.ribbon(b, foe ? "Thread Turner" : "Second Sight", ask(r.actor), now, 120_000);
        b.plugin.info("fight %s: %s may turn %s's %d to a %d", Long.toHexString(b.startedAt), m.unit.name, r.actor.name, r.dice[die], 21 - r.dice[die]);
    }

    /** The card of a turn of another's die: the die as it lies and turned, and the holder's flips. */
    static BattleHud.Card turnCard(dev.fragment.rpg.rules.Rules k, Deck deck, Roll r, Unit holder, int die, boolean foe) {
        int[] alt = r.alt(die);
        List<BattleHud.Line> lines = new ArrayList<>();
        lines.add(new BattleHud.Line("Rolled", Flips.says(k, r, r.readings, r.dice), BattleHud.INK));
        lines.add(new BattleHud.Line("Turned", Flips.says(k, r, r.read(k, alt), alt), Deck.GREEN));
        lines.add(new BattleHud.Line("Flips", holder.flips + " left until a camp", BattleHud.SIG));
        String piece = deck.skillPiece(r.actor, deck.shown(r.actor, r.skill));
        return new BattleHud.Card(piece, foe ? "Thread Turner" : "Second Sight", holder.name + "'s flip", lines, "Left keeps, right turns", "");
    }

    /**
     * (GROWTH) What only the player decides in the middle of a move ({@link Choice}), with the flip's own pieces: a die of a spin, a
     * throw or a wall turned over, a die on the table taken, loose stones thrown, which row reads which side: left leaves it, right does
     * it. A blow he has wound up falls on the enemy clicked, and waits a turn more on a right click.
     */
    static void offerChoice(Battle b, BattleUnit m, Choice c) {
        long now = System.currentTimeMillis();
        if (!b.barUp) PanelCue.barUp(b, m, now);
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, b.kit, choiceCard(b.deck, c));
        b.hud.send(cmd);
        PanelCue.ribbon(b, c.src(), choiceAsk(c), now, 120_000);
        b.plugin.info("fight %s: %s is asked %s for %s: %d or %d, on %d", Long.toHexString(b.startedAt), c.who().name, c.kind(), c.src(), c.face(), c.turned(), c.bodies().size());
    }

    static BattleHud.Card choiceCard(Deck deck, Choice c) {
        List<BattleHud.Line> lines = new ArrayList<>();
        String todo = "Left leaves it, right does it";
        switch (c.kind()) {
            case TURN -> {
                lines.add(new BattleHud.Line("Shows", "a " + c.face(), BattleHud.INK));
                lines.add(new BattleHud.Line("Turned", "a " + c.turned(), Deck.GREEN));
                lines.add(new BattleHud.Line("Flips", c.who().flips + " left until a camp", BattleHud.SIG));
                todo = "Left keeps, right turns";
            }
            case TAKE -> {
                lines.add(new BattleHud.Line("Open", "a " + c.face(), BattleHud.INK));
                if (c.foe() != null) lines.add(new BattleHud.Line("Over", c.foe().name, BattleHud.INK));
                todo = "Left rolls, right takes it";
            }
            case STONES -> {
                lines.add(new BattleHud.Line("Stones", c.face() + (c.face() == 1 ? " circles him" : " circle him"), BattleHud.INK));
                todo = "Left keeps, right throws";
            }
            case SIDES -> {
                lines.add(new BattleHud.Line("Left", "front row " + c.face() + ", back row " + c.turned(), BattleHud.INK));
                lines.add(new BattleHud.Line("Right", "front row " + c.turned() + ", back row " + c.face(), BattleHud.INK));
                todo = "Which row reads which side?";
            }
            case FALL -> {
                lines.add(new BattleHud.Line("Shows", "a " + c.face(), BattleHud.INK));
                lines.add(new BattleHud.Line("Falls", "on the enemy you click", Deck.GREEN));
                todo = "Right waits a turn more";
            }
        }
        return new BattleHud.Card(deck.skillPiece(c.who(), c.who().kit.get(0).name), c.src(), c.who().name, lines, todo, "");
    }

    /** The ribbon's question. */
    static String choiceAsk(Choice c) {
        return switch (c.kind()) {
            case TURN -> "Turn the " + c.face() + " to a " + c.turned() + "?";
            case TAKE -> "Take the " + c.face() + " for this roll?";
            case STONES -> "Throw " + (c.face() == 1 ? "the stone?" : "the " + c.face() + " stones?");
            case SIDES -> "Which row reads the " + c.face() + "?";
            case FALL -> "Let it fall now?";
        };
    }

    /** The ribbon's question for a turn of another's die: "Turn Bear's die with your flip?", shorter where it would not fit. */
    static String ask(Unit roller) {
        String who = roller.side == Unit.ENEMIES ? "the " + roller.name : roller.name;
        String q = "Turn " + who + "'s die with your flip?";
        return q.length() <= BattleHud.RIBBON_DIE ? q : "Turn " + who + "'s die?";
    }

    /** An order that was not taken, and why, in the log: on Dec 17 eight clicks for a move did nothing and nothing said why. */
    private static void refused(Battle b, BattleUnit m, String why) {
        RpgPlugin.get().info("fight %s: an order%s was not taken: %s", Long.toHexString(b.startedAt), m == null ? "" : " for " + m.unit.name, why);
    }

    private static void note(Battle b, BattleUnit m, String text) {
        if (text != null && !text.isEmpty()) refused(b, m, text);
        // the rules' own reasons start small ("not enough mana for Fireball"): on the card they start a line
        b.note = text == null || text.isEmpty() ? text : Character.toUpperCase(text.charAt(0)) + text.substring(1);
        showBar(b, m);
        SoundCue.sound(b, b.look.sound("miss", null), 0.8f);
    }
}
