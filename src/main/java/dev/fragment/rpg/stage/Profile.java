package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.home.Mastery;
import dev.fragment.rpg.rules.Json;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/**
 * What lasts between a player's runs (Angel, Dec 10: "once you unlock it you can start with it forever"; Dec 13:
 * subclasses unlocked for future runs): the style ids unlocked and a count of each deed done, by id. One file a player,
 * {@code profiles/<uuid>.json} beside the run saves, with its own version, written at once when something is earned and
 * never deleted when a run ends (the review of Dec 16, SPEC item 2). Plain: the world gives it only a folder and a
 * player's id. A field this version does not know is kept and written back as it was.
 */
public final class Profile {
    /** The shape this game writes. A file of a newer shape is read for what this game knows and keeps the rest. */
    public static final int VERSION = 1;

    private final Set<String> styles = new TreeSet<>();
    private final Map<String, Integer> deeds = new TreeMap<>();
    /** The bosses this player has met, by their names in the rules: their coming in may be cut short (moments.json). */
    private final Set<String> met = new TreeSet<>();
    /** What each of the last runs has shown of its bosses (Moments.key), by the run: none of it is shown twice in a run. */
    private final Map<String, Set<String>> shown = new java.util.LinkedHashMap<>();
    /** So many runs are kept in mind: a journey and a road may both be saved, and a tester's come and go. */
    private static final int RUNS = 6;
    /** The experience of the heroes who walked along, and the points they begin a journey with. */
    private Mastery mastery = new Mastery();
    /** Fields of a newer game, kept as they were. */
    private final JsonObject unknown = new JsonObject();
    private int version = VERSION;

    /** The style ids unlocked, sorted. */
    public Set<String> styles() {
        return Collections.unmodifiableSet(styles);
    }

    public boolean unlocked(String style) {
        return styles.contains(style);
    }

    /** How many times this deed was done, over every run. */
    public int deeds(String id) {
        return deeds.getOrDefault(id, 0);
    }

    public Map<String, Integer> deeds() {
        return Collections.unmodifiableMap(deeds);
    }

    /** A style unlocked; true if it was not before. */
    public boolean unlock(String style) {
        return styles.add(style);
    }

    /**
     * A style's deed done: counted, and the style unlocked for good ("the style's deed, done once in any run, unlocks
     * it": the d20 tab, subclasses). True if this unlocked it.
     */
    public boolean deed(String style) {
        deeds.merge(style, 1, Integer::sum);
        return unlock(style);
    }

    /** The bosses met so far. */
    public Set<String> met() {
        return Set.copyOf(met);
    }

    /** A boss is met; false if it was before. */
    public boolean meet(String boss) {
        return met.add(boss);
    }

    /** What this run has shown of its bosses' moments; nothing for a fight that is of no run (null). */
    public Set<String> shown(String run) {
        return run == null ? Set.of() : Set.copyOf(shown.getOrDefault(run, Set.of()));
    }

    /** This run has shown a boss's moment; false if it had, or if the fight is of no run. */
    public boolean show(String run, String moment) {
        if (run == null) return false;
        Set<String> of = shown.remove(run);             // the run last played is the last to be forgotten
        if (of == null) of = new TreeSet<>();
        shown.put(run, of);
        while (shown.size() > RUNS) shown.remove(shown.keySet().iterator().next());
        return of.add(moment);
    }

    /** A run begins: one of the same name that was played before is forgotten; false if there was none. */
    public boolean begins(String run) {
        return shown.remove(run) != null;
    }

    /** What this player's heroes keep between journeys: their experience, and the points they begin the next one with. Written with the profile. */
    public Mastery mastery() {
        return mastery;
    }

    public JsonObject toJson() {
        JsonObject o = unknown.deepCopy();
        o.addProperty("v", version);
        JsonArray st = new JsonArray();
        for (String s : styles) st.add(s);
        o.add("styles", st);
        JsonObject d = new JsonObject();
        for (Map.Entry<String, Integer> e : deeds.entrySet()) d.addProperty(e.getKey(), e.getValue());
        o.add("deeds", d);
        if (!met.isEmpty()) {
            JsonArray m = new JsonArray();
            for (String s : met) m.add(s);
            o.add("met", m);
        }
        if (!shown.isEmpty()) {
            JsonObject r = new JsonObject();
            for (Map.Entry<String, Set<String>> e : shown.entrySet()) {
                JsonArray m = new JsonArray();
                for (String x : e.getValue()) m.add(x);
                r.add(e.getKey(), m);
            }
            o.add("shown", r);
        }
        if (!mastery.isEmpty()) o.add("mastery", mastery.toJson());
        return o;
    }

    /** A profile from its file's object; a field missing takes none. Throws on a shape it cannot read. */
    public static Profile fromJson(JsonObject o) {
        Profile p = new Profile();
        int v = Json.whole(o, "v", 0);
        if (v < 1) throw new IllegalArgumentException("a profile of shape " + v);
        p.version = Math.max(VERSION, v);
        if (Json.has(o, "styles")) for (JsonElement e : o.getAsJsonArray("styles")) p.styles.add(e.getAsString());
        if (Json.has(o, "deeds")) {
            JsonObject d = o.getAsJsonObject("deeds");
            for (String key : d.keySet()) p.deeds.put(key, Json.whole(d.get(key), "deeds"));
        }
        if (Json.has(o, "met")) for (JsonElement e : o.getAsJsonArray("met")) p.met.add(e.getAsString());
        if (Json.has(o, "shown")) {
            JsonObject r = o.getAsJsonObject("shown");
            for (String run : r.keySet()) {
                Set<String> of = new TreeSet<>();
                for (JsonElement e : r.getAsJsonArray(run)) of.add(e.getAsString());
                p.shown.put(run, of);
            }
        }
        if (Json.has(o, "mastery")) p.mastery = Mastery.read(o.getAsJsonObject("mastery"));
        for (String key : o.keySet()) if (!key.equals("mastery") && !key.equals("shown") && !key.equals("v") && !key.equals("styles") && !key.equals("deeds") && !key.equals("met")) p.unknown.add(key, o.get(key).deepCopy());
        return p;
    }

    /**
     * What a saved run (the file RunSaves writes, or its road) shows was earned before profiles existed: a style a
     * member wears, a style it was offered (its deed was done) and a style tallied as taken. The migration from the
     * days when nothing outlasted a run: nothing earned is lost. Unreadable parts are passed over.
     */
    public void seedFrom(JsonObject saved) {
        try {
            JsonObject road = Json.has(saved, "road") ? saved.getAsJsonObject("road") : saved;
            JsonObject run = road.getAsJsonObject("run");
            if (run == null) return;
            if (Json.has(run, "party")) for (JsonElement m : run.getAsJsonArray("party")) {
                JsonObject mo = m.getAsJsonObject();
                if (Json.has(mo, "style")) unlock(mo.get("style").getAsString());
            }
            JsonObject cp = Json.has(run, "checkpoint") ? run.getAsJsonObject("checkpoint") : null;
            if (cp != null && Json.has(cp, "styles")) for (JsonElement e : cp.getAsJsonArray("styles")) {
                if (!e.getAsString().isEmpty()) unlock(e.getAsString());
            }
            if (Json.has(run, "offers")) for (JsonElement e : run.getAsJsonArray("offers")) {
                for (JsonElement s : e.getAsJsonObject().getAsJsonArray("styles")) unlock(s.getAsString());
            }
            JsonObject t = Json.has(run, "tally") ? run.getAsJsonObject("tally") : null;
            if (t != null && Json.has(t, "styles") && t.get("styles").isJsonObject()) {
                JsonObject st = t.getAsJsonObject("styles");
                for (String key : st.keySet()) if (st.get(key).getAsInt() > 0) unlock(key);
            } else if (t != null && Json.has(t, "styles") && t.get("styles").isJsonArray()) {
                JsonArray st = t.getAsJsonArray("styles");          // v1/v2: by the frozen order of that day
                List<String> order = List.of("fire", "ice", "berserker", "crusader", "dawn", "seer", "warden", "juggernaut");
                for (int i = 0; i < st.size() && i < order.size(); i++) if (st.get(i).getAsInt() > 0) unlock(order.get(i));
            }
        } catch (RuntimeException e) {
            // a run save that cannot be read gives nothing; RunSaves sets it aside on its own read
        }
    }

    // ================================================================================= the file

    /** The file of a player's profile under the plugin's data folder. */
    public static Path file(Path dataDir, String player) {
        return dataDir.resolve("profiles").resolve(player + ".json");
    }

    /** What reading a profile found: the profile, and a line for the log when the file was set aside (else null). */
    public record Read(Profile profile, String note) { }

    /**
     * A player's profile: read from its file; a fresh one if there is none; a fresh one, with the file moved aside as
     * {@code .bad}, if it cannot be read.
     */
    public static Read read(Path dataDir, String player) {
        Path f = file(dataDir, player);
        if (!Files.exists(f)) return new Read(new Profile(), null);
        try {
            return new Read(fromJson(JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject()), null);
        } catch (IOException | RuntimeException e) {
            String note = "the profile of " + player + " cannot be read (" + e + "): set aside, a fresh one is used";
            try {
                Files.move(f, f.resolveSibling(f.getFileName() + ".bad"), StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException ignored) {
                note += " (and it could not be moved aside)";
            }
            return new Read(new Profile(), note);
        }
    }

    /** Writes the profile whole and moves it into place. */
    public void write(Path dataDir, String player) throws IOException {
        Path f = file(dataDir, player);
        Files.createDirectories(f.getParent());
        Path tmp = f.resolveSibling(f.getFileName() + ".tmp");
        Files.writeString(tmp, toJson().toString(), StandardCharsets.UTF_8);
        Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
    }
}
