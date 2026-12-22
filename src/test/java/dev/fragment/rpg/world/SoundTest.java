package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Blow;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

/**
 * What is heard: the files and events tools/sfx_rpg.py makes are all there and are what its list says; every name the
 * fight's data gives is ours or one the game has, and none goes round for ever; and over whole fights of the rules every
 * blow is given its sounds, summed to the loudness its result has, so that no dull blow is louder than a strong one.
 */
class SoundTest {
    private static final Look LOOK = Look.load();
    private static final SoundBook BOOK = LOOK.book();
    private static final JsonObject LIST = Look.json(SoundBook.FILE);
    private static final Path OURS = Path.of("assets/Common/Sounds/FragmentRPG"), AUDIO = Path.of("assets/Server/Audio");
    /** The game's own files and events, as read and measured in Assets.zip 0.8.3 (tools/sfx_game.json). */
    private static final JsonObject GAME = parse(Path.of("tools/sfx_game.json"));
    /** The game's channels ours hang under, and those ours turn down: read in Server/Audio/AudioCategories, 0.8.3. */
    private static final Set<String> CHANNELS = Set.of("AudioCat_SFX", "AudioCat_UI", "AudioCat_Ambient", "AudioCat_Music", "AudioCat_Voice");

    private static JsonObject parse(Path p) {
        try {
            return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
        } catch (IOException e) {
            throw new AssertionError(p + " cannot be read", e);
        }
    }

    // ---- the files

    @Test
    void everyFileOfOursIsWhatTheListSaysAndStartsAtOnce() throws Exception {
        JsonObject files = LIST.getAsJsonObject("files");
        assertTrue(files.size() >= 100, "only " + files.size() + " files");
        Set<String> there = new TreeSet<>();
        try (var s = Files.list(OURS)) {
            s.forEach(p -> there.add(p.getFileName().toString().replace(".ogg", "")));
        }
        assertEquals(new TreeSet<>(files.keySet()), there, "the list and the folder do not have the same files (python3 tools/sfx_rpg.py)");
        long bytes = 0;
        for (Map.Entry<String, JsonElement> e : files.entrySet()) {
            String n = e.getKey();
            JsonObject f = e.getValue().getAsJsonObject();
            byte[] b = Files.readAllBytes(OURS.resolve(n + ".ogg"));
            bytes += b.length;
            assertEquals(f.get("sha256").getAsString(), HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b)), n + " is not the file that was measured");
            String head = new String(b, 0, 64, StandardCharsets.ISO_8859_1);
            int v = head.indexOf("\1vorbis");
            assertTrue(head.startsWith("OggS") && v > 0, n + " is no Ogg Vorbis file");
            assertEquals(1, b[v + 11], n + " is not mono");
            assertEquals(48000, (b[v + 12] & 255) | (b[v + 13] & 255) << 8 | (b[v + 14] & 255) << 16, n + "'s rate");
            assertTrue(f.get("faint").getAsDouble() <= 5, n + " is silent for its first " + f.get("faint") + " ms");
            assertTrue(f.get("peak").getAsDouble() <= 0.0 && f.get("peak").getAsDouble() > -9, n + " tops at " + f.get("peak") + " dBFS");
            assertTrue(f.get("lufs").getAsDouble() > -32 && f.get("lufs").getAsDouble() < -9, n + " is " + f.get("lufs") + " LUFS on the disk");
        }
        assertTrue(bytes < 6_000_000, "the sounds are " + bytes + " bytes: the jar must stay easy to send");
        for (String kind : new String[]{"Cut", "Chop", "Thud", "Claw", "Bite", "Arrow", "Bash", "Body"}) {
            double light = 0, heavy = 0;
            for (int i = 1; files.has(kind + "_Light_" + i); i++) {
                JsonObject f = files.getAsJsonObject(kind + "_Light_" + i);
                assertTrue(f.get("start").getAsDouble() <= 5, kind + " light " + i + " starts at " + f.get("start"));
                assertTrue(f.get("ms").getAsInt() <= 460 && f.get("gone").getAsInt() <= 260, kind + " light " + i + " lasts " + f.get("ms") + " ms, 20 dB down after " + f.get("gone"));
                light = Math.max(light, f.get("middle").getAsDouble());
            }
            for (int i = 1; files.has(kind + "_Heavy_" + i); i++) {
                JsonObject f = files.getAsJsonObject(kind + "_Heavy_" + i);
                assertTrue(f.get("start").getAsDouble() <= 5, kind + " heavy " + i + " starts at " + f.get("start"));
                assertTrue(f.get("ms").getAsInt() <= 700, kind + " heavy " + i + " lasts " + f.get("ms") + " ms");
                heavy = Math.max(heavy, f.get("middle").getAsDouble());
            }
            if (!kind.equals("Body")) assertTrue(heavy < light * 1.05, kind + ": a heavy one is lower than a light one (" + heavy + " and " + light + " Hz)");
        }
    }

    // ---- the events

    @Test
    void everyEventOfOursNamesFilesThatAreThereAndIsAsLoudAsTheListSays() throws IOException {
        JsonObject files = LIST.getAsJsonObject("files"), game = GAME.getAsJsonObject("files");
        Set<String> made = new TreeSet<>();
        try (var s = Files.list(AUDIO.resolve("SoundEvents/FragmentRPG"))) {
            s.forEach(p -> made.add(p.getFileName().toString().replace(".json", "")));
        }
        assertEquals(new TreeSet<>(LIST.getAsJsonObject("events").keySet()), made);
        Set<String> heard = new TreeSet<>();
        for (String id : made) {
            assertTrue(id.startsWith("SFX_Rpg_"), id);          // no name of ours in look.json may begin Rpg_: those are particles and props
            JsonObject e = parse(AUDIO.resolve("SoundEvents/FragmentRPG/" + id + ".json"));
            JsonObject says = LIST.getAsJsonObject("events").getAsJsonObject(id);
            double volume = e.get("Volume").getAsDouble();
            assertTrue(volume >= -100 && volume <= 10, id + " volume " + volume);
            assertTrue(!e.has("Pitch") || Math.abs(e.get("Pitch").getAsDouble()) <= 12);
            assertTrue(e.get("MaxInstance").getAsInt() >= 1 && e.get("MaxInstance").getAsInt() <= 100);
            assertTrue(Files.exists(AUDIO.resolve("AudioCategories/FragmentRPG/" + e.get("AudioCategory").getAsString() + ".json")), id + " goes through " + e.get("AudioCategory"));
            JsonArray layers = e.getAsJsonArray("Layers");
            assertTrue(layers.size() >= 1 && layers.size() <= 8, id);
            double sum = 0;
            for (JsonElement x : layers) {
                JsonObject l = x.getAsJsonObject();
                assertTrue(Set.of("Files", "Volume", "StartDelay", "RandomSettings", "RoundRobinHistorySize", "Looping").containsAll(l.keySet()), id + " has a layer with " + l.keySet());
                double v = l.has("Volume") ? l.get("Volume").getAsDouble() : 0, power = 0;
                assertTrue(v >= -100 && v <= 10, id + " layer volume " + v);
                JsonArray f = l.getAsJsonArray("Files");
                assertTrue(f.size() > 0);
                for (JsonElement p : f) {
                    String path = p.getAsString();
                    JsonObject m;
                    if (path.startsWith("Sounds/FragmentRPG/")) {
                        String n = path.substring("Sounds/FragmentRPG/".length()).replace(".ogg", "");
                        assertTrue(files.has(n), id + " names " + path + ", which is not there");
                        m = files.getAsJsonObject(n);
                        heard.add(n);
                    } else {
                        assertTrue(game.has(path), id + " names " + path + ", which was not read in the game");
                        m = game.getAsJsonObject(path);
                    }
                    power += Math.pow(10, m.get("lufs").getAsDouble() / 10);
                }
                sum += power / f.size() * Math.pow(10, v / 10);
                if (l.has("RandomSettings")) {
                    JsonObject r = l.getAsJsonObject("RandomSettings");
                    for (String k : r.keySet()) assertTrue(k.startsWith("Min") ? r.get(k).getAsDouble() <= 0 : r.get(k).getAsDouble() >= 0, id + " " + k + " " + r.get(k));
                }
                if (l.has("RoundRobinHistorySize")) assertTrue(l.get("RoundRobinHistorySize").getAsInt() < f.size(), id + " could run out of takes");
            }
            assertEquals(says.get("lufs").getAsDouble(), volume + 10 * Math.log10(sum), 0.2, id + " is not as loud as the list says");
        }
        assertEquals(files.keySet(), heard, "a file no event plays");
        try (var s = Files.list(AUDIO.resolve("AudioCategories/FragmentRPG"))) {
            for (Path p : s.toList()) {
                JsonObject c = parse(p);
                assertTrue(CHANNELS.contains(c.get("Parent").getAsString()), p + " hangs under " + c.get("Parent"));
                if (c.has("DuckingRules")) for (JsonElement r : c.getAsJsonArray("DuckingRules")) assertTrue(CHANNELS.contains(r.getAsJsonObject().get("TargetCategory").getAsString()));
            }
        }
    }

    // ---- the names

    /** Every sound the fight's data names is there, ours or the game's, and none of them goes round for ever: no packet stops one. */
    @Test
    void everySoundTheFightNamesIsThereAndEnds() throws IOException {
        JsonObject ours = LIST.getAsJsonObject("events"), game = GAME.getAsJsonObject("events");
        assertEquals(1576, game.size(), "every sound event of 0.8.3");
        int n = 0;
        for (String file : new String[]{"look.json", "clips.json", "heroes.json", "props.json"}) {
            Matcher m = Pattern.compile("\"(SFX_[A-Za-z0-9_]+)\"").matcher(Files.readString(Path.of("src/main/resources/rpg", file)));
            while (m.find()) {
                String id = m.group(1);
                n++;
                if (id.startsWith("SFX_Rpg_")) {
                    assertTrue(ours.has(id), file + " names " + id + ", which tools/sfx_rpg.py does not make");
                    continue;
                }
                assertTrue(game.has(id), file + " names " + id + ", which the game does not have");
                assertEquals(0, game.getAsJsonArray(id).get(4).getAsInt(), file + " names " + id + ", which goes round for ever");
            }
        }
        assertTrue(n > 60, n + " names");
        assertEquals(1, game.getAsJsonArray("SFX_Skeleton_Alerted").get(4).getAsInt(), "the archer's endless wind-up of 0.5.7 is known for what it is");
    }

    /** Every table of look.json's sounds hangs together: what units, kinds, weapons and layers name is there. */
    @Test
    void theTablesHangTogether() {
        JsonObject s = LOOK.look.getAsJsonObject("sounds");
        Set<String> weapons = new TreeSet<>(s.getAsJsonObject("weapons").keySet()), stuffs = s.getAsJsonObject("stuffs").keySet();
        weapons.add("spell");
        for (String table : new String[]{"units", "kinds"}) {
            for (Map.Entry<String, JsonElement> e : s.getAsJsonObject(table).entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                assertTrue(weapons.contains(o.get("weapon").getAsString()), e.getKey() + " strikes with " + o.get("weapon"));
                assertTrue(stuffs.contains(o.get("stuff").getAsString()), e.getKey() + " is made of " + o.get("stuff"));
                if (o.has("moves")) for (Map.Entry<String, JsonElement> m : o.getAsJsonObject("moves").entrySet()) assertTrue(weapons.contains(m.getValue().getAsString()), e.getKey() + " " + m);
            }
        }
        for (String w : weapons) {
            if (w.equals("spell")) continue;
            for (String weight : new String[]{"light", "heavy"}) assertNotNull(BOOK.known(BOOK.event("weapons", w, weight)), w + " " + weight);
        }
        assertEquals("claw", BOOK.make(null, "Wolf", "Strike").weapon());
        assertEquals("bite", BOOK.make(null, "Wolf", "Bite").weapon());
        assertEquals("bite", BOOK.make(null, "Trork Wolf", "Bite").weapon(), "a word later in the name says more");
        assertEquals("axe", BOOK.make(null, "Trork Warrior", "Bite").weapon(), "a Trork's Bite is a chop");
        assertEquals("bone", BOOK.make(null, "Skeleton Archer", "Shot").stuff());
        assertEquals("blade", BOOK.make("Hester", "Warrior", "Strike").weapon());
        assertEquals("axe", BOOK.make("Barnaby", "Warrior", "Strike").weapon());
        assertEquals("shield", BOOK.make("Nell", "Tank", "Shield Bash").weapon());
        assertEquals("blade", BOOK.make("Nell", "Tank", "Strike").weapon());
        assertEquals("plate", BOOK.make("Nell", "Tank", null).stuff());
        assertEquals("fist", BOOK.make(null, "Something new", null).weapon());
    }

    // ---- whole fights

    private static Rules rules(String kind) {
        Rules k = Rules.defaults().copy();
        if (kind.contains("Ranger")) k.set("RANGER", 1);
        if (kind.contains("Skald")) k.set("SKALD", 1);
        return k;
    }

    /** One kind of blow in the count: who, with what, and how it came out. */
    @Test
    void everyBlowOfWholeFightsSumsToItsResultsLoudness() {
        RulesData data = RulesData.defaults();
        Actions actions = Actions.defaults();
        List<String> kinds = new ArrayList<>(Parties.names());
        kinds.add("Ranger/Bear+Wolf+Owl");
        kinds.add("Tank+Warrior+Ranger+Healer");
        Map<Blow.Result, double[]> range = new EnumMap<>(Blow.Result.class);
        Map<String, Integer> with = new TreeMap<>();
        int blows = 0, swings = 0, late = 0, misses = 0, dice = 0;
        for (String kind : kinds) {
            Rules k = rules(kind);
            for (int stageNo : new int[]{1, 5, 9, 14, 18, 23, 27}) {
                for (long seed = 1; seed <= 3; seed++) {
                    Stage st = Run.plan(k).get(stageNo - 1);
                    Rng rng = new Rng(seed);
                    var heroes = Parties.heroes(data, kind);
                    List<Unit> party = Run.party(k, heroes, Parties.allies(data, kind), st.level);
                    StagePlayer stage = new StagePlayer(k, actions, null);
                    Fight fight = new Fight(k, data, party, Run.encounter(k, data, st, rng, heroes.size()), rng, new Supplies(4), stage);
                    stage.watch(fight.party, fight.foes);
                    SimPlayer player = new SimPlayer(k, data);
                    while (true) {
                        Unit u = fight.advance();
                        Segment seg = stage.take();
                        for (Cue c : seg.cues) {
                            if (c.kind == Cue.Kind.PANEL && c.what.equals("roll")) {
                                int kept = SoundDesk.kept(c.word);
                                assertTrue(kept >= 1 && kept <= 20, "no die in \"" + c.word + "\"");
                                dice++;
                            }
                            if (c.kind != Cue.Kind.SOUND || !c.what.equals("hit") && !c.what.equals("miss")) continue;
                            Blow x = Blow.at(seg, c.at);
                            Beat act = seg.action(c.at);
                            if (x == null) {
                                assertTrue(c.what.equals("hit"), "a miss that is no blow: " + c);
                                continue;
                            }
                            assertNotNull(x.first(), "a blow at nobody: " + x);
                            if (act != null) assertEquals(act.unit, x.by, x.toString());
                            SoundBook.Make by = BOOK.make(null, x.by == null ? null : x.by.name, x.move), to = BOOK.make(null, x.first().name, null);
                            List<SoundBook.Part> parts = BOOK.hit(x, by, to, 1);
                            if (x.result == Blow.Result.MISS) {
                                misses++;
                                assertTrue(parts.isEmpty());
                                assertNotNull(BOOK.past(x));
                                continue;
                            }
                            blows++;
                            assertTrue(parts.size() >= 3 && parts.size() <= 4, x + ": " + parts);
                            for (SoundBook.Part p : parts) {
                                assertNotNull(BOOK.known(p.event()), p.event() + " is in no list");
                                assertTrue(p.volume() > 0.02 && p.volume() <= 1, x + ": " + p);
                            }
                            double sum = BOOK.sum(parts);
                            double[] r = range.computeIfAbsent(x.result, z -> new double[]{99, -99});
                            r[0] = Math.min(r[0], sum);
                            r[1] = Math.max(r[1], sum);
                            with.merge(BOOK.weapon(x, by) + (BOOK.weapon(x, by).equals("spell") ? " " + x.element : "") + " on " + to.stuff(), 1, Integer::sum);
                            SoundBook.Part s = BOOK.swing(x, by);
                            if (s != null && act != null) {
                                swings++;
                                if (x.at - BOOK.lead(s.event()) < act.start - SoundDesk.LATE) late++;
                            }
                        }
                        if (u == null) break;
                        Plays.answer(fight, player, u);
                    }
                }
            }
        }
        System.out.println("blows heard in the rules' fights: " + blows + ", " + misses + " misses, " + swings + " swings, " + dice + " dice; " + with);
        for (Map.Entry<Blow.Result, double[]> e : range.entrySet()) System.out.printf("  %-6s %.1f to %.1f LUFS%n", e.getKey(), e.getValue()[0], e.getValue()[1]);
        assertTrue(blows > 2000 && misses > 200 && swings > 500 && dice > 1000);
        assertEquals(0, late, "swings that would begin before their action does");
        Blow.Result last = null;
        for (Blow.Result r : Blow.Result.values()) {
            if (r == Blow.Result.MISS) continue;
            assertTrue(range.containsKey(r), "no " + r + " in all these fights");
            double want = BOOK.level(SoundBook.name(r));
            assertTrue(range.get(r)[0] > want - 1.0 && range.get(r)[1] < want + 0.2, r + " is heard at " + range.get(r)[0] + " to " + range.get(r)[1] + ", not " + want);
            if (last != null) assertTrue(range.get(r)[0] > range.get(last)[1] + 0.5, r + " can be no louder than " + last);
            last = r;
        }
        assertTrue(BOOK.level("miss") < BOOK.level("graze") - 2);
    }

    /** Check 24 has something to play for every event of ours, by its group or within a whole blow, each under a name the ribbon holds. */
    @Test
    void theCheckPlaysEverySoundOfOurs() {
        Set<String> heard = new TreeSet<>();
        List<String> groups = SoundCheck.groups(BOOK);
        assertEquals("hits", groups.get(0));
        assertTrue(groups.containsAll(List.of("parts", "die", "interface")), groups.toString());
        for (String g : groups) {
            List<SoundCheck.Line> lines = SoundCheck.lines(BOOK, g);
            assertFalse(lines.isEmpty(), g);
            for (SoundCheck.Line l : lines) {
                assertTrue(l.name().length() <= 22, "\"" + l.name() + "\" is too long for the ribbon");
                assertEquals(l.parts().size(), l.at().size());
                for (int i = 0; i < l.parts().size(); i++) {
                    assertTrue(l.at().get(i) >= 0, l.name() + " begins before it begins");
                    heard.add(l.parts().get(i).event());
                }
            }
        }
        assertEquals(new TreeSet<>(BOOK.order()), heard);
    }

    @Test
    void theDieIsReadFromTheRibbonsWords() {
        assertEquals(17, SoundDesk.kept("17 \u00b7 needs 6"));
        assertEquals(20, SoundDesk.kept("8/20 keeps 20 \u00b7 needs 11"));
        assertEquals(18, SoundDesk.kept("8/18 keeps 18 flipped \u00b7 needs 6"));
        assertEquals(14, SoundDesk.kept("Refrain 14 \u00b7 needs 11"));
        assertEquals(1, SoundDesk.kept("1"));
        assertEquals(0, SoundDesk.kept(null));
        assertEquals(1f, BOOK.seat(0));
        assertEquals(Math.pow(2, 7 / 12.0), BOOK.seat(3), 1e-6);
        assertNotNull(BOOK.known(BOOK.die("land").event()));
        assertNull(BOOK.die("nothing"));
        assertFalse(BOOK.known("SFX_Rpg_Turn").lufs() > -30, "the turn's note is quiet");
    }
}
