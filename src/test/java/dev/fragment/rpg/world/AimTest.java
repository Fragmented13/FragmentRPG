package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;
import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Who does it, and to whom ({@link Aim}): the rings are round those the blows land on, and are gone before the first of them does. */
class AimTest {
    private final Kit kit = Kit.load();

    @Test
    void aMoveIsAimedAtThoseItsBlowsLandOn() {
        int struck = 0, several = 0, ours = 0, nobody = 0;
        for (Segment s : RangerPlayTest.runs(Rules.before(), List.of("coop", "solo"), 1, 2)) {
            for (Cue c : s.cues) {
                if (c.kind != Cue.Kind.PANEL || c.unit == null || !c.what.equals("skill-name") && !c.what.equals("title")) continue;
                Aim.Whom w = Aim.whom(s.cues, c);
                if (w == null) {
                    nobody++;
                    continue;
                }
                struck++;
                if (w.targets().size() > 1) several++;
                if (c.unit.side == Unit.PARTY) ours++;
                assertTrue(w.targets().size() <= Aim.RINGS && w.first() >= 0, c.text + " lands " + w.first());
                for (Unit t : w.targets()) assertTrue(t.side != c.unit.side, c.text + " is aimed at a friend");
            }
        }
        assertTrue(struck > 150 && several > 10 && ours > 60 && ours < struck && nobody > 10, struck + " moves strike, " + several + " several, " + ours + " ours, " + nobody + " strike nobody");
    }

    @Test
    void itIsDrawnFromWhatTheMarkupAndTheKitHave() throws Exception {
        Set<String> ids = new HashSet<>(UiCommands.ids(BattleHud.FILES));
        double[] near = {300, 520, 420, 800, 8}, tall = {900, 210, 1080, 620, 12};
        int n = 0;
        for (boolean foe : new boolean[]{false, true}) for (int step = 0; step < 3; step++) for (List<double[]> on : List.of(List.of(tall), List.of(tall, near, tall, near, tall, near))) {
            UICommandBuilder cmd = new UICommandBuilder();
            Aim.draw(cmd, kit, foe, near, on, step);
            Marks.mine(cmd, kit, near, List.of(tall));
            BattleHud.tab(cmd, kit, "FaceR_Mage", foe ? "Mage" : "Nobody", "Your turn");
            BattleHud.tab(cmd, kit, null, null, null);
            Aim.none(cmd);
            n += UiCommands.check(kit, cmd, ids, "an aim");
        }
        assertTrue(n > 200, "only " + n + " commands");
    }

    /** The stone hangs over its own head, clear of another's face, and never on the belt that names the move. */
    @Test
    void theStoneHangsWhereItHidesNobody() {
        double[] me = {500, 520, 620, 820, 8}, behind = {505, 380, 610, 640, 11};
        int[] alone = Marks.over(kit, me, List.of());
        assertNotNull(alone);
        assertEquals(560, alone[0] + alone[2] / 2.0, 1);
        assertTrue(alone[1] + alone[3] <= 520);
        int[] beside = Marks.over(kit, me, List.of(behind));
        if (beside != null) assertTrue(beside[0] + beside[2] - 12 < behind[0] || beside[0] + 12 > behind[2] || beside[1] + beside[3] - 6 < behind[1] || beside[1] > behind[1] + 0.34 * (behind[3] - behind[1]), "it lies on a face");
        assertNull(Marks.over(kit, new double[]{-200, 500, -80, 800, 8}, List.of()), "there is no place for it off the screen");
        assertEquals(110, Aim.side(new double[]{0, 0, 20, 40, 30}));
        assertEquals(230, Aim.side(new double[]{0, 0, 600, 900, 2}));
    }
}
