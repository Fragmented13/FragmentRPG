package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Actions;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * What the skill bar and its card say for a unit, read from the rules and the look alone (no fight, no world), so a
 * test can read every class's at every level. Every number is the rules' own, worked out for this unit as Fight.act
 * and Stats.baseDamage work it out.
 */
final class Deck {
    /** The bar's last three cells: 7 Guard, 8 the Signature, 9 a potion. Cells 1 to 6 are skills. */
    static final int GUARD = 6, SIGNATURE = 7, POTION = 8;
    static final String GREEN = "#9fe39a";
    private static final Map<String, String> ELEMENT = Map.of("fire", "#ff9646", "ice", "#7fd0ff", "earth", "#d8a868",
            "wind", "#a6e3c8", "light", "#ffe9a6", "arcane", "#c9a6ff", "plain", BattleHud.INK);

    final Rules k;
    final Actions actions;
    final Look look;
    final Kit kit;

    Deck(Rules k, Actions actions, Look look, Kit kit) {
        this.k = k;
        this.actions = actions;
        this.look = look;
        this.kit = kit;
    }

    /** A move's picture in the kit; a move with no picture yet shows the Strike's, so nothing is ever blank. */
    String skillPiece(String move) {
        String key = look.moveKey(move);
        return key != null && kit.has("Skill_" + key) ? "Skill_" + key : "Skill_Strike";
    }

    /** The name a unit's move is shown by (look.json names); the rules keep their own. */
    String shown(Unit u, Skill s) {
        return look.shown(u.name, s.name);
    }

    static Skill skillAt(Unit u, int slot) {
        if (slot == SIGNATURE) return u.sig;
        if (slot < 0 || slot >= GUARD) return null;
        return slot < u.kit.size() ? u.kit.get(slot) : null;
    }

    /** What a cell of the bar shows for this member: a skill it knows, one it will learn (locked), Guard, its Signature, a potion. */
    BattleHud.Cell cell(Unit u, int i, int potions) {
        if (i == GUARD) return new BattleHud.Cell("Skill_Guard", true, "+" + Math.round(k.GUARD_FLOW * u.flow), BattleHud.BLUE, "Guard", false, -1);
        if (i == POTION) return new BattleHud.Cell("Skill_Potion", potions > 0, "x" + potions, BattleHud.INK, "Potion", potions <= 0, -1);
        if (i == SIGNATURE) {
            if (u.sig == null) return new BattleHud.Cell("Skill_Lock", false, null, null, "", false, -1);
            boolean ready = u.sigc >= 100;
            return new BattleHud.Cell(skillPiece(shown(u, u.sig)), ready, Math.max(0, u.sigc) + "%", BattleHud.SIG, shown(u, u.sig), !ready,
                    ready ? -1 : Math.max(0, u.sigc));
        }
        Skill s = skillAt(u, i);
        if (s != null) {
            boolean can = s.cost <= u.mana;
            return new BattleHud.Cell(skillPiece(shown(u, s)), can, s.cost == 0 ? "FREE" : Integer.toString(s.cost), s.cost == 0 ? BattleHud.INK : BattleHud.BLUE,
                    shown(u, s), !can, -1);
        }
        // past the skills it has: the ones it will learn, in the order it learns them, each locked under its level
        // (never def.kit by the cell's number: a skill learned later can take an earlier one's place)
        int ahead = i - u.kit.size();
        for (UnitDef.Learn l : u.def.kit) {
            if (l.level > u.level && ahead-- == 0) return new BattleHud.Cell("Skill_Lock", false, null, null, "Lv " + l.level, false, -1);
        }
        return new BattleHud.Cell("Skill_Lock", false, null, null, "", false, -1);
    }

    private static String pct(double share) {
        return Math.round(share * 100) + "%";
    }

    private static String cap(String s) {
        return s == null || s.isEmpty() ? "" : Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    private static String times(double m) {
        double r = Math.round(m * 100) / 100.0;                 // 0.6 x 1.0 is 0.6, not 0.6000000000000001
        return (r == Math.rint(r) ? Long.toString(Math.round(r)) : Double.toString(r)) + " x ";
    }

    /** The card for a slot: what it is, what it does as lines of label and value, and what to do now. */
    BattleHud.Card card(Unit u, boolean player, int slot, int potions) {
        String note = "Right-click repeats";
        List<BattleHud.Line> lines = new ArrayList<>();
        if (slot == GUARD) {
            lines.add(new BattleHud.Line("Takes", pct(1 - k.GUARD_CUT) + " less damage", null));
            lines.add(new BattleHud.Line("Mana", "+" + Math.round(k.GUARD_FLOW * u.flow), BattleHud.BLUE));
            lines.add(new BattleHud.Line("Lasts", "Until your next turn", null));
            return new BattleHud.Card("Skill_Guard", "Guard", "Action", lines, "Click anywhere to guard", note);
        }
        if (slot == POTION) {
            lines.add(new BattleHud.Line("Heals", pct(k.POTION) + " of your health", GREEN));
            lines.add(new BattleHud.Line("Left", Integer.toString(potions), null));
            lines.add(new BattleHud.Line("Then", "You still act", null));
            return new BattleHud.Card("Skill_Potion", "Potion", "Item", lines, potions > 0 ? "Click anywhere to drink" : "No potions left", note);
        }
        Skill s = skillAt(u, slot);
        if (s == null) {
            lines.add(new BattleHud.Line("1 to 6", "Skills", null));
            lines.add(new BattleHud.Line("7", "Guard", null));
            lines.add(new BattleHud.Line("8", "Signature", null));
            lines.add(new BattleHud.Line("9", "Potion", null));
            return new BattleHud.Card("Skill_Lock", player ? "Your turn" : u.name, "Choose with the keys", lines, "Pick a key", note);
        }
        String element = actions.plan(k, u, s, false, 1).element;
        String hex = ELEMENT.getOrDefault(element, BattleHud.INK);
        boolean bolt = s.strike && k.STRIKE_MAGIC * u.magic > u.power;              // a caster's Strike is a bolt
        switch (s.kind) {
            case ATTACK -> lines.add(new BattleHud.Line("Damage", bolt ? times(k.STRIKE_MAGIC * s.mult) + "Magic"
                    : times(s.mult) + (s.magic ? "Magic" : "Power"), hex));
            case HEAL -> lines.add(new BattleHud.Line("Heals", times(s.mult) + "Magic", GREEN));
            case SHIELD -> lines.add(new BattleHud.Line("Shield", times(s.mult) + "Magic, " + s.turns + " turns", hex));
            case BULWARK -> lines.add(new BattleHud.Line("Shield", pct(s.mult) + " of your health, " + s.turns + " turns", hex));
            case TAUNT -> lines.add(new BattleHud.Line("Taunt", "Draws single attacks, " + s.turns + " turns", hex));
            case COVER, BASTION -> lines.add(new BattleHud.Line("Cover", "The party takes " + pct(s.mult) + " less, " + s.turns + " turns", hex));
            case RALLY -> lines.add(new BattleHud.Line("Rally", "The party hits " + pct(k.RALLY - 1) + " harder, " + s.turns + " turns", hex));
            case REVIVE -> lines.add(new BattleHud.Line("Revive", "The fallen stand at " + pct(k.REVIVE_HP) + " health", GREEN));
        }
        if (slot == SIGNATURE) lines.add(new BattleHud.Line("Charge", Math.max(0, u.sigc) + "%", BattleHud.SIG));
        else if (s.strike) lines.add(new BattleHud.Line("Mana", "+" + Math.round(k.STRIKE_FLOW * u.flow), BattleHud.BLUE));
        else lines.add(new BattleHud.Line("Cost", s.cost == 0 ? "Free" : s.cost + " mana", BattleHud.BLUE));
        lines.add(new BattleHud.Line("Target", switch (s.target) {
            case ONE -> "One enemy";
            case ALL -> "Every enemy";
            case ALLY -> "One ally";
            case ALLIES -> "The party";
            case SELF -> "Yourself";
        }, null));
        if (s.kw != null) lines.add(new BattleHud.Line(cap(s.kw.word), pct(s.chance) + " chance, " + s.turns + " turns", hex));
        else if (s.payoff != null) lines.add(new BattleHud.Line("Bonus", "More against " + cap(s.payoff.word), null));
        String how = switch (s.target) {
            case ONE -> "Click an enemy";
            case ALLY -> "Click a party member";
            default -> "Click anywhere to use it";
        };
        if (slot == SIGNATURE && u.sigc < 100) how = "Not charged yet (" + Math.max(0, u.sigc) + "%)";
        else if (s.cost > u.mana) how = "Not enough mana";
        String kind = (slot == SIGNATURE ? "Signature" : "Skill") + (element == null || element.equals("plain") ? "" : "  \u00b7  " + cap(element));
        return new BattleHud.Card(skillPiece(shown(u, s)), shown(u, s), kind, lines, how, note);
    }
}
