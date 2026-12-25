package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * How each evolution looks (Dec 22): {@code rpg/forms.json}, a row a form, and one for each card, pair or trophy that has a look of
 * its own. A row says what is changed of its spell's timings, what flies in place of its bolt, what each hit leaves, what
 * stands for as long as it holds, and what is seen when growth tells of it ({@link Evolved} plays them, {@link Holds} keeps what
 * stands). A row holds {@link Line}s; every one does one thing with one look. What no row says is played by the lines of its
 * kind, so that nothing growth tells is ever silent.
 *
 * <p>Plain data: a test holds that every look named here is there.
 */
public final class Forms {
    public static final String FILE = "rpg/forms.json";

    /** What a line can do. Each is a cue the stage has ({@link Evolved#line}). */
    static final Set<String> DOES = Set.of("ground", "worn", "mote", "shot", "move", "body", "guest", "sky", "link", "hit", "clip", "sound", "jolt", "say");
    /** The moments of a move a row may have lines for: as it gathers, as a cast that waits is laid, as it lets go, at a body it hits, beside one, misses, crits, fells; when it is whole. */
    static final Set<String> SLOTS = Set.of("gather", "lay", "fly", "hit", "beside", "miss", "crit", "kill", "whole");

    /**
     * One thing a row does. does: what ({@link #DOES}); look: with which look, clip, model, sound or word. on: whom it is about
     * ({@link Evolved#whom}; none: whom its moment is about); from: where it comes from, for what flies or lies between two;
     * several: one from each. where: how a look lies on the ground, or the way something goes. at: how long after its moment, ms, or before it under 0;
     * each: how much later for every further body; ms: how long it takes, or 0. n: how many; count: "n" when as many as the
     * event or what stands says, "m" for the event's second number, "throws" for a look on the ground that is wider with each throw of its move. size: 1 as it was made. stays: how long what is laid or put on stays: "fight", "round",
     * "turn" (until its bearer's turn starts), or null: a hold's stays for as long as it holds. holds: what of the rules
     * it stands for, for a hold ({@link Holds}). kin: only for this word of the event, or in a moment of the move only
     * where its element is this one (plain for none), or null.
     */
    public record Line(String does, String look, String on, String from, String where, int at, int each, int ms, int n, String count, double size, String stays,
                       String holds, String kin) { }

    /**
     * One form, card, pair or trophy. of: the spell it is a form of, or null. tells: by what it is known at a glance with the sound
     * off, in words. plan: what of its spell's timings is other (the names of actions.json; "again" for a Signature played before,
     * "lay" for a cast that waits as it is laid), or null. slots: lines by moment of the move. holds: what stands while it holds. on: lines by the kind of event ({@code Grew.What}).
     * gap: ms between two throws of one cast, 0 for the stage's own. die: how its die is thrown (split, painted), or null. calm: with
     * motion reduced these moments are left out.
     */
    public record Row(String id, String of, String tells, JsonObject plan, Map<String, List<Line>> slots, List<Line> holds, Map<String, List<Line>> on, int gap, String die) {
        public List<Line> slot(String name) {
            return slots.getOrDefault(name, List.of());
        }

        public List<Line> told(String kind) {
            return on.getOrDefault(kind, List.of());
        }
    }

    /**
     * Something that flies whole (a SHOT cue): the model asset that shows it, the clip it plays (null for one of the game's own flights,
     * which plays by itself), painted: a flat painting of ours that is turned to the eye, where anything else points where it goes; its size,
     * how often it turns about itself on its way. sits: it comes to sit on the body ({@link #perch}), and its flight ends so far before that
     * place and so far over it, where the one that sits there sets out from; when it leaves that place again its middle is so far over it.
     * Three numbers, blocks; null for what strikes a body in its middle.
     */
    public record Shot(String word, String model, String clip, boolean painted, double size, double turns, double[] sits) { }

    /**
     * Somebody beside the band (a GUEST cue): the model asset, its size, its clips as it comes, stands (idle), strikes and goes, how
     * long it takes to come and to go, how long its strike is under way when it meets its mark (contact), all in ms. up: how high over its
     * place it is. grows: how much larger for each one more there is of it; wanes: how much of its size it has lost when nothing is
     * left; steps: how many pictures of its number it has (its standing clip is idle1, idle2 ...). painted: ours, turned to the eye;
     * else a creature, which looks where its side looks. bobs: it hangs in the air. box: the room most of it takes, blocks at its model's own
     * size (half its width, half its depth, its foot, its top), so that it is put where it hides nobody (Extras); null: it hides nobody anywhere.
     */
    public record Guest(String word, String model, double size, Map<String, String> clips, int comes, int goes, int contact, double up, double grows, double wanes, int steps,
                        boolean painted, boolean bobs, double[] box) {
        /** By how much its size is another with so many of it, and so many at the most. */
        double share(double count, double full) {
            return (1 + grows * (Math.max(1, Math.min(9, count)) - 1)) * (1 - wanes * (full <= 0 ? 0 : 1 - Math.max(0, Math.min(1, count / full))));
        }
    }

    /** A line between two bodies (a LINK cue): beads of one model gap blocks apart, hanging down sag blocks in its middle and standing out past blocks beyond each of the two; clip and painted as a shot's. first, last: the models at its two ends where they are others, or null; near: how far toward the eye it lies, blocks, so that the bodies do not hide it. fits: its pieces are laid end to end: each is made a little longer or shorter (and as much thicker), so that they fill the way, and turned as the line hangs there. */
    public record Rope(String word, String model, String clip, boolean painted, double size, double gap, double sag, double past, String first, String last, double near, boolean fits) {
        /** The model of its bead i of n. */
        String bead(int i, int n) {
            return i == 0 && first != null ? first : i == n - 1 && last != null ? last : model;
        }

        /** Every model it is made of. */
        public List<String> models() {
            List<String> out = new ArrayList<>(List.of(model));
            if (first != null) out.add(first);
            if (last != null) out.add(last);
            return out;
        }
    }

    /** A mark the rules put on a body (the names of {@code Mark}): the word on its plate, or null; what is said over it as it is put on, and as it is used up; null for nothing. */
    public record Sign(String word, String on, String used) { }

    private final Map<String, Row> rows;
    /** What is seen of a kind of event no row speaks for, and what stands for a kind of state no row speaks for. */
    private final Map<String, List<Line>> kinds;
    private final List<Line> plain;
    private final Map<String, Sign> signs;
    private final Map<String, Shot> shots;
    private final Map<String, Guest> guests;
    private final Map<String, Rope> ropes;
    private final Map<String, double[]> perches;

    private Forms(JsonObject root) {
        Map<String, Row> all = new LinkedHashMap<>();
        for (String part : new String[]{"forms", "cards"}) {
            if (!Json.has(root, part)) continue;
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject(part).entrySet()) {
                if (e.getKey().equals("about")) continue;
                if (all.put(e.getKey(), row(e.getKey(), e.getValue().getAsJsonObject())) != null) throw new IllegalArgumentException("forms.json has two rows " + e.getKey());
            }
        }
        rows = Collections.unmodifiableMap(all);
        kinds = byName(root, "kinds", null);
        plain = Json.has(root, "holds") ? lines(root.get("holds"), "holds") : List.of();
        Map<String, Sign> marks = new LinkedHashMap<>();
        if (Json.has(root, "marks")) {
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("marks").entrySet()) {
                if (e.getKey().equals("about")) continue;
                JsonObject o = e.getValue().getAsJsonObject();
                marks.put(e.getKey(), new Sign(Json.str(o, "word", null), Json.str(o, "on", null), Json.str(o, "used", null)));
            }
        }
        signs = Collections.unmodifiableMap(marks);
        Map<String, Shot> flying = new LinkedHashMap<>();
        if (Json.has(root, "shots")) {
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("shots").entrySet()) {
                if (e.getKey().equals("about")) continue;
                JsonObject o = e.getValue().getAsJsonObject();
                flying.put(e.getKey(), new Shot(e.getKey(), Json.str(o, "model", null), Json.str(o, "clip", null), Json.flag(o, "painted", false), Json.num(o, "size", 1), Json.num(o, "turns", 0),
                        Json.has(o, "sits") ? numbers(o.getAsJsonArray("sits")) : null));
            }
        }
        shots = Collections.unmodifiableMap(flying);
        Map<String, Guest> beside = new LinkedHashMap<>();
        if (Json.has(root, "guests")) {
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("guests").entrySet()) {
                if (e.getKey().equals("about")) continue;
                JsonObject o = e.getValue().getAsJsonObject();
                Map<String, String> clips = new LinkedHashMap<>();
                if (Json.has(o, "clips")) for (Map.Entry<String, JsonElement> c : o.getAsJsonObject("clips").entrySet()) clips.put(c.getKey(), c.getValue().getAsString());
                beside.put(e.getKey(), new Guest(e.getKey(), Json.str(o, "model", null), Json.num(o, "size", 1), Collections.unmodifiableMap(clips), Json.whole(o, "comes", Extras.COMES),
                        Json.whole(o, "goes", Extras.GOES), Json.whole(o, "contact", 300), Json.num(o, "up", 0), Json.num(o, "grows", 0), Json.num(o, "wanes", 0), Json.whole(o, "steps", 0),
                        Json.flag(o, "painted", false), Json.flag(o, "bobs", false), box(o)));
            }
        }
        guests = Collections.unmodifiableMap(beside);
        Map<String, Rope> between = new LinkedHashMap<>();
        if (Json.has(root, "links")) {
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("links").entrySet()) {
                if (e.getKey().equals("about")) continue;
                JsonObject o = e.getValue().getAsJsonObject();
                between.put(e.getKey(), new Rope(e.getKey(), Json.str(o, "model", null), Json.str(o, "clip", null), Json.flag(o, "painted", false), Json.num(o, "size", 1), Math.max(0.1, Json.num(o, "gap", 0.5)), Json.num(o, "sag", 0), Math.max(0, Json.num(o, "past", 0)),
                        Json.str(o, "first", null), Json.str(o, "last", null), Json.num(o, "near", 0), Json.flag(o, "fits", false)));
            }
        }
        ropes = Collections.unmodifiableMap(between);
        Map<String, double[]> on = new LinkedHashMap<>();
        if (Json.has(root, "perches")) {
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("perches").entrySet()) {
                if (!e.getKey().equals("about")) on.put(e.getKey(), numbers(e.getValue().getAsJsonArray()));
            }
        }
        perches = Collections.unmodifiableMap(on);
    }

    private static double[] numbers(JsonArray a) {
        double[] out = new double[a.size()];
        for (int i = 0; i < out.length; i++) out[i] = a.get(i).getAsDouble();
        return out;
    }

    private static Row row(String id, JsonObject o) {
        Map<String, List<Line>> slots = new LinkedHashMap<>();
        for (String s : SLOTS) if (Json.has(o, s)) slots.put(s, lines(o.get(s), id + "." + s));
        for (String key : o.keySet()) {
            if (!SLOTS.contains(key) && !Set.of("of", "tells", "plan", "holds", "on", "gap", "die").contains(key)) throw new IllegalArgumentException("forms.json, " + id + ": nothing is called " + key);
        }
        return new Row(id, Json.str(o, "of", null), Json.str(o, "tells", null), Json.has(o, "plan") ? o.getAsJsonObject("plan") : null, Collections.unmodifiableMap(slots),
                Json.has(o, "holds") ? lines(o.get("holds"), id + ".holds") : List.of(), byName(o, "on", id), Json.whole(o, "gap", 0), Json.str(o, "die", null));
    }

    private static Map<String, List<Line>> byName(JsonObject o, String key, String of) {
        Map<String, List<Line>> out = new LinkedHashMap<>();
        if (Json.has(o, key)) {
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject(key).entrySet()) {
                if (!e.getKey().equals("about")) out.put(e.getKey(), lines(e.getValue(), (of == null ? key : of) + "." + e.getKey()));
            }
        }
        return Collections.unmodifiableMap(out);
    }

    private static final Set<String> KEYS = Set.of("do", "look", "on", "from", "where", "at", "each", "ms", "n", "count", "size", "stays", "while", "kin");

    private static List<Line> lines(JsonElement all, String of) {
        List<Line> out = new ArrayList<>();
        JsonArray a = all.isJsonArray() ? all.getAsJsonArray() : new JsonArray();
        if (!all.isJsonArray()) a.add(all);
        for (JsonElement e : a) {
            JsonObject o = e.getAsJsonObject();
            for (String key : o.keySet()) if (!KEYS.contains(key)) throw new IllegalArgumentException("forms.json, " + of + ": a line has no " + key);
            String does = Json.str(o, "do", null);
            if (does == null || !DOES.contains(does)) throw new IllegalArgumentException("forms.json, " + of + ": a line cannot do " + does);
            out.add(new Line(does, Json.str(o, "look", null), Json.str(o, "on", null), Json.str(o, "from", null), Json.str(o, "where", null), Json.whole(o, "at", 0),
                    Json.whole(o, "each", 0), Json.whole(o, "ms", 0), Json.whole(o, "n", 1), Json.str(o, "count", null), Json.num(o, "size", 1), Json.str(o, "stays", null),
                    Json.str(o, "while", null), Json.str(o, "kin", null)));
        }
        return List.copyOf(out);
    }

    private static Forms shipped;

    /** The rows in the jar, read once. */
    public static synchronized Forms defaults() {
        if (shipped == null) {
            try (InputStream in = Forms.class.getClassLoader().getResourceAsStream(FILE)) {
                if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
                shipped = read(new InputStreamReader(in, StandardCharsets.UTF_8));
            } catch (IOException e) {
                throw new IllegalStateException("cannot read " + FILE, e);
            }
        }
        return shipped;
    }

    public static Forms read(Reader r) {
        return new Forms(JsonParser.parseReader(r).getAsJsonObject());
    }

    /** The row of a form, a card, a pair or a trophy by its name in the rules; null if it has none. */
    public Row of(String name) {
        return name == null ? null : rows.get(name);
    }

    public Collection<Row> rows() {
        return rows.values();
    }

    /** What is seen of a kind of event ({@code Grew.What}) that no row speaks for. */
    public List<Line> kind(String what) {
        return kinds.getOrDefault(what, List.of());
    }

    public Map<String, List<Line>> kinds() {
        return kinds;
    }

    /** What stands for a kind of state that no row speaks for. */
    public List<Line> plain() {
        return plain;
    }

    /** How a mark of the rules is told; one that has no entry is told by its own name. */
    public Sign sign(String mark) {
        return signs.getOrDefault(mark, new Sign(mark, null, null));
    }

    public Map<String, Sign> signs() {
        return signs;
    }

    public Shot shot(String word) {
        return shots.get(word);
    }

    public Collection<Shot> shots() {
        return shots.values();
    }

    public Guest guest(String word) {
        return guests.get(word);
    }

    public Collection<Guest> guests() {
        return guests.values();
    }

    /**
     * Where something that sits on a body has its feet: so far ahead of the body's own, to its near side and up, blocks. One that is not
     * named is sat on where its box says: on the near shoulder of what stands upright, in the middle of a beast's back.
     */
    public double[] perch(String name, Stage.Size box) {
        double[] own = perches.get(name);
        if (own != null) return new double[]{own[0] * box.tall(), own[1] * box.tall(), own[2] * box.tall()};
        return Stage.upright(box) ? new double[]{0, 0.45 * box.halfWide(), 0.76 * box.tall()} : new double[]{(box.nose() - box.tail()) / 4, 0, 0.7 * box.tall()};
    }

    public Set<String> perches() {
        return perches.keySet();
    }

    public Rope rope(String word) {
        return word == null ? null : ropes.get(word);
    }

    public Collection<Rope> ropes() {
        return ropes.values();
    }

    private static double[] box(JsonObject o) {
        if (!Json.has(o, "box")) return null;
        double[] out = new double[4];
        for (int i = 0; i < 4; i++) out[i] = o.getAsJsonArray("box").get(i).getAsDouble();
        return out;
    }
}
