package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import org.joml.Vector3d;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Whose turn it is, and what the raised move would do before it is made: the same terms the die is read against, the same numbers the blow takes. */
class TurnTest {
    private final Kit kit = Kit.load();
    private final RulesData data = RulesData.defaults();
    private final Rules k = Rules.play();

    private BattleUnit unit(Unit u) {
        BattleUnit b = new BattleUnit(u, false, null, new Vector3d(), 0);
        b.shownHp = (int) Math.round(u.hp);
        return b;
    }

    @Test
    void theForecastIsWhatTheRulesWouldDo() {
        int n = 0, falls = 0;
        Set<Integer> needs = new HashSet<>();
        for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger")) for (int level : new int[]{1, 5, 9}) {
            Unit me = Unit.hero(k, data.hero(cls), level);
            me.team = List.of(me);
            for (String e : List.of("Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer", "Wolf", "Aberrant Brute")) {
                Unit it = Unit.enemy(k, data.enemy(e), Run.plan(k).get(8), k.NORMAL, false, 1);
                it.team = List.of(it);
                for (double share : new double[]{1, 0.1}) {
                    it.hp = (int) Math.max(1, Math.round(it.maxHp * share));
                    BattleUnit body = unit(it);
                    for (Skill s : me.kit) {
                        if (s.kind != Skill.Kind.ATTACK) continue;
                        Marks.Cast c = Marks.cast(k, me, body, s);
                        Dice.Terms t = Dice.rolled(k, me, it, s, false);
                        assertEquals(Math.clamp(t.need() + t.off(), 2, 20), c.need(), s.name + " at " + e);
                        assertEquals(Integer.signum(t.mode()), c.mode());
                        assertEquals(Math.max(1, Math.round(Dice.damage(k, me, it, s))), c.blow());
                        assertEquals(Math.round(Dice.damage(k, me, it, s)) >= body.shownHp, c.fells(), s.name + " at " + e + " with " + body.shownHp + " takes " + c.blow());
                        assertTrue(kit.has("El_" + c.element()) || kit.has("El_Steel"));
                        needs.add(c.need());
                        if (c.fells()) falls++;
                        n++;
                    }
                }
            }
        }
        assertTrue(n > 300 && falls > 40 && needs.size() > 4, n + " casts, " + falls + " fall, needs " + needs);
    }

    @Test
    void aMendGivesNoMoreThanIsMissing() {
        Unit healer = Unit.hero(k, data.hero("Healer"), 5), tank = Unit.hero(k, data.hero("Tank"), 5), mage = Unit.hero(k, data.hero("Mage"), 5);
        List<BattleUnit> band = new ArrayList<>(List.of(unit(healer), unit(tank), unit(mage)));
        band.get(1).shownHp -= 40;
        band.get(2).shownHp -= 3;
        Skill mend = healer.kit.stream().filter(s -> s.kind == Skill.Kind.HEAL).findFirst().orElseThrow(), blow = healer.kit.stream().filter(s -> s.kind == Skill.Kind.ATTACK).findFirst().orElseThrow();
        int[] g = Marks.gains(k, band, healer, mend);
        assertEquals(0, g[0]);
        assertTrue(g[1] > 5 && g[1] <= 40, "the Tank gets " + g[1]);
        assertEquals(3, g[2]);
        assertArrayEquals(new int[3], Marks.gains(k, band, healer, blow));
        assertArrayEquals(new int[3], Marks.gains(k, band, healer, null));
    }

    /** A told blow and one the raised move can hit stand out round their plates, and are given the room for it. */
    @Test
    void noMarkLiesOnAnother() {
        List<Marks.Mark> all = new ArrayList<>();
        for (int i = 0; i < 7; i++) {
            Marks.Cast c = new Marks.Cast(11, 0, 24, "Fire", BattleHud.INK, i == 2);
            all.add(new Marks.Mark(1000 + 60 * i, 380 + 30 * (i % 3), "Mini_Bite", "24", null, "Aim_All", i % 3 == 0, 2, 1, 2, 0.7, 0, 0.4, 0, c).aimed(i % 2 == 0 ? 1 : -1));
        }
        int[][] at = Marks.settle(kit, all, Marks.panels(kit, 5));
        for (int i = 0; i < at.length; i++) for (int j = 0; j < i; j++) {
            int[] a = Marks.whole(at[i], all.get(i).out()), b = Marks.whole(at[j], all.get(j).out());
            assertFalse(a[0] < b[0] + b[2] && b[0] < a[0] + a[2] && a[1] < b[1] + b[3] && b[1] < a[1] + a[3], i + " lies on " + j);
        }
        assertNull(all.get(1).cast(), "one that cannot be reached has no forecast");
        assertNotNull(all.get(0).cast());
    }

    /** The arrow hangs over its own head, clear of another's face; the tab says whose skills the bar shows. */
    @Test
    void theArrowHangsWhereItHidesNobody() throws Exception {
        double[] me = {500, 520, 620, 820, 8}, behind = {505, 380, 610, 640, 11};
        int[] alone = Marks.over(kit, me, List.of());
        assertNotNull(alone);
        assertEquals(560, alone[0] + alone[2] / 2.0, 1);
        assertTrue(alone[1] + alone[3] <= 520);
        int[] beside = Marks.over(kit, me, List.of(behind));
        if (beside != null) assertTrue(beside[0] + beside[2] - 12 < behind[0] || beside[0] + 12 > behind[2] || beside[1] + beside[3] - 6 < behind[1] || beside[1] > behind[1] + 0.34 * (behind[3] - behind[1]), "it lies on a face");
        assertNull(Marks.over(kit, new double[]{-200, 500, -80, 800, 8}, List.of()), "there is no place for it off the screen");
        UICommandBuilder cmd = new UICommandBuilder();
        Marks.mine(cmd, kit, me, List.of(behind));
        Marks.mine(cmd, kit, null, List.of());
        for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald", "Bear")) BattleHud.tab(cmd, kit, "FaceR_Mage", cls, "Your turn");
        BattleHud.tab(cmd, kit, null, null, null);
        for (int gain : new int[]{0, 14, 1200}) for (boolean shield : new boolean[]{false, true}) BattleHud.partyGain(cmd, kit, 1, gain, shield, 40, 96);
        assertTrue(UiCommands.check(kit, cmd, new HashSet<>(UiCommands.ids(BattleHud.FILES)), "whose turn it is") > 30);
    }

    /** Why a cell is shut is told by a picture: a drop with the mana that is missing, a lock over its level. */
    @Test
    void aShutCellSaysWhy() {
        Unit u = Unit.hero(k, data.hero("Mage"), 3);
        u.mana = 1;
        Deck deck = new Deck(k, dev.fragment.rpg.stage.Actions.defaults(), Look.load(), kit);
        int poor = 0, later = 0;
        for (int i = 0; i < 5; i++) {
            BattleHud.Cell c = deck.cell(u, i, 0);
            if (c.lack() != null) {
                poor++;
                assertEquals((int) Math.ceil(u.kit.get(i).cost - 1.0), Integer.parseInt(c.lack()));
            }
            if (c.later()) later++;
            assertFalse(c.lack() != null && c.later());
            assertFalse(c.evolved());
        }
        assertTrue(poor > 0 && later > 0, poor + " cannot be paid, " + later + " come later");
    }
}
