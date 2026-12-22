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
     * the land's own spawn point. hour, sunHeight, sunAngle, weather: the light one arrives in. path, side: the
     * road's middle and its edges, one picked a block ("" lets the land's own ground show). lamps: what lights the road,
     * every so many blocks, aside so many from its middle. stones: the standing stones, by size. lantern: a small light.
     */
    record Def(String key, String name, String line, String instance, List<Integer> from, int length, int width, boolean island, double hour, float sunHeight, float sunAngle,
               String weather, List<String> path, List<String> side, String fill, String planks, List<String> lamps, int lampEvery, int lampAside,
               List<String> gate, List<String> stones, List<String> small, String lantern) {
        Def as(String instance) {
            return new Def(instance, name(instance), line, instance, List.of(), length, width, instance.startsWith("Portals/"), hour, sunHeight, sunAngle, weather, path, side, fill, planks,
                    lamps, lampEvery, lampAside, gate, stones, small, lantern);
        }

        private static String name(String instance) {
            return instance.substring(instance.lastIndexOf('/') + 1).replaceFirst("^(Zone\\d_|Debug_|Portals_)", "").replace('_', ' ');
        }
    }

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
                for (Map.Entry<String, JsonElement> f : e.getValue().getAsJsonObject().entrySet()) o.add(f.getKey(), f.getValue());
                String instance = o.get("instance").getAsString();
                out.put(e.getKey(), new Def(e.getKey(), o.get("name").getAsString(), o.get("line").getAsString(), instance, from(o), o.get("length").getAsInt(), o.get("width").getAsInt(),
                        instance.startsWith("Portals/"), o.get("hour").getAsDouble(), o.get("sunHeight").getAsFloat(), o.get("sunAngle").getAsFloat(), o.get("weather").getAsString(),
                        list(o, "path"), list(o, "side"), o.get("fill").getAsString(), o.get("planks").getAsString(), list(o, "lamps"), o.get("lampEvery").getAsInt(),
                        o.get("lampAside").getAsInt(), list(o, "gate"), list(o, "stones"), list(o, "small"), o.get("lantern").getAsString()));
            }
        } catch (Exception e) {
            throw new IllegalStateException("rpg/lands.json cannot be read", e);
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
