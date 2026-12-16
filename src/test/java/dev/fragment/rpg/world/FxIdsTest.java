package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.sim.Fixtures;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/**
 * Every EntityEffect, ModelVFX and ParticleSpawner we generate carries an id (the review of Dec 16, SPEC test 10:
 * Update 9 fails such a packet without one). In 0.8.1 these assets are read by an AssetBuilderCodec keyed by a String,
 * and toPacket copies the asset's id, which is its file's name: the JSON has no "Id" field of its own (none of ours
 * has one, and the codecs' strings name none). So what is held here is the id each file gives: a name that is not empty,
 * of plain letters, digits and underscores, one of its kind only, never contradicted by an "Id" in the JSON, and every
 * reference by id to one of ours (an effect's ModelVFXId, a system's Rpg_ SpawnerId) names a file that is there.
 */
class FxIdsTest {
    private static final Path SERVER = Fixtures.root().resolve(Path.of("assets", "Server"));
    private static final Path EFFECTS = SERVER.resolve(Path.of("Entity", "Effects", "FragmentRPG"));
    private static final Path VFX = SERVER.resolve(Path.of("Entity", "ModelVFX", "FragmentRPG"));
    private static final Path PARTICLES = SERVER.resolve(Path.of("Particles", "FragmentRPG"));

    private static List<Path> files(Path dir, String ext) throws IOException {
        try (Stream<Path> s = Files.list(dir)) {
            return s.filter(p -> p.getFileName().toString().endsWith(ext)).sorted().toList();
        }
    }

    private static String id(Path f) {
        String n = f.getFileName().toString();
        return n.substring(0, n.lastIndexOf('.'));
    }

    /** Checks a kind's files and returns their ids. */
    private static Set<String> held(List<Path> all, String kind) throws IOException {
        assertTrue(!all.isEmpty(), "the control: some " + kind + " files are read");
        Set<String> ids = new HashSet<>();
        for (Path f : all) {
            String id = id(f);
            assertTrue(id.matches("[A-Za-z0-9_]+"), kind + " " + f.getFileName() + ": its id is plain");
            assertTrue(ids.add(id.toLowerCase(Locale.ROOT)), kind + " " + id + ": one of its kind only");
            JsonElement e = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8));
            assertTrue(e.isJsonObject(), kind + " " + id + ": an object");
            JsonObject o = e.getAsJsonObject();
            if (o.has("Id")) assertEquals(id, o.get("Id").getAsString(), kind + " " + id + ": an Id that is its name");
        }
        return ids;
    }

    @Test
    void everyEffectModelVfxAndSpawnerCarriesAnId() throws IOException {
        held(files(EFFECTS, ".json"), "EntityEffect");
        Set<String> vfx = held(files(VFX, ".json"), "ModelVFX");
        Set<String> spawners = held(files(PARTICLES, ".particlespawner"), "ParticleSpawner");
        for (Path f : files(EFFECTS, ".json")) {
            JsonObject o = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
            JsonObject app = o.has("ApplicationEffects") ? o.getAsJsonObject("ApplicationEffects") : new JsonObject();
            if (app.has("ModelVFXId")) {
                assertTrue(vfx.contains(app.get("ModelVFXId").getAsString().toLowerCase(Locale.ROOT)), id(f) + " names a ModelVFX that is there");
            }
        }
        for (Path f : files(PARTICLES, ".particlesystem")) {
            JsonObject o = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
            if (!o.has("Spawners")) continue;
            for (JsonElement s : o.getAsJsonArray("Spawners")) {
                JsonObject so = s.getAsJsonObject();
                if (so.has("SpawnerId") && so.get("SpawnerId").getAsString().startsWith("Rpg_")) {   // the game's own: FxAssetsTest
                    assertTrue(spawners.contains(so.get("SpawnerId").getAsString().toLowerCase(Locale.ROOT)), id(f) + " names a spawner that is there");
                }
            }
        }
    }
}
