package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;

/**
 * A spell as one hero casts it: today's skill with what growth may give it (the model's FIELDS), its form's name, the rows
 * its rolls read, and which card or form set what. It stays what it is; a move changed for one use is a new one
 * ({@link #with}), and "is it his Signature" asks for the same object, as the model does.
 */
public final class Move extends Skill {
    /** How a die is read where it is no roll against a number. */
    public enum Reads { HALVES, COUNT }

    /** Whom a shared shield reaches. */
    public enum Share { BESIDE, BAND, POOL }

    /** What shuts faces of the enemies' dice. */
    public enum Shuts { FACES, ROLL, HIGHEST }

    /** A move that swells: x more for each of a count, max of them at the most. */
    public record Swell(Words.Swells by, double x, int max) { }

    /** A second move cast at once on every enemy. */
    public record Then(double mult, Element element) { }

    /** What a move leaves beside the band: what, for how many of its caster's turns, how many, how strong. */
    public record Leaves(Words.Leaves what, int turns, Integer n, double x) { }

    private static final double[] NONE = {};

    // its rolls
    /** So many rolls, each with a d20 of its own, each at {@link #each} of the move. */
    public final int dice;
    public final double each;
    public final Words.Spread spread;
    /** The dice are thrown together before any is read, one each; a face two of them show is a pair. */
    public final boolean pairs;
    /** Shares: the whole move again at once, once a share, at the next place, with a new die. */
    public final double[] extra;
    /** So many times at most it comes again while a new die beats the last; from the second on both ranks, */
    public final int spin;
    /** ... at this share. */
    public final double spinX;
    /** 2: the way back: the hindmost first, the other side of the die (21 less it; of two, the other's). */
    public final int passes;
    /** HALVES: 11 and up a crit, 10 and down a miss, nothing else read; COUNT: the face is how many times the blow lands, no number is read. */
    public final Reads read;
    /** One of their ranks reads the die, the other its other side, whichever way round is worth more. */
    public final boolean otherSide;
    /** Rolled against the enemy's own die, not its Armour (a contest). */
    public final boolean againstDie;
    /** So many faces lower a crit for each use in a row at one enemy, three rings at most. */
    public final int rings;
    /** x more of itself for each of a count, max at the most. */
    public final Swell swell;
    // whom beside the target
    /** A share off the same die to other bodies, */
    public final double splash;
    /** ... which, */
    public final Words.Splash splashTo;
    /** ... so many at the most (0: one for beside and behind, all for the rest), */
    public final int splashN;
    /** ... the move's status too; */
    public final boolean splashKw;
    /** ... or a status by name: that one, where the die alone meets the Ward, */
    public final Words.Status splashStatus;
    /** ... a splash reacts as a blow does. */
    public final boolean splashReacts;
    /** The share of it that reaches their back rank. */
    public final double back;
    /** FRONT: its own status is laid on their front rank alone. */
    public final UnitDef.Rank kwOn;
    // when
    /** It lands as the caster's n-th next turn starts, on the place chosen now, */
    public final int later;
    /** ... or at once when the body it waits on falls. */
    public final boolean early;
    /** It comes again as each of the caster's next n turns starts, on the same place, free, */
    public final int lasts;
    /** ... at this share. */
    public final double lastsX;
    /** It comes again once, next turn, at this share (an aftershock), */
    public final double shock;
    /** ... 1: with its neighbour, 2: and again for as long as it hits. */
    public final int shockSide;
    /** It sits on its target till the caster's next turn, and dives on the next when that falls. */
    public final boolean perch;
    /** Rolled now, struck later: the die lies open and climbs so many faces as each of his turns starts. */
    public final int coil;
    /** What it leaves under the rank it struck, for so many of the caster's turns, how strong. */
    public final Words.Ground ground;
    public final int groundT;
    public final double groundX;
    /** ... under both ranks. */
    public final boolean groundBoth;
    /** A second move cast at once on every enemy. */
    public final Then then;
    /** What stays beside the band. */
    public final Leaves leaves;
    /** So many times a fight it may be the turn's quick action. */
    public final int quick;
    // a shield it puts on an ally
    /** As it ends their front rank takes this share of what it soaked. */
    public final double burst;
    /** 1: its bearer takes no Stagger, no Buffet and no move; 2: no status at all. */
    public final int stead;
    /** Its bearer's blows are of this element, and a hit Staggers. */
    public final Element brand;
    /** Its bearer is mended by this share of what it soaks. */
    public final double soak;
    /** 1: its bearer's own rolls are keen. */
    public final int brave;
    /** 1: what is left of it as it runs out mends its bearer. */
    public final int leftover;
    /** Broken, it goes on to the most hurt ally at this share of its first size. */
    public final double wander;
    /** It has no end, and grows by this share of the bearer's health each turn, up to growMax. */
    public final double grow;
    public final double growMax;
    /** Whom {@link #shareShield} reaches: the weakest neighbour, each other hero, or one shield before them all. */
    public final Share shareTo;
    // a mend
    /** It is rolled for: this share of Magic a pip of the die. */
    public final double pip;
    /** It gives back what the last blow took, and stands up one that blow felled. */
    public final boolean undo;
    /** No blow takes health from the ally for the turns; then what still stands lands at this share. */
    public final double hold;
    /** The band's health is shared out evenly first. */
    public final boolean even;
    /** This share of what it mended is dealt to their side, evenly, one roll. */
    public final double sears;
    // the band
    /** A word that holds till the caster's n-th next turn, how strong. */
    public final Words.Stance stance;
    public final int stanceT;
    public final double stanceX;
    /** ... and the haven beside it, as long. */
    public final boolean haven;
    /** Faces of the enemies' dice that do nothing: FACES (a number, or one a turn), ROLL (the caster's own die, the best of shutDice) or HIGHEST (the highest rolled at him since). */
    public final Shuts shutBy;
    public final int[] shut;
    public final int shutDice;
    /** ... for the band; else for himself. */
    public final boolean shutBand;
    /** ... till it is beaten; else till its turns are over. */
    public final boolean shutBeaten;
    /** As it ends their front rank takes this share of his full health. */
    public final double crash;
    /** A taunt under which whoever strikes at him alone is Clumsy. */
    public final boolean jeer;
    /** So many of his turns every enemy blow at one comes at him, beside what else the move does. */
    public final int taunts;
    /** What a quarry does. */
    public final Words.Quarry mark;
    // filled in by the engine
    /** The form it has; null for the plain spell. */
    public final String form;
    /** (THINGS) What this Strike is struck with ({@link Treasure.Item#id}); null for a hero's plain one, and for every other move. */
    public final String weapon;
    /** (THINGS) The Strike a card calls, of a weapon that lands late or must be loaded: nothing of the weapon is in it. */
    public final boolean bare;
    /** Its element and its status are the last another hero's move carried (Borrowed Fire). */
    public final boolean borrowed;
    /** Who lent them, once it is cast. */
    public final Unit lender;
    /** A stolen move: it costs nothing. */
    public final boolean freeUse;
    /** The rows a roll of it reads: its hero's cards', in the order taken, then its form's. */
    public final List<Row> rows;
    /** Its form's rows of the fight's moments. */
    public final List<Row> ev;
    /** Which card or form set a field, by the model's name of the field, for the log and the stage. */
    public final Map<String, String> by;

    /** This move at other sizes, for the simulated player's sums ({@link #scaled}). */
    private volatile Map<Double, Move> at;

    /** A move to be, every field open. */
    public static final class Draft extends Skill.Draft {
        public int dice = 1;
        public double each = 1.0;
        public Words.Spread spread = Words.Spread.ROUND;
        public boolean pairs = false;
        public double[] extra = NONE;
        public int spin = 0;
        public double spinX = 1.0;
        public int passes = 1;
        public Reads read = null;
        public boolean otherSide = false;
        public boolean againstDie = false;
        public int rings = 0;
        public Swell swell = null;
        public double splash = 0.0;
        public Words.Splash splashTo = Words.Splash.BESIDE;
        public int splashN = 0;
        public boolean splashKw = false;
        public Words.Status splashStatus = null;
        public boolean splashReacts = false;
        public double back = 1.0;
        public UnitDef.Rank kwOn = null;
        public int later = 0;
        public boolean early = false;
        public int lasts = 0;
        public double lastsX = 1.0;
        public double shock = 0.0;
        public int shockSide = 0;
        public boolean perch = false;
        public int coil = 0;
        public Words.Ground ground = null;
        public int groundT = 0;
        public double groundX = 0.0;
        public boolean groundBoth = false;
        public Then then = null;
        public Leaves leaves = null;
        public int quick = 0;
        public double burst = 0.0;
        public int stead = 0;
        public Element brand = null;
        public double soak = 0.0;
        public int brave = 0;
        public int leftover = 0;
        public double wander = 0.0;
        public double grow = 0.0;
        public double growMax = 0.0;
        public Share shareTo = Share.BESIDE;
        public double pip = 0.0;
        public boolean undo = false;
        public double hold = 0.0;
        public boolean even = false;
        public double sears = 0.0;
        public Words.Stance stance = null;
        public int stanceT = 0;
        public double stanceX = 0.0;
        public boolean haven = false;
        public Shuts shutBy = null;
        public int[] shut = null;
        public int shutDice = 1;
        public boolean shutBand = false;
        public boolean shutBeaten = false;
        public double crash = 0.0;
        public boolean jeer = false;
        public int taunts = 0;
        public Words.Quarry mark = null;
        public String form = null;
        public String weapon = null;
        public boolean bare = false;
        public boolean borrowed = false;
        public Unit lender = null;
        public boolean freeUse = false;
        public List<Row> rows = List.of();
        public List<Row> ev = List.of();
        public Map<String, String> by = Map.of();

        Draft(Skill s) {
            super(s);
            if (s instanceof Move m) {
                dice = m.dice;
                each = m.each;
                spread = m.spread;
                pairs = m.pairs;
                extra = m.extra;
                spin = m.spin;
                spinX = m.spinX;
                passes = m.passes;
                read = m.read;
                otherSide = m.otherSide;
                againstDie = m.againstDie;
                rings = m.rings;
                swell = m.swell;
                splash = m.splash;
                splashTo = m.splashTo;
                splashN = m.splashN;
                splashKw = m.splashKw;
                splashStatus = m.splashStatus;
                splashReacts = m.splashReacts;
                back = m.back;
                kwOn = m.kwOn;
                later = m.later;
                early = m.early;
                lasts = m.lasts;
                lastsX = m.lastsX;
                shock = m.shock;
                shockSide = m.shockSide;
                perch = m.perch;
                coil = m.coil;
                ground = m.ground;
                groundT = m.groundT;
                groundX = m.groundX;
                groundBoth = m.groundBoth;
                then = m.then;
                leaves = m.leaves;
                quick = m.quick;
                burst = m.burst;
                stead = m.stead;
                brand = m.brand;
                soak = m.soak;
                brave = m.brave;
                leftover = m.leftover;
                wander = m.wander;
                grow = m.grow;
                growMax = m.growMax;
                shareTo = m.shareTo;
                pip = m.pip;
                undo = m.undo;
                hold = m.hold;
                even = m.even;
                sears = m.sears;
                stance = m.stance;
                stanceT = m.stanceT;
                stanceX = m.stanceX;
                haven = m.haven;
                shutBy = m.shutBy;
                shut = m.shut;
                shutDice = m.shutDice;
                shutBand = m.shutBand;
                shutBeaten = m.shutBeaten;
                crash = m.crash;
                jeer = m.jeer;
                taunts = m.taunts;
                mark = m.mark;
                form = m.form;
                weapon = m.weapon;
                bare = m.bare;
                borrowed = m.borrowed;
                lender = m.lender;
                freeUse = m.freeUse;
                rows = m.rows;
                ev = m.ev;
                by = m.by;
            }
        }

        /** Sets a field by the model's name of it to a value of a growth file (null: nothing). */
        void set(String field, JsonElement v) {
            boolean none = v == null || v.isJsonNull();
            String word = !none && v.isJsonPrimitive() && v.getAsJsonPrimitive().isString() ? v.getAsString() : null;
            switch (field) {
                case "name" -> name = word;
                case "stat" -> magic = "magic".equals(word);
                case "aim" -> aimWeak = "weak".equals(word);
                case "reach" -> {
                    arrow = "arrow".equals(word);
                    thrown = "thrown".equals(word);
                }
                case "read" -> read = none ? null : of(Reads.class, word, field);
                case "against" -> againstDie = "die".equals(word);
                case "kw_on" -> kwOn = none ? null : of(UnitDef.Rank.class, word, field);
                case "shut_who" -> shutBand = "band".equals(word);
                case "shut_end" -> shutBeaten = "beaten".equals(word);
                case "kw" -> {
                    if ("borrowed".equals(word)) borrowed = true;
                    kw = none || "borrowed".equals(word) ? null : of(Keyword.class, word, field);
                }
                case "element" -> {
                    if ("borrowed".equals(word)) borrowed = true;
                    element = none || "borrowed".equals(word) ? null : of(Element.class, word, field);
                }
                case "splash_kw" -> {
                    splashStatus = word == null ? null : of(Words.Status.class, word, field);
                    splashKw = word == null && !none && truth(v);
                }
                case "extra" -> {
                    JsonArray a = none ? new JsonArray() : v.getAsJsonArray();
                    extra = new double[a.size()];
                    for (int i = 0; i < extra.length; i++) extra[i] = a.get(i).getAsDouble();
                }
                case "shut" -> {
                    shutBy = none ? null : word == null ? Shuts.FACES : of(Shuts.class, word, field);
                    shut = shutBy != Shuts.FACES ? null : v.isJsonArray() ? Json.wholes(v, field) : new int[]{Json.whole(v, field)};
                }
                case "swell" -> {
                    JsonObject o = none ? null : v.getAsJsonObject();
                    swell = o == null ? null : new Swell(of(Words.Swells.class, Json.str(o, "by", null), field), Json.num(o, "x", 0), Json.whole(o, "max", 0));
                }
                case "then" -> {
                    JsonObject o = none ? null : v.getAsJsonObject();
                    then = o == null ? null : new Then(Json.num(o, "mult", 1.0), Json.has(o, "element") ? of(Element.class, Json.str(o, "element", null), field) : null);
                }
                case "leaves" -> {
                    JsonObject o = none ? null : v.getAsJsonObject();
                    leaves = o == null ? null : new Leaves(of(Words.Leaves.class, Json.str(o, "what", null), field), Json.whole(o, "turns", 0),
                            Json.has(o, "n") ? Json.whole(o, "n", 0) : null, Json.num(o, "x", 0));
                }
                case "cleanse" -> cleanse = none ? List.of() : words(v);
                default -> plain(field, none ? null : v, word);
            }
        }

        /** A field that is a number, a flag or one word of a list. */
        @SuppressWarnings({"unchecked", "rawtypes"})
        private void plain(String field, JsonElement v, String word) {
            Field f = field(field);
            Class<?> t = f.getType();
            try {
                if (t == int.class) f.setInt(this, v == null ? 0 : Json.whole(v, field));
                else if (t == double.class) f.setDouble(this, v == null ? 0 : v.getAsDouble());
                else if (t == boolean.class) f.setBoolean(this, v != null && truth(v));
                else if (t.isEnum()) f.set(this, v == null ? null : of((Class) t, word, field));
                else throw new IllegalArgumentException("a move's field " + field + " is not a number, a flag or a word");
            } catch (IllegalAccessException e) {
                throw new IllegalStateException(e);
            }
        }

        /** The number a field holds, for what a card adds to it or multiplies it by. */
        double number(String field) {
            Field f = field(field);
            try {
                if (f.getType() == int.class) return f.getInt(this);
                if (f.getType() == double.class) return f.getDouble(this);
            } catch (IllegalAccessException e) {
                throw new IllegalStateException(e);
            }
            throw new IllegalArgumentException("a move's field " + field + " is no number to add to");
        }

        /** Sets a number a card has added to or multiplied: a field that is whole stays whole. */
        void number(String field, double x) {
            plain(field, new com.google.gson.JsonPrimitive(x), null);
        }
    }

    /** The fields that are set in a way of their own, by the model's names of them ... */
    private static final List<String> SPECIAL = List.of("name", "stat", "aim", "reach", "read", "against", "kw_on", "shut_who", "shut_end", "kw",
            "element", "splash_kw", "extra", "shut", "swell", "then", "leaves", "cleanse");
    /** ... and those that are a number, a flag or one word. */
    private static final Map<String, Field> PLAIN = new LinkedHashMap<>();

    static {
        List<String> other = List.of("magic", "aimWeak", "arrow", "thrown", "read", "againstDie", "kwOn", "shutBy", "shutBand", "shutBeaten", "kw",
                "element", "splashKw", "splashStatus", "borrowed", "freeUse", "bare");
        for (Field f : Draft.class.getFields()) {
            Class<?> t = f.getType();
            if ((t == int.class || t == double.class || t == boolean.class || t.isEnum()) && !other.contains(f.getName())) {
                PLAIN.put(f.getName().replaceAll("([A-Z])", "_$1").toLowerCase(Locale.ROOT), f);
            }
        }
    }

    /** Is it a field a growth file may set (the model's FIELDS and today's spells' own)? */
    static boolean knows(String field) {
        return SPECIAL.contains(field) || PLAIN.containsKey(field);
    }

    private static Field field(String name) {
        Field f = PLAIN.get(name);
        if (f == null) throw new IllegalArgumentException("no field of a move is named " + name);
        return f;
    }

    private static <E extends Enum<E>> E of(Class<E> type, String word, String field) {
        return Json.word(type, word, field);
    }

    static boolean truth(JsonElement v) {
        return v.getAsJsonPrimitive().isBoolean() ? v.getAsBoolean() : v.getAsDouble() != 0;
    }

    /** One word, or a list of them. */
    static List<String> words(JsonElement v) {
        if (!v.isJsonArray()) return List.of(v.getAsString());
        List<String> out = new ArrayList<>();
        for (JsonElement e : v.getAsJsonArray()) out.add(e.getAsString());
        return List.copyOf(out);
    }

    Move(Draft d) {
        super(d);
        dice = d.dice;
        each = d.each;
        spread = d.spread;
        pairs = d.pairs;
        extra = d.extra;
        spin = d.spin;
        spinX = d.spinX;
        passes = d.passes;
        read = d.read;
        otherSide = d.otherSide;
        againstDie = d.againstDie;
        rings = d.rings;
        swell = d.swell;
        splash = d.splash;
        splashTo = d.splashTo;
        splashN = d.splashN;
        splashKw = d.splashKw;
        splashStatus = d.splashStatus;
        splashReacts = d.splashReacts;
        back = d.back;
        kwOn = d.kwOn;
        later = d.later;
        early = d.early;
        lasts = d.lasts;
        lastsX = d.lastsX;
        shock = d.shock;
        shockSide = d.shockSide;
        perch = d.perch;
        coil = d.coil;
        ground = d.ground;
        groundT = d.groundT;
        groundX = d.groundX;
        groundBoth = d.groundBoth;
        then = d.then;
        leaves = d.leaves;
        quick = d.quick;
        burst = d.burst;
        stead = d.stead;
        brand = d.brand;
        soak = d.soak;
        brave = d.brave;
        leftover = d.leftover;
        wander = d.wander;
        grow = d.grow;
        growMax = d.growMax;
        shareTo = d.shareTo;
        pip = d.pip;
        undo = d.undo;
        hold = d.hold;
        even = d.even;
        sears = d.sears;
        stance = d.stance;
        stanceT = d.stanceT;
        stanceX = d.stanceX;
        haven = d.haven;
        shutBy = d.shutBy;
        shut = d.shut;
        shutDice = d.shutDice;
        shutBand = d.shutBand;
        shutBeaten = d.shutBeaten;
        crash = d.crash;
        jeer = d.jeer;
        taunts = d.taunts;
        mark = d.mark;
        form = d.form;
        weapon = d.weapon;
        bare = d.bare;
        borrowed = d.borrowed;
        lender = d.lender;
        freeUse = d.freeUse;
        rows = d.rows;
        ev = d.ev;
        by = d.by;
    }

    @Override
    public boolean grown() {
        return true;
    }

    @Override
    public boolean readsBothSides() {
        return otherSide;
    }

    @Override
    public String label() {
        return form != null ? form : name;
    }

    @Override
    public String called() {
        return form == null && weapon != null ? weapon : label();
    }

    /** Which card or form gave it this field (the model's name of it), else {@code otherwise}. */
    String by(String field, String otherwise) {
        return by.getOrDefault(field, otherwise);
    }

    /** This move with something changed, for one use. */
    Move with(Consumer<Draft> change) {
        Draft d = new Draft(this);
        change.accept(d);
        return new Move(d);
    }

    private static final Map<Skill, Move> FULL = new ConcurrentHashMap<>();

    /** Any move with every field growth reads: itself, or today's skill with none of them set (kept: the same one each time). */
    public static Move full(Skill s) {
        return s instanceof Move m ? m : FULL.computeIfAbsent(s, x -> new Move(new Draft(x)));
    }

    /** A blow that is nobody's spell: one enemy, no status, with these fields. */
    static Move plain(Skill strike, String name, Consumer<Draft> fields) {
        Draft d = new Draft(strike);
        d.name = name;
        fields.accept(d);
        return new Move(d);
    }

    /**
     * The move at a share of its size, for the simulated player's sums. A count is read there as a plain blow of thirteen (its
     * mean, ten and a half, comes whatever the Armour).
     */
    public Move scaled(double share) {
        boolean count = read == Reads.COUNT;
        if (share == 1.0 && !count) return this;
        Map<Double, Move> m = at;
        if (m == null) at = m = new ConcurrentHashMap<>();
        return m.computeIfAbsent(share, x -> with(d -> {
            d.mult = mult * x * (count ? 13.0 : 1.0);
            d.read = count ? null : read;
        }));
    }

    /** The move as it comes again by itself: at a share, and bringing nothing of its own for later. */
    Move again(double share) {
        return with(d -> {
            d.mult = mult * share;
            d.extra = NONE;
            d.later = d.lasts = d.coil = 0;
            d.shock = 0.0;
            d.ground = null;
            d.leaves = null;
            d.stance = null;
            d.then = null;
        });
    }
}
