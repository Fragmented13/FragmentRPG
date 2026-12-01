package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The world's data files: {@code rpg/stage.json} (seats, camera spots), {@code rpg/clips.json} (which clip plays a
 * cue's role for each unit) and {@code rpg/look.json} (Hytale's own particle systems and sounds standing in for ours).
 * Read once from the jar; a name that is not in the game is skipped where it is used, and logged once.
 */
final class Look {
    /** A clip: a model's animation set ({@code set} null), or a clip of an item-animation set. */
    record Clip(String set, String name) {
        static Clip parse(String s) {
            if (s == null || s.isBlank()) return null;
            int c = s.indexOf(':');
            return c < 0 ? new Clip(null, s) : new Clip(s.substring(0, c), s.substring(c + 1));
        }

        @Override
        public String toString() {
            return set == null ? name : set + ":" + name;
        }
    }

    /** One unit's look: its NPC role, its clips and its own sounds by cue role, and how long its Death clip lasts. */
    record UnitLook(String role, Map<String, Clip> clips, Map<String, String> sounds, int downMs) { }

    final JsonObject stage, clips, look;
    private final Map<String, UnitLook> units = new HashMap<>();
    final UnitLook player;
    final List<String> check1 = new ArrayList<>();

    private Look(JsonObject stage, JsonObject clips, JsonObject look) {
        this.stage = stage;
        this.clips = clips;
        this.look = look;
        for (Map.Entry<String, JsonElement> e : clips.getAsJsonObject("units").entrySet()) {
            units.put(e.getKey(), unit(e.getValue().getAsJsonObject()));
        }
        player = unit(clips.getAsJsonObject("player"));
        for (JsonElement e : clips.getAsJsonArray("check1")) check1.add(e.getAsString());
    }

    private static UnitLook unit(JsonObject o) {
        Map<String, Clip> c = new HashMap<>();
        Map<String, String> s = new HashMap<>();
        if (o.has("clips")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("clips").entrySet()) c.put(e.getKey(), Clip.parse(e.getValue().getAsString()));
        if (o.has("sounds")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("sounds").entrySet()) s.put(e.getKey(), e.getValue().getAsString());
        return new UnitLook(o.has("role") ? o.get("role").getAsString() : null, c, s, o.has("downMs") ? o.get("downMs").getAsInt() : 1000);
    }

    static Look load() {
        return new Look(read("rpg/stage.json"), read("rpg/clips.json"), read("rpg/look.json"));
    }

    private static JsonObject read(String file) {
        try (InputStream in = Look.class.getClassLoader().getResourceAsStream(file)) {
            if (in == null) throw new IllegalStateException(file + " is not in the jar");
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + file, e);
        }
    }

    /** The look of a unit by its name in the rules (Wolf, Skeleton Archer ...); null if clips.json has none. */
    UnitLook unit(String rulesName) {
        return units.get(rulesName);
    }

    /** A particle system for an effect role, by element or keyword (or the role's one system); null for none. */
    String effect(String role, String key) {
        JsonObject fx = look.getAsJsonObject("effects");
        if (!fx.has(role)) return null;
        JsonElement e = fx.get(role);
        if (e.isJsonPrimitive()) return e.getAsString();
        JsonObject by = e.getAsJsonObject();
        if (key != null && by.has(key)) return by.get(key).getAsString();
        return by.has("plain") ? by.get("plain").getAsString() : null;
    }

    /** How long an effect role's system may play, in seconds; 0 for as authored. */
    float seconds(String role) {
        JsonObject s = look.getAsJsonObject("seconds");
        return s.has(role) ? s.get(role).getAsFloat() : 0f;
    }

    /** A sound for a cue's role, by element or keyword; null for none. */
    String sound(String role, String key) {
        JsonObject snd = look.getAsJsonObject("sounds");
        if (!snd.has(role)) return null;
        JsonElement e = snd.get(role);
        if (e.isJsonPrimitive()) return e.getAsString();
        JsonObject by = e.getAsJsonObject();
        if (key != null && by.has(key)) return by.get(key).getAsString();
        return by.has("plain") ? by.get("plain").getAsString() : null;
    }

    /** The damage cause whose number colour stands for an element. */
    String cause(String element) {
        JsonObject c = look.getAsJsonObject("causes");
        return element != null && c.has(element) ? c.get(element).getAsString() : "Physical";
    }

    // ---- the interface kit (look.json "kit"): what the fight's interface shows for a unit, a class and a move

    private JsonObject kit(String part) {
        JsonObject k = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return k != null && k.has(part) && k.get(part).isJsonObject() ? k.getAsJsonObject(part) : new JsonObject();
    }

    /** True: a creature's face is the game's own picture of it. False: its plain mark. */
    boolean portraits() {
        JsonObject k = look.has("kit") ? look.getAsJsonObject("kit") : null;
        return k == null || !k.has("portraits") || k.get("portraits").getAsBoolean();
    }

    /**
     * A creature's head in the game's own 128 px picture of it, by its role: x, y and the side of a square. Null: its
     * whole picture is shown.
     */
    int[] head(String role) {
        JsonObject h = kit("heads");
        if (role == null || !h.has(role) || !h.get(role).isJsonArray()) return null;
        var a = h.getAsJsonArray(role);
        return new int[]{a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
    }

    /** How the game's own pictures are shown: not at all, whole, or cut to the head where look.json names one. */
    BattleHud.Pics pics() {
        if (!portraits()) return BattleHud.Pics.NONE;
        for (String key : kit("heads").keySet()) if (!key.equals("about")) return BattleHud.Pics.HEADS;
        return BattleHud.Pics.WHOLE;
    }

    /** The plain mark for a kind of creature, by the rules' name: one of the kit's Mark_ textures. */
    String mark(String rulesName) {
        JsonObject m = kit("marks");
        return "Mark_" + (rulesName != null && m.has(rulesName) ? m.get(rulesName).getAsString() : "Skull");
    }

    /** A class's mark (Face_Mage), or null if look.json names none. */
    String classFace(String className) {
        JsonObject f = kit("faces");
        return className != null && f.has(className) ? f.get(className).getAsString() : null;
    }

    /** A move's key in the kit (Frost Bolt is FrostBolt), or null for a move with no picture yet. */
    String moveKey(String move) {
        JsonObject m = kit("moves");
        return move != null && m.has(move) ? m.get(move).getAsString() : null;
    }

    double num(String key, double def) {
        return stage.has(key) ? stage.get(key).getAsDouble() : def;
    }

    JsonObject camera() {
        return stage.getAsJsonObject("camera");
    }

    static double[] pair(JsonElement e) {
        var a = e.getAsJsonArray();
        return new double[]{a.get(0).getAsDouble(), a.get(1).getAsDouble()};
    }
}
