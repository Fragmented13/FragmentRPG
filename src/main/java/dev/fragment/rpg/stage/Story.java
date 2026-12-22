package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What the story says (rpg/story.json, written by tools/story_rpg.py): the keeper's lines by what they answer, the ten
 * heroes with a line of their own and their barks, how often each may be said, and the talks at the fire. {@link Voice} is
 * who says them.
 */
public final class Story {
    public static final String FILE = "rpg/story.json";

    /** One line, its id (kept between runs, so it is not said again too soon) and what must hold for it. */
    public record Line(String id, String text, List<Cond> when) {
        boolean holds(Facts f) {
            for (Cond c : when) if (!c.holds(f)) return false;
            return true;
        }
    }

    /** hero=Nell, wins>=3, dice=0, ned: a name, how it is held against the value, the value. */
    public record Cond(String key, char op, String value) {
        static Cond of(String s) {
            for (String op : new String[]{">=", "<=", "="}) {
                int i = s.indexOf(op);
                if (i > 0) return new Cond(s.substring(0, i), op.charAt(0), s.substring(i + op.length()));
            }
            return new Cond(s, '?', "");
        }

        boolean holds(Facts f) {
            if (key.equals("hero")) return f.heroes.contains(value);
            Integer n = f.numbers.get(key);
            return switch (op) {
                case '?' -> n != null && n != 0;
                case '=' -> n != null && n == Integer.parseInt(value);
                case '>' -> n != null && n >= Integer.parseInt(value);
                default -> n != null && n <= Integer.parseInt(value);
            };
        }
    }

    /** What is true as a line is looked for: whom it is about, and counts by name (wins, dice, stage, lost_here). */
    public static final class Facts {
        final List<String> heroes = new ArrayList<>();
        final Map<String, Integer> numbers = new LinkedHashMap<>();

        public Facts about(String hero) {
            if (hero != null) heroes.add(hero);
            return this;
        }

        public Facts about(Collection<String> all) {
            heroes.addAll(all);
            return this;
        }

        public Facts set(String key, int n) {
            numbers.put(key, n);
            return this;
        }
    }

    /** What may be answered, and how: 8 and 9 are said as soon as the one speaking is done; the chance in 100; at most so often a run; seconds between two. */
    public record Rule(int prio, int chance, int run, int rest) { }

    /** Everything a voice may say to one thing. */
    public record Lines(Rule rule, List<Line> lines) { }

    /**
     * One of the ten: their class, pronoun, what they lost, the line that says who they are, their colour, what they do at the gate before they are
     * met and which way they look (a clip of heroes.json; you, road, aside, away), their barks by what they answer.
     */
    public record Hero(String name, String cls, String pronoun, String lost, String line, String colour, List<String> waits, Map<String, List<Line>> barks) { }

    /** One line of a talk: who says it, and what. */
    public record Speech(String who, String text) { }

    /**
     * A talk at the fire. who: the heroes it is between (the keeper's name for one of his); first: the one two strangers have; end: the one at
     * the shelf; acts: the lands it may come in (none: any); likes: what of the day makes it likelier ("fell:Hester"); ifThere: said besides if
     * that third hero sits there too.
     */
    public record Talk(String id, List<String> who, boolean first, boolean end, List<Integer> acts, List<String> likes, List<Speech> lines, List<Speech> ifThere) { }

    /**
     * The numbers of the speaker: rpg/story.json "voice". Times in ms. speaker: from the start of one line to the start of the next by the same
     * one, at least; quiet: after any line; soon: before one that must be said.
     */
    public record Pace(int speaker, int quiet, int soon, int read, int letter, int idle, Map<String, int[]> fight) { }

    public final Pace pace;
    /** The keeper's name, the one he has once it is found, his colour. */
    public final String keeper, found, colour;
    private final Map<String, Lines> told = new LinkedHashMap<>();
    private final Map<String, Rule> barks = new LinkedHashMap<>();
    private final Map<String, Hero> heroes = new LinkedHashMap<>();
    private final List<Talk> talks = new ArrayList<>();

    Story(JsonObject o) {
        JsonObject v = o.getAsJsonObject("voice");
        Map<String, int[]> fight = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : v.getAsJsonObject("fight").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            fight.put(e.getKey(), new int[]{a.get(0).getAsInt(), a.get(1).getAsInt()});
        }
        pace = new Pace(v.get("speaker").getAsInt(), v.get("quiet").getAsInt(), v.get("soon").getAsInt(), v.get("read").getAsInt(), v.get("letter").getAsInt(), v.get("idle").getAsInt(), fight);
        JsonObject k = o.getAsJsonObject("keeper");
        keeper = k.get("name").getAsString();
        found = k.get("found").getAsString();
        colour = k.get("colour").getAsString();
        for (Map.Entry<String, JsonElement> e : k.getAsJsonObject("says").entrySet()) {
            JsonObject t = e.getValue().getAsJsonObject();
            told.put(e.getKey(), new Lines(rule(t.getAsJsonArray("rule")), lines(keeper, e.getKey(), t.getAsJsonArray("lines"))));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("barks").entrySet()) barks.put(e.getKey(), rule(e.getValue().getAsJsonArray()));
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("heroes").entrySet()) {
            JsonObject h = e.getValue().getAsJsonObject();
            Map<String, List<Line>> by = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> b : h.getAsJsonObject("barks").entrySet()) by.put(b.getKey(), lines(e.getKey(), b.getKey(), b.getValue().getAsJsonArray()));
            heroes.put(e.getKey(), new Hero(e.getKey(), h.get("cls").getAsString(), h.get("pronoun").getAsString(), h.get("lost").getAsString(),
                    h.get("line").getAsString(), h.get("colour").getAsString(), words(h, "waits"), Collections.unmodifiableMap(by)));
        }
        for (JsonElement e : o.getAsJsonArray("talks")) {
            JsonObject t = e.getAsJsonObject();
            List<Integer> acts = new ArrayList<>();
            if (t.has("acts")) for (JsonElement a : t.getAsJsonArray("acts")) acts.add(a.getAsInt());
            talks.add(new Talk(t.get("id").getAsString(), words(t, "who"), t.has("first"), t.has("end"), List.copyOf(acts), words(t, "likes"), speeches(t, "lines"), speeches(t, "if_there")));
        }
    }

    private static List<String> words(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        if (o.has(key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(e.getAsString());
        return List.copyOf(out);
    }

    private static List<Speech> speeches(JsonObject o, String key) {
        List<Speech> out = new ArrayList<>();
        if (o.has(key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(new Speech(e.getAsJsonArray().get(0).getAsString(), e.getAsJsonArray().get(1).getAsString()));
        return List.copyOf(out);
    }

    private static Rule rule(JsonArray a) {
        return new Rule(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt());
    }

    /** A line is its text, or [text, a condition, ...]. */
    private static List<Line> lines(String by, String trigger, JsonArray a) {
        List<Line> out = new ArrayList<>();
        for (JsonElement e : a) {
            String text = e.isJsonArray() ? e.getAsJsonArray().get(0).getAsString() : e.getAsString();
            List<Cond> when = new ArrayList<>();
            if (e.isJsonArray()) for (int i = 1; i < e.getAsJsonArray().size(); i++) when.add(Cond.of(e.getAsJsonArray().get(i).getAsString()));
            out.add(new Line(Integer.toHexString((by + "|" + trigger + "|" + text).hashCode()), text, List.copyOf(when)));
        }
        return List.copyOf(out);
    }

    private static Story defaults;

    /** The story as the plugin carries it. */
    public static synchronized Story defaults() {
        if (defaults == null) {
            try (InputStream in = Story.class.getResourceAsStream("/" + FILE)) {
                if (in == null) throw new IllegalStateException(FILE + " is not in the plugin");
                defaults = new Story(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
        }
        return defaults;
    }

    /** What the keeper may say to this, or null. */
    public Lines told(String trigger) {
        return told.get(trigger);
    }

    public Map<String, Lines> told() {
        return Collections.unmodifiableMap(told);
    }

    /** How a bark of this kind is held: low, one, move, sig, power, react ... */
    public Rule bark(String kind) {
        return barks.get(kind);
    }

    public Map<String, Rule> barks() {
        return Collections.unmodifiableMap(barks);
    }

    /** One of the ten by name, or null. */
    public Hero hero(String name) {
        return name == null ? null : heroes.get(name);
    }

    public Collection<Hero> heroes() {
        return Collections.unmodifiableCollection(heroes.values());
    }

    public List<Talk> talks() {
        return Collections.unmodifiableList(talks);
    }
}
