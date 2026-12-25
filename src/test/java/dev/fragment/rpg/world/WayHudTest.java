package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Chart;
import dev.fragment.rpg.foot.Guide;
import dev.fragment.rpg.foot.Next;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;
import org.junit.jupiter.api.Test;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The walk's screen and its map, held as the fight's is (UiMarkupTest): their markup is of constructs the client has been seen to take and nothing
 * else, every texture is there at both sizes, every command the classes can send names an element of the markup and one of the seven properties,
 * only what changed is sent, the words fit their places, and the map tells no more than the player has been told.
 */
class WayHudTest {
    private static final Path UI = Path.of("assets", "Common", "UI", "Custom"), DIR = UI.resolve(Path.of("Hud", "FragmentRPG", "Way"));
    private static final Set<String> PROPERTIES = Set.of("Anchor", "Visible", "Text", "Background", "Style.TextColor");
    /** The constructs of our files the client has been seen to take: elements, their keys, the keys of a style and of a 9-slice (tech notes, check 11; Ribbon.ui, Rail.ui, End.ui). */
    private static final Set<String> SEEN = Set.of("Group", "Label", "Anchor", "LayoutMode", "Full", "Background", "Visible", "Style", "Text", "Left", "Top", "Right", "Bottom", "Width", "Height",
            "TexturePath", "Border", "FontSize", "TextColor", "OutlineColor", "RenderBold", "HorizontalAlignment", "VerticalAlignment", "Center", "End", "true", "false");
    private static final RulesData DATA = RulesData.defaults();

    private static List<String> files() {
        List<String> out = new ArrayList<>(List.of(WayHud.FILES));
        out.add(MapHud.FILE.substring(WayHud.DIR.length()));
        return out;
    }

    private static String markup() throws IOException {
        StringBuilder all = new StringBuilder();
        for (String f : files()) all.append(Files.readString(DIR.resolve(f), StandardCharsets.UTF_8).replaceAll("//[^\n]*", ""));
        return all.toString();
    }

    /** Every panel the client has been seen to take has one element at its root; a file with two is a thing nobody has tried. */
    @Test
    void aFileHasOneRoot() throws IOException {
        for (String f : files()) {
            int depth = 0, roots = 0;
            for (char c : Files.readString(DIR.resolve(f), StandardCharsets.UTF_8).replaceAll("//[^\n]*", "").toCharArray()) {
                if (c == '{' && depth++ == 0) roots++;
                if (c == '}') depth--;
            }
            assertEquals(1, roots, f);
        }
        try (java.util.stream.Stream<Path> s = Files.list(DIR)) {
            assertEquals(new TreeSet<>(files()), s.map(p -> p.getFileName().toString()).filter(n -> n.endsWith(".ui")).collect(java.util.stream.Collectors.toCollection(TreeSet::new)));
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
                assertTrue(w.group(2).startsWith("RpgWay") || w.group(2).startsWith("RpgMap"), "an id that could be another file's: " + w.group(2));
            }
        }
        Matcher t = Pattern.compile("\"([A-Za-z0-9]+)\\.png\"(?:, Border: (\\d+))?").matcher(s);
        int seen = 0;
        while (t.find()) {
            JsonObject p = piece(t.group(1));
            if (t.group(2) != null) assertEquals(p.get("border").getAsInt(), Integer.parseInt(t.group(2)), "the border of " + t.group(1));
            seen++;
        }
        assertTrue(seen >= 100, seen + " textures");
    }

    private static JsonObject piece(String name) {
        JsonObject all = WayHud.DATA.getAsJsonObject("pieces");
        assertTrue(all.has(name), "way.json has no piece " + name);
        return all.getAsJsonObject(name);
    }

    @Test
    void everyTextureIsThereAtBothSizesAndNoneIsTooLargeForTheClient() throws IOException {
        Set<String> named = new TreeSet<>();
        for (String name : WayHud.DATA.getAsJsonObject("pieces").keySet()) {
            BufferedImage one = ImageIO.read(DIR.resolve(name + ".png").toFile()), large = one;
            named.add(name + ".png");
            if (piece(name).has("border")) {                // a 9-slice counts its border in its files' own pixels: it has both
                large = ImageIO.read(DIR.resolve(name + "@2x.png").toFile());
                named.add(name + "@2x.png");
                assertEquals(one.getWidth(), large.getWidth() / 2, name);
                assertEquals(one.getHeight(), large.getHeight() / 2, name);
                assertEquals(piece(name).getAsJsonArray("file").get(0).getAsInt(), one.getWidth(), name);
                assertEquals(Zoom.out(piece(name).get("w").getAsInt(), Zoom.ALL), one.getWidth(), 0.01, name + " is not as large as it is drawn");
                assertTrue(2 * piece(name).get("border").getAsInt() < Math.min(one.getWidth(), one.getHeight()), name + " has no middle left to draw out");
            } else assertTrue(piece(name).has("once"), name + ": a whole picture is one file");
            double a = large.getWidth() / (double) piece(name).get("w").getAsInt();
            assertTrue(a > 0.98 && a < 1.5, name + ": " + a + " pixels a unit of ours; his screen draws 0.93 (more have no room: tools/atlas.py)");
            assertTrue(large.getWidth() <= 2048 && large.getHeight() <= 2048, name + " is " + large.getWidth() + " by " + large.getHeight());
        }
        long bytes = 0;
        try (java.util.stream.Stream<Path> s = Files.list(DIR)) {
            for (Path p : s.toList()) {
                String n = p.getFileName().toString();
                if (!n.endsWith(".png")) continue;
                assertTrue(named.contains(n), n + " is nobody's");
                bytes += Files.size(p);
            }
        }
        System.out.println("WayHudTest: the road's pictures weigh " + bytes / 1024 + " KB");
        assertTrue(bytes < 4_000_000, "the pack goes to his machine over a slow road: " + bytes);
        for (String p : Next.PICTURES) for (String size : List.of("Pin", "Stop", "Now")) assertEquals(size + Character.toUpperCase(p.charAt(0)) + p.substring(1), WayHud.piece(size, p), "a place of the road with no piece");
    }

    // ------------------------------------------------------------------------------------------------- what is sent

    private static final Map<String, Set<String>> IDS = new HashMap<>();

    private static Set<String> ids() throws IOException {
        if (IDS.isEmpty()) {
            Set<String> all = new TreeSet<>();
            Matcher m = Pattern.compile("#([A-Za-z0-9]+)\\s*\\{").matcher(markup());
            while (m.find()) all.add(m.group(1));
            IDS.put("", all);
        }
        return IDS.get("");
    }

    private static Map<String, String> read(UICommandBuilder b) throws IOException {
        Map<String, String> out = new HashMap<>();
        if (b == null) return out;
        for (CustomUICommand c : b.getCommands()) {
            int dot = c.selector.indexOf('.');
            String id = c.selector.substring(1, dot), property = c.selector.substring(dot + 1);
            assertTrue(ids().contains(id), "no element #" + id);
            assertTrue(PROPERTIES.contains(property), "a property never tried from the code: " + c.selector);
            JsonElement e = JsonParser.parseString(c.data).getAsJsonObject().get("0");
            String v = e.toString();
            if (property.equals("Background")) assertTrue(Files.exists(UI.resolve(e.getAsString())), v);
            if (property.equals("Text")) for (char ch : e.getAsString().toCharArray()) assertTrue(ch < 128, c.selector + " has the character " + (int) ch);
            if (property.equals("Anchor")) {
                JsonObject a = e.getAsJsonObject();
                assertTrue(a.get("Width").getAsInt() > 0 && a.get("Height").getAsInt() > 0, c.selector + " " + a);
            }
            out.put(c.selector, v);
        }
        return out;
    }

    private static final long T = 1_000_000;

    /** So many ticks from a moment on; everything sent in them, the last word on each. */
    private static Map<String, String> ticks(WayHud h, long from, long to) throws IOException {
        Map<String, String> all = new HashMap<>();
        for (long t = from; t <= to; t += 33) {
            h.tick(t);
            all.putAll(read(h.taken()));
        }
        return all;
    }

    private static Guide.Mark mark(double x, int side, double turn, String text) {
        return new Guide.Mark(x, side, turn, 40, text, "night");
    }

    @Test
    void onlyWhatChangedIsSentAndItNamesWhatIsThere() throws IOException {
        WayHud h = new WayHud(null, true);
        assertTrue(ticks(h, T, T + 200).isEmpty(), "nothing to say, nothing sent");
        h.mark(mark(960, 0, 0, "The fire: 40 steps"));
        h.line("Night falls. Go to the fire.", "night", T);
        h.hand("The small chest", "Holds 10 gold. Roll under 15 and they hear you.", true);
        Map<String, String> first = ticks(h, T, T + 400);
        assertEquals("true", first.get("#RpgWayMark.Visible"));
        assertEquals("\"The fire: 40 steps\"", first.get("#RpgWayText.Text"));
        assertEquals("\"" + WayHud.DIR + "PinNight.png\"", first.get("#RpgWayPicture.Background"));
        assertEquals("true", first.get("#RpgWayLine.Visible"));
        assertEquals("true", first.get("#RpgWayNow.Visible"), "its words stand once it is unrolled");
        for (int i = 0; i < 3; i++) {
            h.mark(mark(960, 0, 0, "The fire: 40 steps"));
            h.line("Night falls. Go to the fire.", "night", T + 500);
            h.hand("The small chest", "Holds 10 gold. Roll under 15 and they hear you.", true);
            assertTrue(ticks(h, T + 500 + 33 * i, T + 500 + 33 * i).isEmpty(), "nothing changed, nothing sent");
        }
        h.mark(mark(1300.4, 0, 3, "The fire: 40 steps"));
        assertEquals(Set.of("#RpgWayMark.Anchor"), ticks(h, T + 700, T + 700).keySet(), "a turn sends the mark's place alone");
        h.mark(mark(1730, 1, 92, "The fire: 40 steps"));
        assertEquals("\"" + WayHud.DIR + "Needle06.png\"", ticks(h, T + 733, T + 733).get("#RpgWayNeedle.Background"), "the needle points to his right");
        h.mark(mark(190, -1, -179, "The fire: 40 steps"));
        assertEquals("\"" + WayHud.DIR + "Needle12.png\"", ticks(h, T + 766, T + 766).get("#RpgWayNeedle.Background"), "behind him it points down");
        h.hand("The pot", "Taken tonight", false);
        assertEquals("false", ticks(h, T + 800, T + 800).get("#RpgWayKey.Visible"), "what cannot be used shows no key");
        h.hide();
        Map<String, String> gone = ticks(h, T + 900, T + 1300);
        assertEquals("false", gone.get("#RpgWayMark.Visible"));
        assertEquals("false", gone.get("#RpgWayLine.Visible"));
        assertEquals("false", gone.get("#RpgWayHand.Visible"));
    }

    /** One thing at a time: the strip stands while it is news, rolls up into the mark, and what has just happened goes before what to do. */
    @Test
    void theStripIsNewsAndRollsUp() throws IOException {
        WayHud h = new WayHud(null, true);
        for (long t = T; t < T + WayHud.NEWS - 100; t += 33) {
            h.line("Walk on: something moves ahead.", "fight", t);
            h.tick(t);
        }
        read(h.taken());
        h.line("Walk on: something moves ahead.", "fight", T + WayHud.NEWS);
        assertEquals("false", ticks(h, T + WayHud.NEWS, T + WayHud.NEWS + 400).get("#RpgWayLine.Visible"), "it is no news any more");
        assertEquals("Walk on: something moves ahead.", h.now(), "but it is still what there is to do");
        h.told("The band has found you.");
        Map<String, String> said = ticks(h, T + 8000, T + 8400);
        assertEquals("\"The band has found you.\"", said.get("#RpgWayNow.Text"));
        assertEquals("true", said.get("#RpgWayLine.Visible"));
        h.told(null);
        assertEquals("false", ticks(h, T + 8433, T + 8900).get("#RpgWayLine.Visible"));
        h.line("Go to the candles.", "shrine", T + 9000);
        Map<String, String> next = ticks(h, T + 9000, T + 9400);
        assertEquals("\"Go to the candles.\"", next.get("#RpgWayNow.Text"));
        assertEquals("true", next.get("#RpgWayLine.Visible"), "a new thing to do is news");
        WayHud calm = new WayHud(null, true);
        calm.calm(true);
        calm.line("Go to the candles.", "shrine", T);
        assertEquals("true", ticks(calm, T, T).get("#RpgWayNow.Visible"), "with motion reduced it is there at once");
    }

    /** The four are heads with a line of health; a plate comes out for whoever is badly hurt, for whose health has just changed, and for all at a camp. */
    @Test
    void aPlateComesOutWhereItMatters() throws IOException {
        WayHud h = new WayHud(null, true);
        Kit kit = Kit.load();
        Look look = Look.load();
        List<WayHud.Member> well = List.of(RoadScenes.member(kit, look, 0, 100, 111, null), RoadScenes.member(kit, look, 1, 70, 73, null));
        h.band(well, false, T);
        Map<String, String> first = ticks(h, T, T + 300);
        assertEquals("true", first.get("#RpgWayP2.Visible"), "a band of two stands at the foot");
        assertEquals("true", first.get("#RpgWayP3.Visible"));
        assertNull(first.get("#RpgWayP2Plate.Visible"), "nobody is hurt: a head and a line");
        List<WayHud.Member> hit = List.of(well.getFirst(), RoadScenes.member(kit, look, 1, 60, 73, null));
        h.band(hit, false, T + 400);
        assertEquals("true", ticks(h, T + 400, T + 700).get("#RpgWayP3Name.Visible"), "his health has changed");
        h.band(hit, false, T + 400 + WayHud.PLATE);
        assertEquals("false", ticks(h, T + 400 + WayHud.PLATE, T + 800 + WayHud.PLATE).get("#RpgWayP3Plate.Visible"), "and is a head again");
        List<WayHud.Member> bad = List.of(well.getFirst(), RoadScenes.member(kit, look, 1, 20, 73, null));
        h.band(bad, false, T + 20_000);
        ticks(h, T + 20_000, T + 40_000);
        h.band(bad, true, T + 40_000);
        Map<String, String> camp = ticks(h, T + 40_000, T + 40_400);
        assertEquals("true", camp.get("#RpgWayP2Plate.Visible"), "at a camp everybody's");
        assertNull(camp.get("#RpgWayP3Plate.Visible"), "the badly hurt one's was out all the while");
        h.band(List.of(), false, T + 41_000);
        assertEquals("false", ticks(h, T + 41_000, T + 41_000).get("#RpgWayBand.Visible"));
    }

    @Test
    void whatIsFoundHopsUpAndGoes() throws IOException {
        WayHud h = new WayHud(null, true);
        long ms = h.found("gold", "+8 gold", "You take 8 gold.", T) + h.found("potions", "+1 potion", "You take a potion.", T) * 0;
        assertEquals(WayHud.FINDS, ms);
        Map<String, String> one = ticks(h, T, T + 500);
        assertEquals("\"" + WayHud.DIR + "GoodGold.png\"", one.get("#RpgWayFoundPic.Background"));
        assertEquals("\"+8 gold\"", one.get("#RpgWayFoundNum.Text"));
        assertEquals("\"+1 potion\"", ticks(h, T + WayHud.FINDS, T + WayHud.FINDS + 400).get("#RpgWayFoundNum.Text"), "one after another");
        assertEquals("false", ticks(h, T + 2 * WayHud.FINDS + 100, T + 2 * WayHud.FINDS + 200).get("#RpgWayFound.Visible"));
        h.purse(new int[]{8, 1, 0}, T);
        h.purse(new int[]{20, 1, 0}, T + 50);
        assertNotEquals("\"#3a1a14\"", read(h.taken()).get("#RpgWayGold.Style.TextColor"), "what has just come is green for a moment");
    }

    // ------------------------------------------------------------------------------------------------- the words

    @Test
    void theMarksRowIsWhereTheGuideThinksItIsAndTheWordsFit() {
        assertEquals(Guide.ROW, WayHud.DATA.getAsJsonObject("mark").get("row").getAsDouble() * Zoom.ALL, 0.6, "foot.Guide.ROW and tools/way_ui.py");
        int markW = WayHud.DATA.getAsJsonObject("mark").get("w").getAsInt();
        // his window is 1847 units wide: the row of 1920 stands in its middle
        assertTrue(Guide.EDGE >= markW / 2.0 * Zoom.ALL + (1920 - 1846) / 2.0 - 10, "at the screen's edge the mark's words are cut");
        for (String s : List.of("The Fallen Climber: 100 steps", "The Hermit's Lesson: 88 steps", "Trork Chieftain: 88 steps")) assertTrue(WayHud.plate("tag", s) <= markW, s + " is " + WayHud.plate("tag", s) + " wide");
        assertTrue(WayHud.strip("Come on! The Hermit's Lesson is right ahead.") < 900);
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

    // ------------------------------------------------------------------------------------------------- the map, over whole journeys

    /**
     * Twenty journeys, charted as they are walked. On every sheet: what lies ahead of the stop in hand is unknown but for the fires and the end, what lies behind has its
     * seal; the line under it is whole; a fork's texts are read to their end; every command is good; the piece of every stop lies on the land; and it is gone when it has sunk.
     */
    @Test
    void theMapShowsAWholeJourneyAndNoMoreThanWasTold() throws IOException {
        Rules k = Rules.play();
        int[] seen = new int[4];
        Set<String> pieces = new TreeSet<>(), lines = new TreeSet<>();
        for (long seed = 1; seed <= 20; seed++) {
            SimTraveller t = new SimTraveller(k, DATA);
            Journey[] now = {JourneySim.journey(k, DATA, "coop", new Rng(seed), null)};
            Chart c = new Chart();
            t.told = x -> c.told(now[0], x);
            int step = 0;
            while (now[0].step() != Journey.Step.OVER) {
                Journey j = now[0];
                c.sees(j);
                Chart.Sheet s = c.sheet(j);
                int passed = j.where().passed() % 10;
                assertEquals(j.where().land(), s.land());
                for (int i = 0; i < 10; i++) {
                    Chart.Place p = s.places().get(Chart.place(i) - 1);
                    if (i > passed) assertEquals(i == 9 ? Chart.BOSS : Chart.UNKNOWN, p.piece(), "a stop nobody has told of");
                    if (i > passed) assertTrue(p.others().isEmpty() && p.got().isEmpty());
                    if (i < passed) assertTrue(p.piece() != null && !p.piece().equals(Chart.UNKNOWN) && !p.piece().equals("fork") && p.fate() != null, "seed " + seed + " stop " + i + ": " + p);
                    if (i < passed && Chart.pack(p.piece())) assertEquals(Chart.Fate.WON, p.fate());
                    if (p.piece() != null) pieces.add(p.piece());
                    if (i < passed) seen[p.fate().ordinal()]++;
                }
                String line = Chart.line(j);
                lines.add(line);
                assertTrue(WayHud.width(line, WayHud.n("sheet", "line")) <= WayHud.n("sheet", "room"), line);
                assertEquals(c.toJson().toString(), Chart.of(JsonParser.parseString(c.toJson().toString()).getAsJsonObject()).toJson().toString(), "it is kept with the journey");
                if (j.step() == Journey.Step.FORK) for (Journey.Way w : j.fork().ways()) {
                    int wide = WayHud.words(j.fork().ways().size());
                    List<String> l = WayHud.wrap(String.join(" ", w.lines()), WayHud.n("fork", "px"), wide, WayHud.n("fork", "lines"));
                    assertFalse(l.getLast().endsWith("..."), "a way's words are cut: " + w.lines());
                    assertEquals(w.sign(), WayHud.cut(w.sign(), WayHud.n("fork", "name"), wide));
                }
                if (seed <= 6 && (step++ % 3 == 0 || s.split())) sheet(s, line, (step & 1) == 0);
                now[0] = t.step(j);
            }
        }
        System.out.println("WayHudTest: fates won, found, past, lost " + java.util.Arrays.toString(seen) + ", pieces " + pieces + ", " + lines.size() + " lines under a sheet");
        for (int n : new int[]{0, 1, 2}) assertTrue(seen[n] > 0);
        assertTrue(splits > 3, splits + " forks looked at");
        assertTrue(pieces.containsAll(Set.of("fight", "elite", "mini", "boss", "fork", "trader", "shrine", "event", "unknown")), pieces.toString());
    }

    private static int splits;

    private static void sheet(Chart.Sheet s, String line, boolean asked) throws IOException {
        MapHud m = new MapHud(null, true);
        assertNull(m.taken());
        m.open(s, line, Kit.path("FaceR_Mage"), s.to() - 0.4, !asked, asked, T);
        Map<String, String> all = new HashMap<>();
        for (long t = T; t < T + 6000; t += 33) {
            m.draw(t);
            all.putAll(read(m.taken()));
        }
        int x0 = WayHud.n("sheet", "x"), y0 = WayHud.n("sheet", "y");
        java.util.function.ToDoubleFunction<com.google.gson.JsonElement> ours = v -> v.getAsInt() / Zoom.MAP;
        for (Map.Entry<String, String> e : all.entrySet()) {
            if (!e.getKey().matches("#RpgMap(Stop|Way|Old|Here|Seal)\\d*\\.Anchor")) continue;
            JsonObject a = JsonParser.parseString(e.getValue()).getAsJsonObject();
            double x = ours.applyAsDouble(a.get("Left")) + ours.applyAsDouble(a.get("Width")) / 2, y = ours.applyAsDouble(a.get("Top")) + ours.applyAsDouble(a.get("Height")) / 2;
            assertTrue(x > x0 + 20 && x < x0 + 1380 && y > y0 && y < y0 + 640, e.getKey() + " lies off the land: " + a);
        }
        if (s.split()) {                                    // the ways, large, each with the name on its sign, and none over another
            double[][] at = new double[s.signs().size()][];
            for (int i = 0; i < at.length; i++) {
                assertEquals("\"" + s.signs().get(i) + "\"", all.get("#RpgMapWay" + i + "Name.Text"));
                JsonObject a = JsonParser.parseString(all.get("#RpgMapWay" + i + ".Anchor")).getAsJsonObject();
                at[i] = new double[]{a.get("Left").getAsInt(), a.get("Top").getAsInt()};
                for (int k = 0; k < i; k++) assertTrue(Math.abs(at[i][0] - at[k][0]) > 95 || Math.abs(at[i][1] - at[k][1]) > 95, "two ways lie over one another");
            }
            splits++;
        }
        assertEquals(asked, m.up(), "by itself it sinks; asked for, it stands");
        if (asked) {
            m.close(T + 6000);
            for (long t = T + 6000; t < T + 6400; t += 33) m.draw(t);
            all.putAll(read(m.taken()));
        }
        assertEquals("false", all.get("#RpgMap.Visible"));
        m.draw(T + 7000);
        assertNull(m.taken(), "gone is gone");
    }

    /** The scenes the proof paints hold the same rules. */
    @Test
    void everyMomentIsGood() throws IOException {
        for (RoadScenes.Moment m : new RoadScenes().all()) {
            UICommandBuilder b = new UICommandBuilder();
            int sets = 0;
            for (CustomUICommand c : m.all()) if (c.type.name().equals("Set")) {
                int dot = c.selector.indexOf('.');
                assertTrue(ids().contains(c.selector.substring(1, dot)), m.name() + ": " + c.selector);
                sets++;
            }
            assertTrue(sets > 20, m.name());
        }
    }
}
