package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Unit;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Which clip a unit plays for each beat of a fight, how long it lasts and when it makes contact.
 *
 * <p>Three files: {@code rpg/clips.json} says which clips (a unit's by role, and by the move where a move has its own; a
 * list is taken in turn), {@code rpg/heroes.json}, where there is one, says the same for the party's classes, and
 * {@code rpg/clip_times.json} holds what {@code tools/clip_times.py} measured on the clips themselves. The stage player
 * asks here, so that an attack begins early enough for its blow to land on the hit's own moment, a hurt is over before
 * a held pose comes back, and the same is true of a creature's bite and a hero's axe.
 *
 * <p>A role a unit has no clip for falls to the nearest one it has ({@link #NEAREST}): a heavy hurt to a hurt, a cast to
 * a wind-up. A clip the table has not measured plays without a contact, as every clip did before: at its beat's start.
 */
public final class Clips {
    public static final String FILE = "rpg/clips.json", HEROES = "rpg/heroes.json", TIMES = "rpg/clip_times.json";

    /**
     * One clip. ms: how long one pass lasts (0: not measured; the shortest, where the client picks among variants, and longest
     * the longest of them). contact: how long after its start its blow lands, its shot
     * leaves or its head is thrown back (0: it has no such moment). loops: it plays on until something else plays. moving:
     * the legs run under it. still: how long the striking part stands still before its stroke. holds: a loop that reads as
     * one held pose.
     */
    public record Clip(String name, int ms, int longest, int contact, boolean loops, boolean moving, int still, boolean holds) {
        /** Plays nothing: clips.json's "" for a beat where a body keeps doing what it does. */
        public boolean none() {
            return name.isEmpty();
        }
    }

    /** What a unit does when nothing of its own is named for a role: the nearest thing it can do. */
    private static final Map<String, String> NEAREST = Map.ofEntries(
            Map.entry("hurt-heavy", "hurt"), Map.entry("hurt-burn", "hurt"), Map.entry("hurt-guard", "hurt"), Map.entry("hurt-told", "hurt"),
            Map.entry("cast", "windup"), Map.entry("break", "hurt-heavy"), Map.entry("enters", "windup"), Map.entry("rages", "enters"), Map.entry("ready", "guard"));

    /** The clips of one unit: the model its own sets are timed by, its clips by role, a move's own by role. */
    private record Kit(String model, Map<String, List<String>> clips, Map<String, Map<String, List<String>>> moves) {
        List<String> of(String role, String move) {
            Map<String, List<String>> own = move == null ? null : moves.get(move);
            List<String> c = own == null ? null : own.get(role);
            return c != null ? c : clips.get(role);
        }
    }

    private static final Kit NOBODY = new Kit("", Map.of(), Map.of());

    private final Map<String, Kit> units, heroes, bare;
    private final Kit player;
    private final Map<String, Clip> times;
    /** The class the player's own character is in this fight; null: everyone is one of the band's people. */
    private final String mine;

    private Clips(JsonObject clips, JsonObject heroFile, JsonObject measured) {
        units = new LinkedHashMap<>();
        heroes = new LinkedHashMap<>();
        bare = new LinkedHashMap<>();
        times = new LinkedHashMap<>();
        mine = null;
        for (Map.Entry<String, JsonElement> e : clips.getAsJsonObject("units").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            units.put(e.getKey(), kit(o, Json.str(o, "model", Json.str(o, "wears", Json.str(o, "role", "")))));     // whose own sets it plays
        }
        player = kit(clips.getAsJsonObject("player"), "Player");
        for (JsonObject from : new JsonObject[]{clips, heroFile}) {
            if (from == null || !Json.has(from, "heroes")) continue;
            for (Map.Entry<String, JsonElement> e : from.getAsJsonObject("heroes").entrySet()) {
                if (!e.getValue().isJsonObject()) continue;
                Kit k = kit(e.getValue().getAsJsonObject(), "Player");
                heroes.put(e.getKey(), k);
                if (from == clips) bare.put(e.getKey(), k);
            }
        }
        for (Map.Entry<String, JsonElement> e : measured.getAsJsonObject("clips").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            times.put(e.getKey(), new Clip(e.getKey(), Json.whole(o, "ms", 0), Json.whole(o, "longest", Json.whole(o, "ms", 0)), Json.whole(o, "contact", 0), Json.flag(o, "loops", false),
                    Json.flag(o, "moving", false), Json.whole(o, "still", 0), Json.flag(o, "holds", false)));
        }
    }

    private Clips(Clips of, String mine) {
        units = of.units;
        heroes = of.heroes;
        bare = of.bare;
        player = of.player;
        times = of.times;
        this.mine = mine;
    }

    /**
     * The same clips for a fight in which the hero of this class is the player's own character. A fight empties the player's
     * hand (world.Hotbars), and the character has the game's own model: it plays what clips.json names for the class, by
     * hand, and not what heroes.json names for the band's people, who hold their weapons and wear a model of ours.
     */
    public Clips barehanded(String cls) {
        return new Clips(this, cls);
    }

    /**
     * The same clips for a fight in which that player holds the weapon of the class (world.Hands): what heroes.json names for
     * the band's people. The clips their model adds to the player's (Hero...) are not on the player's own body, so they are
     * played from the item set that has the same files (Rpg_Band, tools/clips_rpg.py).
     */
    public Clips armed(String cls) {
        Kit band = heroes.get(cls);
        if (band == null) return barehanded(cls);
        Clips c = new Clips(this, cls);
        Map<String, Map<String, List<String>>> moves = new LinkedHashMap<>();
        for (Map.Entry<String, Map<String, List<String>>> m : band.moves.entrySet()) moves.put(m.getKey(), onThePlayer(m.getValue()));
        c.own = new Kit("Player", onThePlayer(band.clips), moves);
        return c;
    }

    private Map<String, List<String>> onThePlayer(Map<String, List<String>> roles) {
        Map<String, List<String>> out = new LinkedHashMap<>();
        for (Map.Entry<String, List<String>> e : roles.entrySet()) {
            List<String> names = new ArrayList<>();
            for (String n : e.getValue()) {
                if (!n.startsWith("Hero")) names.add(n);
                else if (times.containsKey(BAND + n)) names.add(BAND + n);
                else for (int i = 1; times.containsKey(BAND + n + i); i++) names.add(BAND + n + i);
            }
            if (!names.isEmpty()) out.put(e.getKey(), List.copyOf(names));
        }
        return out;
    }

    /** The item set with the band's own clips, for a body that has the player's own model. */
    private static final String BAND = "Rpg_Band:";
    /** The clips of the player's own hero when it holds its weapon; null: by hand. */
    private Kit own;

    private static Kit kit(JsonObject o, String model) {
        Map<String, Map<String, List<String>>> moves = new LinkedHashMap<>();
        if (Json.has(o, "moves")) {
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("moves").entrySet()) {
                if (e.getValue().isJsonObject()) moves.put(e.getKey(), roles(e.getValue().getAsJsonObject()));
            }
        }
        return new Kit(model, Json.has(o, "clips") ? roles(o.getAsJsonObject("clips")) : Map.of(), moves);
    }

    private static Map<String, List<String>> roles(JsonObject o) {
        Map<String, List<String>> out = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : o.entrySet()) {
            if (e.getKey().equals("about")) continue;
            List<String> names = new ArrayList<>();
            if (e.getValue().isJsonArray()) for (JsonElement c : e.getValue().getAsJsonArray()) names.add(c.getAsString());
            else names.add(e.getValue().getAsString());
            if (!names.isEmpty()) out.put(e.getKey(), List.copyOf(names));
        }
        return out;
    }

    private static Clips shipped;

    /** The clips in the jar, read once. */
    public static synchronized Clips defaults() {
        if (shipped == null) shipped = new Clips(file(FILE, true), file(HEROES, false), file(TIMES, true));
        return shipped;
    }

    /** From readers, for tests: clips.json and clip_times.json. */
    public static Clips read(Reader clips, Reader times) {
        return new Clips(JsonParser.parseReader(clips).getAsJsonObject(), null, JsonParser.parseReader(times).getAsJsonObject());
    }

    private static JsonObject file(String name, boolean must) {
        try (InputStream in = Clips.class.getClassLoader().getResourceAsStream(name)) {
            if (in == null) {
                if (must) throw new IllegalStateException(name + " is not in the jar");
                return null;
            }
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + name, e);
        }
    }

    private Kit kit(Unit u) {
        if (own != null && u.hero && u.def.name.equals(mine)) return own;
        if (u.hero) return (u.def.name.equals(mine) ? bare : heroes).getOrDefault(u.def.name, player);
        return units.getOrDefault(u.name, units.getOrDefault(u.def.name, NOBODY));
    }

    private List<String> names(Unit u, String role, String move) {
        Kit k = kit(u);
        for (String r = role; r != null; r = NEAREST.get(r)) {
            List<String> c = k.of(r, move);
            if (c == null && u.hero && k != player) c = player.of(r, move);
            if (c != null) return c;
        }
        return null;
    }

    /**
     * The clip this unit plays for a role in a move (null: no move in particular); null if it has none, nor anything
     * near it. turn: how many times it has played the role before, for a role with several clips: they are taken in turn,
     * so the same one never plays twice running.
     */
    public Clip of(Unit u, String role, String move, int turn) {
        List<String> names = names(u, role, move);
        return names == null ? null : named(u, names.get(Math.floorMod(turn, names.size())));
    }

    /**
     * How a body plays one move, in ms from the start of its wind-up. gather: the clip it gathers in. strike: the one it
     * strikes or lets go with, and starts: when that begins, so that its contact falls on moment (the hit of a blow that
     * runs in, else the leaving of the bolt). windup: how long the wind-up is, with what the strike needs added. whole: the
     * strike's own clip is the wind-up too (a howl, an axe brought up overhead), and gather is not played. run: it lets go
     * of its gathering as it sets off, which would hold its legs still.
     */
    public record Motion(Clip gather, Clip strike, int starts, int windup, int moment, boolean whole, boolean run) { }

    /** With less than this before a strike's clip begins, the strike's clip is the whole wind-up, ms: no clip is started to be cut off. */
    static final int MIN_GATHER = 150;

    /** casts: it gathers as for a spell or a shot (cast), else as for a blow (windup). beat: what else the wind-up waits for. turn: how often it has played a role. */
    public Motion motion(Unit u, String move, boolean casts, boolean dash, Actions.Plan p, int beat, java.util.function.ToIntFunction<String> turn) {
        String hits = dash ? "attack" : "release", gathers = casts ? "cast" : "windup";
        Clip strike = of(u, hits, move, turn.applyAsInt(hits)), gather = of(u, gathers, move, turn.applyAsInt(gathers));
        int lead = strike == null ? 0 : strike.contact(), run = dash ? p.travel : 0;
        int windup = Math.max(p.windup + beat, lead - run);
        int moment = windup + run, starts = lead > 0 ? moment - lead : windup;      // a clip with no contact to go by: as the travel begins
        boolean whole = lead > 0 && starts < MIN_GATHER;
        boolean legs = dash && lead > 0 && !whole && gather != null && !gather.none() && !gather.moving() && starts - windup > Actions.TICK;
        return new Motion(gather, strike, starts, windup, moment, whole, legs);
    }

    /** Does the unit have a clip of its own for this role, and not only something near it? */
    public boolean has(Unit u, String role, String move) {
        return kit(u).of(role, move) != null || u.hero && player.of(role, move) != null;
    }

    /** A clip by the name clips.json gives it, as this unit plays it: what was measured of it, or its name alone. */
    public Clip named(Unit u, String name) {
        Clip c = name.contains(":") ? times.get(name) : times.get(kit(u).model + "/" + name);
        return c != null ? new Clip(name, c.ms, c.longest, c.contact, c.loops, c.moving, c.still, c.holds) : new Clip(name, 0, 0, 0, false, false, 0, false);
    }

    /** What was measured of a clip by its key in clip_times.json (Set:Clip or Model/Clip), or null. */
    public Clip measured(String key) {
        return times.get(key);
    }

    /** Every clip this unit has of its own for a role that is a choice and not a turn (stand, stir); none if it has none. */
    public List<Clip> choice(Unit u, String role) {
        List<String> names = kit(u).of(role, null);
        List<Clip> out = new ArrayList<>();
        if (names != null) for (String n : names) out.add(named(u, n));
        return out;
    }

    /** The names of the units clips.json has clips for, and the classes the hero files have. */
    public Set<String> units() {
        return units.keySet();
    }

    public Set<String> heroes() {
        return heroes.keySet();
    }

    /** Every clip a unit's entry names, by role; a move's own as "Move.role". For the tests and the reel. */
    public Map<String, List<String>> all(String unit) {
        Kit k = units.containsKey(unit) ? units.get(unit) : heroes.getOrDefault(unit, unit.equals("player") ? player : NOBODY);
        Map<String, List<String>> out = new LinkedHashMap<>(k.clips);
        for (Map.Entry<String, Map<String, List<String>>> m : k.moves.entrySet()) {
            for (Map.Entry<String, List<String>> e : m.getValue().entrySet()) out.put(m.getKey() + "." + e.getKey(), e.getValue());
        }
        return out;
    }

    /** The key of a unit's clip in clip_times.json: its own sets are listed by model. */
    public String key(String unit, String clip) {
        if (clip.contains(":")) return clip;
        Kit k = units.get(unit);
        return (k != null ? k.model : "Player") + "/" + clip;
    }
}
