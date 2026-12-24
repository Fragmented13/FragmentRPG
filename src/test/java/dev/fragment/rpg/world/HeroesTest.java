package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Clips;
import org.joml.Vector3d;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The band's people (rpg/heroes.json): ten of them, two a class, each with a whole set of clips; the models and roles in the
 * pack are what the file says (tools/heroes_rpg.py), every piece of ours they wear is there, and a seat whose person is
 * missing falls back to the stage's stand-in.
 */
class HeroesTest {
    private static final Look LOOK = Look.load();
    private static final Heroes BAND = LOOK.heroes;
    private static final Path MODELS = Path.of("assets/Server/Models/FragmentRPG/Heroes"), ROLES = Path.of("assets/Server/NPC/Roles/FragmentRPG/Heroes"),
            ITEMS = Path.of("assets/Server/Item/Items/FragmentRPG");
    /** What the player's own model has that a hero's clips may name (Server/Models/Human/Player.json, read in 0.8.3). */
    private static final Set<String> PLAYER_SETS = Set.of("Hurt", "HurtBurn", "HurtFall", "Death", "Sleep", "Sleep2", "Sit", "SitGround", "SitGround2");
    /** What a fight, a won fight and a camp ask of a person. */
    private static final List<String> NEEDED = List.of("idle", "windup", "attack", "cast", "release", "hurt", "hurt-heavy", "hurt-burn", "hurt-guard", "hurt-told",
            "dazed", "guard", "drink", "down", "lie", "up", "victory", "low", "sit", "talk", "watch");

    private static JsonObject json(Path p) {
        try {
            return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
        } catch (IOException e) {
            throw new AssertionError(p + ": " + e, e);
        }
    }

    private static final JsonObject DATA = json(Path.of("src/main/resources/rpg/heroes.json"));

    @Test
    void theBandIsTheStorysTen() {
        List<String> names = new ArrayList<>();
        for (Heroes.Person p : BAND.all()) names.add(p.name());
        assertEquals(List.of("Quince", "Yarrow", "Barnaby", "Hester", "Linnet", "Cobb", "Nell", "Otto", "Kit", "Amos"), names);
        assertEquals(List.of("Mage", "Warrior", "Healer", "Tank", "Ranger"), List.copyOf(BAND.classes()));
        RulesData data = RulesData.defaults();
        for (String cls : BAND.classes()) {
            assertNotNull(data.hero(cls), cls + " is no class of the rules");
            assertEquals(2, BAND.of(cls).size(), cls);
        }
        for (Heroes.Person p : BAND.all()) {
            assertTrue(p.name().matches("[A-Z][a-z]{2,7}"), p.name() + " is no longer than a class's name, so it fits where that stood");
            assertTrue(Set.of("she", "he", "they").contains(p.pronoun()), p.name() + ": " + p.pronoun());
            assertFalse(p.words().isBlank(), p.name() + " has no words");
            assertSame(p, BAND.named(p.name().toLowerCase()));
        }
        assertNull(BAND.named("Nobody"));
        assertNull(BAND.named(null));
        assertEquals(0, BAND.dress, "a player keeps the look they chose: the other way is not built");
    }

    @Test
    void everyClassHasEveryBeatAndAPersonsBox() {
        JsonObject own = json(MODELS.resolve("Rpg_Hero.json")).getAsJsonObject("AnimationSets");
        Clips clips = Clips.defaults();
        for (Heroes.Person p : BAND.all()) {
            for (String role : NEEDED) {
                Look.Clip c = p.look().clips().get(role);
                assertNotNull(c, p.cls() + " has no clip for " + role);
                if (c.set() == null) assertTrue(own.has(c.name()) || PLAYER_SETS.contains(c.name()), p.cls() + "'s " + role + ", " + c + ", is in neither the player's model nor ours");
            }
            assertEquals(Look.PERSON, p.look().box(), p.name());
            assertEquals(clips.measured("Player/" + p.look().clips().get("down").name()).ms(), p.look().downMs(), p.name() + " lies when the fall is over");
            assertTrue(clips.measured("Player/" + p.look().clips().get("lie").name()).loops(), p.name() + " stays down");
        }
        // one that falls has to fall the way it then lies: the player's Death is one of two clips, and the other falls on its face
        assertEquals("Characters/Animations/Damage/Default/Death2.blockyanim", own.getAsJsonObject("HeroFall").getAsJsonArray("Animations").get(0).getAsJsonObject().get("Animation").getAsString());
        assertEquals(1, own.getAsJsonObject("HeroFall").getAsJsonArray("Animations").size());
    }

    /** The pack's models and roles are heroes.json's, piece by piece, and nobody is there who is not in it. */
    @Test
    void theModelsAndRolesAreWhatTheFileSays() throws IOException {
        JsonObject pieces = json(Path.of("tools/heroes_wardrobe.json")).getAsJsonObject("pieces");
        Set<String> made = new HashSet<>(Set.of("Rpg_Hero.json"));
        assertEquals("Player", json(MODELS.resolve("Rpg_Hero.json")).get("Parent").getAsString());
        List<Map.Entry<String, JsonElement>> all = new ArrayList<>(DATA.getAsJsonObject("heroes").entrySet());
        all.addAll(DATA.getAsJsonObject("others").entrySet());
        for (Map.Entry<String, JsonElement> cls : all) {
            boolean other = DATA.getAsJsonObject("others").has(cls.getKey());
            for (JsonElement e : cls.getValue().getAsJsonObject().getAsJsonArray("people")) {
                JsonObject p = e.getAsJsonObject(), skin = p.getAsJsonObject("skin");
                String name = p.get("name").getAsString(), tone = skin.get("bodyCharacteristic").getAsString().split("\\.")[1];
                made.add(Heroes.role(name) + ".json");
                if (!other) for (int step = 1; step <= BAND.steps; step++) made.add(Heroes.role(name) + "_" + step + ".json");        // (what is in those: StepsTest)
                int age = p.get("age").getAsInt();
                if (!other) assertTrue(age >= 21 && age <= 35, name + " is " + age + ": grown people, on the younger side (Angel, Dec 21)");
                JsonObject model = json(MODELS.resolve(Heroes.role(name) + ".json")), role = json(ROLES.resolve(Heroes.role(name) + ".json"));
                assertEquals("Rpg_Hero", model.get("Parent").getAsString());
                assertEquals(tone, model.get("GradientId").getAsString(), name + "'s skin");
                assertEquals(p.has("scale") ? p.get("scale").getAsDouble() : 1, model.get("MaxScale").getAsDouble(), name);
                assertEquals(model.get("MinScale").getAsDouble(), model.get("MaxScale").getAsDouble(), name + " is always the same height");
                Set<JsonElement> worn = new HashSet<>(model.getAsJsonArray("DefaultAttachments").asList()), want = new HashSet<>();
                for (Map.Entry<String, JsonElement> s : skin.entrySet()) {
                    if (s.getKey().equals("bodyCharacteristic")) continue;
                    boolean toned = Set.of("face", "ears", "mouth").contains(s.getKey());
                    want.add(piece(pieces, s.getKey() + " " + s.getValue().getAsString() + (toned ? "." + tone : "")));
                }
                if (p.has("also")) for (JsonElement a : p.getAsJsonArray("also")) want.add(piece(pieces, a.getAsString()));
                if (p.has("armour")) for (JsonElement a : p.getAsJsonArray("armour")) want.add(piece(pieces, "armour " + a.getAsString()));
                if (p.has("back")) want.add(piece(pieces, "back " + p.get("back").getAsString()));
                if (p.has("ours")) for (JsonElement o : p.getAsJsonArray("ours")) {
                    boolean paint = o.isJsonObject();
                    String id = paint ? o.getAsJsonObject().get("paint").getAsString() : o.getAsString();
                    JsonObject a = new JsonObject();
                    a.add("Model", paint ? piece(pieces, "back " + o.getAsJsonObject().get("on").getAsString()).getAsJsonObject().get("Model") : new com.google.gson.JsonPrimitive("NPC/FragmentRPG/Heroes/" + id + ".blockymodel"));
                    a.addProperty("Texture", "NPC/FragmentRPG/Heroes/" + id + ".png");
                    want.add(a);
                }
                assertEquals(want, worn, name + " wears what heroes.json says (run tools/heroes_rpg.py)");
                assertEquals(Heroes.role(name), role.get("Appearance").getAsString());
                assertEquals("fragmentrpg.hero." + name.toLowerCase() + ".name", role.get("NameTranslationKey").getAsString());
                assertEquals(p.has("right"), role.has("HotbarItems"), name);
                if (p.has("right")) assertEquals(p.get("right").getAsString(), role.getAsJsonArray("HotbarItems").get(0).getAsString());
                else assertTrue(other, name + " of the band holds nothing");
                assertEquals(p.has("left"), role.has("OffHandItems"), name);
                if (p.has("left")) {
                    assertEquals(p.get("left").getAsString(), role.getAsJsonArray("OffHandItems").get(0).getAsString());
                    assertEquals(1, role.get("OffHandSlots").getAsInt(), "an NPC has no slot for its left hand until it is given one");
                    assertEquals(0, role.get("DefaultOffHandSlot").getAsInt());
                }
                assertEquals("Empty", role.get("DropList").getAsString(), "nothing falls off them");
            }
        }
        try (var in = Files.list(MODELS)) {
            assertEquals(made, new HashSet<>(in.map(f -> f.getFileName().toString()).toList()));
        }
        String lang = Files.readString(Path.of("assets/Server/Languages/en-US/fragmentrpg.lang"));
        for (Heroes.Person p : BAND.all()) assertTrue(lang.contains("\nhero." + p.name().toLowerCase() + ".name = " + p.name() + "\n"), p.name());
        assertTrue(lang.contains("\nhero.tally.name = Tally\n"));
    }

    private static JsonElement piece(JsonObject pieces, String key) {
        assertTrue(pieces.has(key), "tools/heroes_wardrobe.json has no " + key + " (tools/heroes_rpg.py read)");
        return pieces.get(key);
    }

    /** Whatever of ours a model or an item names is in the pack, and a piece of the body hangs from the body's node. */
    @Test
    void whatIsOursIsThere() throws IOException {
        List<JsonObject> named = new ArrayList<>();
        for (Heroes.Person p : BAND.all()) {
            JsonArray a = json(MODELS.resolve(p.look().role() + ".json")).getAsJsonArray("DefaultAttachments");
            for (JsonElement e : a) named.add(e.getAsJsonObject());
        }
        for (JsonElement e : json(MODELS.resolve(Heroes.role("Tally") + ".json")).getAsJsonArray("DefaultAttachments")) named.add(e.getAsJsonObject());
        for (Map.Entry<String, JsonElement> i : DATA.getAsJsonObject("items").entrySet()) if (i.getValue().isJsonObject()) named.add(json(ITEMS.resolve(i.getKey() + ".json")));
        Set<String> models = new HashSet<>();
        for (JsonObject o : named) {
            for (String f : new String[]{"Model", "Texture"}) {
                String path = o.get(f).getAsString();
                if (!path.contains("FragmentRPG")) continue;
                assertTrue(Files.exists(Path.of("assets/Common", path)), path + " is not in the pack (design/render/gear3.py export assets)");
                if (f.equals("Model")) models.add(path);
            }
        }
        assertEquals(4, models.size(), "a hat, a quiver, a shield and the keeper's hood: " + models);
        for (String m : models) {
            JsonObject root = json(Path.of("assets/Common", m)).getAsJsonArray("nodes").get(0).getAsJsonObject();
            assertTrue(Set.of("Head", "Chest", "L-Attachment").contains(root.get("name").getAsString()), m);
            assertTrue(root.getAsJsonObject("shape").getAsJsonObject("settings").get("isPiece").getAsBoolean(), m + " hangs from no node of the body");
        }
    }

    @Test
    void aRunKeepsItsPeople() {
        for (String cls : BAND.classes()) {
            Set<String> seen = new HashSet<>();
            for (long seed = 1; seed <= 40; seed++) {
                Heroes.Person p = BAND.pick(cls, seed);
                assertEquals(cls, p.cls());
                assertSame(p, BAND.pick(cls, seed), "the same seed, the same person");
                seen.add(p.name());
            }
            assertEquals(2, seen.size(), "both of a class's people come up: " + seen);
        }
        assertNull(BAND.pick("Skald", 1), "a class with nobody keeps the stand-in");
        assertEquals(LOOK.standIn(), LOOK.standInLook("Skald").role());
    }

    /** A person goes by their own name on the plate and the row, their class beside it; the stand-in by its class, as before. */
    @Test
    void aHeroGoesByTheirOwnName() {
        Rules k = Rules.before();
        Unit tank = Unit.hero(k, RulesData.defaults().hero("Tank"), 3);
        Heroes.Person otto = BAND.named("Otto");
        BattleUnit u = new BattleUnit(tank, false, otto.look(), new Vector3d(), 0f);
        assertEquals("Tank", u.shown());
        assertEquals("Hero", u.calling());
        u.person = otto;
        assertEquals("Otto", u.shown());
        assertEquals("Tank", u.calling());
        assertEquals("", u.plate(), "in a fight no name hangs over anybody");
        u.word = "Miss";
        assertEquals("Miss", u.plate(), "a word does, for a moment");
        u.down = true;
        assertEquals("", u.plate(), "and it goes with its bearer's fall");
        u.down = false;
        u.word = null;
        u.person = null;                                        // what Battle.stoodIn leaves
        u.look = LOOK.standInLook("Tank");
        assertEquals("Tank", u.shown());
        assertEquals(LOOK.standIn("Tank"), u.look.role());
        assertNotNull(u.look.clips().get("lie"), "a stand-in that falls lies, as it did");
    }

    /** The player's own character is no person of the band: its hand is empty and its model the game's own. */
    @Test
    void thePlayersOwnHeroPlaysWithBareHands() {
        Unit mage = Unit.hero(Rules.before(), RulesData.defaults().hero("Mage"), 9), tank = Unit.hero(Rules.before(), RulesData.defaults().hero("Tank"), 9);
        Clips all = Clips.defaults(), mine = all.barehanded("Mage");
        assertEquals("Battleaxe:CastLeftCharging", all.of(mage, "cast", "Fireball", 0).name(), "a person of the band lifts their staff");
        assertEquals("Spellbook:CastHurlCharging", mine.of(mage, "cast", "Fireball", 0).name(), "a player's character throws from the hand, as clips.json has it");
        assertEquals(all.of(tank, "attack", "Shield Bash", 0), mine.of(tank, "attack", "Shield Bash", 0), "the others are the band still");
        for (Map.Entry<String, Look.Clip> c : LOOK.player.clips().entrySet()) {
            if (c.getValue().set() == null) assertTrue(PLAYER_SETS.contains(c.getValue().name()), "the player's own model has no set " + c.getValue());
        }
        for (String role : List.of("hurt", "hurt-heavy", "hurt-burn", "dazed", "guard", "down", "lie")) {
            Clips.Clip c = mine.of(mage, role, null, 0);
            assertTrue(c.name().contains(":") || PLAYER_SETS.contains(c.name()), "the player's character would play " + c.name() + ", which only our people's model has");
        }
    }

    @Test
    void checkTwentyTwoStandsUpWhoIsCalled() {
        assertEquals(5, Checks.called(BAND, null).size(), "one of each class");
        assertEquals(List.of("Nell", "Otto"), Checks.called(BAND, "tank").stream().map(Heroes.Person::name).toList());
        assertEquals(List.of("Otto"), Checks.called(BAND, "otto").stream().map(Heroes.Person::name).toList());
        assertEquals(10, Checks.called(BAND, "band").size());
        assertTrue(Checks.called(BAND, "bear").isEmpty());
        assertEquals(List.of("Rpg_Hero_Nell_1", "Rpg_Hero_Otto_1"), Checks.called(BAND, "tank").stream().map(p -> p.look().role()).toList(), "as they set out, unless a step is named");
        assertEquals(List.of("Rpg_Hero_Otto_3"), Checks.called(BAND, "Otto 3").stream().map(p -> p.look().role()).toList());
        assertEquals(List.of("Rpg_Hero_Quince_2", "Rpg_Hero_Barnaby_2"), Checks.called(BAND, "2").stream().limit(2).map(p -> p.look().role()).toList(), "a number alone: one of each class");
        assertEquals(List.of("Rpg_Hero_Otto"), Checks.called(BAND, "otto 0").stream().map(p -> p.look().role()).toList(), "the game's own things");
        assertTrue(Checks.list().contains("22 ["), "/rpg check lists it");
        for (Heroes.Person p : BAND.all()) for (String beat : Checks.BEATS) assertNotNull(p.look().clips().get(beat), p.name() + " has nothing to show for " + beat);
    }
}
