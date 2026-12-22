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
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The scenes round a fight, from {@code rpg/moments.json}: a boss comes in, gets its second wind, falls; a fight opens, is
 * won, is lost. Data, not code: a boss of any land has them by standing in the rules with the role MINI or BOSS, and says
 * in the file only what is its own (a line, a voice, a scene of its own). {@link StagePlayer} writes a scene as one beat of
 * SCENE cues, among the fight's own, so a test can read when what happens, and the world side can cut it short.
 */
public final class Moments {
    public static final String FILE = "rpg/moments.json";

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
    }

    /** A scene: its name in the file, how long it takes, its beats in order. */
    public record Scene(String name, int length, List<Beat> beats) { }

    /** Where the camera stands for one body, in shares of its height: ahead of its face, to its left, above the floor, and how high on it it looks. */
    public record Shot(double ahead, double side, double up, double look) { }

    /** What one boss says of itself. */
    public record Star(String line, String voice, String ground, Map<String, String> scenes) { }

    private static final Star NOBODY = new Star(null, null, null, Map.of());

    private final Map<String, Scene> scenes = new LinkedHashMap<>();
    private final Map<String, Shot> shots = new LinkedHashMap<>();
    private final Map<String, Star> stars = new LinkedHashMap<>();
    public final String horn;

    private Moments(JsonObject o) {
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("shots").entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            JsonObject s = e.getValue().getAsJsonObject();
            shots.put(e.getKey(), new Shot(Json.num(s, "ahead", 1), Json.num(s, "side", 0), Json.num(s, "up", 0.5), Json.num(s, "look", 0.6)));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("scenes").entrySet()) {
            JsonObject s = e.getValue().getAsJsonObject();
            List<Beat> beats = new ArrayList<>();
            for (JsonElement b : s.getAsJsonArray("beats")) {
                JsonObject j = b.getAsJsonObject();
                beats.add(new Beat(Json.whole(j, "at", 0), Json.str(j, "do", ""), j));
            }
            beats.sort(java.util.Comparator.comparingInt(Beat::at));
            scenes.put(e.getKey(), new Scene(e.getKey(), Json.whole(s, "length", 0), List.copyOf(beats)));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("bosses").entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            JsonObject s = e.getValue().getAsJsonObject();
            Map<String, String> own = new LinkedHashMap<>();
            if (Json.has(s, "scenes")) for (Map.Entry<String, JsonElement> x : s.getAsJsonObject("scenes").entrySet()) own.put(x.getKey(), x.getValue().getAsString());
            stars.put(e.getKey(), new Star(Json.str(s, "line", null), Json.str(s, "voice", null), Json.str(s, "ground", null), Map.copyOf(own)));
        }
        horn = Json.str(o, "horn", null);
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

    /** What a boss does at a moment (enters, second, falls): a scene of its own, else the one of its rank; null for an ordinary enemy. */
    public Scene of(Unit u, String moment) {
        if (!star(u)) return null;
        String own = about(u).scenes().get(moment);
        return scenes.get(own != null ? own : moment + (u.def.role == UnitDef.Role.BOSS ? "-boss" : "-mini"));
    }

    /** Is this one of the enemies that have moments of their own: a mini-boss or a boss of the rules? */
    public static boolean star(Unit u) {
        return u != null && u.side == Unit.ENEMIES && u.def.role != UnitDef.Role.NORMAL;
    }

    public Star about(Unit u) {
        return stars.getOrDefault(u.def.name, NOBODY);
    }

    public Shot shot(String name) {
        return shots.get(name);
    }

    public Map<String, Scene> scenes() {
        return Collections.unmodifiableMap(scenes);
    }

    public Map<String, Star> stars() {
        return Collections.unmodifiableMap(stars);
    }
}
