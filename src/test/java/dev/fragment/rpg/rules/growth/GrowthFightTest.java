package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.TextLog;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

/** Whole fights with growth, by lot ({@link Rolling}): none breaks, a stepped one is the one played at once, and none leaves a thread behind. */
class GrowthFightTest {
    private static final int FIGHTS = Integer.getInteger("growth.fights", 400);

    /** Nothing a fight can be in is out of its bounds. */
    private static void sound(Fight f, String where) {
        List<Unit> all = new ArrayList<>(f.party);
        all.addAll(f.foes);
        for (Unit u : all) {
            assertTrue(u.hp >= 0 && u.hp <= u.maxHp, where + u.name + " has " + u.hp + " of " + u.maxHp + " health");
            assertTrue(u.mana >= -1e-9 && u.mana <= u.maxMana + 1e-9, where + u.name + " has " + u.mana + " of " + u.maxMana + " mana");
            assertTrue(u.shield >= -1e-9 && u.uses >= 0 && u.flips >= 0 && u.sides >= 0, where + u.name + ": something is less than nothing");
            assertTrue(u.hp > 0 || u.things.isEmpty(), where + u.name + " has fallen and still has something laid");
            assertNull(u.cast, where + u.name + " still has a move in hand");
        }
        assertTrue(f.field().todo.isEmpty(), where + "something still waits");
    }

    @Test
    void aSteppedFightIsTheOnePlayedAtOnce() {
        int won = 0, asked = 0;
        for (int seed = 1; seed <= FIGHTS; seed++) {
            List<String> a = new ArrayList<>(), b = new ArrayList<>();
            Fight one = Rolling.fight(seed, new TextLog(a::add)), two = Rolling.fight(seed, new TextLog(b::add));
            String where = "seed " + seed + ": ";
            try {
                one.play(new Rolling(seed));
                asked += new Rolling(seed).step(two, Integer.MAX_VALUE);
            } catch (AssertionError | RuntimeException e) {
                throw new AssertionError(where + e + "\n" + String.join("\n", a.subList(Math.max(0, a.size() - 30), a.size())), e);
            }
            assertTrue(one.over() && two.over(), where + "not over");
            for (int i = 0; i < Math.min(a.size(), b.size()); i++) assertEquals(a.get(i), b.get(i), where + "line " + (i + 1));
            assertEquals(a.size(), b.size(), where + "lines");
            sound(one, where);
            if (one.result.win) won++;
        }
        System.out.println("GrowthFightTest: " + FIGHTS + " fights by lot, " + won + " won, " + asked + " answers when stepped");
        assertTrue(won > FIGHTS / 20 && won < FIGHTS, "a lot that says little: " + won + " of " + FIGHTS + " won");
    }

    private static long threads() {
        return Thread.getAllStackTraces().keySet().stream().filter(t -> t.getName().equals("a fight")).count();
    }

    @Test
    void aFightThatIsLeftLeavesNothingBehind() throws Exception {
        List<Fight> left = new ArrayList<>();
        for (int seed = 1; seed <= 60; seed++) {
            Fight f = Rolling.fight(seed, null);
            new Rolling(seed).step(f, seed % 9);
            f.close();
            f.close();
            assertEquals(Fight.Ask.NONE, f.asks(), "a closed fight asks nothing");
            if (!f.over()) assertThrows(IllegalStateException.class, f::advance, "a closed fight goes no further");
            left.add(f);
        }
        java.lang.reflect.Field grown = Fight.class.getDeclaredField("grown");
        grown.setAccessible(true);
        for (Fight f : left) {
            Object g = grown.get(f);
            var runs = g.getClass().getDeclaredMethod("runs");
            runs.setAccessible(true);
            assertFalse((Boolean) runs.invoke(g), "its thread is gone");
        }
        assertEquals(0, threads(), "no fight's thread is left");
    }

    @Test
    void whatGoesWrongInAFightReachesWhoStepsIt() {
        class Breaks implements FightLog {
            int rolls;

            @Override
            public void rolled(Roll roll) {
                if (++rolls == 5) throw new UnsupportedOperationException("the fifth roll");
            }
        }
        Fight f = Rolling.fight(3, new Breaks());
        RuntimeException e = assertThrows(UnsupportedOperationException.class, () -> new Rolling(3).step(f, Integer.MAX_VALUE));
        assertEquals("the fifth roll", e.getMessage());
        assertThrows(IllegalStateException.class, f::advance, "and it goes no further");
        f.close();
        Fight g = Rolling.fight(3, new Breaks());
        assertThrows(UnsupportedOperationException.class, () -> g.play(new Rolling(3)));
    }

    @Test
    void whatAFightTellsIsWhatItsLogSays() {
        Set<Grew.What> told = java.util.EnumSet.noneOf(Grew.What.class);
        for (int seed = 1; seed <= FIGHTS; seed++) {
            Fight f = Rolling.fight(seed, new FightLog() {
                @Override
                public void grew(Grew e) {
                    told.add(e.what());
                }
            });
            f.play(new Rolling(seed));
        }
        Set<Grew.What> never = java.util.EnumSet.complementOf(java.util.EnumSet.copyOf(told));
        System.out.println("GrowthFightTest: kinds of events never told in " + FIGHTS + " fights: " + never);
    }
}
