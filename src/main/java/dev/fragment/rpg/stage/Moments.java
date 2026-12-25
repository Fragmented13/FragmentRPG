package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The scenes round a fight, from {@code rpg/moments.json}: a boss comes in, does the thing it is feared for, turns at half its
 * health, falls; a fight opens, is won, is lost. Data, not code: a boss of any land has them by standing in the rules with the
 * role MINI or BOSS, and says in the file what is its own (scenes, a line for each, its sounds). {@link StagePlayer} writes a
 * scene as one beat of cues of its own ({@link Cue#scene}) among the fight's, so a test can read when what happens; the world
 * side plays them and can cut them short, and {@link Held} sees to it that whatever a scene took is given back.
 *
 * <p>A boss's scene is shown once in a run ({@link #key}): fought again after a loss it comes in as anybody does.
 */
public final class Moments {
    public static final String FILE = "rpg/moments.json";

    /** A boss comes in; it shows a blow that winds up, for the first time; it is at half its health; it falls. */
    public static final String ENTERS = "enters", TOLD = "told", HALF = "half", FALLS = "falls";
    /** (FOES) What the lands' bosses have in place of a half: he drops to his knees, he rises raging, he has had enough, the giant is free. */
    public static final String KNEELS = "kneels", RISES = "rises", ENOUGH = "enough", FREED = "freed";
    /** The fight is won. */
    public static final String WON = "won";
    /** An ordinary enemy of a kind the player has never met is shown to him as the fight opens; no more than so many a fight. */
    public static final String MEETS = "meets";
    public static final int MEET_MOST = 2;

    /** One thing a scene does: when, what (the file's do), and whatever else it says. */
    public record Beat(int at, String does, JsonObject says) {
        public int ms() {
            return Json.whole(says, "ms", 0);
        }

        public double num(String key, double def) {
            return Json.num(says, key, def);
        }

        public String str(String key) {
            return Json.str(says, key, null);
        }

        public boolean flag(String key) {
            return Json.flag(says, key, false);
        }

        /** The i-th of a list of numbers, or def where there is none. */
        double nth(String key, int i, double def) {
            return Json.has(says, key) && i < says.getAsJsonArray(key).size() ? says.getAsJsonArray(key).get(i).getAsDouble() : def;
        }

        int many(String key) {
            return Json.has(says, key) ? says.getAsJsonArray(key).size() : 0;
        }
    }

    /**
     * A scene: its name in the file, how long it takes, how long if another follows at once (the same about another, or after a boss's fall the won one: its beats that
     * say last are left out then), how long after its beginning the one that falls in it lies down (until then its body does what the scene has it do), its beats in order.
     */
    public record Scene(String name, int length, int on, int down, List<Beat> beats) {
        /** How many blocks behind its seat the one it is about begins, if it walks into it; 0: it stands there. */
        public double from() {
            for (Beat b : beats) if (b.does.equals("comes")) return b.num("from", 4);
            return 0;
        }

        /** Nobody sees the one it is about before it comes: it comes out of something the scene stands there (a hole in the air, a bud of roots). */
        public boolean hidden() {
            for (Beat b : beats) if (b.does.equals("comes")) return b.flag("hidden");
            return false;
        }
    }

    /**
     * Where the camera stands for one body, in shares of its height: ahead of its face, to its left, above the floor, and how
     * high on it it looks; or, over: behind the shoulder of the one of the band the scene has picked; or, band: before the whole band, in blocks ({@link Shots}).
     * alone: nobody of the other side is in the picture before it, not even a head at its lower edge.
     */
    public record Shot(double ahead, double side, double up, double look, boolean over, boolean band, boolean alone) {
        public Shot(double ahead, double side, double up, double look, boolean over) {
            this(ahead, side, up, look, over, false, false);
        }
    }

    /** What one boss says of itself: a scene of its own by moment, the line that stands under its name in it, its sounds, what they take of it (a piece of rpg/pieces.json). */
    public record Star(Map<String, String> scenes, Map<String, String> lines, Map<String, String> sounds, UnitDef.Role as, String trophy) { }

    private static final Star NOBODY = new Star(Map.of(), Map.of(), Map.of(), UnitDef.Role.NORMAL, null);

    /** What the key of a look on the ground begins with: laid by a scene, to go with it; or kept until the fight is over. */
    public static final String OURS = "scene/", KEPT = "kept/";

    static boolean kept(String groundKey) {
        return groundKey != null && groundKey.startsWith(KEPT);
    }

    private final Map<String, Scene> scenes = new LinkedHashMap<>();
    private final Map<String, Shot> shots = new LinkedHashMap<>();
    private final Map<String, Star> stars = new LinkedHashMap<>();
    private final Map<String, String> sounds, meets;
    /** How a fight is won: the scenes for an ordinary one, a mini-boss's and a boss's, taken in turn. */
    private final Map<String, List<String>> wins = new LinkedHashMap<>();

    private Moments(JsonObject o) {
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("shots").entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            JsonObject s = e.getValue().getAsJsonObject();
            shots.put(e.getKey(), new Shot(Json.num(s, "ahead", 1), Json.num(s, "side", 0), Json.num(s, "up", 0.5), Json.num(s, "look", 0.6), Json.flag(s, "over", false), Json.flag(s, "band", false), Json.flag(s, "alone", false)));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("scenes").entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            JsonObject s = e.getValue().getAsJsonObject();
            List<Beat> beats = new ArrayList<>();
            for (JsonElement b : s.getAsJsonArray("beats")) {
                JsonObject j = b.getAsJsonObject();
                beats.add(new Beat(Json.whole(j, "at", 0), Json.str(j, "do", ""), j));
            }
            beats.sort(Comparator.comparingInt(Beat::at));
            scenes.put(e.getKey(), new Scene(e.getKey(), Json.whole(s, "length", 0), Json.whole(s, "on", Json.whole(s, "length", 0)), Json.whole(s, "down", 0), List.copyOf(beats)));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("bosses").entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            JsonObject s = e.getValue().getAsJsonObject();
            stars.put(e.getKey(), new Star(words(s, "scenes"), words(s, "lines"), words(s, "sounds"), Json.has(s, "as") ? Json.word(UnitDef.Role.class, Json.str(s, "as", null), FILE + ", " + e.getKey()) : UnitDef.Role.NORMAL, Json.str(s, "trophy", null)));
        }
        for (String rank : List.of("fight", "mini", "boss")) {
            List<String> all = new ArrayList<>();
            for (JsonElement x : o.getAsJsonObject("wins").getAsJsonArray(rank)) all.add(x.getAsString());
            wins.put(rank, List.copyOf(all));
        }
        sounds = words(o, "sounds");
        Map<String, String> m = new LinkedHashMap<>(words(o, "meets"));
        m.remove("about");
        meets = Collections.unmodifiableMap(m);
    }

    private static Map<String, String> words(JsonObject o, String key) {
        Map<String, String> out = new LinkedHashMap<>();
        if (Json.has(o, key)) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject(key).entrySet()) out.put(e.getKey(), e.getValue().getAsString());
        return Collections.unmodifiableMap(out);
    }

    private static Moments shipped;

    /** The moments in the jar, read once. */
    public static synchronized Moments defaults() {
        if (shipped != null) return shipped;
        try (InputStream in = Moments.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            return shipped = new Moments(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
    }

    /** A scene by its name in the file; null for none. */
    public Scene scene(String name) {
        return scenes.get(name);
    }

    /**
     * What a boss does at a moment (enters, told, half, falls): a scene of its own, else the one of its rank; null for an ordinary
     * enemy, and where it has none.
     */
    public Scene of(Unit u, String moment) {
        if (!star(u)) return null;
        String own = about(u).scenes.get(moment);
        return scenes.get(own != null ? own : moment + (role(u) == UnitDef.Role.BOSS ? "-boss" : "-mini"));
    }

    /** Is this one of the enemies that have moments of their own: a mini-boss or a boss of the rules? */
    public static boolean star(Unit u) {
        return u != null && u.side == Unit.ENEMIES && role(u) != UnitDef.Role.NORMAL;
    }

    /** What it stands in the rules as; of the lands' creatures the rules do not say it, and the file does ("as"). */
    public static UnitDef.Role role(Unit u) {
        return u.def.role != UnitDef.Role.NORMAL ? u.def.role : defaults().about(u).as;
    }

    /** The scene a won fight ends with: a boss's own, else the next of those of its size; nth: how many the run has won before it, so that no two running are the same. */
    public Scene won(Unit star, int nth) {
        String own = star == null ? null : about(star).scenes.get(WON);
        if (own != null) return scenes.get(own);
        List<String> all = wins.get(star == null ? "fight" : role(star) == UnitDef.Role.BOSS ? "boss" : "mini");
        return scenes.get(all.get(Math.floorMod(nth, all.size())));
    }

    public Map<String, List<String>> wins() {
        return Collections.unmodifiableMap(wins);
    }

    /** What a run remembers of a boss's moment, so that it is not shown twice: "Trork Chieftain/enters". */
    public static String key(Unit u, String moment) {
        return u.def.name + "/" + moment;
    }

    /**
     * The scene a fight against these enemies opens with, or null. seen: what the run has shown already (keys): a boss that came
     * in once stands there the next time as any enemy does.
     */
    public Scene opening(Unit star, Collection<String> seen) {
        if (star == null || seen.contains(key(star, ENTERS))) return scene("opens");
        return of(star, ENTERS);
    }

    /** The fight's boss, or its mini-boss, or null. */
    public static Unit starOf(Collection<Unit> foes) {
        Unit s = null;
        for (Unit f : foes) if (star(f) && (s == null || role(f) == UnitDef.Role.BOSS)) s = f;
        return s;
    }

    public Star about(Unit u) {
        return stars.getOrDefault(u.def.name, NOBODY);
    }

    /** A sound of a scene: the boss's own of that name, else the one for all; null for none. */
    public String sound(Unit star, String name) {
        String own = star == null ? null : about(star).sounds.get(name);
        return own != null ? own : sounds.get(name);
    }

    /** A line of a scene as it is read where none of it can be gold: without the stars round what to do about it (rpg/moments.json, meets). */
    public static String plain(String said) {
        return said == null ? null : said.replace("*", "");
    }

    /** What a player is told of an ordinary enemy the first time he meets one, by its name in the rules; what to do about it stands between two stars. */
    public Map<String, String> meets() {
        return meets;
    }

    /**
     * Whom of these he meets for the first time, one of each kind, in their order and no more than {@link #MEET_MOST}: they are shown to him before the
     * first round. known: the names of all he has met; null: nobody is shown. Whoever has a coming in of its own is not among them.
     */
    public List<Unit> strangers(Collection<Unit> foes, Collection<String> known) {
        List<Unit> out = new ArrayList<>();
        java.util.Set<String> seen = new java.util.HashSet<>();
        if (known != null) for (Unit e : foes) {
            if (out.size() < MEET_MOST && e.hp > 0 && !star(e) && meets.containsKey(e.def.name) && !known.contains(e.def.name) && seen.add(e.def.name)) out.add(e);
        }
        return out;
    }

    public Shot shot(String name) {
        return shots.get(name);
    }

    /** The same, as it is for one creature: "whole: Goblin Guardian" is where he is seen whole from. In front of him he holds a door, and his card showed a door (his game, Dec 24). */
    public Shot shot(String name, String creature) {
        Shot own = shots.get(name + ": " + creature);
        return own != null ? own : shots.get(name);
    }

    public Map<String, Scene> scenes() {
        return Collections.unmodifiableMap(scenes);
    }

    public Map<String, Star> stars() {
        return Collections.unmodifiableMap(stars);
    }

    /** The boss a tester means by these words ("golem", "void guardian", "eye"): the one whose name has most of them, or null. */
    public String boss(List<String> words) {
        String best = null;
        int most = 0;
        for (String name : stars.keySet()) {
            List<String> own = List.of(name.toLowerCase(java.util.Locale.ROOT).split(" "));
            int n = (int) words.stream().filter(w -> own.contains(w.toLowerCase(java.util.Locale.ROOT))).count();
            if (n > most) {
                best = name;
                most = n;
            }
        }
        return best;
    }

    /** All moments a boss has, in the order they come, and the won picture. */
    public List<String> momentsOf(String boss) {
        List<String> out = new ArrayList<>(stars.getOrDefault(boss, NOBODY).scenes().keySet());
        out.add("won");
        return out;
    }

    /**
     * Which hour of the day a scene's light runs to: that hour of the evening, or its mirror in the morning (the sun as low on
     * the other side), whichever is nearer. So a fight at dawn is not taken through a whole night and back.
     */
    public static double hour(double evening, double now) {
        double morning = 24 - evening;
        return Math.abs(way(now, morning)) < Math.abs(way(now, evening)) ? morning : evening;
    }

    /** From one hour to another the short way round the clock, in hours: under 0 it goes back. */
    public static double way(double from, double to) {
        double d = (to - from) % 24;
        return d > 12 ? d - 24 : d < -12 ? d + 24 : d;
    }
}
