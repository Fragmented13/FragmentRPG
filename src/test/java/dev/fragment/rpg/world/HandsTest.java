package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Clips;
import org.junit.jupiter.api.Test;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/** What the player's own hero holds in a fight (heroes.json hands): the items are there and harmless, and its clips are its body's. */
class HandsTest {
    private static final Look LOOK = Look.load();

    @Test
    void everyClassWithPeopleHoldsSomethingThatCanDoNothing() throws Exception {
        for (String cls : LOOK.heroes.classes()) for (int step = 0; step <= LOOK.heroes.steps; step++) {           // (0: what it held before there were steps)
            List<String> hands = Hands.of(LOOK.heroes, cls, step);
            assertNotNull(hands, cls + " has nothing to hold");
            for (int i = 0; i < hands.size(); i++) {
                assertTrue(hands.get(i).startsWith(Hands.OURS), hands.get(i) + ": a fight takes back only what is ours by its name");
                Path f = Path.of("assets/Server/Item/Items/FragmentRPG/Hands", hands.get(i) + ".json");
                assertTrue(Files.exists(f), f + " (tools/hands_rpg.py)");
                JsonObject o = JsonParser.parseString(Files.readString(f)).getAsJsonObject();
                for (String no : new String[]{"Parent", "Interactions", "Weapon", "Recipe"}) assertFalse(o.has(no), hands.get(i) + " has " + no + ": it would do something");
                assertEquals(1, o.get("MaxStack").getAsInt(), hands.get(i));
                if (i == 1) assertTrue(o.getAsJsonObject("Utility").get("Usable").getAsBoolean(), hands.get(i) + " does not go in the off hand");
            }
            if (hands.size() > 1) {
                JsonObject right = JsonParser.parseString(Files.readString(Path.of("assets/Server/Item/Items/FragmentRPG/Hands", hands.get(0) + ".json"))).getAsJsonObject();
                assertTrue(right.getAsJsonObject("Utility").get("Compatible").getAsBoolean(), hands.get(0) + " leaves no off hand");
            }
        }
    }

    /** With its weapon the player plays the class's clips, every one of them on the player's own body or in a set, and measured. */
    @Test
    void theArmedHeroPlaysItsClassOnItsOwnBody() {
        Rules k = Rules.before();
        RulesData d = RulesData.defaults();
        for (UnitDef def : d.heroes()) {
            if (!LOOK.heroes.classes().contains(def.name)) continue;
            Unit u = Unit.hero(k, def, 9);
            Clips armed = Clips.defaults().armed(def.name), band = Clips.defaults();
            for (String role : new String[]{"windup", "attack", "cast", "release", "hurt", "hurt-heavy", "hurt-burn", "guard", "dazed", "down", "lie", "low", "victory", "ready"}) {
                Clips.Clip mine = armed.of(u, role, null, 0), theirs = band.of(u, role, null, 0);
                assertNotNull(mine, def.name + " has no clip for " + role);
                assertFalse(mine.name().startsWith("Hero"), def.name + "'s " + role + ", " + mine.name() + ", is on the band's model only");
                assertTrue(mine.ms() > 0, def.name + "'s " + role + ", " + mine.name() + ", is not measured");
                if (!theirs.name().startsWith("Hero")) assertEquals(theirs.name(), mine.name(), def.name + ", " + role);
            }
            for (UnitDef.Learn l : def.kit) {
                Skill s = l.skill;
                assertEquals(band.of(u, "release", s.name, 0).name(), armed.of(u, "release", s.name, 0).name(), def.name + "'s " + s.name);
            }
            assertFalse(armed.of(u, "attack", null, 0).name().equals(band.barehanded(def.name).of(u, "attack", null, 0).name()) && def.name.equals("Tank"), "bare hands and a sword strike alike");
        }
    }

    /** An item's name says how it is held, and its set is there: whoever holds it stands in that set's idle. */
    @Test
    void whatIsHeldSaysHowOneStands() throws Exception {
        for (String cls : LOOK.heroes.classes()) {
            for (int step = 0; step <= LOOK.heroes.steps; step++) for (String item : Hands.of(LOOK.heroes, cls, step)) {
                JsonObject o = JsonParser.parseString(Files.readString(Path.of("assets/Server/Item/Items/FragmentRPG/Hands", item + ".json"))).getAsJsonObject();
                assertEquals(o.get("PlayerAnimationsId").getAsString() + ":Idle", Hands.idle(item), item);
            }
            for (Heroes.Person who : LOOK.heroes.of(cls)) for (int step = 0; step <= LOOK.heroes.steps; step++) {
                Heroes.Person p = LOOK.heroes.in(who, step);
                Clips.Clip own = Clips.defaults().named(Unit.hero(Rules.before(), RulesData.defaults().hero(cls), 1), Clips.defaults().all(cls).get("idle").getFirst());
                assertTrue(p.idle().equals(own.name()) || p.idle().matches("(Longsword|Shortbow):Idle"), p.name() + " stands as " + p.idle() + ", " + cls + "'s idle is " + own.name());
            }
        }
    }

    /** Whoever is picked for a band and whichever of them the player is: no two of the four stand alike with the same kind of thing in their hands. */
    @Test
    void noTwoOfABandStandAlike() {
        Rules k = Rules.before();
        List<String> classes = List.copyOf(LOOK.heroes.classes());
        int bands = 0, changed = 0;
        for (int step : new int[]{0, 1}) for (int without = 0; without < classes.size(); without++) {
            List<String> four = new java.util.ArrayList<>(classes);
            four.remove(without);
            for (int who = 0; who < 1 << four.size(); who++) {
                for (int player = -1; player < four.size(); player++) {
                    java.util.Map<Unit, String> idles = new java.util.LinkedHashMap<>();
                    java.util.Map<Unit, List<String>> may = new java.util.HashMap<>();
                    java.util.Set<Unit> own = new java.util.HashSet<>();
                    for (int i = 0; i < four.size(); i++) {
                        Unit u = Unit.hero(k, RulesData.defaults().hero(four.get(i)), 1);
                        if (i == player) {
                            own.add(u);
                            idles.put(u, Hands.idle(Hands.of(LOOK.heroes, four.get(i), step).getFirst()));
                        } else {
                            idles.put(u, LOOK.heroes.in(LOOK.heroes.of(four.get(i)).get(who >> i & 1), step).idle());
                            may.put(u, Clips.defaults().choice(u, "stand").stream().map(Clips.Clip::name).toList());
                        }
                    }
                    java.util.Map<Unit, String> stands = dev.fragment.rpg.stage.Idles.apart(idles, own, may);
                    java.util.Set<String> looks = new java.util.HashSet<>();
                    for (Unit u : idles.keySet()) looks.add(dev.fragment.rpg.stage.Idles.look(stands.getOrDefault(u, idles.get(u))) + " with what stands so: " + idles.get(u));
                    assertEquals(four.size(), looks.size(), four + ", people " + Integer.toBinaryString(who) + ", player " + player + ": " + idles.values() + " and " + stands.values());
                    for (Unit u : stands.keySet()) assertFalse(own.contains(u), "the player's own hero is made to stand otherwise");
                    bands++;
                    changed += stands.size();
                }
            }
        }
        assertTrue(bands == 2 * 5 * 16 * 5 && changed > 0, bands + " bands, " + changed + " stances");
    }
}
