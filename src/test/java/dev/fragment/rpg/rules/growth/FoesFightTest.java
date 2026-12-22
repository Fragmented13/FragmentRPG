package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.TextLog;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.foes.Trick;
import dev.fragment.rpg.rules.foes.Tricked;
import dev.fragment.rpg.rules.foes.Tricks;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Whole fights in every room of the lands, by lot, without growth and with it: a band that gives any order the rules allow
 * ({@link Rolling}). None breaks, a stepped one is the one played at once, five stand at the most, a creature shows its own moves alone,
 * and nothing a trick had on a member is left when the next fight starts.
 */
class FoesFightTest {
    private static final int EACH = Integer.getInteger("foes.fights", 3);

    private static Rules rules(int growth) {
        Rules k = Rules.before();
        k.set("GROWTH", growth);
        k.set("FOES", 2);
        return k;
    }

    private static Stage stage(Rules k, Foes.Room r) {
        int at = r.day().equals("boss") ? 8 : r.day().equals("mini") ? 4 : 3 * Integer.parseInt(r.day()) - 3;
        return Run.plan(k).get(9 * (r.land() - 1) + at);
    }

    private static List<Unit> band(Rules k, long seed, int level) {
        Random lot = new Random(seed);
        if (k.GROWTH != 0) return Rolling.band(k, lot, level);
        List<Unit> out = new ArrayList<>();
        for (String name : List.of("Tank", "Warrior", "Mage", "Healer")) out.add(Unit.hero(k, Rolling.DATA.hero(name), level));
        return out;
    }

    /** Looks at the fight whenever something is told of it. */
    private static final class Watch implements FightLog {
        final Set<Tricked.What> told = EnumSet.noneOf(Tricked.What.class);
        Fight f;

        @Override
        public void turn(Unit u, boolean first) {
            int stand = 0;
            for (Unit e : f.foes) {
                if (e.hp > 0) stand++;
                assertTrue(e.ring == f.ring() && e.tk != null, e.name + " is of this fight");
                Foes.Creature kind = f.k.foes().creature(e.name);
                if (e.trk != null && kind.moves() != null) for (Intent it : e.intents) assertTrue(kind.moves().contains(it.skill.name), e.name + " shows " + it.skill.name);
            }
            assertTrue(stand <= Foes.MOST, stand + " creatures stand");
            for (Unit p : f.party) {
                Unit by = Tricks.tied(p);
                assertTrue(by == null || by.trk == Trick.THREAD && by.hp > 0 && by.tk.who == p, p.name + " is held by who holds it");
                assertTrue(p.flow >= 0, p.name + "'s flow");
            }
        }

        @Override
        public void tricked(Tricked e) {
            told.add(e.what());
            assertFalse(e.line().contains("{"), e.line());
            assertTrue(e.over(f.k.foes()).length() <= 22, e.over(f.k.foes()));
        }
    }

    /** Whom the sword hangs over and whom the thread goes at: never one who is unseen or away while somebody else stands; it draws nothing. */
    @Test
    void anAimOfItsOwnPassesOverWhoIsUnseenOrAway() {
        Rules k = rules(2);
        Stage st = Run.plan(k).get(24);
        List<Unit> band = new ArrayList<>(), side = Foes.stand(k, Rolling.DATA, List.of("Void Fiend", "Spider"), st, 1);
        for (String name : List.of("Tank", "Warrior", "Mage")) {
            Unit u = Unit.hero(k, Rolling.DATA.hero(name), 10);
            Grown.put(k, Rolling.DATA.growth(), u, new Grown.Taken());
            u.maxHp = u.hp = 200;
            u.power = u.magic = 100;
            band.add(u);
        }
        Rng rng = new Rng(1) {
            @Override
            public double unit() {
                if (loose) return 0.5;
                throw new AssertionError("a die is rolled");
            }

            private boolean loose = true;

            @Override
            public long state() {
                loose = false;
                return 0;
            }
        };
        Fight f = new Fight(k, Rolling.DATA, band, side, rng, null, null);
        rng.state();                                        // from here on nothing may be drawn
        Unit tank = band.get(0), warrior = band.get(1), mage = band.get(2), fiend = side.get(0), spider = side.get(1);
        warrior.power = 150;
        warrior.hp = 50;
        List<Unit> got = aims(f, fiend, spider);
        assertEquals(List.of(warrior, warrior), got, "the weakest, and the hardest hitter");
        f.field().wear(warrior, Mark.UNSEEN, 1, warrior, "x");
        assertEquals(List.of(tank, tank), aims(f, fiend, spider), "unseen");
        warrior.worn.clear();
        warrior.at = UnitDef.Rank.AWAY;
        assertEquals(List.of(tank, tank), aims(f, fiend, spider), "away");
        tank.hp = mage.hp = 0;
        assertEquals(List.of(warrior, warrior), aims(f, fiend, spider), "nobody else stands");
        f.close();
    }

    private static List<Unit> aims(Fight f, Unit fiend, Unit spider) {
        fiend.tk.n = 1;                                     // Green Blade was shown: the Headsman is next
        spider.tk.n = 0;
        Intent sword = Tricks.shows(fiend, f.party, f.foes, f.rng), thread = Tricks.shows(spider, f.party, f.foes, f.rng);
        assertEquals("Headsman, Silk Thread", sword.skill.name + ", " + thread.skill.name);
        return List.of(sword.target, thread.target);
    }

    @ParameterizedTest(name = "GROWTH {0}")
    @ValueSource(ints = {0, 2})
    void everyRoomByLot(int growth) {
        Rules k = rules(growth);
        Watch watch = new Watch();
        int won = 0, fights = 0;
        for (Foes.Room r : k.foes().rooms()) {
            for (long seed = 1; seed <= EACH; seed++) {
                List<String> a = new ArrayList<>(), b = new ArrayList<>();
                String where = "room " + r.id() + ", growth " + growth + ", seed " + seed + ": ";
                Stage st = stage(k, r);
                Fight[] two = new Fight[3];
                List<Unit> band = band(k, seed, st.level);
                double[] flows = band.stream().mapToDouble(u -> u.flow).toArray();
                try {
                    two[0] = new Fight(k, Rolling.DATA, band, Foes.stand(k, Rolling.DATA, r.foes(), st, 4), new Rng(seed), new Supplies(3), new TextLog(a::add));
                    two[1] = new Fight(k, Rolling.DATA, band(k, seed, st.level), Foes.stand(k, Rolling.DATA, r.foes(), st, 4), new Rng(seed), new Supplies(3), new TextLog(b::add));
                    two[2] = new Fight(k, Rolling.DATA, band(k, seed, st.level), Foes.stand(k, Rolling.DATA, r.foes(), st, 4), new Rng(seed), new Supplies(3), watch);
                    watch.f = two[2];
                    two[0].play(new Rolling(seed));
                    new Rolling(seed).step(two[1], Integer.MAX_VALUE);
                    two[2].play(new Rolling(seed));
                } catch (AssertionError | RuntimeException e) {
                    throw new AssertionError(where + e + "\n" + String.join("\n", a.subList(Math.max(0, a.size() - 25), a.size())), e);
                }
                assertEquals(String.join("\n", a), String.join("\n", b), where + "stepped and at once");
                assertEquals(two[0].result.tricks, two[2].result.tricks, where + "what the tricks did");
                fights++;
                if (two[0].result.win) won++;
                Fight next = new Fight(k, Rolling.DATA, band, List.of(Unit.enemy(k, Rolling.DATA.enemy("Zombie"), st, k.NORMAL, false, 4)), new Rng(1), null, null);
                for (int i = 0; i < flows.length; i++) {
                    Unit p = next.party.get(i);
                    assertEquals(flows[i], p.flow, 1e-12, where + p.name + "'s flow in the next fight");
                    assertNull(Tricks.tied(p), where + p.name);
                    assertFalse(p.pulled || p.lit || p.at != null, where + p.name + " stands as it should");
                }
                next.close();
            }
        }
        System.out.println("FoesFightTest: growth " + growth + ", " + fights + " fights, " + won + " won; never told: " + EnumSet.complementOf(EnumSet.copyOf(watch.told)));
        assertTrue(watch.told.size() > 45, "a lot that says little: " + watch.told);
    }
}
