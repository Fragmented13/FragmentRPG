package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Every creature of the default road and every beast is shown by our own painting of its head, at the three sizes the screen has for one. */
class FacesTest {
    private final RulesData data = RulesData.defaults();
    private final Look look = Look.load();
    private final Kit kit = Kit.load();

    private List<UnitDef> creatures() {
        List<UnitDef> all = new ArrayList<>(data.enemies());
        all.addAll(data.allies());
        return all;
    }

    @Test
    void everyCreatureOfTheRoadHasAHeadAtThreeSizes() {
        List<String> without = new ArrayList<>();
        for (UnitDef d : creatures()) {
            for (String size : new String[]{"Face_", "FaceS_", "FaceR_"}) if (!kit.has(size + Kit.key(d.name))) without.add(size + Kit.key(d.name));
        }
        assertEquals(List.of(), without, "not in the kit (design/render/creatures5.py, then kit3.py only Face_ FaceS_ FaceR_)");
        for (UnitDef d : creatures()) {
            assertEquals(128, kit.get("Face_" + Kit.key(d.name)).w(), d.name);
            assertEquals(48, kit.get("FaceS_" + Kit.key(d.name)).w(), d.name);
            assertEquals(34, kit.get("FaceR_" + Kit.key(d.name)).w(), d.name);
        }
        assertTrue(creatures().size() >= 11, "the eight enemies and the three beasts are read");
    }

    @Test
    void itIsAskedForFirst() {
        for (UnitDef d : creatures()) {
            Look.UnitLook l = look.unit(d.name);
            BattleHud.Face f = Faces.creature(look, kit, d.name, l == null ? null : l.role());
            assertEquals("Face_" + Kit.key(d.name), f.piece(), d.name);
            assertNull(f.asset(), d.name + " still shows the game's picture");
            assertEquals(f, StagePicture.face(look, kit, d.name, false), d.name + " on the stage's picture");
            assertEquals("FaceS_" + Kit.key(d.name), BattleHud.small(kit, f.piece()));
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
