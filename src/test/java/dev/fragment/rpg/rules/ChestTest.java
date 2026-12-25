package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.growth.Hoard;
import dev.fragment.rpg.rules.growth.Treasure;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.rules.sim.SimTraveller;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;

/**
 * The chest a won fight leaves on a journey (Rules.THINGS), as the world side asks for it: what stands behind the enemies, what lies over it, taking one
 * and going on without; the save; a lost fight. What lies there is held to the model by {@link dev.fragment.rpg.rules.growth.TreasureTest}.
 */
class ChestTest {
    private static final RulesData D = RulesData.defaults();
    private static final Treasure ALL = D.treasure();

    private static Rules rules() {
        Rules k = Rules.play();
        k.set("THINGS", 1);
        return k;
    }

    private static Journey journey(Rules k, String kind, long seed) {
        return new Journey(k, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
    }

    /** The first seed whose journey, set down at a stop, is as wanted. */
    private static Journey find(int land, int day, int stop, Predicate<Journey> wanted) {
        for (long seed = 1; seed < 4000; seed++) {
            Journey j = journey(rules(), "coop", seed);
            j.jump(land, day, stop);
            if (wanted.test(j)) return j;
        }
        throw new IllegalStateException("no such journey");
    }

    private static Fight begin(Journey j) {
        List<Met> may = j.ahead().may();
        j.arrive(may.contains(Met.SEEN) ? Met.SEEN : may.get(0), -1, -1);
        return j.fight(null);
    }

    /** The enemies met and struck down by hand; the band as it was before, whatever it wears. */
    private static Journey.Told win(Journey j) {
        Fight f = begin(j);
        for (Unit u : f.foes) {
            u.hp = u.maxHp = 1;
            u.power = u.magic = 0;
        }
        f.play(new SimPlayer(j.k, D));
        assertTrue(f.over() && f.result.win);
        return j.fought(f);
    }

    private static void lose(Journey j) {
        Fight f = begin(j);
        for (Unit u : f.foes) {
            u.hp = u.maxHp = 99999;
            u.power = u.magic = 9999;
        }
        f.play(new SimPlayer(j.k, D));
        assertTrue(f.over() && !f.result.win);
        j.fought(f);
    }

    /** Every question between two stops answered, as the simulated player does. */
    private static void picks(Journey j) {
        SimTraveller t = new SimTraveller(j.k, D);
        while (j.step() == Journey.Step.PICK) t.step(j);
    }

    private static int gold(Journey j) {
        return j.purse().gold();
    }

    private static Journey read(Journey j) {
        List<String> notes = new ArrayList<>();
        Journey n = Journey.fromJson(j.k, D, j.toJson(), notes);
        assertEquals(List.of(), notes);
        assertEquals(j.toJson(), n.toJson());
        return n;
    }

    // ================================================================================= as it stands today

    /** With the treasure off there is no chest, no box, nothing on the belt but the potions' own count, and no word of it in a save. */
    @Test
    void offThereIsNoChest() {
        Rules k = Rules.play();
        k.set("THINGS", 0);
        Journey j = journey(k, "coop", 5);
        assertNull(j.box());
        win(j);
        assertNull(j.chest());
        assertEquals(List.of(), j.belt());
        assertEquals(List.of(), j.stall());
        assertThrows(IllegalArgumentException.class, () -> j.takeThing(0));
        assertThrows(IllegalStateException.class, j::goWithout);
        String save = j.toJson().toString();
        for (String word : List.of("chest", "stall", "weapon", "charm", "belt", "relics", "stock")) assertFalse(save.contains("\"" + word + "\""), word);
    }

    // ================================================================================= the chest

    @Test
    void aWonFightLeavesAChestAndTheBandTakesOne() {
        Journey j = journey(rules(), "coop", 5);
        assertEquals("wood", j.box(), "it stands behind the enemies in sight");
        assertNull(j.chest());
        Fight f = begin(j);
        assertEquals("wood", j.box(), "and in the fight");
        for (Unit u : f.foes) u.hp = 1;
        f.play(new SimPlayer(j.k, D));
        int before = gold(j);
        j.fought(f);
        Journey.Chest c = j.chest();
        assertEquals("wood", c.box());
        assertEquals(0, c.stop());
        assertEquals(1, c.take());
        assertEquals(3, c.on().size());
        assertEquals(List.of(Word.of("gold", (int) j.n("PAY_FIGHT"))), c.holds().subList(0, 1));
        assertTrue(gold(j) >= before + (int) j.n("PAY_FIGHT"), "what it holds is paid already");
        assertTrue(c.stars() >= 1, "three rounds at the most, and nobody fell");
        for (Journey.Prize p : c.on()) {
            assertEquals(p.thing().kind == Treasure.Kind.WEAPON || p.thing().kind == Treasure.Kind.CHARM, p.seat() >= 0);
            if (p.thing().kind == Treasure.Kind.WEAPON) assertEquals(j.party().get(p.seat()).name, p.thing().cls);
            assertFalse(p.great() || p.say().isBlank() || p.more().isBlank());
            assertNull(p.thing().kind == Treasure.Kind.BOTTLE ? null : p.old(), "nobody wears anything yet");
        }
        assertThrows(IllegalArgumentException.class, () -> j.takeThing(3));
        // the picks come as they always did, the chest beside them
        Journey.Step was = j.step();
        int g = gold(j);
        Journey.Prize p = c.on().get(2);
        Journey.Told t = j.takeThing(2);
        assertEquals(was, j.step(), "taking is no step");
        assertEquals(1, t.lines().size());
        assertTrue(t.lines().get(0).contains(p.thing().id), t.lines().get(0));
        assertNull(j.chest(), "it shuts over the other two");
        assertEquals(g + (p.old() == null ? 0 : 10), gold(j));
        has(j, p);
        assertThrows(IllegalArgumentException.class, () -> j.takeThing(0));
    }

    private static void has(Journey j, Journey.Prize p) {
        switch (p.thing().kind) {
            case WEAPON, CHARM -> assertEquals(new Hoard.One(p.thing(), p.seat(), p.great()), j.wears(p.seat(), p.thing().kind));
            case BOTTLE -> assertTrue(j.belt().contains(p.thing()), j.belt() + " has no " + p.thing());
            case RELIC -> assertTrue(j.relics().contains(p.thing()));
        }
    }

    @Test
    void whoGoesOnWithoutHasTenGold() {
        Journey j = journey(rules(), "coop", 5);
        win(j);
        int g = gold(j);
        assertEquals(List.of("You leave the chest, and have 10 gold for it."), j.goWithout().lines());
        assertEquals(g + 10, gold(j));
        assertNull(j.chest());
        // and without a word: the next stop's own pay beside it
        Journey a = journey(rules(), "coop", 5), b = journey(rules(), "coop", 5);
        win(a);
        win(b);
        a.goWithout();
        picks(a);
        picks(b);
        assertNotNull(b.chest());
        String at = a.where().line();
        assertEquals(at, b.where().line());
        if (a.ahead().kind().pack()) {
            a.arrive(Met.SEEN, -1, -1);
            b.arrive(Met.SEEN, -1, -1);
        } else {
            a.arrive();
            b.arrive();
        }
        assertNull(b.chest(), "it stays behind");
        assertEquals(gold(a), gold(b));
    }

    /** Journeys at a land's fork of this day whose way to such enemies was taken: they stand ahead. */
    private static Journey ahead(int day, int stop, Journey.Kind kind, long from) {
        for (long seed = from; seed < from + 4000; seed++) {
            Journey j = journey(rules(), "coop", seed);
            j.jump(1, day, stop);
            j.arrive();
            List<Journey.Way> ways = j.fork().ways();
            for (int i = 0; i < ways.size(); i++) {
                if (ways.get(i).kind() != kind) continue;
                j.take(i);
                if (j.step() == Journey.Step.WALK && j.ahead().kind() == kind) return j;
                break;
            }
        }
        throw new IllegalStateException("no such journey");
    }

    /** An elite pays two of its three, each worn; a mini-boss has weapons; a boss its relic, in gold. */
    @Test
    void theBigOnesPayMore() {
        Journey elite = ahead(2, 2, Journey.Kind.ELITE, 1);
        assertEquals("iron", elite.box());
        win(elite);
        assertEquals("iron", elite.chest().box());
        assertEquals(2, elite.chest().take());
        assertEquals(3, elite.chest().on().size());
        for (Journey.Prize p : elite.chest().on()) assertTrue(p.seat() >= 0, p.thing().id);
        Journey.Prize one = elite.chest().on().get(0), two = elite.chest().on().get(2);
        elite.takeThing(0);
        assertEquals(1, elite.chest().take());
        assertEquals(2, elite.chest().on().size());
        Journey half = read(elite);
        int g = gold(half);
        half.goWithout();
        assertEquals(g + 10, gold(half), "one of its two was taken");
        elite.takeThing(1);
        assertNull(elite.chest());
        has(elite, one);
        has(elite, two);

        Journey mini = find(1, 2, 3, x -> x.ahead().kind() == Journey.Kind.MINI);
        assertEquals("iron", mini.box());
        win(mini);
        assertEquals(1, mini.chest().take());
        for (Journey.Prize p : mini.chest().on()) assertEquals(Treasure.Kind.WEAPON, p.thing().kind);
        assertEquals(3, mini.chest().on().stream().map(Journey.Prize::seat).distinct().count(), "for three of the heroes");

        Journey boss = find(1, 4, 1, x -> x.ahead().kind() == Journey.Kind.BOSS);
        assertEquals("gold", boss.box());
        String name = boss.ahead().foes().get(0).name;
        win(boss);
        assertEquals("gold", boss.chest().box());
        for (Journey.Prize p : boss.chest().on()) assertEquals(Treasure.Kind.RELIC, p.thing().kind);
        assertEquals(name, boss.chest().on().get(0).thing().boss, "its own lies first");
        Journey.Prize relic = boss.chest().on().get(0);
        boss.takeThing(0);
        has(boss, relic);
        read(boss);
    }

    @Test
    void theLastBossLeavesNone() {
        Journey j = find(3, 4, 1, x -> x.ahead().kind() == Journey.Kind.BOSS);
        assertNull(j.box());
        win(j);
        assertNull(j.chest());
        assertTrue(j.end().won());
    }

    // ================================================================================= saved, lost, bought

    @Test
    void aSaveKeepsTheChestAndWhatWasTaken() {
        Journey j = journey(rules(), "coop", 11);
        j.stock(ALL.stock(0));
        win(j);
        Journey r = read(j);
        assertEquals(j.chest(), r.chest());
        assertEquals(ALL.stock(0), r.stock());
        j.takeThing(1);
        r.takeThing(1);
        assertEquals(j.toJson(), r.toJson());
        r = read(j);
        for (int s = 0; s < 4; s++) {
            for (Treasure.Kind kind : List.of(Treasure.Kind.WEAPON, Treasure.Kind.CHARM)) assertEquals(j.wears(s, kind), r.wears(s, kind));
        }
        assertEquals(j.belt(), r.belt());
        assertEquals(j.party().stream().map(u -> u.maxHp + " " + u.armour).toList(), r.party().stream().map(u -> u.maxHp + " " + u.armour).toList());
    }

    /** What is taken at the fire, off the chest that still stands open there, is the band's after a loss too; a chest left open then is not. */
    @Test
    void aLossBringsBackWhatWasTakenAtTheFire() {
        for (long seed = 1; seed < 400; seed += 100) {
            Journey j = ahead(3, 3, Journey.Kind.FIGHT, seed);
            win(j);
            picks(j);
            assertEquals(Journey.Step.NIGHT, j.step(), "the last stop before the boss");
            assertNotNull(j.chest(), "it stands open beside the fire");
            Journey left = read(j);
            Journey.Prize p = j.chest().on().get(0);
            int g = gold(j) + (p.old() == null ? 0 : 10), was = gold(left);
            j.takeThing(0);
            j.dawn();
            picks(j);
            j.word(Word.of("gold", 7), -1, -1);
            lose(j);
            assertEquals(Journey.Step.NIGHT, j.step());
            has(j, p);
            assertEquals(g, gold(j), "the gold of that evening, and what the old one brought");
            assertNull(j.chest());
            read(j);
            left.dawn();
            picks(left);
            lose(left);
            assertNull(left.chest(), "what lay open is gone");
            assertEquals(was + 10, gold(left), "it was left that evening, for ten gold");
            if (p.seat() >= 0) assertNull(left.wears(p.seat(), p.thing().kind));
        }
    }

    @Test
    void aTraderHasTwoThatAreWornAndTwoBottles() {
        Journey j = journey(rules(), "coop", 3);
        j.jumpNight(1, 1);
        assertEquals(Journey.Step.NIGHT, j.step());
        List<Journey.Sale> on = j.stall();
        assertEquals(4, on.size());
        for (int i = 0; i < 4; i++) {
            assertEquals(i < 2, on.get(i).prize().seat() >= 0);
            assertEquals(i < 2 ? 60 : 25, on.get(i).price());
            assertFalse(on.get(i).prize().thing().potion, "his potions are the red ones");
            assertEquals(gold(j) >= on.get(i).price(), on.get(i).may());
            if (!on.get(i).may()) assertEquals("Not enough gold", on.get(i).why());
        }
        j.word(Word.of("gold", 200), -1, -1);
        int g = gold(j);
        Journey.Prize p = j.stall().get(0).prize();
        j.buyThing(0);
        has(j, p);
        assertEquals(g - 60, gold(j));
        assertEquals(3, j.stall().size());
        assertEquals(j.stall(), read(j).stall());
        j.dawn();
        assertEquals(List.of(), j.stall());
        assertThrows(IllegalArgumentException.class, () -> j.buyThing(0));
    }

    /** The potions are the belt's red bottles: three hang there at the most, with the others. */
    @Test
    void theBeltHoldsThree() {
        Journey j = journey(rules(), "coop", 3);
        assertEquals(j.purse().potions(), j.belt().size());
        for (Treasure.Item x : j.belt()) assertTrue(x.potion);
        int g = gold(j), room = j.room();
        assertEquals(3 - j.purse().potions(), room);
        j.word(Word.of("potion", 5), -1, -1);
        assertEquals(3, j.belt().size());
        assertEquals(g + 10 * (5 - room), gold(j), "one too many is worth what any old thing is");
        assertEquals(0, j.room());
    }

    /** A new player's journeys hold only what is in the chests yet. */
    @Test
    void theChestsHoldOnlyTheStock() {
        Set<String> stock = ALL.stock(0);
        int n = 0;
        for (long seed = 1; seed < 40; seed++) {
            Journey j = journey(rules(), "coop", seed);
            assertNull(j.stock());
            j.stock(stock);
            win(j);
            for (Journey.Prize p : j.chest().on()) {
                if (p.seat() < 0) continue;
                assertTrue(stock.contains(p.thing().id), p.thing().id);
                n++;
            }
        }
        assertTrue(n > 40);
    }

    /** From the second land on what a hero wears may lie there again, great. */
    @Test
    void theSameThingFoundAgainIsGreat() {
        int great = 0;
        for (long seed = 1; seed < 80 && great < 3; seed++) {
            Journey j = journey(rules(), "coop", seed);
            j.jump(2, 1, 1);
            if (!j.ahead().kind().pack()) continue;
            Hoard h = j.run().hoard();
            for (int s = 0; s < 4; s++) h.put(new Hoard.One(ALL.of(Treasure.Kind.WEAPON, j.party().get(s).name).get(0), s, false));
            for (int s = 0; s < 4; s++) h.put(new Hoard.One(ALL.of(Treasure.Kind.CHARM, null).get(s), s, false));
            j.run().dressed();
            win(j);
            Journey.Prize p = j.chest().on().get(2);
            assertTrue(p.great(), "everybody wears both: then it comes each time");
            assertEquals("Great " + p.thing().id, p.called());
            assertNull(p.old(), "it takes nothing's place");
            assertEquals(j.wears(p.seat(), p.thing().kind).item(), p.thing());
            int g = gold(j);
            j.takeThing(2);
            assertEquals(g, gold(j));
            assertTrue(j.wears(p.seat(), p.thing().kind).great());
            assertTrue(read(j).wears(p.seat(), p.thing().kind).great());
            great++;
        }
        assertEquals(3, great);
    }
}
