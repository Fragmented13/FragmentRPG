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
import java.util.Map;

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

    /** Whose turn it is, in words. An extra turn in the middle of an enemy's says that it is one: "Barnaby's turn" under a goblin's flag was a riddle (his game, Dec 24). */
    static String turnOf(BattleUnit m) {
        if (Grown.actsNow(m.unit)) return m.player ? "You act again!" : m.shown() + " acts again!";
        return m.player ? "Your turn" : m.shown() + "'s turn";
    }

    /** The bar and the card for the member that must choose, with the chosen slot raised; and what each enemy means to do. */
    static void showBar(Battle b, BattleUnit m) {
        Unit u = m.unit;
        UICommandBuilder cmd = new UICommandBuilder();
        for (int i = 0; i < BattleHud.KEYS; i++) BattleHud.cell(cmd, b.kit, i, b.deck.cell(u, i, b.supplies.potions), i == b.slot);
        BattleHud.tab(cmd, b.kit, Faces.round(b.look, b.kit, m), u.def.name, turnOf(m));
        if (Grown.actsNow(u)) b.drawRail(cmd);              // out of its turn: the rail still names the enemy whose hit it was
        BattleHud.Card c = b.deck.card(u, m.shown(), b.slot, b.supplies.potions, b.fight.foes);
        if (b.slot >= 0 && !c.more().isEmpty() && !b.small) c = c.with(c.todo(), "Right-click: more");
        if (b.note != null) c = c.refused(b.note);          // why the last click did nothing
        BattleHud.card(cmd, b.kit, c, b.small);
        Skill s = skillAt(u, b.slot);                       // the plates and the marks say what the raised attack is good against
        b.raised = s != null && s.kind == Skill.Kind.ATTACK && b.slot != Deck.POWER ? s : null;
        b.raisedBy = b.raised != null ? u : null;
        int[] gains = Marks.gains(b.k, b.party, u, b.slot == Deck.POWER ? null : s);
        for (int i = 0; i < gains.length; i++) BattleHud.partyGain(cmd, b.kit, i, gains[i], s != null && s.kind != Skill.Kind.HEAL, b.party.get(i).shownHp, b.party.get(i).unit.maxHp);
        b.drawFoes(cmd);
        b.drawMarks(cmd, true);
        b.hud.send(cmd);
        b.note = null;
    }

    /**
     * A click on an enemy's plate that would aim nothing (no move chosen yet, or a move for the party raised) shows that enemy's
     * card where a move's card shows (Deck.foeCard: what it is about to do, what it is weak to); the next key or cell shows the
     * move's card again. True if it did.
     */
    static boolean foeCard(Battle b, BattleUnit plate) {
        if (plate != null && plate.unit.side == Unit.PARTY && plate.unit.hp > 0) {      // a member's: what comes at it and what is on it
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.card(cmd, b.kit, b.deck.mateCard(plate, Marks.incoming(b.k, b.party, b.foes)[b.party.indexOf(plate)]), true);
            b.hud.send(cmd);
            return true;
        }
        if (plate == null || plate.unit.side != Unit.ENEMIES || plate.unit.hp <= 0) return false;
        String at = null;
        for (BattleUnit p : b.party) if (plate.intentAt != null && p.unit.name.equals(plate.intentAt)) at = p.shown();
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.card(cmd, b.kit, b.deck.foeCard(plate.unit, at), true);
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
    static int cellAt(Kit kit, float[] point) {
        if (point == null) return -1;
        double px = (point[0] + 1) / 2 * Sight.W, py = (point[1] + 1) / 2 * Sight.H;
        for (int i = 0; i < BattleHud.KEYS; i++) if (in(kit.places.screen("RpgK" + i), px, py)) return i;
        return -1;
    }

    /** Is a point of the screen in a place {left, top, width, height}? */
    static boolean in(int[] r, double px, double py) {
        return r != null && px >= r[0] && px < r[0] + r[2] && py >= r[1] && py < r[1] + r[3];
    }

    /**
     * The unit of a side (Unit.PARTY or ENEMIES) a click's point is on, by the picture the camera gives
     * (BattleCamera.picture) and each unit's box at its seat (lying, if it is down), as Stage sees them; of boxes that
     * overlap, the one whose middle the point is nearest; null if none. Where the game names no creature (a click
     * beside one) or one of the wrong side, this reads the point itself.
     */
    static BattleUnit unitAt(Battle b, float[] point, int side) {
        double[][] eye = point == null ? null : Sight.eye(b, System.currentTimeMillis());
        if (eye == null) return null;
        double px = (point[0] + 1) / 2 * Sight.W, py = (point[1] + 1) / 2 * Sight.H;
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

    /**
     * The unit whose plate a click's point is on: an enemy's docked plate down the right edge, or a party member's row
     * at the bottom left (as BattleHud lays them), or null. A plate is a large mark that stands still, and it is clicked
     * wherever its unit stands (0.1.39 to 0.1.42: clicks on two wolves went missing, never reaching the server, while
     * a notification of Windows stood on the screen; with it gone every click arrived, 0.1.44's log).
     */
    static BattleUnit plateAt(Battle b, float[] point) {
        if (point == null) return null;
        double px = (point[0] + 1) / 2 * Sight.W, py = (point[1] + 1) / 2 * Sight.H;
        int[][] rects = BattleHud.foeRects(b.kit, b.plates());
        for (int i = 0; i < rects.length; i++) if (in(rects[i], px, py)) return b.foes.get(i);
        for (int i = 0; i < b.party.size() && i < BattleHud.PARTY_ROWS; i++) {
            if (in(BattleHud.partyRect(b.kit, i, b.party.size()), px, py)) return b.party.get(i);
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
        if (!left) {
            Order last = b.lastOrders.get(w);
            problem = last == null ? "Nothing to repeat yet." : b.order(last);
            if (problem != null && last != null) problem = brief(b, w, last.skill, last.target, problem);
            if (problem != null) note(b, m, problem);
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
            if (foeCard(b, plate)) return;
            note(b, m, "Pick a move first.");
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
                problem = "Pick a move first.";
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
                        if (plate != null && plate.unit.side == Unit.PARTY && foeCard(b, plate)) return;      // a look at a friend's plate is no order
                        BattleUnit only = alone(b);         // the last enemy that stands need not be found
                        if (only == null || clicked != null && clicked.unit.side == Unit.PARTY) {
                            no(b, m, "Click an enemy.");
                            return;
                        }
                        clicked = only;
                    }
                    aim = clicked.unit;
                } else if (skill.target == Skill.Target.ALLY) {
                    // a click on nothing is nobody: on Dec 23 a second click on the move's own cell spent the Healer's turn on herself
                    BattleUnit pick = clicked != null ? clicked : b.party.stream().filter(p -> p.unit.hp > 0).count() == 1 ? m : null;
                    if (pick == null || pick.unit.side != Unit.PARTY) {
                        if (foeCard(b, plate)) return;
                        no(b, m, "Click a friend.");
                        return;
                    }
                    aim = pick.unit;        // one who has fallen too: the rules know which move lifts whom (Undo does, and was never asked: Dec 23)
                } else if (skill.target == Skill.Target.ALL && skill.kind == Skill.Kind.ATTACK && clicked != null
                        && clicked.unit.side == Unit.ENEMIES && clicked.unit.hp > 0) {
                    aim = clicked.unit;     // a move on one rank: the rank of the enemy clicked
                }
                problem = b.order(Order.skill(skill, aim));
                if (problem != null) {
                    String call = brief(b, w, skill, aim, problem);
                    if (!call.equals(problem)) refused(b, m, problem);           // (the log keeps the rules' own reason)
                    no(b, m, call);
                    return;
                }
            }
        }
        if (problem != null) note(b, m, brief(problem, 0));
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

    /** The most letters a call in a fight has: why a move was not taken, what to click now (Angel, Dec 25: "theres to much words"). */
    static final int CALL = 24;

    /** Why a move was not taken, in a few words over the fight and on its card. */
    private static String brief(Battle b, Unit u, Skill s, Unit t, String problem) {
        if (t != null && t.side == Unit.PARTY && t.hp <= 0 && !problem.contains("too late")) return shownAs(b, t) + " is down.";
        return brief(problem, s == null || u == null ? 0 : (int) Math.ceil(dev.fragment.rpg.rules.Dice.costOf(b.k, u, s) - u.mana));
    }

    /** What the rules' own reasons are called on the screen, by a piece of each: theirs are sentences for the log (Fight.problem, Rounds.problem). */
    private static final Map<String, String> BRIEF = new java.util.LinkedHashMap<>();

    static {
        BRIEF.put("behind the front rank", "Front row only.");
        BRIEF.put("does not reach", "Out of reach.");
        BRIEF.put("Signature is not charged", "Not charged yet.");
        BRIEF.put("is numb", "Numb: Strike or Guard.");
        BRIEF.put("no use of", "Used up until camp.");
        BRIEF.put("no undead", "No undead here.");
        BRIEF.put("is a quick action", "One free move a turn.");
        BRIEF.put("no quick action is left", "One free move a turn.");
        BRIEF.put("still waits to fall", "It is still wound up.");
        BRIEF.put("somebody must stay in sight", "One row must stay.");
        BRIEF.put("too late to undo", "Too late to undo.");
        BRIEF.put("needs an enemy", "Click an enemy.");
        BRIEF.put("needs a party member", "Click a friend.");
        BRIEF.put("needs a member", "Click a friend.");
        BRIEF.put("needs somebody", "Click who gets it.");
        BRIEF.put("thrown at another", "Click a friend.");
        BRIEF.put("takes no target", "Click anywhere.");
        BRIEF.put("no potion to throw", "No potions left.");
        BRIEF.put("does not know", "Not learned yet.");
        BRIEF.put("nobody is waiting", "Wait for your turn.");
    }

    /** The same by the rules' words alone. mana: how much of it is missing. A reason that is short already stays as it is; any other is "Not now." */
    static String brief(String problem, int mana) {
        if (problem.startsWith("not enough mana")) return "Needs " + Math.max(1, mana) + " more mana.";
        for (Map.Entry<String, String> e : BRIEF.entrySet()) if (problem.contains(e.getKey())) return e.getValue();
        return problem.length() <= CALL && Character.isUpperCase(problem.charAt(0)) ? problem : "Not now.";
    }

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
        BattleHud.card(cmd, b.kit, flipCard(b.k, b.deck, r, die), false);
        b.hud.send(cmd);
        PanelCue.ribbon(b, null, turns(r.dice[die], alt[die]), null, now, 120_000);
        b.plugin.info("fight %s: %s may flip a %d to a %d", Long.toHexString(b.startedAt), r.actor.name, r.dice[die], alt[die]);
    }

    /** What a member or an enemy is called on the screen. */
    static String shownAs(Battle b, Unit u) {
        BattleUnit x = b.of(u);
        return x == null ? u.name : x.shown();
    }

    /** The two sides of a die: as it lies, and turned over. */
    static String rolled(String lies, String turned) {
        return "Now " + lies + ". Turned over " + turned + ".";
    }

    /** What the ribbon asks about a die: "Turn the 3 into an 18?" */
    static String turns(int face, int into) {
        return "Turn the " + face + " into " + num(into) + "?";
    }

    /** The card of a flip: what the die says as it lies, what it would say turned over, and how many flips are left. */
    static BattleHud.Card flipCard(dev.fragment.rpg.rules.Rules k, Deck deck, Roll r, int die) {
        int[] alt = r.alt(die);
        String say = rolled(Flips.tells(k, r, r.readings, r.dice), Flips.tells(k, r, r.read(k, alt), alt));
        return new BattleHud.Card(deck.now("Skill_", r.actor, r.skill), "Turn the die over?", say, BattleHud.BLOW, List.of(left(r.actor)), null, null, List.of(), "Left keeps, right turns", false, "");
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
        b.drawMarks(cmd, false);
        BattleHud.card(cmd, b.kit, turnCard(b.k, b.deck, r, m.unit, die, foe), false);
        b.hud.send(cmd);
        PanelCue.ribbon(b, null, foe ? "Thread Turner" : "Second Sight", ask(r.actor, shownAs(b, r.actor)), now, 120_000);
        b.plugin.info("fight %s: %s may turn %s's %d to a %d", Long.toHexString(b.startedAt), m.unit.name, r.actor.name, r.dice[die], 21 - r.dice[die]);
    }

    /** The card of a turn of another's die: the die as it lies and turned, and the holder's flips. */
    static BattleHud.Card turnCard(dev.fragment.rpg.rules.Rules k, Deck deck, Roll r, Unit holder, int die, boolean foe) {
        int[] alt = r.alt(die);
        String say = rolled(Flips.tells(k, r, r.readings, r.dice), Flips.tells(k, r, r.read(k, alt), alt));
        return new BattleHud.Card(deck.now("Skill_", r.actor, r.skill), foe ? "Thread Turner" : "Second Sight", say, BattleHud.BLOW, List.of(left(holder)), null, null, List.of(),
                "Left keeps, right turns", false, "");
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
        BattleHud.card(cmd, b.kit, choiceCard(b.deck, c, c.foe() == null ? null : shownAs(b, c.foe())), false);
        b.hud.send(cmd);
        PanelCue.ribbon(b, null, c.src(), choiceAsk(c), now, 120_000);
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
    static BattleHud.Card choiceCard(Deck deck, Choice c, String foe) {
        String die = num(c.face()), other = num(c.turned());
        String say = switch (c.kind()) {
            case TURN -> "Now " + c.face() + ". Turned over " + c.turned() + ".";
            case TAKE -> foe == null ? "Take the " + c.face() + " on the table, or roll?" : "The " + foe + " rolls " + die + " next. Take it?";
            case STONES -> (c.face() == 1 ? "Throw your stone at the " : "Throw your " + c.face() + " stones at the ") + foe + "?";
            case SIDES -> "One row gets " + die + ", the other " + other + ".";
            case FALL -> "It shows " + die + ". Hit now, or wait: it grows.";
        };
        String todo = switch (c.kind()) {
            case TURN -> "Left keeps, right turns";
            case TAKE -> "Left rolls, right takes";
            case STONES -> "Left keeps, right throws";
            case SIDES -> "Front row: left " + c.face() + ", right " + c.turned();
            case FALL -> "Click an enemy, right waits";
        };
        Skill spell = c.who().kit.get(0);           // the picture of the spell or form that asks, if it is one
        for (Skill s : c.who().kit) if (s.label().equals(c.src())) spell = s;
        return new BattleHud.Card(deck.now("Skill_", c.who(), spell), c.src(), say, BattleHud.BLOW, c.kind() == Choice.Kind.TURN ? List.of(left(c.who())) : List.of(), null, null, List.of(), todo, false, "");
    }

    /** A die's face in a sentence: "a 7", "an 18". */
    private static String num(int face) {
        return (face == 8 || face == 11 || face == 18 ? "an " : "a ") + face;
    }

    /** The ribbon's question. */
    static String choiceAsk(Choice c) {
        return switch (c.kind()) {
            case TURN -> turns(c.face(), c.turned());
            case TAKE -> "Take the " + c.face() + "?";
            case STONES -> c.face() == 1 ? "Throw the stone?" : "Throw the " + c.face() + " stones?";
            case SIDES -> "Which row gets the " + c.face() + "?";
            case FALL -> "Let it fall now?";
        };
    }

    /** How many flips a member has left, as a fact of the card. */
    private static BattleHud.Fact left(Unit u) {
        return new BattleHud.Fact("Charge", u.flips + (u.flips == 1 ? " flip left" : " flips left"), BattleHud.SIG);
    }

    /** The ribbon's question for a turn of another's die: "Flip Barnaby's die?" */
    static String ask(Unit roller, String who) {
        return roller.side == Unit.ENEMIES ? "Flip the enemy's die?" : "Flip " + who + "'s die?";
    }

    /** An order that was not taken, and why, in the log: on Dec 17 eight clicks for a move did nothing and nothing said why. */
    private static void refused(Battle b, BattleUnit m, String why) {
        RpgPlugin.get().info("fight %s: an order%s was not taken: %s", Long.toHexString(b.startedAt), m == null ? "" : " for " + m.unit.name, why);
    }

    /** An order that was not taken, said where he looks: over the fight, and on the card. */
    private static void no(Battle b, BattleUnit m, String call) {
        note(b, m, call);
        PanelCue.ribbon(b, null, call, null, System.currentTimeMillis(), 1800);
    }

    private static void note(Battle b, BattleUnit m, String text) {
        if (text != null && !text.isEmpty()) refused(b, m, text);
        b.note = text;
        showBar(b, m);
        b.desk.refused();
    }
}
