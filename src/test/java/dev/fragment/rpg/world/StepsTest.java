package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** The band grows before his eyes (heroes.json steps): what everyone holds and wears in each land is in the pack, is another thing at each step, and can do nothing. */
class StepsTest {
    private static final Look LOOK = Look.load();
    private static final Heroes BAND = LOOK.heroes;
    private static final Path MODELS = Path.of("assets/Server/Models/FragmentRPG/Heroes"), ROLES = Path.of("assets/Server/NPC/Roles/FragmentRPG/Heroes"),
            ITEMS = Path.of("assets/Server/Item/Items/FragmentRPG/Hands"), COMMON = Path.of("assets/Common");
    /** The boxes of the player's body a worn thing may hang from (tech notes, "The player's body"). */
    private static final Set<String> BODY = Set.of("Pelvis", "Belly", "Chest", "Head", "R-Arm", "L-Arm", "R-Forearm", "L-Forearm", "R-Hand", "L-Hand", "R-Thigh", "L-Thigh", "R-Calf", "L-Calf");

    private static JsonObject json(Path p) throws IOException {
        return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
    }

    private static JsonObject item(String id) throws IOException {
        return json(ITEMS.resolve(id + ".json"));
    }

    @Test
    void theStepIsTheLands() {
        assertEquals(3, BAND.steps);
        assertEquals(List.of(1, 1, 2, 3, 3), List.of(BAND.step(0), BAND.step(1), BAND.step(2), BAND.step(3), BAND.step(9)));
        for (Heroes.Person p : BAND.all()) {
            assertSame(p, BAND.in(p, 0));
            for (int n = 1; n <= 3; n++) {
                Heroes.Person q = BAND.in(p, n);
                assertEquals("Rpg_Hero_" + p.name() + "_" + n, q.look().role());
                assertEquals(p.look().clips(), q.look().clips(), "they move as they did");
                assertEquals(p.look().box(), q.look().box());
                assertSame(q, BAND.pick(p.cls(), seedOf(p), n), "the same seed, the same person, in this land's things");
            }
        }
        assertSame(BAND.named("Tally"), BAND.in(BAND.named("Tally"), 3), "the keeper of the road stays as he is");
        assertNull(BAND.pick("Skald", 1, 2));
        assertNull(BAND.in(null, 2));
    }

    private static long seedOf(Heroes.Person p) {
        for (long s = 0; ; s++) if (BAND.pick(p.cls(), s) == p) return s;
    }

    /** heroes.json steps.on 0: everyone holds and wears what they did before, everywhere. */
    @Test
    void itCanBeSwitchedOff() throws IOException {
        JsonObject o = json(Path.of("src/main/resources/rpg/heroes.json"));
        o.getAsJsonObject("steps").addProperty("on", 0);
        Heroes h = new Heroes(o);
        assertEquals(0, h.steps);
        assertEquals(0, h.step(3));
        assertEquals("Rpg_Hero_Nell", h.pick("Tank", seedOf(BAND.named("Nell")), h.step(3)).look().role());
        assertEquals(List.of("Rpg_Hand_Sword", "Rpg_Hand_Shield"), Hands.of(h, "Tank", h.step(3)));
        assertNull(h.road("Tank", h.step(3)));
        assertNull(h.calls("Tank", h.step(3)));
        o.getAsJsonObject("steps").addProperty("on", 1);
        o.getAsJsonObject("hands").addProperty("on", 0);
        assertNull(Hands.of(new Heroes(o), "Tank", 2), "bare hands stay bare");
    }

    /** Everyone in each step: their own look, a thing of the class's more each time, one cape at most, and the step's things in their hands. */
    @Test
    void everyoneWearsAThingMoreInEachLand() throws IOException {
        for (Heroes.Person p : BAND.all()) {
            JsonArray before = json(MODELS.resolve("Rpg_Hero_" + p.name() + ".json")).getAsJsonArray("DefaultAttachments");
            Set<String> theirs = new HashSet<>();
            for (JsonElement e : before) if (!own(e) && !cape(e)) theirs.add(e.toString());
            Set<String> last = Set.of();
            Set<String> weapons = new HashSet<>();
            for (int n = 1; n <= BAND.steps; n++) {
                String id = BAND.in(p, n).look().role();
                JsonObject model = json(MODELS.resolve(id + ".json")), role = json(ROLES.resolve(id + ".json"));
                assertEquals("Rpg_Hero", model.get("Parent").getAsString());
                assertEquals(id, role.get("Appearance").getAsString());
                assertEquals("fragmentrpg.hero." + p.name().toLowerCase() + ".name", role.get("NameTranslationKey").getAsString());
                Set<String> now = new HashSet<>(), all = new HashSet<>();
                int capes = 0;
                for (JsonElement e : model.getAsJsonArray("DefaultAttachments")) {
                    all.add(e.toString());
                    if (cape(e)) capes++;
                    if (own(e)) {
                        now.add(e.getAsJsonObject().get("Texture").getAsString().replaceAll("_[0-9]\\.png", ".png"));
                        for (String f : new String[]{"Model", "Texture"}) {
                            String path = e.getAsJsonObject().get(f).getAsString();
                            if (path.contains("FragmentRPG")) assertTrue(Files.exists(COMMON.resolve(path)), id + " wears " + path);
                        }
                    }
                }
                assertTrue(all.containsAll(theirs), id + " is dressed as they were");
                assertTrue(capes <= 1, id + " wears " + capes + " capes");
                assertTrue(now.stream().filter(s -> s.contains("/Belt_") || s.contains("/Shoulder_") || s.contains("/Cape_")).count() == n, id + " wears " + now);
                for (String s : last) if (!s.matches(".*/(Watch|Short)Cape\\.png")) assertTrue(now.contains(s), id + " has lost " + s);
                last = now;
                List<String> hold = new ArrayList<>();
                hold.add(role.getAsJsonArray("HotbarItems").get(0).getAsString());
                if (role.has("OffHandItems")) hold.add(role.getAsJsonArray("OffHandItems").get(0).getAsString());
                assertEquals(p.cls().equals("Tank") ? 2 : 1, hold.size(), id);
                for (String i : hold) {
                    assertTrue(Files.exists(ITEMS.resolve(i + ".json")), id + " holds " + i);
                    assertTrue(i.endsWith("_" + n), id + " holds " + i);
                    assertTrue(weapons.add(item(i).get("Model").getAsString()), id + " holds what they held in the land before");
                }
                assertEquals(BAND.in(p, n).idle(), item(hold.getFirst()).get("PlayerAnimationsId").getAsString() + ":Idle", "an NPC stands in the idle of what it holds");
            }
        }
    }

    private static boolean own(JsonElement e) {
        return e.getAsJsonObject().get("Texture").getAsString().contains("FragmentRPG");
    }

    private static boolean cape(JsonElement e) {
        return e.getAsJsonObject().get("Model").getAsString().contains("/Back/Cape_");
    }

    /** What the player's own hero carries: in a fight what can do nothing, on the road a child of the game's own weapon, without fires before his eyes. */
    @Test
    void thePlayerHasTheSameInHisHands() throws IOException {
        for (String cls : BAND.classes()) {
            Set<String> models = new HashSet<>();
            for (int n = 1; n <= BAND.steps; n++) {
                List<String> hands = Hands.of(BAND, cls, n);
                assertEquals(json(ROLES.resolve(BAND.in(BAND.of(cls).get(cls.equals("Tank") ? 1 : 0), n).look().role() + ".json")).getAsJsonArray("HotbarItems").get(0).getAsString(), hands.getFirst(), "what the band's people hold");
                JsonObject held = item(hands.getFirst()), road = item(BAND.road(cls, n));
                for (String no : new String[]{"Parent", "Interactions", "Weapon", "Recipe"}) assertFalse(held.has(no), hands + " has " + no);
                assertTrue(road.get("Parent").getAsString().matches("Weapon_(Staff_Mithril|Battleaxe_Adamantite|Sword_Steel|Shortbow_Combat)"), BAND.road(cls, n) + " strikes as " + road.get("Parent"));
                for (String no : new String[]{"Interactions", "Recipe", "PlayerAnimationsId", "Particles"}) assertFalse(road.has(no), BAND.road(cls, n) + " has its own " + no);
                assertTrue(models.add(road.get("Model").getAsString()), cls);
                assertEquals(held.get("TranslationProperties"), road.get("TranslationProperties"), "one name for both");
                Set<String> nodes = new HashSet<>();
                names(json(COMMON.resolve(road.get("Model").getAsString())).getAsJsonArray("nodes"), nodes);
                assertTrue(nodes.stream().noneMatch(s -> s.startsWith("Lick")), BAND.road(cls, n) + " burns before his eyes");
                if (n == BAND.steps) assertFalse(road.has("Animation"), "the largest of them keep still on the road");
            }
        }
        assertTrue(Files.readString(Path.of("src/main/java/dev/fragment/rpg/world/OnFoot.java")).contains("s.getItemId().startsWith(Hands.ROAD)"), "what the road put into his hand is not kept as his own");
    }

    /** Every one of them has a name in the language file, and the gate says them in one line. */
    @Test
    void eachHasAName() throws IOException {
        String lang = Files.readString(Path.of("assets/Server/Languages/en-US/fragmentrpg.lang"));
        Set<String> names = new HashSet<>();
        int items = 0;
        try (var in = Files.list(ITEMS)) {
            for (Path f : in.filter(q -> q.getFileName().toString().matches("Rpg_Hand_.*_[0-9]\\.json")).toList()) {
                String key = json(f).getAsJsonObject("TranslationProperties").get("Name").getAsString().substring("fragmentrpg.".length());
                String line = lang.lines().filter(l -> l.startsWith(key + " = ")).findFirst().orElse(null);
                assertNotNull(line, key + " has no name");
                assertTrue(names.add(line.substring(line.indexOf('=') + 2)), line + ": twice");
                items++;
            }
        }
        assertEquals(30, items);
        assertEquals("Ember Staff", BAND.calls("Mage", 2));
        assertEquals("Rime Staff", BAND.calls("Yarrow", 2));
        assertEquals("Watch Sword", BAND.calls("Nell", 2), "the right hand's");
        assertNull(BAND.calls("Bear", 2));
        String all = Arms.words(BAND, List.of(new Arms.Bearer(0, "Mage"), new Arms.Bearer(1, "Barnaby"), new Arms.Bearer(2, "Linnet"), new Arms.Bearer(3, "Bear")), 3);
        assertEquals("Burning Crescent, Coalheart Axe, Staff of Two Wings", all);
        assertNull(Arms.words(BAND, List.of(new Arms.Bearer(3, "Bear")), 2), "nothing to show");
        for (String of : new String[]{Arms.LIGHT}) assertTrue(Files.exists(Path.of("assets/Server/Particles/FragmentRPG/Places", of + ".particlesystem")), of);
    }

    /** Every model of gear6.py: few nodes, a small picture with whole texels, every box painted, hung from the hand or a box of the body; and a clip that closes on nodes it has. */
    @Test
    void everyModelIsWhatTheClientTakes() throws IOException {
        List<Path> all = new ArrayList<>();
        try (var in = Files.list(COMMON.resolve("Items/FragmentRPG/Heroes"))) {
            in.filter(f -> f.toString().endsWith(".blockymodel") && !f.toString().contains("DaisyShield")).forEach(all::add);
        }
        try (var in = Files.list(COMMON.resolve("NPC/FragmentRPG/Heroes"))) {
            in.filter(f -> f.getFileName().toString().matches("(Belt|Shoulder|Quiver)_.*\\.blockymodel")).forEach(all::add);
        }
        assertEquals(30 + 4 + 13, all.size());
        int clips = 0;
        for (Path f : all) {
            String name = f.getFileName().toString().replace(".blockymodel", "");
            boolean worn = f.toString().contains("NPC");
            BufferedImage pic = javax.imageio.ImageIO.read(f.resolveSibling(name + ".png").toFile());
            assertTrue(pic.getWidth() % 32 == 0 && pic.getHeight() % 32 == 0 && pic.getWidth() <= 256 && pic.getHeight() <= 256, name + "'s picture is " + pic.getWidth() + " by " + pic.getHeight());
            for (int y = 0; y < pic.getHeight(); y++) for (int x = 0; x < pic.getWidth(); x++) assertTrue(pic.getRGB(x, y) >>> 24 == 0 || pic.getRGB(x, y) >>> 24 == 255, name + " has half a texel");
            Map<String, JsonObject> nodes = new HashMap<>();
            for (JsonElement e : json(f).getAsJsonArray("nodes")) {
                JsonObject root = e.getAsJsonObject();
                String on = root.get("name").getAsString();
                assertTrue(worn ? BODY.contains(on) : on.equals(name.startsWith("Shield") || name.startsWith("Bow") ? "L-Attachment" : "R-Attachment"), name + " hangs from " + on);
                assertTrue(root.getAsJsonObject("shape").getAsJsonObject("settings").get("isPiece").getAsBoolean(), name + ": " + on + " is no piece");
                walk(root, nodes, name, pic);
            }
            assertTrue(nodes.size() <= 60, name + " has " + nodes.size() + " nodes");
            Path c = f.resolveSibling(name + ".blockyanim");
            if (Files.exists(c)) {
                assertFalse(worn, name);
                closes(json(c), nodes.keySet(), name);
                clips++;
            }
            Path i = ITEMS.resolve("Rpg_Hand_" + name + ".json");
            if (!worn && Files.exists(i)) assertEquals(Files.exists(c), json(i).has("Animation"), name + "'s item plays its clip");
        }
        assertTrue(clips >= 9, clips + " of them live");
        for (String n : new String[]{"Staff_Mage", "Staff_Ice", "Staff_Healer", "Staff_Lantern", "Battleaxe", "Longsword", "Sword", "Shield", "Shield_Daisy"}) {
            assertTrue(Files.exists(COMMON.resolve("Items/FragmentRPG/Heroes/" + n + "_3.blockyanim")), "the last " + n + " is alive");
        }
        // the joints the game's own bow clips move, in the places of the forge's bow, which his client has read
        for (int n = 1; n <= 3; n++) {
            Set<String> has = new HashSet<>();
            names(json(COMMON.resolve("Items/FragmentRPG/Heroes/Bow_" + n + ".blockymodel")).getAsJsonArray("nodes"), has);
            assertTrue(has.containsAll(List.of("Origin_Projectile", "Origin_Item", "Handle", "Bow-Top", "Bow-Bot", "Rope-Top", "Rope-Bot", "ARROW-PLACEHOLDER")), "bow " + n + " has " + has);
        }
    }

    private static void names(JsonArray nodes, Set<String> to) {
        for (JsonElement e : nodes) {
            to.add(e.getAsJsonObject().get("name").getAsString());
            if (e.getAsJsonObject().has("children")) names(e.getAsJsonObject().getAsJsonArray("children"), to);
        }
    }

    /** A node and what hangs from it: a name of its own, and each painted side inside the picture. */
    private static void walk(JsonObject node, Map<String, JsonObject> to, String name, BufferedImage pic) {
        assertNull(to.put(node.get("name").getAsString(), node), name + " has two nodes named " + node.get("name"));
        JsonObject shape = node.getAsJsonObject("shape");
        String type = shape.get("type").getAsString();
        if (!type.equals("none")) {
            assertNotEquals(0, shape.getAsJsonObject("textureLayout").size(), name + ": " + node.get("name") + " has no paint");
            for (Map.Entry<String, JsonElement> side : shape.getAsJsonObject("textureLayout").entrySet()) {
                JsonObject at = side.getValue().getAsJsonObject().getAsJsonObject("offset");
                int x = at.get("x").getAsInt(), y = at.get("y").getAsInt();
                assertTrue(x >= 0 && y >= 0 && x < pic.getWidth() && y < pic.getHeight(), name + ": " + node.get("name") + "'s " + side.getKey() + " lies off its picture");
            }
        }
        if (node.has("children")) for (JsonElement c : node.getAsJsonArray("children")) walk(c.getAsJsonObject(), to, name, pic);
    }

    private static void closes(JsonObject clip, Set<String> nodes, String name) {
        int length = clip.get("duration").getAsInt();
        assertTrue(length >= 120 && length <= 300, name + "'s clip is " + length + " frames");
        assertFalse(clip.getAsJsonObject("nodeAnimations").isEmpty(), name + "'s clip moves nothing");
        for (Map.Entry<String, JsonElement> n : clip.getAsJsonObject("nodeAnimations").entrySet()) {
            assertTrue(nodes.contains(n.getKey()), name + "'s clip moves " + n.getKey() + ", which it has not");
            for (Map.Entry<String, JsonElement> ch : n.getValue().getAsJsonObject().entrySet()) {
                JsonArray keys = ch.getValue().getAsJsonArray();
                if (keys.isEmpty()) continue;
                JsonObject a = keys.get(0).getAsJsonObject(), z = keys.get(keys.size() - 1).getAsJsonObject();
                assertEquals(0, a.get("time").getAsInt(), name + ", " + n.getKey());
                assertTrue(z.get("time").getAsInt() <= length, name + ", " + n.getKey());
                if (ch.getKey().equals("shapeUvOffset")) continue;                  // (drawings: which comes after the last is the first)
                assertEquals(length, z.get("time").getAsInt(), name + ", " + n.getKey() + "'s " + ch.getKey() + " ends early");
                for (Map.Entry<String, JsonElement> d : a.getAsJsonObject("delta").entrySet()) {
                    double p = d.getValue().getAsDouble(), q = z.getAsJsonObject("delta").get(d.getKey()).getAsDouble();
                    boolean turned = ch.getKey().equals("orientation") && Math.abs(p + q) < 0.002;       // a whole turn ends in the same turn with its sign the other way
                    assertTrue(Math.abs(p - q) < 0.002 || turned, name + ", " + n.getKey() + "'s " + ch.getKey() + " jumps as it begins again");
                }
            }
        }
    }
}
