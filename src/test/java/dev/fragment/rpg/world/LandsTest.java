package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.stage.Clips;
import dev.fragment.rpg.stage.Stage;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * The creatures of the three lands on the stage, before the rules play them: rules/content/foes.json, the model's own data,
 * says who they are, what they may show and who stands with whom; here every one of them has a body, a size, clips that
 * strike when they should, a voice, a picture for each move, and every room fits the picture.
 */
class LandsTest {
    private static final Look LOOK = Look.load();
    private static final Clips CLIPS = Clips.defaults();
    static final JsonObject FOES = read(Path.of("rules/content/foes.json"));

    private static JsonObject read(Path file) {
        try {
            return JsonParser.parseString(Files.readString(file)).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException(file.toString(), e);
        }
    }

    private static JsonObject data(String name) {
        return read(Path.of("src/main/resources/rpg/" + name));
    }

    private static List<String> strings(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        if (o.has(key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(e.getAsString());
        return out;
    }

    /** The lands' new creatures and what each may show; today's eight have their moves in the rules (creatures.json). */
    static Map<String, List<String>> creatures() {
        Map<String, List<String>> out = new LinkedHashMap<>();
        for (JsonElement e : FOES.getAsJsonArray("creatures")) {
            JsonObject c = e.getAsJsonObject();
            if (!c.has("old")) out.put(c.get("name").getAsString(), strings(c, "moves"));
        }
        return out;
    }

    /** Every move the lands bring, and its kind (attack unless it says otherwise). */
    static Map<String, String> moves() {
        Map<String, String> out = new LinkedHashMap<>();
        for (JsonElement e : FOES.getAsJsonArray("moves")) {
            JsonObject m = e.getAsJsonObject();
            out.put(m.get("id").getAsString(), m.has("kind") ? m.get("kind").getAsString() : "attack");
        }
        return out;
    }

    @Test
    void everyCreatureHasABodyASizeAndAVoice() {
        assertEquals(28, creatures().size());
        Set<String> dressed = new HashSet<>();
        for (String n : creatures().keySet()) {
            Look.UnitLook l = LOOK.unit(n);
            assertNotNull(l, "clips.json has no look for " + n);
            assertNotNull(l.role(), n + " has no role");
            assertNotSame(Look.PERSON, l.box(), n + " has no box");
            double s = l.scale() > 0 ? l.scale() : 1.2;             // as large as the game draws most of the others
            assertTrue(l.box().tall() * s > 0.4 && l.box().tall() * s < 4.6, n + " is " + l.box().tall() * s + " tall");
            assertTrue(2 * l.box().halfWide() * s < 4.8, n + " is " + 2 * l.box().halfWide() * s + " wide");
            assertTrue(l.lift() >= 0 && l.lift() < 1.5, n + " stands " + l.lift() + " over the floor");
            assertTrue(l.weight() >= 1 && l.shove() <= 1 && l.shove() >= 0.1, n + " weighs " + l.weight());
            assertTrue(l.scale() == 0 || l.model() != null, n + ": a size of our choosing needs the model named (wears)");
            for (String role : List.of("hurt", "down")) {
                assertNotNull(l.clips().get(role), n + " has no clip for " + role);
                assertNotNull(l.sounds().get(role), n + " has no sound for " + role);
            }
            // a check that names a role dresses the creature it means: no two that wear a model share one
            if (l.model() != null) {
                assertTrue(dressed.add(l.role()), n + " shares its role " + l.role() + " with another that is dressed");
                assertEquals(l, LOOK.dressed(l.role()), n);
            }
        }
    }

    /** A blow moves a heavy body less, and today's as far as it did. */
    @Test
    void aHeavyBodyGivesWayLess() {
        assertEquals(0.5, LOOK.unit("Magma Toad").shove(), 1e-9);
        assertTrue(LOOK.unit("Void Guardian").shove() < LOOK.unit("Firesteel Golem").shove() && LOOK.unit("Firesteel Golem").shove() < LOOK.unit("Goblin Mace").shove());
        assertEquals(0.1, LOOK.unit("Void Tentacle").shove(), 1e-9, "it stands in the ground");
        for (String n : List.of("Wolf", "Bear", "Skeleton Archer", "Trork Warrior", "Zombie", "Ghoul", "Trork Doctor Witch", "Aberrant Brute", "Trork Chieftain", "Goblin Scrapper", "Void Larva")) {
            assertEquals(1, LOOK.unit(n).shove(), n);
        }
    }

    /** Every blow has a clip that strikes and one that gathers, every other move something to play, and all of it is measured. */
    @Test
    void everyMoveHasAClipOfItsMakers() {
        Map<String, String> kinds = moves();
        int blows = 0;
        for (Map.Entry<String, List<String>> c : creatures().entrySet()) {
            Set<String> own = new HashSet<>(c.getValue());
            Map<String, List<String>> all = CLIPS.all(c.getKey());
            for (String key : all.keySet()) if (key.contains(".")) assertTrue(own.contains(key.substring(0, key.indexOf('.'))), c.getKey() + " has clips for " + key + ", which it never shows");
            for (String m : c.getValue()) {
                String kind = kinds.get(m);
                assertNotNull(kind, c.getKey() + " shows " + m + ", which foes.json does not have");
                List<String> strike = first(all, m, "attack", "release"), gather = first(all, m, "windup", "cast");
                if (!kind.equals("attack")) {
                    assertTrue(gather != null || strike != null, c.getKey() + " has nothing to play for " + m);
                    continue;
                }
                blows++;
                assertNotNull(strike, c.getKey() + " has no clip that strikes for " + m);
                assertNotNull(gather, c.getKey() + " has no clip that gathers for " + m);
                for (String clip : strike) {
                    Clips.Clip k = CLIPS.measured(CLIPS.key(c.getKey(), clip));
                    assertNotNull(k, clip);
                    assertTrue(k.contact() > 0 && k.contact() < k.ms(), c.getKey() + "'s " + m + ", " + clip + ": contact " + k.contact() + " of " + k.ms());
                }
            }
        }
        assertTrue(blows >= 40, "only " + blows + " blows");
        // the two of today's that gain moves
        assertTrue(CLIPS.all("Trork Doctor Witch").keySet().containsAll(List.of("Kneeling Chant.cast", "Chants On.cast", "Gets Up.cast")));
        assertTrue(CLIPS.all("Trork Chieftain").keySet().containsAll(List.of("Stays Down.cast", "Rises.cast")));
    }

    private static List<String> first(Map<String, List<String>> all, String move, String... roles) {
        for (String r : roles) if (all.containsKey(move + "." + r)) return all.get(move + "." + r);
        for (String r : roles) if (all.containsKey(r)) return all.get(r);
        return null;
    }

    /** Each move's picture is in the kit, and its shape uses a template, a reach and an element the stage knows. */
    @Test
    void everyMoveHasAPictureAndAShapeTheStageKnows() {
        JsonObject kit = data("look.json").getAsJsonObject("kit"), actions = data("actions.json"), skills = actions.getAsJsonObject("skills");
        String textures = data("kit.json").toString();
        for (Map.Entry<String, String> m : moves().entrySet()) {
            assertTrue(kit.getAsJsonObject("moves").has(m.getKey()), m.getKey() + " has no picture");
            String picture = "Skill_" + kit.getAsJsonObject("moves").get(m.getKey()).getAsString();
            assertTrue(textures.contains("\"" + picture + "\""), m.getKey() + " shows " + picture + ", which the kit does not have");
            if (!m.getValue().equals("attack")) assertTrue(skills.has(m.getKey()), m.getKey() + " is no blow and has no shape");
            if (!skills.has(m.getKey())) continue;
            JsonObject s = skills.getAsJsonObject(m.getKey());
            if (s.has("template")) assertTrue(actions.getAsJsonObject("templates").has(s.get("template").getAsString()), m.getKey() + ": " + s);
            if (s.has("reach")) assertTrue(List.of("dash", "shot", "ground", "drop", "none").contains(s.get("reach").getAsString()), m.getKey() + ": " + s);
            if (s.has("element")) assertTrue(List.of("plain", "fire", "ice", "arcane", "earth", "wind", "light").contains(s.get("element").getAsString()), m.getKey() + ": " + s);
        }
        for (String n : creatures().keySet()) {
            assertTrue(kit.getAsJsonObject("marks").has(n), n + " has no mark");
            assertTrue(textures.contains("\"Mark_" + kit.getAsJsonObject("marks").get(n).getAsString() + "\""), n);
        }
    }

    /** /rpg check 21 reel foes1, foes2, foes3 show every new creature, each with clips that are measured for its body. */
    @Test
    void theReelsShowThemAll() {
        Set<String> want = new TreeSet<>();
        for (String n : creatures().keySet()) want.add(LOOK.unit(n).role());
        for (String reel : List.of("foes1", "foes2", "foes3")) {
            assertNotNull(LOOK.check21.get(reel), reel);
            for (String line : LOOK.check21.get(reel)) {
                String[] w = line.split(" ");
                want.remove(w[0]);
                String who = null;
                for (String n : CLIPS.units()) if (w[0].equals(LOOK.unit(n).role())) who = n;
                assertNotNull(who, line);
                for (int i = 1; i < w.length; i++) assertNotNull(CLIPS.measured(CLIPS.key(who, w[i])), reel + ": " + who + "'s " + w[i]);
            }
        }
        assertEquals(Set.of(), want, "never shown");
    }

    /** Who comes into a room beside those who stand there first: up to five in all. */
    private static final Map<String, String> JOIN = Map.of("Hedera", "Root Spirit", "Feastmaster", "Goblin Food Bearer");

    /** Every room stands in its two rows as the fights do, and the picture holds it from as far as the eye may go. */
    @Test
    void everyRoomFitsThePicture() {
        Map<String, List<String>> rooms = new LinkedHashMap<>();
        for (JsonElement e : FOES.getAsJsonArray("rooms")) {
            JsonObject r = e.getAsJsonObject();
            List<String> who = strings(r, "foes");
            rooms.put(r.get("id").getAsString(), who);
            String more = JOIN.get(who.get(0));
            if (more == null) continue;
            List<String> joined = new ArrayList<>(who);
            joined.add(more);
            rooms.put(r.get("id").getAsString() + " and " + more, joined);
        }
        rooms.put("3-boss-1, its second half", List.of("Void Spectre", "Void Larva", "Void Tentacle", "Void Tentacle", "Great Void Eye"));
        assertEquals(45, rooms.size());
        Stage.Lens lens = LOOK.lens(Stage.Ranks.COLUMNS);
        List<String> wrong = new ArrayList<>();
        for (String[] party : new String[][]{{"Tank", "Warrior", "Mage", "Healer"}, {"Mage", "Bear", "Wolf", "Owl"}}) {
            List<Stage.Size> mine = new ArrayList<>();
            List<Boolean> back = new ArrayList<>();
            for (String n : party) {
                mine.add(LOOK.unit(n) == null ? LOOK.player.box() : LOOK.unit(n).box());
                back.add(List.of("Mage", "Healer", "Owl").contains(n));
            }
            for (Map.Entry<String, List<String>> r : rooms.entrySet()) {
                List<Stage.Size> theirs = new ArrayList<>();
                List<Boolean> behind = new ArrayList<>();
                for (String n : r.getValue()) {
                    theirs.add(LOOK.unit(n).box().scaled(StageTable.scale(n)));
                    behind.add(rank(n).equals("back"));
                }
                Stage.Columns c = Stage.columns(mine, back, theirs, behind, LOOK.numbers(), LOOK.rankNumbers(), lens, Lineup.ASPECT);
                double least = 1, head = 1;
                for (double[] s : Packs.shown(c.seats(), c.shot())) {
                    least = Math.min(least, s[0]);
                    head = Math.min(head, s[1]);
                }
                String what = String.format("%s: %s %s, from %.2f of %.2f, the most covered shows %.2f of itself and %.2f of its head", party[0], r.getKey(), r.getValue(), c.shot().back(), lens.maxBack(), least, head);
                System.out.println("ROOM " + what);
                if (c.shot().back() >= lens.maxBack() - 0.03 || least < 0.6 || head < 0.97) wrong.add(what);
            }
        }
        assertEquals(List.of(), wrong);
    }

    private static String rank(String name) {
        for (JsonElement e : FOES.getAsJsonArray("creatures")) {
            JsonObject c = e.getAsJsonObject();
            if (c.get("name").getAsString().equals(name) && c.has("rank")) return c.get("rank").getAsString();
        }
        return RulesData.defaults().enemies().stream().filter(d -> d.name.equals(name)).findFirst().orElseThrow().rank.name().toLowerCase(java.util.Locale.ROOT);
    }
}
