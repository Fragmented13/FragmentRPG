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

    /** A great blow is wider and higher than the others, and is given the room for it; one that cannot be reached goes dark and says nothing of its health. */
    @Test
    void noMarkLiesOnAnother() {
        List<Marks.Mark> all = new ArrayList<>();
        for (int i = 0; i < 7; i++) {
            all.add(new Marks.Mark(1000 + 60 * i, 580 + 30 * (i % 3), i % 3 == 0 ? "Skull" : "Blade", i % 3 != 0, "24", i % 3 == 0 ? "Glass" : null, 2, 1, i % 3 == 0 ? 2 : 0, 0.7, 0.4, 0).aimed(i % 2 == 0 ? 1 : -1));
        }
        int[][] at = Marks.settle(kit, all, Marks.panels(kit, true));
        for (int i = 0; i < at.length; i++) for (int j = 0; j < i; j++) assertFalse(Marks.lies(at[i], at[j], 0), i + " lies on " + j);
        assertTrue(at[0][2] > at[1][2] && at[0][3] > at[1][3]);
        assertEquals("Off", all.get(1).tone());
        assertEquals(all.get(1).hp(), all.get(1).after(), "a move that does not get there takes nothing");
        assertEquals("Pale", all.get(0).tone(), "a blow that is told and not due only gets ready");
        assertEquals("Red", all.get(2).tone());
    }

    /** Whose turn it is stands at the bar, once: a face in a ring and a name on a cloth, and neither once nobody chooses. */
    @Test
    void whoseTurnItIsStandsAtTheBar() throws Exception {
        UICommandBuilder cmd = new UICommandBuilder();
        for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald", "Bear")) for (String name : List.of("Kit", "Barnaby", "Skeleton Archer")) BattleHud.who(cmd, kit, "FaceM_Mage", cls, name);
        BattleHud.who(cmd, kit, null, null, null);
        for (int gain : new int[]{0, 14, 1200}) for (boolean shield : new boolean[]{false, true}) BattleHud.partyGain(cmd, kit, 1, gain, shield, 40, 96);
        assertTrue(UiCommands.check(kit, cmd, new HashSet<>(UiCommands.ids(BattleHud.FILES)), "whose turn it is") > 100);
        for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald", "Band")) assertTrue(kit.has("Medal_" + cls) && kit.has("Named_" + cls), cls);
        // the ring's face is as large as the ring's hole, and the cloth hangs over the ring's upper edge and over nothing of the first cell
        int[] ring = kit.places.screen("RpgWho"), face = kit.places.screen("RpgWhoFace"), cloth = kit.places.screen("RpgWhoName"), cell = kit.places.screen("RpgK0");
        assertEquals(ring[0] + ring[2] / 2.0, face[0] + face[2] / 2.0, 1);
        assertEquals(ring[0] + ring[2] / 2.0, cloth[0] + cloth[2] / 2.0, 1);
        assertTrue(cloth[1] + cloth[3] > ring[1] && ring[0] + ring[2] <= cell[0], "the ring lies on the first cell");
    }

    /** What an enemy means to do is one shape: red when it strikes this round, pale when it only gets ready or helps its side. */
    @Test
    void aPlanIsOneShape() {
        Deck deck = new Deck(k, dev.fragment.rpg.stage.Actions.defaults(), Look.load(), kit);
        Set<String> shapes = new HashSet<>(), tones = new HashSet<>();
        Unit tank = Unit.hero(k, data.hero("Tank"), 5);
        List<BattleUnit> party = List.of(unit(tank));
        for (var d : data.enemies()) {
            Unit e = Unit.enemy(k, d, Run.plan(k).get(8), k.NORMAL, false, 1);
            BattleUnit body = unit(e);
            double[] box = {900, 300, 1000, 600};
            Marks.Mark none = Marks.of(deck, party, body, box);
            assertEquals("Broken", none.shape(), "nothing planned");
            for (var m : e.def.ai) for (int wind : new int[]{0, 2}) {
                e.intents.clear();
                var plan = new dev.fragment.rpg.rules.Intent(m.skill, tank);
                plan.told = wind > 0;
                plan.wind = wind;
                e.intents.add(plan);
                Marks.Mark x = Marks.of(deck, party, body, box);
                for (String tone : List.of("Red", "Pale", "Off")) assertTrue(kit.has("Plan_" + x.shape() + tone), x.shape() + tone);
                if (wind > 0) assertTrue(x.shape().equals("Skull") && x.tone().equals("Pale") && "Glass".equals(x.side()) && x.left() == wind, x.toString());
                else if (m.skill.kind == Skill.Kind.ATTACK) assertTrue(x.tone().equals("Red") && x.shape().startsWith("Blade") && x.number() != null, x.toString());
                else assertEquals("Pale", x.tone(), x.toString());
                shapes.add(x.shape());
                tones.add(x.tone());
            }
        }
        assertTrue(shapes.containsAll(Set.of("Skull", "Blade", "Blades")), shapes.toString());
        assertEquals(Set.of("Red", "Pale"), tones);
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
