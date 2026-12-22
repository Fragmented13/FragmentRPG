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
        for (String cls : LOOK.heroes.classes()) {
            List<String> hands = Hands.of(LOOK.heroes, cls);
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
        Rules k = Rules.play();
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
}
