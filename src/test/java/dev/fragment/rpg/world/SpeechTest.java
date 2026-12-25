package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommandType;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.stage.Story;
import dev.fragment.rpg.stage.Voice;

import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import javax.imageio.ImageIO;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

/**
 * The caption as the client meets it: the markup is what the client is known to read, every command names an element it has and a texture
 * that is there, every line of the story fits its plate and the plate its place between the fight's panels. And what the screen is not told: a
 * voice that fails breaks no fight, and what a player has heard comes back from the disk.
 */
class SpeechTest {
    private static final Path HUD = Fixtures.root().resolve(Path.of("assets", "Common", "UI", "Custom"));
    private static final Path SAY = HUD.resolve(Path.of("Hud", "FragmentRPG", "Say"));
    /** Set from the code and seen to work in his game (the skill fight-interface). */
    private static final Set<String> PROPERTIES = Set.of("Anchor", "Visible", "Text", "Background", "Style.TextColor");

    private final Kit kit = Kit.load();
    private final Look look = Look.load();

    private static String markup(Path p) throws IOException {
        return Files.readString(p, StandardCharsets.UTF_8).replaceAll("//[^\n]*", "");
    }

    private static Set<String> ids(Path p) throws IOException {
        Set<String> out = new HashSet<>();
        Matcher m = Pattern.compile("#([A-Za-z0-9_]+)\\s*\\{").matcher(markup(p));
        while (m.find()) assertTrue(out.add(m.group(1)), "the id " + m.group(1) + " is there twice");
        return out;
    }

    @Test
    void theMarkupIsWhatTheClientReads() throws IOException {
        for (String f : new String[]{"Say.ui", "Road.ui"}) reads(SAY.resolve(f));
        assertTrue(java.util.Collections.disjoint(ids(SAY.resolve("Say.ui")), ids(SAY.resolve("Road.ui"))));
    }

    private static void reads(Path ui) throws IOException {
        for (char c : Files.readString(ui, StandardCharsets.UTF_8).toCharArray()) assertTrue(c < 128, "a character that is not ASCII");
        String s = markup(ui).replaceAll("\"[^\"]*\"", "\"\"");
        for (String pair : new String[]{"{}", "()"}) assertEquals(s.chars().filter(c -> c == pair.charAt(0)).count(), s.chars().filter(c -> c == pair.charAt(1)).count(), pair);
        for (String id : ids(ui)) assertTrue(id.matches("Speech[A-Za-z0-9]*"), "an element id is letters and digits: " + id);
        // nothing in it that the fight's own files do not use as well
        Set<String> known = new HashSet<>();
        for (String f : BattleHud.FILES) known.addAll(words(markup(HUD.resolve(BattleHud.DIR + f))));
        for (String w : words(markup(ui))) assertTrue(known.contains(w), "a construct the fight's interface has never shown: " + w);
        for (String f : BattleHud.FILES) for (String id : ids(HUD.resolve(BattleHud.DIR + f))) assertFalse(ids(ui).contains(id), "the id " + id + " is " + f + "'s");
    }

    /** The names of elements and properties in a piece of markup. */
    private static Set<String> words(String s) {
        Set<String> out = new HashSet<>();
        Matcher m = Pattern.compile("([A-Z][A-Za-z]+)(?=\\s*:|\\s+#[A-Za-z0-9]+\\s*\\{)").matcher(s.replaceAll("\"[^\"]*\"", "\"\""));
        while (m.find()) out.add(m.group(1));
        return out;
    }

    @Test
    void everyTextureIsThereAtBothSizes() throws IOException {
        Matcher m = Pattern.compile("\"Art/([A-Za-z0-9]+)\\.png\"(?:, Border: (\\d+))?").matcher(markup(SAY.resolve("Say.ui")) + markup(SAY.resolve("Road.ui")));
        Set<String> named = new HashSet<>(Set.of("Keeper"));
        while (m.find()) {
            named.add(m.group(1));
            BufferedImage one = ImageIO.read(SAY.resolve("Art/" + m.group(1) + ".png").toFile()), two = ImageIO.read(SAY.resolve("Art/" + m.group(1) + "@2x.png").toFile());
            assertEquals(2 * one.getWidth(), two.getWidth(), m.group(1));
            assertEquals(2 * one.getHeight(), two.getHeight(), m.group(1));
            if (m.group(2) != null) assertTrue(2 * Integer.parseInt(m.group(2)) < one.getWidth(), m.group(1) + ": its border leaves no middle");
        }
        try (Stream<Path> all = Files.list(SAY.resolve("Art"))) {
            for (Path p : (Iterable<Path>) all::iterator) assertTrue(named.contains(p.getFileName().toString().replaceAll("(@2x)?\\.png$", "")), "nobody shows " + p.getFileName());
        }
    }

    /** Everything anybody may say, as the caption is asked to show it; true: in a fight. */
    private Map<SpeechHud.Line, Boolean> everything() {
        Map<SpeechHud.Line, Boolean> out = new java.util.LinkedHashMap<>();
        Story story = Story.defaults();
        Set<String> onFoot = Set.of("near", "join", "wait", "hello", "again", "who", "what", "fall", "road");
        for (Story.Hero h : story.heroes()) h.barks().forEach((k, all) -> {
            for (Story.Line l : all) out.put(SpeechScenes.line(kit, look, h.name(), k.equals("near") || k.equals("again") ? "lost " + h.lost() : null, l.text(), onFoot.contains(k)), !onFoot.contains(k));
        });
        story.told().forEach((k, all) -> {
            for (Story.Line l : all.lines()) out.put(SpeechScenes.line(kit, look, story.keeper, null, l.text(), false), true);
        });
        for (Story.Talk t : story.talks()) for (Story.Speech s : t.lines()) if (!s.who().equals("you")) out.put(SpeechScenes.line(kit, look, s.who(), null, s.text(), true), false);
        assertTrue(out.size() > 1100, out.size() + " lines");
        return out;
    }

    @Test
    void everyCommandHitsTheMarkup() throws IOException {
        Set<String> ids = ids(SAY.resolve("Say.ui"));
        ids.addAll(ids(SAY.resolve("Road.ui")));
        UICommandBuilder cmd = new UICommandBuilder();
        for (SpeechHud.Line l : everything().keySet()) {
            SpeechHud.line(cmd, l);
            SpeechHud.onRoad(cmd, l);
        }
        SpeechHud.at(cmd, false, 14);
        SpeechHud.at(cmd, true, 0);
        SpeechHud.shown(cmd, true, true);
        SpeechHud.shown(cmd, false, false);
        for (CustomUICommand c : cmd.getCommands()) {
            assertEquals(CustomUICommandType.Set, c.type);
            int dot = c.selector.indexOf('.');
            String id = c.selector.substring(1, dot), property = c.selector.substring(dot + 1);
            assertTrue(ids.contains(id), "the markup has no #" + id);
            assertTrue(PROPERTIES.contains(property), property + ": never tried from the code");
            JsonObject v = JsonParser.parseString(c.data).getAsJsonObject();
            if (property.equals("Background")) assertTrue(Files.exists(HUD.resolve(v.get("0").getAsString())), v.get("0").getAsString() + " is not there");
            if (property.equals("Anchor")) assertTrue(v.getAsJsonObject("0").get("Width").getAsInt() > 0 && v.getAsJsonObject("0").get("Height").getAsInt() > 0, c.selector + " " + v);
            if (property.equals("Text")) assertTrue(v.get("0").getAsString().matches("[\\x20-\\x7e]*"), v.toString());
        }
    }

    @Test
    void everyLineFitsItsPlateAndThePlateItsPlace() {
        SpeechHud.Measures m = SpeechHud.M;
        int widest = 0;
        for (Map.Entry<SpeechHud.Line, Boolean> e : everything().entrySet()) {
            SpeechHud.Line l = e.getKey();
            int[] p = SpeechHud.place(l);
            String text = SpeechHud.words(l.text());
            int right = p[1] + p[2];
            assertTrue(p[0] >= 0 && right <= m.w(), "wider than the caption's place: " + l.text());
            assertEquals(m.w(), p[0] + right, 1, "in the middle: " + l.text());
            assertTrue(p[1] + m.textLeft() + m.width(text, m.text()) <= right - m.textRight() - (l.more() ? m.key() : 0), "runs into the plate's edge or the key: " + l.text());
            assertTrue(p[1] + m.textLeft() >= p[0] + m.face() + 16, "runs into the face");
            if (!e.getValue()) continue;            // in a fight there are plates at the left (they end at 440) and a card at the right (from 1420)
            int x = (Sight.W - m.w()) / 2;
            assertTrue(x + p[0] - m.pad() > 440 && x + right + m.pad() < Sight.W - 500, "over the party's plates or the card: " + l.text() + " " + (x + p[0]) + " to " + (x + right));
            widest = Math.max(widest, right - p[0]);
        }
        assertTrue(widest > 600, "the longest line of a fight is " + widest + " wide");
        assertTrue(m.top() * Zoom.ALL >= 764, "over the feet of whoever stands in the middle");
        int tab = kit.places.at("RpgBar").top() + kit.places.at("RpgTab").top();
        assertTrue(m.top() + 4 + m.face() <= tab - 4 && m.top() + m.plateTop() + m.plateH() <= tab - 4, "over the tab that says whose turn it is: " + tab);
        int raised = kit.places.at("RpgBar").top() + kit.places.at("RpgK1").top() - BattleHud.CELL_UP;
        assertTrue(m.top() + m.plateTop() + m.plateH() < raised - 14, "over the raised cell and its key: " + raised);
    }

    /** The map or a page is open: what is said in passing is not heard, the keeper's word waits and begins anew once the screen is free, and a talk keeps its breaths. */
    @Test
    void nobodySpeaksOverAPage() {
        dev.fragment.rpg.stage.Saying all = new dev.fragment.rpg.stage.Saying();
        long t = 1000;
        all.lay(said(Voice.Kind.KEEPER, "Tally", 2000, t));
        all.lay(said(Voice.Kind.TALK, "Nell", 2000, t + 2300));
        all.lay(said(Voice.Kind.BARK, "Otto", 1000, t + 5000));
        assertEquals("Tally", all.at(t + 500).by());
        long now = t + 500;
        for (int i = 0; i < 200; i++, now += 33) {
            all.waits(now, 33);
            assertTrue(all.at(now) == null || all.at(now).by().equals("Otto"), "somebody speaks over the page");
        }
        assertEquals("Tally", all.at(now + 5).by(), "the keeper says it again, whole");
        assertEquals("Tally", all.at(now + 1900).by());
        assertEquals("Nell", all.at(now + 2400).by(), "and then the next one, a breath later");
        assertFalse(all.goesOn(now + 2400));
        assertNull(all.at(now + 9000), "what was said in passing meanwhile has passed");
    }

    private static Voice.Said said(Voice.Kind kind, String by, int ms, long at) {
        return new Voice.Said(kind, by, null, by + " says so", null, ms, "test", at);
    }

    /** On the road: twice as large, and still every line on one sheet that fits his window (1847 units wide), over the hand's plate and clear of the heads at the left. */
    @Test
    void everyLineFitsItsSheetOnTheRoad() {
        SpeechHud.Measures m = SpeechHud.M;
        SpeechHud.Road r = m.road();
        assertTrue(r.text() >= 28 && r.face() >= 120, "read from a sofa");
        int widest = 0;
        for (Map.Entry<SpeechHud.Line, Boolean> e : everything().entrySet()) {
            if (e.getValue()) continue;
            SpeechHud.Line l = e.getKey();
            int[] p = SpeechHud.road(l);
            int right = p[1] + p[2], x = p[1] + r.textLeft();
            assertTrue(p[0] >= 0 && right <= r.w(), "wider than the caption's place: " + l.text());
            assertEquals(r.w(), p[0] + right, 1, "in the middle: " + l.text());
            assertTrue(x + m.width(SpeechHud.words(l.text()), r.text()) <= right - r.textRight() - (l.more() ? r.key() : 0), "runs into the sheet's end or the key: " + l.text());
            assertTrue(x >= p[0] + r.frame() + 16, "runs into the head");
            assertTrue(x - 14 + p[4] <= right - 12, "the slat is longer than the sheet: " + l.by());
            widest = Math.max(widest, right - p[0]);
        }
        assertTrue((1846 / Zoom.ALL - r.w()) / 2 > 90, "over the heads at the left");
        int hand = WayHud.n("hand", "bottom") + WayHud.n("hand", "h");
        assertTrue(r.top() + r.h() <= Sight.H - hand, "over what the hand can do: " + hand);
        assertTrue(widest > 900, "the longest line of the road is " + widest + " wide");
    }

    @Test
    void everybodyHasAFace() {
        for (Story.Hero h : Story.defaults().heroes()) {
            String f = Speech.face(h.name(), h, false, kit, look);
            assertTrue(Files.exists(HUD.resolve(f)), h.name() + ": " + f);
            assertFalse(f.equals(SpeechHud.KEEPER), h.name());
        }
        assertEquals(SpeechHud.KEEPER, Speech.face("Tally", null, true, kit, look));
        assertTrue(Files.exists(HUD.resolve(Speech.face("A carter", null, false, kit, look))), "a stranger has a mark");
        for (Heroes.Person p : look.heroes.all()) assertNotNull(Story.defaults().hero(p.name()), p.name() + " of heroes.json has no lines");
    }

    @Test
    void whatIsDrawnIsShownWithoutItsBrackets() {
        assertEquals("Draws a star", SpeechHud.words("[draws a star]"));
        assertEquals("Draws a heart. Crosses it out.", SpeechHud.words("[draws a heart. Crosses it out.]"));
        assertEquals("YOU! [underlines it twice]", SpeechHud.words("YOU! [underlines it twice]"));
        assertEquals("Shoo.", SpeechHud.words("Shoo."));
    }

    @Test
    void theFilesAreWhatTheirGeneratorsMake() throws Exception {
        for (String[] cmd : new String[][]{{"tools/speech_ui.py", "check"}, {"tools/story_rpg.py", "check"}}) {
            Process p;
            try {
                p = new ProcessBuilder("python3", cmd[0], cmd[1]).directory(Fixtures.root().toFile()).redirectErrorStream(true).start();
            } catch (IOException e) {
                assumeTrue(false, "no python3 on the path");
                return;
            }
            p.getOutputStream().close();
            String out = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
            assertTrue(p.waitFor(60, TimeUnit.SECONDS));
            assumeTrue(!out.contains("ModuleNotFoundError") && !out.contains("cannot open resource"), "this machine cannot draw: " + out.lines().reduce("", (a, b) -> b));
            assertEquals(0, p.exitValue(), cmd[0] + ": " + out);
        }
    }

    // ---- a voice that fails

    @Test
    void aVoiceThatFailsBreaksNoFight() {
        List<String> stage = new ArrayList<>();
        FightLog good = new FightLog() {
            @Override
            public void round(int number) {
                stage.add("round " + number);
            }

            @Override
            public void fell(Unit u) {
                throw new IllegalStateException("the stage's own fault");
            }
        }, bad = new FightLog() {
            @Override
            public void round(int number) {
                throw new IllegalArgumentException("lost for words");
            }
        };
        FightLog both = Voices.both(good, bad);
        both.round(1);
        both.round(2);
        both.ended(true);
        assertEquals(List.of("round 1", "round 2"), stage);
        assertEquals("the stage's own fault", assertThrows(IllegalStateException.class, () -> both.fell(null)).getMessage(), "the fight's own faults are not hidden");
    }

    // ---- what a player has heard

    @Test
    void whatAPlayerHasHeardIsKept(@TempDir Path dir) throws IOException {
        Path was = Hotbars.dir;
        Hotbars.dir = dir;
        try {
            UUID id = UUID.randomUUID();
            assertEquals(0, Voices.load(id).runs, "a new player");
            Voice.Memory m = new Voice.Memory();
            m.runs = 3;
            m.wins = 1;
            m.last = "lost";
            m.mode = Voice.Mode.BOSSES;
            Voices.save(id, m);
            Voice.Memory back = Voices.load(id);
            assertEquals(m.toJson().toString(), back.toJson().toString());
            Files.writeString(dir.resolve("voices").resolve(id + ".json"), "{ not json");
            assertEquals(0, Voices.load(id).runs, "a file somebody has broken costs the memory, not the game");
        } finally {
            Hotbars.dir = was;
        }
    }
}
