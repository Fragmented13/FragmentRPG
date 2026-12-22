package dev.fragment.rpg.rules.foes;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * The enemies of three lands as {@code rpg/foes.json} has them (a copy of the model's {@code rules/content/foes.json}): the creatures, their
 * moves, the rooms they stand in and the lines a fight tells of them. It is refused whole if it names anything the rules do not know. It never
 * changes: a number set for a measurement ({@link #with}) makes another.
 */
public final class Foes {
    public static final String FILE = "rpg/foes.json";
    /** The letters of a text at the most; how many enemies stand at once: what would join a full side does not come. */
    public static final int LONG = 150, MOST = 5;
    private static final List<String> DAYS = List.of("1", "2", "3", "mini", "boss");

    /**
     * One creature. old: one of today's, whose numbers and moves are today's; trick: null for none of these (today's may keep the one they
     * have); hp, dmg: beside a plain enemy's; enrage: at or under this share of health it acts twice, NaN: as its kind does; only: it stands
     * in no room, it joins; rooted: nothing moves it from its rank; moves: what it may show, by name (null: today's own list); other: what it
     * does while another of its side winds up a told blow and it would show one too; text, then (a
     * boss's second half), spread (in the place of text with Rules.AIM_SPREAD), more (the small print): what a player reads, null for none; n: its trick's own numbers; def: its numbers as
     * today's rules read them (null for one of today's).
     */
    public record Creature(String name, int land, Trick trick, boolean old, boolean only, boolean rooted, double hp, double dmg, double enrage, List<String> moves, String other,
                           String text, String then, String spread, String more, Map<String, double[]> n, UnitDef def) {
        /** One of its trick's own numbers. */
        double num(String key) {
            return n.get(key)[0];
        }

        /** One of them that counts something. */
        int count(String key) {
            return (int) num(key);
        }

        /** The Golem's: what a blow does at this heat. */
        double heat(int step) {
            return n.get("heat")[step];
        }
    }

    /** Creatures that stand together: question is what it asks of a player, for us and not for him; day: 1 to 3, mini or boss. */
    public record Room(String id, int land, String day, List<String> foes, String question, double weight) { }

    private final Map<String, Creature> creatures;
    private final Map<String, Act> moves;
    private final List<Room> rooms;
    private final Map<String, String> say, over;

    private static final class Jar {
        static final Foes FOES = read();

        private static Foes read() {
            try (InputStream in = Foes.class.getClassLoader().getResourceAsStream(FILE)) {
                if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
                return of(new InputStreamReader(in, StandardCharsets.UTF_8), RulesData.defaults());
            } catch (java.io.IOException e) {
                throw new IllegalStateException("cannot read " + FILE, e);
            }
        }
    }

    /** The jar's own. */
    public static Foes defaults() {
        return Jar.FOES;
    }

    /** Reads a file, and refuses it whole with everything that is wrong. */
    public static Foes of(Reader r, RulesData data) {
        JsonObject o = JsonParser.parseReader(r).getAsJsonObject();
        List<String> err = errors(o, data);
        if (!err.isEmpty()) throw new IllegalArgumentException(FILE + " is not what the rules can play: " + String.join("; ", err.subList(0, Math.min(40, err.size()))));
        return new Foes(o, data);
    }

    private Foes(JsonObject o, RulesData data) {
        Map<String, Act> ms = new LinkedHashMap<>();
        for (JsonElement e : o.getAsJsonArray("moves")) {
            Act a = Act.read(e.getAsJsonObject(), data.strike());
            ms.put(a.name, a);
        }
        moves = Collections.unmodifiableMap(ms);
        Map<String, Creature> cs = new LinkedHashMap<>();
        for (JsonElement e : o.getAsJsonArray("creatures")) {
            JsonObject x = e.getAsJsonObject();
            String name = x.get("name").getAsString();
            boolean old = flag(x, "old");
            Map<String, double[]> n = new LinkedHashMap<>();
            if (x.has("n")) for (Map.Entry<String, JsonElement> v : x.getAsJsonObject("n").entrySet()) n.put(v.getKey(), numbers(v.getValue()));
            List<String> own = x.has("moves") ? strings(x.getAsJsonArray("moves")) : null;
            List<Skill> shows = new ArrayList<>();
            if (own != null) for (String m : own) shows.add(skill(m, data));
            cs.put(name, new Creature(name, x.get("land").getAsInt(), x.has("trick") ? Trick.of(x.get("trick").getAsString()) : null, old, flag(x, "only"), flag(x, "rooted"),
                    num(x, "hp", 1.0), num(x, "dmg", 1.0), num(x, "enrage", Double.NaN), own, str(x, "else"), str(x, "text"), str(x, "then"), str(x, "spread"), str(x, "more"),
                    Collections.unmodifiableMap(n), old ? null : UnitDef.creature(x, shows)));
        }
        creatures = Collections.unmodifiableMap(cs);
        List<Room> rs = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("rooms")) {
            JsonObject x = e.getAsJsonObject();
            rs.add(new Room(x.get("id").getAsString(), x.get("land").getAsInt(), x.get("day").getAsString(), strings(x.getAsJsonArray("foes")), str(x, "q"), num(x, "w", 1.0)));
        }
        rooms = List.copyOf(rs);
        say = words(o.getAsJsonObject("say"));
        over = words(o.getAsJsonObject("over"));
    }

    private Foes(Foes f, Map<String, Creature> creatures, Map<String, Act> moves) {
        this.creatures = Collections.unmodifiableMap(creatures);
        this.moves = Collections.unmodifiableMap(moves);
        rooms = f.rooms;
        say = f.say;
        over = f.over;
    }

    /** These with one number changed, by the model's name for it: "FO.Goblin_Mace.hp", "FO.Goblin_Mace.n.own", "FM.Great_Mace.mult". */
    public Foes with(String key, double to) {
        String[] w = key.split("\\.");
        if (w.length < 3) throw new IllegalArgumentException("no rule is named " + key);
        String name = w[1].replace('_', ' '), field = w[w.length - 1];
        Map<String, Creature> cs = new LinkedHashMap<>(creatures);
        Map<String, Act> ms = new LinkedHashMap<>(moves);
        if (w[0].equals("FM")) {
            ms.put(name, move(name).with(field, to));
            return new Foes(this, cs, ms);
        }
        Creature c = creature(name);
        if (c == null) throw new IllegalArgumentException("no creature is named " + name);
        double hp = c.hp, dmg = c.dmg, enrage = c.enrage;
        Map<String, double[]> n = new LinkedHashMap<>(c.n);
        if (w[2].equals("n")) n.put(field, new double[]{to});
        else if (field.equals("hp")) hp = to;
        else if (field.equals("dmg")) dmg = to;
        else if (field.equals("enrage")) enrage = to;
        else throw new IllegalArgumentException("no number of a creature is named " + field);
        cs.put(name, new Creature(c.name, c.land, c.trick, c.old, c.only, c.rooted, hp, dmg, enrage, c.moves, c.other, c.text, c.then, c.spread, c.more, Collections.unmodifiableMap(n), c.def));
        return new Foes(this, cs, ms);
    }

    // ================================================================================= what is read

    /** The creature of this name, one of today's among them; null for one the lands do not know. */
    public Creature creature(String name) {
        return creatures.get(name);
    }

    public Collection<Creature> creatures() {
        return creatures.values();
    }

    /** One of the lands' own moves, or null. */
    Act act(String name) {
        return moves.get(name);
    }

    public Act move(String name) {
        Act a = moves.get(name);
        if (a == null) throw new IllegalArgumentException("no move of the lands' creatures is named \"" + name + "\"");
        return a;
    }

    public Collection<Act> moves() {
        return moves.values();
    }

    public List<Room> rooms() {
        return rooms;
    }

    /** The log's line of an event, its places still open. */
    String say(Tricked.What what) {
        return say.get(what.key);
    }

    /** The word that stands over a body for a moment as an event happens ({n}, {m} still open); empty where the picture says it. */
    public String over(Tricked.What what) {
        return over.get(what.key);
    }

    // ================================================================================= rooms

    /** Which of its land's rooms a stage has: the boss's, the mini-boss's, or those of its day (the journey says it; else by its place). */
    static String dayOf(Stage st) {
        if (st.kind != Stage.Kind.NORMAL) return st.kind.word;
        return String.valueOf(st.day() != 0 ? st.day() : st.pos <= 3 ? 1 : st.pos <= 6 ? 2 : 3);
    }

    /**
     * The enemies of a stage: one of its land's and day's rooms, by weight, not one already met (met: the run's list of ids, to which it is
     * added) while another is left. One pick.
     */
    public List<Unit> encounter(Rules k, RulesData data, Stage st, Rng rng, double heroes, List<String> met) {
        List<Room> pool = new ArrayList<>(), left = new ArrayList<>();
        for (Room r : rooms) if (r.land == st.act && r.day.equals(dayOf(st))) pool.add(r);
        for (Room r : pool) if (met == null || !met.contains(r.id)) left.add(r);
        if (left.isEmpty()) left = pool;
        double[] w = new double[left.size()];
        for (int i = 0; i < w.length; i++) w[i] = left.get(i).weight;
        Room r = left.get(rng.pick(w, w.length));
        if (met != null) met.add(r.id);
        return stand(k, data, r.foes, st, heroes);
    }

    /** These creatures as that stage makes them: the first is its mini-boss or boss, if it has one. */
    public static List<Unit> stand(Rules k, RulesData data, List<String> names, Stage st, double heroes) {
        List<Unit> out = new ArrayList<>();
        Rules.EnemyKind big = st.kind == Stage.Kind.MINI ? k.MINIBOSS : st.kind == Stage.Kind.BOSS ? k.BOSS : null;
        for (String n : names) out.add(Unit.enemy(k, data.enemy(n), st, big != null && out.isEmpty() ? big : k.NORMAL, big != null && out.isEmpty(), heroes));
        return out;
    }

    // ================================================================================= the checker

    private static final Set<String> OWN = Set.of("name", "land", "trick", "moves", "else", "text", "then", "spread", "more", "old", "only", "w", "resolve", "armour", "ward", "rank", "speed",
            "hp", "dmg", "weak", "resist", "undead", "rooted", "enrage", "n"), NUMBERS = Set.of("w", "resolve", "armour", "ward", "rank", "speed", "hp", "dmg"),
            FIELDS = Set.of("id", "kind", "stat", "mult", "target", "reach", "element", "area", "leap", "omen", "wind", "brace", "kw", "turns", "firm", "close"),
            ELEMENTS = Set.of("fire", "ice", "earth", "storm", "light"), PLACES = Set.of("u", "v", "n", "k", "m");
    private static final Pattern OPEN = Pattern.compile("\\{(.*?)}");

    /** Everything in the file the rules do not know: a trick, a field, a move's kind, a room's creature or day. */
    static List<String> errors(JsonObject o, RulesData data) {
        List<String> err = new ArrayList<>();
        Set<String> names = new HashSet<>(), today = new HashSet<>();
        for (UnitDef d : data.enemies()) today.add(d.name);
        names.addAll(today);
        for (JsonElement e : o.getAsJsonArray("creatures")) {
            JsonObject x = e.getAsJsonObject();
            String at = str(x, "name");
            boolean old = flag(x, "old");
            for (String key : x.keySet()) if (!OWN.contains(key)) err.add(at + ": " + key);
            if (x.has("trick") ? Trick.of(x.get("trick").getAsString()) == null : !old) err.add(at + ": trick " + str(x, "trick"));
            if (old != today.contains(at)) err.add(at + ": old is for today's creatures alone");
            if (!old) for (String key : NUMBERS) if (!x.has(key)) err.add(at + ": numbers missing");
            for (String key : List.of("text", "then", "more", "spread")) {
                String line = x.has(key) ? x.get(key).getAsString() : key.equals("text") ? "" : "-";
                if (line.isEmpty() || line.length() > LONG) err.add(at + ": " + key + " has " + line.length() + " letters, 1 to " + LONG + " can be read");
                for (String w : open(line)) if (!w.equals("dish") && !(x.has("n") && x.getAsJsonObject("n").has(w))) err.add(at + ": " + key + " asks for " + w);
            }
            for (String key : List.of("weak", "resist")) if (x.has(key)) for (String w : strings(x.getAsJsonArray(key))) if (!ELEMENTS.contains(w)) err.add(at + ": element " + w);
            names.add(at);
        }
        Set<String> whose = new HashSet<>();
        for (JsonElement e : o.getAsJsonArray("creatures")) if (e.getAsJsonObject().has("moves")) whose.addAll(strings(e.getAsJsonObject().getAsJsonArray("moves")));
        Set<String> ids = new HashSet<>();
        for (JsonElement e : o.getAsJsonArray("moves")) {
            JsonObject x = e.getAsJsonObject();
            String id = str(x, "id");
            boolean kind = !x.has("kind");
            for (Act.Doing d : Act.Doing.values()) kind |= d.id.equals(str(x, "kind"));
            if (!FIELDS.containsAll(x.keySet()) || !kind || ids.contains(id) || data.has(id)) err.add("move " + x);
            if (!whose.contains(id)) err.add("nobody has the move " + id);
            ids.add(id);
        }
        for (String m : whose) if (!ids.contains(m) && !data.has(m)) err.add("no move " + m);
        Set<String> warned = new HashSet<>(Set.of("Burrow"));
        for (JsonElement e : o.getAsJsonArray("moves")) if (flag(e.getAsJsonObject(), "omen")) warned.add(str(e.getAsJsonObject(), "id"));
        for (String m : whose) if (data.has(m) && data.skill(m).omen) warned.add(m);
        for (JsonElement e : o.getAsJsonArray("creatures")) {           // what it does while another of its side winds up a told blow
            JsonObject x = e.getAsJsonObject();
            List<String> own = x.has("moves") ? strings(x.getAsJsonArray("moves")) : List.of();
            String other = str(x, "else");
            if (own.stream().anyMatch(warned::contains) != (other != null) || other != null && (!own.contains(other) || warned.contains(other))) err.add(str(x, "name") + ": else " + other);
        }
        Set<String> seen = new HashSet<>(), days = new HashSet<>();
        for (JsonElement e : o.getAsJsonArray("rooms")) {
            JsonObject x = e.getAsJsonObject();
            String id = str(x, "id");
            int land = x.get("land").getAsInt();
            if (!seen.add(id) || !DAYS.contains(str(x, "day")) || land < 1 || land > 3 || str(x, "q") == null) err.add("room " + x);
            List<String> foes = strings(x.getAsJsonArray("foes"));
            for (String n : foes) if (!names.contains(n)) err.add("room " + id + ": " + n);
            if (foes.size() > MOST) err.add("room " + id + ": " + MOST + " stand at most");
            days.add(land + " " + str(x, "day"));
        }
        JsonObject say = o.getAsJsonObject("say"), over = o.getAsJsonObject("over");
        for (String key : say.keySet()) for (String w : open(say.get(key).getAsString() + (over.has(key) ? over.get(key).getAsString() : ""))) if (!PLACES.contains(w)) err.add("say " + key + ": " + w);
        boolean told = say.keySet().equals(over.keySet());
        for (Map.Entry<String, JsonElement> x : over.entrySet()) told &= x.getValue().getAsString().length() <= 22;
        if (!told) err.add("say and over differ, or a word of more than 22 letters");
        for (Tricked.What w : Tricked.What.values()) if (!say.has(w.key)) err.add("say has no line for " + w.key);
        if (say.size() != Tricked.What.values().length) err.add("say has a line for what never happens");
        for (int land = 1; land <= 3; land++) for (String d : DAYS) if (!days.contains(land + " " + d)) err.add("land " + land + " has no room for day " + d);
        return err;
    }

    private static List<String> open(String line) {
        List<String> out = new ArrayList<>();
        Matcher m = OPEN.matcher(line);
        while (m.find()) out.add(m.group(1));
        return out;
    }

    // ================================================================================= reading the file

    private static boolean flag(JsonObject o, String key) {
        return o.has(key) && o.get(key).getAsBoolean();
    }

    private static String str(JsonObject o, String key) {
        return o.has(key) && !o.get(key).isJsonNull() ? o.get(key).getAsString() : null;
    }

    private static double num(JsonObject o, String key, double none) {
        return o.has(key) ? o.get(key).getAsDouble() : none;
    }

    private static double[] numbers(JsonElement e) {
        if (!e.isJsonArray()) return new double[]{e.getAsDouble()};
        double[] out = new double[e.getAsJsonArray().size()];
        for (int i = 0; i < out.length; i++) out[i] = e.getAsJsonArray().get(i).getAsDouble();
        return out;
    }

    private static List<String> strings(JsonArray a) {
        List<String> out = new ArrayList<>();
        for (JsonElement e : a) out.add(e.getAsString());
        return List.copyOf(out);
    }

    private static Map<String, String> words(JsonObject o) {
        Map<String, String> out = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : o.entrySet()) out.put(e.getKey(), e.getValue().getAsString());
        return Collections.unmodifiableMap(out);
    }

    /** The move of this name, one of the lands' or one of today's. */
    Skill skill(String name, RulesData data) {
        Act a = moves.get(name);
        return a != null ? a : data.skill(name);
    }
}
