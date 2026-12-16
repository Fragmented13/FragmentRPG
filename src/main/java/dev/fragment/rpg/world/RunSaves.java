package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.stage.Road;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.UUID;

/**
 * A player's run, saved at every question of its road (milestone 2 of the design doc: a run that saves after every
 * stage), so that leaving the world, or the game closing, costs nothing but the fight in hand: /rpg run picks it up at
 * the question before that fight. One file a player in the plugin's data folder ({@code runs/<uuid>.json}: the seed,
 * the party's kind and the road as {@link Road#toJson} writes it), written whole and then moved into place, deleted
 * when the run ends. Hotbars.dir is the same folder.
 */
final class RunSaves {
    private RunSaves() { }

    /** What a file holds: the road read back, and what the run was started with. */
    record Saved(Road road, long seed, boolean coop) { }

    private static Path file(UUID player) {
        return Hotbars.dir.resolve("runs").resolve(player + ".json");
    }

    /** Writes the road at its question; a run that is over is deleted instead. Never throws: a run plays on unsaved. */
    static void write(RpgPlugin plugin, UUID player, Road road, long seed, boolean coop) {
        if (Hotbars.dir == null) return;
        if (road.step() == Road.Step.OVER) {
            delete(plugin, player);
            return;
        }
        Path f = file(player);
        try {
            JsonObject o = new JsonObject();
            o.addProperty("seed", Long.toString(seed));
            o.addProperty("coop", coop);
            o.addProperty("stage", road.stageNumber());
            o.add("road", road.toJson());
            Files.createDirectories(f.getParent());
            Path tmp = f.resolveSibling(f.getFileName() + ".tmp");
            Files.writeString(tmp, o.toString(), StandardCharsets.UTF_8);
            Files.move(tmp, f, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (IOException | RuntimeException e) {
            log(plugin, "a run could not be saved for %s: %s", player, e);
        }
    }

    /** The player's saved run, or null for none; a file that cannot be read is set aside (.bad) and named in the log. */
    static Saved read(RpgPlugin plugin, UUID player) {
        if (Hotbars.dir == null) return null;
        Path f = file(player);
        if (!Files.exists(f)) return null;
        try {
            JsonObject o = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
            java.util.List<String> notes = new java.util.ArrayList<>();
            Road road = Road.fromJson(Rules.defaults(), RulesData.defaults(), o.getAsJsonObject("road"), notes);
            for (String n : notes) log(plugin, "the run saved for %s: %s", player, n);
            return new Saved(road, Long.parseLong(o.get("seed").getAsString()), o.get("coop").getAsBoolean());
        } catch (IOException | RuntimeException e) {
            log(plugin, "the run saved for %s cannot be read (%s): set aside", player, e);
            try {
                Files.move(f, f.resolveSibling(f.getFileName() + ".bad"), StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException ignored) {
                // left where it is: the next read says so again
            }
            return null;
        }
    }

    /** The stage a player's saved run stands at, for a line in the chat; 0 for none. Reads only the file's head. */
    static int stage(UUID player) {
        if (Hotbars.dir == null) return 0;
        Path f = file(player);
        if (!Files.exists(f)) return 0;
        try {
            return JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject().get("stage").getAsInt();
        } catch (IOException | RuntimeException e) {
            return 0;
        }
    }

    /** For the test: read with no plugin to log to. */
    static Saved readQuietly(UUID player) {
        return read(null, player);
    }

    private static void log(RpgPlugin plugin, String fmt, Object... args) {
        if (plugin != null) plugin.info(fmt, args);
    }

    static void delete(RpgPlugin plugin, UUID player) {
        if (Hotbars.dir == null) return;
        try {
            Files.deleteIfExists(file(player));
        } catch (IOException e) {
            log(plugin, "a saved run could not be deleted for %s: %s", player, e);
        }
    }
}
