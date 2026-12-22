package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Guide;
import org.junit.jupiter.api.Test;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The walk's screen, held as the fight's is (UiMarkupTest): its markup is of constructs the client has been seen to take and nothing
 * else, every texture is there at both sizes and as large as way.json says, every command the class can send names an element of the
 * markup and one of the seven properties, only what changed is sent, and the words fit their plates.
 */
class WayHudTest {
    private static final Path DIR = Path.of("assets", "Common", "UI", "Custom", "Hud", "FragmentRPG", "Way");
    private static final Set<String> PROPERTIES = Set.of("Anchor", "Visible", "Text", "Background");
    /** The constructs of our files the client has been seen to take: elements, their keys, the keys of a style and of a 9-slice (tech notes, check 11; Ribbon.ui, Rail.ui). */
    private static final Set<String> SEEN = Set.of("Group", "Label", "Anchor", "LayoutMode", "Full", "Background", "Visible", "Style", "Text", "Left", "Top", "Right", "Bottom", "Width", "Height",
            "TexturePath", "Border", "FontSize", "TextColor", "OutlineColor", "RenderBold", "HorizontalAlignment", "VerticalAlignment", "Center", "true", "false");

    private static String markup() throws IOException {
        StringBuilder all = new StringBuilder();
        for (String f : WayHud.FILES) all.append(Files.readString(DIR.resolve(f), StandardCharsets.UTF_8).replaceAll("//[^\n]*", ""));
        return all.toString();
    }

    /** Every panel the client has been seen to take has one element at its root; a file with two is a thing nobody has tried. */
    @Test
    void aFileHasOneRoot() throws IOException {
        for (String f : WayHud.FILES) {
            int depth = 0, roots = 0;
            for (char c : Files.readString(DIR.resolve(f), StandardCharsets.UTF_8).replaceAll("//[^\n]*", "").toCharArray()) {
                if (c == '{' && depth++ == 0) roots++;
                if (c == '}') depth--;
            }
            assertEquals(1, roots, f);
        }
        try (java.util.stream.Stream<Path> s = Files.list(DIR)) {
            assertEquals(Set.of(WayHud.FILES), s.map(p -> p.getFileName().toString()).filter(n -> n.endsWith(".ui")).collect(java.util.stream.Collectors.toSet()));
        }
    }

    @Test
    void theMarkupIsOnlyWhatTheClientHasBeenSeenToTake() throws IOException {
        String s = markup(), bare = s.replaceAll("\"[^\"]*\"", "\"\"");
        assertTrue(s.chars().allMatch(c -> c < 128), "a letter that is not ASCII");
        assertEquals(bare.chars().filter(c -> c == '{').count(), bare.chars().filter(c -> c == '}').count());
        assertEquals(bare.chars().filter(c -> c == '(').count(), bare.chars().filter(c -> c == ')').count());
        Matcher w = Pattern.compile("(#?)([A-Za-z][A-Za-z0-9_]*)").matcher(bare.replaceAll("#[0-9a-f]{6}\\b", ""));
        Set<String> ids = new TreeSet<>();
        while (w.find()) {
            if (w.group(1).isEmpty()) assertTrue(SEEN.contains(w.group(2)), "a word no file of ours has shown the client: " + w.group(2));
            else {
                assertFalse(w.group(2).contains("_"), "an id with an underscore: " + w.group(2));
                assertTrue(ids.add(w.group(2)), "twice: " + w.group(2));
                assertTrue(w.group(2).startsWith("RpgWay"), "an id that could be another file's: " + w.group(2));
            }
        }
        Matcher t = Pattern.compile("\"([A-Za-z0-9]+)\\.png\"(?:, Border: (\\d+))?").matcher(s);
        int seen = 0;
        while (t.find()) {
            JsonObject p = piece(t.group(1));
            if (t.group(2) != null) assertEquals(p.get("border").getAsInt(), Integer.parseInt(t.group(2)), "the border of " + t.group(1));
            seen++;
        }
        assertTrue(seen >= 9, seen + " textures");
        assertEquals("Hud/FragmentRPG/Way/", WayHud.DIR);
    }

    private static JsonObject piece(String name) {
        JsonObject all = WayHud.DATA.getAsJsonObject("pieces");
        assertTrue(all.has(name), "way.json has no piece " + name);
        return all.getAsJsonObject(name);
    }

    @Test
    void everyTextureIsThereAtBothSizes() throws IOException {
        for (String name : WayHud.DATA.getAsJsonObject("pieces").keySet()) {
            BufferedImage one = ImageIO.read(DIR.resolve(name + ".png").toFile()), two = ImageIO.read(DIR.resolve(name + "@2x.png").toFile());
            assertEquals(piece(name).get("w").getAsInt(), one.getWidth(), name);
            assertEquals(piece(name).get("h").getAsInt(), one.getHeight(), name);
            assertEquals(2 * one.getWidth(), two.getWidth(), name);
            assertEquals(2 * one.getHeight(), two.getHeight(), name);
            if (piece(name).has("border")) assertTrue(2 * piece(name).get("border").getAsInt() < Math.min(one.getWidth(), one.getHeight()), name + " has no middle left to draw out");
        }
        for (String p : List.of("fire", "blades", "skull", "quiet", "sign", "place", "voice", "cart", "candle", "road")) {
            assertEquals(p, WayHud.picture(p).toLowerCase(java.util.Locale.ROOT), "a picture of foot.Next that is not painted");
        }
    }

    private static Map<String, String> read(WayHud h) throws IOException {
        Map<String, String> out = new HashMap<>();
        UICommandBuilder b = h.taken();
        if (b == null) return out;
        String m = markup();
        for (CustomUICommand c : b.getCommands()) {
            int dot = c.selector.indexOf('.');
            String id = c.selector.substring(1, dot), property = c.selector.substring(dot + 1);
            assertTrue(Pattern.compile("#" + id + "\\s*\\{").matcher(m).find(), "no element #" + id);
            assertTrue(PROPERTIES.contains(property), "a property never tried from the code: " + c.selector);
            String v = JsonParser.parseString(c.data).getAsJsonObject().get("0").toString();
            if (property.equals("Background")) assertTrue(Files.exists(DIR.resolve(v.replace("\"", "").replace(WayHud.DIR, ""))), v);
            if (property.equals("Anchor")) {
                JsonObject a = JsonParser.parseString(c.data).getAsJsonObject().getAsJsonObject("0");
                assertTrue(a.get("Width").getAsInt() > 0 && a.get("Height").getAsInt() > 0, c.selector + " " + a);
            }
            out.put(c.selector, v);
        }
        return out;
    }

    @Test
    void onlyWhatChangedIsSentAndItNamesWhatIsThere() throws IOException {
        WayHud h = new WayHud(null, true);
        assertNull(h.taken(), "nothing to say, nothing sent");
        h.mark(new Guide.Mark(960, 0, 40, "The fire: 40 steps", "fire"));
        h.line("Night falls. Go to the fire.", 0);
        h.hand("The small chest", "Holds 10 gold. Roll under 15 and they hear you.", true);
        Map<String, String> first = read(h);
        assertEquals("true", first.get("#RpgWayMark.Visible"));
        assertEquals("\"The fire: 40 steps\"", first.get("#RpgWayText.Text"));
        assertEquals("\"" + WayHud.DIR + "Fire.png\"", first.get("#RpgWayPicture.Background"));
        assertEquals("true", first.get("#RpgWayNew.Visible"), "a new line lights its plate");
        assertNotNull(first.get("#RpgWayDoesA.Text"));
        for (int i = 0; i < 3; i++) {
            h.mark(new Guide.Mark(960, 0, 40, "The fire: 40 steps", "fire"));
            h.line("Night falls. Go to the fire.", 100);
            h.hand("The small chest", "Holds 10 gold. Roll under 15 and they hear you.", true);
            assertNull(h.taken(), "nothing changed, nothing sent");
        }
        h.mark(new Guide.Mark(1300.4, 0, 40, "The fire: 40 steps", "fire"));
        assertEquals(Set.of("#RpgWayMark.Anchor"), read(h).keySet(), "a turn sends the mark's place alone");
        h.mark(new Guide.Mark(1770, 1, 39, "The fire: 39 steps", "fire"));
        Map<String, String> side = read(h);
        assertEquals("true", side.get("#RpgWayRight.Visible"));
        assertEquals("false", side.get("#RpgWayLeft.Visible"));
        h.line("Night falls. Go to the fire.", 5000);
        assertEquals(Set.of("#RpgWayNew.Visible"), read(h).keySet(), "its plate goes out after a moment");
        h.mark(null);
        h.line(null, 0);
        h.hand(null, null, true);
        assertEquals(Set.of("#RpgWayMark.Visible", "#RpgWayLine.Visible", "#RpgWayHand.Visible"), read(h).keySet());
        h.hand("The pot", "Taken tonight", false);
        assertEquals("false", read(h).get("#RpgWayKey.Visible"), "what cannot be used shows no key");
    }

    @Test
    void theMarksRowIsWhereTheGuideThinksItIsAndTheWordsFit() {
        assertEquals(Guide.ROW, WayHud.DATA.getAsJsonObject("mark").get("row").getAsDouble(), "foot.Guide.ROW and tools/way_ui.py");
        int markW = WayHud.DATA.getAsJsonObject("mark").get("w").getAsInt();
        assertTrue(Guide.EDGE >= markW / 2.0, "at the screen's edge the mark's words are cut");
        for (String s : List.of("The Fallen Climber: 100 steps", "The Hermit's Lesson: 88 steps", "Trork Chieftain: 88 steps")) assertTrue(WayHud.plate("tag", s) <= markW, s + " is " + WayHud.plate("tag", s) + " wide");
        assertTrue(WayHud.plate("line", "Come on! The Hermit's Lesson is right ahead.") < 760);
        assertTrue(WayHud.width("iiii", 20) < WayHud.width("mmmm", 20));
    }

    @Test
    void aLongTextIsBrokenWhereItFits() {
        String s = "Holds something found on the road. Roll under 15 and they hear you. At the third noise they wake and strike first.";
        List<String> l = WayHud.wrap(s, 16, 580, 2);
        assertEquals(2, l.size());
        for (String x : l) assertTrue(WayHud.width(x, 16) <= 580, x);
        assertTrue(l.getFirst().length() > 55, "a line that is hardly begun: " + l.getFirst());
        assertEquals(List.of("Taken tonight"), WayHud.wrap("Taken tonight", 16, 580, 2));
    }
}
