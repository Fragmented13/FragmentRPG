package dev.fragment.rpg.rules;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What the journey is made of (rpg/road.json, the exporter's copy of rules/content/road.json, which the model reads too): the
 * three lands, the ten stops of a land, what enemies may be doing, what stands at a way's mouth, what may be found, the
 * places, the camp's stations. Shapes and the screen's words; the numbers that are tuned are {@link Rules#RD}.
 */
public final class RoadBook {
    public static final String FILE = "rpg/road.json";

    public record Land(String name, String gate) { }

    /** One stop of a land: its day (4: the dawn of the boss), what it is, its level, its stage on the fights' scale of nine. */
    public record Stop(int day, String stop, int level, int stage) { }

    /** What a pack may be doing: how likely, how often the simulated player reaches it unseen, how it looks. */
    public record Doing(String id, double w, double creep, String line) { }

    /** A way's signs (picked by where the fork stands, no draw) and what is seen at its mouth. */
    public record Mouth(List<String> signs, String mouth) { }

    public record Find(String id, double w, String name, List<Word> does) { }

    /** A thing in a place. slip: how often the simulated player steps carelessly on its way there; need: a seam's; notes: a tune's; den: somebody lives there, and what it holds is the winner's. */
    public record Thing(String id, String name, String where, double slip, int need, int notes, boolean den, List<Word> holds) { }

    /**
     * A place. set: dealt from this RD.PLACES on; at: the noises (or the roof's answers, or the wrong notes) that wake its enemies; slips: what a slip is
     * called in the log; gone: at the last slip nobody wakes, what was followed is gone; strike: whether its enemies can be struck first;
     * light, strong: the classes good at it; box: what a won fight opens.
     */
    public record Place(String id, int set, String name, String look, String line, String ask, String meter, int at, String slips, boolean gone, boolean strike, int swings,
                        List<String> foes, List<String> light, List<String> strong, List<Thing> things, List<Word> box) { }

    public final List<Land> lands = new ArrayList<>();
    public final List<Stop> stops = new ArrayList<>();
    public final List<Doing> doings = new ArrayList<>();
    public final Map<String, Mouth> ways = new LinkedHashMap<>();
    /** What a fork's fight may pay besides, by id in the deal's order, and its name. */
    public final Map<String, String> pays = new LinkedHashMap<>();
    public final Map<String, Find> finds = new LinkedHashMap<>();
    public final Map<String, Place> places = new LinkedHashMap<>();
    /** The camp's stations by task, and their names. */
    public final Map<String, String> stations = new LinkedHashMap<>();

    private static RoadBook book;

    /** The file in this jar, read once. */
    public static synchronized RoadBook defaults() {
        if (book == null) book = new RoadBook(json(FILE));
        return book;
    }

    static JsonObject json(String file) {
        try (InputStream in = RoadBook.class.getClassLoader().getResourceAsStream(file)) {
            if (in == null) throw new IllegalStateException(file + " is not in the jar");
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException("cannot read " + file, e);
        }
    }

    public RoadBook(JsonObject o) {
        for (JsonObject x : objects(o, "lands")) lands.add(new Land(Json.str(x, "name", ""), Json.str(x, "gate", "")));
        for (JsonObject x : objects(o, "stops")) {
            stops.add(new Stop(Json.whole(x, "day", 1), Json.str(x, "stop", null), Json.whole(x, "level", 1), Json.whole(x, "stage", 1)));
        }
        for (JsonObject x : objects(o, "doings")) {
            doings.add(new Doing(Json.str(x, "id", null), Json.num(x, "w", 1), Json.num(x, "creep", 0), Json.str(x, "line", "")));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("ways").entrySet()) {
            JsonObject x = e.getValue().getAsJsonObject();
            ways.put(e.getKey(), new Mouth(strings(x, "signs"), Json.str(x, "mouth", "")));
        }
        for (JsonObject x : objects(o, "pays")) pays.put(Json.str(x, "id", null), Json.str(x, "name", ""));
        for (JsonObject x : objects(o, "stations")) stations.put(Json.str(x, "id", null), Json.str(x, "name", ""));
        for (JsonObject x : objects(o, "finds")) {
            Find f = new Find(Json.str(x, "id", null), Json.num(x, "w", 1), Json.str(x, "name", ""), Word.list(x.getAsJsonArray("do")));
            finds.put(f.id(), f);
        }
        for (JsonObject x : objects(o, "places")) {
            List<Thing> things = new ArrayList<>();
            for (JsonObject t : objects(x, "things")) {
                things.add(new Thing(Json.str(t, "id", null), Json.str(t, "name", ""), Json.str(t, "where", ""), Json.num(t, "slip", 0),
                        Json.whole(t, "need", 1), Json.whole(t, "notes", 0), Json.flag(t, "den", false), Word.list(t.getAsJsonArray("holds"))));
            }
            String id = Json.str(x, "id", null);
            Place p = new Place(id, Json.whole(x, "set", 1), Json.str(x, "name", ""), Json.str(x, "look", ""), Json.str(x, "line", ""), Json.str(x, "ask", ""),
                    Json.str(x, "meter", ""), Json.whole(x, "at", 3), Json.str(x, "slips", id.equals("ruin") ? "a fall" : "a careless step"), Json.flag(x, "gone", false),
                    Json.flag(x, "strike", true), Json.whole(x, "swings", 0), strings(x, "foes"), strings(x, "light"),
                    strings(x, "strong"), List.copyOf(things), Word.list(x.getAsJsonArray("box")));
            places.put(p.id(), p);
        }
    }

    static List<JsonObject> objects(JsonObject o, String key) {
        List<JsonObject> out = new ArrayList<>();
        if (Json.has(o, key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(e.getAsJsonObject());
        return out;
    }

    static List<String> strings(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        if (Json.has(o, key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(e.getAsString());
        return List.copyOf(out);
    }

    public Doing doing(String id) {
        for (Doing d : doings) if (d.id().equals(id)) return d;
        return null;
    }
}
