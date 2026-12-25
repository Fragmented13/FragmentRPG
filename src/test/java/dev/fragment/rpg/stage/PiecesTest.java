package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.growth.Growth;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** What stands in the world between the blows: rpg/pieces.json against the pack's own files, and against what asks for it. */
class PiecesTest {
    private static final Pieces P = Pieces.defaults();
    private static final Path PACK = Path.of("assets");
    /** The pack may hold a clip of sixty frames a second; the file's lengths are whole ms of it. */
    private static final double FRAME = 1000 / 60.0;

    private static JsonObject read(Path p) {
        try {
            return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
        } catch (IOException e) {
            throw new AssertionError(p + " is not in the pack", e);
        }
    }

    private static int ms(JsonObject model, String clip) {
        JsonObject sets = model.getAsJsonObject("AnimationSets");
        if (!sets.has(clip)) return 0;
        String file = sets.getAsJsonObject(clip).getAsJsonArray("Animations").get(0).getAsJsonObject().get("Animation").getAsString();
        return (int) Math.round(read(PACK.resolve("Common").resolve(file)).get("duration").getAsInt() * FRAME);
    }

    private static int nodes(JsonElement e) {
        if (e.isJsonArray()) {
            int n = 0;
            for (JsonElement x : e.getAsJsonArray()) n += nodes(x);
            return n;
        }
        JsonObject o = e.getAsJsonObject();
        return 1 + (o.has("children") ? nodes(o.getAsJsonArray("children")) : 0);
    }

    /** Every one of them is in the pack, has the clips it is stood with, and they are as long as the file says: else it would vanish before its end, or stand on in its last picture. */
    @Test
    void everyPieceIsInThePackAsLongAsTheFileSays() {
        for (Pieces.Look l : P.looks().values()) {
            JsonObject model = read(PACK.resolve("Server/Models/" + l.model() + ".json"));
            if (l.stays()) {
                assertEquals(l.on(), ms(model, "On"), 1, l.word() + ", On");
                assertEquals(l.loop(), ms(model, l.idle()), 1, l.word() + ", " + l.idle());
                assertEquals(l.off(), ms(model, l.goes()), 1, l.word() + ", " + l.goes());
                assertTrue(l.loop() > 0, l.word() + " has nothing to stand with");
            } else assertEquals(l.ms(), ms(model, "Play"), 1, l.word() + ", Play");
        }
    }

    /** Ours of the moments keep to what a model may cost, and lie nowhere the pack would not be read from. */
    @Test
    void noneIsLargerThanAModelMayBe() {
        int n = 0;
        for (Pieces.Look l : P.looks().values()) {
            if (!l.model().startsWith("Rpg_Moment_")) continue;
            JsonObject model = read(PACK.resolve("Server/Models/" + l.model() + ".json"));
            int has = nodes(read(PACK.resolve("Common").resolve(model.get("Model").getAsString())).getAsJsonArray("nodes"));
            assertTrue(has <= 64, l.word() + " has " + has + " parts");
            n++;
        }
        assertTrue(n > 70, "only " + n);
    }

    /** The scenes ask for pieces that are there, and for the trophies and weapons that take their name from who it is about. */
    @Test
    void whatAScenesStandsIsThere() {
        int n = 0;
        for (Moments.Scene s : Moments.defaults().scenes().values()) {
            for (Moments.Beat b : s.beats()) {
                if (!b.does().equals("piece")) continue;
                n++;
                String word = b.str("piece"), where = s.name() + " at " + b.at() + ": " + word;
                if (word.equals("Great_{cls}")) for (String c : List.of("Mage", "Warrior", "Healer", "Tank", "Ranger")) assertNotNull(P.look("Great_" + c), where);
                else if (word.equals("Trophy_{trophy}")) for (Moments.Star x : Moments.defaults().stars().values()) assertNotNull(P.look("Trophy_" + x.trophy()), where);
                else assertNotNull(P.look(word), where);
                if (b.str("else") != null) assertNotNull(P.look(b.str("else")), where);
                assertTrue(Set.of("it", "band", "before", "picture", "end", "other end", "hero", "each", "down", "foe").contains(b.str("where")), where + " stands nowhere: " + b.str("where"));
            }
        }
        assertTrue(n > 25, "only " + n);
    }

    /** Every evolution of the game has something to show, made of pieces that are there, on places a body has, and no two the same; and so has every class's level. */
    @Test
    void everyEvolutionShowsItself() {
        Set<String> forms = new TreeSet<>(), shows = new HashSet<>();
        for (JsonElement e : read(Path.of("src/main/resources/rpg/forms.json")).getAsJsonObject("forms").asMap().values()) assertTrue(e.isJsonObject());
        forms.addAll(read(Path.of("src/main/resources/rpg/forms.json")).getAsJsonObject("forms").keySet());
        for (Growth.Form f : Rehearsal.forms(dev.fragment.rpg.rules.RulesData.defaults())) assertTrue(forms.contains(f.id), f.id);
        for (String c : List.of("Mage", "Warrior", "Healer", "Tank", "Ranger")) forms.add("level " + c);
        assertEquals(97, forms.size());
        assertEquals(forms, new TreeSet<>(P.grows().keySet()));
        for (Map.Entry<String, List<Pieces.Show>> e : P.grows().entrySet()) {
            assertFalse(e.getValue().isEmpty(), e.getKey());
            for (Pieces.Show s : e.getValue()) {
                assertNotNull(P.look(s.piece()), e.getKey() + ": no piece " + s.piece());
                assertTrue(Pieces.on(s.where()), e.getKey() + ": no place " + s.where());
                assertTrue(s.size() > 0.05 && s.size() < 4, e.getKey() + ", " + s.piece() + ": " + s.size());
            }
            int ms = P.length(e.getKey());
            assertTrue(ms >= 1000 && ms <= 4000, e.getKey() + " takes " + ms + " ms");
            assertTrue(shows.add(e.getValue().toString()), e.getKey() + " shows what another does");
        }
    }

    /** A won journey brings home one thing somebody had lost: whichever it is, it stands before the last gate first, as it will on the shelf at home (rpg/home.json, things). */
    @Test
    void whateverIsGivenBackCanBeShown() {
        Set<String> all = read(Path.of("src/main/resources/rpg/home.json")).getAsJsonObject("things").keySet();
        assertEquals(11, all.size());
        for (String who : all) {
            Pieces.Look l = P.look("Lost_" + who);
            assertNotNull(l, "what " + who + " had lost is not there");
            assertTrue(l.stays(), who);
        }
    }

    /** What stays goes through On, Loop and Off as long as it is wanted; what happens plays once; and what was told to go sooner still comes whole. */
    @Test
    void theClipFollowsItsAge() {
        Pieces.Look st = P.look("Standard"), gl = P.look("Glory");
        assertEquals("On", st.clip(0, 5000));
        assertEquals("Loop", st.clip(st.on(), 5000));
        assertEquals("Loop", st.clip(4999, 5000));
        assertEquals("Off", st.clip(5000, 5000));
        assertNull(st.clip(5000 + st.off(), 5000));
        assertEquals(5000 + st.off(), st.lasts(5000));
        assertEquals("Off", st.clip(st.on(), 10), "it stands up before it goes");
        assertEquals(0, st.since(st.on(), 5000));
        assertEquals("Play", gl.clip(0, 0));
        assertNull(gl.clip(gl.ms(), 0));
        assertEquals(new Pieces.How(1.5, 0.25, true), Pieces.How.read(new Pieces.How(1.5, 0.25, true).write()));
        assertEquals(new Pieces.How(1, 0, false), Pieces.How.read(null));
        assertEquals(new Pieces.How(1.5, 0, true, 4.67), Pieces.How.read(new Pieces.How(1.5, 0, true, 4.67).write()));
        assertEquals(0.65, new Pieces.How(1.5, 0, false, 4.67).by(3.0355), 1e-6, "what was made for a body of 4.67 blocks, on one of 3.04");
        assertEquals(1, new Pieces.How(1.5, 0, false).by(3), 0, "made for nobody: as large as it says");
    }

    /** Beside the band as the picture has it: ahead is toward the eye, side to its right, wherever the eye stands. */
    @Test
    void aPlaceInThePictureIsWhereTheEyeSeesIt() {
        Stage.Size size = new Stage.Size(0.4, 0.4, 0.45, 1.9);
        List<Stage.Seat> band = List.of(new Stage.Seat(-3, -1, size, false), new Stage.Seat(-5, 1, size, false));
        for (double[] eye : new double[][]{{4, 3}, {-4, 9}, {-12, 0}, {-4, -7}}) {
            double[] at = Pieces.place("picture", new double[]{0, 0}, false, band, 1, 0.5, eye);
            double df = eye[0] + 4, dr = eye[1], d = Math.hypot(df, dr);
            double ahead = ((at[0] + 4) * df + at[1] * dr) / d;
            assertEquals(1, ahead, 1e-9);
            // to the right of somebody who looks from the eye to the band: (f, r) lie on the ground as (x, z) do, right is r's side as one looks along f
            double lf = -df / d, lr = -dr / d;
            assertEquals(0.5, (at[0] + 4) * -lr + at[1] * lf, 1e-9);
        }
        double[] it = Pieces.place("it", new double[]{5, 1}, true, band, 2, 0.3, new double[]{0, 9});
        assertEquals(3, it[0], 1e-9, "ahead of an enemy is toward the band");
        assertEquals(1.3, it[1], 1e-9);
    }

    /** What was won: so many pieces that each can be seen, whoever they fly to is in the band, and all of it lands. */
    @Test
    void whatWasWonFliesToTheBand() {
        for (int gold : new int[]{0, 4, 25, 180}) {
            List<Spoils.Bit> all = Spoils.of(gold, 1, 1, 1, true, 4);
            assertTrue(all.size() <= Spoils.MOST, gold + ": " + all.size());
            Set<String> words = new HashSet<>();
            for (Spoils.Bit b : all) {
                assertNotNull(P.look(b.piece()), b.piece());
                assertTrue(b.to() >= 0 && b.to() < 4, b.toString());
                words.add(b.piece());
                long end = b.start() + Spoils.RISES + Spoils.FLIES;
                double[] at = b.at(end, new double[]{0, 0, 0}, new double[]{5, 1, 2});
                assertEquals(5, at[0], 0.01);
                assertEquals(1, at[1], 0.01);
                assertNull(b.at(b.start() - 1, new double[]{0, 0, 0}, new double[]{5, 1, 2}));
            }
            assertTrue(words.contains("Loot_Bread") && words.contains("Loot_Potion"), words.toString());
        }
        assertTrue(Spoils.of(0, 0, 0, 0, false, 4).isEmpty());
    }
}
