package dev.fragment.rpg.world;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.ToDoubleFunction;

/**
 * Parts of the rules a server turns on or off without a new build (Dec 22): {@code <data folder>/rules.json}, a line a key of the
 * rules ({@code {"GROWTH": 2}}), laid over the set in the jar ({@link Rules#PLAY_FILE}). It is read at the start and written by
 * {@code /rpg rules}; it holds for fights, runs and journeys begun after it, and for a saved one from when it is loaded.
 */
final class Switches {
    private Switches() { }

    /** A part of the game behind one key. on: its value when it plays (0: it does not). */
    record Switch(String word, String key, double on, ToDoubleFunction<Rules> now, String says) { }

    static final List<Switch> ALL = List.of(new Switch("growth", "GROWTH", 2, k -> k.GROWTH, "evolutions of spells, the new cards, trophies"));

    static Path dir;
    private static final Map<String, Double> OVER = new LinkedHashMap<>();

    private static Path file() {
        return dir.resolve("rules.json");
    }

    /** Reads the server's file, if there is one. A line that is no rule is left out, and said. */
    static synchronized void load() {
        OVER.clear();
        try {
            if (dir != null && Files.exists(file())) {
                JsonObject o = JsonParser.parseString(Files.readString(file(), StandardCharsets.UTF_8)).getAsJsonObject();
                for (Map.Entry<String, JsonElement> e : o.entrySet()) {
                    try {
                        double v = e.getValue().getAsDouble();
                        Rules.defaults().set(e.getKey(), v);
                        OVER.put(e.getKey(), v);
                    } catch (RuntimeException x) {
                        Quiet.once("a line of rules.json that is no rule (" + e.getKey() + ")", x);
                    }
                }
            }
        } catch (Exception e) {
            Quiet.once("reading rules.json", e);
        }
        Rules.over(OVER);
    }

    /** Turns a part on or off from the next fight on, and keeps it. Null, or why not. */
    static synchronized String set(String word, boolean on) {
        for (Switch s : ALL) {
            if (!s.word.equals(word)) continue;
            OVER.put(s.key, on ? s.on : 0.0);
            Rules.over(OVER);
            try {
                JsonObject o = new JsonObject();
                OVER.forEach(o::addProperty);
                Files.createDirectories(dir);
                Files.writeString(file(), new GsonBuilder().setPrettyPrinting().create().toJson(o) + "\n", StandardCharsets.UTF_8);
                return null;
            } catch (Exception e) {
                Quiet.once("writing rules.json", e);
                return "It holds until the server stops: its file could not be written.";
            }
        }
        return "There is no part called " + word + ". /rpg rules lists them.";
    }

    /** What plays now, a line a part, for the chat and the log. */
    static List<String> told() {
        Rules now = Rules.play();
        List<String> out = new ArrayList<>();
        for (Switch s : ALL) {
            double is = s.now.applyAsDouble(now);
            out.add(s.word + " (" + s.says + "): " + (is != 0 ? "on" : "off") + ", " + s.key + " " + (int) is
                    + (OVER.containsKey(s.key) ? " by this server's rules.json" : " as the build has it"));
        }
        return out;
    }
}
