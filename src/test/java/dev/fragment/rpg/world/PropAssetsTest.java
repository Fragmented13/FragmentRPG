package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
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
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The pack's effect props (design/render/prop3.py writes them; rpg/props.json says what the plugin needs to know):
 * every file a prop names is there, its numbers are its clip's, it waits under the ground and ends with nothing
 * showing, and its model keeps the limits the game sets a model. The server never draws a model and a client that
 * cannot is a client that shows nothing, so what can be held here is held here.
 */
class PropAssetsTest {
    static final Path MODELS = Path.of("assets", "Server", "Models");
    static final Path COMMON = Path.of("assets", "Common");
    static final Path DATA = Path.of("src", "main", "resources", "rpg");

    /** The game's sounds a prop's beats name: each read from Assets.zip of 0.7.7 on Dec 4 (tech notes, "Props"). */
    static final Set<String> THE_GAMES_SOUNDS = Set.of("SFX_Golem_Frost_Slam_Impact", "SFX_Ice_Break");

    private static JsonObject read(Path p) throws IOException {
        return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
    }

    private static double[] vec(JsonObject o) {
        return new double[]{o.get("x").getAsDouble(), o.get("y").getAsDouble(), o.get("z").getAsDouble()};
    }

    /** A box's size, or a quad's: a flat face that looks along its +Z, so it has no depth. */
    private static double[] size(JsonObject shape) {
        JsonObject s = shape.getAsJsonObject("settings").getAsJsonObject("size");
        return new double[]{s.get("x").getAsDouble(), s.get("y").getAsDouble(), s.has("z") ? s.get("z").getAsDouble() : 0};
    }

    /** q is (x, y, z, w), as the model file writes it. */
    private static double[] turn(double[] q, double[] v) {
        double x = q[0], y = q[1], z = q[2], w = q[3];
        double tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]);
        return new double[]{v[0] + w * tx + (y * tz - z * ty), v[1] + w * ty + (z * tx - x * tz), v[2] + w * tz + (x * ty - y * tx)};
    }

    private static double[] times(double[] a, double[] b) {
        return new double[]{
                a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
                a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
                a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
                a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]};
    }

    /** One box of a posed model: its name, and how low and how high its corners reach. */
    record Reach(String name, double low, double high) { }

    /** The key of a track that holds at a frame: the last one at or before it (every track here is still by then). */
    private static JsonElement held(JsonObject clip, String node, String track, int frame) {
        if (clip == null || !clip.getAsJsonObject("nodeAnimations").has(node)) return null;
        JsonObject tracks = clip.getAsJsonObject("nodeAnimations").getAsJsonObject(node);
        if (!tracks.has(track)) return null;
        JsonElement best = null;
        for (JsonElement k : tracks.getAsJsonArray(track)) {
            if (k.getAsJsonObject().get("time").getAsInt() <= frame) best = k.getAsJsonObject().get("delta");
        }
        return best;
    }

    /**
     * Walks a model as the game poses it (the official Blockbench plugin's rules, as design/render/blocky.py has them:
     * a node stands at its parent's shape offset plus its own position, turned by its orientation; a box is that,
     * moved by its shape's offset and stretched). With a clip, each node takes the key that holds at the frame.
     */
    private static void walk(JsonObject node, double[] at, double[] q, double[] parentOffset, JsonObject clip, int frame, List<Reach> out) {
        String name = node.get("name").getAsString();
        double[] pos = vec(node.getAsJsonObject("position"));
        JsonElement moved = held(clip, name, "position", frame);
        if (moved != null) {
            double[] d = vec(moved.getAsJsonObject());
            pos = new double[]{pos[0] + d[0], pos[1] + d[1], pos[2] + d[2]};
        }
        double[] local = turn(q, new double[]{parentOffset[0] + pos[0], parentOffset[1] + pos[1], parentOffset[2] + pos[2]});
        double[] here = {at[0] + local[0], at[1] + local[1], at[2] + local[2]};
        JsonObject o = node.getAsJsonObject("orientation");
        double[] rot = times(q, new double[]{o.get("x").getAsDouble(), o.get("y").getAsDouble(), o.get("z").getAsDouble(), o.get("w").getAsDouble()});
        JsonObject shape = node.getAsJsonObject("shape");
        double[] offset = vec(shape.getAsJsonObject("offset"));
        if (!shape.get("type").getAsString().equals("none")) {
            JsonElement shown = held(clip, name, "shapeVisible", frame);
            if (shown == null || shown.getAsBoolean()) {
                double[] size = size(shape), stretch = vec(shape.getAsJsonObject("stretch"));
                double low = Double.MAX_VALUE, high = -Double.MAX_VALUE;
                for (int c = 0; c < 8; c++) {
                    double[] corner = turn(rot, new double[]{
                            offset[0] + stretch[0] * size[0] / 2 * ((c & 1) == 0 ? -1 : 1),
                            offset[1] + stretch[1] * size[1] / 2 * ((c & 2) == 0 ? -1 : 1),
                            offset[2] + stretch[2] * size[2] / 2 * ((c & 4) == 0 ? -1 : 1)});
                    low = Math.min(low, here[1] + corner[1]);
                    high = Math.max(high, here[1] + corner[1]);
                }
                out.add(new Reach(name, low, high));
            }
        }
        if (node.has("children")) {
            for (JsonElement c : node.getAsJsonArray("children")) walk(c.getAsJsonObject(), here, rot, offset, clip, frame, out);
        }
    }

    private static List<Reach> pose(JsonObject model, JsonObject clip, int frame) {
        List<Reach> out = new ArrayList<>();
        for (JsonElement n : model.getAsJsonArray("nodes")) {
            walk(n.getAsJsonObject(), new double[3], new double[]{0, 0, 0, 1}, new double[3], clip, frame, out);
        }
        return out;
    }

    private static int count(JsonObject node) {
        int n = 1;
        if (node.has("children")) for (JsonElement c : node.getAsJsonArray("children")) n += count(c.getAsJsonObject());
        return n;
    }

    @Test
    void everyPropHasItsModelItsClipAndItsBeats() throws IOException {
        Map<String, Prop.Def> props = Prop.all();
        assertFalse(props.isEmpty(), "props.json names no prop");
        for (Prop.Def d : props.values()) {
            Path file = MODELS.resolve(d.id() + ".json");
            assertTrue(Files.exists(file), d.id() + " has no model asset in the pack");
            JsonObject asset = read(file);
            assertTrue(Files.exists(COMMON.resolve(asset.get("Model").getAsString())), d.id() + ": no model file " + asset.get("Model"));
            assertTrue(Files.exists(COMMON.resolve(asset.get("Texture").getAsString())), d.id() + ": no texture " + asset.get("Texture"));
            JsonObject sets = asset.getAsJsonObject("AnimationSets");
            assertTrue(sets.has(d.clip()), d.id() + " has no animation set named " + d.clip());
            JsonObject entry = sets.getAsJsonObject(d.clip()).getAsJsonArray("Animations").get(0).getAsJsonObject();
            assertFalse(entry.get("Looping").getAsBoolean(), d.id() + ": a prop's clip is its whole life, it does not loop");
            Path clipFile = COMMON.resolve(entry.get("Animation").getAsString());
            assertTrue(Files.exists(clipFile), d.id() + ": no clip " + clipFile);
            JsonObject clip = read(clipFile);
            assertEquals(Math.round(clip.get("duration").getAsInt() * 1000 / 60.0), d.ms(), d.id() + ": ms is the clip's length (60 frames a second)");
            assertTrue(clip.get("holdLastKeyframe").getAsBoolean(), d.id() + ": the clip holds its end, which shows nothing");
            assertTrue(d.breakMs() > 0 && d.breakMs() < d.ms(), d.id() + " breaks while its clip plays");
            assertTrue(d.wide() > 0 && d.deep() > 0 && d.tall() > 0, d.id() + " has a size");
            for (Prop.Beat b : List.of(d.erupt(), d.broke())) {
                if (b.system() != null) {
                    assertTrue(Files.exists(FxAssetsTest.SERVER.resolve(b.system() + ".particlesystem")), d.id() + " names a particle system the pack lacks: " + b.system());
                }
                if (b.sound() != null) {
                    assertTrue(THE_GAMES_SOUNDS.contains(b.sound()), d.id() + " names a sound that is not on the list of the game's: " + b.sound());
                }
            }
        }
    }

    @Test
    void aPropWaitsUnderTheGroundComesOutAndEndsWithNothingShowing() throws IOException {
        for (Prop.Def d : Prop.all().values()) {
            JsonObject asset = read(MODELS.resolve(d.id() + ".json"));
            JsonObject model = read(COMMON.resolve(asset.get("Model").getAsString()));
            JsonObject clip = read(COMMON.resolve(asset.getAsJsonObject("AnimationSets").getAsJsonObject(d.clip()).getAsJsonArray("Animations")
                    .get(0).getAsJsonObject().get("Animation").getAsString()));
            // as it is stood, before its clip has reached the client: nothing above the floor
            List<Reach> rest = pose(model, null, 0);
            assertFalse(rest.isEmpty(), d.id() + " has no box");
            for (Reach r : rest) assertTrue(r.high() <= 0.001, d.id() + ": " + r.name() + " shows above the ground at rest, by " + r.high() + " texels");
            // half way to its break it stands as tall as props.json says (64 texels to a block), and on the floor
            int standing = (int) (d.breakMs() * 60 / 1000.0 / 2);
            List<Reach> out = pose(model, clip, standing);
            double top = out.stream().mapToDouble(Reach::high).max().orElse(0) / 64.0;
            assertEquals(d.tall(), top, 0.25, d.id() + ": how tall it stands at frame " + standing);
            double foot = out.stream().mapToDouble(Reach::low).min().orElse(0) / 64.0;
            if (d.ground()) {
                assertTrue(foot <= 0.03 && foot > -0.6, d.id() + ": its lowest point when it is out is at " + foot + " blocks");
            } else {
                // its drawings hang at a chest's height; the blocks it throws land on the floor and lie there on a corner
                assertTrue(foot > -0.1, d.id() + " hangs above the floor: its lowest point when it is out is at " + foot + " blocks");
            }
            // and every box of it is hidden by the clip's last key, which the clip holds
            int end = clip.get("duration").getAsInt();
            assertTrue(pose(model, clip, end).isEmpty(), d.id() + ": something still shows when its clip has ended");
            JsonObject tracks = clip.getAsJsonObject("nodeAnimations");
            for (Reach r : rest) {
                assertTrue(tracks.has(r.name()) && tracks.getAsJsonObject(r.name()).has("shapeVisible"), d.id() + ": " + r.name() + " is never hidden");
            }
        }
    }

    @Test
    void aPropsModelKeepsTheLimitsTheGameSetsAModel() throws IOException {
        for (Prop.Def d : Prop.all().values()) {
            JsonObject asset = read(MODELS.resolve(d.id() + ".json"));
            JsonObject model = read(COMMON.resolve(asset.get("Model").getAsString()));
            assertEquals("character", model.get("format").getAsString(), d.id() + ": 64 texels to a block");
            int nodes = 0;
            for (JsonElement n : model.getAsJsonArray("nodes")) nodes += count(n.getAsJsonObject());
            assertTrue(nodes <= 255, d.id() + " has " + nodes + " nodes: 255 at most");
            BufferedImage tex = ImageIO.read(COMMON.resolve(asset.get("Texture").getAsString()).toFile());
            assertNotNull(tex, d.id() + ": the texture does not read");
            assertTrue(tex.getWidth() <= 512 && tex.getHeight() <= 512, d.id() + ": a model's texture is 512 px at most, this is " + tex.getWidth() + " by " + tex.getHeight());
            for (int y = 0; y < tex.getHeight(); y++) {
                for (int x = 0; x < tex.getWidth(); x++) {
                    int alpha = tex.getRGB(x, y) >>> 24;
                    assertTrue(alpha == 0 || alpha == 255, d.id() + ": a texel is whole or absent; " + x + ", " + y + " has alpha " + alpha);
                }
            }
            // every face lies on the texture, and so does the frame its clip moves it to (the flash)
            JsonObject clip = read(COMMON.resolve(asset.getAsJsonObject("AnimationSets").getAsJsonObject(d.clip()).getAsJsonArray("Animations")
                    .get(0).getAsJsonObject().get("Animation").getAsString()));
            for (JsonElement n : model.getAsJsonArray("nodes")) faces(n.getAsJsonObject(), tex, d.id(), clip.getAsJsonObject("nodeAnimations"));
            JsonObject box = asset.getAsJsonObject("HitBox");
            assertTrue(box.getAsJsonObject("Max").get("Y").getAsDouble() >= d.tall(), d.id() + ": its box holds it when it is out");
        }
    }

    private static void faces(JsonObject node, BufferedImage tex, String id, JsonObject tracks) {
        JsonObject shape = node.getAsJsonObject("shape");
        String name = node.get("name").getAsString();
        if (!shape.get("type").getAsString().equals("none")) {
            // a UV key moves every face's window: +y is up the texture, toward its top. A box's second frame lies
            // above its own; a strip of drawings lies above and below the one its layout points at
            int up = 0, down = 0;
            if (tracks.has(name) && tracks.getAsJsonObject(name).has("shapeUvOffset")) {
                for (JsonElement k : tracks.getAsJsonObject(name).getAsJsonArray("shapeUvOffset")) {
                    JsonObject delta = k.getAsJsonObject().getAsJsonObject("delta");
                    assertEquals(0, delta.get("x").getAsInt(), id + ": " + name + "'s frames lie one above the other");
                    up = Math.max(up, delta.get("y").getAsInt());
                    down = Math.max(down, -delta.get("y").getAsInt());
                }
            }
            double[] size = size(shape);
            for (Map.Entry<String, JsonElement> f : shape.getAsJsonObject("textureLayout").entrySet()) {
                JsonObject off = f.getValue().getAsJsonObject().getAsJsonObject("offset");
                int x = off.get("x").getAsInt(), y = off.get("y").getAsInt();
                boolean side = f.getKey().equals("left") || f.getKey().equals("right"), flat = f.getKey().equals("top") || f.getKey().equals("bottom");
                double w = side ? size[2] : size[0], h = flat ? size[2] : size[1];
                assertTrue(x >= 0 && y - up >= 0 && x + w <= tex.getWidth() && y + down + h <= tex.getHeight(),
                        id + ": the " + f.getKey() + " face of " + name + " lies off the texture (at " + x + ", " + y + ", moved up by " + up + " and down by " + down + ")");
            }
        }
        if (node.has("children")) for (JsonElement c : node.getAsJsonArray("children")) faces(c.getAsJsonObject(), tex, id, tracks);
    }

    /**
     * Since Dec 5 no prop of a fight has a lamp (Angel, on the frames of a night fight, where a Maul's lamp turned the
     * whole enemy line red: "no lamp"): a hit glows because its drawing is fullbright, and lights nothing. A trial may
     * still carry one, and check 17 takes one as a word; what a lamp has to be is still held here.
     */
    @Test
    void aPropOfAFightHasNoLampAndALampOnlyDies() throws IOException {
        for (Prop.Def d : Prop.all().values()) {
            JsonObject asset = read(MODELS.resolve(d.id() + ".json"));
            JsonObject entry = asset.getAsJsonObject("AnimationSets").getAsJsonObject(d.clip()).getAsJsonArray("Animations").get(0).getAsJsonObject();
            if (!d.ground()) {
                // an animation blends in from the rest pose over 0.2 s unless it says otherwise, and this prop's rest
                // pose is under the floor: 0.1.14 showed its drawings rise through the lawn (Dec 4)
                assertTrue(entry.has("BlendingDuration") && entry.get("BlendingDuration").getAsDouble() == 0, d.id() + ": its clip starts where its first key says, with no blending");
            }
            if (!d.trial()) {
                assertTrue(d.lamp().isEmpty(), d.id() + " is a prop of a fight and has a lamp: a hit lights nothing (Angel, Dec 5)");
                assertFalse(asset.has("Light"), d.id() + " is a prop of a fight and has a light in its model asset");
            }
            if (d.lamp().isEmpty()) continue;
            assertFalse(asset.has("Light"), d.id() + " has a lamp in steps and a light in its model asset: the asset's is on for as long as the prop is there");
            lampDies(d.id(), d.lamp(), d.breakMs());
        }
        // the lamps the two hits had until Dec 5, as check 17 still takes them: each flares with the clip's first frame and only dies
        Prop.Def ice = Prop.def("Rpg_Prop_Ice_Impact"), claws = Prop.def("Rpg_Prop_Claw_Swipe");
        lampDies("the ice impact's old lamp", Prop.lamp("0.39f.3_83.28c.3_183.146.2_300.023.2_417.off"), ice.breakMs());
        lampDies("the claw swipe's old lamp", Prop.lamp("0.f83.3_133.c52.3_267.831.2_400.410.2_533.off"), claws.breakMs());
        // a prop with another lamp is the same prop in everything else
        Prop.Def lit = ice.withLamp(Prop.lamp("0.39f.3_417.off"));
        assertEquals(2, lit.lamp().size());
        assertTrue(lit.fits() == ice.fits() && lit.front() == ice.front() && lit.lean() == ice.lean() && lit.chest() == ice.chest() && lit.id().equals(ice.id()));
        Prop.Def mid = Prop.def("Rpg_Prop_Ice_Impact_Mid").withLamp(List.of());
        assertTrue(mid.lamp().isEmpty() && "Rpg_Prop_Ice_Impact".equals(mid.of()) && mid.chest() == Prop.def("Rpg_Prop_Ice_Impact_Mid").chest());
    }

    private static void lampDies(String id, List<Prop.Lamp> lamp, int breakMs) {
        assertNotNull(lamp, id + " is no lamp");
        Prop.Lamp first = lamp.get(0), last = lamp.get(lamp.size() - 1);
        assertTrue(first.ms() == 0 && first.lit(), id + ": the lamp is lit with the clip's first frame");
        assertFalse(last.lit(), id + ": the lamp's last step puts it out");
        assertTrue(last.ms() < breakMs, id + ": the lamp is out before the drawing has ended (at " + last.ms() + " of " + breakMs + " ms)");
        int before = -1, bright = 99;
        for (Prop.Lamp l : lamp) {
            assertTrue(l.ms() > before, id + ": the lamp's steps come one after the other");
            before = l.ms();
            if (!l.lit()) continue;
            for (int level : new int[]{l.red(), l.green(), l.blue()}) assertTrue(level >= 0 && level <= 15, id + ": a light's level is 0 to 15, not " + level);
            assertTrue(l.radius() >= 1 && l.radius() <= 6, id + ": a hit lights what it hits, not the lawn: radius " + l.radius());
            int most = Math.max(l.red(), Math.max(l.green(), l.blue()));
            assertTrue(most > 0 && most <= bright, id + ": the lamp only dies down (" + l + ")");
            bright = most;
            assertTrue(l.green() <= most - 4 || l.green() < 6, id + ": little green in a lamp over a lawn (" + l + ")");
        }
    }

    @Test
    void aLampIsOneWordOfACommand() {
        List<Prop.Lamp> l = Prop.lamp("0.39f.3_83.28C.3_417.off");
        assertNotNull(l);
        assertEquals(3, l.size());
        assertEquals(new Prop.Lamp(0, 3, 9, 15, 3), l.get(0));
        assertEquals(new Prop.Lamp(83, 2, 8, 12, 3), l.get(1));
        assertFalse(l.get(2).lit());
        assertEquals(417, l.get(2).ms());
        assertEquals(3, l.get(0).light().radius);
        assertEquals(15, l.get(0).light().blue);
        for (String no : new String[]{null, "", "slash", "packet", "dark", "0.39f", "0.39f.3_", "0.39f.3_0.28c.3", "0.zzz.3", "0.39f.3_50.28c.99", "39f.3"}) {
            assertNull(Prop.lamp(no), "not a lamp: " + no);
        }
    }

    static final dev.fragment.rpg.stage.Stage.HitNumbers HIT = new dev.fragment.rpg.stage.Stage.HitNumbers(0.5, 1.0, 1.4, 0.05, 0.62, 0.515);

    /**
     * A flat prop is fitted to what it hits (Stage.hit; 0.1.17): props.json says the height of the unit it was drawn
     * for, which is the wolf's in clips.json, how far toward the camera its drawings hang, which is where the model
     * has them, and how high its middle hangs, which is where its flash is thrown out. A prop that stands on the
     * ground is stood as it is.
     */
    @Test
    void aFlatPropSaysWhatItIsFittedBy() throws IOException {
        double wolf = read(DATA.resolve("clips.json")).getAsJsonObject("units").getAsJsonObject("Wolf").getAsJsonArray("box").get(3).getAsDouble();
        dev.fragment.rpg.stage.Stage.Size bear = new dev.fragment.rpg.stage.Stage.Size(1.5, 1.1, 0.84, 2.17);
        int flats = 0;
        for (Prop.Def d : Prop.all().values()) {
            if (d.ground()) {
                assertTrue(d.fits() == 0 && d.front() == 0 && d.lean() == 0 && d.chest() == 0 && d.of() == null, d.id() + " stands on the ground and is stood as it is");
                assertEquals(new dev.fragment.rpg.stage.Stage.HitPlace(1, 3, -0.5, 0, 1), d.place(bear, true, false, new double[]{3, -0.5}, new double[]{-1, 13}, HIT));
                assertEquals(new dev.fragment.rpg.stage.Stage.Hit(1, 0), d.fit(bear, true, HIT));
                assertEquals(d, Prop.level(d, bear, false, HIT), d.id() + " has no copies");
                continue;
            }
            flats++;
            assertEquals(wolf, d.fits(), 1e-9, d.id() + " was drawn for a wolf");
            JsonObject asset = read(MODELS.resolve(d.id() + ".json"));
            JsonObject model = read(COMMON.resolve(asset.get("Model").getAsString()));
            JsonObject clip = read(COMMON.resolve(asset.getAsJsonObject("AnimationSets").getAsJsonObject(d.clip()).getAsJsonArray("Animations")
                    .get(0).getAsJsonObject().get("Animation").getAsString()));
            int drawings = 0;
            for (JsonElement n : model.getAsJsonArray("nodes").get(0).getAsJsonObject().getAsJsonArray("children")) {
                JsonObject node = n.getAsJsonObject();
                if (!node.get("name").getAsString().startsWith("Draw")) continue;
                drawings++;
                assertEquals(d.front(), node.getAsJsonObject("position").get("z").getAsDouble() / 64.0, 0.002, d.id() + ": front is where " + node.get("name") + " hangs");
            }
            assertTrue(drawings >= 1, d.id() + " has no drawing");
            assertTrue(Math.abs(d.lean()) <= 0.4, d.id() + ": the middle of its ink is " + d.lean() + " from its place");
            assertEquals(1.0, d.fit(new dev.fragment.rpg.stage.Stage.Size(1.5, 1.69, 0.49, wolf), false, HIT).scale(), 1e-9,
                    d.id() + " at the wolf it was drawn for is as it was built");
            // chest: the flash is a star thrown out about the prop's middle
            Reach flash = pose(model, clip, 3).stream().filter(r -> r.name().equals("Flash")).findFirst().orElseThrow();
            assertEquals(d.chest(), (flash.low() + flash.high()) / 2 / 64.0, 0.02, d.id() + ": chest is where its flash is thrown out");
        }
        assertTrue(flats >= 2, "the ice impact and the claw swipe");
        // measured by prop3.py from the drawings (0.1.18): the claw's three marks lean to one side, the ice burst does not
        assertEquals(0.22, Prop.def("Rpg_Prop_Claw_Swipe").lean(), 0.03);
        assertEquals(0.0, Prop.def("Rpg_Prop_Ice_Impact").lean(), 0.03);
        assertEquals(0.0, Prop.def("Rpg_Prop_Bite").lean(), 0.03, "a bite's jaws are even about its middle");
    }

    /**
     * A hit is one size on every ordinary unit (Angel, Dec 5), so a taller unit is reached by a copy of the prop that
     * hangs higher (0.1.19): the same prop in everything but its height, with its prop's texture, and with blocks
     * that still fall to the floor and never through it.
     */
    @Test
    void aHigherCopyIsItsPropHungHigherAndItsBlocksStillFallToTheFloor() throws IOException {
        int copies = 0, ofAFight = 0;
        for (Prop.Def d : Prop.all().values()) {
            if (d.ground()) continue;
            JsonObject asset = read(MODELS.resolve(d.id() + ".json"));
            JsonObject model = read(COMMON.resolve(asset.get("Model").getAsString()));
            JsonObject clip = read(COMMON.resolve(asset.getAsJsonObject("AnimationSets").getAsJsonObject(d.clip()).getAsJsonArray("Animations")
                    .get(0).getAsJsonObject().get("Animation").getAsString()));
            // whatever the height: no block it throws is ever under the floor while it shows (it lies there on a corner).
            // The flash is a quad whose empty corners dip under the lawn, which hides them.
            for (int frame = 1; frame <= clip.get("duration").getAsInt(); frame++) {
                for (Reach r : pose(model, clip, frame)) {
                    if (!r.name().startsWith("Bit")) continue;
                    assertTrue(r.low() / 64.0 > -0.1, d.id() + ": " + r.name() + " is " + r.low() / 64.0 + " blocks under the floor at frame " + frame);
                }
            }
            if (d.of() == null) continue;
            copies++;
            if (!d.trial()) ofAFight++;
            Prop.Def own = Prop.def(d.of());
            assertNotNull(own, d.id() + " is a copy of " + d.of() + ", which props.json lacks");
            assertTrue(own.of() == null, d.id() + " is a copy of a copy");
            assertEquals(own.trial(), d.trial(), d.id() + " and its prop are both trials or neither");
            assertTrue(d.chest() > own.chest() + 0.1, d.id() + " hangs higher than its prop: " + d.chest() + " over " + own.chest());
            assertTrue(d.fits() == own.fits() && d.front() == own.front() && d.lean() == own.lean() && d.ms() == own.ms() && d.breakMs() == own.breakMs()
                    && d.clip().equals(own.clip()) && d.wide() == own.wide() && d.deep() == own.deep() && d.lamp().equals(own.lamp()), d.id() + " differs from its prop in more than its height");
            assertEquals(read(MODELS.resolve(own.id() + ".json")).get("Texture").getAsString(), asset.get("Texture").getAsString(), d.id() + " shows its prop's texture");
            // the same shapes: every node of the prop, under the same name
            assertEquals(names(read(COMMON.resolve(read(MODELS.resolve(own.id() + ".json")).get("Model").getAsString()))), names(model), d.id() + " has its prop's shapes");
            // an ice block that has the time comes down to the floor: the lowest any block of the copy gets is the floor, not the height it was lifted by
            double lowest = Double.MAX_VALUE;
            for (int frame = 1; frame <= clip.get("duration").getAsInt(); frame++) {
                for (Reach r : pose(model, clip, frame)) if (r.name().startsWith("Bit")) lowest = Math.min(lowest, r.low() / 64.0);
            }
            assertTrue(lowest < d.chest() - own.chest(), d.id() + ": its blocks come no lower than " + lowest + ", as if the floor were lifted with it");
        }
        assertEquals(14, ofAFight, "the seven hits of a fight (ice impact, claw swipe, bite, fire burst, blade's slash, arrow's hit, arcane hit) each have two higher copies");
        assertTrue(copies >= ofAFight, "and a trial that is a hit may have its own");
        for (String id : new String[]{"Rpg_Prop_Ice_Impact", "Rpg_Prop_Claw_Swipe", "Rpg_Prop_Bite", "Rpg_Prop_Fire_Burst", "Rpg_Prop_Blade_Slash", "Rpg_Prop_Arrow_Hit", "Rpg_Prop_Arcane_Hit"}) {
            List<Prop.Def> all = Prop.copies(Prop.def(id));
            assertEquals(List.of(id, id + "_Mid", id + "_High"), all.stream().map(Prop.Def::id).toList(), "the lowest first");
            assertEquals(all, Prop.copies(Prop.def(id + "_High")), "asked through a copy, the same three");
            assertEquals(58 / 64.0, all.get(0).chest(), 0.001);
            assertEquals(77 / 64.0, all.get(1).chest(), 0.001);
            assertEquals(99 / 64.0, all.get(2).chest(), 0.001);
            // a wolf has the prop as it was drawn, the hero the copy at a person's chest, a Trork Warrior the high one, a bear the middle one
            assertEquals(id, Prop.level(Prop.def(id), new dev.fragment.rpg.stage.Stage.Size(1.5, 1.69, 0.49, 1.76), false, HIT).id());
            assertEquals(id + "_Mid", Prop.level(Prop.def(id), new dev.fragment.rpg.stage.Stage.Size(0.23, 0.20, 0.39, 1.89), false, HIT).id());
            assertEquals(id + "_High", Prop.level(Prop.def(id), new dev.fragment.rpg.stage.Stage.Size(0.84, 0.21, 0.85, 2.31), false, HIT).id());
            assertEquals(id + "_Mid", Prop.level(Prop.def(id), new dev.fragment.rpg.stage.Stage.Size(1.52, 1.08, 0.84, 2.17), false, HIT).id());
            // a Chieftain is special: larger (1.31), and the middle copy scaled reaches its chest
            assertEquals(id + "_Mid", Prop.level(Prop.def(id), new dev.fragment.rpg.stage.Stage.Size(0.84, 0.21, 0.85, 2.31), true, HIT).id());
        }
    }

    private static List<String> names(JsonObject model) {
        List<String> out = new ArrayList<>();
        for (JsonElement n : model.getAsJsonArray("nodes")) names(n.getAsJsonObject(), out);
        return out;
    }

    private static void names(JsonObject node, List<String> out) {
        out.add(node.get("name").getAsString());
        if (node.has("children")) for (JsonElement c : node.getAsJsonArray("children")) names(c.getAsJsonObject(), out);
    }

    /**
     * The four hits of 2026-12-06 (step 2 of the order of Dec 5): the hits that landed as one of the game's
     * particle systems, each drawn and stood as a flat prop of ours. Trials in 0.1.26, in the fight since 0.1.27.
     * A check plays one beside the game's system it took the place of, so the checks' table must name props that are
     * there, fitted as a hit is, with their higher copies and no lamp; and the fight's data must name each of them.
     */
    @Test
    void theFourHitsOfDecemberSixAreFightPropsAndTheChecksKnowThem() throws IOException {
        JsonObject look = read(DATA.resolve("look.json"));
        String named = look.getAsJsonObject("effects").getAsJsonObject("land").toString() + look.getAsJsonObject("lands");
        assertEquals(List.of("fire", "blade", "arrow", "arcane"), java.util.Arrays.stream(Checks.DRAWN).map(t -> t[0]).toList());
        for (String[] t : Checks.DRAWN) {
            String id = t[1];
            Prop.Def d = Prop.def(id);
            assertTrue(d != null && !d.trial() && d.of() == null, id + " is a prop of a fight in props.json");
            assertTrue(d.fits() > 0 && d.front() > 0, id + " is fitted as a hit is: by the wolf's height, hung in front of its target");
            assertTrue(d.lamp().isEmpty(), id + " has no lamp (Angel, Dec 5)");
            assertEquals(List.of(id, id + "_Mid", id + "_High"), Prop.copies(d).stream().map(Prop.Def::id).toList(), id + " has its two higher copies");
            assertTrue(d.ms() >= 700 && d.ms() <= 1100, id + " is over in about a second: " + d.ms());
            assertTrue(Math.abs(d.lean()) <= 0.15, id + " is even about its middle, or nearly: " + d.lean());
            assertTrue(named.contains("\"" + id + "\""), "the fight's data names " + id);
            assertFalse(t[4].startsWith("Rpg_"), "what " + id + " took the place of was the game's: " + t[4]);
        }
        // where each lands (look.json; a blade only where the game's files put one in the unit's hand)
        JsonObject land = look.getAsJsonObject("effects").getAsJsonObject("land"), lands = look.getAsJsonObject("lands");
        assertEquals("Rpg_Prop_Fire_Burst", land.get("fire").getAsString());
        assertEquals("Magic_Hit", land.get("arcane").getAsString(), "mends and wards keep arcane's landing until they have their own");
        for (String unit : List.of("Mage", "Healer", "Owl")) assertEquals("Rpg_Prop_Arcane_Hit", lands.getAsJsonObject(unit).get("Strike").getAsString());
        assertEquals("Rpg_Prop_Arrow_Hit", lands.getAsJsonObject("Skeleton Archer").get("Shot").getAsString());
        for (String unit : List.of("Trork Warrior", "Trork Chieftain")) {
            for (Map.Entry<String, JsonElement> e : lands.getAsJsonObject(unit).entrySet()) assertEquals("Rpg_Prop_Blade_Slash", e.getValue().getAsString(), unit + "'s " + e.getKey());
        }
        for (String unit : List.of("Aberrant Brute", "Zombie", "Ghoul", "Warrior", "Tank")) assertFalse(lands.has(unit), unit + " holds no blade the game's files name");
    }

    @Test
    void aTrialIsInNoFight() throws IOException {
        try (Stream<Path> files = Files.list(DATA)) {
            for (Path p : files.filter(f -> f.toString().endsWith(".json") && !f.getFileName().toString().equals("props.json")).toList()) {
                assertFalse(Files.readString(p).contains("Rpg_Trial_"), p.getFileName() + " names a trial");
            }
        }
    }
}
