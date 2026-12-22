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

/** The lands a run walks through, from rpg/lands.json: which of the game's generated lands, its light, its road and its dress. A new land is an entry there. */
final class Lands {
    private Lands() { }

    /**
     * instance: the game's land by name. from: where the stretch begins that is searched for a road (x, z), or nothing: round
     * the land's own spawn point. length, width: that stretch; wide: how wide it is searched beyond its beginning, where there is time to make more of it. hour, sunHeight, sunAngle, weather: the light one arrives in. path, side: the
     * road's middle and its edges, one picked a block ("" lets the land's own ground show). lampEvery, lampAside: a light
     * every so many blocks, so many from its middle. dress: what a site's "@role" is in this land (a prefab with slashes, a
     * block or one of our "#builds"; "@N" after it if its front looks north and not south).
     */
    record Def(String key, String name, String line, String instance, List<Integer> from, int length, int width, int wide, boolean island, double hour, float sunHeight, float sunAngle,
               String weather, List<String> path, List<String> side, String fill, String planks, int lampEvery, int lampAside, Map<String, List<String>> dress) {
        Def as(String instance) {
            return new Def(instance, name(instance), line, instance, List.of(), length, width, wide, instance.startsWith("Portals/"), hour, sunHeight, sunAngle, weather, path, side, fill, planks,
                    lampEvery, lampAside, dress);
        }

        private static String name(String instance) {
            return instance.substring(instance.lastIndexOf('/') + 1).replaceFirst("^(Zone\\d_|Debug_|Portals_)", "").replace('_', ' ');
        }
    }

    /** "Name_[1-9]": the prefabs Name_001 to Name_009. */
    private static final java.util.regex.Pattern RANGE = java.util.regex.Pattern.compile("(.*)\\[(\\d+)-(\\d+)](.*)");
    private static final Map<String, Def> ALL = load();

    static List<String> keys() {
        return new ArrayList<>(ALL.keySet());
    }

    /** A land by its key, or any of the game's by its instance's name in the first land's dress; null if it is neither. */
    static Def get(String key) {
        Def d = ALL.get(key);
        return d != null || key == null || !key.contains("/") ? d : ALL.values().iterator().next().as(key);
    }

    private static Map<String, Def> load() {
        Map<String, Def> out = new LinkedHashMap<>();
        try (InputStream in = Lands.class.getResourceAsStream("/rpg/lands.json")) {
            JsonObject all = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            JsonObject base = all.getAsJsonObject("base");
            for (Map.Entry<String, JsonElement> e : all.getAsJsonObject("lands").entrySet()) {
                JsonObject o = base.deepCopy();
                for (Map.Entry<String, JsonElement> f : e.getValue().getAsJsonObject().entrySet()) {
                    if (f.getKey().equals("dress")) for (Map.Entry<String, JsonElement> d : f.getValue().getAsJsonObject().entrySet()) o.getAsJsonObject("dress").add(d.getKey(), d.getValue());
                    else o.add(f.getKey(), f.getValue());
                }
                String instance = o.get("instance").getAsString();
                out.put(e.getKey(), new Def(e.getKey(), o.get("name").getAsString(), o.get("line").getAsString(), instance, from(o), o.get("length").getAsInt(), o.get("width").getAsInt(), o.get("wide").getAsInt(),
                        instance.startsWith("Portals/"), o.get("hour").getAsDouble(), o.get("sunHeight").getAsFloat(), o.get("sunAngle").getAsFloat(), o.get("weather").getAsString(),
                        list(o, "path"), list(o, "side"), o.get("fill").getAsString(), o.get("planks").getAsString(), o.get("lampEvery").getAsInt(),
                        o.get("lampAside").getAsInt(), dress(o)));
            }
        } catch (Exception e) {
            throw new IllegalStateException("rpg/lands.json cannot be read", e);
        }
        return out;
    }

    private static Map<String, List<String>> dress(JsonObject o) {
        Map<String, List<String>> out = new LinkedHashMap<>();
        for (String k : o.getAsJsonObject("dress").keySet()) {
            List<String> all = new ArrayList<>();
            for (String s : list(o.getAsJsonObject("dress"), k)) {
                java.util.regex.Matcher m = RANGE.matcher(s);
                if (!m.matches()) all.add(s);
                else for (int n = Integer.parseInt(m.group(2)); n <= Integer.parseInt(m.group(3)); n++) all.add(m.group(1) + String.format("%03d", n) + m.group(4));
            }
            out.put(k, List.copyOf(all));
        }
        return out;
    }

    private static List<Integer> from(JsonObject o) {
        if (!o.has("from")) return List.of();
        return List.of(o.getAsJsonArray("from").get(0).getAsInt(), o.getAsJsonArray("from").get(1).getAsInt());
    }

    private static List<String> list(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        JsonArray a = o.getAsJsonArray(key);
        for (JsonElement e : a) out.add(e.getAsString());
        return List.copyOf(out);
    }
}
