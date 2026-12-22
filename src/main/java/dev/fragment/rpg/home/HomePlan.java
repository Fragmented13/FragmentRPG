package dev.fragment.rpg.home;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What home looks like at each of its stages: our own blocks, the pieces of the game's that are fetched by name, who
 * stands where, the path the runs are laid on and the shelf's places (rpg/home.json and rpg/home_cells.json, both written
 * by tools/home.py). y 0 is the ground's top layer; where that lies in the world is the world's own business.
 */
public final class HomePlan {
    public static final String FILE = "rpg/home.json", CELLS = "rpg/home_cells.json";

    /** A block's name (a state as the game writes it, *Id_State_Definitions_State) and its rotation index, 0 to 63. */
    public record Block(String name, int rotation) {
        public boolean nothing() {
            return name.equals("Empty");
        }
    }

    public record Cell(int x, int y, int z) { }

    /** A stage: what it is called, what a player is told of it, and how many steps lead to it. */
    public record Stage(int number, String key, String name, String line, int steps) { }

    /**
     * Something set down whole: one of the game's prefabs (prefab), or cells of our own that move (cells). It stands from
     * one stage to another; with a drift it is seen before that too, so many blocks off for every step still to go.
     */
    public record Piece(String key, String prefab, Map<Cell, Block> cells, Cell at, int turn, List<String> leave, int from, int to, int[] drift) {
        /** Whether it stands at a stage; and where, for one that still drifts: null when it is not to be seen. */
        public Cell where(int stage, int left) {
            if (stage >= from && stage <= to) return at;
            if (drift == null || stage != from - 1 || left <= 0) return null;
            return new Cell(at.x + drift[0] * left, at.y + drift[1] * left, at.z + drift[2] * left);
        }
    }

    /** One of the people on a spot: the feet, the column they look at, what they do there (clips by that name), and what they say. */
    public record Person(String who, double x, double y, double z, double lookX, double lookZ, String does, boolean arms, int from, int to, List<String> lines) { }

    /** A place with a direction to look in. */
    public record Spot(double x, double y, double z, double lookX, double lookZ) { }

    private final List<Stage> stages = new ArrayList<>();
    private final List<Map<Cell, Block>> own = new ArrayList<>();
    private final List<Piece> pieces = new ArrayList<>();
    private final List<Person> people = new ArrayList<>();
    private final Map<String, Spot> spots = new LinkedHashMap<>();
    private final List<Cell> path = new ArrayList<>(), shelf = new ArrayList<>();

    private HomePlan() { }

    public static HomePlan load() {
        return of(read(FILE), read(CELLS));
    }

    private static JsonObject read(String file) {
        try (Reader r = new InputStreamReader(HomePlan.class.getClassLoader().getResourceAsStream(file), StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(r).getAsJsonObject();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    static HomePlan of(JsonObject plan, JsonObject cells) {
        HomePlan h = new HomePlan();
        for (JsonElement e : plan.getAsJsonArray("stages")) {
            JsonObject o = e.getAsJsonObject();
            h.stages.add(new Stage(h.stages.size() + 1, o.get("key").getAsString(), o.get("name").getAsString(), o.get("line").getAsString(), o.get("steps").getAsInt()));
        }
        Map<Cell, Block> before = Map.of();
        for (JsonElement e : cells.getAsJsonArray("stages")) {             // each writes down only what differs from the one before
            Map<Cell, Block> now = new LinkedHashMap<>(before);
            for (Map.Entry<Cell, Block> c : cells(e.getAsJsonObject()).entrySet()) {
                if (c.getValue().name().isEmpty()) now.remove(c.getKey());
                else now.put(c.getKey(), c.getValue());
            }
            h.own.add(now);
            before = now;
        }
        JsonObject moving = cells.getAsJsonObject("pieces");
        for (JsonElement e : plan.getAsJsonArray("pieces")) {
            JsonObject o = e.getAsJsonObject();
            String key = o.get("key").getAsString();
            List<String> leave = new ArrayList<>();
            if (o.has("leave")) for (JsonElement l : o.getAsJsonArray("leave")) leave.add(l.getAsString());
            int[] drift = null;
            if (o.has("drift")) {
                JsonArray d = o.getAsJsonArray("drift");
                drift = new int[]{d.get(0).getAsInt(), d.get(1).getAsInt(), d.get(2).getAsInt()};
            }
            boolean ours = !o.has("prefab");
            h.pieces.add(new Piece(key, ours ? null : o.get("prefab").getAsString(), ours ? cells(moving.getAsJsonObject(o.get("cells").getAsString())) : Map.of(), cell(o.getAsJsonArray("at")),
                    o.has("turn") ? o.get("turn").getAsInt() : 0, List.copyOf(leave), o.get("from").getAsInt(), o.get("to").getAsInt(), drift));
        }
        for (JsonElement e : plan.getAsJsonArray("people")) {
            JsonObject o = e.getAsJsonObject();
            JsonArray at = o.getAsJsonArray("at"), looks = o.getAsJsonArray("looks");
            List<String> lines = new ArrayList<>();
            if (o.has("lines")) for (JsonElement l : o.getAsJsonArray("lines")) lines.add(l.getAsString());
            h.people.add(new Person(o.get("who").getAsString(), at.get(0).getAsDouble(), at.get(1).getAsDouble(), at.get(2).getAsDouble(), looks.get(0).getAsDouble(), looks.get(1).getAsDouble(),
                    o.get("does").getAsString(), o.get("arms").getAsBoolean(), o.get("from").getAsInt(), o.get("to").getAsInt(), List.copyOf(lines)));
        }
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("spots").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            h.spots.put(e.getKey(), new Spot(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), a.get(3).getAsDouble(), a.get(4).getAsDouble()));
        }
        for (JsonElement e : plan.getAsJsonArray("path")) h.path.add(cell(e.getAsJsonArray()));
        for (JsonElement e : plan.getAsJsonArray("shelf")) h.shelf.add(cell(e.getAsJsonArray()));
        return h;
    }

    private static Cell cell(JsonArray a) {
        return new Cell(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt());
    }

    /** A palette and runs along x: x, y, z, how many, which of the palette. */
    private static Map<Cell, Block> cells(JsonObject o) {
        List<Block> names = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("palette")) {
            if (e.isJsonArray()) names.add(new Block(e.getAsJsonArray().get(0).getAsString(), e.getAsJsonArray().get(1).getAsInt()));
            else names.add(new Block(e.getAsString(), 0));
        }
        Map<Cell, Block> out = new LinkedHashMap<>();
        JsonArray r = o.getAsJsonArray("runs");
        for (int i = 0; i + 4 < r.size(); i += 5) {
            int x = r.get(i).getAsInt(), y = r.get(i + 1).getAsInt(), z = r.get(i + 2).getAsInt(), n = r.get(i + 3).getAsInt();
            Block b = names.get(r.get(i + 4).getAsInt());
            for (int k = 0; k < n; k++) out.put(new Cell(x + k, y, z), b);
        }
        return out;
    }

    public List<Stage> stages() {
        return List.copyOf(stages);
    }

    public Stage stage(int number) {
        return stages.get(Math.max(1, Math.min(stages.size(), number)) - 1);
    }

    /** The stage home has reached after so many steps. */
    public int reached(int steps) {
        int n = 1;
        for (Stage s : stages) if (steps >= s.steps) n = s.number;
        return n;
    }

    /** How many steps lead from here to the next stage; 0 at the last. */
    public int left(int steps) {
        int n = reached(steps);
        return n >= stages.size() ? 0 : stages.get(n).steps - steps;
    }

    /** Our own blocks at a stage; "Empty" is a cell cleared of what a piece of the game's brings there. */
    public Map<Cell, Block> own(int stage) {
        return own.get(Math.max(1, Math.min(own.size(), stage)) - 1);
    }

    /** Every piece there is, in the order they are set down. */
    public List<Piece> pieces() {
        return List.copyOf(pieces);
    }

    /** Who is home at a stage. */
    public List<Person> people(int stage) {
        List<Person> out = new ArrayList<>();
        for (Person p : people) if (stage >= p.from && stage <= p.to) out.add(p);
        return out;
    }

    public Spot spot(String name) {
        Spot s = spots.get(name);
        if (s == null) throw new IllegalArgumentException("home has no spot named " + name);
        return s;
    }

    /** Where the stones of the runs lie, the first run's first. */
    public List<Cell> path() {
        return List.copyOf(path);
    }

    /** The places on the shelf. */
    public List<Cell> shelf() {
        return List.copyOf(shelf);
    }
}
