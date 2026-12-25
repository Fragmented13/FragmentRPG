package dev.fragment.rpg.rules;

import com.google.gson.JsonObject;

import java.util.List;
import java.util.Locale;

/**
 * One skill or enemy move, as {@code rpg/skills.json} gives it. A field the file leaves out takes the model's
 * default: no cost, a blow with Power × 1.0 on one target, no keyword, 2 turns.
 */
public class Skill {
    /** HOLD: a roll with no damage, read against each target's Ward (the Healer's Daybreak). */
    public enum Kind { ATTACK, HEAL, SHIELD, COVER, REVIVE, TAUNT, BULWARK, BASTION, RALLY, HOLD,
        /** The Ranger's Quarry (R2): marks an enemy; the party's crit is Rules.QUARRY_FACES lower against it. */
        MARK,
        /** (B1) The witch's told Chant (Rules.AURA 2): her side adds a d4 to its rolls until her next turn. */
        CHANT,
        /**
         * (S2) The Skald's: War Chant adds Verses to her pool (the spec's "chant", named apart from the witch's); Tempo
         * frees an ally's next skill; Anthem, her Signature, gives each ally's next roll two dice and fills the pool.
         */
        VERSE, TEMPO, ANTHEM,
        /** (GROWTH) Faces of the enemies' dice are shut; the enemies are called out; a watch is kept; a pit is dug. */
        SHUT, PROVOKE, WATCH, SNARE,
        /** (FOES) Something only the trick of its maker knows ({@link dev.fragment.rpg.rules.foes.Act#doing}). */
        TRICK }

    public enum Target { ONE, ALL, ALLY, ALLIES, SELF,
        /** One enemy, for a move that is not an attack (the Ranger's Quarry). */
        ENEMY }

    public enum Keyword {
        BURN, CHILL, STAGGER, BUFFET,
        /** (GROWTH) A move's own only when it borrowed another hero's light (Borrowed Fire). */
        DAZZLE;

        /** The word the data files and the fight log use. */
        public final String word = name().toLowerCase(Locale.ROOT);
    }

    /** What a move on several targets covers: the enemy's front rank, its back rank, or one rank of the caster's choice. */
    public enum Area { FRONT, RANK, BACK,
        /** (R2) The target and the first living back-rank enemy behind a front-rank one (the Ranger's Piercing Shot). */
        LINE,
        /** (GROWTH) Everyone, both ranks. */
        BOTH }

    /**
     * A move's element (the review of Dec 16, E1): fire and light put a Zombie down for good (Dice.staysDown); with
     * Rules.ELEMENTS a creature is weak to some and resists one (UnitDef.weak, resist).
     */
    public enum Element {
        FIRE, ICE, EARTH, STORM, LIGHT, VOID;

        /** Its word, as the data and the cards write it. */
        public String word() {
            return name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    public static final String STRIKE = "Strike", REND = "Rend", SMITE = "Smite";

    public final String name;
    public final int cost;
    public final Kind kind;
    /** True: Magic, rolled against Ward. False: Power, rolled against Armour. */
    public final boolean magic;
    public final double mult;
    public final Target target;
    /** The keyword an attack may leave, and how long it lasts; null for none. */
    public final Keyword kw;
    /** 1 or more: the keyword is sure, and lands with a graze too. Otherwise it lands with a hit (a spell) or as a rider (a blade). */
    public final double chance;
    /** How long the keyword, the shield, the cover, the Taunt or the Rally lasts. */
    public final int turns;
    /** The attack does more to a target that has this keyword; null for none. */
    public final Keyword payoff;
    /** An enemy move that goes for the member with the lowest share of health among those it may aim at. */
    public final boolean aimWeak;
    /** Loosed from afar with Power: it reaches anyone, and a back-rank target has cover from it. */
    public final boolean arrow;
    /** (GROWTH) A thrown blade: it reaches either rank, with no cover against it and no lower die from the front. */
    public final boolean thrown;
    /** A blow that lands in the back rank while there is one (a Wolf's Pounce). */
    public final boolean leap;
    /** A blunt blow counts double on a brittle creature. */
    public final boolean blunt;
    /** Null for none. */
    public final Element element;
    /** For a move on several targets; null: everyone if it is a spell, the front rank if it is a blow. */
    public final Area area;
    /** The free action every unit has. A caster's Strike is a bolt and a Strike brings mana. */
    public final boolean strike;
    /** The move a Ghoul numbs with. */
    public final boolean rend;
    /** The Healer's Smite: the Dawn Priest's two dice after a mend. */
    public final boolean smite;
    /** The cards' fields (the model's FIELDS): 1, its rider is read on a graze too; its rider is read against the number plus riderOff. */
    public final double grazeKw, riderOff;
    /**
     * The evolutions' fields (C3; the model's FIELDS): every target after the first reads the better side of the die
     * (rest_best_side); the statuses a heal ends (cleanse); what a heal past full leaves as a shield, at most this
     * share of the ally's health (overheal); the share of a Bulwark the weakest neighbour gets (share_shield).
     */
    public final boolean restBestSide;
    public final List<String> cleanse;
    public final double overheal, shareShield;
    /**
     * (B1) An Omen: a move shown with a wind-up of {@link #wind} turns, broken by {@link #brace} pips of hits on its maker
     * or a Stagger landing on it. It is a spell (read against Ward, never a miss outright) whose rider is still read off
     * the die, and it lands as one roll read by each target.
     */
    public final boolean omen;
    public final int wind, brace;
    /** An evolution's id (cards.json) when this is a skill evolved from {@link #base}; null for a plain skill. */
    public final String evo;
    /** The skill it evolved from, whose name it keeps; null for a plain skill. */
    public final Skill base;

    Skill(JsonObject o) {
        name = Json.str(o, "name", null);
        if (name == null || name.isEmpty()) throw new IllegalArgumentException("a skill has no name: " + o);
        String what = "skill " + name;
        cost = Json.whole(o, "cost", 0);
        kind = Json.word(Kind.class, Json.str(o, "kind", "attack"), what + ": kind");
        String stat = Json.str(o, "stat", "power");
        if (!stat.equals("power") && !stat.equals("magic")) throw new IllegalArgumentException(what + ": stat is \"" + stat + "\"; it can be: power, magic");
        magic = stat.equals("magic");
        mult = Json.num(o, "mult", 1.0);
        target = Json.word(Target.class, Json.str(o, "target", "one"), what + ": target");
        kw = Json.has(o, "kw") ? Json.word(Keyword.class, Json.str(o, "kw", null), what + ": kw") : null;
        chance = Json.num(o, "chance", 0.0);
        turns = Json.whole(o, "turns", 2);
        payoff = Json.has(o, "payoff") ? Json.word(Keyword.class, Json.str(o, "payoff", null), what + ": payoff") : null;
        String aim = Json.str(o, "aim", null);
        if (aim != null && !aim.equals("weak")) throw new IllegalArgumentException(what + ": aim is \"" + aim + "\"; it can be: weak");
        aimWeak = aim != null;
        String reach = Json.str(o, "reach", null);
        if (reach != null && !reach.equals("arrow")) throw new IllegalArgumentException(what + ": reach is \"" + reach + "\"; it can be: arrow");
        arrow = reach != null;
        thrown = false;
        if (arrow && magic) throw new IllegalArgumentException(what + ": an arrow is loosed with Power; a spell reaches anyone as it is");
        leap = Json.flag(o, "leap", false);
        blunt = Json.flag(o, "blunt", false);
        element = Json.has(o, "element") ? Json.word(Element.class, Json.str(o, "element", null), what + ": element") : null;
        area = Json.has(o, "area") ? Json.word(Area.class, Json.str(o, "area", null), what + ": area") : null;
        strike = name.equals(STRIKE);
        rend = name.equals(REND);
        smite = name.equals(SMITE);
        grazeKw = Json.num(o, "graze_kw", 0);
        riderOff = Json.num(o, "rider_off", 0);
        restBestSide = Json.num(o, "rest_best_side", 0) != 0;
        cleanse = cleanse(o, List.of());
        overheal = Json.num(o, "overheal", 0);
        shareShield = Json.num(o, "share_shield", 0);
        omen = Json.flag(o, "omen", false);
        wind = Json.whole(o, "wind", 0);
        brace = Json.whole(o, "brace", 0);
        evo = null;
        base = null;
        boolean fits = switch (kind) {
            case ATTACK -> target == Target.ONE || target == Target.ALL;
            case HEAL -> target == Target.ALLY || target == Target.ALLIES;
            case SHIELD -> target == Target.ALLY;
            case REVIVE, COVER, BASTION, RALLY -> target == Target.ALLIES;
            case TAUNT, BULWARK -> target == Target.SELF;
            case HOLD -> target == Target.ALL;
            case MARK -> target == Target.ENEMY;
            case CHANT -> target == Target.SELF;
            case VERSE, ANTHEM -> target == Target.ALLIES;      // (S2) the Skald's War Chant and Anthem
            case TEMPO -> target == Target.ALLY;
            case SHUT, PROVOKE, WATCH, SNARE, TRICK -> false;    // (GROWTH, FOES) only growth, and the lands' own file, make one
        };
        if (omen && kind != Kind.ATTACK) throw new IllegalArgumentException(what + ": only an attack is an Omen");
        if (!fits) {
            throw new IllegalArgumentException(what + ": a " + kind.name().toLowerCase(Locale.ROOT) + " cannot have the target \""
                    + target.name().toLowerCase(Locale.ROOT) + "\"");
        }
        if (area == Area.LINE ? !(kind == Kind.ATTACK && target == Target.ONE) : area != null && !(kind == Kind.ATTACK && target == Target.ALL)) {
            throw new IllegalArgumentException(what + ": only an attack on all has an area (a line: an attack on one)");
        }
    }

    /**
     * This skill evolved (the model's evolve_kit: dict(skill, evo=id, **fields)): its name and place stay, the
     * evolution's fields replace its own (chance, turns, kw, graze_kw, rider_off), and it carries the evolution's id.
     */
    public Skill evolved(String id, JsonObject fields) {
        return new Skill(this, id, fields);
    }

    /** (GROWTH) A skill to be, every field open: growth makes a hero's moves from one ({@link dev.fragment.rpg.rules.growth.Move}). */
    public static class Draft {
        public String name;
        public int cost, turns, wind, brace;
        public Kind kind;
        public boolean magic, aimWeak, arrow, thrown, leap, blunt, restBestSide, omen;
        public double mult, chance, grazeKw, riderOff, overheal, shareShield;
        public Target target;
        public Keyword kw, payoff;
        public Element element;
        public Area area;
        public List<String> cleanse;

        protected Draft(Skill s) {
            name = s.name;
            cost = s.cost;
            kind = s.kind;
            magic = s.magic;
            mult = s.mult;
            target = s.target;
            kw = s.kw;
            chance = s.chance;
            turns = s.turns;
            payoff = s.payoff;
            aimWeak = s.aimWeak;
            arrow = s.arrow;
            thrown = s.thrown;
            leap = s.leap;
            blunt = s.blunt;
            element = s.element;
            area = s.area;
            grazeKw = s.grazeKw;
            riderOff = s.riderOff;
            restBestSide = s.restBestSide;
            cleanse = s.cleanse;
            overheal = s.overheal;
            shareShield = s.shareShield;
            omen = s.omen;
            wind = s.wind;
            brace = s.brace;
        }
    }

    protected Skill(Draft d) {
        name = d.name;
        cost = d.cost;
        kind = d.kind;
        magic = d.magic;
        mult = d.mult;
        target = d.target;
        kw = d.kw;
        chance = d.chance;
        turns = d.turns;
        payoff = d.payoff;
        aimWeak = d.aimWeak;
        arrow = d.arrow;
        thrown = d.thrown;
        leap = d.leap;
        blunt = d.blunt;
        element = d.element;
        area = d.area;
        strike = name.equals(STRIKE);
        rend = name.equals(REND);
        smite = name.equals(SMITE);
        grazeKw = d.grazeKw;
        riderOff = d.riderOff;
        restBestSide = d.restBestSide;
        cleanse = d.cleanse;
        overheal = d.overheal;
        shareShield = d.shareShield;
        omen = d.omen;
        wind = d.wind;
        brace = d.brace;
        evo = null;
        base = null;
    }

    /** (GROWTH) Is it a move growth made: its hero's cards are folded in already, and no modifier changes it again? */
    public boolean grown() {
        return false;
    }

    /** (GROWTH) Does one rank read the die and the other its other side? */
    public boolean readsBothSides() {
        return false;
    }

    /** (FOES) A told blow that nothing breaks: it is told, and nothing is counted down. */
    public boolean firm() {
        return false;
    }

    /** What the log and the stage call it: its name; a form's own name in place of its spell's (GROWTH). */
    public String label() {
        return name;
    }

    /** What a fight's log calls it: its label, or, (THINGS) a Strike, the weapon it is struck with. */
    public String called() {
        return label();
    }

    private Skill(Skill b, String id, JsonObject f) {
        String what = "evolution " + id;
        for (String key : f.keySet()) {
            if (!List.of("chance", "turns", "kw", "graze_kw", "rider_off", "rest_best_side", "cleanse", "overheal", "share_shield").contains(key)) throw new IllegalArgumentException(what + ": the field " + key + " is not one Java reads");
        }
        name = b.name;
        cost = b.cost;
        kind = b.kind;
        magic = b.magic;
        mult = b.mult;
        target = b.target;
        kw = Json.has(f, "kw") ? Json.word(Keyword.class, Json.str(f, "kw", null), what + ": kw") : b.kw;
        chance = Json.num(f, "chance", b.chance);
        turns = Json.has(f, "turns") ? Json.whole(f, "turns", b.turns) : b.turns;
        payoff = b.payoff;
        aimWeak = b.aimWeak;
        arrow = b.arrow;
        thrown = b.thrown;
        leap = b.leap;
        blunt = b.blunt;
        element = b.element;
        area = b.area;
        strike = b.strike;
        rend = b.rend;
        smite = b.smite;
        grazeKw = Json.num(f, "graze_kw", b.grazeKw);
        riderOff = Json.num(f, "rider_off", b.riderOff);
        restBestSide = Json.has(f, "rest_best_side") ? Json.num(f, "rest_best_side", 0) != 0 : b.restBestSide;
        cleanse = Json.has(f, "cleanse") ? cleanse(f, List.of()) : b.cleanse;
        overheal = Json.num(f, "overheal", b.overheal);
        shareShield = Json.num(f, "share_shield", b.shareShield);
        omen = b.omen;
        wind = b.wind;
        brace = b.brace;
        evo = id;
        base = b.base != null ? b.base : b;
    }

    /** A cleanse list: the statuses it ends (burn, chill, buffet, stagger); empty for none. */
    private static List<String> cleanse(JsonObject o, List<String> none) {
        if (!Json.has(o, "cleanse") || o.get("cleanse").isJsonNull()) return none;
        List<String> out = new java.util.ArrayList<>();
        for (com.google.gson.JsonElement e : o.getAsJsonArray("cleanse")) {
            String st = e.getAsString();
            if (!List.of("burn", "chill", "buffet", "stagger").contains(st)) throw new IllegalArgumentException("cleanse: " + st);
            out.add(st);
        }
        return List.copyOf(out);
    }

    /** The plain skill this is: itself, or the one it evolved from. */
    public Skill plain() {
        return base != null ? base : this;
    }

    @Override
    public String toString() {
        return name;
    }
}
