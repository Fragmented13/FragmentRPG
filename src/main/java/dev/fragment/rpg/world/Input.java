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
import dev.fragment.rpg.rules.growth.Grown;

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
        b.small = false;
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
        b.small = false;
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

    /** Somebody acts out of their turn, in the middle of an enemy's: it is said, short, once. */
    static String again(BattleUnit m) {
        return m.player ? "You act again!" : m.shown() + " acts again!";
    }

    /** The card that stands now: of the cell under the pointer, else of the raised one; its damage is the true one against the enemy under the pointer. */
    static BattleHud.Card shown(Battle b, BattleUnit m) {
        return b.deck.card(m.unit, b.overCell >= 0 ? b.overCell : b.slot, b.supplies.potions, b.pointed == null ? null : b.pointed.unit);
    }

    /** The bar and the card for the member that must choose, with the chosen slot raised; and what each enemy means to do. */
    static void showBar(Battle b, BattleUnit m) {
        Unit u = m.unit;
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, b.kit, i, b.deck.cell(u, i, b.supplies.potions), i == b.slot);
        BattleHud.who(cmd, b.kit, Faces.medal(b.look, b.kit, m), u.def.name, m.shown());
        if (Grown.actsNow(u)) b.drawRail(cmd);              // out of its turn: the rail still names the enemy whose hit it was
        BattleHud.card(cmd, b.kit, shown(b, m), b.small && b.overCell < 0);
        Skill s = skillAt(u, b.slot);                       // the marks say whom the raised attack can reach, and the one under the pointer what it would do
        b.raised = s != null && s.kind == Skill.Kind.ATTACK && b.slot != Deck.POWER ? s : null;
        b.raisedBy = b.raised != null ? u : null;
        int[] gains = Marks.gains(b.k, b.party, u, b.slot == Deck.POWER ? null : s);
        for (int i = 0; i < gains.length; i++) BattleHud.partyGain(cmd, b.kit, i, gains[i], s != null && s.kind != Skill.Kind.HEAL, b.party.get(i).shownHp, b.party.get(i).unit.maxHp);
        b.drawFoes(cmd);
        b.drawMarks(cmd, true);
        b.hud.send(cmd);
    }

    /**
     * A look at somebody, where a move's card stands: an enemy's (what it is about to do, how it is played, what it is weak to: a right click on it) or a member's (what comes at
     * them, what is on them: a click on their plate that would aim nothing). The next key, cell or click shows the move's card again. True if there was one.
     */
    static boolean lookAt(Battle b, BattleUnit u) {
        if (u == null || u.unit.hp <= 0) return false;
        BattleHud.Card c;
        if (u.unit.side == Unit.PARTY) c = b.deck.mateCard(u, Marks.incoming(b.k, b.party, b.foes)[b.party.indexOf(u)]);
        else {
            String at = null;
            for (BattleUnit p : b.party) if (u.intentAt != null && p.unit.name.equals(u.intentAt)) at = p.shown();
            c = b.deck.foeCard(u.unit, at);
        }
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, b.kit, c, true);
        b.hud.send(cmd);
        return true;
    }

    static Skill skillAt(Unit u, int slot) {
        return Deck.skillAt(u, slot);
    }

    /** The bar's cell a point of the window is on (Pointer.read), or -1. */
    static int cellAt(Kit kit, float[] point) {
        if (point == null) return -1;
        for (int i = 0; i < BattleHud.KEYS; i++) if (Pointer.over(kit, "RpgK" + i, point)) return i;
        return -1;
    }

    /** Is a point of the screen in a place {left, top, width, height}? */
    static boolean in(int[] r, double px, double py) {
        return r != null && px >= r[0] && px < r[0] + r[2] && py >= r[1] && py < r[1] + r[3];
    }

    /**
     * The unit of a side (Unit.PARTY or ENEMIES) a point is on, by the picture the camera gives
     * (BattleCamera.picture) and each unit's box at its seat (lying, if it is down), as Stage sees them; of boxes that
     * overlap, the one whose middle the point is nearest; null if none. Where the game names no creature (a click
     * beside one) or one of the wrong side, this reads the point itself.
     */
    static BattleUnit unitAt(Battle b, float[] point, int side) {
        double[][] eye = point == null ? null : Sight.eye(b, System.currentTimeMillis());
        if (eye == null) return null;
        double[] p = Pointer.on(point, Places.Side.MIDDLE);             // the world's picture lies round the middle, as what is centred does
        double px = p[0], py = p[1];
        BattleUnit best = null;
        double nearest = Double.POSITIVE_INFINITY;
        for (BattleUnit u : b.all()) {
            double[] r = u.unit.side != side ? null : Sight.box(b, u, eye);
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

    /** The unit whose plate or mark a point is on: a member's plate at the lower left, a boss's at the upper right, or what stands over an enemy; null: none. */
    static BattleUnit plateAt(Battle b, float[] point) {
        if (point == null) return null;
        double[] p = Pointer.on(point, Places.Side.LEFT);
        for (int i = 0; i < b.party.size() && i < BattleHud.PARTY_ROWS; i++) if (in(BattleHud.partyRect(b.kit, i, b.party.size()), p[0], p[1])) return b.party.get(i);
        BattleUnit star = b.star();
        if (star != null && Pointer.over(b.kit, "RpgBoss", point)) return star;
        p = Pointer.on(point, Places.Side.MIDDLE);
        if (b.pointed != null && in(b.lookAt, p[0], p[1])) return b.pointed;
        for (int i = 0; i < b.marked.size() && i < b.markAt.length; i++) if (in(b.markAt[i], p[0], p[1])) return b.marked.get(i);
        return null;
    }

    /** The enemy a point is on: its plate or its mark, else its body; null where a panel of ours lies under the pointer, or nobody. */
    static BattleUnit enemyAt(Battle b, float[] point) {
        BattleUnit plate = plateAt(b, point), on = plate != null ? plate : Pointer.over(b.kit, "RpgBarPanel", point) || Pointer.over(b.kit, "RpgCardAll", point) ? null : unitAt(b, point, Unit.ENEMIES);
        return on == null || on.unit.side != Unit.ENEMIES || on.fallen || on.unit.hp <= 0 ? null : on;
    }

    /** How far outside a unit's box on the screen a click still counts as on it, in units of ours. */
    static final double PICK_SLACK = 8 / Zoom.ALL;

    /** A click while a member waits. left: aim and confirm (or raise the cell clicked); right: repeat. point: on the screen. */
    static void click(Battle b, boolean left, Ref<EntityStore> target, Store<EntityStore> store, float[] point) {
        if (b.state == Battle.State.ROAD) {
            Roadside.click(b, left, point);
            return;
        }
        if (b.state != Battle.State.CHOOSING) {
            if (b.skipScene()) return;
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
        int cell = b.barUp ? cellAt(b.kit, point) : -1;
        if (!left && cell >= 0) {           // a second look: the small print of the cell under the pointer, and away again
            b.small = cell != b.slot || !b.small;
            b.slot = cell;
            b.keyed = true;
            showBar(b, m);
            return;
        }
        if (!left) {                        // a second look at whoever is under the pointer; beside them all, the last order again
            BattleUnit on = plateAt(b, point);
            if (lookAt(b, on != null ? on : enemyAt(b, point))) return;
            Order last = b.lastOrders.get(w);
            problem = last == null ? "Nothing to repeat" : b.order(last);
            if (problem != null) no(b, m, last == null ? problem : refusal(b, w, last.skill, last.target, problem));
            return;
        }
        if (cell >= 0) {
            boolean second = cell == b.slot && b.keyed;
            if (!second) b.small = false;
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
            if (lookAt(b, plate)) return;
            no(b, m, "Pick a move first");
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
                problem = "Pick a move first";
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
                        if (plate != null && plate.unit.side == Unit.PARTY && lookAt(b, plate)) return;      // a look at a friend's plate is no order
                        BattleUnit only = alone(b);         // the last enemy that stands need not be found
                        if (only == null || clicked != null && clicked.unit.side == Unit.PARTY) {
                            no(b, m, "Click an enemy");
                            return;
                        }
                        clicked = only;
                    }
                    aim = clicked.unit;
                } else if (skill.target == Skill.Target.ALLY) {
                    // a click on nothing is nobody: on Dec 23 a second click on the move's own cell spent the Healer's turn on herself
                    BattleUnit pick = clicked != null ? clicked : b.party.stream().filter(p -> p.unit.hp > 0).count() == 1 ? m : null;
                    if (pick == null || pick.unit.side != Unit.PARTY) {
                        if (lookAt(b, plate)) return;
                        no(b, m, "Click a friend");
                        return;
                    }
                    aim = pick.unit;        // one who has fallen too: the rules know which move lifts whom (Undo does, and was never asked: Dec 23)
                } else if (skill.target == Skill.Target.ALL && skill.kind == Skill.Kind.ATTACK && clicked != null
                        && clicked.unit.side == Unit.ENEMIES && clicked.unit.hp > 0) {
                    aim = clicked.unit;     // a move on one rank: the rank of the enemy clicked
                }
                problem = b.order(Order.skill(skill, aim));
                if (problem != null) {
                    no(b, m, refusal(b, w, skill, aim, problem));
                    return;
                }
            }
        }
        if (problem != null) no(b, m, refusal(b, w, null, null, problem));
    }

    /** The one enemy that still stands, or null where there are more. */
    private static BattleUnit alone(Battle b) {
        BattleUnit one = null;
        for (BattleUnit f : b.foes) {
            if (f.fallen || f.unit.hp <= 0) continue;
            if (one != null) return null;
            one = f;
        }
        return one;
    }

    /** The most letters something said in the middle of a fight may have: it is read in passing. */
    static final int CALL = 24;

    /** Why an order was not taken, as short as one would call it across the table. problem: the rules' reason, or the fight's own. s: the move, t: whom it was aimed at (null: neither). */
    static String refusal(Battle b, Unit u, Skill s, Unit t, String problem) {
        if (t != null && t.side == Unit.PARTY && t.hp <= 0) return s instanceof dev.fragment.rpg.rules.growth.Move g && g.undo ? "Too late to undo that" : shownAs(b, t) + " is down";
        if (problem.startsWith("not enough mana") && s != null) return Deck.short_(dev.fragment.rpg.rules.Dice.costOf(b.k, u, s) - u.mana);
        return brief(problem);
    }

    /** A reason of the rules', or one of the fight's own, in {@link #CALL} letters. */
    static String brief(String problem) {
        String p = problem.toLowerCase(java.util.Locale.ROOT);
        for (String[] s : SHORT) if (p.contains(s[0])) return s[1];
        String said = Character.toUpperCase(problem.charAt(0)) + problem.substring(1);
        return said.length() <= CALL ? said : "Not now";
    }

    /** What the rules say, and what he reads. */
    private static final String[][] SHORT = {{"behind the front rank", "Front row only"}, {"not enough mana", "Not enough mana"}, {"signature is not charged", Deck.UNCHARGED}, {"numb: a strike", "Numb: Strike or Guard"},
            {"left until the next camp", "Used up until you camp"}, {"one quick action", "One quick move a turn"}, {"quick", "Not as a quick move"}, {"needs an enemy", "Click an enemy"}, {"needs a party member", "Click a friend"}, {"needs a member", "Click a friend"},
            {"needs somebody", "Click somebody"}, {"does not reach", "Out of reach"}, {"declared as the turn starts", "Only as your turn starts"}, {"steady put back", "Steady put back"}, {"keeps the higher of two", "Steady: best of two dice"},
            {"verses are full", "Verses full: act now"}, {"too late to undo", "Too late to undo that"}, {"must stay in sight", "Somebody must stay"}, {"still waits to fall", "The last one still waits"}, {"wait for your turn", "Wait for your turn"},
            {"no potion", "No potions left"}, {"potion is thrown", "Throw it at a friend"}, {"no undead", "No undead here"}, {"nobody is waiting", "Wait for your turn"}, {"does not know", "Not learnt yet"}, {"takes no target", "It needs no target"}};

    /**
     * A hero rolled, and turning one die over reads better (Flips.worth): the card shows both faces and what each would
     * do, the ribbon asks, and the fight waits for a click (the d20 board, point 2; a basic look until the art pass).
     */
    static void offerFlip(Battle b, BattleUnit m, Roll r, int die) {
        long now = System.currentTimeMillis();
        if (!b.barUp) PanelCue.barUp(b, m, now);           // a Payback's roll, in an enemy's turn
        int[] alt = r.alt(die);
        UICommandBuilder cmd = new UICommandBuilder();
        b.drawMarks(cmd, false);
        BattleHud.card(cmd, b.kit, flipCard(b.k, b.deck, r, die, shownAs(b, r.actor)), false);
        b.hud.send(cmd);
        b.plugin.info("fight %s: %s may flip a %d to a %d", Long.toHexString(b.startedAt), r.actor.name, r.dice[die], alt[die]);
    }

    /** What a member or an enemy is called on the screen. */
    static String shownAs(Battle b, Unit u) {
        BattleUnit x = b.of(u);
        return x == null ? u.name : x.shown();
    }

    /** The two sides of a die: as it lies, and turned over. */
    static String rolled(String who, String lies, String turned) {
        return who + ": " + lies + ". Turned: " + turned + ".";
    }

    /** The card of a flip: what the die says as it lies, what it would say turned over, what each button does, and how many flips are left. */
    static BattleHud.Card flipCard(dev.fragment.rpg.rules.Rules k, Deck deck, Roll r, int die, String who) {
        int[] alt = r.alt(die);
        String say = rolled(who, Flips.tells(k, r, r.readings, r.dice), Flips.tells(k, r, r.read(k, alt), alt));
        return new BattleHud.Card(deck.now("Skill_", r.actor, r.skill), "Turn the die over?", say, BattleHud.NUM, left(r.actor), List.of(), List.of(), null, TURNS);
    }

    /** What the two buttons do to a die. */
    private static final List<String> TURNS = List.of("Keep it", "Turn it");

    /**
     * (C3) Second Sight or Thread Turner asks the holder: "Turn Bear's die with your flip?" With the flip's own pieces: its
     * card (the die as it lies and turned, the holder's flips) and the ribbon's two lines (the card's name, the question).
     * A refusal keeps the die. In an enemy's turn it waits as a Payback's flip does.
     */
    static void offerTurn(Battle b, BattleUnit m, Roll r, int die, boolean foe) {
        long now = System.currentTimeMillis();
        if (!b.barUp) PanelCue.barUp(b, m, now);
        UICommandBuilder cmd = new UICommandBuilder();
        b.drawMarks(cmd, false);
        BattleHud.card(cmd, b.kit, turnCard(b.k, b.deck, r, m.unit, die, foe, shownAs(b, r.actor)), false);
        b.hud.send(cmd);
        b.plugin.info("fight %s: %s may turn %s's %d to a %d", Long.toHexString(b.startedAt), m.unit.name, r.actor.name, r.dice[die], 21 - r.dice[die]);
    }

    /** The card of a turn of another's die: the die as it lies and turned, and the holder's flips. */
    static BattleHud.Card turnCard(dev.fragment.rpg.rules.Rules k, Deck deck, Roll r, Unit holder, int die, boolean foe, String who) {
        int[] alt = r.alt(die);
        String say = rolled(who, Flips.tells(k, r, r.readings, r.dice), Flips.tells(k, r, r.read(k, alt), alt));
        return new BattleHud.Card(deck.now("Skill_", r.actor, r.skill), foe ? "Thread Turner" : "Second Sight", say, BattleHud.NUM, left(holder), List.of(), List.of(), null, TURNS);
    }

    /**
     * (GROWTH) What only the player decides in the middle of a move ({@link Choice}), with the flip's own pieces: a die of a spin, a
     * throw or a wall turned over, a die that lies there taken, loose stones thrown, which row gets which side: left leaves it, right
     * does it. A blow he has wound up falls on the enemy clicked, and waits a turn more on a right click.
     */
    static void offerChoice(Battle b, BattleUnit m, Choice c) {
        long now = System.currentTimeMillis();
        if (!b.barUp) PanelCue.barUp(b, m, now);
        UICommandBuilder cmd = new UICommandBuilder();
        b.drawMarks(cmd, false);
        lights(cmd, b, m, m.unit == c.who() ? cellOf(m.unit, c.src()) : -1);
        BattleHud.card(cmd, b.kit, choiceCard(b.deck, c, shownAs(b, c.who()), c.foe() == null ? null : shownAs(b, c.foe())), false);
        b.hud.send(cmd);
        b.plugin.info("fight %s: %s is asked %s for %s: %d or %d, on %d", Long.toHexString(b.startedAt), c.who().name, c.kind(), c.src(), c.face(), c.turned(), c.bodies().size());
    }

    /** The cell a move of this name is on, as it is called now or as it was learned; -1: on none (a card asks). */
    static int cellOf(Unit u, String src) {
        for (int i = 0; i < BattleHud.KEYS; i++) {
            Skill s = i == Deck.POWER || i == Deck.GUARD || i == Deck.POTION ? null : Deck.skillAt(u, i);
            if (s != null && (s.label().equals(src) || s.name.equals(src))) return i;
        }
        return -1;
    }

    /** A question about a move stands: its cell is the lit one, not what was raised last (his game, Dec 24: Coiled Blow asked, and Shatter was lit). */
    private static void lights(UICommandBuilder cmd, Battle b, BattleUnit m, int slot) {
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, b.kit, i, b.deck.cell(m.unit, i, b.supplies.potions), i == slot);
    }

    /** Its card: what is asked in a sentence or two, and what each click does. who, foe: what the hero and the enemy are called on the screen. */
    static BattleHud.Card choiceCard(Deck deck, Choice c, String who, String foe) {
        String say = switch (c.kind()) {
            case TURN -> who + ": " + c.face() + ". Turned: " + c.turned() + ".";
            case TAKE -> foe == null ? num(c.face()) + " lies on the table. Take it for this roll?" : "The " + foe + " rolls " + c.face() + " next. Take that number?";
            case STONES -> (c.face() == 1 ? "A stone circles" : c.face() + " stones circle") + ". Throw at the " + foe + "?";
            case SIDES -> "The die shows " + c.face() + ", its back " + c.turned() + ". Each enemy row gets one.";
            case FALL -> "The blow shows " + c.face() + ". Now, or let it grow a turn?";
        };
        List<String> answers = switch (c.kind()) {
            case TURN -> TURNS;
            case TAKE -> List.of("Roll a die", "Take it");
            case STONES -> List.of("Keep", "Throw");
            case SIDES -> List.of("Front: " + c.face(), "Front: " + c.turned());
            case FALL -> List.of("Click an enemy", "Wait");
        };
        Skill spell = c.who().kit.get(0);           // the picture of the spell or form that asks, if it is one
        for (Skill s : c.who().kit) if (s.label().equals(c.src())) spell = s;
        return new BattleHud.Card(deck.now("Skill_", c.who(), spell), c.src(), say, BattleHud.NUM, c.kind() == Choice.Kind.TURN ? left(c.who()) : null, List.of(), List.of(), null, answers);
    }

    /** A die's face as a sentence begins: "A 7", "An 18". */
    private static String num(int face) {
        return (face == 8 || face == 11 || face == 18 ? "An " : "A ") + face;
    }

    /** How many flips a member has left. */
    private static BattleHud.Fact left(Unit u) {
        return new BattleHud.Fact("Flip", "" + u.flips, BattleHud.INK);
    }

    /** An order that was not taken, and why, in the log: on Dec 17 eight clicks for a move did nothing and nothing said why. */
    private static void refused(Battle b, BattleUnit m, String why) {
        RpgPlugin.get().info("fight %s: an order%s was not taken: %s", Long.toHexString(b.startedAt), m == null ? "" : " for " + m.unit.name, why);
    }

    /** An order that was not taken: why, called out short in the middle of the picture, where he has just clicked, and never on the card as well (that says what stands in the way of a move before he tries). */
    private static void no(Battle b, BattleUnit m, String why) {
        refused(b, m, why);
        showBar(b, m);
        PanelCue.ribbon(b, null, why, null, System.currentTimeMillis(), 1800);
        b.desk.refused();
    }
}
