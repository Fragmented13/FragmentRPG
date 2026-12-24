package dev.fragment.rpg.foot;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Who stands at the stops of the road and is no enemy: the carter at his sunken cart, three Trorks over their dice, the trader,
 * the keeper in his chair. Plain data out of rpg/folk.json, a row for everybody, and what each does next ({@link Doing});
 * world/Folk stands them in the land and plays it. The file says how a row is written.
 */
public final class Folks {
    public static final String FILE = "/rpg/folk.json";
    /** The degrees of a die, best first, in the order the ends of an answer name them (rules/Events.DEGREES the other way round). */
    public static final List<String> DEGREES = List.of("crit", "hit", "graze", "miss");
    /** From so near somebody is seen coming, blocks, where the row does not say. The question opens at 7.5 (Guide). */
    public static final double SEE = 13;

    /** What one step is: a clip that goes on; a clip for so long; standing; going somewhere; turning; leaving along the road, through the air or beside the road; sinking away; gone. */
    public enum Do {
        LOOP, CLIP, STAND, TO, FACE, ROAD, UP, OFF, SINK, GONE;

        /** Whether whoever does this has left, once it is over. */
        public boolean leaves() {
            return this == ROAD || this == UP || this == OFF || this == GONE;
        }

        /** Whether whoever does this moves from their place. */
        public boolean moves() {
            return this == TO || this == ROAD || this == UP || this == OFF || this == SINK;
        }
    }

    /** One step of what somebody does. right, ahead: where to, from the site's middle; face: a letter, or "him". */
    public record Step(Do is, String clip, int ms, double right, double ahead, boolean run, String face) {
        static Step parse(String s) {
            String[] w = s.trim().split("\\s+");
            String second = w.length > 1 ? w[1] : null;
            return switch (w[0]) {
                case "-" -> new Step(Do.STAND, null, Integer.parseInt(second), 0, 0, false, null);
                case "to" -> new Step(Do.TO, null, 0, Double.parseDouble(second), Double.parseDouble(w[2]), w.length > 3 && w[3].equals("run"), null);
                case "face" -> new Step(Do.FACE, null, 0, 0, 0, false, second);
                case "road" -> new Step(Do.ROAD, second, 9000, 0, 0, true, null);
                case "up" -> new Step(Do.UP, second, 6000, 0, 0, true, null);
                case "off" -> new Step(Do.OFF, second, 5000, 0, 0, true, null);
                case "sink" -> new Step(Do.SINK, null, Integer.parseInt(second), 0, 0, false, null);
                case "gone" -> new Step(Do.GONE, null, 0, 0, 0, false, null);
                default -> second == null ? new Step(Do.LOOP, w[0], 0, 0, 0, false, null) : new Step(Do.CLIP, w[0], Integer.parseInt(second), 0, 0, false, null);
            };
        }
    }

    /**
     * One who stands there. at: a spot of the site, or null where right and ahead say it (from the site's middle, as rpg/sites.json);
     * up, back: moved from there; on: they stand in or on a thing; face: a letter of the four winds, or null for the spot's own way;
     * turns: "body", "head" or "none", toward the player; plate: a name over their head, or null.
     */
    public record Row(String who, String at, double right, double ahead, double up, double back, boolean on, String face, String turns, double see, String plate, List<Step> stir, Map<String, List<Step>> does) {
        /** What they do in a mood, or null for nothing of its own. */
        public List<Step> of(String mood) {
            return does.get(mood);
        }
    }

    /** One moment of a small scene: at so many ms the row numbered so does this. */
    public record Beat(int at, int row, Step step) { }

    /** Everybody at one kind of stop. nobody: why nobody is, where it is empty on purpose. every: how long the small scene lasts, ms, 0 for none. */
    public record Stop(String key, List<Row> rows, Map<String, List<String>> ends, int every, List<Beat> beats, String nobody) {
        /** The mood an answer ends in: by the answer's own id and how its die went (null: no die); "" where they go on as they were. */
        public String mood(String answer, String degree) {
            List<String> of = ends.getOrDefault(answer, ends.get("*"));
            if (of == null || of.isEmpty()) return "";
            int d = degree == null ? 0 : DEGREES.indexOf(degree);
            return of.get(of.size() == 1 ? 0 : Math.max(0, d));
        }
    }

    /** Somebody's looks: their NPC role (tools/folk_rpg.py makes one for each), what they are in words, how far to a side and how high they reach as they are at their stop, blocks; body: not a thing with clips of its own (dice, a rope). */
    public record Body(String who, String role, String words, boolean person, double half, double tall, boolean body) {
        /** A person of the usual size (Look.PERSON). */
        static final double HALF = 0.39, TALL = 1.89;

        static Body read(String who, JsonObject o, boolean person) {
            JsonArray size = o.getAsJsonArray("size"), box = o.getAsJsonArray("box");
            double scale = number(o, "scale", 1);
            return new Body(who, "Rpg_Folk_" + who, o.get("words").getAsString(), person,
                    size != null ? size.get(0).getAsDouble() : box != null ? scale * Math.max(box.get(0).getAsDouble(), box.get(1).getAsDouble()) : scale * HALF,
                    size != null ? size.get(1).getAsDouble() : box != null ? scale * box.get(2).getAsDouble() : scale * TALL, !o.has("ours") || person);
        }
    }

    /** What is heard of a clip: a sound of ours, when in the clip, ms, how loud beside its own level; every: how long a turn of a clip is that goes round, or 0. */
    public record Heard(String sound, int at, double loud, int every) { }

    private final Map<String, Stop> stops = new LinkedHashMap<>();
    private final Map<String, List<Heard>> heard = new LinkedHashMap<>();
    private final Map<String, Body> bodies = new LinkedHashMap<>();

    public static Folks load() {
        try (InputStream in = Folks.class.getResourceAsStream(FILE)) {
            return new Folks(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (Exception e) {
            throw new IllegalStateException(FILE + " cannot be read", e);
        }
    }

    Folks(JsonObject o) {
        for (String kind : List.of("people", "creatures")) {
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject(kind).entrySet()) {
                bodies.put(e.getKey(), Body.read(e.getKey(), e.getValue().getAsJsonObject(), kind.equals("people")));
            }
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("heard").entrySet()) {
            JsonObject h = e.getValue().getAsJsonObject();
            List<Heard> l = new ArrayList<>();
            for (JsonElement q : h.getAsJsonArray("is")) {
                JsonArray a = q.getAsJsonArray();
                l.add(new Heard(a.get(0).getAsString(), a.get(1).getAsInt(), a.get(2).getAsDouble(), (int) number(h, "every", 0)));
            }
            heard.put(e.getKey(), List.copyOf(l));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("stops").entrySet()) stops.put(e.getKey(), stop(e.getKey(), e.getValue().getAsJsonObject()));
    }

    /** Who stands at a stop, as Sites calls it ("event" and its id, "trader", "camp"); null where nobody was thought of. */
    public Stop stop(String kind, String id) {
        Stop s = id == null ? null : stops.get(kind + " " + id);
        return s != null ? s : stops.get(kind);
    }

    public Iterable<Stop> stops() {
        return stops.values();
    }

    public Body body(String who) {
        return bodies.get(who);
    }

    /** What is heard while one of them plays a clip. It is written under the clip as a step names it ("Rpg_Folk:Hammer"), or under whose own it is ("Rope:Drop"). */
    public List<Heard> heard(String who, String clip) {
        return clip == null ? List.of() : heard.getOrDefault(clip.contains(":") ? clip : who + ":" + clip, List.of());
    }

    /** Every clip that is heard. */
    public Map<String, List<Heard>> heard() {
        return heard;
    }

    public Iterable<Body> bodies() {
        return bodies.values();
    }

    // ---- reading

    private static Stop stop(String key, JsonObject o) {
        List<Row> rows = new ArrayList<>();
        for (JsonElement r : o.getAsJsonArray("who")) rows.add(row(r.getAsJsonObject()));
        Map<String, List<String>> ends = new LinkedHashMap<>();
        if (o.has("ends")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("ends").entrySet()) ends.put(e.getKey(), e.getValue().getAsString().isBlank() ? List.of() : List.of(e.getValue().getAsString().split(" ")));
        List<Beat> beats = new ArrayList<>();
        int every = 0;
        if (o.has("loop")) {
            every = o.getAsJsonObject("loop").get("ms").getAsInt();
            for (JsonElement b : o.getAsJsonObject("loop").getAsJsonArray("beats")) {
                JsonArray a = b.getAsJsonArray();
                beats.add(new Beat(a.get(0).getAsInt(), a.get(1).getAsInt(), Step.parse(a.get(2).getAsString())));
            }
        }
        return new Stop(key, List.copyOf(rows), ends, every, List.copyOf(beats), o.has("nobody") ? o.get("nobody").getAsString() : null);
    }

    private static Row row(JsonObject o) {
        JsonElement at = o.get("at");
        boolean spot = at.isJsonPrimitive();
        Map<String, List<Step>> does = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("does").entrySet()) does.put(e.getKey(), steps(e.getValue()));
        return new Row(o.get("who").getAsString(), spot ? at.getAsString() : null, spot ? 0 : at.getAsJsonArray().get(0).getAsDouble(), spot ? 0 : at.getAsJsonArray().get(1).getAsDouble(),
                number(o, "up", 0), number(o, "back", 0), o.has("on") && o.get("on").getAsBoolean(), o.has("face") ? o.get("face").getAsString() : null, o.has("turns") ? o.get("turns").getAsString() : "body",
                number(o, "see", SEE), o.has("plate") ? o.get("plate").getAsString() : null, o.has("stir") ? steps(o.get("stir")) : List.of(), does);
    }

    private static List<Step> steps(JsonElement e) {
        List<Step> out = new ArrayList<>();
        for (JsonElement s : e.getAsJsonArray()) out.add(Step.parse(s.getAsString()));
        return List.copyOf(out);
    }

    private static double number(JsonObject o, String key, double or) {
        return o.has(key) ? o.get(key).getAsDouble() : or;
    }

    // ---- what one of them does next

    /**
     * One of them, moment by moment. They wait; when he comes near they do what they do then, and heed him; while the question is
     * open they do what they do then; the answer puts them in a mood, once, and after it they wait on, unless its last step is one
     * that goes on, or one that leaves. Plain: world/Folk asks which step it is at and plays it.
     */
    public static final class Doing {
        /** He is as far as this times the row's own distance before they forget him and may greet him again; and for so long, ms. */
        static final double FAR = 1.7;
        static final long FORGETS = 25000;

        private final Row row;
        private final java.util.function.DoubleSupplier luck;
        private String mood = "wait";
        private List<Step> steps;
        private int i;
        private long began, stirAt, stirEnds = -1, farSince = -1;
        private Step step, stirred;
        private boolean fresh = true, left, greeted;

        public Doing(Row row, long now, java.util.function.DoubleSupplier luck) {
            this.row = row;
            this.luck = luck;
            steps = row.does().getOrDefault("wait", List.of());
            begin(now);
            stirAt = now + rest();
        }

        private long rest() {
            return 3500 + (long) (luck.getAsDouble() * 6500);
        }

        private void begin(long now) {
            step = i < steps.size() ? steps.get(i) : null;
            began = now;
            fresh = true;
        }

        private void mood(String m, List<Step> does, long now) {
            mood = m;
            steps = does;
            i = 0;
            stirEnds = -1;
            begin(now);
        }

        /** "wait", "near", "ask", or what an answer has put them in. */
        public String mood() {
            return mood;
        }

        /** Whether they have him in their eye: they heed him from the moment he comes near until they have gone back to what they did. */
        public boolean heeds() {
            return !mood.equals("wait");
        }

        /** They have left, or are leaving for good. */
        public boolean left() {
            return left;
        }

        /** The step in hand; null: they stand as their kind stands. */
        public Step step() {
            return stirred != null ? stirred : step;
        }

        /** True once for each step, when it begins. */
        public boolean fresh() {
            boolean f = fresh;
            fresh = false;
            return f;
        }

        /** The step in hand is over (they have come where they were going, or its time is up). */
        public void done(long now) {
            if (step != null && step.is().leaves()) {
                left = true;
                return;
            }
            if (step != null && step.is() == Do.LOOP) return;
            i++;
            if (i < steps.size()) begin(now);
            else after(now);
        }

        /** What was to be done is done: near and asked they heed him; a mood ends, and they wait on. */
        private void after(long now) {
            if (mood.equals("near") || mood.equals("ask") || mood.equals("wait")) {
                step = null;
                fresh = true;
            } else mood("wait", row.does().getOrDefault("wait", List.of()), now);
        }

        /** He has come so near (blocks), and whether the question about them is open. */
        public void sees(double off, boolean asked, long now) {
            boolean settled = mood.equals("wait") || mood.equals("near") || mood.equals("ask");
            if (asked && row.of("ask") != null) {               // (a wolf that sleeps across the path is not asked)
                farSince = -1;
                if (settled && !mood.equals("ask")) mood("ask", row.of("ask"), now);
                greeted = true;
                return;
            }
            if (off <= row.see()) {
                farSince = -1;
                if (mood.equals("wait") && !greeted) {
                    greeted = true;
                    if (row.of("near") != null) mood("near", row.of("near"), now);
                }
                return;
            }
            if (off < row.see() * FAR || !settled) return;
            if (farSince < 0) farSince = now;
            if (now - farSince < (mood.equals("wait") ? FORGETS : 2500)) return;
            if (!mood.equals("wait")) mood("wait", row.does().getOrDefault("wait", List.of()), now);
            else greeted = false;
        }

        /** What an answer did: they do what they do in that mood, or go on as they were; the question is over either way. */
        public void ends(String to, long now) {
            List<Step> does = to == null || to.isEmpty() ? null : row.of(to);
            if (does != null) mood(to, does, now);
            else if (mood.equals("ask")) mood("wait", row.does().getOrDefault("wait", List.of()), now);
        }

        /** A moment of the small scene they are part of: only while nobody is near. */
        public void beat(Step s, long now) {
            if (!mood.equals("wait")) return;
            stirred = s;
            stirEnds = now + s.ms();
            fresh = true;
        }

        /** One tick: what has run its time is over. */
        public void tick(long now) {
            if (left) return;
            if (stirred != null && (now >= stirEnds || !mood.equals("wait"))) {
                stirred = null;
                stirAt = now + rest();
                fresh = true;                                       // back to what they were at
            }
            if (stirred == null && mood.equals("wait") && !row.stir().isEmpty() && now >= stirAt) {
                beat(row.stir().get((int) Math.min(row.stir().size() - 1, luck.getAsDouble() * row.stir().size())), now);
                return;
            }
            if (step == null) return;
            switch (step.is()) {
                case CLIP, STAND, SINK, ROAD, UP, OFF -> {
                    if (now >= began + step.ms()) done(now);
                }
                case FACE, GONE -> done(now);
                case LOOP, TO -> { }
            }
        }
    }
}
