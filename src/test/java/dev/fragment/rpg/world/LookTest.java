package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;

import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

/**
 * look.json and clips.json against the rules' data: a shown name is given for a move its unit really has, a flight is
 * named for an element, and the hero has what it needs to fall and lie (P3.0, faults 2, 4 and 7).
 */
class LookTest {
    private final Look look = Look.load();
    private final RulesData data = RulesData.defaults();
    private final Kit kit = Kit.load();

    @Test
    void aShownNameIsForAMoveItsUnitHas() {
        assertEquals("Chop", look.shown("Trork Warrior", "Bite"));
        assertEquals("Heavy Swing", look.shown("Trork Warrior", "Heavy Swing"));
        assertEquals("Bite", look.shown("Wolf", "Bite"));
        assertEquals("Bite", look.shown(null, "Bite"));
        assertNull(look.shown("Wolf", null));
        int seen = 0;
        JsonObject names = look.look.getAsJsonObject("names");
        for (Map.Entry<String, JsonElement> unit : names.entrySet()) {
            if (unit.getKey().equals("about")) continue;
            UnitDef def = def(unit.getKey());
            assertNotNull(def, "look.json names a unit the rules do not have: " + unit.getKey());
            Set<String> moves = new HashSet<>();
            for (UnitDef.Move m : def.ai) moves.add(m.skill.name);
            for (UnitDef.Learn l : def.kit) moves.add(l.skill.name);
            if (def.sig != null) moves.add(def.sig.name);
            for (Map.Entry<String, JsonElement> move : unit.getValue().getAsJsonObject().entrySet()) {
                assertTrue(moves.contains(move.getKey()), unit.getKey() + " has no move named " + move.getKey());
                String shown = move.getValue().getAsString();
                // what it shows must have its picture and its baked words: a renamed move is renamed to look right
                String key = look.moveKey(shown);
                assertNotNull(key, "the shown name " + shown + " has no key in look.json kit.moves");
                assertTrue(kit.has("Skill_" + key) && kit.has("Caps_" + key), "the kit has no picture or no words for " + shown);
                seen++;
            }
        }
        assertTrue(seen >= 1);
    }

    private UnitDef def(String name) {
        for (UnitDef d : data.enemies()) if (d.name.equals(name)) return d;
        for (UnitDef d : data.allies()) if (d.name.equals(name)) return d;
        for (UnitDef d : data.heroes()) if (d.name.equals(name)) return d;
        return null;
    }

    @Test
    void aBoltFliesForTheElementsThatHaveAModel() {
        assertEquals("Arrow_Crude", look.flight("plain"));
        assertEquals("Ability_ChargedShot_Bolt", look.flight("ice"));
        assertEquals("Fireball", look.flight("fire"));
        assertNull(look.flight("arcane"));
        assertNull(look.flight("about"));
        assertNull(look.flight(null));
    }

    @Test
    void aStandInCanBeTriedByNameAndOnlyANameThatIsThere() {
        Look l = Look.load();
        assertNull(l.name("flight.ice", "Ice_Ball"));
        assertEquals("Ice_Ball", l.flight("ice"));
        assertNull(l.name("effects.land.ice", "Effect_Snow_Impact"));
        assertEquals("Effect_Snow_Impact", l.effect("land", "ice"));
        assertNotNull(l.name("flight.water", "Ice_Ball"), "a key that is not there is refused");
        assertNotNull(l.name("flight", "Ice_Ball"));
        assertNotNull(l.name("kit.heads.Wolf_Black", "x"), "what is not a name is refused");
        assertEquals("Ability_ChargedShot_Bolt", look.flight("ice"), "another copy of the file is untouched");
    }

    @Test
    void theHeroCanFallAndLie() {
        assertNotNull(look.player.clips().get("down"), "the player has no down clip: the hero would stand at 0 health");
        assertNotNull(look.player.clips().get("lie"), "the player has no lying clip: the hero would stand up again");
        assertNull(look.player.clips().get("down").set(), "the hero's down clip is one of its model's own sets");
        assertTrue(look.player.downMs() >= 300 && look.player.downMs() <= 700, "the hero's fall lasts " + look.player.downMs() + " ms");
    }
}
