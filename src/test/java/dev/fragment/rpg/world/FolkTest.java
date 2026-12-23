package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.foot.Folks;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;

/**
 * Who stands at the stops of the road (rpg/folk.json): every event has its row and every answer something it makes of them; every
 * clip is one their body has, as long as the row says; the pack holds a model, a role and every piece for each; they stand on
 * ground, in no block and in nobody, in every land; and they see him come, heed him, take the answer and wait on.
 */
class FolkTest {
    private static JsonObject json(String p) {
        try {
            return JsonParser.parseString(Files.readString(Path.of(p))).getAsJsonObject();
        } catch (IOException e) {
            throw new AssertionError(p + ": " + e, e);
        }
    }

    private static final Folks BOOK = Folks.load();
    private static final JsonObject DATA = json("src/main/resources/rpg/folk.json"), CREATURES = json("src/test/resources/folk_creatures.json"), TIMES = json("src/main/resources/rpg/clip_times.json").getAsJsonObject("clips"),
            HERO = json("src/main/resources/rpg/heroes.json").getAsJsonObject("model").getAsJsonObject("sets"), SET = json("assets/Server/Item/Animations/FragmentRPG/Rpg_Folk.json").getAsJsonObject("Animations");

    // ---- whom, and what the answers make of them

    @Test
    void everyEventHasItsRowAndEveryAnswerItsEnd() {
        Set<String> want = new LinkedHashSet<>(List.of("trader", "shrine", "camp")), have = new LinkedHashSet<>();
        List<String> wrong = new ArrayList<>();
        for (JsonElement x : json("src/main/resources/rpg/events.json").getAsJsonArray("events")) {
            JsonObject e = x.getAsJsonObject();
            String key = "event " + e.get("id").getAsString();
            want.add(key);
            Folks.Stop s = BOOK.stop("event", e.get("id").getAsString());
            if (s == null || !s.key().equals(key)) {
                wrong.add(key + " has no row");
                continue;
            }
            if (s.rows().isEmpty()) {
                assertNotNull(s.nobody(), key + " says why nobody stands there");
                continue;
            }
            Set<String> ids = new LinkedHashSet<>();
            for (JsonElement y : e.getAsJsonArray("answers")) {
                JsonObject a = y.getAsJsonObject();
                String id = a.get("id").getAsString();
                ids.add(id);
                List<String> ends = s.ends().get(id);
                if (ends == null) wrong.add(key + ": nobody hears " + id);
                else if (!ends.isEmpty() && ends.size() != (a.has("check") ? 4 : 1)) wrong.add(key + ": " + id + " has " + ends.size() + " ends");
                for (String d : a.has("check") ? Folks.DEGREES : List.of("")) {
                    String m = s.mood(id, d.isEmpty() ? null : d);
                    if (!m.isEmpty() && s.rows().stream().noneMatch(r -> r.of(m) != null)) wrong.add(key + ": nobody can be " + m);
                }
            }
            if (!ids.containsAll(s.ends().keySet())) wrong.add(key + " hears answers nobody gives: " + s.ends().keySet());
        }
        for (Folks.Stop s : BOOK.stops()) {
            have.add(s.key());
            for (Folks.Row r : s.rows()) {
                assertNotNull(BOOK.body(r.who()), s.key() + ": " + r.who());
                for (Folks.Beat b : s.beats()) assertTrue(b.row() < s.rows().size() && b.at() + b.step().ms() <= s.every(), s.key() + ": a beat at " + b.at());
            }
        }
        assertEquals(want, have);
        assertEquals(List.of(), wrong);
    }

    @Test
    void whoeverIsAskedIsWhoTheSceneIsAbout() {
        for (Folks.Stop s : BOOK.stops()) {
            if (s.rows().isEmpty()) continue;
            assertTrue(s.rows().stream().anyMatch(r -> r.of("ask") != null && r.of("near") != null && !r.turns().equals("none")), s.key() + ": somebody looks up and at him");
        }
    }

    // ---- the clips

    /** How long a clip is, ms, whether it goes on by itself, or null for one that only has a name; a message where the body has not got it. */
    private static Object length(Folks.Body b, String clip) {
        int c = clip.indexOf(':');
        if (c > 0 && clip.startsWith("Rpg_Folk:")) {
            JsonObject a = SET.getAsJsonObject(clip.substring(c + 1));
            if (a == null) return "is not in our set";
            JsonObject f = json("assets/Common/" + a.get("ThirdPerson").getAsString());
            return new int[]{Math.round(f.get("duration").getAsInt() * 1000 / 60f), a.get("Looping").getAsBoolean() ? 1 : 0};
        }
        JsonObject of = DATA.getAsJsonObject(b.person() ? "people" : "creatures").getAsJsonObject(b.who());
        if (c < 0 && of.has("ours")  && !b.person()) {
            Path p = Path.of("assets/Common/NPC/FragmentRPG/Folk/Clips/" + b.who() + "_" + clip + ".blockyanim");
            if (!Files.exists(p)) return "has no file " + p;
            JsonObject f = json(p.toString());
            return new int[]{Math.round(f.get("duration").getAsInt() * 1000 / 60f), f.get("holdLastKeyframe").getAsBoolean() ? 0 : 1};
        }
        if (c > 0 || b.person()) {
            JsonObject t = TIMES.getAsJsonObject(c > 0 ? clip : "Player/" + clip);
            if (t == null || c < 0 && !HERO.has(clip)) return "was never measured";
            return new int[]{t.get("ms").getAsInt(), t.has("loops") ? 1 : 0};
        }
        JsonObject m = CREATURES.getAsJsonObject(of.get("model").getAsString());
        if (!m.has(clip)) return "is no clip of " + of.get("model").getAsString();
        return m.get(clip).isJsonNull() ? null : new int[]{m.getAsJsonObject(clip).get("ms").getAsInt(), m.getAsJsonObject(clip).has("once") ? 0 : 1};
    }

    private static List<Folks.Step> every(Folks.Stop s, int row) {
        List<Folks.Step> out = new ArrayList<>(s.rows().get(row).stir());
        for (List<Folks.Step> l : s.rows().get(row).does().values()) out.addAll(l);
        for (Folks.Beat b : s.beats()) if (b.row() == row) out.add(b.step());
        return out;
    }

    @Test
    void everyClipIsOneThatBodyHasAndLastsAsLongAsItSays() {
        List<String> wrong = new ArrayList<>();
        int seen = 0;
        for (Folks.Stop s : BOOK.stops()) {
            for (int i = 0; i < s.rows().size(); i++) {
                Folks.Row r = s.rows().get(i);
                for (Folks.Step q : every(s, i)) {
                    if (q.clip() == null) continue;
                    seen++;
                    String at = s.key() + ", " + r.who() + ": " + q.clip();
                    Object l = length(BOOK.body(r.who()), q.clip());
                    if (l instanceof String why) wrong.add(at + " " + why);
                    else if (l instanceof int[] t) {
                        if (q.is() == Folks.Do.LOOP && t[1] == 0) wrong.add(at + " does not go on by itself");
                        if (q.is() == Folks.Do.CLIP && t[1] == 0 && Math.abs(q.ms() - t[0]) > 20) wrong.add(at + " takes " + t[0] + " ms, not " + q.ms());
                        if (q.is() == Folks.Do.CLIP && t[1] == 1 && Math.abs(q.ms() - Math.round(q.ms() / (double) t[0]) * t[0]) > 20) wrong.add(at + " is cut in the middle: " + t[0] + " ms a turn, " + q.ms());
                    }
                }
                List<Folks.Step> wait = r.of("wait");
                if (wait != null) assertTrue(wait.getLast().is() == Folks.Do.LOOP, s.key() + ": " + r.who() + " waits for as long as it takes");
            }
        }
        assertTrue(seen > 100, "clips " + seen);
        assertEquals(List.of(), wrong);
    }

    @Test
    void whatIsHeardLiesInItsClipAndIsASoundOfOurs() {
        Set<String> played = new LinkedHashSet<>();
        List<String> wrong = new ArrayList<>();
        for (Folks.Stop s : BOOK.stops()) {
            for (int i = 0; i < s.rows().size(); i++) {
                String who = s.rows().get(i).who();
                for (Folks.Step q : every(s, i)) {
                    List<Folks.Heard> l = BOOK.heard(who, q.clip());
                    if (l.isEmpty()) continue;
                    String at = q.clip().contains(":") ? q.clip() : who + ":" + q.clip();
                    played.add(at);
                    int[] t = (int[]) length(BOOK.body(who), q.clip());
                    for (Folks.Heard h : l) {
                        if (h.at() < 0 || h.at() >= t[0]) wrong.add(at + " is over at " + t[0] + ", and is heard at " + h.at());
                        if (Math.abs(h.every() - (t[1] == 1 ? t[0] : 0)) > 20) wrong.add(at + " goes round in " + t[0] + ", and is heard every " + h.every());
                        if (!(h.loud() > 0 && h.loud() <= 1)) wrong.add(at + " is as loud as " + h.loud());
                        if (!Files.exists(Path.of("assets/Server/Audio/SoundEvents/FragmentRPG/" + h.sound() + ".json"))) wrong.add(at + ": no sound of ours " + h.sound());
                    }
                }
            }
        }
        assertEquals(new java.util.TreeSet<>(BOOK.heard().keySet()), new java.util.TreeSet<>(played), "every one of them is played somewhere");
        assertEquals(List.of(), wrong);
    }

    // ---- the pack

    @Test
    void thePackHoldsWhatTheFileSays() {
        JsonObject theirs = json("tools/heroes_wardrobe.json").getAsJsonObject("pieces"), mine = json("tools/folk_wardrobe.json").getAsJsonObject("pieces");
        Set<String> known = new LinkedHashSet<>();
        for (JsonObject w : List.of(theirs, mine)) for (String k : w.keySet()) if (w.getAsJsonObject(k).has("Model")) known.add(w.getAsJsonObject(k).get("Model").getAsString() + " " + w.getAsJsonObject(k).get("Texture").getAsString());
        for (Folks.Body b : BOOK.bodies()) {
            JsonObject role = json("assets/Server/NPC/Roles/FragmentRPG/Folk/" + b.role() + ".json"), of = DATA.getAsJsonObject(b.person() ? "people" : "creatures").getAsJsonObject(b.who());
            assertEquals("Generic", role.get("Type").getAsString());
            assertEquals("Ignore", role.get("DefaultPlayerAttitude").getAsString(), b.who() + " is peaceful");
            assertEquals("[{}]", role.get("Instructions").toString(), b.who() + " has no mind of its own");
            String wears = role.get("Appearance").getAsString();
            if (!b.person() && of.has("model")) {
                assertEquals(of.get("model").getAsString(), wears);
                continue;
            }
            assertEquals(b.role(), wears);
            JsonObject model = json("assets/Server/Models/FragmentRPG/Folk/" + b.role() + ".json");
            List<JsonObject> files = new ArrayList<>(List.of(model));
            if (model.has("DefaultAttachments")) for (JsonElement a : model.getAsJsonArray("DefaultAttachments")) files.add(a.getAsJsonObject());
            for (JsonObject f : files) {
                String m = f.get("Model").getAsString(), t = f.get("Texture").getAsString();
                for (String x : List.of(m, t)) if (x.contains("FragmentRPG/")) assertTrue(Files.exists(Path.of("assets/Common/" + x)), b.who() + ": " + x);
                if (!m.contains("FragmentRPG/") && !t.contains("FragmentRPG/")) assertTrue(known.contains(m + " " + t), b.who() + " wears " + m + " " + t + ", which nobody has read");
            }
            if (b.person()) {
                assertEquals("Rpg_Hero", model.get("Parent").getAsString(), "with the clips of talk and rest");
                assertEquals(of.has("scale") ? of.get("scale").getAsDouble() : 1, model.get("MinScale").getAsDouble());
                JsonArray ours = of.getAsJsonArray("ours");
                assertTrue(files.size() > 5 && ours != null && !ours.isEmpty(), b.who() + " has something of their own");
            }
            if (of.has("right")) {
                JsonObject item = json("assets/Server/Item/Items/FragmentRPG/Folk/" + of.get("right").getAsString() + ".json");
                assertEquals(of.get("right").getAsString(), role.getAsJsonArray("HotbarItems").get(0).getAsString());
                assertTrue(Files.exists(Path.of("assets/Common/" + item.get("Model").getAsString())) && Files.exists(Path.of("assets/Common/" + item.get("Texture").getAsString())), item.toString());
                assertFalse(item.has("Interactions") || item.has("Parent"), "it is held, and does nothing");
            }
        }
        for (Map.Entry<String, JsonElement> e : SET.entrySet()) assertTrue(Files.exists(Path.of("assets/Common/" + e.getValue().getAsJsonObject().get("ThirdPerson").getAsString())), e.getKey());
    }

    // ---- where they stand

    static Stream<String> lands() {
        List<String> out = new ArrayList<>(List.of("by hand 3"));
        for (String l : Paper.kept()) if (System.getProperty("fragment.lands.all") != null || List.of("woods-21", "steppe-22", "stones-21").contains(l)) out.add(l);
        return out.stream();
    }

    private static boolean solid(Paper p, int x, int y, int z) {
        int id = p.b.id(x, y, z);
        return id > 0 && (p.b.kind(id) & Blocks.BODY) != 0;
    }

    /** The ground under a place, looked for from a little above it, as Feet.floor does; NaN for none. */
    private static double floor(Paper p, double x, double y, double z) {
        int bx = (int) Math.floor(x), bz = (int) Math.floor(z);
        for (int by = (int) Math.floor(y + 2); by >= (int) Math.floor(y - 3) - 1; by--) if (solid(p, bx, by, bz) && !solid(p, bx, by + 1, bz) && !solid(p, bx, by + 2, bz)) return by + 1;
        return Double.NaN;
    }

    @ParameterizedTest
    @MethodSource("lands")
    void everybodyStandsOnGroundInNoBlockAndInNobody(String land) {
        Paper p = LandOnPaperTest.land(land);
        List<String> wrong = new ArrayList<>();
        List<Integer> free = new ArrayList<>();
        for (int i = 1; i < p.t.stops.size() - 1; i++) if (!Trail.CAMPS.contains(i) && !Trail.FORKS.contains(i)) free.add(i);
        int stood = 0;
        for (Folks.Stop s : BOOK.stops()) {
            if (s.rows().isEmpty()) continue;
            String[] k = s.key().split(" ");
            for (int i : s.key().equals("camp") ? Trail.CAMPS : List.of(free.getFirst(), free.get(free.size() / 2), free.getLast())) {
                Object[] bare = p.b.now();
                Standing st = new Standing(p.b, p.b, p.t, p.def, p.seed, i, k[0], k.length > 1 ? k[1] : null, null, true);
                while (st.step()) { }
                Site site = st.done(p.lights, List.of());
                LandMap.Spot m = p.t.stops.get(i);
                Vector3d middle = new Vector3d(m.x() + 0.5, m.y() + 1, m.z() + 0.5);
                List<double[]> here = new ArrayList<>();
                for (Folks.Row r : s.rows()) {
                    String at = s.key() + " at " + i + ", " + r.who() + ": ";
                    double[] q = Folk.place(r, site, middle);
                    if (q == null) {
                        if (s.key().equals("camp") && PlacePlan.of(p.def.key(), "camp", null) == null) continue;       // a land whose camp is not drawn has no chair for him
                        wrong.add(at + "the site has no spot " + r.at());
                        continue;
                    }
                    stood++;
                    double y = r.on() ? q[1] : floor(p, q[0], q[1], q[2]);
                    int x = (int) Math.floor(q[0]), z = (int) Math.floor(q[2]), by = (int) Math.floor(y + 0.01);
                    if (Double.isNaN(y) || !solid(p, x, by - 1, z)) wrong.add(at + "no ground");
                    else if (Math.abs(y - middle.y) > 1.01 && !s.key().equals("camp")) wrong.add(at + "stands " + (y - middle.y) + " off the level");
                    else if (!r.on() && (solid(p, x, by, z) || solid(p, x, by + 1, z))) wrong.add(at + "stands in " + p.b.called(p.b.id(x, solid(p, x, by, z) ? by : by + 1, z)));
                    if (Math.hypot(q[0] - middle.x, q[2] - middle.z) > p.t.half(i)) wrong.add(at + "stands off the clearing");
                    for (double[] o : here) if (Math.hypot(o[0] - q[0], o[1] - q[2]) < 0.9 && !List.of("Dice", "Rope").contains(r.who())) wrong.add(at + "stands in somebody");
                    here.add(new double[]{q[0], q[2]});
                    for (Folks.Step to : every(s, s.rows().indexOf(r))) {
                        if (to.is() != Folks.Do.TO) continue;
                        double tx = middle.x + to.ahead(), tz = middle.z + to.right(), ty = floor(p, tx, middle.y, tz);
                        if (Double.isNaN(ty) || Math.abs(ty - middle.y) > 1.01) wrong.add(at + "goes to where nobody can stand: " + ty);
                    }
                }
                Site was = site;
                assertNotNull(was);
                p.b.back(bare);
                st.after();
            }
        }
        assertTrue(stood > 40, "stood " + stood);
        assertEquals(List.of(), wrong, land);
    }

    @Test
    void theyLookTheWayTheirRowSays() {
        Site s = new Site("event", "x", new Vector3d(), 0, List.of(), Map.of("speaker", new Spot("speaker", new Vector3d(10, 5, 20), (float) (Math.PI / 2), 2, null)), Map.of(), List.of(), List.of(), new Vector3d(), 0);
        Folks.Row owl = BOOK.stop("event", "owl").rows().getFirst();
        double[] q = Folk.place(owl, s, new Vector3d(100, 60, 200));
        assertEquals(101, q[0], 1e-9, "ahead is east");
        assertEquals(195, q[2], 1e-9, "right is south");
        assertEquals(Math.PI, q[3], 1e-9, "it looks south");
        double[] c = Folk.place(BOOK.stop("event", "cart").rows().getFirst(), s, new Vector3d(100, 60, 200));
        assertEquals(10, c[0], 1e-9, "at the spot itself");
        assertEquals(Math.PI / 2, c[3], 1e-6, "and its way");
    }

    // ---- what they do

    private static Folks.Doing doing(String kind, String id, int row) {
        return new Folks.Doing(BOOK.stop(kind, id).rows().get(row), 0, () -> 0.5);
    }

    @Test
    void theySeeHimComeHeedHimTakeTheAnswerAndWaitOn() {
        Folks.Doing d = doing("event", "cart", 0);
        assertEquals("Rpg_Folk:Push", d.step().clip(), "he shoves his cart");
        assertTrue(d.fresh());
        assertFalse(d.fresh(), "a step begins once");
        d.sees(30, false, 100);
        assertEquals("wait", d.mood());
        d.sees(12, false, 200);
        assertEquals("near", d.mood());
        assertEquals("Rpg_Folk:Wave", d.step().clip());
        assertTrue(d.heeds() && d.fresh());
        d.tick(2200);
        d.tick(2400);
        assertEquals(null, d.step(), "he has waved and stands");
        assertTrue(d.heeds(), "his eyes on him");
        d.sees(7, true, 2500);
        assertEquals("HeroTalk", d.step().clip());
        d.ends("angry", 3000);
        assertEquals("Rpg_Folk:Sigh", d.step().clip());
        d.sees(7, false, 3100);
        assertEquals("angry", d.mood(), "a mood is seen through");
        d.tick(5300);
        assertEquals(Folks.Do.FACE, d.step().is());
        d.tick(5301);
        assertEquals("Rpg_Folk:Push", d.step().clip(), "and back to the cart");
        d.tick(60000);
        assertEquals("Rpg_Folk:Push", d.step().clip(), "for good");
    }

    @Test
    void whoLeavesIsGoneAndWhoIsNotAskedSleepsOn() {
        Folks.Doing first = doing("event", "den", 1), second = doing("event", "den", 2);
        for (Folks.Doing d : List.of(first, second)) {
            d.sees(6, true, 100);
            assertEquals("Sleep", d.step().clip(), "a wolf is not asked");
            d.ends("one", 200);
        }
        assertEquals("Sleep", second.step().clip(), "only one wakes");
        first.tick(1200);
        first.tick(2201);
        assertEquals(Folks.Do.ROAD, first.step().is(), "and is off ahead");
        assertFalse(first.left());
        first.done(5000);
        assertTrue(first.left());
        Folks.Doing hand = doing("event", "bones", 0);
        hand.ends("gone", 0);
        hand.tick(700);
        assertEquals(Folks.Do.GONE, hand.step().is());
        hand.tick(701);
        assertTrue(hand.left(), "back under the heap");
    }

    @Test
    void whatTheyDoMeanwhileStopsWhenHeComes() {
        Folks.Doing d = doing("event", "dicers", 0);
        d.fresh();
        d.beat(BOOK.stop("event", "dicers").beats().getFirst().step(), 1000);
        assertEquals("Item:Throw", d.step().clip());
        assertTrue(d.fresh());
        d.tick(1416);
        assertEquals("Kneel", d.step().clip(), "he has thrown");
        assertTrue(d.fresh(), "and squats again");
        d.sees(10, false, 1500);
        String was = d.step().clip();
        d.beat(BOOK.stop("event", "dicers").beats().getFirst().step(), 1600);
        assertEquals(was, d.step().clip(), "nobody plays on while he is looked at");
        Folks.Doing frog = doing("event", "pot", 0);
        assertEquals(null, frog.step());
        frog.tick(8000);
        assertEquals("Croak", frog.step().clip(), "now and then");
        frog.tick(10001);
        assertEquals(null, frog.step());
    }

    @Test
    void whoIsLeftAloneForgetsHimAndGreetsHimAgain() {
        Folks.Doing d = doing("camp", null, 0);
        d.sees(5, false, 0);
        assertEquals("near", d.mood());
        d.tick(2000);
        assertEquals("Rpg_Folk:Keep", d.step().clip(), "he has lifted his hand and looks into the fire");
        d.sees(20, false, 3000);
        d.sees(20, false, 5600);
        assertEquals("wait", d.mood());
        d.sees(5, false, 6000);
        assertEquals("wait", d.mood(), "not every time");
        d.sees(20, false, 7000);
        d.sees(20, false, 33000);
        d.sees(5, false, 34000);
        assertEquals("near", d.mood());
        d.ends("speaks", 35000);
        assertEquals("Rpg_Folk:KeepOut", d.step().clip(), "he says it with his hand");
        d.ends("", 36000);
        assertEquals("speaks", d.mood(), "an answer that means nothing to him changes nothing");
    }
}
