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
 * test can read every class's at every level. Every number is the rules' own (the d20 rules since 0.1.32).
 */
final class Deck {
    /**
     * The bar: cells 1 to 5 are skills, 6 the class power (the d20 tab's row: it takes a skill's place), 7 Guard, 8 the
     * Signature, 9 a potion.
     */
    static final int SKILLS = 5, POWER = 5, GUARD = 6, SIGNATURE = 7, POTION = 8;
    /** A class power's picture until the art pass paints its own (Art after the game, Dec 12): a piece the kit has. */
    private static final Map<UnitDef.Power, String> POWER_PIECE = Map.of(UnitDef.Power.DRAW_DEEP, "Face_Mage", UnitDef.Power.GRIT, "Skill_Grit",
            UnitDef.Power.ONRUSH, "Skill_HeavySwing", UnitDef.Power.DAYBREAK, "Skill_Daybreak", UnitDef.Power.STEADY, "Skill_Steady",
            UnitDef.Power.ENCORE, "Skill_Encore");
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

    /** A unit's move's picture: its kind's own where look.json kit.unitMoves names one (a Warrior's Strike is a blade). */
    String skillPiece(Unit u, String move) {
        String key = look.moveKey(u == null ? null : u.def.name, move);
        return key != null && kit.has("Skill_" + key) ? "Skill_" + key : "Skill_Strike";
    }

    /** The name a unit's move is shown by (look.json names); the rules keep their own. */
    String shown(Unit u, Skill s) {
        return look.shown(u.name, s.name);
    }

    static Skill skillAt(Unit u, int slot) {
        if (slot == SIGNATURE) return u.sig;
        if (slot < 0 || slot >= SKILLS) return null;
        return slot < u.kit.size() ? u.kit.get(slot) : null;
    }

    /** A class power's picture in the kit. */
    String powerPiece(UnitDef.Power p) {
        String piece = p == null ? null : POWER_PIECE.get(p);
        return piece != null && kit.has(piece) ? piece : "Skill_Strike";
    }

    /** "2/2": a power's uses left of its uses until the next camp. */
    static String uses(Unit u) {
        return u.uses + "/" + u.usesMax;
    }

    /** What a cell of the bar shows for this member: a skill it knows, one it will learn (locked), Guard, its Signature, a potion. */
    BattleHud.Cell cell(Unit u, int i, int potions) {
        if (i == POWER) {
            if (u.classPower == null) return new BattleHud.Cell("Skill_Lock", false, null, null, "", false, -1);
            boolean can = u.uses > 0;
            return new BattleHud.Cell(powerPiece(u.classPower), can, uses(u), BattleHud.SIG, u.classPower.label, !can, -1);
        }
        if (i == GUARD) return new BattleHud.Cell("Skill_Guard", true, "+" + Math.round(k.GUARD_FLOW * u.flow), BattleHud.BLUE, "Guard", false, -1);
        if (i == POTION) return new BattleHud.Cell("Skill_Potion", potions > 0, "x" + potions, BattleHud.INK, "Potion", potions <= 0, -1);
        if (i == SIGNATURE) {
            if (u.sig == null) return new BattleHud.Cell("Skill_Lock", false, null, null, "", false, -1);
            boolean ready = u.sigc >= 100;
            return new BattleHud.Cell(skillPiece(u, shown(u, u.sig)), ready, Math.max(0, u.sigc) + "%", BattleHud.SIG, shown(u, u.sig), !ready,
                    ready ? -1 : Math.max(0, u.sigc));
        }
        Skill s = skillAt(u, i);
        if (s != null) {
            int cost = cost(u, s);
            boolean can = cost <= u.mana;
            return new BattleHud.Cell(skillPiece(u, shown(u, s)), can, cost == 0 ? "FREE" : Integer.toString(cost), cost == 0 ? BattleHud.INK : BattleHud.BLUE,
                    shown(u, s), !can, -1);
        }
        // past the skills it has: the ones it will learn, in the order it learns them, each locked under its level
        // (never def.kit by the cell's number: a skill learned later can take an earlier one's place)
        if (i >= SKILLS) return new BattleHud.Cell("Skill_Lock", false, null, null, "", false, -1);
        int ahead = i - u.kit.size();
        for (UnitDef.Learn l : u.def.kit) {
            if (l.level > u.level && ahead-- == 0) return new BattleHud.Cell("Skill_Lock", false, null, null, "Lv " + l.level, false, -1);
        }
        return new BattleHud.Cell("Skill_Lock", false, null, null, "", false, -1);
    }

    /** (R6) What a skill costs this member now: nothing while the Skald's Tempo frees it (Dice.tempoFrees), else its cost. */
    int cost(Unit u, Skill s) {
        return dev.fragment.rpg.rules.Dice.tempoFrees(k, u, s) ? 0 : s.cost;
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
    /** What a member carries for the d20 rules, for its card's note: "Flips 2 \u00b7 Sidesteps 1"; null for nothing. */
    static String carries(Unit u) {
        List<String> parts = new ArrayList<>();
        if (u.flipsMax > 0) parts.add("Flips " + u.flips);
        if (u.sidesMax > 0) parts.add("Sidesteps " + u.sides);
        return parts.isEmpty() ? null : String.join(" \u00b7 ", parts);
    }

    /** (R6) The most Verses the Skald's pool holds (Rules.VERSE_MAX, as the rules read it for her). */
    int verseMax(Unit u) {
        return (int) dev.fragment.rpg.rules.Param.param(k, u, "VERSE_MAX");
    }

    /**
     * The card with the elements (Rules.ELEMENTS): an attack's card says which enemies alive in this fight are weak to its
     * element ("Weak") and which resist it ("Resists"), each line only when there is one. The shipped card holds
     * BattleHud.CARD_LINES lines: these take the place of the Target line first; with both and still no room, one line
     * counts them ("Foes": "2 weak, 1 resists"). Names that do not fit a line's value become a count ("3 enemies").
     */
    BattleHud.Card card(Unit u, boolean player, int slot, int potions, List<Unit> foes) {
        BattleHud.Card c = card(u, player, slot, potions);
        Skill s = skillAt(u, slot);
        if (k.ELEMENTS == 0 || s == null || s.kind != Skill.Kind.ATTACK || foes == null || slot == POWER) return c;
        List<String> weak = new ArrayList<>(), resist = new ArrayList<>();
        for (Unit f : foes) {
            if (f.hp <= 0) continue;
            int w = dev.fragment.rpg.rules.Dice.weakTo(k, u, f, s);
            if (w > 0) weak.add(f.name);
            else if (w < 0) resist.add(f.name);
        }
        if (weak.isEmpty() && resist.isEmpty()) return c;
        List<BattleHud.Line> lines = new ArrayList<>(c.lines());
        List<BattleHud.Line> more = new ArrayList<>();
        if (!weak.isEmpty()) more.add(new BattleHud.Line("Weak", names(weak), GREEN));
        if (!resist.isEmpty()) more.add(new BattleHud.Line("Resists", names(resist), null));
        if (lines.size() + more.size() > BattleHud.CARD_LINES) lines.removeIf(l -> l.name().equals("Target"));
        if (lines.size() + more.size() > BattleHud.CARD_LINES) {
            more.clear();
            more.add(new BattleHud.Line("Foes", weak.size() + " weak, " + resist.size() + " resists", null));
        }
        lines.addAll(more);
        return new BattleHud.Card(c.piece(), c.title(), c.kind(), lines, c.todo(), c.note());
    }

    /** The widest a card line's value may be (the card's value label, 300 px of the game's 15 pt font; UiMarkupTest). */
    static final int VALUE_MAX = 34;

    /** Enemies' names for a card line, the same name once ("Zombie, Wolf"); a count where they do not fit. */
    static String names(List<String> all) {
        List<String> once = new ArrayList<>();
        for (String n : all) if (!once.contains(n)) once.add(n);
        String joined = String.join(", ", once);
        return joined.length() <= VALUE_MAX ? joined : all.size() + (all.size() == 1 ? " enemy" : " enemies");
    }

    BattleHud.Card card(Unit u, boolean player, int slot, int potions) {
        String carried = carries(u);
        String note = carried != null ? carried : "Right-click repeats";
        List<BattleHud.Line> lines = new ArrayList<>();
        if (slot == POWER && u.classPower != null) {
            UnitDef.Power pw = u.classPower;
            String todo = u.uses > 0 ? "Click anywhere to use it" : "No use left until a camp";
            switch (pw) {
                case GRIT -> {
                    lines.add(new BattleHud.Line("Heals", pct(k.GRIT) + " of your health", GREEN));
                    lines.add(new BattleHud.Line("Then", "You still act", null));
                }
                case DRAW_DEEP -> {
                    lines.add(new BattleHud.Line("Mana", pct(k.DRAW) + " of yours back", BattleHud.BLUE));
                    lines.add(new BattleHud.Line("Then", "You still act", null));
                }
                case ONRUSH -> {
                    lines.add(new BattleHud.Line("Actions", "Two this turn", null));
                    lines.add(new BattleHud.Line("When", "As your turn starts", null));
                    if (u.uses > 0) todo = "Click at your turn's start";
                }
                case DAYBREAK -> {
                    lines.add(new BattleHud.Line("Undead", "Each your roll hits cowers " + k.DAYBREAK + " turns", "#ffe9a6"));
                    lines.add(new BattleHud.Line("Roll", "Against each one's Ward", null));
                }
                case STEADY -> {                // (R3) quick: taken with this turn's shot
                    lines.add(new BattleHud.Line("Shot", "Keeps the higher of two dice", null));
                    lines.add(new BattleHud.Line("Then", "Shoot: it rides on that shot", null));
                    if (u.uses > 0) todo = "Click, then shoot";
                }
                case ENCORE -> {                // (R6) quick: the Skald's pool fills
                    lines.add(new BattleHud.Line("Verses", "Your pool fills to " + verseMax(u), BattleHud.SIG));
                    lines.add(new BattleHud.Line("Then", "You still act", null));
                }
            }
            lines.add(new BattleHud.Line("Uses", uses(u) + " until the next camp", BattleHud.SIG));
            return new BattleHud.Card(powerPiece(pw), pw.label, "Class power", lines, todo, note);
        }
        if (slot == GUARD) {
            lines.add(new BattleHud.Line("Takes", pct(1 - k.GUARD_CUT) + " less damage", null));
            lines.add(new BattleHud.Line("Mana", "+" + Math.round(k.GUARD_FLOW * u.flow), BattleHud.BLUE));
            lines.add(new BattleHud.Line("Lasts", "Until your next turn", null));
            if (k.omens()) lines.add(new BattleHud.Line("Omen", "Only grazes you while you guard", null));    // (B4) the fourth line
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
            lines.add(new BattleHud.Line("1 to 5", "Skills", null));
            lines.add(new BattleHud.Line("6", "Class power", null));
            lines.add(new BattleHud.Line("7, 8, 9", "Guard, Signature, Potion", null));
            lines.add(new BattleHud.Line("Or", "Click a cell", null));
            return new BattleHud.Card("Skill_Lock", player ? "Your turn" : u.name, "Choose with the keys", lines, "Pick a key", note);
        }
        String element = actions.plan(k, u, s, false, 1).element;
        String hex = ELEMENT.getOrDefault(element, BattleHud.INK);
        boolean bolt = s.strike && dev.fragment.rpg.rules.Dice.bolt(k, u);         // a caster's Strike is a bolt (R6: and the Skald's)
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
            case MARK -> lines.add(new BattleHud.Line("Quarry", "Party crits " + Math.round(k.QUARRY_FACES) + " faces lower, " + s.turns
                    + " turns", hex));          // (R3) what the mark gives and for how long
            // (R6) the Skald's songs: the Verses War Chant adds; what Tempo frees; Anthem's higher of two and the pool full
            case VERSE -> lines.add(new BattleHud.Line("Verses", "+" + (int) dev.fragment.rpg.rules.Param.param(k, u, "CHANT_VERSES")
                    + ", up to " + verseMax(u), BattleHud.SIG));
            case TEMPO -> lines.add(new BattleHud.Line("Tempo", "Its next skill to " + Math.round(k.TEMPO_MAX) + " mana is free", hex));
            case ANTHEM -> {
                lines.add(new BattleHud.Line("Anthem", "Each ally's next roll: best of two", hex));
                lines.add(new BattleHud.Line("Verses", "Your pool fills to " + verseMax(u), BattleHud.SIG));
            }
            default -> { }
        }
        if (slot == SIGNATURE) lines.add(new BattleHud.Line("Charge", Math.max(0, u.sigc) + "%", BattleHud.SIG));
        else if (s.strike) lines.add(new BattleHud.Line("Mana", "+" + Math.round(k.STRIKE_FLOW * u.flow), BattleHud.BLUE));
        else if (cost(u, s) != s.cost) lines.add(new BattleHud.Line("Cost", "Free: Tempo (" + s.cost + " mana)", BattleHud.BLUE));     // (R6)
        else lines.add(new BattleHud.Line("Cost", s.cost == 0 ? "Free" : s.cost + " mana", BattleHud.BLUE));
        lines.add(new BattleHud.Line("Target", switch (s.target) {
            case ONE, ENEMY -> s.area == Skill.Area.LINE ? "One enemy and the one behind" : "One enemy";     // (R3) Piercing Shot
            case ALL -> s.area == Skill.Area.BACK ? "The back rank" : "Every enemy";        // (R3) Arrow Rain
            case ALLY -> "One ally";
            case ALLIES -> "The party";
            case SELF -> "Yourself";
        }, null));
        if (s.kw != null) lines.add(new BattleHud.Line(cap(s.kw.word), (s.chance >= 1 ? "Sure" : s.magic ? "On a hit" : "As a rider")
                + ", " + s.turns + " turns", hex));
        else if (s.payoff != null) lines.add(new BattleHud.Line("Bonus", "More against " + cap(s.payoff.word), null));
        String how = switch (s.target) {
            case ONE, ENEMY -> "Click an enemy or its plate";
            case ALLY -> "Click a member or its plate";
            default -> "Click anywhere to use it";
        };
        if (slot == SIGNATURE && u.sigc < 100) how = "Not charged yet (" + Math.max(0, u.sigc) + "%)";
        else if (cost(u, s) > u.mana) how = "Not enough mana";
        // with the elements (Rules.ELEMENTS, the review of Dec 16) the card names the move's own element, as the rules read it
        // (a move the rules give no element shows none then: "arcane" was a look, and is no element a creature can be
        // weak to or resist)
        Skill.Element tag = k.ELEMENTS != 0 ? dev.fragment.rpg.rules.Dice.element(k, u, s) : null;
        if (k.ELEMENTS != 0) element = tag == null ? null : tag.word();
        String kind = (slot == SIGNATURE ? "Signature" : "Skill") + (element == null || element.equals("plain") ? "" : "  \u00b7  " + cap(element));
        return new BattleHud.Card(skillPiece(u, shown(u, s)), shown(u, s), kind, lines, how, note);
    }

    /**
     * An enemy's card (the review of Dec 16, E2): its health, Armour and Ward, and with the elements what it is weak to and
     * resists, in words. Plain lines of the shipped card, no new texture or property.
     */
    BattleHud.Card foeCard(Unit e) {
        List<BattleHud.Line> lines = new ArrayList<>();
        lines.add(new BattleHud.Line("Health", e.hp + " / " + e.maxHp, null));
        lines.add(new BattleHud.Line("Armour", e.armour + ", Ward " + e.ward, null));
        BattleHud.Line told = told(e);
        if (k.ELEMENTS != 0 && told != null) {      // (B1) four lines at most: weak and resists share one, the trick has the last
            lines.add(new BattleHud.Line("Weak", words(e.weak) + "; resists " + words(e.resist).toLowerCase(java.util.Locale.ROOT), null));
        } else if (k.ELEMENTS != 0) {
            lines.add(new BattleHud.Line("Weak", words(e.weak), null));
            lines.add(new BattleHud.Line("Resists", words(e.resist), null));
        }
        if (told != null) lines.add(told);
        String kind = "Enemy  \u00b7  " + (e.rank == UnitDef.Rank.FRONT ? "Front" : "Back") + (e.big ? "  \u00b7  Boss" : "");
        return new BattleHud.Card("Skill_Lock", e.name, kind, lines, "Click it to aim", "");
    }

    /**
     * (B1) The one line an enemy's card gives what B1 made of it, or null (every key off): a winding Omen and how it
     * breaks, or that it broke; the Brute's Bloat; the Chieftain's Bloodrage; the witch's Chant; a Zombie that stands; a
     * Ghoul's Rend.
     */
    BattleHud.Line told(Unit e) {
        for (dev.fragment.rpg.rules.Intent it : e.intents) {
            if (!it.told) continue;
            if (it.broken) return new BattleHud.Line("Omen", it.skill.name + ": broken", null);
            int pips = Math.max(0, it.pips);        // a whole sentence within the value's 300 px at 15 px (about 40 letters)
            return new BattleHud.Line("Omen", it.brace <= 0 ? "A Stagger breaks " + it.skill.name
                    : pips == 1 ? "1 hit or a Stagger breaks " + it.skill.name : pips + " hits or a Stagger break " + it.skill.name, null);
        }
        if (k.BLOAT != 0 && e.name.equals(Unit.BRUTE)) {
            return new BattleHud.Line("Bloat", e.burstDue ? "Bloated: Burst is his next move" : e.bloat + " of " + k.BLOAT + " blade hits: then Burst", null);
        }
        if (k.CHIEF_WILD == 2 && e.name.equals(Unit.CHIEFTAIN)) {
            return new BattleHud.Line("Bloodrage", dev.fragment.rpg.rules.Dice.bloodrage(k, e) ? "Wild now: two dice, both ways"
                    : "Wild at " + Math.round(100 * e.enrage) + "% health", null);
        }
        if (k.AURA == 2 && e.name.equals(Unit.WITCH)) {
            boolean shows = !e.intents.isEmpty() && e.intents.get(0).skill.kind == Skill.Kind.CHANT;
            return new BattleHud.Line("Chant", e.chantLeft > 0 ? "Her side adds a d4 now" : shows ? "Shown: her side adds a d4" : "Told a turn ahead", null);
        }
        if (k.STAND >= 16 && e.stands) return new BattleHud.Line("Stands", "Unless fire, light, a crit or " + k.STAND + "+", null);
        if (k.NUMB_ANY != 0 && e.numbs) return new BattleHud.Line("Rend", "Numbs on any hit", null);
        return null;
    }

    /** Elements in words: "Fire and light", "Ice"; "Nothing" for none. */
    static String words(java.util.Set<Skill.Element> es) {
        List<String> w = new ArrayList<>();
        for (Skill.Element x : es) w.add(w.isEmpty() ? cap(x.word()) : x.word());
        if (w.isEmpty()) return "Nothing";
        return w.size() == 1 ? w.get(0) : String.join(", ", w.subList(0, w.size() - 1)) + " and " + w.get(w.size() - 1);
    }
}
