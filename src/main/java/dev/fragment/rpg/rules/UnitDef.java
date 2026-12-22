package dev.fragment.rpg.rules;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * What a class or a creature is before it has a level: its attribute weights, the numbers no level changes (Armour,
 * Ward, rank, Speed, Threat), and either a kit (a hero in {@code rpg/classes.json}, or an ally: a creature in a
 * party seat) or a list of moves (an enemy in {@code rpg/creatures.json}). A hero has a class power and a
 * reaction; a creature may have a trick.
 */
public final class UnitDef {
    public enum Seat { HERO, ALLY, ENEMY }

    /** An enemy's place in an encounter. */
    public enum Role { NORMAL, MINI, BOSS }

    /** The two ranks a class or a creature has; and where a body is that stands in neither now ({@link Unit#stands}). */
    public enum Rank {
        FRONT, BACK,
        /** (GROWTH) A member who has run out of everyone's reach (Leap Behind). */
        AWAY,
        /** (FOES) A creature loose in the band's back rank; one under the ground, out of reach. Neither walks back as a thrown body does. */
        AMONG, UNDER;

        public final String word = name().toLowerCase(java.util.Locale.ROOT);
    }

    /**
     * When a move is on an enemy's list. ALWAYS; HURT: only while an ally is under Rules.HURT_BELOW of its health; ONCE:
     * once a fight; LATE: from stage Rules.VOLLEY_FROM; POUNCE: while the creature has its trick, with the weight
     * Rules.POUNCE in place of the file's.
     */
    public enum When { ALWAYS, HURT, ONCE, LATE, POUNCE }

    /** A hero's class power. GRIT and DRAW_DEEP are quick: they do not use the action. */
    public enum Power {
        GRIT("Grit"), ONRUSH("Onrush"), DRAW_DEEP("Draw Deep"), DAYBREAK("Daybreak"),
        /** The Ranger's (RANGER=1): quick, this turn's shot keeps the higher of two. Counted apart (Fight.Result.steadies). */
        STEADY("Steady"),
        /** The Skald's (SKALD=1): quick, her pool of Verses fills. Counted apart (Fight.Result.encores). */
        ENCORE("Encore");

        /** The four that the tallies, the saves and the simulator's tables count (the Ranger's Steady is counted apart). */
        public static final List<Power> COUNTED = List.of(GRIT, ONRUSH, DRAW_DEEP, DAYBREAK);

        public final String label;

        Power(String label) {
            this.label = label;
        }
    }

    /** A class's reaction: it fires by itself. */
    public enum Reaction {
        STEP_IN("Step In"), PAYBACK("Payback"), AFTERGLOW("Afterglow"), VIGIL("Vigil"),
        /** The Ranger's: a blow that leaves a foe under FOLLOW_AT of its health is answered with her Strike at it. */
        FOLLOW_SHOT("Follow Shot"),
        /** The Skald's: a party roll short by 1 to 4 spends a Verse, a d4 added. */
        REFRAIN("Refrain");

        public final String label;

        Reaction(String label) {
            this.label = label;
        }
    }

    /**
     * A creature's trick. WILD: two dice, the higher, on its attacks and on attacks on it. PACK: two dice, the higher,
     * while another of its side shares its rank (and, for an enemy, the Pounce). STANDS: brought to 0 it stands at 1
     * unless the blow was fire, light, a crit or a high die. BRITTLE: a blunt blow counts double. NUMBS: its Rend numbs.
     */
    public enum Trick { WILD, PACK, STANDS, BRITTLE, NUMBS }

    /**
     * A hero's style (the d20 tab, "What a hero carries: styles"): each class has two, and a hero changes into one of
     * its class's two once that style's deed is done, from Rules.STYLE_FROM, once a run ({@link Run#offer()}). The
     * deeds and the rules are in Fight and Dice, as the reference model has them.
     */
    public enum Style {
        FIRE("Fire Mage"), ICE("Ice Mage"), BERSERKER("Berserker"), CRUSADER("Crusader"), DAWN("Dawn Priest"),
        SEER("Seer"), WARDEN("Warden"), JUGGERNAUT("Juggernaut");

        /** The name it is shown by. */
        public final String label;
        /** The word the data files and a saved run use. */
        public final String word = name().toLowerCase(java.util.Locale.ROOT);

        Style(String label) {
            this.label = label;
        }
    }

    public static final class Learn {
        public final int level;
        public final Skill skill;

        Learn(int level, Skill skill) {
            this.level = level;
            this.skill = skill;
        }
    }

    public static final class Move {
        public final Skill skill;
        public final double weight;
        public final When when;

        Move(Skill skill, double weight, When when) {
            this.skill = skill;
            this.weight = weight;
            this.when = when;
        }
    }

    public final String name;
    public final Seat seat;
    /** Weights for Might, Mind, Agility, Vitality, Spirit, Luck. */
    public final int[] w;
    public final double threat;
    /** What a blade, a claw or an arrow rolls against, and what a spell rolls against. */
    public final int armour, ward;
    public final Rank rank;
    /** Added to the order roll. */
    public final int speed;
    /** The Signature; null for an ally or an enemy. */
    public final Skill sig;
    /** Skills in the order they are learned. */
    public final List<Learn> kit;
    /** A skill (the key) that takes another's place on the bar once both are known. */
    public final Map<Skill, Skill> drop;
    /**
     * What a hero of this class lets go when a level brings a skill past Rules.CARRY: the first of these it carries,
     * else the new one. What a hero met at a level outside a run carries, and the simulated player's pick.
     */
    public final List<Skill> letsGo;
    /** An enemy's weighted moves. */
    public final List<Move> ai;
    /** An enemy that heals: the simulated player hits it first. */
    public final boolean heals;
    public final boolean undead;
    public final Role role;
    /** The first stage of a run a normal enemy can be met at. */
    public final int fromStage;
    /** Null for none. */
    public final Power power;
    public final Reaction reaction;
    public final Trick trick;
    /**
     * (R2) The rule a class needs to be played ("RANGER": the Ranger, with Rules.RANGER 1), null for none; and the reach
     * of its Strike when it is not its own (the Ranger's is an arrow; the model's STRIKE_REACH), null for none.
     */
    public final String needs, strikeReach;
    /** The elements a creature is weak to and resists (E2, read with Rules.ELEMENTS); empty for none. */
    public final java.util.Set<Skill.Element> weak, resist;
    /** A hero class's two styles, in the model's order (the first is taken when both deeds are done); empty for none. */
    public final List<Style> styles;
    /** What each of its styles costs as a subclass (Rules.TRADES; the model's TRADE): empty for none. */
    public final Map<Style, Trade> trades;

    /**
     * A subclass's price (the model's TRADE entry): a skill it never learns (lose), one it learns at level 1 (early),
     * no reaction, no class power; its own modifiers from the run's start (mods); and those it carries on whoever
     * wears the style while Rules.TRADES is on (worn).
     */
    public record Trade(Skill lose, Skill early, boolean noReaction, boolean noPower, List<Mod> mods, List<Mod> worn) {
        static final Trade NONE = new Trade(null, null, false, false, List.of(), List.of());
    }

    /** The price of a style of this class; an empty one for none. */
    public Trade trade(Style st) {
        Trade t = st == null ? null : trades.get(st);
        return t != null ? t : Trade.NONE;
    }

    UnitDef(JsonObject o, Seat seat, Function<String, Skill> skills) {
        name = Json.str(o, "name", null);
        if (name == null || name.isEmpty()) throw new IllegalArgumentException("a unit has no name: " + o);
        String what = name;
        this.seat = seat;
        if (!Json.has(o, "w")) throw new IllegalArgumentException(what + " has no attribute weights (w)");
        w = Json.wholes(o.get("w"), what + ": w");
        int tot = 0;
        for (int x : w) {
            if (x < 0) throw new IllegalArgumentException(what + ": a weight is negative");
            tot += x;
        }
        if (w.length != 6 || tot == 0) throw new IllegalArgumentException(what + ": w must be six weights that are not all 0");
        threat = Json.num(o, "threat", 1.0);
        for (String key : new String[]{"armour", "ward", "rank", "speed"}) {
            if (!Json.has(o, key)) throw new IllegalArgumentException(what + " has no " + key);
        }
        armour = Json.whole(o, "armour", 0);
        ward = Json.whole(o, "ward", 0);
        rank = Json.word(Rank.class, Json.str(o, "rank", null), what + ": rank");
        if (rank != Rank.FRONT && rank != Rank.BACK) throw new IllegalArgumentException(what + ": nobody's own rank is " + rank.word);
        speed = Json.whole(o, "speed", 0);
        sig = Json.has(o, "sig") ? skills.apply(Json.str(o, "sig", null)) : null;
        List<Learn> k = new ArrayList<>();
        if (Json.has(o, "kit")) {
            for (JsonElement e : o.getAsJsonArray("kit")) {
                JsonObject l = e.getAsJsonObject();
                k.add(new Learn(Json.whole(l, "level", 1), skills.apply(Json.str(l, "skill", null))));
            }
        }
        kit = List.copyOf(k);
        Map<Skill, Skill> d = new LinkedHashMap<>();
        if (Json.has(o, "drop")) {
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("drop").entrySet()) {
                d.put(skills.apply(e.getKey()), skills.apply(e.getValue().getAsString()));
            }
        }
        drop = java.util.Collections.unmodifiableMap(d);
        List<Skill> go = new ArrayList<>();
        if (Json.has(o, "letsGo")) for (JsonElement e : o.getAsJsonArray("letsGo")) go.add(skills.apply(e.getAsString()));
        letsGo = List.copyOf(go);
        List<Move> m = new ArrayList<>();
        if (Json.has(o, "ai")) {
            for (JsonElement e : o.getAsJsonArray("ai")) {
                JsonObject mv = e.getAsJsonObject();
                Skill s = skills.apply(Json.str(mv, "move", null));
                double weight = Json.num(mv, "weight", 1.0);
                if (!(weight > 0)) throw new IllegalArgumentException(what + ": the move " + s.name + " needs a weight above 0");
                m.add(new Move(s, weight, Json.has(mv, "when") ? Json.word(When.class, Json.str(mv, "when", null), what + ": when") : When.ALWAYS));
            }
        }
        ai = List.copyOf(m);
        heals = Json.flag(o, "heals", false);
        undead = Json.flag(o, "undead", false);
        role = Json.word(Role.class, Json.str(o, "role", "normal"), what + ": role");
        fromStage = Json.whole(o, "fromStage", 1);
        power = label(Power.values(), Json.str(o, "power", null), what + ": power");
        reaction = label(Reaction.values(), Json.str(o, "reaction", null), what + ": reaction");
        trick = Json.has(o, "trick") ? Json.word(Trick.class, Json.str(o, "trick", null), what + ": trick") : null;
        needs = Json.str(o, "needs", null);
        strikeReach = Json.str(o, "strikeReach", null);
        weak = elements(o, "weak", what);
        resist = elements(o, "resist", what);
        List<Style> st = new ArrayList<>();
        if (Json.has(o, "styles")) for (JsonElement e : o.getAsJsonArray("styles")) st.add(Json.word(Style.class, e.getAsString(), what + ": styles"));
        styles = List.copyOf(st);
        Map<Style, Trade> tr = new java.util.EnumMap<>(Style.class);
        if (Json.has(o, "trades")) {
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("trades").entrySet()) {
                Style s = Json.word(Style.class, e.getKey(), what + ": trades");
                if (!styles.contains(s)) throw new IllegalArgumentException(what + ": a price for the style " + e.getKey() + ", which it does not have");
                JsonObject t = e.getValue().getAsJsonObject();
                tr.put(s, new Trade(Json.has(t, "lose") ? skills.apply(Json.str(t, "lose", null)) : null,
                        Json.has(t, "early") ? skills.apply(Json.str(t, "early", null)) : null,
                        Json.flag(t, "noReaction", false), Json.flag(t, "noPower", false), mods(t, "mods", what), mods(t, "worn", what)));
            }
        }
        trades = java.util.Collections.unmodifiableMap(tr);
        if (seat != Seat.HERO && !styles.isEmpty()) throw new IllegalArgumentException(what + ": only a hero class has styles");
        if (seat != Seat.HERO && (power != null || reaction != null)) throw new IllegalArgumentException(what + ": only a hero has a class power or a reaction");
        for (Skill s : letsGo) {
            boolean known = false;
            for (Learn l : kit) known |= l.skill == s;
            if (!known || s.strike) throw new IllegalArgumentException(what + ": letsGo names " + s.name + ", which is not a skill of its kit to let go");
        }
        if (seat == Seat.ENEMY) {
            boolean always = false;
            for (Move mv : ai) always |= mv.when == When.ALWAYS;
            if (!always) throw new IllegalArgumentException(what + " needs a move it can always use (one without \"when\")");
        } else if (kit.isEmpty()) {
            throw new IllegalArgumentException(what + " has no kit");
        }
    }

    /** (FOES) One of the lands' creatures: its numbers as their file has them, and every move it may show, of its own rhythm. */
    public static UnitDef creature(JsonObject x, List<Skill> moves) {
        JsonObject o = new JsonObject();
        for (String key : List.of("name", "w", "armour", "ward", "rank", "speed", "weak", "resist", "undead")) if (Json.has(x, key)) o.add(key, x.get(key));
        com.google.gson.JsonArray ai = new com.google.gson.JsonArray();
        Map<String, Skill> by = new java.util.HashMap<>();
        for (Skill s : moves) {
            JsonObject m = new JsonObject();
            m.addProperty("move", s.name);
            ai.add(m);
            by.put(s.name, s);
        }
        o.add("ai", ai);
        return new UnitDef(o, Seat.ENEMY, by::get);
    }

    /** A list of modifiers as the data writes them: {"key": K, "add" | "mul" | "set": x}. */
    private static List<Mod> mods(JsonObject o, String key, String what) {
        List<Mod> out = new ArrayList<>();
        if (!Json.has(o, key)) return out;
        for (JsonElement e : o.getAsJsonArray(key)) {
            JsonObject m = e.getAsJsonObject();
            String k = Json.str(m, "key", null);
            if (k == null) throw new IllegalArgumentException(what + ": a modifier with no key");
            if (Json.has(m, "add")) out.add(Mod.add(k, Json.num(m, "add", 0)));
            else if (Json.has(m, "mul")) out.add(Mod.mul(k, Json.num(m, "mul", 1)));
            else if (Json.has(m, "set")) out.add(Mod.set(k, Json.num(m, "set", 0)));
            else throw new IllegalArgumentException(what + ": the modifier of " + k + " neither adds, multiplies nor sets");
        }
        return List.copyOf(out);
    }

    /**
     * This class as the subclass of a style with its price (the model's template(name, style) under TRADES): its kit
     * without the skill it gives up and with any it learns early (at level 1, the kit then in order of level), and with
     * no reaction or class power where the price takes it. The same class where the style has no kit or reaction price.
     */
    public UnitDef priced(Style st) {
        Trade t = trade(st);
        if (t.lose == null && t.early == null && !t.noReaction && !t.noPower) return this;
        return new UnitDef(this, t);
    }

    private UnitDef(UnitDef c, Trade t) {
        name = c.name;
        seat = c.seat;
        w = c.w;
        threat = c.threat;
        armour = c.armour;
        ward = c.ward;
        rank = c.rank;
        speed = c.speed;
        sig = c.sig;
        List<Learn> k = new ArrayList<>();
        for (Learn l : c.kit) if (l.skill != t.lose) k.add(l.skill == t.early ? new Learn(1, l.skill) : l);
        k.sort(java.util.Comparator.comparingInt(l -> l.level));        // stable, as Python's sorted
        kit = List.copyOf(k);
        drop = c.drop;
        letsGo = c.letsGo;
        ai = c.ai;
        heals = c.heals;
        undead = c.undead;
        role = c.role;
        fromStage = c.fromStage;
        power = t.noPower ? null : c.power;
        reaction = t.noReaction ? null : c.reaction;
        trick = c.trick;
        needs = c.needs;
        strikeReach = c.strikeReach;
        weak = c.weak;
        resist = c.resist;
        styles = c.styles;
        trades = c.trades;
    }

    /**
     * (S4) This class as the rules play it: with Rules.JEER_FIRST 0 the Skald's kit is S1's, Jeer and War Chant in each
     * other's places (War Chant at level 1, Jeer at 3 and let go at 9; the model's SKALD_T1 and lets_go). Itself otherwise.
     */
    public UnitDef played(Rules k) {
        if (k.JEER_FIRST != 0 || !"SKALD".equals(needs)) return this;
        Skill a = null, b = null;
        for (Learn l : kit) {
            if (l.skill.name.equals("Jeer")) a = l.skill;
            if (l.skill.name.equals("War Chant")) b = l.skill;
        }
        if (a == null || b == null) return this;
        return new UnitDef(this, a, b);
    }

    /** (S4) A copy with skills a and b in each other's places in the kit and in what it lets go. */
    private UnitDef(UnitDef c, Skill a, Skill b) {
        name = c.name;
        seat = c.seat;
        w = c.w;
        threat = c.threat;
        armour = c.armour;
        ward = c.ward;
        rank = c.rank;
        speed = c.speed;
        sig = c.sig;
        List<Learn> k = new ArrayList<>();
        for (Learn l : c.kit) k.add(new Learn(l.level, l.skill == a ? b : l.skill == b ? a : l.skill));
        kit = List.copyOf(k);
        drop = c.drop;
        List<Skill> go = new ArrayList<>();
        for (Skill s : c.letsGo) go.add(s == a ? b : s == b ? a : s);
        letsGo = List.copyOf(go);
        ai = c.ai;
        heals = c.heals;
        undead = c.undead;
        role = c.role;
        fromStage = c.fromStage;
        power = c.power;
        reaction = c.reaction;
        trick = c.trick;
        needs = c.needs;
        strikeReach = c.strikeReach;
        weak = c.weak;
        resist = c.resist;
        styles = c.styles;
        trades = c.trades;
    }

    /** The constant with this label ("Draw Deep"); null for no word; an error that lists the labels for an unknown one. */
    private static <E extends Enum<E>> E label(E[] all, String s, String what) {
        if (s == null) return null;
        StringBuilder names = new StringBuilder();
        for (E e : all) {
            String l = e instanceof Power p ? p.label : ((Reaction) e).label;
            if (l.equalsIgnoreCase(s)) return e;
            names.append(names.length() == 0 ? "" : ", ").append(l);
        }
        throw new IllegalArgumentException(what + " is \"" + s + "\"; it can be: " + names);
    }

    /** The skills known at a level, in the order learned, less any that a later skill has replaced. */
    public List<Skill> kitAt(int level) {
        List<Skill> out = new ArrayList<>();
        for (Learn l : kit) if (l.level <= level) out.add(l.skill);
        for (Map.Entry<Skill, Skill> e : drop.entrySet()) {
            if (out.contains(e.getKey()) && out.contains(e.getValue())) out.remove(e.getValue());
        }
        return out;
    }

    /** The skills first known after level from, up to level to, in the order learned. */
    public List<Skill> learned(int from, int to) {
        List<Skill> before = kitAt(from), out = new ArrayList<>();
        for (Skill s : kitAt(to)) if (!before.contains(s)) out.add(s);
        return out;
    }

    /**
     * What this class lets go when it carries these skills and has learned one more: the first of {@link #letsGo} it
     * carries (never the Strike) or has just learned, else the one just learned.
     */
    public Skill letGo(List<Skill> carried, Skill learned) {
        for (Skill s : letsGo) if (s == learned || (!s.strike && carried.contains(s))) return s;
        return learned;
    }

    /**
     * The bar of a hero of this class met at a level outside a run, its Strike first: the skills learned a level at a
     * time, and once it carries {@code carry} beside its Strike, each new one in the place of what {@link #letGo} lets
     * go (rules_d20.carried). 0: every skill known at the level.
     */
    public List<Skill> carriedAt(int level, int carry) {
        if (carry <= 0) return kitAt(level);
        List<Skill> out = new ArrayList<>();
        for (int lv = 1; lv <= level; lv++) {
            List<Skill> now = kitAt(lv);
            out.removeIf(s -> !now.contains(s));
            for (Skill s : learned(lv - 1, lv)) carry(out, s, letGo(out, s), carry);
        }
        return out;
    }

    /**
     * One skill learned onto a bar: added while the bar carries fewer than {@code carry} beside its Strike, else in the
     * place of {@code gone} (nothing changes when the one let go is the one learned).
     */
    public static void carry(List<Skill> bar, Skill learned, Skill gone, int carry) {
        int beside = 0;
        for (Skill s : bar) if (!s.strike) beside++;
        if (carry <= 0 || beside < carry) {
            bar.add(learned);
            return;
        }
        int at = bar.indexOf(gone);
        if (gone != learned && at >= 0) bar.set(at, learned);
    }

    @Override
    public String toString() {
        return name;
    }

    private static java.util.Set<Skill.Element> elements(JsonObject o, String key, String what) {
        java.util.Set<Skill.Element> out = java.util.EnumSet.noneOf(Skill.Element.class);
        if (Json.has(o, key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(Json.word(Skill.Element.class, e.getAsString(), what + ": " + key));
        return java.util.Collections.unmodifiableSet(out);
    }
}
