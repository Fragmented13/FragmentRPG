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

    static JsonObject read(Path p) throws IOException {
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

    private static double[] numbers(JsonObject o) {
        double[] v = vec(o);
        return o.has("w") ? new double[]{v[0], v[1], v[2], o.get("w").getAsDouble()} : v;
    }

    /** What a track of places, turns or stretches says between two of its keys (Dec 24: what is given to a body never stands still); null: nothing. */
    private static double[] between(JsonObject clip, String node, String track, int frame) {
        if (clip == null || !clip.getAsJsonObject("nodeAnimations").has(node)) return null;
        JsonObject tracks = clip.getAsJsonObject("nodeAnimations").getAsJsonObject(node);
        if (!tracks.has(track) || tracks.getAsJsonArray(track).isEmpty()) return null;
        JsonObject a = null, b = null;
        for (JsonElement e : tracks.getAsJsonArray(track)) {
            JsonObject k = e.getAsJsonObject();
            if (a == null || k.get("time").getAsInt() <= frame) a = k;
            else if (b == null) b = k;
        }
        double[] from = numbers(a.getAsJsonObject("delta"));
        if (b == null || a.get("time").getAsInt() > frame) return from;
        double[] to = numbers(b.getAsJsonObject("delta"));
        double t = (frame - a.get("time").getAsInt()) / (double) (b.get("time").getAsInt() - a.get("time").getAsInt());
        if (a.has("interpolationType") && a.get("interpolationType").getAsString().equals("smooth")) t = t * t * (3 - 2 * t);
        double same = 0, long_ = 0;
        for (int i = 0; i < from.length; i++) same += from[i] * to[i];
        double[] out = new double[from.length];
        for (int i = 0; i < out.length; i++) {
            out[i] = from[i] + ((from.length == 4 && same < 0 ? -to[i] : to[i]) - from[i]) * t;
            long_ += out[i] * out[i];
        }
        if (out.length == 4) for (int i = 0; i < 4; i++) out[i] /= Math.sqrt(long_);
        return out;
    }

    /** The key of a track that holds at a frame: the last one at or before it. */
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
     * moved by its shape's offset and stretched). With a clip, each node is where its keys have it at the frame.
     */
    private static void walk(JsonObject node, double[] at, double[] q, double[] parentOffset, JsonObject clip, int frame, List<Reach> out) {
        String name = node.get("name").getAsString();
        double[] pos = vec(node.getAsJsonObject("position"));
        double[] moved = between(clip, name, "position", frame), turned = between(clip, name, "orientation", frame), wide = between(clip, name, "shapeStretch", frame);
        if (moved != null) pos = new double[]{pos[0] + moved[0], pos[1] + moved[1], pos[2] + moved[2]};
        double[] local = turn(q, new double[]{parentOffset[0] + pos[0], parentOffset[1] + pos[1], parentOffset[2] + pos[2]});
        double[] here = {at[0] + local[0], at[1] + local[1], at[2] + local[2]};
        JsonObject o = node.getAsJsonObject("orientation");
        double[] rot = times(q, new double[]{o.get("x").getAsDouble(), o.get("y").getAsDouble(), o.get("z").getAsDouble(), o.get("w").getAsDouble()});
        if (turned != null) rot = times(rot, turned);
        JsonObject shape = node.getAsJsonObject("shape");
        double[] offset = vec(shape.getAsJsonObject("offset"));
        if (!shape.get("type").getAsString().equals("none")) {
            JsonElement shown = held(clip, name, "shapeVisible", frame);
            if (shown == null || shown.getAsBoolean()) {
                double[] size = size(shape), stretch = vec(shape.getAsJsonObject("stretch"));
                if (wide != null) for (int i = 0; i < 3; i++) stretch[i] *= wide[i];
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

    static List<Reach> pose(JsonObject model, JsonObject clip, int frame) {
        List<Reach> out = new ArrayList<>();
        for (JsonElement n : model.getAsJsonArray("nodes")) {
            walk(n.getAsJsonObject(), new double[3], new double[]{0, 0, 0, 1}, new double[3], clip, frame, out);
        }
        return out;
    }

    static int count(JsonObject node) {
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
            if (d.ground()) {                               // (what is given may hang over the head: a die)
                assertTrue((foot <= 0.03 || d.round() > 0) && foot > -0.6, d.id() + ": its lowest point when it is out is at " + foot + " blocks");
            } else {
                // its drawings hang about its middle; the blocks it throws fall to the lawn under the tallest target, which
                // is lower than the model's own floor: a fight lifts the whole model (prop3.py, FLOOR)
                assertTrue(foot > -1.35, d.id() + " hangs above the floor: its lowest point when it is out is at " + foot + " blocks");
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
                // a mirrored face is read leftward from its rect's right edge (tech notes, "A model's mirrored texture")
                if (f.getValue().getAsJsonObject().getAsJsonObject("mirror").get("x").getAsBoolean()) {
                    x -= f.getKey().equals("left") || f.getKey().equals("right") ? (int) size[2] : (int) size[0];
                }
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
        assertEquals("Rpg_Prop_Blade_Slash_L", Prop.def("Rpg_Prop_Blade_Slash").withLamp(List.of()).twin());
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

    static final dev.fragment.rpg.stage.Stage.HitNumbers HIT = new dev.fragment.rpg.stage.Stage.HitNumbers(0.5, 1.0, 1.4, 0.05, 0.62, 0.515, 0.58);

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
                assertTrue(d.fits() == 0 && d.front() == 0 && d.lean() == 0 && d.chest() == 0, d.id() + " stands on the ground and is stood as it is");
                if (d.round() > 0) continue;                    // round a body: the next test
                assertEquals(new dev.fragment.rpg.stage.Stage.HitPlace(1, 3, -0.5, 0, 0, 1), d.place(bear, true, false, new double[]{3, -0.5}, new double[]{-1, 13}, HIT));
                assertEquals(new dev.fragment.rpg.stage.Stage.Hit(1, 0), d.fit(bear, true, HIT));
                continue;
            }
            flats++;
            assertEquals(wolf, d.fits(), 1e-9, d.id() + " was drawn for a wolf");
            JsonObject asset = read(MODELS.resolve(d.id() + ".json"));
            JsonObject model = read(COMMON.resolve(asset.get("Model").getAsString()));
            JsonObject clip = read(COMMON.resolve(asset.getAsJsonObject("AnimationSets").getAsJsonObject(d.clip()).getAsJsonArray("Animations")
                    .get(0).getAsJsonObject().get("Animation").getAsString()));
            // its drawings lean back to face the eye (prop3.py, TILT), about a middle that hangs at chest and front before its
            // place: a drawing whose own middle is elsewhere lies up or down that plane from there
            int drawings = 0;
            for (JsonElement n : model.getAsJsonArray("nodes").get(0).getAsJsonObject().getAsJsonArray("children")) {
                JsonObject node = n.getAsJsonObject();
                if (!node.get("name").getAsString().startsWith("Draw")) continue;
                drawings++;
                double tilt = -2 * Math.toDegrees(Math.asin(node.getAsJsonObject("orientation").get("x").getAsDouble()));
                assertEquals(30, tilt, 0.01, d.id() + ": " + node.get("name") + " leans back " + tilt + " degrees");
                double z = node.getAsJsonObject("position").get("z").getAsDouble() / 64.0;
                double lifted = held(clip, node.get("name").getAsString(), "position", 1).getAsJsonObject().get("y").getAsDouble();
                double y = (node.getAsJsonObject("position").get("y").getAsDouble() + lifted) / 64.0;
                double up = (y - d.chest()) / Math.cos(Math.toRadians(30));                      // so far up its plane
                assertEquals(d.front(), z + up * Math.sin(Math.toRadians(30)), 0.01, d.id() + ": front is where " + node.get("name") + " hangs");
                // (Dec 24: a drawing's strips are cut to what is drawn, so the middle of one may lie to the side of the whole)
                assertTrue(Math.abs(up) < 1.7, d.id() + ": its drawing lies " + up + " from its middle");
            }
            assertTrue(drawings >= 1, d.id() + " has no drawing");
            assertTrue(Math.abs(d.lean()) <= 0.4, d.id() + ": the middle of its ink is " + d.lean() + " from its place");
            assertEquals(1.0, d.fit(new dev.fragment.rpg.stage.Stage.Size(1.5, 1.69, 0.49, wolf), false, HIT).scale(), 1e-9,
                    d.id() + " at the wolf it was drawn for is as it was built");
        }
        assertTrue(flats >= 2, "the ice impact and the claw swipe");
        // measured by prop3.py from the drawings of its table (0.1.18); those of blows6.py are drawn about their own middle (Dec 24)
        assertEquals(0.0, Prop.def("Rpg_Prop_Claw_Swipe").lean(), 0.03);
        assertEquals(0.0, Prop.def("Rpg_Prop_Ice_Impact").lean(), 0.03);
        assertEquals(0.0, Prop.def("Rpg_Prop_Bite").lean(), 0.03, "a bite's jaws are even about its middle");
    }

    /**
     * What a friend gives stands round a body (Dec 24; design/render/wards6.py): on the floor under its middle, turned to the eye, sized by
     * its height beside the hero it was drawn for. It is over in two seconds and lights nothing, and its face is never hidden for long.
     */
    @Test
    void whatIsGivenStandsRoundABodyAndEnds() throws IOException {
        double hero = read(DATA.resolve("clips.json")).getAsJsonObject("player").getAsJsonArray("box").get(3).getAsDouble();
        dev.fragment.rpg.stage.Stage.Size man = new dev.fragment.rpg.stage.Stage.Size(0.2, 0.2, 0.4, hero), chief = new dev.fragment.rpg.stage.Stage.Size(0.9, 0.5, 0.9, 2 * hero);
        int n = 0;
        for (Prop.Def d : Prop.all().values()) {
            if (d.round() <= 0) continue;
            n++;
            assertEquals(hero, d.round(), 0.02, d.id() + " was drawn for a hero");
            assertTrue(d.ground() && d.ms() >= 700 && d.ms() <= 2300, d.id() + " takes " + d.ms() + " ms");
            assertTrue(d.wide() <= 5 && d.tall() <= 4.2, d.id() + " is " + d.wide() + " wide at its widest, what comes to it or leaves it counted, and " + d.tall() + " tall");
            dev.fragment.rpg.stage.Stage.HitPlace p = d.place(man, false, false, new double[]{-4, 1}, new double[]{-1, 13, 7}, HIT);
            assertEquals(1, p.scale(), 0.02, d.id());
            assertTrue(p.f() == -4 && p.r() == 1 && p.up() == 0, d.id() + " stands at his feet: " + p);
            assertEquals(Math.atan2(3, 12), Math.atan2(p.toF(), p.toR()), 1e-9, d.id() + " looks at the eye");
            dev.fragment.rpg.stage.Stage.HitPlace big = d.place(chief, true, true, new double[]{4, 0}, new double[]{-1, 13, 7}, HIT);
            assertTrue(big.scale() == 1.5 && Math.abs(big.f() - 3.8) < 1e-9, d.id() + " round a big one, under its middle: " + big);
            JsonObject asset = read(MODELS.resolve(d.id() + ".json")), model = read(COMMON.resolve(asset.get("Model").getAsString()));
            int nodes = 0;
            for (JsonElement x : model.getAsJsonArray("nodes")) nodes += count(x.getAsJsonObject());
            assertTrue(nodes <= 60, d.id() + " has " + nodes + " nodes: a whole band gets one at once");
            assertEquals(0, asset.getAsJsonObject("AnimationSets").getAsJsonObject(d.clip()).getAsJsonArray("Animations").get(0).getAsJsonObject().get("BlendingDuration").getAsDouble(), d.id());
        }
        assertTrue(n >= 1, "nothing is given");
    }

    /**
     * A blow that comes from one side has a second model for the other side's blows (Dec 21): the same shapes on the same
     * texture, everything the other way round, and as long; and look.json never names it. The blocks a hit throws
     * fall under the model's floor and are gone before they could lie in the air.
     */
    @Test
    void aTwinIsItsPropTheOtherWayRound() throws IOException {
        int twins = 0;
        for (Prop.Def d : Prop.all().values()) {
            if (d.twin() == null) continue;
            twins++;
            Prop.Def t = Prop.def(d.twin());
            assertNotNull(t, d.id() + " names a twin that is not there: " + d.twin());
            assertNull(t.twin(), "a twin has none");
            assertTrue(t.fits() == d.fits() && t.front() == d.front() && t.chest() == d.chest() && t.ms() == d.ms() && t.breakMs() == d.breakMs() && t.lean() == -d.lean(), t.id());
            assertEquals(t, d.from(true), "an enemy's blow comes from the picture's right");
            assertEquals(d, d.from(false));
            JsonObject one = read(MODELS.resolve(d.id() + ".json")), other = read(MODELS.resolve(t.id() + ".json"));
            assertEquals(one.get("Texture").getAsString(), other.get("Texture").getAsString(), t.id() + " shows its prop's texture");
            JsonObject a = read(COMMON.resolve(one.get("Model").getAsString())), b = read(COMMON.resolve(other.get("Model").getAsString()));
            assertEquals(names(a), names(b), t.id() + " has its prop's shapes");
            mirrored(a.getAsJsonArray("nodes").get(0).getAsJsonObject(), b.getAsJsonArray("nodes").get(0).getAsJsonObject(), t.id());
        }
        assertEquals(7, twins, "a blade and the cut it leaves in the ground, claws, a blunt blow, an arrow, a critical and a miss come from one side");
        assertEquals("Rpg_Prop_Ice_Impact", Prop.def("Rpg_Prop_Ice_Impact").from(true).id(), "ice looks the same from both");
    }

    private static void mirrored(JsonObject a, JsonObject b, String id) {
        double[] p = vec(a.getAsJsonObject("position")), q = vec(b.getAsJsonObject("position"));
        assertTrue(Math.abs(p[0] + q[0]) < 1e-6 && Math.abs(p[1] - q[1]) < 1e-6 && Math.abs(p[2] - q[2]) < 1e-6, id + ": " + a.get("name") + " is not across the middle");
        JsonObject front = a.getAsJsonObject("shape").getAsJsonObject("textureLayout"), back = b.getAsJsonObject("shape").getAsJsonObject("textureLayout");
        for (String face : front.keySet()) {
            String other = face.equals("left") ? "right" : face.equals("right") ? "left" : face;
            assertTrue(back.getAsJsonObject(other).getAsJsonObject("mirror").get("x").getAsBoolean(), id + ": the " + other + " face of " + b.get("name") + " is not read the other way");
        }
        if (a.has("children")) {
            for (int i = 0; i < a.getAsJsonArray("children").size(); i++) {
                mirrored(a.getAsJsonArray("children").get(i).getAsJsonObject(), b.getAsJsonArray("children").get(i).getAsJsonObject(), id);
            }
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
     * The hits a check plays beside what a fight played for them before (Checks.DRAWN): the four of 2026-12-06 and the eight
     * of 2026-12-21. The table must name props that are there, fitted as a hit is and with no lamp, and the fight's data
     * must name each of them.
     */
    @Test
    void theHitsOfTheChecksAreFightProps() throws IOException {
        JsonObject look = read(DATA.resolve("look.json"));
        String named = look.getAsJsonObject("effects").toString() + look.getAsJsonObject("lands");
        assertEquals(List.of("fire", "blade", "arrow", "arcane", "blunt", "earth", "storm", "light", "crit", "kill", "swish", "guard"),
                java.util.Arrays.stream(Checks.DRAWN).map(t -> t[0]).toList());
        for (String[] t : Checks.DRAWN) {
            String id = t[1];
            Prop.Def d = Prop.def(id);
            assertTrue(d != null && !d.trial(), id + " is a prop of a fight in props.json");
            assertTrue(d.round() > 0 || d.fits() > 0 && d.front() > 0, id + " is fitted as a hit is: by the wolf's height, hung in front of its target; or it stands round its body");
            assertTrue(d.lamp().isEmpty(), id + " has no lamp (Angel, Dec 5)");
            assertTrue(d.ms() >= (t[0].equals("swish") ? 350 : 700) && d.ms() <= 1300, id + " is over in about a second: " + d.ms());
            assertTrue(Math.abs(d.lean()) <= 0.15, id + " is even about its middle, or nearly: " + d.lean());
            assertTrue(named.contains("\"" + id + "\""), "the fight's data names " + id);
            assertFalse(t[4] != null && t[4].startsWith("Rpg_"), "what " + id + " took the place of was the game's: " + t[4]);
        }
        // where each lands (look.json; a blade only where the game's files put one in the unit's hand)
        JsonObject land = look.getAsJsonObject("effects").getAsJsonObject("land"), lands = look.getAsJsonObject("lands");
        assertEquals("Rpg_Prop_Fire_Burst", land.get("fire").getAsString());
        assertEquals("Rpg_Prop_Arcane_Hit", land.get("arcane").getAsString(), "since Dec 21 a mend and a ward land as aid (LandingTest), not as an arcane blow");
        assertEquals("Rpg_Prop_Blunt_Blow", land.get("plain").getAsString());
        assertEquals("Rpg_Prop_Earth_Hit", land.get("earth").getAsString());
        assertEquals("Rpg_Prop_Storm_Hit", land.get("wind").getAsString());
        assertEquals("Rpg_Prop_Light_Hit", land.get("light").getAsString());
        for (String unit : List.of("Mage", "Skald", "Owl")) assertEquals("Rpg_Prop_Arcane_Hit", lands.getAsJsonObject(unit).get("Strike").getAsString());
        assertEquals("Rpg_Prop_Light_Touch", lands.getAsJsonObject("Healer").get("Strike").getAsString(), "the Healer strikes with light (Dec 24)");
        assertEquals("Rpg_Prop_Arrow_Hit", lands.getAsJsonObject("Skeleton Archer").get("Shot").getAsString());
        // a blade only where one is in the hand: the Trorks' battleaxes, and since Dec 24 the Warrior's and the Tank's own (heroes.json, right)
        java.util.Set<String> blades = java.util.Set.of("Rpg_Prop_Blade_Slash", "Rpg_Prop_Axe_Chop", "Rpg_Prop_Great_Slash", "Rpg_Prop_Great_Blade", "Rpg_Prop_Fiend_Slash", "Rpg_Prop_Green_Blade");
        java.util.Set<String> hold = java.util.Set.of("Trork Warrior", "Trork Chieftain", "Warrior", "Tank", "Void Fiend");
        for (Map.Entry<String, JsonElement> unit : lands.entrySet()) {
            if (!unit.getValue().isJsonObject()) continue;
            for (Map.Entry<String, JsonElement> e : unit.getValue().getAsJsonObject().entrySet()) {
                assertTrue(!blades.contains(e.getValue().getAsString()) || hold.contains(unit.getKey()), unit.getKey() + " holds no blade: " + e);
            }
        }
    }

    /**
     * Dec 24: whatever an enemy of the three lands strikes with has a landing of its own by name (look.json lands), but for the Witch's Hex,
     * which is ice; every one is in the pack; and what a heavy blow does to the ground (under) is a prop that lies there.
     */
    @Test
    void everyBlowOfAnEnemyHasItsLanding() throws IOException {
        JsonObject look = read(DATA.resolve("look.json")), lands = look.getAsJsonObject("lands"), under = look.getAsJsonObject("under"), foes = read(DATA.resolve("foes.json"));
        Map<String, JsonObject> moves = new java.util.HashMap<>(), old = new java.util.HashMap<>();
        for (JsonElement e : foes.getAsJsonArray("moves")) moves.put(e.getAsJsonObject().get("id").getAsString(), e.getAsJsonObject());
        for (JsonElement e : JsonParser.parseString(Files.readString(DATA.resolve("creatures.json"))).getAsJsonArray()) old.put(e.getAsJsonObject().get("name").getAsString(), e.getAsJsonObject());
        List<String> none = new ArrayList<>();
        int blows = 0;
        for (JsonElement e : foes.getAsJsonArray("creatures")) {
            JsonObject c = e.getAsJsonObject();
            String who = c.get("name").getAsString();
            List<String> its = new ArrayList<>();
            if (c.has("moves")) for (JsonElement m : c.getAsJsonArray("moves")) its.add(m.getAsString());
            else for (JsonElement m : old.get(who).getAsJsonArray("ai")) its.add(m.getAsJsonObject().get("move").getAsString());
            for (String m : its) {
                if (moves.containsKey(m) && moves.get(m).has("kind") || List.of("Howl", "Dark Mend", "Hex").contains(m)) continue;         // no blow; and ice
                blows++;
                JsonObject mine = lands.getAsJsonObject(who);
                if (mine == null || !mine.has(m)) none.add(who + ": " + m);
                else if (Prop.def(mine.get(m).getAsString()) == null) none.add(who + ": " + m + " is " + mine.get(m));
            }
        }
        assertEquals(List.of(), none, "blows with no landing of their own");
        assertTrue(blows >= 55, blows + " blows");
        for (Map.Entry<String, JsonElement> e : under.entrySet()) {
            if (e.getKey().equals("about")) continue;
            Prop.Def d = Prop.def(e.getValue().getAsString());
            assertTrue(Prop.def(e.getKey()) != null && !Prop.def(e.getKey()).ground(), e.getKey());
            assertTrue(d != null && d.ground() && d.ms() >= 900 && d.ms() <= 1600, "what lies under " + e.getKey() + " is on the ground, and gone in a second and a half: " + e.getValue());
        }
    }

    @Test
    void aTrialIsInNoFight() throws IOException {
        try (Stream<Path> files = Files.list(DATA)) {
            for (Path p : files.filter(f -> f.toString().endsWith(".json") && !f.getFileName().toString().equals("props.json")).toList()) {
                assertFalse(Files.readString(p).contains("Rpg_Trial_"), p.getFileName() + " names a trial");
            }
        }
    }

    /**
     * The client names every texture of a model or a particle that is not a multiple of 32 px either way, and 32 at the least (its log of
     * Dec 23). The sheets of the trials are left as they are: no fight shows them.
     */
    @Test
    void everyTextureHasASizeTheClientTakes() throws IOException {
        List<String> odd = new ArrayList<>();
        int n = 0;
        try (Stream<Path> all = Files.walk(COMMON)) {
            for (Path p : all.filter(f -> f.toString().endsWith(".png") && !f.startsWith(COMMON.resolve("UI")) && !f.getFileName().toString().startsWith("Trial_")).toList()) {
                BufferedImage im = ImageIO.read(p.toFile());
                if (im.getWidth() < 32 || im.getHeight() < 32 || im.getWidth() % 32 != 0 || im.getHeight() % 32 != 0) odd.add(COMMON.relativize(p) + " " + im.getWidth() + "x" + im.getHeight());
                n++;
            }
        }
        assertTrue(n > 60, n + " textures");
        assertEquals(List.of(), odd);
    }
}
