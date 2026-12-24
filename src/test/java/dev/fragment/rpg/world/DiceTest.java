package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.DiceShow;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Throw;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The die in its dish says what the rules did: the face they kept, and of each of the twenty what it would have done; and every throw there is can be drawn. */
class DiceTest {
    private final Kit kit = Kit.load();
    private final RulesData data = RulesData.defaults();

    /** Every roll of so many fights, as it is told. */
    private List<Object[]> rolls(Rules k, int fights) {
        List<Object[]> out = new ArrayList<>();
        String[][] foes = {{"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}, {"Wolf", "Aberrant Brute"}, {"Trork Chieftain", "Trork Doctor Witch", "Wolf"}};
        for (int i = 0; i < fights; i++) {
            List<Unit> mine = new ArrayList<>(), theirs = new ArrayList<>();
            for (String c : new String[]{"Tank", "Warrior", i % 2 == 0 ? "Mage" : "Ranger", "Healer"}) mine.add(Unit.hero(k, data.hero(c), 7));
            for (String e : foes[i % foes.length]) theirs.add(Unit.enemy(k, data.enemy(e), Run.plan(k).get(8), k.NORMAL, false, 1));
            Fight f = new Fight(k, data, mine, theirs, new Rng(40 + i), new Supplies(2), new FightLog() {
                @Override
                public void rolled(Roll r) {
                    out.add(new Object[]{r, Throw.of(k, r)});
                }
            });
            SimPlayer sim = new SimPlayer(k, data);
            for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, sim, u);
        }
        return out;
    }

    @Test
    void theRingSaysWhatTheRulesDo() {
        int one = 0, two = 0, halves = 0, crits = 0, several = 0;
        for (Rules k : List.of(Rules.play(), Rules.before())) {
            for (Object[] x : rolls(k, 24)) {
                Roll r = (Roll) x[0];
                Throw t = (Throw) x[1];
                assertNotNull(t.ring(), r.diceText());
                assertEquals(20, t.ring().length());
                assertEquals(r.actor.side == Unit.ENEMIES, t.foe());
                if (t.stones().size() > 1) two++;
                if (r.readings.size() != 1) {
                    several++;
                    continue;
                }
                Roll.Reading a = r.readings.getFirst();
                assertEquals(a.kept, t.stones().getFirst().face(), r.diceText());
                if (r.again != 0) continue;
                char want = switch (a.degree) {
                    case Dice.CRIT -> Throw.CRIT;
                    case Dice.HIT -> Throw.HIT;
                    case Dice.GRAZE -> Throw.HALF;
                    default -> a.kept == 1 ? Throw.ONE : Throw.MISS;
                };
                assertEquals(want, t.did(), r.skill.name + " at " + a.target.name + ", " + r.diceText() + ", needs " + a.need() + ": " + t.ring());
                if (want == Throw.HALF) halves++;
                if (want == Throw.CRIT) crits++;
                one++;
            }
        }
        assertTrue(one > 300 && two > 60 && halves > 60 && crits > 30 && several > 20, one + ", " + two + ", " + halves + ", " + crits + ", " + several);
    }

    @Test
    void everyThrowIsDrawnFromWhatTheMarkupAndTheKitHave() throws Exception {
        Set<String> ids = new HashSet<>(UiCommands.ids(BattleHud.FILES));
        ids.addAll(UiCommands.ids(BattleHud.PAGES));
        List<Throw> all = new ArrayList<>();
        for (int f = 1; f <= 20; f++) for (boolean foe : new boolean[]{false, true}) all.add(HudScenes.thrown(f, f % 3 == 0 ? 21 - f : 0, 2 + (f * 7) % 19, f % 2 == 0, foe));
        for (Object[] x : rolls(Rules.play(), 3)) all.add((Throw) x[1]);
        for (String s : List.of("thrown 20:15:plain 20:6:plain", "thrown 20:10:pair 20:4:plain 20:10:pair 20:17:plain 20:20:plain", "thrown 20:3:shut", "turned 20:19:plain:2", "against 20:7:plain 20:14:wins", "against 20:14:plain 20:7:fails",
                "contest 20:14:wins 20:9:fails", "contest 20:3:fails 20:18:wins", "waits 20:20:gold", "waits 20:4:gold 20:9:gold 20:17:gold", "taken 20:18:plain", "faces 20:1:shut:5", "faces 20:16:gold:20")) {
            DiceShow d = DiceShow.read(s);
            assertNotNull(d, s);
            all.add(Throw.of(d, false));
            all.add(Throw.of(d, true));
        }
        int n = 0;
        for (Throw t : all) {
            UICommandBuilder cmd = new UICommandBuilder();
            BattleHud.ribbon(cmd, kit, "Mini_Fireball", n % 2 == 0 ? "Frost Bolt" : "Kneeling Chant", null, t, n % 5 == 0);
            Throws.air(cmd, kit, Throws.RIBBON, t);
            for (double p = 0; p <= 1; p += 0.25) Throws.fall(cmd, kit, Throws.RIBBON, t, p);
            Throws.lie(cmd, kit, Throws.RIBBON, t);
            for (int i = 0; i <= Throws.LAST; i++) Throws.settle(cmd, kit, Throws.RIBBON, t, i, false);
            Throws.settle(cmd, kit, Throws.RIBBON, t, Throws.LAST, true);
            BattleHud.ribbon(cmd, kit, null, null, null);
            n += UiCommands.check(kit, cmd, ids, "a throw: " + t);
        }
        assertTrue(n > 5000, "only " + n + " commands");
    }

    /** The belt with a move's name ends where its die begins, and neither lies under the turn rail's tag nor over the enemies' list. */
    @Test
    void theBeltAndTheDishKeepClearOfTheRest() {
        int[] dish = kit.places.screen("RpgDish"), ribbon = kit.places.screen("RpgRibbon"), foes = kit.places.screen("RpgF0"), rail = kit.places.screen("RpgRail"), tag = kit.places.screen("RpgRailTag");
        assertEquals(Sight.W / 2, dish[0] + dish[2] / 2, 1);
        int round = kit.places.at("RpgRound").w() + 16, first = rail[0] + BattleHud.FIRST + round, large = kit.get("Pennant_NowAlly").w();
        assertTrue(first + large + 40 < dish[0], "the acting pennant ends at " + (first + large) + ", the dish begins at " + dish[0]);
        assertTrue(dish[1] >= rail[1] + kit.places.at("RpgR0").top() + kit.get("Pennant_Ally").h() + 8, "the dish hangs into the pennants");
        for (String name : List.of("Earthsplitter", "Hold the Line", "Kneeling Chant", "Mountain Slam", "Change of Heart")) {
            int w = Math.max(BattleHud.roomy(kit, name, BattleHud.RIBBON_PX), kit.has("Word_" + Kit.key(name)) ? kit.get("Word_" + Kit.key(name)).w() : 0) + 64 + 14;
            assertTrue(dish[0] + dish[2] + w < foes[0] - Marks.NARROW, name + " reaches the enemies' list");
            assertTrue(dish[0] - w > ribbon[0], name + " leaves the ribbon's place");
        }
        assertTrue(tag[1] + tag[3] <= kit.places.screen("RpgRibbonAll")[1] + 2, "the belt lies under the rail's tag");
    }
}
