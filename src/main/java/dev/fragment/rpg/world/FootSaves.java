package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.foot.Chart;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * A player's journey, saved after every call it takes: the rules' own words of it (Journey.toJson), the seed, and which of
 * the game's lands it walks, so that the same land is made again. One file a player ({@code journeys/<uuid>.json} in the
 * plugin's data folder), written whole and then moved into place; deleted when the journey ends.
 */
final class FootSaves {
    private FootSaves() { }

    /** mouth, way: the mouth of the fork he has gone into and the way of the road it opens to, while he is on it; else -1 and 0. chart: what the map has of it. */
    record Saved(Journey journey, Chart chart, long seed, String land, long landSeed, int mouth, int way) { }

    private static Path file(UUID player) {
        return Hotbars.dir.resolve("journeys").resolve(player + ".json");
    }

    static boolean any(UUID player) {
        return Hotbars.dir != null && Files.exists(file(player));
    }

    private static Path mark(UUID player) {
        return Hotbars.dir.resolve("journeys").resolve(player + ".out");
    }

    /** Whether he is out on it: known on disk from its first step until he leaves it by a way of ours, so that it is known too of one whose game or server has ended in the middle of it. */
    static void out(UUID player, boolean is) {
        if (Hotbars.dir == null) return;
        try {
            Files.createDirectories(mark(player).getParent());
            if (is) Files.writeString(mark(player), "out", StandardCharsets.UTF_8);
            else Files.deleteIfExists(mark(player));
        } catch (IOException e) {
            Quiet.once("noting who is out on a journey", e);
        }
    }

    /** Whether he left the game in the middle of a journey; asked once, then forgotten. */
    static boolean wasOut(UUID player) {
        if (!isOut(player)) return false;
        out(player, false);
        return any(player);
    }

    static boolean isOut(UUID player) {
        return Hotbars.dir != null && Files.exists(mark(player));
    }

    static void write(UUID player, Journey j, Chart chart, long seed, String land, long landSeed, int mouth, int way) {
        if (Hotbars.dir == null) return;
        if (j.step() == Journey.Step.OVER) {
            delete(player);
            return;
        }
        Path f = file(player);
        try {
            JsonObject o = new JsonObject();
            o.addProperty("shape", 1);
            o.addProperty("version", RpgPlugin.VERSION);
            o.addProperty("seed", Long.toString(seed));
            o.addProperty("land", land);
            o.addProperty("landSeed", Long.toString(landSeed));
            if (mouth >= 0) {
                o.addProperty("mouth", mouth);
                o.addProperty("way", way);
            }
            if (chart != null) o.add("chart", chart.toJson());
            o.add("journey", j.toJson());
            Files.createDirectories(f.getParent());
            Path tmp = f.resolveSibling(f.getFileName() + ".tmp");
            Files.writeString(tmp, o.toString(), StandardCharsets.UTF_8);
            Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (IOException | RuntimeException e) {
            Quiet.once("saving a journey", e);
        }
    }

    /** The saved journey, or null for none; one that cannot be read is set aside (.bad) and named in the log. */
    static Saved read(UUID player) {
        if (!any(player)) return null;
        Path f = file(player);
        try {
            JsonObject o = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
            List<String> notes = new ArrayList<>();
            Journey j = Journey.fromJson(Rules.play(), RulesData.defaults(), o.getAsJsonObject("journey"), notes);
            for (String n : notes) Quiet.note("a saved journey: " + n);
            return new Saved(j, Chart.of(o.has("chart") && o.get("chart").isJsonObject() ? o.getAsJsonObject("chart") : null), Long.parseLong(o.get("seed").getAsString()), o.get("land").getAsString(), Long.parseLong(o.get("landSeed").getAsString()),
                    o.has("mouth") ? o.get("mouth").getAsInt() : -1, o.has("way") ? o.get("way").getAsInt() : 0);
        } catch (IOException | RuntimeException e) {
            Quiet.once("reading the journey of " + player + ": set aside", e);
            try {
                Files.move(f, f.resolveSibling(f.getFileName() + ".bad"), StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException ignored) {
                // left where it is: the next read says so again
            }
            return null;
        }
    }

    static void delete(UUID player) {
        try {
            if (Hotbars.dir != null) Files.deleteIfExists(file(player));
        } catch (IOException e) {
            Quiet.once("deleting a saved journey", e);
        }
    }
}
