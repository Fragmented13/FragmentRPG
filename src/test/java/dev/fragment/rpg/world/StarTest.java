package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Moments;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Every boss and mini boss has a block of their own, with their own head, and it says what they are about to become; what a player clicks is where it is drawn. */
class StarTest {
    private final FoeScenes s = new FoeScenes();
    private static final List<String> STARS = List.of("Aberrant Brute", "Trork Chieftain", "Hedera", "Firesteel Golem", "Feastmaster", "Voidtaken Bear", "Void Guardian", "Great Void Eye");

    private BattleUnit unit(String name) {
        int land = 1;
        for (var r : s.k.foes().rooms()) if (r.foes().contains(name)) land = r.land();
        return s.fought(land, List.of(name)).foes().getFirst();
    }

    @Test
    void everyOneTheMomentsNameHasAHead() {
        for (String n : Moments.defaults().stars().keySet()) assertTrue(STARS.contains(n), n + " has scenes and no block of its own");
        for (String n : STARS) {
            BattleUnit u = unit(n);
            BattleHud.Boss b = Star.of(s.deck, u);
            assertNotNull(b, n);
            assertTrue(s.kit.has("Boss_" + b.key()) && s.kit.has("Word_" + b.key()), n);
            assertEquals(s.kit.get("Boss_" + b.key()).w(), s.kit.places.at("RpgBossHead").w(), n);
            int name = s.kit.places.at("RpgBossTitle").w();
            assertTrue(s.kit.get("Word_" + b.key()).w() <= name + 12, n + " is " + s.kit.get("Word_" + b.key()).w() + " wide in " + name);
            assertFalse(b.rages(), n + " rages from the start");
            u.shownHp = 1;
            assertEquals(b.half() > 0, Star.of(s.deck, u).rages(), n);
        }
        assertNull(Star.of(s.deck, unit("Wolf")));
    }

    @Test
    void whatBuildsUpIsReadOffThePlatesWords() {
        BattleUnit u = unit("Aberrant Brute");
        u.marks.clear();
        u.marks.add("bloat 1/2");
        BattleHud.Boss b = Star.of(s.deck, u);
        assertEquals("Bloat 1 2", b.pip() + " " + b.on() + " " + b.of());
        u.marks.clear();
        u.marks.add("bloated");
        b = Star.of(s.deck, u);
        assertTrue(b.on() == b.of() && b.of() > 0, b.toString());
        u = unit("Firesteel Golem");
        u.marks.clear();
        u.marks.add("Heat 2 of 3");
        b = Star.of(s.deck, u);
        assertEquals("Heat 2 3", b.pip() + " " + b.on() + " " + b.of());
        u = unit("Void Guardian");
        u.marks.clear();
        u.marks.add("Sword: 1 hit left");
        b = Star.of(s.deck, u);
        assertEquals("Blade 4 5", b.pip() + " " + b.on() + " " + b.of());
    }

    @Test
    void theBlockAndTheRowsUnderItKeepClearOfOneAnother() throws Exception {
        Set<String> ids = new HashSet<>(UiCommands.ids(BattleHud.FILES));
        for (String n : STARS) {
            BattleUnit u = unit(n);
            for (BattleHud.Omen o : new BattleHud.Omen[]{null, new BattleHud.Omen("Earthsplitter", "Mini_Earthsplitter", 1, 3, 6), new BattleHud.Omen("Mountain Slam", "Mini_Slam", 2, 0, 0)}) {
                BattleHud.Boss b = Star.of(s.deck, u), told = new BattleHud.Boss(b.key(), b.great(), b.half(), o != null, b.pip(), b.on(), b.of(), o);
                List<BattleHud.Foe> all = new ArrayList<>();
                all.add(new BattleHud.Foe("Goblin Miner", 40, 60, 50, false, List.of(new BattleHud.Status("St_Burn", null), new BattleHud.Status("St_Chill", null), new BattleHud.Status("St_Guard", null)), 1, true, "Pick stuck"));
                all.add(new BattleHud.Foe(n, 1288, 1300, 1300, true, List.of(new BattleHud.Status("St_Burn", null), new BattleHud.Status("St_Chill", null), new BattleHud.Status("St_Stagger", null)), -1, true, "Heat 2 of 3", told));
                for (int i = 0; i < 4; i++) all.add(new BattleHud.Foe("Trork Doctor Witch", 40, 60, 40, i == 1, List.of(), 0, i != 2, i == 3 ? "In your back row" : ""));
                UICommandBuilder cmd = new UICommandBuilder();
                BattleHud.foes(cmd, s.kit, all);
                UiCommands.check(s.kit, cmd, ids, n);
                int[][] at = BattleHud.foeRects(s.kit, all);
                assertNull(at[4]);
                int[] list = s.kit.places.screen("RpgFoes");
                for (int i = 0; i < at.length; i++) {
                    if (at[i] == null) continue;
                    assertTrue(at[i][0] >= list[0] && at[i][1] >= list[1] && at[i][0] + at[i][2] <= list[0] + list[2] && at[i][1] + at[i][3] <= list[1] + list[3], n + ": plate " + i + " leaves the list");
                    for (int j = 0; j < i; j++) {
                        if (at[j] == null) continue;
                        int w = Math.min(at[i][0] + at[i][2], at[j][0] + at[j][2]) - Math.max(at[i][0], at[j][0]), h = Math.min(at[i][1] + at[i][3], at[j][1] + at[j][3]) - Math.max(at[i][1], at[j][1]);
                        assertTrue(w <= 0 || h <= 0, n + ": plates " + j + " and " + i + " lie on one another");
                    }
                }
            }
        }
    }
}
