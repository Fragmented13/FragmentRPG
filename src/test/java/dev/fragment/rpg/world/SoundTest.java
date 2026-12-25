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
        assertTrue(bytes < 9_000_000, "the sounds are " + bytes + " bytes: the jar must stay easy to send");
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

    /**
     * The server's own code reads every event and every channel of ours: no key it does not know, no value out of its range. What it
     * looks up in the running server's stores (that a file is there, that a channel is) a test has not: the test above holds those.
     */
    @Test
    void theServersOwnCodeReadsEveryEvent() throws IOException {
        int n = 0;
        try (var all = Files.list(AUDIO.resolve("SoundEvents/FragmentRPG"))) {
            for (Path p : all.sorted().toList()) {
                JsonObject o = parse(p);
                assertNotNull(o.remove("AudioCategory"));
                for (JsonElement l : o.getAsJsonArray("Layers")) assertNotNull(l.getAsJsonObject().remove("Files"));
                read(com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent.CODEC, com.hypixel.hytale.server.core.asset.type.soundevent.config.SoundEvent.class, p, o);
                n++;
            }
        }
        assertTrue(n > 150, n + " events read");
        // a channel looks its parents up in that store as it is read, so here its keys and ranges are held to what the server's code has (AudioCategory, 0.8.3)
        try (var all = Files.list(AUDIO.resolve("AudioCategories/FragmentRPG"))) {
            for (Path p : all.toList()) {
                JsonObject o = parse(p);
                assertTrue(Set.of("Parent", "Volume", "DuckingRules").containsAll(o.keySet()), p + " " + o.keySet());
                assertTrue(o.get("Volume").getAsDouble() >= -100 && o.get("Volume").getAsDouble() <= 10, p.toString());
                if (!o.has("DuckingRules")) continue;
                Set<String> down = new TreeSet<>();
                for (JsonElement x : o.getAsJsonArray("DuckingRules")) {
                    JsonObject r = x.getAsJsonObject();
                    assertTrue(Set.of("TargetCategory", "DuckingVolumeDb", "AttackMs", "HoldMs", "ReleaseMs", "Curve", "ReleaseCurve").containsAll(r.keySet()), p + " " + r.keySet());
                    assertTrue(down.add(r.get("TargetCategory").getAsString()), p + " turns one channel down twice");
                    double db = r.get("DuckingVolumeDb").getAsDouble();
                    assertTrue(db >= com.hypixel.hytale.server.core.asset.type.audiocategory.config.AudioCategoryDuckingRuleConfig.MIN_DUCKING_DB
                            && db <= com.hypixel.hytale.server.core.asset.type.audiocategory.config.AudioCategoryDuckingRuleConfig.MAX_DUCKING_DB, p + ": " + db + " dB");
                    for (String k : List.of("AttackMs", "HoldMs", "ReleaseMs"))
                        assertTrue(r.get(k).getAsDouble() >= 0 && r.get(k).getAsDouble() <= com.hypixel.hytale.server.core.asset.type.audiocategory.config.AudioCategoryDuckingRuleConfig.MAX_PHASE_MS, p + " " + k);
                }
            }
        }
    }

    private static <T extends com.hypixel.hytale.assetstore.JsonAsset<String>> void read(com.hypixel.hytale.assetstore.codec.AssetBuilderCodec<String, T> codec, Class<T> of, Path p, JsonObject o) throws IOException {
        String id = p.getFileName().toString().replace(".json", "");
        com.hypixel.hytale.assetstore.AssetExtraInfo<String> info = new com.hypixel.hytale.assetstore.AssetExtraInfo<>(p, new com.hypixel.hytale.assetstore.AssetExtraInfo.Data(of, id, null));
        assertNotNull(codec.decodeJsonAsset(new com.hypixel.hytale.codec.util.RawJsonReader(o.toString().toCharArray()), info), id);
        assertEquals(List.of(), info.getUnknownKeys(), id + ": keys the server does not know");
        assertFalse(info.getValidationResults().hasFailed(), id + ": " + info.getValidationResults().getResults());
    }

    // ---- the names

    /** What a sound of ours may last, ms, by its group in the list: longer, and it lies over what comes after it. */
    private static final Map<String, Integer> LASTS = Map.ofEntries(Map.entry("hits", 1000), Map.entry("die", 1400), Map.entry("interface", 1000),
            Map.entry("spells", 1800), Map.entry("status", 1300), Map.entry("shields", 1700), Map.entry("moments", 6200), Map.entry("evolutions", 2700),
            Map.entry("cards", 1600), Map.entry("camp", 3500), Map.entry("places", 2400), Map.entry("casts", 1700), Map.entry("flights", 1000), Map.entry("landings", 1500),
            Map.entry("ground", 1700), Map.entry("mends", 2300), Map.entry("gifts", 2100), Map.entry("ends", 1700), Map.entry("waves", 2000), Map.entry("great", 2500), Map.entry("map", 1500), Map.entry("voices", 1000));
    /** The way's own are played again and again while they are wanted, so they must outlast the time between two, and not by much. */
    private static final Map<String, Long> AGAIN = Map.of("SFX_Rpg_Fire_Far", SoundWalk.FIRE, "SFX_Rpg_Night", SoundWalk.NIGHT, "SFX_Rpg_Night_Call", 0L);
    /** What a creature's cry may last, by the beat it cries out on: the next one may be hurt a second later, and one falls once. */
    private static final Map<String, Integer> CRIES = Map.of("windup", 3000, "attack", 2200, "hurt", 1300, "down", 3500);
    /** What any other sound may last that a file or the code names. */
    private static final int ANY = 5700;

    /**
     * Every sound any file of the plugin or its code names is there, ours or the game's; it was measured; it does not go round
     * for ever, for no packet stops one (one that did plagued every fight with an archer until 0.5.7); and it is over in the time
     * its use allows.
     */
    @Test
    void everySoundThePluginNamesIsThereEndsAndEndsInTime() throws IOException {
        JsonObject ours = LIST.getAsJsonObject("events"), game = GAME.getAsJsonObject("events");
        assertEquals(1576, game.size(), "every sound event of 0.8.3");
        Map<String, Set<String>> named = new TreeMap<>();
        for (Path top : List.of(Path.of("src/main/resources/rpg"), Path.of("src/main/java"))) {
            try (var all = Files.walk(top)) {
                for (Path p : all.filter(Files::isRegularFile).toList()) {
                    if (p.endsWith("sounds.json") || !p.toString().endsWith(".json") && !p.toString().endsWith(".java")) continue;
                    Matcher m = Pattern.compile("\"(SFX_[A-Za-z0-9_]+)\"").matcher(Files.readString(p));
                    while (m.find()) if (!m.group(1).endsWith("_")) named.computeIfAbsent(m.group(1), k -> new TreeSet<>()).add(p.getFileName().toString());
                }
            }
        }
        assertTrue(named.size() > 200, named.size() + " names");
        List<String> bad = new ArrayList<>();
        named.forEach((id, where) -> {
            if (id.startsWith("SFX_Rpg_")) {
                if (!ours.has(id)) bad.add(where + " " + id + ": tools/sfx_rpg.py does not make it");
            } else if (!game.has(id)) bad.add(where + " " + id + ": the game has no such sound");
            else {
                JsonArray g = game.getAsJsonArray(id);
                if (g.get(4).getAsInt() != 0) bad.add(where + " " + id + ": goes round for ever");
                else if (g.get(0).isJsonNull() || g.get(3).isJsonNull()) bad.add(where + " " + id + ": nobody measured it");
                else if (g.get(3).getAsInt() > ANY) bad.add(where + " " + id + ": " + g.get(3) + " ms long");
                else if (!LIST.getAsJsonObject("borrowed").has(id)) bad.add(where + " " + id + ": not in the list (python3 tools/sfx_rpg.py events)");
            }
        });
        for (Map.Entry<String, JsonElement> e : ours.entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            if (o.get("group").getAsString().equals("way")) {
                long over = o.get("ms").getAsInt() - AGAIN.get(e.getKey());
                if (over < 400 || over > 3700) bad.add(e.getKey() + ": " + o.get("ms") + " ms, played again after " + AGAIN.get(e.getKey()));
                continue;
            }
            Integer most = LASTS.get(o.get("group").getAsString());
            if (most == null || o.get("ms").getAsInt() > most) bad.add(e.getKey() + ": " + o.get("ms") + " ms in the group " + o.get("group") + ", which has " + most);
        }
        for (String file : List.of("clips.json", "heroes.json")) cries(Look.json("rpg/" + file), file, bad);
        JsonObject moments = Look.json("rpg/moments.json"), scenes = moments.getAsJsonObject("scenes");
        List<JsonObject> tables = new ArrayList<>(List.of(moments.getAsJsonObject("sounds")));
        for (Map.Entry<String, JsonElement> e : moments.getAsJsonObject("bosses").entrySet())
            if (e.getValue().isJsonObject() && e.getValue().getAsJsonObject().has("sounds")) tables.add(e.getValue().getAsJsonObject().getAsJsonObject("sounds"));
        for (Map.Entry<String, JsonElement> e : scenes.entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            int length = e.getValue().getAsJsonObject().get("length").getAsInt();
            for (JsonElement x : e.getValue().getAsJsonObject().getAsJsonArray("beats")) {
                JsonObject b = x.getAsJsonObject();
                if (!b.get("do").getAsString().equals("sound")) continue;
                for (JsonObject t : tables) {
                    if (!t.has(b.get("as").getAsString())) continue;
                    SoundBook.Known k = BOOK.known(t.get(b.get("as").getAsString()).getAsString());
                    if (b.get("at").getAsInt() + k.ms() > length + SCENE_TAIL) bad.add(e.getKey() + ": its " + b.get("as") + " goes on " + (b.get("at").getAsInt() + k.ms() - length) + " ms after it");
                }
            }
        }
        assertEquals(List.of(), bad);
        assertEquals(1, game.getAsJsonArray("SFX_Skeleton_Alerted").get(4).getAsInt(), "the archer's endless wind-up of 0.5.7 is known for what it is");
    }

    /** How long a scene's sound may ring on into the fight after it, ms. */
    private static final int SCENE_TAIL = 2600;

    private static void cries(JsonElement e, String where, List<String> bad) {
        if (e.isJsonArray()) for (JsonElement x : e.getAsJsonArray()) cries(x, where, bad);
        if (!e.isJsonObject()) return;
        for (Map.Entry<String, JsonElement> x : e.getAsJsonObject().entrySet()) {
            if (x.getKey().equals("sounds") && x.getValue().isJsonObject()) {
                for (Map.Entry<String, JsonElement> s : x.getValue().getAsJsonObject().entrySet()) {
                    SoundBook.Known k = BOOK.known(s.getValue().getAsString());
                    int most = CRIES.getOrDefault(s.getKey(), 3500);
                    if (k == null || k.ms() > most) bad.add(where + " " + s + ": " + (k == null ? "in no list" : k.ms() + " ms, a " + s.getKey() + " has " + most));
                }
            } else cries(x.getValue(), where + "/" + x.getKey(), bad);
        }
    }

    /** One word of look.json brings back what was heard before; so does a server that has not taken our events in. */
    @Test
    void oneSwitchBringsTheSoundsOfBeforeBack() {
        assertTrue(LOOK.ours(), "look.json, sounds.ours");
        assertEquals("SFX_Rpg_Fire_Land_Light", LOOK.sound("hit", "fire"));
        Look before = Look.load();
        before.look.getAsJsonObject("sounds").addProperty("ours", false);
        assertFalse(before.ours());
        Look refused = Look.load();
        refused.before();
        for (Look l : List.of(before, refused)) {
            assertEquals("SFX_Staff_Flame_Fireball_Impact", l.sound("hit", "fire"));
            assertEquals("SFX_Mace_T1_Impact", l.sound("hit", "plain"));
            assertEquals("SFX_Fireball_Miss", l.sound("miss", null));
            assertEquals("SFX_Daggers_T1_Slash_Impact", l.landSound("Rpg_Prop_Claw_Swipe"));
            assertEquals(0.7f, l.volume("hit-heavy"));
            assertNull(l.sound("hole", null), "an evolution's own word was silent before");
        }
        for (Map.Entry<String, JsonElement> e : LOOK.look.getAsJsonObject("soundsBefore").entrySet()) assertFalse(e.getValue().toString().contains("SFX_Rpg_"), "none of ours is among the ones from before: " + e.getKey());
    }

    /** A blow that kills, a critical and a miss cannot be taken for one another with closed eyes: one is deep and long, one bright, one neither and has no beginning. */
    @Test
    void aKillACriticalAndAMissAreThreeDifferentThings() {
        JsonObject files = LIST.getAsJsonObject("files");
        for (Map.Entry<String, JsonElement> e : files.entrySet()) {
            String family = e.getKey().replaceAll("_\\d+$", "");
            if (!Set.of("Kill", "Crit", "Miss").contains(family)) continue;
            JsonObject f = e.getValue().getAsJsonObject();
            JsonArray b = f.getAsJsonArray("bands");
            double deep = b.get(0).getAsDouble(), bright = b.get(3).getAsDouble() + b.get(4).getAsDouble();
            switch (family) {
                case "Kill" -> assertTrue(deep > 40 && bright < 10 && f.get("gone").getAsInt() >= 200, e.toString());
                case "Crit" -> assertTrue(bright > 40 && deep < 25 && f.get("top").getAsDouble() < 12, e.toString());
                default -> assertTrue(deep < 5 && f.get("top").getAsDouble() >= 40, e.toString());
            }
        }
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

    // ---- what is seen is heard

    private static void has(List<String> bad, String table, String key, String... does) {
        for (String d : does) if (BOOK.known(BOOK.event(table, key, d)) == null) bad.add(table + ": " + key + (d == null ? "" : " " + d));
    }

    private static List<String> props(JsonElement e) {
        List<String> out = new ArrayList<>();
        if (e.isJsonObject()) for (Map.Entry<String, JsonElement> x : e.getAsJsonObject().entrySet()) {
            if (!x.getKey().equals("about")) out.addAll(props(x.getValue()));
        }
        else if (e.isJsonPrimitive() && !e.getAsString().equals(Look.NOTHING)) out.add(e.getAsString());
        return out;
    }

    /** Whatever a fight shows of a blow, a gift, a mend, a wave, a great move, a shield, a body that gathers or flies or breaks up: the table that goes by it names its sound. */
    @Test
    void whatIsSeenHasItsSound() {
        JsonObject look = LOOK.look, effects = look.getAsJsonObject("effects"), tricks = Look.json("rpg/tricks.json"), worn = Look.json("rpg/worn.json");
        List<String> bad = new ArrayList<>();
        for (String p : props(look.get("lands"))) has(bad, "landings", p, "light", "heavy");
        for (String p : props(effects.get("land"))) has(bad, "landings", p, "light", "heavy");
        for (String p : props(effects.get("aid"))) has(bad, "pictures", p, (String) null);
        for (String p : props(effects.get("gives"))) has(bad, "pictures", p, (String) null);
        for (String p : List.of(effects.get("heal").getAsString(), effects.get("guard").getAsString())) has(bad, "pictures", p, (String) null);
        for (String p : props(look.get("under"))) has(bad, "ground", p, (String) null);
        for (Map.Entry<String, JsonElement> e : look.getAsJsonObject("casts").entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            JsonObject c = e.getValue().getAsJsonObject();
            for (String role : List.of("gathers", "flies", "lobs")) {
                if (!c.has(role) || c.get(role).getAsString().equals(Look.NOTHING)) continue;
                String body = c.get(role).getAsString();
                if (!role.equals("gathers")) has(bad, "casts", body, "fly");
                else if (BOOK.gathers(body, 400) == null) bad.add("casts: " + body + " gathers");
            }
        }
        for (String p : props(effects.get("gather"))) if (BOOK.gathers(p, 400) == null) bad.add("casts: " + p + " gathers");
        for (Map.Entry<String, JsonElement> e : tricks.getAsJsonObject("great").entrySet()) {
            if (e.getValue().isJsonArray()) for (JsonElement x : e.getValue().getAsJsonArray()) has(bad, "great", x.getAsJsonObject().get("prop").getAsString(), (String) null);
        }
        for (String w : LOOK.waves().looks().keySet()) if (BOOK.event("waves", w, "row") == null && BOOK.event("waves", w, "once") == null) bad.add("waves: " + w);
        for (String g : Look.json("rpg/waves.json").getAsJsonObject("gone").keySet()) if (!g.equals("about")) has(bad, "goes", g, (String) null);
        for (String s : props(worn.get("shields"))) has(bad, "shields", s, "up", "hit", "cracks", "broken", "off");
        assertEquals(List.of(), bad, "seen, and not heard");
    }

    /** What is in a hand is whole in the moment it is let go of, whatever the wind-up is long: it neither begins before it nor is cut off by the flight; and a longer one is lower. */
    @Test
    void whatGathersIsWholeAsItIsLetGoOf() {
        Set<String> bodies = new TreeSet<>(BOOK.keys("casts"));
        int n = 0;
        for (String body : bodies) {
            if (BOOK.gathers(body, 400) == null) continue;
            n++;
            double last = 9;
            boolean slow = BOOK.event("casts", body, "gather") == null;                  // only ever wound up slowly
            for (int ms : new int[]{300, 360, 400, 500, 650, 800, 900, 1000, 1200, 1400}) {
                if (slow && ms < 900) continue;
                SoundBook.Gather g = BOOK.gathers(body, ms);
                assertTrue(g.before() <= ms + SoundBook.OVER || ms < 320, body + ": a wind-up of " + ms + " ms is given " + g.before());
                assertTrue(g.part().pitch() >= 0.88 && g.part().pitch() <= 1.34, body + " " + g);
                assertTrue(g.before() >= Math.min(ms, 400) * 0.72, body + ": of " + ms + " ms only the last " + g.before() + " are heard");
                last = g.part().pitch();
            }
            assertTrue(last < 1.01, body + ": the longest wind-up is played high");
        }
        assertTrue(n >= 25, n + " bodies gather");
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
                                int kept = SoundSheet.kept(c.word);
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
                                if (x.at - BOOK.lead(s.event()) < act.start - SoundSheet.LATE) late++;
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

    // ---- the sheet: a whole fight in time

    /** One segment of a fight with its sounds, and who is asked for an order after it (null: nobody, the fight is over). */
    private record Played(Segment seg, List<SoundSheet.Note> notes, Unit asks) { }

    /** Who is who in a fight of the rules alone: no person stands for a hero, and a cry is the one clips.json has. */
    static SoundSheet.Ask ask(List<Unit> party) {
        return new SoundSheet.Ask() {
            @Override
            public SoundBook.Make make(Unit u, String move) {
                return BOOK.make(null, u == null ? null : u.name, move);
            }

            @Override
            public String voice(Unit u, String beat) {
                Look.UnitLook l = u == null ? null : LOOK.unit(u.name);
                return l == null ? null : l.sounds().get(beat);
            }

            @Override
            public int seat(Unit u) {
                return party.indexOf(u);
            }

            @Override
            public String sound(String role, String key) {
                return LOOK.sound(role, key);
            }

            @Override
            public Look look() {
                return LOOK;
            }
        };
    }

    private static final RulesData DATA = RulesData.defaults();
    private static final Actions ACTIONS = Actions.defaults();

    private static List<Played> play(String kind, int stageNo, long seed) {
        Rules k = rules(kind);
        Stage st = Run.plan(k).get(stageNo - 1);
        Rng rng = new Rng(seed);
        var heroes = Parties.heroes(DATA, kind);
        List<Unit> party = Run.party(k, heroes, Parties.allies(DATA, kind), st.level);
        StagePlayer stage = new StagePlayer(k, ACTIONS, null);
        Fight fight = new Fight(k, DATA, party, Run.encounter(k, DATA, st, rng, heroes.size()), rng, new Supplies(4), stage);
        stage.watch(fight.party, fight.foes);
        SimPlayer player = new SimPlayer(k, DATA);
        SoundSheet sheet = new SoundSheet(BOOK, ask(party));
        List<Played> out = new ArrayList<>();
        while (true) {
            Unit u = fight.advance();
            Segment seg = stage.take();
            out.add(new Played(seg, sheet.write(seg), u));
            if (u == null) return out;
            Plays.answer(fight, player, u);
        }
    }

    /** What holds for every segment's sounds, whatever happens in it. */
    private static void holds(String where, List<SoundSheet.Note> notes, Map<String, Integer> heard) {
        int last = 0;
        double loud = BOOK.level("loud");
        for (int i = 0; i < notes.size(); i++) {
            SoundSheet.Note n = notes.get(i);
            String at = where + " " + n;
            assertTrue(n.at() >= last, at + " is out of order");
            last = n.at();
            assertNotNull(BOOK.known(n.part().event()), at + ": in no list");
            assertTrue(n.part().volume() > 0.01 && n.part().volume() <= 1 && n.part().pitch() >= 0.5 && n.part().pitch() <= 2, at);
            heard.merge(n.part().event(), 1, Integer::sum);
            int loudly = 0, cries = 0;
            Set<String> who = new TreeSet<>();
            for (int j = i; j < notes.size() && notes.get(j).at() < n.at() + SoundSheet.WINDOW; j++) {
                SoundSheet.Note o = notes.get(j);
                if (BOOK.heard(o.part()) >= loud) {
                    loudly++;
                    who.add(o.why() + " " + o.part().event());
                }
                if (o.why().startsWith("voice ")) cries++;
            }
            assertTrue(loudly <= SoundSheet.LOUD, where + " at " + n.at() + ": " + loudly + " loud ones begin at once: " + who);
            assertTrue(cries <= SoundSheet.CRIES, where + " at " + n.at() + ": " + cries + " cry at once");
        }
    }

    /** Of all that begins within a tenth of a second no more than three are loud, over whole fights of every party, the bosses' among them. */
    @Test
    void noMoreThanThreeLoudSoundsBeginAtOnce() {
        List<String> kinds = new ArrayList<>(Parties.names());
        kinds.add("Ranger/Bear+Wolf+Owl");
        kinds.add("Tank+Warrior+Ranger+Healer");
        Map<String, Integer> heard = new TreeMap<>();
        int notes = 0, segments = 0, scenes = 0, turned = 0;
        double ms = 0, top = -99;
        String loudest = "";
        for (String kind : kinds) {
            for (int stageNo : new int[]{1, 5, 9, 14, 18, 23, 27}) {
                for (long seed = 1; seed <= 2; seed++) {
                    for (Played p : play(kind, stageNo, seed)) {
                        String where = kind + " " + stageNo + "/" + seed;
                        holds(where, p.notes(), heard);
                        segments++;
                        notes += p.notes().size();
                        ms += p.seg().length;
                        for (int i = 0; i < p.notes().size(); i++) {
                            SoundSheet.Note n = p.notes().get(i);
                            if (n.scene()) scenes++;
                            if (Math.abs(BOOK.heard(n.part()) - BOOK.level("under")) < 0.01) turned++;
                            List<SoundBook.Part> at = new ArrayList<>();
                            for (int j = i; j < p.notes().size() && p.notes().get(j).at() < n.at() + SoundSheet.WINDOW; j++) at.add(p.notes().get(j).part());
                            double sum = BOOK.sum(at);
                            if (sum > top) {
                                top = sum;
                                loudest = where + " at " + n.at() + ": " + at;
                            }
                        }
                    }
                }
            }
        }
        System.out.printf("the sheet: %d sounds in %d segments, %.1f a second, %d turned down under the loud ones, %d of scenes; the most at once %.1f LUFS (%s)%n", notes, segments, notes / (ms / 1000), turned, scenes, top, loudest);
        assertTrue(scenes > 0, "no boss had his moment");
        assertTrue(top < -15, "too much at once: " + top + " LUFS, " + loudest);
    }

    /** A fight of a room of the lands, or a film, as the sheet writes it: held to what holds for every sheet; what gathers is whole as it is let go of. Returns how many a second. */
    private static void heard(String where, SoundSheet sheet, Segment seg, Map<String, Integer> heard, int[] sums) {
        List<SoundSheet.Note> notes = sheet.write(seg);
        holds(where, notes, heard);
        sums[0] += notes.size();
        sums[1] += seg.length;
        for (int i = 0; i < notes.size(); i++) {
            SoundSheet.Note n = notes.get(i);
            List<SoundBook.Part> at = new ArrayList<>();
            for (int j = i; j < notes.size() && notes.get(j).at() < n.at() + SoundSheet.WINDOW; j++) at.add(notes.get(j).part());
            assertTrue(BOOK.sum(at) < -14.5, where + " at " + n.at() + ": " + BOOK.sum(at) + " LUFS begin at once: " + at);
            double whole = n.at() + BOOK.known(n.part().event()).go() / n.part().pitch();
            if (n.why().equals("die in the air")) {
                int lands = -1;
                for (int j = i; j < notes.size() && lands < 0; j++) if (notes.get(j).why().equals("die lands")) lands = notes.get(j).at();
                assertTrue(lands >= 0 && Math.abs(lands - whole) <= 12, where + ": a die in the air from " + n.at() + " to " + whole + " lands at " + lands);
            }
            if (!n.why().startsWith("gathers ")) continue;
            int go = -1;
            for (Cue c : seg.cues) if (c.at > n.at() && c.kind == Cue.Kind.SOUND && (c.what.equals("travel") || c.what.equals("hit") || c.what.equals("miss"))) {
                go = c.at;
                break;
            }
            sums[2]++;
            if (go >= 0 && Math.abs(go - whole) > SoundBook.OVER + 5) sums[3]++;
        }
    }

    /** The rooms of the five lands with everything a run gives a band, and every film of an evolution and of a creature's trick: every sound a fight has is heard in them, and none of it is too much at once. */
    @Test
    void theLandsAndTheFilmsAreHeardAndNothingIsNeverHeard() {
        Map<String, Integer> heard = new TreeMap<>();
        int[] sums = new int[4];
        Rules k = Rules.play();
        k.lay("foes");
        for (String kind : new String[]{"coop", "Tank+Warrior+Ranger+Healer", "Tank+Skald+Mage+Healer"}) {          // the last with nothing but what they set out with, so that the enemies come to their great moves
            if (kind.contains("Ranger")) k.set("RANGER", 1);
            if (kind.contains("Skald")) {
                k = Rules.play();
                k.lay("foes");
                k.set("GROWTH", 0);
                k.set("SKALD", 1);
            }
            for (dev.fragment.rpg.rules.foes.Foes.Room r : k.foes().rooms()) {
                for (long seed = 1; seed <= 2; seed++) {
                    Stage st = null;
                    for (Stage s : Run.plan(k)) if (s.act == r.land() && s.pos == (r.day().equals("mini") ? k.MINI_AT : r.day().equals("boss") ? k.BOSS_AT : 2 * Integer.parseInt(r.day()) - 1 + (r.day().equals("3") ? 1 : 0))) st = s;
                    List<Unit> party = Run.party(k, Parties.heroes(DATA, kind), Parties.allies(DATA, kind), st.level);
                    for (Unit p : party) if (p.hero && !kind.contains("Skald")) dev.fragment.rpg.rules.growth.Grown.put(k, DATA.growth(), p, null);
                    StagePlayer stage = new StagePlayer(k, ACTIONS, new StagePlayer.Options());
                    Fight f = new Fight(k, DATA, party, dev.fragment.rpg.rules.foes.Foes.stand(k, DATA, r.foes(), st, 4), new Rng(seed), new Supplies(3), stage);
                    stage.watch(f.party, f.foes);
                    SimPlayer player = new SimPlayer(k, DATA);
                    SoundSheet sheet = new SoundSheet(BOOK, ask(party));
                    while (true) {
                        Unit u = f.advance();
                        heard("room " + r.id() + ", " + kind + ", seed " + seed, sheet, stage.take(), heard, sums);
                        if (u == null) break;
                        Plays.answer(f, player, u);
                    }
                }
            }
        }
        int rooms = sums[0];
        k = Rules.play();
        k.lay("foes");
        for (String file : new String[]{null, dev.fragment.rpg.stage.Takes.FOES}) {
            for (var t : (file == null ? dev.fragment.rpg.stage.Takes.load() : dev.fragment.rpg.stage.Takes.load(file)).all()) {
                List<Unit> party = Battle.castOf(k, DATA, t, false), foes = Battle.castOf(k, DATA, t, true);
                SoundSheet sheet = new SoundSheet(BOOK, ask(party));
                for (Segment s : t.segments(party, foes, false)) heard("film " + t.form(), sheet, s, heard, sums);
            }
        }
        List<String> never = new ArrayList<>();
        for (String id : BOOK.order()) if (Set.of("hits", "die", "spells", "status", "shields", "casts", "flights", "landings", "ground", "mends", "gifts", "waves", "great").contains(BOOK.known(id).group()) && !heard.containsKey(id)) never.add(id.substring(8));
        System.out.printf("the lands and the films: %d sounds (%d of them in the rooms), %.1f a second; %d gatherings, %d of them not whole as they are let go of; never heard: %s%n", sums[0], rooms, sums[0] / (sums[1] / 1000.0), sums[2], sums[3], never);
        assertTrue(sums[3] <= sums[2] / 50, sums[3] + " of " + sums[2] + " gatherings are not whole as they are let go of");
        assertTrue(never.size() < 40, never.size() + ": " + never);
    }

    /** Where the fight knows how a wave runs, each of its rows is heard once, however many cells stand side by side in it, and a quick wave is no louder than a slow one. */
    @Test
    void aWaveIsHeardRowByRow() {
        Rules k = Rules.play();
        k.lay("foes");
        int waves = 0;
        for (int gap : new int[]{60, 75, 120, 240}) {
            double[] loud = {0};
            int rows = Math.min(SoundSheet.ROWS, 600 / gap + 1);
            for (var t : dev.fragment.rpg.stage.Takes.load().all()) {
                List<Unit> party = Battle.castOf(k, DATA, t, false), foes = Battle.castOf(k, DATA, t, true);
                SoundSheet.Ask plain = ask(party);
                SoundSheet sheet = new SoundSheet(BOOK, new SoundSheet.Ask() {
                    @Override public SoundBook.Make make(Unit u, String move) { return plain.make(u, move); }
                    @Override public String voice(Unit u, String beat) { return null; }
                    @Override public int seat(Unit u) { return plain.seat(u); }
                    @Override public String sound(String role, String key) { return plain.sound(role, key); }
                    @Override public Look look() { return LOOK; }
                    @Override public List<Integer> rows(Segment seg, Cue wave) {
                        List<Integer> cells = new ArrayList<>();
                        for (int i = 0; i <= 600 / gap; i++) for (int side = 2; side >= 0; side--) cells.add(i * gap + 7 * side);
                        return cells;
                    }
                });
                for (Segment s : t.segments(party, foes, false)) {
                    List<SoundSheet.Note> run = sheet.write(s).stream().filter(n -> n.why().startsWith("wave ") && n.why().contains(" row ")).toList();
                    if (run.isEmpty()) continue;
                    waves++;
                    int first = run.stream().filter(n -> n.why().endsWith(" row 0")).toList().size();
                    assertEquals(first * rows, run.size(), t.form() + ", rows " + gap + " ms apart: " + run);
                    loud[0] = Math.max(loud[0], run.stream().mapToDouble(n -> BOOK.heard(n.part()) + 10 * Math.log10(SoundSheet.APIECE / (double) gap)).max().orElse(-99));
                    assertTrue(run.stream().allMatch(n -> BOOK.heard(n.part()) + 10 * Math.log10(SoundSheet.APIECE / (double) gap) < -28.5), t.form() + ": louder than a graze: " + run);
                }
            }
        }
        assertTrue(waves >= 8, waves + " waves");
    }

    /** Every evolution whose row names a sound of its own is heard as it, in the film of it; and every word is an event. */
    @Test
    void theEvolutionsAreHeardAsWhatTheyDo() throws IOException {
        JsonObject forms = parse(Path.of("src/main/resources/rpg/forms.json")).getAsJsonObject("forms");
        Set<String> all = new TreeSet<>();
        Map<String, Integer> heard = new TreeMap<>();
        dev.fragment.rpg.stage.Takes takes = dev.fragment.rpg.stage.Takes.load();
        int own = 0;
        for (Map.Entry<String, JsonElement> e : forms.entrySet()) {
            if (!e.getValue().isJsonObject()) continue;
            Set<String> words = new TreeSet<>();
            Matcher m = Pattern.compile("\"do\":\"sound\",[^}]*?\"look\":\"([a-z ]+)\"").matcher(e.getValue().toString());
            while (m.find()) words.add(m.group(1));
            for (String w : words) assertNotNull(BOOK.known(BOOK.event("forms", w, null)), e.getKey() + ": no sound is called \"" + w + "\"");
            all.addAll(words);
            Set<String> said = new TreeSet<>();
            for (var t : takes.find(e.getKey())) {
                List<Unit> party = new ArrayList<>(), foes = new ArrayList<>();
                Rules k = rules("Ranger");
                for (String p : t.party()) party.add(Unit.hero(k, DATA.hero(p), 9));
                Stage st = Run.plan(k).get(8);
                for (int i = 0; i < t.foes().length(); i++) foes.add(Unit.enemy(k, DATA.enemy("Trork Warrior"), st, k.NORMAL, false, 4));
                SoundSheet sheet = new SoundSheet(BOOK, ask(party));
                for (Segment s : t.segments(party, foes, false)) {
                    List<SoundSheet.Note> notes = sheet.write(s);
                    holds(e.getKey(), notes, heard);
                    for (SoundSheet.Note n : notes) if (n.why().startsWith("form ")) said.add(n.why().substring(5));
                }
            }
            if (words.isEmpty()) continue;
            own++;
            words.retainAll(said);
            assertFalse(words.isEmpty(), e.getKey() + " is never heard as itself in its film");
        }
        System.out.println(own + " evolutions have sounds of their own, " + all.size() + " words: " + all);
        assertTrue(own >= 40 && all.size() <= 27, own + " " + all);
        Set<String> table = new TreeSet<>(BOOK.keys("forms"));
        assertEquals(all, table, "a word no evolution uses, or one without its sound");
    }

    /**
     * A whole fight to listen to outside the game: of a few that are won inside two minutes and have a kill, a critical, a miss, a
     * 20 and a mending in them, the one in which the most is heard, with the player's own choices between the turns.
     * -Dsounds.fight=file writes it for tools/sfx_mix.py.
     */
    @Test
    void aWholeFightToListenTo() throws IOException {
        JsonObject best = null;
        int most = 0;
        Set<String> all = new TreeSet<>();
        for (int stageNo : new int[]{4, 5, 7, 8}) {
            for (long seed = 1; seed <= 8; seed++) {
                String kind = "Mage+Warrior+Healer+Tank";
                JsonArray out = new JsonArray();
                Set<String> has = new TreeSet<>();
                int t = 400;
                for (Played p : play(kind, stageNo, seed)) {
                    for (SoundSheet.Note n : p.notes()) {
                        note(out, t + n.at(), n.part(), n.why());
                        has.add(n.part().event().substring(8));
                    }
                    t += p.seg().length;
                    if (p.asks() == null) continue;
                    note(out, t + 420, BOOK.role(LOOK.sound("raise", null), "raise", 1), "a move is picked up");
                    note(out, t + 900, BOOK.role(LOOK.sound("choose", null), "choose", 1), "the order is given");
                    t += 1000;
                }
                all.addAll(has);
                if (t > 117_000 || t < 45_000 || has.size() <= most || !has.containsAll(List.of("Kill", "Crit", "Miss", "Die_Twenty", "Mend", "Fly_Fire", "Victory_Small"))) continue;
                most = has.size();
                best = new JsonObject();
                best.addProperty("fight", kind + ", stage " + stageNo + ", seed " + seed);
                best.addProperty("ms", t + 2500);
                best.add("notes", out);
            }
        }
        assertNotNull(best, "no fight of these has all of it: " + all);
        System.out.println("a fight to listen to: " + best.get("fight") + ": " + best.get("ms").getAsInt() / 1000 + " s, " + best.getAsJsonArray("notes").size() + " sounds, " + most + " events");
        String to = System.getProperty("sounds.fight");
        if (to != null) Files.writeString(Path.of(to), best.toString());
    }

    private static void note(JsonArray out, int at, SoundBook.Part p, String why) {
        JsonObject o = new JsonObject();
        o.addProperty("at", at);
        o.addProperty("event", p.event());
        o.addProperty("volume", p.volume());
        o.addProperty("pitch", p.pitch());
        o.addProperty("why", why);
        out.add(o);
    }

    /**
     * Each of the eight great ones falls with sounds of its own, made for its picture (moments.json, the scene its table names falls): none of them is another's,
     * each is as loud as it was made, all are begun by the scene, so that a click ends what has not begun; no body thuds down while it still stands there; and it
     * cries out where its scene says so and nowhere else.
     */
    @Test
    void eachOfTheGreatOnesFallsInItsOwnWay() {
        Rules k = Rules.play();
        k.lay("foes");
        dev.fragment.rpg.stage.Moments moments = dev.fragment.rpg.stage.Moments.defaults();
        Map<String, String> whose = new TreeMap<>();
        int bosses = 0;
        for (Map.Entry<String, dev.fragment.rpg.stage.Moments.Star> star : moments.stars().entrySet()) {
            String scene = star.getValue().scenes().get("falls");
            if (scene == null) continue;
            bosses++;
            Stage st = null;
            for (Stage s : Run.plan(k)) if (s.act == 1 && (s.kind == Stage.Kind.BOSS || st == null)) st = s;
            List<Unit> party = new ArrayList<>();
            for (String c : List.of("Tank", "Warrior", "Mage", "Healer")) party.add(Unit.hero(k, DATA.hero(c), 9));
            List<Unit> foes = dev.fragment.rpg.rules.foes.Foes.stand(k, DATA, List.of(star.getKey()), st, 4);
            StagePlayer stage = new StagePlayer(k, ACTIONS, new StagePlayer.Options());
            stage.watch(party, foes);
            SoundSheet sheet = new SoundSheet(BOOK, ask(party));
            int own = 0;
            for (Segment seg : stage.reel(List.of("falls"))) {
                for (SoundSheet.Note n : sheet.write(seg)) {
                    String e = n.part().event();
                    assertFalse(n.why().startsWith("a body on the ground"), star.getKey() + " thuds down at " + n.at() + " while it stands");
                    assertFalse(n.why().startsWith("voice down"), star.getKey() + " cries " + e + ", which its scene does not say");
                    if (!e.startsWith("SFX_Rpg_Falls_")) continue;
                    own++;
                    assertTrue(n.scene(), e);
                    assertEquals(1f, n.part().volume(), 1e-6, star.getKey() + ": " + e + " is not as loud as it was made");
                    String was = whose.put(e, star.getKey());
                    assertTrue(was == null || was.equals(star.getKey()), e + " is " + was + "'s and " + star.getKey() + "'s");
                }
            }
            assertTrue(own >= 3, star.getKey() + " falls with " + own + " sounds of its own");
        }
        assertEquals(8, bosses);
        for (String e : BOOK.order()) if (e.startsWith("SFX_Rpg_Falls_")) assertTrue(whose.containsKey(e), e + " is in nobody's fall");
    }

    /** Everybody of the band has a voice as far from the next one's as one hears, and a small note of his own before what he says, one of the five all of ours stand on. */
    @Test
    void everybodyIsToldApartByEar() {
        Map<Double, String> voices = new TreeMap<>();
        Set<Integer> notes = Set.of(0, 3, 5, 7, 10);
        int n = 0;
        for (JsonElement c : Look.json("rpg/heroes.json").getAsJsonObject("heroes").asMap().values()) {
            for (JsonElement p : c.getAsJsonObject().getAsJsonArray("people")) {
                String who = p.getAsJsonObject().get("name").getAsString();
                n++;
                double tone = BOOK.tone(who, "nobody");
                assertTrue(tone != 0 && Math.abs(tone) <= 5, who + " cries at " + tone);
                assertNull(voices.put(tone, who), who + " cries as somebody else does");
                assertTrue(BOOK.keys("speaks").contains(who), who + " speaks without a note");
                assertTrue(notes.contains(Math.floorMod((int) BOOK.speaks(who), 12)), who + " speaks at " + BOOK.speaks(who));
            }
        }
        assertEquals(10, n);
        double last = -99;
        for (double t : voices.keySet()) {
            assertTrue(t - last >= 0.5, "two voices half a tone apart: " + voices);
            last = t;
        }
        SoundBook.Part p = SoundBook.tuned(new SoundBook.Part("x", 1f, 1f), 12);
        assertEquals(2f, p.pitch(), 1e-6);
    }

    /** What is small and what lies on the ground is heard too: every row of those tables names a look that is there and a sound of ours; and so does each piece of what a won fight gives. */
    @Test
    void whatIsSmallIsHeard() {
        for (String m : BOOK.keys("motes")) {
            assertTrue(Look.json("rpg/motes.json").getAsJsonObject("motes").has(m), "no mote " + m);
            assertNotNull(BOOK.known(BOOK.event("motes", m, null)), m);
        }
        for (String g : BOOK.keys("lays")) {
            assertTrue(Look.json("rpg/ground.json").getAsJsonObject("looks").has(g), "no ground " + g);
            assertNotNull(BOOK.known(BOOK.event("lays", g, null)), g);
        }
        for (String s : BOOK.keys("shots")) {
            assertNotNull(dev.fragment.rpg.stage.Forms.defaults().shot(s), "nothing flies as " + s);
            assertNotNull(BOOK.known(BOOK.event("shots", s, null)), s);
        }
        for (var bit : dev.fragment.rpg.stage.Spoils.of(30, 2, 2, 2, true, 4)) assertNotNull(BOOK.known(LOOK.sound("spoils", bit.piece())), bit.piece());
        for (String role : List.of("says", "wayCalls", "wayOpens", "noticed", "spark")) assertNotNull(BOOK.known(LOOK.sound(role, null)), role);
        assertNotNull(BOOK.known(LOOK.sound("spoils", "burst")));
    }

    /** The camp's fire: not heard from far off, then louder with every step toward it; the night is the journey's; and what is won has its sound. */
    @Test
    void theWayOnFootIsHeard() {
        assertEquals(0, SoundWalk.loud(SoundWalk.FAR));
        assertEquals(0, SoundWalk.loud(500));
        double last = 0;
        for (double d = SoundWalk.FAR - 1; d >= SoundWalk.NEAR; d--) {
            assertTrue(SoundWalk.loud(d) > last, "no louder at " + d);
            last = SoundWalk.loud(d);
        }
        assertEquals(1, SoundWalk.loud(SoundWalk.NEAR), 1e-9);
        assertEquals(1, SoundWalk.loud(0), 1e-9);
        assertEquals(-SoundWalk.FADES / 2, 20 * Math.log10(SoundWalk.loud((SoundWalk.FAR + SoundWalk.NEAR) / 2)), 0.01, "half way it is half as many dB down");
        assertTrue(SoundWalk.dark(22) && SoundWalk.dark(3) && !SoundWalk.dark(12) && !SoundWalk.dark(Double.NaN), "the land's own hour is the game's to sound like");
        for (String role : List.of("open", "close", "raise", "choose", "no", "move", "deal", "take", "coin", "find", "level", "mend", "found", "mapOpens", "mapStone", "mapFolds", "wayLifts", "won", "evolution", "power", "guard", "tooth", "gate", "fireWakes", "lamp")) assertNotNull(BOOK.known(LOOK.sound(role, null)), role);
        assertEquals(List.of(0.0, 3.0, 5.0), java.util.Arrays.stream(BOOK.steps("road")).boxed().limit(3).toList(), "the stones of the map's road climb the notes of the rest");
        for (String table : List.of("won", "evolution", "enters")) for (String k : BOOK.keys(table)) assertNotNull(BOOK.known(LOOK.sound(table, k)), table + " " + k);
        for (String k : BOOK.keys("pieces")) {
            String e = BOOK.event("pieces", k, null);
            assertNotNull(BOOK.known(e.startsWith("=") ? LOOK.sound("won", e.substring(1)) : e), "pieces " + k);
        }
        for (dev.fragment.rpg.rules.Journey.Task t : dev.fragment.rpg.rules.Journey.Task.values()) assertNotNull(BOOK.known(LOOK.sound("stations", t.word)), t.word);
        for (var w : dev.fragment.rpg.rules.Journey.What.values()) {
            String is = SoundWalk.gain(new dev.fragment.rpg.rules.Journey.Change(w, -1, 1, 3));
            if (is != null) assertNotNull(LOOK.sound(is, null), w + " sounds like " + is);
            assertNull(SoundWalk.gain(new dev.fragment.rpg.rules.Journey.Change(w, -1, 3, 1)), "a loss is not rung for");
        }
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
        assertEquals(17, SoundSheet.kept("17 \u00b7 needs 6"));
        assertEquals(20, SoundSheet.kept("8/20 keeps 20 \u00b7 needs 11"));
        assertEquals(18, SoundSheet.kept("8/18 keeps 18 flipped \u00b7 needs 6"));
        assertEquals(14, SoundSheet.kept("Refrain 14 \u00b7 needs 11"));
        assertEquals(1, SoundSheet.kept("1"));
        assertEquals(0, SoundSheet.kept(null));
        assertEquals(1f, BOOK.seat(0));
        assertEquals(Math.pow(2, 7 / 12.0), BOOK.seat(3), 1e-6);
        assertNotNull(BOOK.known(BOOK.die("land").event()));
        assertNull(BOOK.die("nothing"));
        assertFalse(BOOK.known("SFX_Rpg_Turn").lufs() > -30, "the turn's note is quiet");
    }
}
