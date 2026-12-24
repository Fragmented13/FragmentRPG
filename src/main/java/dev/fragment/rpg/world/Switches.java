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
 * {@code /rpg rules}; it holds for fights, runs and journeys begun after it, and for a saved one from when it is read back ({@link #holds}).
 */
final class Switches {
    private Switches() { }

    /**
     * A part of the game that goes by a word. key: the rule it stands behind (0: it does not play); on, off: every number it lays in either
     * case, that key's among them.
     */
    record Switch(String word, String key, Map<String, Double> on, Map<String, Double> off, ToDoubleFunction<Rules> now, String says) { }

    static final List<Switch> ALL = List.of(
            new Switch("growth", "GROWTH", Map.of("GROWTH", 2.0), Map.of("GROWTH", 0.0), k -> k.GROWTH, "evolutions of spells, the new cards, trophies"),
            new Switch("foes", "FOES", Rules.switched("foes", true), Rules.switched("foes", false), k -> k.FOES, "the new enemies of the three lands"),
            new Switch("hard", "RD.FOE", Map.of("RD.FOE", 1.0), Map.of("RD.FOE", Switches.GENTLE), k -> k.RD.get("FOE", 1) < 1 ? 0 : 1, "the new enemies at full strength; off: their blows are 30% softer"));

    /**
     * Parts that play where nobody has said otherwise, though the set in the jar (and the model with it) leaves them out: the lands' own enemies since
     * 0.8.3 (Claude's call, Dec 23: Angel came into the second land and would have met the first one's eight again). {@code /rpg rules foes off} ends it.
     */
    private static final java.util.Set<String> PLAYS = java.util.Set.of("FOES");

    /**
     * How hard the lands' own enemies hit where nobody has said otherwise (Claude's call, Dec 23): this share of what suits a player who knows them. At full
     * strength the simulated player clears 93 of 100 journeys if it slips on one turn in ten, 67 on three, 17 on five, and Angel's first mini-boss took as long
     * as the slowest of the last kind; at 0.7 it is 100, 98 and 82 of 100. The first eight enemies stay as they are. {@code /rpg rules hard on} ends it.
     */
    static final double GENTLE = 0.7;

    static final String ASK = "fragment.rpg.rules";
    static Path dir;
    /** The file's lines; and what this start alone was given, over them. */
    private static final Map<String, Double> OVER = new LinkedHashMap<>(), BOOT = new LinkedHashMap<>();

    private static Path file() {
        return dir.resolve("rules.json");
    }

    /** Reads the server's file, if there is one. A line that is no rule is left out, and said. */
    static synchronized void load() {
        OVER.clear();
        BOOT.clear();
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
        String boot = System.getProperty(ASK, "");          // for a boot alone, over the file: -Dfragment.rpg.rules=GROWTH=2,FOES=2
        for (String s : boot.isBlank() ? new String[0] : boot.split(",")) {
            try {
                double v = Double.parseDouble(s.substring(s.indexOf('=') + 1));
                Rules.defaults().set(s.substring(0, s.indexOf('=')).trim(), v);
                BOOT.put(s.substring(0, s.indexOf('=')).trim(), v);
            } catch (RuntimeException e) {
                Quiet.once("a rule asked for at the start (" + s + ")", e);
            }
        }
        lay();
    }

    /** The numbers of a part come from the build with its key, so the file keeps the key alone; a number the file names by itself wins. */
    private static void lay() {
        Map<String, Double> said = new LinkedHashMap<>(OVER), all = new LinkedHashMap<>();
        said.putAll(BOOT);
        for (Switch s : ALL) if (said.containsKey(s.key) || PLAYS.contains(s.key)) all.putAll(said.getOrDefault(s.key, 1.0) != 0 ? s.on : s.off);
        if (all.getOrDefault("FOES", 0.0) != 0) all.put("RD.FOE", GENTLE);
        all.putAll(said);
        Rules.over(all);
    }

    /** Turns a part on or off from the next fight on, and keeps it. Null, or why not. */
    static synchronized String set(String word, boolean on) {
        for (Switch s : ALL) {
            if (!s.word.equals(word)) continue;
            OVER.put(s.key, (on ? s.on : s.off).get(s.key));
            BOOT.remove(s.key);
            lay();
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

    /** From when a part just turned holds, and what a journey already begun does about it (Journey.owed, Run.fromJson). */
    static String holds(String word, boolean on) {
        String all = "It holds for every fight and journey begun from now on. A journey under way takes it up when you leave it and come back (/rpg journey back, then /rpg journey)";
        if (!word.equals("growth")) return all + ".";
        return all + ": " + (on ? "your heroes first choose the evolutions and cards of the road behind them." : "your heroes then lose the evolutions and cards they took.");
    }

    /** What plays now, a line a part, for the chat and the log. */
    static List<String> told() {
        Rules now = Rules.play();
        List<String> out = new ArrayList<>();
        for (Switch s : ALL) {
            double is = s.now.applyAsDouble(now);
            double at = s.key.startsWith("RD.") ? now.RD.get(s.key.substring(3), 0) : is;
            out.add(s.word + " (" + s.says + "): " + (is != 0 ? "on" : "off") + ", " + s.key + " " + (at == Math.rint(at) ? String.valueOf((int) at) : String.valueOf(at))
                    + (BOOT.containsKey(s.key) ? " for this start alone" : OVER.containsKey(s.key) ? " by this server's rules.json" : " as the build has it"));
        }
        return out;
    }
}
