package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.growth.Scenes;
import dev.fragment.rpg.stage.Casts;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.EvolvedTest;
import dev.fragment.rpg.stage.Extras;
import dev.fragment.rpg.stage.Forms;
import dev.fragment.rpg.stage.Rehearsal;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.*;

/**
 * What is gathered in a hand and what flies from it (Dec 24; stage/Casts, design/render/casts6.py): that the pack has all of it, that it is one
 * body from the hand to the mark, there for the whole wind-up and gone after, and that no move of anybody's still shows a thing of the game's.
 */
class CastsTest {
    private static final Look LOOK = Look.load();
    private static final RulesData DATA = RulesData.defaults();
    private static final Path PROPS = Path.of("assets", "Common", "Items", "FragmentRPG", "Props"), MODELS = Path.of("assets", "Server", "Models");

    private static JsonObject read(Path p) throws IOException {
        return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
    }

    private static JsonObject look() throws IOException {
        return read(Path.of("src", "main", "resources", "rpg", "look.json"));
    }

    private static Board board(List<Unit> party, List<Unit> foes) {
        Rules k = Rules.play();
        k.lay("foes");
        for (String c : List.of("Tank", "Mage", "Ranger", "Healer")) party.add(Unit.hero(k, DATA.hero(c), 8));
        dev.fragment.rpg.rules.Stage st = null;
        for (dev.fragment.rpg.rules.Stage s : dev.fragment.rpg.rules.Run.plan(k)) if (st == null && s.act == 1) st = s;
        foes.addAll(Foes.stand(k, DATA, List.of("Trork Warrior", "Wolf", "Trork Sentry"), st, 4));
        return new Board(LOOK, party, foes, false);
    }

    @Test
    void everyOneIsInThePackWithTheClipsItIsSaidToHave() throws IOException {
        assertTrue(Casts.looks().size() >= 26, "bodies: " + Casts.looks().size());
        for (Casts.Look l : Casts.looks().values()) {
            String name = l.model().substring("Rpg_".length());
            assertTrue(Files.exists(PROPS.resolve(name + ".blockymodel")) && Files.exists(PROPS.resolve(name + "_Texture.png")), name + " has no model");
            JsonObject sets = read(MODELS.resolve(l.model() + ".json")).getAsJsonObject("AnimationSets");
            Set<String> clips = new LinkedHashSet<>();
            for (int g : l.grows()) {
                clips.add("G" + g);
                if (l.stays()) clips.add("S" + g);
            }
            if (l.flies()) clips.add("Fly");
            if (l.goes() > 0) clips.add("Go");
            if (l.falls() > 0) clips.add("Fall");
            assertFalse(clips.isEmpty(), name + " does nothing");
            for (String c : clips) {
                assertTrue(sets.has(c), l.model() + " names no clip " + c);
                double ms = read(PROPS.resolve("Animations").resolve(name).resolve(c + ".blockyanim")).get("duration").getAsInt() * 1000 / 60.0;
                if (c.matches("[GS]\\d+")) assertTrue(ms >= Integer.parseInt(c.substring(1)) + 300, name + " " + c + " is over before its bolt can be late: " + ms);
                if (c.equals("Go")) assertEquals(l.goes(), ms, 20, name + ": how long it goes out");
                if (c.equals("Fall")) assertEquals(l.falls() + l.lies(), ms, 20, name + ": how long it falls and lies");
            }
            // it waits under the floor until a clip lifts it: nothing of it is seen before that
            JsonObject root = read(PROPS.resolve(name + ".blockymodel")).getAsJsonArray("nodes").get(0).getAsJsonObject();
            assertTrue(root.toString().contains("\"Lift\""), name + " would be seen before its clip starts");
        }
    }

    @Test
    void whatLookJsonNamesGathersFliesAndFalls() throws IOException {
        JsonObject casts = look().getAsJsonObject("casts");
        int rows = 0;
        for (String key : casts.keySet()) {
            if (key.equals("about")) continue;
            JsonObject row = casts.getAsJsonObject(key);
            rows++;
            for (String what : row.keySet()) {
                String id = row.get(what).getAsString();
                if ((what.equals("gathers") || what.equals("flies")) && id.equals(Casts.NONE)) continue;
                Casts.Look l = Casts.look(id);
                assertNotNull(l, key + " names " + id + ", which is not in rpg/casts.json");
                assertTrue(switch (what) {
                    case "gathers" -> l.grows().length > 0;
                    case "flies", "lobs" -> l.flies();
                    case "falls" -> l.falls() > 0;
                    default -> false;
                }, key + ": " + id + " does not do that: " + what);
            }
        }
        assertTrue(rows >= 50, "rows: " + rows);
        for (String e : List.of("fire", "ice", "arcane", "plain", "earth", "wind", "light")) {
            Casts.Look l = Casts.look(LOOK.effect("gather", e));
            assertTrue(l != null && l.grows().length > 0, "nothing of ours gathers for " + e);
            if (!e.equals("arcane")) assertTrue(Casts.look(LOOK.flight(e)).flies(), "nothing of ours flies for " + e);
        }
    }

    /** One body, from the first frame of the wind-up to the mark: where it is held is where it leaves from. */
    @Test
    void whatFliesIsWhatWasInTheHand() {
        List<Unit> party = new ArrayList<>(), foes = new ArrayList<>();
        Board b = board(party, foes);
        for (Unit by : List.of(party.get(1), party.get(2), foes.get(1), foes.get(2))) {
            Unit to = by.side == Unit.PARTY ? foes.get(0) : party.get(0);
            for (Casts.Look l : Casts.looks().values()) {
                if (!l.flies() || l.grows().length == 0) continue;
                Casts c = new Casts();
                assertTrue(c.gather(by, l.model(), to, true, 400, 1000));
                List<Extras.Shown> first = c.shown(1000, b), last = c.shown(1399, b);
                assertEquals(1, first.size(), l.model());
                assertEquals(1, last.size(), l.model() + " is one thing, not many");
                assertEquals("G400", last.get(0).clip());
                assertTrue(c.fly(by, to, l.model(), 300, 1400, b));
                Extras.Shown gone = c.shown(1400, b).get(0), half = c.shown(1550, b).get(0), there = c.shown(1700, b).get(0);
                assertSame(first.get(0).key(), gone.key(), l.model() + ": another body flies than the one that was gathered");
                assertEquals("Fly", gone.clip());
                double[] a = last.get(0).at(), z = gone.at(), end = b.middle(to);
                assertTrue(Math.abs(a[0] - z[0]) + Math.abs(a[1] - z[1]) + Math.abs(a[2] - z[2]) < 0.05, l.model() + " jumps as it leaves");
                // (where somebody stands before the target it lands on the side of it that faces the eye, Stage.path)
                double aside = there.at()[1] - end[1];
                assertTrue(Math.abs(there.at()[0] - end[0]) < 0.05 && aside > -0.05 && aside < 0.05 + 0.9 * b.box(to).halfWide() && Math.abs(there.at()[2] - end[2]) < 0.05, l.model() + " does not arrive");
                assertTrue(Math.abs(half.at()[0] - z[0]) > 1, "it is on its way");
                assertTrue(c.shown(2000, b).isEmpty(), l.model() + " is still there");
            }
        }
    }

    /** What nobody lets go of goes out in the hand, and is gone. */
    @Test
    void aGatheringThatNothingFollowsGoesOut() {
        List<Unit> party = new ArrayList<>(), foes = new ArrayList<>();
        Board b = board(party, foes);
        for (Casts.Look l : Casts.looks().values()) {
            if (l.grows().length == 0) continue;
            for (int ms : new int[]{250, 300, 500, 900, 1400}) {
                Casts c = new Casts();
                c.gather(party.get(1), l.model(), null, false, ms, 0);
                assertTrue(c.shown(ms - 1, b).get(0).clip().startsWith(l.stays() ? "S" : "G"), l.model());
                List<Extras.Shown> after = c.shown(ms + 10, b);
                assertEquals(l.goes() > 0 ? 1 : 0, after.size(), l.model());
                if (l.goes() > 0) assertEquals("Go", after.get(0).clip());
                assertTrue(c.shown(ms + l.goes() + 20, b).isEmpty(), l.model() + " never ends");
            }
        }
        Casts c = new Casts();
        assertFalse(c.gather(party.get(1), Casts.NONE, null, false, 300, 0));
        assertTrue(c.falls(foes.get(0), "Rpg_Cast_Rain", 900, 500));
        assertTrue(c.shown(550, b).isEmpty(), "it is not in the air yet");
        assertEquals("Fall", c.shown(700, b).get(0).clip());
        assertTrue(c.shown(1900, b).isEmpty(), "arrows that fell are taken away");
        // a bomb goes over their heads into the middle of those it is for, the same body that was lit
        Unit by = foes.get(2);
        c.gather(by, "Rpg_Cast_Bomb", null, true, 400, 0);
        Object lit = c.shown(399, b).get(0).key();
        assertTrue(c.lobs(by, List.of(party.get(0), party.get(1)), "Rpg_Cast_Bomb", 400, 400, b));
        double[] from = c.shown(400, b).get(0).at(), top = c.shown(600, b).get(0).at(), end = c.shown(800, b).get(0).at();
        assertSame(lit, c.shown(800, b).get(0).key());
        assertTrue(top[2] > from[2] + 0.8, "it is not thrown high: " + top[2]);
        assertEquals((b.feet(party.get(0))[0] + b.feet(party.get(1))[0]) / 2, end[0], 0.05);
        assertTrue(c.shown(1100, b).isEmpty());
    }

    /** What a form sends off is what is held for it, and the same body. */
    @Test
    void aFormsShotIsHeldBeforeItFlies() {
        Forms forms = Forms.defaults();
        for (String word : List.of("arrow", "burning arrow", "frosted arrow", "copper arrow", "lit arrow", "flint arrow", "void arrow", "long shaft", "fireball", "bomb")) {
            Casts.Look l = Casts.look(forms.shot(word).model());
            assertTrue(l != null && l.flies() && l.grows().length > 0, word + " is not held before it flies");
            assertEquals("Fly", forms.shot(word).clip(), word);
        }
        Map<String, String> what = Map.of("Stormshaft", "Rpg_Cast_Arrow_Storm", "Skewer", "Rpg_Cast_Arrow_Long", "Night Watch", "Rpg_Cast_Arrow_Light");
        for (Map.Entry<String, String> e : what.entrySet()) {
            boolean[] seen = {false};
            scenes(e.getKey(), (step, seg) -> {
                for (Cue c : seg.cues) {
                    if (c.kind != Cue.Kind.EFFECT || !c.what.equals("gather") || seg.action(c.at) == null) continue;
                    Casts.Held h = Casts.held(seg, c, "x", "x", null, forms);
                    seen[0] |= e.getValue().equals(h.model()) && h.will() && (h.to() != null || e.getKey().equals("Night Watch"));        // (that one goes up)
                }
            });
            assertTrue(seen[0], e.getKey() + " never holds " + e.getValue());
        }
        Set<String> colours = new TreeSet<>();
        scenes("Borrowed Fire", (step, seg) -> {
            Set<String> now = new TreeSet<>();
            for (Cue c : seg.cues) if (c.kind == Cue.Kind.SHOT) now.add(c.text);
            assertTrue(now.size() <= 1, "arrows of more than one colour at once: " + now);
            colours.addAll(now);
        });
        assertTrue(colours.containsAll(Set.of("arrow", "burning arrow")) && colours.size() >= 3, "borrowed: " + colours);
    }

    private static void scenes(String form, java.util.function.BiConsumer<String, dev.fragment.rpg.stage.Segment> heard) {
        String id = Rehearsal.forms(DATA).stream().filter(f -> f.id.equals(form)).findFirst().orElseThrow().id;
        for (Scenes.One o : Scenes.all()) if (o.forms().size() == 1 && o.cards().isEmpty() && o.forms().iterator().next().equals(id)) EvolvedTest.play(o, null, f -> { }, heard);
    }

    /** The Rodeo ends on the shoulders of whoever it struck, and he is there for half a second; then he is home, on the ground. */
    @Test
    void theRodeoEndsOnTheShoulders() {
        String id = Rehearsal.forms(DATA).stream().filter(f -> f.id.equals("Rodeo")).findFirst().orElseThrow().id;
        int rides = 0;
        for (Scenes.One o : Scenes.all()) {
            if (o.forms().size() != 1 || !o.cards().isEmpty() || !o.forms().iterator().next().equals(id)) continue;
            Board[] board = {null};
            int[] up = {0, 0};
            EvolvedTest.play(o, null, f -> board[0] = new Board(LOOK, f.party, f.foes, false), (step, seg) -> {
                Cue leap = seg.cues.stream().filter(c -> c.kind == Cue.Kind.MOVE && c.what.equals("mounts")).findFirst().orElse(null);
                board[0].begin(seg);
                if (leap == null) {
                    board[0].to(seg.length, null);
                    return;
                }
                long t0 = board[0].now;
                double sits = Forms.defaults().perch(leap.other.name, board[0].box(leap.other))[2];
                board[0].to(seg.length, b -> {
                    double[] me = b.feet(leap.unit), him = b.feet(leap.other);
                    if (me == null || him == null || b.now - t0 < leap.at + leap.lasts) return;
                    if (me[2] > sits - 0.05 && Math.hypot(me[0] - him[0], me[1] - him[1]) < 0.9) up[0] += Board.TICK;
                });
                if (Math.abs(board[0].feet(leap.unit)[2]) < 0.05) up[1]++;
            });
            if (up[1] == 0) continue;
            rides++;
            assertTrue(up[0] >= 450, "on the shoulders for " + up[0] + " ms");
        }
        assertTrue(rides > 0, "nobody was ridden");
    }

    /** The Coiled Blow waits on one knee: the loop is taken up as it is laid, and let go of before the blow. */
    @Test
    void theCoiledBlowWaitsOnOneKnee() {
        int[] knelt = {0, 0};
        scenes("Coiled Blow", (step, seg) -> {
            for (Cue c : seg.cues) {
                if (c.kind != Cue.Kind.CLIP) continue;
                if (c.what.equals("kneel")) knelt[0]++;
                if (c.what.equals("attack") && knelt[0] > 0) knelt[1]++;
            }
        });
        assertTrue(knelt[0] > 0 && knelt[1] > 0, "down on one knee " + knelt[0] + " times, up again for the blow " + knelt[1]);
    }

    /** Every trophy the rules know is a thing of its own that flies to his hand. */
    @Test
    void everyTrophyIsAThingOfItsOwn() throws IOException {
        JsonObject motes = read(Path.of("src", "main", "resources", "rpg", "motes.json")).getAsJsonObject("motes");
        List<Forms.Line> lines = Forms.defaults().rows().stream().filter(r -> !r.told("TROPHY").isEmpty()).findFirst().orElseThrow().told("TROPHY");
        Set<String> looks = new TreeSet<>();
        int trophies = 0;
        for (var e : read(Path.of("src", "main", "resources", "rpg", "growth.json")).getAsJsonArray("trophies")) {
            String name = e.getAsJsonObject().get("name").getAsString();
            Forms.Line l = lines.stream().filter(x -> x.does().equals("mote") && name.equals(x.kin())).findFirst().orElse(null);
            assertNotNull(l, "nothing flies for " + name);
            assertTrue(motes.has(l.look()), l.look() + " is no mote");
            looks.add(l.look());
            trophies++;
        }
        assertEquals(trophies, looks.size(), "two trophies look alike");
    }
}
