package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The pack's own particle assets (tools/fx_rpg.py writes them): a mistake in one is found by the server only when it
 * boots, and by the client only when it draws. What can be held without the game is held here: a system names spawners
 * that exist (ours on disk, or the game's by a list read from its files), a flipbook's sheet is as large as its frames
 * say, its frames are played in order, and look.json names nothing of ours that is not in the pack.
 */
class FxAssetsTest {
    static final Path SERVER = Path.of("assets", "Server", "Particles", "FragmentRPG");
    static final Path COMMON = Path.of("assets", "Common");

    /** The game's own spawners our systems name: each read from Assets.zip of 0.7.7 on Dec 4 (tech notes, "Our own particles"). */
    static final Set<String> THE_GAMES = Set.of("Ability_Ice_Impact_Shockwave", "StatusSnow_IceShard", "StatusSnow_Flash", "StatusSnow_Sparks",
            "StatusSnow_Fragment", "StatusSnow_Snow", "Weapon_Frost_Specks", "Feastmaster_Slam_Indicator_Edge");

    private static List<Path> files(String ending) throws IOException {
        try (Stream<Path> s = Files.list(SERVER)) {
            return s.filter(p -> p.getFileName().toString().endsWith(ending)).sorted().toList();
        }
    }

    private static JsonObject read(Path p) throws IOException {
        return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
    }

    private static String id(Path p) {
        String n = p.getFileName().toString();
        return n.substring(0, n.lastIndexOf('.'));
    }

    @Test
    void everySystemNamesSpawnersThatExist() throws IOException {
        Set<String> ours = new TreeSet<>();
        for (Path p : files(".particlespawner")) ours.add(id(p));
        List<Path> systems = files(".particlesystem");
        assertTrue(systems.size() >= 7, "the pack has its systems: " + systems.size());
        for (Path p : systems) {
            JsonObject o = read(p);
            assertTrue(o.getAsJsonArray("Spawners").size() > 0, id(p) + " has no spawner");
            for (JsonElement e : o.getAsJsonArray("Spawners")) {
                String s = e.getAsJsonObject().get("SpawnerId").getAsString();
                assertTrue(ours.contains(s) || THE_GAMES.contains(s), id(p) + " names a spawner that is neither ours nor on the list of the game's: " + s);
                assertEquals(s.startsWith("Rpg_"), ours.contains(s), "a spawner of ours is named Rpg_, and only ours: " + s);
            }
            assertTrue(o.get("LifeSpan").getAsDouble() > 0, id(p) + " never ends");
        }
    }

    @Test
    void aFlipbookPlaysItsFramesInOrderFromASheetThatHoldsThem() throws IOException {
        List<Path> spawners = files(".particlespawner");
        assertFalse(spawners.isEmpty());
        for (Path p : spawners) {
            JsonObject o = read(p), part = o.getAsJsonObject("Particle");
            // one solid, unlit, crisp picture that is not faded where it meets a body: what keeps its colour over a lawn
            assertEquals("BlendLinear", o.get("RenderMode").getAsString(), id(p));
            assertEquals(0.0, o.get("LightInfluence").getAsDouble(), id(p));
            assertFalse(o.get("LinearFiltering").getAsBoolean(), id(p));
            assertEquals("Disable", part.get("SoftParticles").getAsString(), id(p));
            Path texture = COMMON.resolve(part.get("Texture").getAsString());
            assertTrue(Files.exists(texture), id(p) + ": no texture " + texture);
            BufferedImage sheet = ImageIO.read(texture.toFile());
            int w = part.getAsJsonObject("FrameSize").get("Width").getAsInt(), h = part.getAsJsonObject("FrameSize").get("Height").getAsInt();
            assertEquals(0, sheet.getWidth() % w, id(p) + ": the sheet is not whole frames wide");
            assertEquals(0, sheet.getHeight() % h, id(p) + ": nor high");
            assertTrue(sheet.getWidth() <= 1024 && sheet.getHeight() <= 1024, id(p) + ": the game's own sheets are 1024 px at the most, this is " + sheet.getWidth() + " by " + sheet.getHeight());
            int frames = (sheet.getWidth() / w) * (sheet.getHeight() / h);
            List<Integer> keys = new ArrayList<>();
            for (String k : part.getAsJsonObject("Animation").keySet()) keys.add(Integer.parseInt(k));
            keys.sort(null);
            assertEquals(0, keys.get(0), id(p));
            assertEquals(100, keys.get(keys.size() - 1), id(p));
            int last = -1, shown = 0;
            for (int k : keys) {
                JsonObject key = part.getAsJsonObject("Animation").getAsJsonObject(String.valueOf(k));
                if (!key.has("FrameIndex")) continue;
                int i = key.getAsJsonObject("FrameIndex").get("Min").getAsInt();
                assertEquals(i, key.getAsJsonObject("FrameIndex").get("Max").getAsInt(), id(p) + ": a frame is one frame");
                assertEquals(last + 1, i, id(p) + ": frames play in order, none left out");
                assertTrue(i < frames, id(p) + ": frame " + i + " is not on the sheet");
                last = i;
                shown++;
            }
            assertTrue(frames - shown < sheet.getWidth() / w, id(p) + ": " + shown + " of the sheet's " + frames + " frames are played");
            for (int i = shown; i < frames; i++) {                  // the last row may have room left over: it is blank
                int x = i % (sheet.getWidth() / w) * w, y = i / (sheet.getWidth() / w) * h;
                for (int k = 0; k < w * h; k++) assertEquals(0, sheet.getRGB(x + k % w, y + k / w) >>> 24, id(p) + ": frame " + i + " is drawn and never played");
            }
            assertEquals(1, o.getAsJsonObject("TotalParticles").get("Max").getAsInt(), id(p) + ": a flipbook is one particle");
        }
    }

    @Test
    void lookNamesNoSystemOfOursThatThePackLacks() throws IOException {
        Set<String> systems = new TreeSet<>();
        for (Path p : files(".particlesystem")) systems.add(id(p));
        String look = Files.readString(Path.of("src", "main", "resources", "rpg", "look.json"));
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("\"(Rpg_[A-Za-z0-9_]+)\"").matcher(look);
        int named = 0;
        int props = 0;
        while (m.find()) {
            // a name of ours is a particle system of the pack, or a prop (a model of the pack: PropAssetsTest holds those)
            boolean prop = Prop.def(m.group(1)) != null;
            if (dev.fragment.rpg.stage.Casts.look(m.group(1)) != null) continue;           // or what gathers in a hand (a model of the pack: CastsTest holds those)
            assertTrue(prop || systems.contains(m.group(1)), "look.json names " + m.group(1) + ", which the pack does not have");
            if (prop) props++;
            named++;
        }
        assertTrue(named - props >= 1, "the chill is our own system");
        assertTrue(props >= 2, "ice lands as a prop, and so do a wolf's and a bear's blows");
        // a trial is in no fight
        assertFalse(look.contains("Rpg_Trial_"), "look.json names a trial");
    }
}
