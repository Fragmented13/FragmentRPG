package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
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

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * What the tricks of the lands' creatures look like (Dec 22): rpg/tricks.json has a line for everything the rules can tell
 * (rules/content/foes.json) and names only what the stage's parts have; what stands follows the state and leaves nothing behind.
 */
class TricksTest {
    /** The game's sounds the file names: each measured on Dec 21 from Assets.zip 0.8.3 (the sound lane's list): none loops, none is over 3.5 s, none is silent. */
    static final Set<String> SOUNDS = Set.of("SFX_Bear_Voidtaken_Growl", "SFX_Bramble_Break", "SFX_Branch_Break", "SFX_Bush_Hit", "SFX_Cocoon_Break", "SFX_Coins_Break",
            "SFX_Crawler_Void_Alerted", "SFX_Crawler_Void_Despawn", "SFX_Dirt_Break", "SFX_Dirt_Hit", "SFX_Drag_Items_Potion", "SFX_Drag_Weapons_Stone_Small",
            "SFX_Emit_Goblin_Steam_B", "SFX_Explosion_Boomshroom", "SFX_Eye_Void_Alerted", "SFX_Eye_Void_Attack_Summon", "SFX_Fireball_Miss", "SFX_Flame_Break", "SFX_Flame_Ignite",
            "SFX_Glass_Break", "SFX_Goblin_Feastmaster_Clap", "SFX_Goblin_Feastmaster_Minion_PickUp", "SFX_Goblin_Feastmaster_VO_Angry", "SFX_Goblin_Feastmaster_VO_Clap",
            "SFX_Goblin_Feastmaster_VO_Scold", "SFX_Goblin_Flamethrower_Extinguish", "SFX_Goblin_Flamethrower_Reload", "SFX_Goblin_Guardian_VO_Shield_Break",
            "SFX_Goblin_Lobber_Bomb_Death", "SFX_Goblin_Miner_VO_Downstrike_Free", "SFX_Goblin_Miner_VO_Downstrike_Land", "SFX_Goblin_Scrapper_VO_Cackle",
            "SFX_Goblin_Scrapper_VO_Dig_Find", "SFX_Goblin_Scrapper_VO_Flee", "SFX_Goblin_Scrapper_VO_Scared", "SFX_Goblin_Scrapper_VO_Startled",
            "SFX_Goblin_Scrapper_VO_Thrown_Scream", "SFX_Gobliterator_Furnace_Burst", "SFX_Golem_Earth_Death", "SFX_Golem_Earth_Swing_Impact", "SFX_Golem_Earth_Wake",
            "SFX_Health_Potion_Drink_Gulps", "SFX_Ice_Break", "SFX_Larva_Spawn", "SFX_Metal_Hit", "SFX_Potion_Drink_Success", "SFX_Rope_Break", "SFX_Shield_T1_Break",
            "SFX_Skeleton_Mage_Spellbook_Charge", "SFX_Skeleton_Spawn_1", "SFX_Spider_Alerted_Web", "SFX_Spirit_Root_Spawn", "SFX_Stone_Break", "SFX_Stone_Hit",
            "SFX_Tentacle_Void_Spawn", "SFX_Toad_Rhino_Magma_Tongue_Impact", "SFX_Trork_Chieftain_Alerted", "SFX_Trork_Exertion", "SFX_Wood_Break", "SFX_Wood_Hit");
    /** What world/MoveCue does with a body. */
    private static final Set<String> MOVES = Set.of("dash", "home", "knockback", "sidestep", "arrive", "regroup", "under", "up", "leave", "thrown", "pulled", "steps", "crosses");
    private static final Set<String> WHOM = Set.of("it", "other", "who", "aim", "mates", "party", "row"), WHERE = Set.of("spot", "around", "rank", "side", "before", "line");

    private static final JsonObject FOES = read("rules/content/foes.json"), FILE = read("src/main/resources/rpg/tricks.json");

    private static JsonObject read(String file) {
        try {
            return JsonParser.parseString(Files.readString(Path.of(file))).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException(file, e);
        }
    }

    /** The creatures, by their trick. */
    private static Map<String, List<String>> tricks() {
        Map<String, List<String>> out = new LinkedHashMap<>();
        for (JsonElement e : FOES.getAsJsonArray("creatures")) {
            JsonObject c = e.getAsJsonObject();
            if (c.has("trick")) out.computeIfAbsent(c.get("trick").getAsString(), x -> new ArrayList<>()).add(c.get("name").getAsString());
        }
        return out;
    }

    private static List<String> of(JsonObject moment) {
        if (!moment.has("of")) return List.of();
        if (moment.get("of").isJsonPrimitive()) return List.of(moment.get("of").getAsString());
        List<String> out = new ArrayList<>();
        for (JsonElement e : moment.getAsJsonArray("of")) out.add(e.getAsString());
        return out;
    }

    // ---- the file against the rules and the parts

    @Test
    void everythingTheRulesTellHasItsLine() {
        Tricks t = Tricks.load();
        assertEquals(new TreeSet<>(FOES.getAsJsonObject("say").keySet()), new TreeSet<>(t.moments.keySet()));
        assertEquals(new TreeSet<>(tricks().keySet()), new TreeSet<>(t.holds.keySet()));
        // every trick shows something: what stands, or what happens, or a drawing that is asked for
        Set<String> asked = new HashSet<>();
        for (Map.Entry<String, JsonElement> d : FILE.getAsJsonObject("draw").entrySet()) {
            for (JsonElement f : d.getValue().getAsJsonObject().getAsJsonArray("for")) {
                assertTrue(tricks().containsKey(f.getAsString()), d.getKey() + " is asked for " + f);
                asked.add(f.getAsString());
            }
        }
        for (String trick : tricks().keySet()) {
            boolean seen = !t.holds.get(trick).isEmpty() || asked.contains(trick);
            for (Map.Entry<String, JsonElement> m : FILE.getAsJsonObject("moments").entrySet()) {
                JsonObject o = m.getValue().getAsJsonObject();
                for (String w : of(o)) assertTrue(tricks().containsKey(w), m.getKey() + " is of " + w);
                seen |= of(o).contains(trick) && !o.getAsJsonArray("do").isEmpty();
            }
            // two tricks are only in whom a blow reaches (both rows; the way barred): the marks on the ground say the one, the plate the other
            assertTrue(seen || trick.equals("both") || trick.equals("way"), "nothing shows the trick " + trick);
        }
    }

    @Test
    void everyNameIsOneTheStageHas() {
        Tricks t = Tricks.load();
        for (Map.Entry<String, List<Tricks.Line>> h : t.holds.entrySet()) {
            for (Tricks.Line l : h.getValue()) {
                String at = h.getKey() + ": " + l;
                assertTrue(Set.of("worn", "ground", "body", "line", "tint", "grow").contains(l.does()), at + " does not stand");
                assertTrue(l.does().equals("body") || l.key() != null, at + " has no key");
                check(l, tricks().get(h.getKey()), at);
                if (l.when() != null && l.when().startsWith("shows ")) {
                    String move = l.when().substring(6);
                    boolean shown = false;
                    for (JsonElement e : FOES.getAsJsonArray("creatures")) {
                        JsonObject c = e.getAsJsonObject();
                        if (c.has("trick") && c.get("trick").getAsString().equals(h.getKey())) for (JsonElement m : c.getAsJsonArray("moves")) shown |= m.getAsString().equals(move);
                    }
                    assertTrue(shown, at + ": nobody with that trick shows " + move);
                } else {
                    assertTrue(l.when() == null || Set.of("on", "off", "who", "left", "n", "what", "what potion", "what mana").contains(l.when()), at);
                }
            }
        }
        for (Map.Entry<String, Tricks.Moment> m : t.moments.entrySet()) {
            JsonObject o = FILE.getAsJsonObject("moments").getAsJsonObject(m.getKey());
            assertTrue(WHOM.contains(m.getValue().over()), m.getKey());
            List<String> whose = new ArrayList<>();
            for (String trick : of(o)) whose.addAll(tricks().get(trick));
            for (Tricks.Line l : m.getValue().lines()) {
                assertFalse(Set.of("worn", "body").contains(l.does()), m.getKey() + ": what is worn stands, and is no moment");
                check(l, whose, m.getKey() + ": " + l);
            }
            for (Map.Entry<String, List<Tricks.Line>> by : m.getValue().by().entrySet()) {
                boolean there = false;
                for (JsonElement e : FOES.getAsJsonArray("creatures")) there |= e.getAsJsonObject().get("name").getAsString().equals(by.getKey());
                assertTrue(there, m.getKey() + " names " + by.getKey());
                for (Tricks.Line l : by.getValue()) check(l, List.of(by.getKey()), m.getKey() + ", " + by.getKey() + ": " + l);
            }
        }
    }

    private static void check(Tricks.Line l, List<String> whose, String at) {
        assertTrue(WHOM.contains(l.on()) && WHOM.contains(l.from()) && (l.to() == null || WHOM.contains(l.to())), at);
        assertTrue(l.at() >= 0 && l.at() <= 900 && l.ms() >= 0 && l.ms() <= ("crosses".equals(l.what()) ? 2400 : 1000), at + " takes too long");
        switch (l.does()) {
            case "worn" -> {
                Wear.Look look = Wear.load(false).looks().get(l.what());
                assertNotNull(look, at + ": nothing is worn by that name");
                if (l.count().matches("\\d+")) assertTrue(Integer.parseInt(l.count()) <= Math.max(1, look.steps()), at);
                else assertTrue(look.steps() > 1, at + ": it has one look for every count");
                // the state's largest number has a look of its own (the door's planks, the blade's notches, the heat)
                for (String n : whose) {
                    int most = switch (n) {
                        case "Goblin Guardian" -> number(n, "door");
                        case "Void Guardian" -> number(n, "notches");
                        case "Firesteel Golem" -> 3;
                        default -> 1;
                    };
                    assertTrue(l.count().equals("1") || look.steps() >= most, at + ": " + n + " needs " + most);
                }
            }
            case "ground" -> {
                assertTrue(Grounds.load().looks().containsKey(l.what()), at + ": no such ground");
                assertTrue(WHERE.contains(l.where()), at);
                assertEquals(l.where().equals("line"), l.to() != null, at + ": a line has two ends");
                assertEquals(l.where().equals("line"), Grounds.load().looks().get(l.what()).shape().equals("line"), at);
            }
            case "fly" -> {
                assertTrue(Motes.load().looks().containsKey(l.what()), at + ": nothing flies by that name");
                assertNotNull(l.to(), at);
            }
            case "show" -> assertTrue(read("src/main/resources/rpg/props.json").has(l.what()), at + ": no such prop");
            case "stay" -> assertTrue(read("src/main/resources/rpg/look.json").getAsJsonObject("effects").getAsJsonObject("stay-unit").has(l.what()), at + ": no system");
            case "sound" -> assertTrue(SOUNDS.contains(l.what()) || l.what().startsWith("SFX_Rpg_"), at + ": a sound nobody measured");          // (ours: world/SoundTest holds them)
            case "clip" -> {
                if (l.on().equals("it")) for (String n : whose) assertTrue(Clips.defaults().all(n).containsKey(l.what()), at + ": " + n + " has no clip for it");
            }
            case "move" -> {
                assertTrue(MOVES.contains(l.what()), at + ": bodies do not do that");
                assertTrue(l.ms() > 0, at + ": how long?");
            }
            case "body" -> assertEquals("under", l.what(), at);
            case "line" -> {
                assertNotNull(Forms.defaults().rope(l.what()), at + ": no such line");
                assertNotNull(l.to(), at + ": a line has two ends");
            }
            case "tint", "grow" -> {
                Map<String, String> steps = Tricks.load().steps.get(l.what());
                assertNotNull(steps, at + ": nothing says which step means what");
                for (String step : steps.values()) {
                    if (l.does().equals("grow")) assertTrue(Double.parseDouble(step) > 1 && Double.parseDouble(step) <= 1.5, at);
                    else assertTrue(Files.exists(Path.of("assets/Server/Entity/Effects/FragmentRPG/FragmentRPG_Look_" + Character.toUpperCase(step.charAt(0)) + step.substring(1) + ".json")), at + ": no colour " + step);
                }
            }
            case "jolt" -> assertTrue(l.hard() > 0 && l.hard() <= 2, at);
            case "number" -> assertTrue(l.what().equals("heal") || l.what().equals("damage"), at);
            default -> throw new AssertionError(at);
        }
    }

    private static int number(String creature, String key) {
        for (JsonElement e : FOES.getAsJsonArray("creatures")) {
            JsonObject c = e.getAsJsonObject();
            if (c.get("name").getAsString().equals(creature)) return c.getAsJsonObject("n").get(key).getAsInt();
        }
        throw new AssertionError(creature);
    }

    /** A pose a trick's word on the plate means: the rules say that word, and whoever has the trick has the clip. */
    @Test
    void aTricksWordHasItsPose() throws IOException {
        String rules = Files.readString(Path.of("rules/foes.py"));
        String said = rules.substring(rules.indexOf("def word(e):"));
        Map<String, String> whose = Map.of("On his knees", "Trork Chieftain", "Pick stuck", "Goblin Miner", "Chants", "Trork Doctor Witch", "Door: ", "Goblin Guardian");
        int seen = 0;
        for (String[] p : Bodies.POSES) {
            if (!Character.isUpperCase(p[0].charAt(0))) continue;
            assertTrue(said.contains("\"" + p[0] + "\""), "the rules put no word \"" + p[0] + "\" on a plate");
            assertTrue(Clips.defaults().all(whose.get(p[0])).containsKey(p[1]), whose.get(p[0]) + " has no clip for " + p[1]);
            seen++;
        }
        assertEquals(whose.size(), seen);
    }

    // ---- played

    private final Rules k = Rules.before();
    private final RulesData data = RulesData.defaults();
    private final Unit tank = Unit.hero(k, data.hero("Tank"), 1), warrior = Unit.hero(k, data.hero("Warrior"), 1), healer = Unit.hero(k, data.hero("Healer"), 1), mage = Unit.hero(k, data.hero("Mage"), 1);
    private final List<Unit> party = List.of(tank, warrior, healer, mage), foes = new ArrayList<>();

    /** An enemy of today's that stands in for one of the lands': the stage asks it for its name, its side, its rank and its health only. */
    private Unit foe() {
        Unit u = Unit.enemy(k, data.enemy("Trork Warrior"), Run.plan(k).get(0), k.NORMAL, false, 1);
        u.slot = foes.size();
        foes.add(u);
        return u;
    }

    private static String said(List<Cue> cues) {
        StringBuilder b = new StringBuilder();
        for (Cue c : cues) b.append(b.isEmpty() ? "" : " | ").append(c.kind).append(' ').append(c.what).append(c.unit == null ? "" : " " + c.unit.name).append(c.text == null ? "" : " " + c.text)
                .append(Double.isNaN(c.to) ? "" : " " + (int) c.to);
        return b.toString();
    }

    private static Tricks.State state(String trick, boolean on, int n, int left, String what, Unit who) {
        return new Tricks.State(trick, on, n, left, what, who, null, null);
    }

    @Test
    void whatStandsFollowsTheState() {
        Tricks t = Tricks.load();
        Unit a = foe(), b = foe(), c = foe();
        // an Eye's mark goes from one hero to the next, and with the Eye
        assertEquals("", said(t.holds(a, state("stare", false, 0, 0, null, null), party, foes, 0)));
        assertEquals("LINK on Trork Warrior gaze", said(t.holds(a, state("stare", false, 0, 0, null, mage), party, foes, 0)));
        assertEquals("", said(t.holds(a, state("stare", false, 0, 0, null, mage), party, foes, 0)), "as it was");
        assertEquals("LINK on Trork Warrior gaze", said(t.holds(a, state("stare", false, 0, 0, null, healer), party, foes, 0)));
        // two that hold one hero: each has a line of its own to them
        List<Cue> second = t.holds(b, state("stare", false, 0, 0, null, healer), party, foes, 0);
        Cue thread = t.holds(c, state("thread", false, 0, 0, null, healer), party, foes, 0).get(0);
        assertTrue(thread.other == healer && second.get(0).other == healer && !thread.asset.equals(second.get(0).asset), "each line has a key of its own");
        a.hp = 0;
        assertEquals("LINK off Trork Warrior", said(t.holds(a, state("stare", false, 0, 0, null, healer), party, foes, 0)));
        assertEquals("", said(t.holds(a, null, party, foes, 0)));
        // a door loses its planks, and is gone
        assertEquals("WORN on Trork Warrior door 3", said(t.holds(b, state("door", false, 0, 3, null, null), party, foes, 0)).replace("LINK off Trork Warrior | ", ""));
        assertEquals("WORN count Trork Warrior 2", said(t.holds(b, state("door", false, 0, 2, null, null), party, foes, 0)));
        assertEquals("WORN off Trork Warrior", said(t.holds(b, state("door", false, 0, 0, null, null), party, foes, 0)));
        // she chants: a light on each of the others who stand; one hit and they are gone
        assertEquals("WORN on Trork Warrior lantern 1", said(t.holds(c, state("chant", true, 0, 0, null, null), party, foes, 0)).replace("LINK off Trork Warrior | ", ""));
        assertEquals("WORN off Trork Warrior", said(t.holds(c, state("chant", false, 0, 0, null, null), party, foes, 0)));
    }

    @Test
    void theGroundFollowsWhoIsAboveIt() {
        Tricks t = Tricks.load();
        Unit it = foe();
        List<Cue> in = t.holds(it, state("under", true, 0, 0, null, warrior), party, foes, 0);
        assertEquals("MOVE under Trork Warrior | GROUND lay Warrior mound", said(in));
        List<Cue> on = t.holds(it, state("under", true, 0, 0, null, tank), party, foes, 0);
        assertEquals("GROUND lay Tank mound", said(on));
        assertEquals(in.get(1).asset, on.get(0).asset, "the mound moves: it is one");
        assertEquals("GROUND lay Trork Warrior mound", said(t.holds(it, state("under", true, 0, 0, null, null), party, foes, 0)), "it feels nobody");
        assertEquals("MOVE up Trork Warrior | GROUND lift", said(t.holds(it, state("under", false, 0, 0, null, null), party, foes, 0)));
        // spores lie on a row, under whoever of it stands first
        Unit root = foe();
        List<Cue> cloud = t.holds(root, state("spores", false, 0, 2, "back", null), party, foes, 0);
        assertEquals("GROUND lay Healer spores | WORN on Healer cloud 1 | WORN on Mage cloud 1", said(cloud));
        assertEquals("rank", cloud.get(0).word);
        assertEquals("", said(t.holds(root, state("spores", false, 0, 1, "back", null), party, foes, 0)));
        healer.hp = 0;
        assertEquals("WORN off Healer", said(t.holds(root, state("spores", false, 0, 1, "back", null), party, foes, 0)), "it lies on the row, not on one hero");
        assertEquals("WORN off Mage | GROUND lay Tank spores | WORN on Tank cloud 1 | WORN on Warrior cloud 1", said(t.holds(root, state("spores", false, 0, 2, "front", null), party, foes, 0)));
        assertEquals("GROUND lift | WORN off Tank | WORN off Warrior", said(t.holds(root, state("spores", false, 0, 0, null, null), party, foes, 0)));
        // the line it will run down is there while it shows the run
        Unit ox = foe();
        assertEquals("GROUND lay Trork Warrior track", said(t.holds(ox, new Tricks.State("line", false, 0, 0, null, null, "Stampede", tank), party, foes, 0)));
        assertEquals("GROUND lift", said(t.holds(ox, new Tricks.State("line", false, 0, 0, null, null, "Horn Toss", tank), party, foes, 0)));
    }

    /** The iron glows in its steps, a hide takes the colour of what it learnt, a larva swells: each is told once, when it changes. */
    @Test
    void aBodyWearsItsState() {
        Tricks t = Tricks.load();
        Unit it = foe();
        assertEquals("BODY tint Trork Warrior cold", said(t.holds(it, state("iron", false, 0, 0, null, null), party, foes, 0)));
        assertEquals("BODY tint Trork Warrior heat2", said(t.holds(it, state("iron", false, 2, 0, null, null), party, foes, 0)));
        assertEquals("", said(t.holds(it, state("iron", false, 2, 0, null, null), party, foes, 0)));
        assertEquals("BODY off Trork Warrior", said(t.holds(it, null, party, foes, 0)));
        assertEquals("", said(t.holds(it, state("learns", false, 0, 0, null, null), party, foes, 0)));
        assertEquals("BODY tint Trork Warrior steel", said(t.holds(it, state("learns", false, 0, 0, "blade", null), party, foes, 0)));
        assertEquals("BODY tint Trork Warrior fire", said(t.holds(it, state("learns", false, 0, 0, "fire", null), party, foes, 0)));
        Unit larva = foe();
        assertEquals("", said(t.holds(larva, state("hatches", false, 0, 3, null, null), party, foes, 0)), "its own size at first");
        assertEquals("BODY grow Trork Warrior 1", said(t.holds(larva, state("hatches", false, 0, 1, null, null), party, foes, 0)));
        // what a thief has on its back says what it took
        Unit thief = foe();
        assertEquals("WORN on Trork Warrior flask 1", said(t.holds(thief, state("loot", false, 1, 2, "potion", null), party, foes, 0)));
        // a tongue is there from as it sets out till a little after the blow
        List<Cue> tongue = t.shoots("Long Tongue", it, List.of(mage), 200, 400);
        assertEquals("LINK on Trork Warrior tongue | LINK off Trork Warrior", said(tongue));
        assertTrue(tongue.get(0).at == 200 && tongue.get(1).at > 400);
        assertTrue(t.shoots("Bite", it, List.of(mage), 0, 0).isEmpty());
        for (String move : t.shoots.keySet()) {
            assertNotNull(Forms.defaults().rope(t.shoots.get(move).line()), move);
            boolean known = false;
            for (JsonElement m : FOES.getAsJsonArray("moves")) known |= m.getAsJsonObject().get("id").getAsString().equals(move);
            assertTrue(known, "nobody makes " + move);
        }
    }

    /** Every event, told of a creature that has the trick: its cues are ones the parts take, its word is said once, and a number says itself. */
    @Test
    void everyMomentIsSeenOrHeard() {
        Tricks t = Tricks.load();
        Unit it = foe(), other = foe();
        Set<String> still = new TreeSet<>();
        int cues = 0;
        t.holds(it, state("spores", false, 0, 2, "back", null), party, foes, 0);       // its cloud lies there: the event that ends it does not say where
        Map<String, String> words = Map.of("spores", "front", "steals", "12 mana", "loot back", "2 potions", "learns", "fire", "rests", "Cooling Off");      // the others have none
        for (String event : t.moments.keySet()) {
            String over = FOES.getAsJsonObject("over").get(event).getAsString();
            Unit two = Set.of("fed", "tosses", "serves", "joins", "hatches", "calls back").contains(event) ? other : mage;
            Tricks.Told told = new Tricks.Told(event.toUpperCase().replace(' ', '_'), it, two, 7, words.get(event), over.isEmpty() ? null : over);
            List<Cue> all = t.moment(told, party, foes, 400);
            if (all.stream().noneMatch(c -> c.kind != Cue.Kind.NUMBER)) still.add(event);
            long said = all.stream().filter(c -> c.kind == Cue.Kind.NUMBER).count();
            assertEquals(over.isEmpty() ? 0 : 1, said, event + " says " + said + " words: " + said(all));
            for (Cue c : all) {
                assertTrue(c.at >= 400, event);
                if (c.kind == Cue.Kind.MOTE) assertTrue(Motes.load().send(c.text, c.unit, c.other, (int) c.to, c.lasts, 0, null), event);
                if (c.kind == Cue.Kind.CLIP || c.kind == Cue.Kind.EFFECT) assertNotNull(c.unit, event);
                assertFalse(c.toString().isEmpty());
                cues++;
            }
        }
        // what these are is in what stands (a mark that moves, mist that comes) or in what the stage plays anyway
        assertEquals(Set.of("lands among", "turns to", "feels nobody", "settled", "fades", "solid", "rests"), still);
        assertTrue(cues > 120, "only " + cues);
        assertEquals(List.of(), t.moment(new Tricks.Told("no such thing", it, null, 0, null, null), party, foes, 0));
        assertTrue(said(t.moment(new Tricks.Told("cleared", it, null, 0, null, "Blown away"), party, foes, 0)).contains("NUMBER word Healer"), "over the row it lay on");
        // what was taken says what flies
        assertTrue(said(t.moment(new Tricks.Told("steals", it, mage, 0, "a potion", "Takes a potion"), party, foes, 0)).contains("MOTE fly Mage coin 1"));
        assertTrue(said(t.moment(new Tricks.Told("steals", it, mage, 0, "8 mana", "Takes 8 mana"), party, foes, 0)).contains("MOTE fly Mage mana 4"));
    }
}
