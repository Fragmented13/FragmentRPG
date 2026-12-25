package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Trick;
import dev.fragment.rpg.rules.foes.Tricks;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Words;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * What the skill bar and the move's card say for a unit, read from the rules, the look and the words alone (no fight, no world),
 * so a test can read every class's at every level. A card says what a move does at a glance, in 60 letters at most with this hero's
 * own numbers (rpg/words.json through stage.Words; Angel, Dec 25): no formula and no percentage (Dec 21, 21:20). The whole of it, in
 * sentences, is in the small print, which a right click opens.
 */
final class Deck {
    /**
     * The bar: cells 1 to 5 are skills, 6 the class power (the d20 tab's row: it takes a skill's place), 7 Guard, 8 the
     * Signature, 9 a potion.
     */
    static final int SKILLS = 5, POWER = 5, GUARD = 6, SIGNATURE = 7, POTION = 8;
    /** A class power's picture: a piece the kit has. */
    private static final Map<UnitDef.Power, String> POWER_PIECE = Map.of(UnitDef.Power.DRAW_DEEP, "Skill_DrawDeep", UnitDef.Power.GRIT, "Skill_Grit",
            UnitDef.Power.ONRUSH, "Skill_Onrush", UnitDef.Power.DAYBREAK, "Skill_Daybreak", UnitDef.Power.STEADY, "Skill_Steady",
            UnitDef.Power.ENCORE, "Skill_Encore");

    final Rules k;
    final Actions actions;
    final Look look;
    final Kit kit;
    final Words words = Words.defaults();

    Deck(Rules k, Actions actions, Look look, Kit kit) {
        this.k = k;
        this.actions = actions;
        this.look = look;
        this.kit = kit;
    }

    // ------------------------------------------------------------------------------------------------ pictures and names

    /** A move's picture in the kit; a move with no picture yet shows the Strike's, so nothing is ever blank. */
    String skillPiece(String move) {
        return piece("Skill_", look.moveKey(move));
    }

    /** A unit's move's picture: its kind's own where look.json kit.unitMoves names one (a Warrior's Strike is a blade). */
    String skillPiece(Unit u, String move) {
        return piece("Skill_", look.moveKey(u == null ? null : u.def.name, move));
    }

    /** The same picture small: for a row, a mark over a body, the ribbon. */
    String miniPiece(Unit u, String move) {
        return piece("Mini_", look.moveKey(u == null ? null : u.def.name, move));
    }

    private String piece(String size, String key) {
        return key != null && kit.has(size + key) ? size + key : size + "Strike";
    }

    /** The form a spell has evolved into, by its name; null for a plain one (growth's moves say it themselves, the first cards' skills by evo). */
    static String form(Skill s) {
        return s instanceof dev.fragment.rpg.rules.growth.Move m && m.form != null ? m.form : s.evo;
    }

    /** A move's picture as it is now: an evolved spell shows its form's, if the kit has it, else the spell's it came from. */
    String now(String size, Unit u, Skill s) {
        String form = form(s) == null ? null : size + Kit.key(form(s));
        return form != null && kit.has(form) ? form : piece(size, look.moveKey(u == null ? null : u.def.name, shown(u, s)));
    }

    /** The name a unit's move is shown by (look.json names); the rules keep their own. */
    String shown(Unit u, Skill s) {
        return look.shown(u.name, s.name);
    }

    /** What a move is called now: an evolved spell by its form's name. */
    String title(Unit u, Skill s) {
        return form(s) != null ? form(s) : shown(u, s);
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

    // ------------------------------------------------------------------------------------------------------ the bar

    private static final BattleHud.Cell EMPTY = new BattleHud.Cell("Skill_Lock", false, null, null, "", null, -1);

    /** What a cell of the bar shows for this member: a skill it knows, one it will learn (dark, with its level), Guard, its Signature, a potion. */
    BattleHud.Cell cell(Unit u, int i, int potions) {
        if (i == POWER) {
            if (u.classPower == null) return EMPTY;
            boolean can = u.uses > 0;
            return new BattleHud.Cell(powerPiece(u.classPower), can, can ? "x" + u.uses : null, BattleHud.SIG, u.classPower.label, can ? null : "Used up", -1);
        }
        if (i == GUARD) return new BattleHud.Cell("Skill_Guard", true, "+" + Math.round(k.GUARD_FLOW * u.flow), BattleHud.BLUE, "Guard", null, -1);
        if (i == POTION) return new BattleHud.Cell("Skill_Potion", potions > 0, potions > 0 ? "x" + potions : null, BattleHud.INK, "Potion", potions > 0 ? null : "None", -1);
        if (i == SIGNATURE) {
            if (u.sig == null) return EMPTY;
            return new BattleHud.Cell(now("Skill_", u, u.sig), u.sigc >= 100, null, null, title(u, u.sig), null, Math.max(0, Math.min(100, u.sigc)), form(u.sig) != null);
        }
        Skill s = skillAt(u, i);
        if (s != null) {
            int cost = cost(u, s);
            boolean can = cost <= u.mana;
            return new BattleHud.Cell(now("Skill_", u, s), can, cost == 0 ? null : Integer.toString(cost), can ? BattleHud.BLUE : BattleHud.RED, title(u, s),
                    can ? null : (int) Math.ceil(cost - u.mana) + " more", -1, form(s) != null);
        }
        // past the skills it has: the ones it will learn, in the order it learns them, each dark under its level
        // (never def.kit by the cell's number: a skill learned later can take an earlier one's place)
        int ahead = i - u.kit.size();
        for (UnitDef.Learn l : u.def.kit) {
            if (l.level > u.level && ahead-- == 0) {
                return new BattleHud.Cell(skillPiece(u, shown(u, l.skill)), false, null, null, shown(u, l.skill), "Lv " + l.level, -1);
            }
        }
        return EMPTY;
    }

    /** (R6) What a skill costs this member now: nothing while the Skald's Tempo frees it (Dice.tempoFrees), else its cost. */
    int cost(Unit u, Skill s) {
        return Dice.tempoFrees(k, u, s) ? 0 : s.cost;
    }

    // ------------------------------------------------------------------------------------------------------ the card

    /** What a member carries for the d20 rules, for its card's note: "Flips 2 \u00b7 Sidesteps 1"; "" for nothing. */
    static String carries(Unit u) {
        List<String> parts = new ArrayList<>();
        if (u.flipsMax > 0) parts.add("Flips " + u.flips);
        if (u.sidesMax > 0) parts.add("Sidesteps " + u.sides);
        return String.join(" \u00b7 ", parts);
    }

    /**
     * The card for a slot: what it is, what it does in sentences, what it costs, whom it reaches, its element, which of these foes it is
     * good against, and what to do now. who: the member's name as the player knows it.
     */
    BattleHud.Card card(Unit u, String who, int slot, int potions, List<Unit> foes) {
        String note = carries(u);
        if (slot == POWER && u.classPower != null) {
            UnitDef.Power p = u.classPower;
            Words.Text t = words.move(p.label, growth());
            String todo = u.uses <= 0 ? "Used up until camp" : p == UnitDef.Power.ONRUSH ? "Click as your turn starts" : p == UnitDef.Power.STEADY ? "Click, then shoot" : "Click anywhere";
            return new BattleHud.Card(powerPiece(p), p.label, say(u, null, t.say(), power(p)), BattleHud.BLOW,
                    List.of(new BattleHud.Fact("Charge", u.uses + " left", u.uses > 0 ? BattleHud.SIG : BattleHud.RED), p == UnitDef.Power.DAYBREAK ? reach("All") : reach("Self")),
                    null, null, words.fill(k, u, null, t.more()), todo, u.uses <= 0, note);
        }
        if (slot == GUARD) {
            return new BattleHud.Card("Skill_Guard", "Guard", words.guard(k, u), BattleHud.BLOW, List.of(FREE, reach("Self")), null, null,
                    words.guardMore(k, u), "Click anywhere", false, note);
        }
        if (slot == POTION) {
            Words.Text t = words.move("Potion", growth());
            return new BattleHud.Card("Skill_Potion", "Potion", say(u, null, t.say(), "Heals you. Free."), BattleHud.BLOW,
                    List.of(new BattleHud.Fact("Flask", potions + " left", potions > 0 ? BattleHud.INK : BattleHud.RED), reach("Self")), null, null,
                    words.fill(k, u, null, t.more()), potions > 0 ? "Click anywhere" : "No potions left", potions <= 0, note);
        }
        Skill s = skillAt(u, slot);
        if (s == null) return BattleHud.Card.plain("Skill_Strike", who + "'s turn", "Pick a move.", "Pick a move", note);
        int cost = cost(u, s);
        boolean sig = slot == SIGNATURE, poor = !sig && cost > u.mana;
        String todo = sig && u.sigc < 100 ? "Fills as you fight" : poor ? (int) Math.ceil(cost - u.mana) + " more mana" : switch (s.target) {
            case ONE, ENEMY -> "Click an enemy";
            case ALLY -> "Click a friend";
            case ALL -> s.kind == Skill.Kind.ATTACK && s.area != null ? "Click a row" : "Click anywhere";
            default -> "Click anywhere";
        };
        List<BattleHud.Fact> facts = new ArrayList<>();
        facts.add(sig ? new BattleHud.Fact("Charge", "Full charge", BattleHud.SIG) : cost == 0 ? FREE : new BattleHud.Fact("Drop", cost + " mana", poor ? BattleHud.RED : BattleHud.BLUE));
        facts.add(reach(s));
        Skill.Element e = Dice.element(k, u, s);
        if (e != null) facts.add(new BattleHud.Fact("El_" + cap(e.word()), cap(e.word()), BattleHud.tint(e)));
        return new BattleHud.Card(now("Skill_", u, s), title(u, s), said(u, s), BattleHud.tint(e), facts, good(u, s, foes), form(s) != null ? "Evolved from " + shown(u, s) : null, more(u, s), todo,
                poor || sig && u.sigc < 100, note);
    }

    private static final BattleHud.Fact FREE = new BattleHud.Fact("Drop", "Free", BattleHud.INK);

    /** Whom a move reaches, as figures and in two words; an evolved one that is aimed at one and reaches more says so. */
    static BattleHud.Fact reach(Skill s) {
        return reach(dev.fragment.rpg.stage.Pages.reach(s));
    }

    static BattleHud.Fact reach(String kind) {
        return new BattleHud.Fact("Reach_" + (kind.equals("Two") ? "Line" : kind.endsWith("Friends") ? "Friends" : kind), switch (kind) {
            case "TwoFriends" -> "Two friends";
            case "ThreeFriends" -> "Three friends";
            case "One" -> "One enemy";
            case "Two" -> "Two enemies";
            case "Line" -> "Two in line";
            case "Row" -> "One row";
            case "Front" -> "Front row";
            case "Back" -> "Back row";
            case "All" -> "All enemies";
            case "Friend" -> "One friend";
            case "Friends" -> "The band";
            default -> "Yourself";
        }, BattleHud.INK);
    }

    private boolean growth() {
        return Words.growth(k);
    }

    /** What a move does, at a glance, with this unit's numbers, marked: its form's words, or its own, or a plain line made from the rules. */
    String said(Unit u, Skill s) {
        String form = form(s) == null ? "" : words.marked(k, u, s, words.form(form(s)).say());
        return Words.with(!form.isEmpty() ? form : say(u, s, words.move(s.name, growth()).say(), plain(u, s)), Words.also(s));
    }

    private String say(Unit u, Skill s, String text, String otherwise) {
        String f = words.marked(k, u, s, text);
        return f.isEmpty() ? otherwise : f;
    }

    /** The small print of a move: the whole of it in sentences, with what a card has added, and what the word it brings means where they do not say it. */
    List<String> more(Unit u, Skill s) {
        List<String> out = new ArrayList<>(words.fill(k, u, s, (form(s) != null && !words.form(form(s)).say().isEmpty() ? words.form(form(s)) : words.move(s.name, growth())).more()));
        if (!out.isEmpty()) out.set(0, Words.with(out.get(0), Words.also(s)));
        String w = s.kw == null ? null : words.word(cap(s.kw.word));
        if (w != null && out.stream().noneMatch(l -> l.contains(EXPLAINED.get(s.kw)))) out.add(w);
        return out;
    }

    /** How the long texts say what an ill does, in the same breath: then nothing more is said of it. */
    private static final Map<Skill.Keyword, String> EXPLAINED = Map.of(Skill.Keyword.BURN, "burns for", Skill.Keyword.CHILL, "up to 4 lower", Skill.Keyword.BUFFET, "easier to hit",
            Skill.Keyword.STAGGER, "probably miss", Skill.Keyword.DAZZLE, "critical hits on");

    /**
     * A line from the rules' own data for a move nobody has written words for (a beast's, the Skald's): plain, and with its number.
     */
    String plain(Unit u, Skill s) {
        String line = switch (s.kind) {
            case ATTACK -> words.marked(k, u, s, "{dmg}" + (s.target != Skill.Target.ALL ? s.area == Skill.Area.LINE ? " damage, and the same to the one behind it." : " damage."
                    : s.area == Skill.Area.BACK ? " to the whole back row." : s.area == Skill.Area.FRONT ? " to the whole front row." : s.area == Skill.Area.RANK ? " to a whole row." : " to all enemies."));
            case HEAL, REVIVE -> words.marked(k, u, s, s.target == Skill.Target.ALLIES ? "Heals everyone for {heal}." : "Heals {heal}.");
            case SHIELD, BULWARK -> words.marked(k, u, s, "Shield of {shield}.");
            case TAUNT -> "Enemies have to attack you.";
            case COVER, BASTION, HOLD -> "Hits on the band do less.";
            case RALLY -> "The band hits harder.";
            case MARK -> "Marks it: everyone crits on it more often.";
            case CHANT -> "Its side rolls higher this round.";
            default -> "Helps the whole band.";
        };
        return s.kw == null ? line : line + " " + BRINGS.get(s.kw);
    }

    /** What a move's ill does to whom it hits, as the short texts say it. */
    private static final Map<Skill.Keyword, String> BRINGS = Map.of(Skill.Keyword.BURN, "Burns.", Skill.Keyword.CHILL, "Chilled.", Skill.Keyword.BUFFET, "Good roll: exposed.",
            Skill.Keyword.STAGGER, "Good roll: staggers it.", Skill.Keyword.DAZZLE, "Good roll: dazzled.");

    private static String power(UnitDef.Power p) {
        return p == UnitDef.Power.ENCORE ? "Fills your verses. Free." : "Free.";
    }

    /** Whether a move can hit this enemy now, wherever it is aimed: not one behind the front row for a blade, nor one of the row it does not go to, nor one a trick keeps from it. */
    boolean reaches(Unit u, Skill s, Unit f, List<Unit> foes) {
        if (f.team != null && outOfReach(u, s, f) != null) return false;        // (out of a fight nobody is in the way)
        if (s.area == Skill.Area.LINE) return true;                          // (it goes through the first to the one behind)
        if (s.target == Skill.Target.ONE) return Dice.cands(k, u, s, foes).contains(f);
        return s.area == Skill.Area.FRONT ? f.stands() == UnitDef.Rank.FRONT : s.area != Skill.Area.BACK || f.stands() == UnitDef.Rank.BACK;
    }

    /** "Good against Zombie, Ghoul", of the foes that stand and can be hit now; "Good against 3 of them" where the names do not fit; null for none. */
    String good(Unit u, Skill s, List<Unit> foes) {
        if (foes == null || s.kind != Skill.Kind.ATTACK) return null;
        List<String> weak = new ArrayList<>();
        int n = 0;
        for (Unit f : foes) {
            if (f.hp <= 0 || Dice.weakTo(k, u, f, s) <= 0 || !reaches(u, s, f, foes)) continue;
            n++;
            if (!weak.contains(f.name)) weak.add(f.name);
        }
        if (n == 0) return null;
        String names = "Good against " + String.join(", ", weak);
        Places.At chip = kit.places.at("RpgCardGood"), text = kit.places.at("RpgCardGoodText");
        int room = kit.places.at("RpgCardAll").w() - chip.left() - 14 - text.left() - 12;
        return BattleHud.roomy(kit, names, BattleHud.CHIP_PX) <= room ? names : "Good against " + n + " of them";
    }

    // ------------------------------------------------------------------------------------------------ an enemy's card

    /**
     * An enemy's card, where a click on its plate aims nothing: what it does next and to whom, the one thing to know about it (the line its title told him when they
     * met), what it is weak to; and in the small print all of its trick, and the numbers a die has to reach. at: whom its shown move is meant for, by the name on their plate.
     */
    BattleHud.Card foeCard(Unit e, String at) {
        Intent it = null;
        for (Intent x : e.intents) if (!(x.told && x.broken)) {
            it = x;
            break;
        }
        String told = told(e), does = told != null || k.FOES == 0 ? "" : does(e), say = next(e, it, at) + (told == null ? "" : " " + told) + (does.isEmpty() ? "" : " " + does);
        List<String> more = new ArrayList<>();
        if (k.FOES != 0) {                                  // (FOES) what this creature does and what to do about it, whole
            String trick = Tricks.says(k, data(), e, false), small = Tricks.says(k, data(), e, true);
            if (trick != null) more.add(trick);
            if (small != null) more.add(small);
        }
        if (k.FOES == 0 && e.enrage > 0 && e.acts() == 1 && !e.name.equals(Unit.CHIEFTAIN)) more.add("Once " + gone(e) + " of its health is gone it attacks twice a turn.");
        more.add("To hit it: " + e.armour + " or more with weapons, " + e.ward + " with spells.");
        if (k.ELEMENTS != 0 && !e.resist.isEmpty()) more.add("Shrugs off " + words(e.resist) + ".");
        if (it != null && it.skill.kw != null) more.add(shown(e, it.skill) + " can leave you " + left(it.skill.kw) + ".");
        more = whole(more);
        String weak = k.ELEMENTS != 0 && !e.weak.isEmpty() ? "Weak to " + words(e.weak) : null;
        boolean front = e.rank == UnitDef.Rank.FRONT;
        return new BattleHud.Card(it == null ? "Skill_Strike" : now("Skill_", e, it.skill), e.name, say, BattleHud.RED, List.of(new BattleHud.Fact(front ? "Reach_Front" : "Reach_Back", front ? "Front row" : "Back row", BattleHud.INK)),
                weak, null, more, "Pick a move first", false, "");
    }

    /** Of these lines of small print those that stand there whole, the first ones first: the slab has room for so many, and half a sentence helps nobody. */
    private List<String> whole(List<String> lines) {
        List<String> out = new ArrayList<>();
        int n = 0;
        for (String l : lines) {
            int takes = kit.places.wrap(l, BattleHud.MORE_PX, (int) (kit.places.at("RpgMoreL0").w() / 1.04)).size();
            if (n + takes > BattleHud.MORE) continue;
            n += takes;
            out.add(l);
        }
        return out;
    }

    /** What an enemy does next, with its number: "Next: 16 to Nell." */
    private String next(Unit e, Intent it, String at) {
        if (it == null) return "Next: nothing.";
        Skill s = it.skill;
        return switch (s.kind) {
            case ATTACK -> words.marked(k, e, s, "Next: {dmg} to " + (s.target == Skill.Target.ONE ? at == null ? "one of you" : at : s.area == Skill.Area.FRONT ? "your front row" : s.area == Skill.Area.BACK ? "your back row" : "all of you")
                    + ".");
            case HEAL, REVIVE -> words.marked(k, e, s, "Next: heals its side for {heal}.");
            case SHIELD, BULWARK -> words.marked(k, e, s, "Next: a shield of {shield} for its side.");
            default -> "Next: helps its side.";
        };
    }

    /**
     * (FOES) What an enemy does and what to do about it, in one line: the words its title told him when they met (rpg/moments.json), a boss's by how it stands now. "" for one
     * nobody has written of.
     */
    String does(Unit e) {
        dev.fragment.rpg.stage.Moments m = dev.fragment.rpg.stage.Moments.defaults();
        String line = m.meets().get(e.def.name);
        dev.fragment.rpg.stage.Moments.Star star = m.stars().get(e.def.name);
        if (star != null) {
            boolean kneels = e.trk == Trick.KNEEL && e.tk.n == 1, second = e.trk == Trick.KNEEL && e.tk.n == 2 || e.trk == Trick.FEAST && e.tk.on || e.acts() > 1;
            for (String moment : kneels ? List.of(dev.fragment.rpg.stage.Moments.KNEELS) : second ? List.of(dev.fragment.rpg.stage.Moments.ENOUGH, dev.fragment.rpg.stage.Moments.HALF) : List.<String>of()) {
                if (star.lines().containsKey(moment)) return dev.fragment.rpg.stage.Moments.plain(star.lines().get(moment));
            }
            line = star.lines().get(dev.fragment.rpg.stage.Moments.ENTERS);
        }
        if (line == null || line.contains("{bloat}") && k.BLOAT == 0) return "";
        return dev.fragment.rpg.stage.Moments.plain(line.replace("{bloat}", Integer.toString(k.BLOAT)));
    }

    private dev.fragment.rpg.rules.RulesData data;

    private dev.fragment.rpg.rules.RulesData data() {
        if (data == null) data = dev.fragment.rpg.rules.RulesData.defaults();
        return data;
    }

    /** (FOES) Why this enemy cannot be aimed at with that move, where a trick is the reason, and what to do instead; null: no trick is. */
    String outOfReach(Unit u, Skill s, Unit t) {
        if (u == null || s == null || t == null || t.side != Unit.ENEMIES || t.hp <= 0) return null;
        Unit spider = Tricks.tied(u);
        if (spider != null && t != spider) return "Tied to the " + spider.name + ".";
        if (!Tricks.stands(t)) return "It is under the ground.";
        boolean melee = Dice.reach(k, u, s) == Dice.Reach.MELEE;
        for (Unit f : t.team) {
            if (f == t || f.hp <= 0 || f.trk == null) continue;
            if (melee && f.trk == Trick.WAY) return "The Tentacle blocks it.";
            if (f.trk == Trick.DOOR && f.tk.left > 0 && f.stands() == UnitDef.Rank.FRONT && t.stands() == UnitDef.Rank.BACK) return "Break the door first.";
        }
        return null;
    }

    /** What is on a member, in one sentence each, in the order of its icons: what its card says when its plate is clicked and nothing is to be aimed at it. */
    BattleHud.Card mateCard(BattleUnit u, int coming) {
        List<String> on = new ArrayList<>();
        if (coming > 0) on.add(coming + " damage is coming this round.");
        int wound = u.wound();
        if (wound > 0) on.add("Deep wound: " + wound + " health can't heal in this fight.");
        if (k.FOES != 0) {
            Unit spider = Tricks.tied(u.unit);
            if (spider != null) on.add("Tied: can only attack the " + spider.name + ".");
            if (Tricks.stared(u.unit)) on.add("Stared at: attacks on this hero are the best of two dice.");
            if (Tricks.crowded(u.unit)) on.add("Crowded: shots and spells from here are the worst of two dice.");
            if (Tricks.inSpores(u.unit)) on.add("In the spores: gets no mana.");
            if (Tricks.last(u.unit)) on.add("Last one standing: deals and takes double.");
        }
        for (String m : u.marks) {
            String w = words.word(ON.getOrDefault(Statuses.parts(m)[0], ""));
            if (w != null && !on.contains(w)) on.add(w);
        }
        if (u.shownShield >= 1) on.add("Shield: takes the next " + Math.round(u.shownShield) + " damage.");
        String say = on.isEmpty() ? "Nothing good or bad is on them." : String.join(" ", on);
        boolean front = u.unit.rank == UnitDef.Rank.FRONT;
        return new BattleHud.Card(skillPiece(u.unit, "Strike"), u.shown(), say, BattleHud.BLOW,
                List.of(new BattleHud.Fact(front ? "Reach_Front" : "Reach_Back", front ? "Front row" : "Back row", BattleHud.INK)), null, u.calling(), List.of(), "Pick a move first", false, "");
    }

    /** The stage's word for what is on a member, and the word its sentence stands under in words.json. */
    static final Map<String, String> ON = Map.ofEntries(Map.entry("burn", "Burn"), Map.entry("chill", "Chill"), Map.entry("buffet", "Buffet"), Map.entry("stagger", "Stagger"),
            Map.entry("dazzled", "Dazzle"), Map.entry("numb", "Numb"), Map.entry("clumsy", "Clumsy"), Map.entry("anthem", "Sharp"), Map.entry("guard", "OnGuard"), Map.entry("cover", "Covered"),
            Map.entry("taunt", "Taunting"), Map.entry("rally", "Rallied"), Map.entry("cowers", "Cowers"));

    private static String left(Skill.Keyword w) {
        return switch (w) {
            case BURN -> "burning";
            case CHILL -> "chilled";
            case STAGGER -> "staggered";
            case BUFFET -> "exposed";
            case DAZZLE -> "dazzled";
        };
    }

    /** The one thing to know about an enemy now, in a sentence, or null: a told blow and what stops it, or its own trick. */
    String told(Unit e) {
        for (Intent it : e.intents) {
            if (!it.told) continue;
            if (it.broken) return "Broken: it loses its next turn.";
            int pips = Math.max(0, it.pips);
            return it.brace <= 0 ? "A stagger stops it." : pips == 1 ? "1 more hit stops it, or a stagger." : pips + " more hits stop it, or a stagger.";
        }
        if (k.FOES != 0) return null;                       // (FOES) its own two sentences say the rest
        if (k.BLOAT != 0 && e.name.equals(Unit.BRUTE)) {
            return (e.burstDue ? "It bursts next." : "After " + k.BLOAT + " weapon hits it bursts (" + e.bloat + " so far).")
                    + (e.acts() > 1 ? " It attacks twice a turn now." : "");
        }
        if (k.CHIEF_WILD == 2 && e.name.equals(Unit.CHIEFTAIN)) {
            return Dice.bloodrage(k, e) ? "Wild: two attacks a turn, and it is easier to hit." : "Once " + gone(e) + " of its health is gone it goes wild.";
        }
        if (k.AURA == 2 && e.name.equals(Unit.WITCH)) {
            boolean shows = !e.intents.isEmpty() && e.intents.get(0).skill.kind == Skill.Kind.CHANT;
            return e.chantLeft > 0 ? "Its chant helps the others now." : shows ? "Its chant will help the others." : "It chants to help the others.";
        }
        if (k.STAND >= 16 && e.stands) return "It gets up again, unless fire, light or a crit ends it.";
        if (k.NUMB_ANY != 0 && e.numbs) return "Its claws leave you numb.";
        return null;
    }

    /** How much of a big one's health is gone when it begins to attack twice a turn (Unit.enrage), in words: "half", "a third". */
    private static String gone(Unit e) {
        double x = 1 - e.enrage;
        return x < 0.29 ? "a quarter" : x < 0.42 ? "a third" : x < 0.58 ? "half" : "two thirds";
    }

    /** Elements in words: "fire and light", "ice"; "nothing" for none. */
    static String words(Set<Skill.Element> es) {
        List<String> w = new ArrayList<>();
        for (Skill.Element x : es) w.add(x.word());
        if (w.isEmpty()) return "nothing";
        return w.size() == 1 ? w.get(0) : String.join(", ", w.subList(0, w.size() - 1)) + " and " + w.get(w.size() - 1);
    }

    static String cap(String s) {
        return s == null || s.isEmpty() ? "" : s.substring(0, 1).toUpperCase(Locale.ROOT) + s.substring(1);
    }
}
