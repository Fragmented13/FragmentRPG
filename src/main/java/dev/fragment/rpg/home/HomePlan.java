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
    /** Who keeps the gate, and is one of the eleven himself. */
    public static final String KEEPER = "Tally";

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

    /** What somebody says; when: only after this has happened (won, lost, grown, first), "" for any time. Written "won|You walked in standing up.". */
    public record Line(String when, String text) {
        static Line of(String s) {
            int k = s.indexOf('|');
            return k < 0 ? new Line("", s) : new Line(s.substring(0, k), s.substring(k + 1));
        }
    }

    /** One of the people on a spot: the feet, the place they look at, what they do there (clips by that name), what they say, and the name over them. */
    public record Person(String who, double x, double y, double z, double lookX, double lookZ, String does, boolean arms, int from, int to, List<Line> lines, String plate) {
        Person at(Spot s, double lookX, double lookZ, String does) {
            return new Person(who, s.x, s.y, s.z, lookX, lookZ, does, false, from, to, lines, plate);
        }

        /** The same one, at something. */
        public Person at(BasePlan.Work w) {
            return new Person(who, w.x(), w.y(), w.z(), w.lookX(), w.lookZ(), w.does(), false, from, to, lines, plate);
        }
    }

    /**
     * What is different at somebody's place once their lost thing stands on the shelf, from a stage on: blocks; where they are then and what
     * they do (null: as before); what they say instead of the lines for any time; the name over them (null: their own).
     */
    public record Found(int from, Map<Cell, Block> cells, Spot at, String does, List<Line> lines, String plate) {
        Person of(Person p, int stage) {
            List<Line> says = new ArrayList<>(p.lines.stream().filter(l -> !l.when.isEmpty()).toList());
            says.addAll(lines);
            boolean there = stage >= from;
            Spot s = at != null && there ? at : new Spot(p.x, p.y, p.z, p.lookX, p.lookZ);
            return new Person(p.who, s.x, s.y, s.z, s.lookX, s.lookZ, does != null && there ? does : p.does, p.arms, p.from, p.to, List.copyOf(says), plate == null ? p.plate : plate);
        }
    }

    /** Where a run's stone lies; step: it is one of the stairs up to the gate. */
    public record Stone(Cell at, boolean step) { }

    /** A place somebody must be able to walk to, from a stage on: feet at (x, y, z). For the tests. */
    public record Goal(double x, double y, double z, int from) { }

    /** A light that turns, from a stage on: its columns in the order the opening goes round them, and what stands in one that is open, and shut. */
    public record Lamp(int from, String lit, String dark, List<List<Cell>> round) { }

    /** What a name of something somebody does stands for: the clips one after another, what is in the hand ("own": what they always carry), and what is heard of it, or null. */
    public record Doing(List<String> clips, String holds, Heard heard) { }

    /** A sound so long after a clip's start, and again every so many ms. */
    public record Heard(String sound, int at, int every) { }

    /** A place with a direction to look in. */
    public record Spot(double x, double y, double z, double lookX, double lookZ) { }

    private final List<Stage> stages = new ArrayList<>();
    private final List<Map<Cell, Block>> own = new ArrayList<>();
    private final List<Piece> pieces = new ArrayList<>();
    private final List<Person> people = new ArrayList<>();
    private final Map<String, Spot> spots = new LinkedHashMap<>();
    private final List<Stone> path = new ArrayList<>();
    private final List<Cell> shelf = new ArrayList<>();
    private final List<Spot> seats = new ArrayList<>();
    private final List<String> band = new ArrayList<>(), all = new ArrayList<>();
    private final Map<String, Block> things = new LinkedHashMap<>();
    private final Map<String, Goal> goals = new LinkedHashMap<>();
    private final Map<String, Found> found = new LinkedHashMap<>();
    private Lamp lamp;
    private BasePlan base;
    private final Map<String, Doing> does = new LinkedHashMap<>();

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
            String who = o.get("who").getAsString();
            h.people.add(new Person(who, at.get(0).getAsDouble(), at.get(1).getAsDouble(), at.get(2).getAsDouble(), looks.get(0).getAsDouble(), looks.get(1).getAsDouble(),
                    o.get("does").getAsString(), o.get("arms").getAsBoolean(), o.get("from").getAsInt(), o.get("to").getAsInt(), lines(o), who));
        }
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("found").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            Map<Cell, Block> put = new LinkedHashMap<>();
            for (JsonElement c : o.getAsJsonArray("cells")) put.put(cell(c.getAsJsonArray()), new Block(c.getAsJsonArray().get(3).getAsString(), c.getAsJsonArray().get(4).getAsInt()));
            JsonArray at = o.has("at") ? o.getAsJsonArray("at") : null, looks = at == null ? null : o.getAsJsonArray("looks");
            h.found.put(e.getKey(), new Found(o.get("from").getAsInt(), Map.copyOf(put), at == null ? null : new Spot(at.get(0).getAsDouble(), at.get(1).getAsDouble(), at.get(2).getAsDouble(), looks.get(0).getAsDouble(), looks.get(1).getAsDouble()),
                    o.has("does") ? o.get("does").getAsString() : null, lines(o), o.has("plate") ? o.get("plate").getAsString() : null));
        }
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("spots").entrySet()) {
            h.spots.put(e.getKey(), spot(e.getValue().getAsJsonArray()));
        }
        for (JsonElement e : plan.getAsJsonArray("path")) h.path.add(new Stone(cell(e.getAsJsonArray()), e.getAsJsonArray().size() > 3 && e.getAsJsonArray().get(3).getAsInt() == 1));
        for (JsonElement e : plan.getAsJsonArray("seats")) h.seats.add(spot(e.getAsJsonArray()));
        for (JsonElement e : plan.getAsJsonArray("band")) h.band.add(e.getAsString());
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("things").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            h.all.add(e.getKey());
            h.things.put(e.getKey(), new Block(a.get(0).getAsString(), a.get(1).getAsInt()));
        }
        for (JsonElement e : plan.getAsJsonArray("shelf")) h.shelf.add(cell(e.getAsJsonArray()));
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("goals").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            h.goals.put(e.getKey(), new Goal(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), a.get(3).getAsInt()));
        }
        if (plan.has("lamp")) {
            JsonObject l = plan.getAsJsonObject("lamp");
            List<List<Cell>> round = new ArrayList<>();
            for (JsonElement e : l.getAsJsonArray("round")) {
                List<Cell> column = new ArrayList<>();
                for (JsonElement c : e.getAsJsonArray()) column.add(cell(c.getAsJsonArray()));
                round.add(List.copyOf(column));
            }
            h.lamp = new Lamp(l.get("from").getAsInt(), l.get("lit").getAsString(), l.get("dark").getAsString(), List.copyOf(round));
        }
        h.base = BasePlan.of(plan, cells, HomePlan::cells);
        for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("does").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            List<String> clips = new ArrayList<>();
            for (JsonElement c : o.getAsJsonArray("clips")) clips.add(c.getAsString());
            JsonArray s = o.has("heard") ? o.getAsJsonArray("heard") : null;
            h.does.put(e.getKey(), new Doing(List.copyOf(clips), o.get("holds").getAsString(), s == null ? null : new Heard(s.get(0).getAsString(), s.get(1).getAsInt(), s.get(2).getAsInt())));
        }
        return h;
    }

    private static List<Line> lines(JsonObject o) {
        List<Line> out = new ArrayList<>();
        if (o.has("lines")) for (JsonElement l : o.getAsJsonArray("lines")) out.add(Line.of(l.getAsString()));
        return List.copyOf(out);
    }

    private static Spot spot(JsonArray a) {
        return new Spot(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), a.get(3).getAsDouble(), a.get(4).getAsDouble());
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

    /** What a name of something somebody does stands for, or null. */
    public Doing does(String name) {
        return does.get(name);
    }

    public java.util.Set<String> doings() {
        return java.util.Set.copyOf(does.keySet());
    }

    /** The places one raises, what else has a page, and the stores. */
    public BasePlan base() {
        return base;
    }

    /** Our own blocks at a stage; "Empty" is a cell cleared of what a piece of the game's brings there. */
    public Map<Cell, Block> own(int stage) {
        return own.get(Math.max(1, Math.min(own.size(), stage)) - 1);
    }

    /** Every piece there is, in the order they are set down. */
    public List<Piece> pieces() {
        return List.copyOf(pieces);
    }

    public List<Person> people(int stage, List<String> walked) {
        return people(stage, walked, List.of(), null);
    }

    /**
     * Who is home at a stage: the four who walked last sit round the fire (the plan's own four before anybody has), and
     * everybody else who lives here by then is at what they do. brought: whose things stand on the shelf; those live a little
     * differently. just: whose thing has only now come home, or null: that one and the keeper stand at the shelf with it.
     */
    public List<Person> people(int stage, List<String> walked, List<String> brought, String just) {
        List<Person> out = new ArrayList<>();
        List<String> sit = walked.isEmpty() ? band : walked.subList(0, Math.min(walked.size(), seats.size()));
        Spot owner = just == null ? null : spots.get("shelf:owner"), keeper = just == null ? null : spots.get("shelf:keeper");
        for (Person p : people) {
            if (out.stream().anyMatch(o -> o.who.equals(p.who))) continue;
            Found f = brought.contains(p.who) ? found.get(p.who) : null;
            int k = sit.indexOf(p.who);
            boolean lives = stage >= p.from && stage <= p.to;
            if (p.who.equals(just) && owner != null) {
                out.add((f == null ? p : f.of(p, stage)).at(owner, place(just).x + 0.5, place(just).z + 0.5, "watch"));
            } else if (keeper != null && lives && p.who.equals(KEEPER)) {
                out.add(p.at(keeper, keeper.lookX, keeper.lookZ, "watch"));
            } else if (k >= 0) {
                Spot s = seats.get(k);
                Person q = f == null ? p : f.of(p, 0);
                out.add(q.at(s, s.lookX, s.lookZ, "sit"));
            } else if (lives) {
                out.add(f == null ? p : f.of(p, stage));
            }
        }
        return out;
    }

    /** What stands at people's places at a stage because their things are on the shelf. */
    public Map<Cell, Block> found(int stage, List<String> brought) {
        Map<Cell, Block> out = new LinkedHashMap<>();
        for (String who : brought) {
            Found f = found.get(who);
            if (f != null && stage >= f.from) out.putAll(f.cells);
        }
        return out;
    }

    /** The places round the fire. */
    public List<Spot> seats() {
        return List.copyOf(seats);
    }

    /** The four who sit at the fire before anybody has walked. */
    public List<String> band() {
        return List.copyOf(band);
    }

    /** Everybody somebody's thing can come home for, in the order of the shelf's places. */
    public List<String> everybody() {
        return List.copyOf(all);
    }

    /** What stands on the shelf for somebody whose thing came home. */
    public Block thing(String who) {
        return things.get(who);
    }

    /** The shelf's place of somebody's thing, or null. */
    public Cell place(String who) {
        int k = all.indexOf(who);
        return k < 0 || k >= shelf.size() ? null : shelf.get(k);
    }

    public Spot spot(String name) {
        Spot s = spots.get(name);
        if (s == null) throw new IllegalArgumentException("home has no spot named " + name);
        return s;
    }

    /** A spot, or null if the plan has none of that name. */
    public Spot maybe(String name) {
        return spots.get(name);
    }

    /** Where a word hangs over something ("sign:" and its name), or null. */
    public Spot sign(String name) {
        return spots.get("sign:" + name);
    }

    /** Where the stones of the runs lie, the first run's first. */
    public List<Stone> path() {
        return List.copyOf(path);
    }

    /** The places one must be able to walk to at a stage, by name. */
    public Map<String, Goal> goals(int stage) {
        Map<String, Goal> out = new LinkedHashMap<>();
        goals.forEach((k, g) -> {
            if (stage >= g.from) out.put(k, g);
        });
        return out;
    }

    /** The light that turns at a stage, or null. */
    public Lamp lamp(int stage) {
        return lamp == null || stage < lamp.from ? null : lamp;
    }

    /** The places on the shelf. */
    public List<Cell> shelf() {
        return List.copyOf(shelf);
    }
}
