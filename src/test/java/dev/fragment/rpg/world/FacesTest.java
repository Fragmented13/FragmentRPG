package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Foes;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Every creature that is fought and every beast is shown by our own painting of its head, at the three sizes the screen has for one. */
class FacesTest {
    private final RulesData data = RulesData.defaults();
    private final Look look = Look.load();
    private final Kit kit = Kit.load();

    /** The default road's enemies and the beasts, then the enemies of the three lands (FOES), by the rules' names. */
    private List<String> creatures() {
        Set<String> all = new LinkedHashSet<>();
        for (UnitDef d : data.enemies()) all.add(d.name);
        for (UnitDef d : data.allies()) all.add(d.name);
        assertTrue(all.size() >= 10 && all.containsAll(List.of("Wolf", "Bear", "Owl", "Trork Chieftain")), "the eight enemies and the three beasts are read: " + all);
        for (Foes.Creature c : Foes.defaults().creatures()) all.add(c.name());
        assertTrue(all.size() >= 38, "the three lands' creatures are read: " + all.size());
        return List.copyOf(all);
    }

    @Test
    void everyCreatureHasAHeadAtThreeSizes() {
        List<String> wrong = new ArrayList<>();
        for (String name : creatures()) {
            for (var e : Map.of("Face_", 128, "FaceS_", 48, "FaceR_", 34).entrySet()) {
                String piece = e.getKey() + Kit.key(name);
                if (!kit.has(piece)) wrong.add(piece + " is not in the kit");
                else if (kit.get(piece).w() != e.getValue() || kit.get(piece).h() != e.getValue()) wrong.add(piece + " is " + kit.get(piece).w() + " by " + kit.get(piece).h());
            }
        }
        assertEquals(List.of(), wrong, "design/render/creatures5.py draws them; python3 kit3.py only Face_ FaceS_ FaceR_ puts them into the kit");
    }

    @Test
    void itIsAskedForFirst() {
        for (String name : creatures()) {
            Look.UnitLook l = look.unit(name);
            BattleHud.Face f = Faces.creature(look, kit, name, l == null ? null : l.role());
            assertEquals("Face_" + Kit.key(name), f.piece(), name);
            assertNull(f.asset(), name + " still shows the game's picture");
            assertEquals(f, StagePicture.face(look, kit, name, false), name + " on the stage's picture");
            assertEquals("FaceS_" + Kit.key(name), BattleHud.small(kit, f.piece()));
        }
    }

    /** One we have not painted keeps what it had: the game's picture of its body, and with no body a plain mark. */
    @Test
    void oneWithoutAPaintingKeepsTheGamesPicture() {
        BattleHud.Face game = Faces.creature(look, kit, "Nobody We Painted", "Wolf_Black");
        assertEquals("Icons/ModelsGenerated/Wolf_Black.png", game.asset());
        assertNull(game.piece());
        assertEquals("Mark_Skull", Faces.creature(look, kit, "Nobody We Painted", null).piece());
    }
}
