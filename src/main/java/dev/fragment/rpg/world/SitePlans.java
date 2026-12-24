package dev.fragment.rpg.world;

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
 * What a site is made of, from rpg/sites.json: a list of steps in the order they are done, and named places. Every
 * clearing lies the same way (Trail), so a plan is drawn once: "at" is [right, ahead] from the middle in blocks, ahead is
 * east (the way on), right is south. A plan may begin with another ("like") and add to it.
 */
final class SitePlans {
    private SitePlans() { }

    /**
     * One step. over: it may stand on the road; level: up counts from the clearing's own floor and not from the ground there. what: put (a prefab, a block, "@role" of the land's dress or "#build" of ours), mound, carve, water, scatter, open, ground, raise (a build of three
     * drawings, .foot, .shaft and .head, n to high blocks tall), sight (a lane to a point so high, from the clearing before), shot (what the fight's camera sees), block (a build across the middle way of a
     * fork, where the others are clear of it), crossing (the frame over the ways of a fork, on which their signs hang). */
    record Step(String what, String of, double r, double a, double r2, double a2, int up, int high, char face, String id, double[] use, boolean over, boolean level, int n, String as) { }

    /** A named place: right, ahead, up; face: the way one looks, a letter of the four winds or a place looked at. */
    record Place(double r, double a, int up, Double yaw, double[] at) { }

    record Plan(String key, List<Step> steps, Place stand, Map<String, List<Place>> places) { }

    /** A thing of ours drawn in letters: layers from the ground up, rows from north to south, letters from west to east. middle: the letter's row and column that stands on the spot. */
    record Build(Map<Character, String> keys, List<List<String>> layers, int row, int col, int low) { }

    private static final List<String> VERBS = List.of("put", "mound", "carve", "water", "scatter", "open", "ground", "raise", "sight", "shot", "block", "crossing");
    private static final Map<String, Plan> PLANS = new LinkedHashMap<>();
    private static final Map<String, Build> BUILDS = new LinkedHashMap<>();

    static {
        load();
    }

    static Plan get(String key) {
        return PLANS.get(key);
    }

    static Build build(String key) {
        return BUILDS.get(key);
    }

    /** Every plan whose key begins with this, in the file's order: "fight." gives the fight clearings. */
    static List<Plan> all(String prefix) {
        List<Plan> out = new ArrayList<>();
        for (Plan p : PLANS.values()) if (p.key().startsWith(prefix)) out.add(p);
        return out;
    }

    /**
     * The plans a stop is made of, in their order. kind: as Sites.dress has it, in small letters; id: a place's, an
     * event's, a fork's number of ways; doing: what the enemies are at, or null.
     */
    static List<Plan> stop(String kind, String id, String doing, String land, long seed, int i) {
        List<Plan> out = new ArrayList<>();
        switch (kind) {
            case "fight" -> {
                out.add(one("fight.", seed, i));
                out.add(plan("doing." + (doing == null ? "waiting" : doing)));
            }
            case "elite" -> {
                out.add(one("fight.", seed, i));
                out.add(plan("elite"));
                out.add(plan("doing." + (doing == null ? "waiting" : doing)));
            }
            case "mini", "boss" -> {
                out.add(either("fight.log", kind + "." + land, kind));
                out.add(plan("doing.waiting"));
            }
            case "place" -> out.add(either("place.camp", "place." + id));
            case "event" -> out.add(either("event", "event." + id));
            case "fork" -> out.add(either("fork.3", "fork." + id));
            default -> out.add(either("fight.log", kind));
        }
        out.removeIf(java.util.Objects::isNull);
        return out;
    }

    /** What is raised over a stop to be seen from the one before, or null. */
    static Plan tall(String kind, String id, String land) {
        for (String k : List.of(kind + "." + id + "." + land, kind + "." + id, kind + "." + land, kind)) if (PLANS.containsKey("tall." + k)) return PLANS.get("tall." + k);
        return null;
    }

    /** What is raised over the camps of a land, as one calls it. */
    private static final Map<String, String> MARKS = Map.of("treelight", "lantern", "beacon", "tower");

    /** The name of what shows a land's camps from afar, for the line that sends him there; "fire" where nothing with a name is raised. */
    static String mark(String land) {
        Plan p = tall("camp", null, land);
        if (p != null) for (Step s : p.steps()) if (s.what().equals("raise") && MARKS.containsKey(s.of())) return MARKS.get(s.of());
        return "fire";
    }

    /** What stands at a mouth to say what waits beyond it. */
    static Plan mouth(String kind) {
        return either("mouth.place", "mouth." + kind);
    }

    private static Plan plan(String key) {
        Plan p = get(key);
        if (p == null) Quiet.note("no plan named " + key + " in sites.json");
        return p;
    }

    private static Plan either(String or, String... first) {
        for (String k : first) if (PLANS.containsKey(k)) return PLANS.get(k);
        return plan(or);
    }

    /** One of the plans under a prefix, never the same as at the clearing before. */
    private static Plan one(String prefix, long seed, int i) {
        List<Plan> all = all(prefix);
        int start = (int) (dev.fragment.rpg.land.Noise.cell(seed, prefix.length(), 5) * all.size());
        return all.get(Math.floorMod(start + i * 2 + i / all.size(), all.size()));
    }

    static Iterable<String> keys() {
        return PLANS.keySet();
    }

    static Iterable<String> builds() {
        return BUILDS.keySet();
    }

    private static void load() {
        try (InputStream in = SitePlans.class.getResourceAsStream("/rpg/sites.json")) {
            JsonObject all = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (Map.Entry<String, JsonElement> e : all.getAsJsonObject("builds").entrySet()) BUILDS.put(e.getKey(), build(e.getValue().getAsJsonObject()));
            for (Map.Entry<String, JsonElement> e : all.getAsJsonObject("sites").entrySet()) PLANS.put(e.getKey(), plan(e.getKey(), e.getValue().getAsJsonObject()));
        } catch (Exception e) {
            throw new IllegalStateException("rpg/sites.json cannot be read", e);
        }
    }

    private static Build build(JsonObject o) {
        Map<Character, String> keys = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> k : o.getAsJsonObject("keys").entrySet()) keys.put(k.getKey().charAt(0), k.getValue().getAsString());
        List<List<String>> layers = new ArrayList<>();
        for (JsonElement l : o.getAsJsonArray("layers")) {
            List<String> rows = new ArrayList<>();
            for (JsonElement r : l.getAsJsonArray()) rows.add(r.getAsString());
            layers.add(rows);
        }
        JsonArray m = o.getAsJsonArray("middle");
        return new Build(keys, layers, m.get(0).getAsInt(), m.get(1).getAsInt(), o.has("low") ? o.get("low").getAsInt() : 1);
    }

    private static Plan plan(String key, JsonObject o) {
        List<Step> steps = new ArrayList<>();
        Map<String, List<Place>> places = new LinkedHashMap<>();
        Place stand = null;
        if (o.has("like")) for (JsonElement like : o.get("like").isJsonArray() ? o.getAsJsonArray("like") : array(o.get("like"))) {
            Plan p = PLANS.get(like.getAsString());
            if (p == null) throw new IllegalStateException(key + " is like " + like + ", which must stand before it");
            steps.addAll(p.steps());
            places.putAll(p.places());
            if (p.stand() != null) stand = p.stand();
        }
        if (o.has("steps")) for (JsonElement s : o.getAsJsonArray("steps")) steps.add(step(key, s.getAsJsonObject()));
        if (o.has("places")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("places").entrySet()) {
            List<Place> l = new ArrayList<>();
            for (JsonElement p : e.getValue().getAsJsonArray()) l.add(place(p.getAsJsonArray()));
            places.put(e.getKey(), l);
        }
        if (o.has("stand")) stand = place(o.getAsJsonArray("stand"));
        return new Plan(key, List.copyOf(steps), stand, places);
    }

    private static JsonArray array(JsonElement e) {
        JsonArray a = new JsonArray();
        a.add(e);
        return a;
    }

    private static Step step(String key, JsonObject o) {
        String what = null;
        for (String v : VERBS) if (o.has(v)) what = v;
        if (what == null) throw new IllegalStateException(key + ": a step that does nothing: " + o);
        JsonArray at = o.has("at") ? o.getAsJsonArray("at") : null;
        double r = at == null ? 0 : at.get(0).getAsDouble(), a = at == null ? 0 : at.get(1).getAsDouble();
        double r2 = at != null && at.size() > 3 ? at.get(2).getAsDouble() : r, a2 = at != null && at.size() > 3 ? at.get(3).getAsDouble() : a;
        double[] use = null;
        if (o.has("use")) use = new double[]{o.getAsJsonArray("use").get(0).getAsDouble(), o.getAsJsonArray("use").get(1).getAsDouble()};
        String of = o.get(what).isJsonPrimitive() ? o.get(what).getAsString() : String.join("|", strings(o.getAsJsonArray(what)));
        return new Step(what, of, r, a, r2, a2, integer(o, "up", 0), integer(o, "high", 0), o.has("face") ? o.get("face").getAsString().charAt(0) : 'S', o.has("id") ? o.get("id").getAsString() : null, use,
                o.has("over") && o.get("over").getAsBoolean(), o.has("level") && o.get("level").getAsBoolean(), integer(o, "n", 0), o.has("as") ? o.get("as").getAsString() : null);
    }

    private static List<String> strings(JsonArray a) {
        List<String> out = new ArrayList<>();
        for (JsonElement e : a) out.add(e.getAsString());
        return out;
    }

    private static int integer(JsonObject o, String key, int or) {
        return o.has(key) ? o.get(key).getAsInt() : or;
    }

    /** [right, ahead, "E"] looks east; [right, ahead, [r, a]] looks at that place; a last whole number is how far up. */
    private static Place place(JsonArray a) {
        Double yaw = null;
        double[] at = null;
        int up = 0;
        for (int i = 2; i < a.size(); i++) {
            JsonElement e = a.get(i);
            if (e.isJsonArray()) at = new double[]{e.getAsJsonArray().get(0).getAsDouble(), e.getAsJsonArray().get(1).getAsDouble()};
            else if (e.getAsJsonPrimitive().isString()) yaw = switch (e.getAsString().charAt(0)) {
                case 'E' -> -Math.PI / 2;
                case 'S' -> Math.PI;
                case 'W' -> Math.PI / 2;
                default -> 0.0;
            };
            else up = e.getAsInt();
        }
        return new Place(a.get(0).getAsDouble(), a.get(1).getAsDouble(), up, yaw, at);
    }
}
