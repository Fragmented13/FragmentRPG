package dev.fragment.rpg.d20;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * What a class or a creature is before it has a level: its attribute weights, the numbers no level changes (Armour,
 * Ward, rank, Speed, Threat), and either a kit (a hero in {@code rpg/d20/classes.json}, or an ally: a creature in a
 * party seat) or a list of moves (an enemy in {@code rpg/d20/creatures.json}). A hero has a class power and a
 * reaction; a creature may have a trick.
 */
public final class UnitDef {
    public enum Seat { HERO, ALLY, ENEMY }

    /** An enemy's place in an encounter. */
    public enum Role { NORMAL, MINI, BOSS }

    public enum Rank {
        FRONT, BACK;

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
        GRIT("Grit"), ONRUSH("Onrush"), DRAW_DEEP("Draw Deep"), DAYBREAK("Daybreak");

        public final String label;

        Power(String label) {
            this.label = label;
        }
    }

    /** A class's reaction: it fires by itself. */
    public enum Reaction {
        STEP_IN("Step In"), PAYBACK("Payback"), AFTERGLOW("Afterglow"), VIGIL("Vigil");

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
        if (seat != Seat.HERO && (power != null || reaction != null)) throw new IllegalArgumentException(what + ": only a hero has a class power or a reaction");
        if (seat == Seat.ENEMY) {
            boolean always = false;
            for (Move mv : ai) always |= mv.when == When.ALWAYS;
            if (!always) throw new IllegalArgumentException(what + " needs a move it can always use (one without \"when\")");
        } else if (kit.isEmpty()) {
            throw new IllegalArgumentException(what + " has no kit");
        }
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

    /** The skills on the bar at a level, in the order learned, less any that a later skill has replaced. */
    public List<Skill> kitAt(int level) {
        List<Skill> out = new ArrayList<>();
        for (Learn l : kit) if (l.level <= level) out.add(l.skill);
        for (Map.Entry<Skill, Skill> e : drop.entrySet()) {
            if (out.contains(e.getKey()) && out.contains(e.getValue())) out.remove(e.getValue());
        }
        return out;
    }

    @Override
    public String toString() {
        return name;
    }
}
