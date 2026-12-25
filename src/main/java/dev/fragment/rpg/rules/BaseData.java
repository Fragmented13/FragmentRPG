package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The base of operations as data (rpg/base.json, the exporter's copy of rules/content/base.json, which the model's rules/base.py reads and
 * checks): its places with what each level costs, says and opens, what a chest brings home, the meals and the burdens. What a journey does
 * with it is {@link Carried}'s; what stands at a player's home is dev.fragment.rpg.home's.
 */
public final class BaseData {
    public static final String FILE = "rpg/base.json";

    /** One of the three kinds of stuff things are built with, and the land it comes from. */
    public record Stuff(String id, String name, int land) { }

    /** A level of a place: what a player is told of it, its price by kind of stuff in their order (all 0: it stands from the start), the switches it turns on. */
    public record Level(String text, int[] price, Map<String, Integer> opens) { }

    /** A place: its key, its name, who keeps it, the level it stands at from the start, home's stage it comes with (null: it is there), its levels. */
    public record Place(String id, String name, String keeper, int stands, String moors, List<Level> levels) { }

    /** A meal: the kitchen's level it needs, its text ({n}: its number), its number by land, what each fight starts with, whether workers sleep; body: its mods and rows. */
    public record Meal(String id, String name, int of, String text, int[] n, String start, boolean works, JsonObject body) {
        public int n(int land) {
            return n.length == 0 ? 0 : n[Math.max(1, Math.min(n.length, land)) - 1];
        }

        /** Does it change the heroes themselves (their numbers, their moves)? */
        boolean worn() {
            return body.has("mods") || body.has("rows");
        }

        /** It as growth reads a trophy: the land's number in its mods, each of one step. */
        JsonObject dish(int land) {
            JsonObject o = new JsonObject();
            o.addProperty("id", id);
            o.addProperty("name", name);
            if (body.has("mods")) {
                JsonArray all = new JsonArray();
                for (JsonElement e : body.getAsJsonArray("mods")) {
                    JsonElement x = e.getAsJsonObject().get("add");
                    JsonArray one = new JsonArray();
                    one.add(x.getAsJsonPrimitive().isString() ? n(land) : x.getAsInt());
                    JsonObject m = new JsonObject();
                    m.add("key", e.getAsJsonObject().get("key"));
                    m.add("add", one);
                    all.add(m);
                }
                o.add("mods", all);
            }
            if (body.has("rows")) o.add("rows", body.get("rows"));
            return o;
        }
    }

    /** A burden: what it says, how much more every chest pays for it; round and come: for the one that brings more of them. */
    public record Burden(String id, String name, String text, int pays, int round, int come) { }

    /** What the lighthouse can turn a fight into. */
    public record Turn(String id, String name) { }

    /**
     * A square of Amos's board, by its number (row by row, six to a row): what to do, what is counted (a word of home/Tally), how much of it, and in: "fight" so
     * many in one fight, "won" in one that is won, "all" together, "most" at one time; its pay by kind of stuff.
     */
    public record Deed(int at, String id, String text, String what, int n, String in, int[] pays) {
        /** Does this one lie beside another (above, below, left or right of it)? */
        public boolean beside(Deed o) {
            return Math.abs(at / ROW - o.at / ROW) + Math.abs(at % ROW - o.at % ROW) == 1;
        }
    }

    /** What the hall gives: cloak, hat, dye, drink, tune or picture, and its name. */
    public record Gift(String kind, String name) { }

    /** What a boat may be sent for, and how much of it it brings. */
    public record Boat(String id, String name, int n) { }

    /** The squares in a row of Amos's board. */
    public static final int ROW = 6;

    public final List<Stuff> stuff = new ArrayList<>();
    public final Map<String, Place> places = new LinkedHashMap<>();
    public final Map<String, Meal> meals = new LinkedHashMap<>();
    public final Map<String, Burden> burdens = new LinkedHashMap<>();
    /** What a won fight's chest brings home, by the kind of the fight; and what each thing of a road's place holds besides, in their order. */
    public final Map<String, Integer> brings = new LinkedHashMap<>();
    public final Map<String, int[]> finds = new LinkedHashMap<>();
    /** The stop of every land that is turned (counted from 0), and into what it can be. */
    public final int turned;
    public final List<Turn> turns = new ArrayList<>();
    public final List<Deed> deeds = new ArrayList<>();
    public final List<Gift> gifts = new ArrayList<>();
    public final List<Boat> boats = new ArrayList<>();
    /** What the shortest journey brings of the first land's stuff; so many of one kind for one of another; so many new things in the hall's book for a gift. */
    public final int least, swap, every;
    /** The file itself, for whoever reads what stands in it beside these. */
    public final JsonObject file;

    private static BaseData book;

    /** The file in this jar, read once. */
    public static synchronized BaseData defaults() {
        if (book == null) book = new BaseData(RoadBook.json(FILE));
        return book;
    }

    public BaseData(JsonObject o) {
        file = o;
        for (JsonObject x : RoadBook.objects(o, "stuff")) stuff.add(new Stuff(Json.str(x, "id", null), Json.str(x, "name", ""), Json.whole(x, "land", 1)));
        for (JsonObject x : RoadBook.objects(o, "places")) {
            List<Level> levels = new ArrayList<>();
            for (JsonObject l : RoadBook.objects(x, "levels")) {
                Map<String, Integer> opens = new LinkedHashMap<>();
                for (Map.Entry<String, JsonElement> e : l.getAsJsonObject("opens").entrySet()) opens.put(e.getKey(), Json.whole(e.getValue(), e.getKey()));
                levels.add(new Level(Json.str(l, "text", ""), amounts(l.getAsJsonObject("price")), opens));
            }
            Place p = new Place(Json.str(x, "id", null), Json.str(x, "name", ""), Json.str(x, "keeper", ""), Json.whole(x, "stands", 0), Json.str(x, "moors", null), List.copyOf(levels));
            places.put(p.id(), p);
        }
        for (JsonObject x : RoadBook.objects(o, "meals")) {
            Meal m = new Meal(Json.str(x, "id", null), Json.str(x, "name", ""), Json.whole(x, "of", 1), Json.str(x, "text", ""), Json.has(x, "n") ? Json.wholes(x.get("n"), "n") : new int[0],
                    Json.str(x, "start", null), Json.whole(x, "works", 0) != 0, x);
            meals.put(m.id(), m);
        }
        for (JsonObject x : RoadBook.objects(o, "burdens")) {
            Burden b = new Burden(Json.str(x, "id", null), Json.str(x, "name", ""), Json.str(x, "text", ""), Json.whole(x, "pays", 1), Json.whole(x, "round", 0), Json.whole(x, "come", 0));
            burdens.put(b.id(), b);
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("brings").entrySet()) brings.put(e.getKey(), Json.whole(e.getValue(), e.getKey()));
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("finds").entrySet()) finds.put(e.getKey(), Json.wholes(e.getValue(), e.getKey()));
        JsonObject t = o.getAsJsonObject("turns");
        turned = Json.whole(t, "stop", 0);
        for (JsonObject x : RoadBook.objects(t, "kinds")) turns.add(new Turn(Json.str(x, "id", null), Json.str(x, "name", "")));
        least = Json.whole(o, "least", 0);
        swap = Json.whole(o, "swap", 3);
        every = Json.whole(o, "every", 5);
        for (JsonObject x : RoadBook.objects(o, "deeds")) {
            deeds.add(new Deed(deeds.size(), Json.str(x, "id", null), Json.str(x, "text", ""), Json.str(x, "what", null), Json.whole(x, "n", 1), Json.str(x, "in", "all"), amounts(x.getAsJsonObject("pays"))));
        }
        for (JsonObject x : RoadBook.objects(o, "gifts")) gifts.add(new Gift(Json.str(x, "kind", null), Json.str(x, "name", "")));
        for (JsonObject x : RoadBook.objects(o, "boats")) boats.add(new Boat(Json.str(x, "id", null), Json.str(x, "name", ""), Json.whole(x, "n", 1)));
    }

    /** Amounts of stuff written by name ({"timber": 8}), in the order of the kinds. */
    public int[] amounts(JsonObject o) {
        int[] out = new int[stuff.size()];
        for (int i = 0; i < out.length; i++) out[i] = o == null ? 0 : Json.whole(o, stuff.get(i).id(), 0);
        return out;
    }

    /** What places at these levels have opened (a place not named stands as from the start): a level's switches, the higher's over the lower's. */
    public Map<String, Integer> opened(Map<String, Integer> levels) {
        Map<String, Integer> out = new LinkedHashMap<>();
        for (Place p : places.values()) for (int i = 0; i < Math.min(p.levels().size(), levels.getOrDefault(p.id(), p.stands())); i++) out.putAll(p.levels().get(i).opens());
        return out;
    }
}
