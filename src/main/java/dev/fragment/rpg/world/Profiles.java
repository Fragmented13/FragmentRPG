package dev.fragment.rpg.world;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Profile;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;

/**
 * The world's side of a player's {@link Profile}: the plugin's data folder (Hotbars.dir) and the player's id. Deeds done
 * in a run are written at once, after every road step; a profile is never deleted. The first time a player's profile is
 * made, what their saved run shows was earned is taken into it ({@link Profile#seedFrom}).
 */
final class Profiles {
    private Profiles() { }

    /** Writes the run's deeds since the last call to the player's profile. A skipped run (/rpg skip) earns nothing. */
    static void record(RpgPlugin plugin, UUID player, Run run, boolean skipped) {
        List<UnitDef.Style> deeds = run.takeDeeds();
        if (Hotbars.dir == null || deeds.isEmpty() || skipped) return;
        try {
            Profile p = load(plugin, player);
            for (UnitDef.Style st : deeds) {
                if (p.deed(st.word) && plugin != null) plugin.info("%s unlocked the %s for good", player, st.label);
            }
            p.write(Hotbars.dir, player.toString());
        } catch (IOException | RuntimeException e) {
            if (plugin != null) plugin.info("the profile of %s could not be written: %s", player, e);
        }
    }

    /** This run has shown a boss's moment, and the player has met that boss: what the profile keeps of it. run: null for a fight of no run. */
    static void shown(RpgPlugin plugin, UUID player, String run, String moment, String boss) {
        if (Hotbars.dir == null) return;
        try {
            Profile p = load(plugin, player);
            boolean met = p.meet(boss), shown = p.show(run, moment);
            if (met || shown) p.write(Hotbars.dir, player.toString());
        } catch (IOException | RuntimeException e) {
            if (plugin != null) plugin.info("the profile of %s could not be written: %s", player, e);
        }
    }

    /** A run begins anew: what an older one of the same seed had shown is not remembered against it. */
    static void begins(RpgPlugin plugin, UUID player, String run) {
        if (Hotbars.dir == null) return;
        try {
            Profile p = load(plugin, player);
            if (p.begins(run)) p.write(Hotbars.dir, player.toString());
        } catch (IOException | RuntimeException e) {
            if (plugin != null) plugin.info("the profile of %s could not be written: %s", player, e);
        }
    }

    /** The player's profile; the first one is seeded from their saved run, if any. */
    static Profile load(RpgPlugin plugin, UUID player) {
        Path dir = Hotbars.dir;
        boolean fresh = !Files.exists(Profile.file(dir, player.toString()));
        Profile.Read r = Profile.read(dir, player.toString());
        if (r.note() != null && plugin != null) plugin.info("%s", r.note());
        if (fresh) {
            Path run = dir.resolve("runs").resolve(player + ".json");
            if (Files.exists(run)) {
                try {
                    r.profile().seedFrom(JsonParser.parseString(Files.readString(run, StandardCharsets.UTF_8)).getAsJsonObject());
                } catch (IOException | RuntimeException ignored) {
                    // nothing to take from an unreadable run
                }
            }
        }
        return r.profile();
    }
}
