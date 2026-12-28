package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Moments;

import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Every boss and mini boss has a plate of their own, with their own head, and it says what they are about to become. */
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
            BattleHud.Boss b = Star.of(s.deck, u, false);
            assertNotNull(b, n);
            assertTrue(s.kit.has("Boss_" + b.key()) && s.kit.has("Word_" + b.key()), n);
            assertEquals(s.kit.get("Boss_" + b.key()).w(), s.kit.places.at("RpgBossHead").w(), n);
            int name = s.kit.places.at("RpgBossTitle").w();
            assertTrue(s.kit.get("Word_" + b.key()).w() <= name + 12, n + " is " + s.kit.get("Word_" + b.key()).w() + " wide in " + name);
            assertFalse(b.rages(), n + " rages from the start");
            u.shownHp = 1;
            assertEquals(b.half() > 0, Star.of(s.deck, u, false).rages(), n);
        }
        assertNull(Star.of(s.deck, unit("Wolf"), false));
        assertFalse(Star.has(s.deck, unit("Wolf")));
    }

    @Test
    void whatBuildsUpIsReadOffThePlatesWords() {
        BattleUnit u = unit("Aberrant Brute");
        u.marks.clear();
        u.marks.add("bloat 1/2");
        BattleHud.Boss b = Star.of(s.deck, u, false);
        assertEquals("Bloat 1 2", b.pip() + " " + b.count() + " " + b.of());
        u.marks.clear();
        u.marks.add("bloated");
        b = Star.of(s.deck, u, false);
        assertTrue(b.count() == b.of() && b.of() > 0, b.toString());
        u = unit("Firesteel Golem");
        u.marks.clear();
        u.marks.add("Heat 2 of 3");
        b = Star.of(s.deck, u, false);
        assertEquals("Heat 2 3", b.pip() + " " + b.count() + " " + b.of());
        u = unit("Void Guardian");
        u.marks.clear();
        u.marks.add("Sword: 1 hit left");
        b = Star.of(s.deck, u, false);
        assertEquals("Blade 4 5", b.pip() + " " + b.count() + " " + b.of());
    }

    /** What he winds up stands over his head as every enemy's plan does, and what his pips count is not said again among what is on him. */
    @Test
    void hisPlateSaysNothingTwice() throws Exception {
        Set<String> ids = new HashSet<>(UiCommands.ids(BattleHud.FILES));
        for (String n : STARS) {
            BattleUnit u = unit(n);
            u.marks.clear();
            u.marks.addAll(List.of("winds up 3", "burn", "bloat 1/2", "broken", "chill"));
            BattleHud.Boss b = Star.of(s.deck, u, true);
            assertEquals(List.of("St_Burn", "St_Chill"), b.on().stream().map(BattleHud.Status::piece).sorted().toList(), n);
            Marks.Mark m = Marks.of(s.deck, List.of(), u, new double[]{800, 300, 900, 600});
            assertTrue(m.hp() < 0, n + "'s health is on his plate and over his head");
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.boss(cmd, s.kit, b);
            BattleHud.boss(cmd, s.kit, null);
            UiCommands.check(s.kit, cmd, ids, n);
        }
        assertTrue(Marks.of(s.deck, List.of(), unit("Wolf"), new double[]{800, 300, 900, 600}).hp() > 0, "whoever has no plate has a line over the head");
    }
}
