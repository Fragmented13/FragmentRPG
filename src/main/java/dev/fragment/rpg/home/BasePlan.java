package dev.fragment.rpg.home;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.home.HomePlan.Block;
import dev.fragment.rpg.home.HomePlan.Cell;
import dev.fragment.rpg.home.HomePlan.Spot;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * The base as it is drawn (home.json's "places", "stations" and "stores", written by tools/home.py out of tools/home_base.py): eight places at their
 * four levels, what else has a page, and the heaps of what was brought home. Which level stands is {@link Base}'s.
 */
public final class BasePlan {
    /** A point: the middle of the thing one touches, or where the gold arrow hangs. */
    public record Point(double x, double y, double z) { }

    /** Where somebody is at something: their feet, what they look at, and what they do there (clips by that name). */
    public record Work(double x, double y, double z, double lookX, double lookZ, String does) { }

    /**
     * One level of a place: its blocks, what one touches, where the arrow hangs, where one stands for it; where its keeper works (the first most of the
     * time); where the others make use of it; the spots for what was found, by key ("weapon:3", "boss:horn"); and what one must be able to walk to in it.
     */
    public record Level(Map<Cell, Block> blocks, Point touch, Point arrow, Spot stand, List<Work> works, List<Work> used, Map<String, Spot> shows, Map<String, Point> goals) { }

    /** since: from which stage of the home on it has a plot; least: the level it never falls below. */
    public record Place(String key, String name, String keeper, int since, int least, List<Level> levels) {
        /** What stands there at a level of the book's. */
        public Level at(int level) {
            return levels.get(Math.max(least, Math.min(levels.size() - 1, level)));
        }
    }

    /** What has a page and no levels: the board, the table, the list, the mirror, the stall. */
    public record Station(String key, String name, int since, Point touch, Point arrow, Spot stand) { }

    /** One kind of stuff beside the builder's board: from so many on each heap is a size larger, and what lies there then. */
    public record Store(String kind, List<Integer> from, List<Map<Cell, Block>> heaps) {
        /** What lies there for so much of it. */
        public Map<Cell, Block> of(int many) {
            Map<Cell, Block> out = Map.of();
            for (int i = 0; i < from.size(); i++) if (many >= from.get(i)) out = heaps.get(i);
            return out;
        }
    }

    private final Map<String, Place> places = new LinkedHashMap<>();
    private final Map<String, Station> stations = new LinkedHashMap<>();
    private final List<Store> stores = new ArrayList<>();
    /** Where whoever has nothing else to do is at something of the island's own, from a stage on. */
    private final Map<Work, Integer> about = new LinkedHashMap<>();

    static BasePlan of(JsonObject plan, JsonObject cells, Function<JsonObject, Map<Cell, Block>> read) {
        BasePlan b = new BasePlan();
        if (!plan.has("places")) return b;
        Map<String, Map<Cell, Block>> drawn = new LinkedHashMap<>();
        cells.getAsJsonObject("places").entrySet().forEach(e -> drawn.put(e.getKey(), read.apply(e.getValue().getAsJsonObject())));
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("places").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            List<Level> levels = new ArrayList<>();
            for (JsonElement l : o.getAsJsonArray("levels")) {
                JsonObject v = l.getAsJsonObject();
                Map<String, Spot> shows = new LinkedHashMap<>();
                v.getAsJsonObject("shows").entrySet().forEach(s -> shows.put(s.getKey(), spot(s.getValue().getAsJsonArray())));
                Map<String, Point> goals = new LinkedHashMap<>();
                v.getAsJsonObject("goals").entrySet().forEach(s -> goals.put(s.getKey(), point(s.getValue().getAsJsonArray())));
                levels.add(new Level(drawn.get(v.get("cells").getAsString()), point(v.getAsJsonArray("touch")), point(v.getAsJsonArray("arrow")), spot(v.getAsJsonArray("stand")),
                        works(v.getAsJsonArray("works")), works(v.getAsJsonArray("used")), Map.copyOf(shows), goals));
            }
            b.places.put(e.getKey(), new Place(e.getKey(), o.get("name").getAsString(), o.get("keeper").getAsString(), o.get("since").getAsInt(), o.get("least").getAsInt(), List.copyOf(levels)));
        }
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("stations").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            b.stations.put(e.getKey(), new Station(e.getKey(), o.get("name").getAsString(), o.get("since").getAsInt(), point(o.getAsJsonArray("touch")), point(o.getAsJsonArray("arrow")), spot(o.getAsJsonArray("stand"))));
        }
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("stores").entrySet()) {
            List<Integer> from = new ArrayList<>();
            List<Map<Cell, Block>> heaps = new ArrayList<>();
            for (JsonElement n : e.getValue().getAsJsonArray()) {
                from.add(n.getAsInt());
                heaps.add(drawn.get(e.getKey() + ":" + from.size()));
            }
            b.stores.add(new Store(e.getKey(), List.copyOf(from), List.copyOf(heaps)));
        }
        if (plan.has("about_the_place")) for (JsonElement w : plan.getAsJsonArray("about_the_place")) b.about.put(work(w.getAsJsonArray()), w.getAsJsonArray().get(6).getAsInt());
        return b;
    }

    private static Point point(JsonArray a) {
        return new Point(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble());
    }

    private static Spot spot(JsonArray a) {
        return new Spot(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), a.get(3).getAsDouble(), a.get(4).getAsDouble());
    }

    private static Work work(JsonArray a) {
        return new Work(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), a.get(3).getAsDouble(), a.get(4).getAsDouble(), a.get(5).getAsString());
    }

    private static List<Work> works(JsonArray a) {
        List<Work> out = new ArrayList<>();
        for (JsonElement e : a) out.add(work(e.getAsJsonArray()));
        return List.copyOf(out);
    }

    /** Every place, in the order of the builder's board. */
    public List<Place> places() {
        return List.copyOf(places.values());
    }

    public Place place(String key) {
        return places.get(key);
    }

    /** The places that have a plot at a stage of the home. */
    public List<Place> places(int stage) {
        return places.values().stream().filter(p -> stage >= p.since).toList();
    }

    public List<Station> stations(int stage) {
        return stations.values().stream().filter(s -> stage >= s.since).toList();
    }

    public Station station(String key) {
        return stations.get(key);
    }

    public List<Store> stores() {
        return List.copyOf(stores);
    }

    /** Which place somebody keeps, or null. */
    public Place kept(String who) {
        for (Place p : places.values()) if (p.keeper.equals(who)) return p;
        return null;
    }

    /** Where one is at something of the island's own at a stage: sits, looks out, fishes, sleeps in the grass. */
    public List<Work> about(int stage) {
        List<Work> out = new ArrayList<>();
        about.forEach((w, since) -> {
            if (stage >= since) out.add(w);
        });
        return out;
    }

    /** What stands of the base at a stage, over the island's own blocks: every place at its level, and the heaps ("Empty" clears). */
    public Map<Cell, Block> blocks(int stage, Base base) {
        Map<Cell, Block> out = new LinkedHashMap<>();
        for (Place p : places(stage)) out.putAll(p.at(base.level(p.key)).blocks);
        for (Store s : stores) out.putAll(s.of(base.stuff(s.kind)));
        return out;
    }
}
