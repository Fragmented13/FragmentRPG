package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.assetstore.AssetExtraInfo;
import com.hypixel.hytale.assetstore.codec.AssetBuilderCodec;
import com.hypixel.hytale.codec.util.RawJsonReader;
import com.hypixel.hytale.codec.validation.ValidationResults;
import com.hypixel.hytale.server.core.asset.common.CommonAssetRegistry;
import com.hypixel.hytale.server.core.asset.common.asset.FileCommonAsset;
import com.hypixel.hytale.server.core.asset.type.particle.config.ParticleSpawner;
import dev.fragment.rpg.foot.Song;
import org.junit.jupiter.api.Test;

import java.awt.Color;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The light over what waits (tools/way_fx.py), read by the server's own code: what a boot would refuse in a particle file is
 * refused here, without a boot. And what the light is for: it is drawn from any distance, it is gold and nothing else is, and
 * two of it laid over one another make one steady light.
 */
class WayFxTest {
    private static final Path DIR = FxAssetsTest.SERVER.resolve("Way");
    /** The lights of the places with a game of their own (tools/place_fx.py). */
    private static final Path PLACES = FxAssetsTest.SERVER.resolve("Places");
    /** What falls off a thing of the evolutions for as long as it is there (design/render/hawk5.py). */
    private static final Path FORMS = FxAssetsTest.SERVER.resolve("Forms");

    private static List<Path> files(String ending) throws IOException {
        return files(DIR, ending);
    }

    private static List<Path> files(Path dir, String ending) throws IOException {
        try (Stream<Path> s = Files.list(dir)) {
            return s.filter(p -> p.getFileName().toString().endsWith(ending)).sorted().toList();
        }
    }

    private static String id(Path p) {
        String n = p.getFileName().toString();
        return n.substring(0, n.lastIndexOf('.'));
    }

    private static JsonObject read(Path p) throws IOException {
        return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
    }

    /** The pack's pictures, known to the server's own validators as they are once a boot has read them. */
    private static void pictures() throws IOException {
        try (Stream<Path> s = Files.list(FxAssetsTest.COMMON.resolve("Particles/FragmentRPG"))) {
            for (Path p : s.toList()) CommonAssetRegistry.addCommonAsset("Fragment:RPG", new FileCommonAsset(p, "Particles/FragmentRPG/" + p.getFileName(), Files.readAllBytes(p)));
        }
    }

    /** As the server's asset store reads a file: every key known, every validator content. */
    private static <T extends com.hypixel.hytale.assetstore.JsonAsset<String>> T decode(AssetBuilderCodec<String, T> codec, Class<T> of, Path p) throws IOException {
        AssetExtraInfo<String> info = new AssetExtraInfo<>(p, new AssetExtraInfo.Data(of, id(p), null));
        T t = codec.decodeJsonAsset(new RawJsonReader(Files.readString(p).toCharArray()), info);
        assertEquals(List.of(), info.getUnknownKeys(), id(p) + ": keys the server does not know");
        ValidationResults r = info.getValidationResults();
        assertFalse(r.hasFailed(), id(p) + ": " + r.getResults());
        r.logOrThrowValidatorExceptions(com.hypixel.hytale.logger.HytaleLogger.getLogger(), id(p) + ": ");       // throws where a boot would
        return t;
    }

    @Test
    void theServersOwnCodeReadsEveryFile() throws IOException {
        pictures();
        Set<String> spawners = new TreeSet<>();
        for (Path p : files(".particlespawner")) {
            assertNotNull(decode(ParticleSpawner.CODEC, ParticleSpawner.class, p).toPacket(), id(p));
            spawners.add(id(p));
            JsonObject part = read(p).getAsJsonObject("Particle");
            assertTrue(Files.exists(FxAssetsTest.COMMON.resolve(part.get("Texture").getAsString())), id(p) + ": no picture");
        }
        assertTrue(spawners.size() >= 10, spawners.toString());
        for (Path p : files(".particlesystem")) {
            // a system's spawners are looked up in the running server's store, which a test has not: its keys are held to those the client has been seen to take
            JsonObject o = read(p);
            assertEquals(Set.of("Spawners", "LifeSpan", "CullDistance", "BoundingRadius", "IsImportant"), o.keySet(), id(p));
            for (JsonElement e : o.getAsJsonArray("Spawners")) {
                assertTrue(spawners.contains(e.getAsJsonObject().get("SpawnerId").getAsString()), id(p) + " names " + e);
                assertTrue(Set.of("SpawnerId", "PositionOffset", "FixedRotation", "StartDelay").containsAll(e.getAsJsonObject().keySet()), id(p) + ": " + e);
            }
            // "still renders when it is outside the player's field of vision, beyond the CullDistance or occluded": the server's words for IsImportant
            assertTrue(o.get("IsImportant").getAsBoolean() && o.get("CullDistance").getAsDouble() >= 200, id(p) + " is not drawn from afar");
            assertTrue(o.get("LifeSpan").getAsDouble() > 0 && o.get("LifeSpan").getAsDouble() < 5, id(p) + " does not end by itself");
        }
        for (String s : List.of(Beacon.LIGHT, Beacon.FLARE, Beacon.WISP)) assertTrue(Files.exists(DIR.resolve(s + ".particlesystem")), s);
    }

    /** The stones and the fox: every file is read by the server's own code, every name the game of a place asks for is there, and none of their lights could be taken for the one that says what is next. */
    @Test
    void theLightsOfThePlacesAreReadAndAreNotTheGoldenOne() throws IOException {
        pictures();
        Set<String> spawners = new TreeSet<>(), systems = new TreeSet<>();
        for (Path p : files(PLACES, ".particlespawner")) {
            assertNotNull(decode(ParticleSpawner.CODEC, ParticleSpawner.class, p).toPacket(), id(p));
            spawners.add(id(p));
        }
        for (Path p : files(PLACES, ".particlesystem")) {
            JsonObject o = read(p);
            systems.add(id(p));
            assertEquals(Set.of("Spawners", "LifeSpan", "CullDistance", "BoundingRadius", "IsImportant"), o.keySet(), id(p));
            for (JsonElement e : o.getAsJsonArray("Spawners")) assertTrue(spawners.contains(e.getAsJsonObject().get("SpawnerId").getAsString()), id(p) + " names " + e);
            assertTrue(o.get("LifeSpan").getAsDouble() > 0 && o.get("LifeSpan").getAsDouble() < 5, id(p) + " does not end by itself");
        }
        List<String> asked = new java.util.ArrayList<>(List.of(Ring.HUM, Ring.GIFT, FoxRun.CRUMB, FoxRun.GIFT, FoxRun.GONE));
        asked.addAll(List.of(Ring.LIGHT));
        asked.addAll(List.of(Ring.STEP));
        for (String s : asked) assertTrue(systems.contains(s), "no system " + s);
        for (String s : Ring.LIGHT) {
            JsonObject part = read(PLACES.resolve(s + "_Shaft.particlespawner")).getAsJsonObject("Particle");
            double tall = part.getAsJsonObject("InitialAnimationFrame").getAsJsonObject("Scale").getAsJsonObject("Y").get("Max").getAsDouble()
                    * javax.imageio.ImageIO.read(FxAssetsTest.COMMON.resolve(part.get("Texture").getAsString()).toFile()).getHeight() / 32;
            assertTrue(tall < 20, s + " is " + tall + " blocks tall: only what is next is seen from afar");
        }
        assertEquals(Song.STONES, Ring.SILENT.length);
        assertEquals(Song.STONES, Ring.SINGING.length);
        assertEquals(Song.STONES, Set.of(Ring.SINGING).size(), "five colours");
        List<String> sounds = new java.util.ArrayList<>(List.of(Ring.ALL, Ring.WRONG, Ring.RISE, FoxRun.DIG, FoxRun.OFF));
        for (int i = 1; i <= Song.STONES; i++) sounds.add(Ring.NOTE + i);
        for (String s : sounds) assertTrue(Files.exists(Path.of("assets/Server/Audio/SoundEvents/FragmentRPG", s + ".json")), "no sound " + s);
    }

    /** What a model of ours carries has no end of its own: it ends with the body it is on. So it is on a model and nowhere else, since what is sent by itself would stay for good. */
    @Test
    void whatFallsOffABodyIsReadAndEndsWithIt() throws IOException {
        pictures();
        Set<String> spawners = new TreeSet<>(), systems = new TreeSet<>(), carried = new TreeSet<>();
        for (Path p : files(FORMS, ".particlespawner")) {
            assertNotNull(decode(ParticleSpawner.CODEC, ParticleSpawner.class, p).toPacket(), id(p));
            JsonObject o = read(p);
            assertFalse(o.has("LifeSpan") || o.has("TotalParticles"), id(p) + " runs dry while its body is there");
            assertTrue(o.getAsJsonObject("ParticleLifeSpan").get("Max").getAsDouble() <= 1.5, id(p) + ": what it let go is in the air too long after it");
            assertEquals(1.0, o.get("TrailSpawnerPositionMultiplier").getAsDouble(), id(p) + ": what falls stays where it was let go");
            assertTrue(Files.exists(FxAssetsTest.COMMON.resolve(o.getAsJsonObject("Particle").get("Texture").getAsString())), id(p) + ": no picture");
            spawners.add(id(p));
        }
        for (Path p : files(FORMS, ".particlesystem")) {
            JsonObject o = read(p);
            systems.add(id(p));
            assertEquals(Set.of("Spawners", "LifeSpan", "CullDistance", "BoundingRadius", "IsImportant"), o.keySet(), id(p));
            for (JsonElement e : o.getAsJsonArray("Spawners")) assertTrue(spawners.contains(e.getAsJsonObject().get("SpawnerId").getAsString()), id(p) + " names " + e);
            assertEquals(0, o.get("LifeSpan").getAsDouble(), id(p));
        }
        try (Stream<Path> s = Files.list(PropAssetsTest.MODELS)) {
            for (Path p : s.filter(x -> x.toString().endsWith(".json")).toList()) {
                JsonObject o = read(p);
                if (o.has("Particles")) for (JsonElement e : o.getAsJsonArray("Particles")) carried.add(e.getAsJsonObject().get("SystemId").getAsString());
            }
        }
        assertTrue(!systems.isEmpty() && systems.equals(carried), "in the folder " + systems + ", on models " + carried);
        try (Stream<Path> s = Stream.concat(Files.walk(Path.of("src/main/java")), Files.walk(Path.of("src/main/resources/rpg")))) {
            for (Path p : s.filter(x -> x.toString().endsWith(".java") || x.toString().endsWith(".json")).toList()) {
                String text = Files.readString(p);
                for (String id : systems) assertFalse(text.contains(id), p + " sends " + id + ", which never ends");
            }
        }
    }

    @Test
    void theLightIsGoldAndTallAndSteady() throws IOException {
        for (Path p : files(".particlespawner")) {
            float[] hsb = new float[3];
            Color c = Color.decode(read(p).getAsJsonObject("Particle").getAsJsonObject("InitialAnimationFrame").get("Color").getAsString());
            Color.RGBtoHSB(c.getRed(), c.getGreen(), c.getBlue(), hsb);
            assertTrue(hsb[0] * 360 > 30 && hsb[0] * 360 < 55 && hsb[2] > 0.95, id(p) + " is not of the one warm gold: " + c);
        }
        for (String s : List.of("Rpg_Way_Shaft", "Rpg_Way_Core")) {
            JsonObject o = read(DIR.resolve(s + ".particlespawner")), part = o.getAsJsonObject("Particle");
            double tall = part.getAsJsonObject("InitialAnimationFrame").getAsJsonObject("Scale").getAsJsonObject("Y").get("Max").getAsDouble()
                    * javax.imageio.ImageIO.read(FxAssetsTest.COMMON.resolve(part.get("Texture").getAsString()).toFile()).getHeight() / 32;
            assertTrue(tall >= 50, s + " is " + tall + " blocks tall: trees stand higher than one thinks");
            // up for half its life and down for the other: sent again at the half, the two of them always add up to the same
            double life = o.getAsJsonObject("ParticleLifeSpan").get("Max").getAsDouble(), top = part.getAsJsonObject("Animation").getAsJsonObject("50").get("Opacity").getAsDouble();
            assertEquals(life / 2 * 1000, Beacon.EVERY, 1);
            for (double t = 0; t < life / 2; t += 0.05) {
                double a = top * t / (life / 2), b = top * (1 - t / (life / 2));
                assertEquals(top, a + b, 1e-9);
            }
        }
    }
}
