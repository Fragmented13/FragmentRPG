package dev.fragment.rpg.home;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.BaseData;
import dev.fragment.rpg.rules.HomePack;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** The book of the base: what is brought home, built, done and given, and that all of it comes back out of the file. */
class BaseBookTest {
    private static final BaseData D = BaseData.defaults();

    private static BaseBook rich() {
        BaseBook b = new BaseBook();
        b.add(new int[]{500, 500, 500});
        b.moored(List.of("gate", "ship", "light", "street", "village"));
        return b;
    }

    private static BaseBook again(BaseBook b) {
        BaseBook r = BaseBook.read(JsonParser.parseString(b.write().toString()).getAsJsonObject());
        assertEquals(b.write().toString(), r.write().toString());
        return r;
    }

    private static BaseData.Deed deed(String id) {
        return D.deeds.stream().filter(x -> x.id().equals(id)).findFirst().orElseThrow();
    }

    @Test
    void aFileFromBeforeThereWasABaseGoesOn() {
        HomeBook h = HomeBook.read(JsonParser.parseString("{\"version\":1,\"seen\":1,\"runs\":[{\"won\":true,\"band\":\"Otto Cobb\",\"stops\":30}]}").getAsJsonObject());
        assertEquals(1, h.won());
        BaseBook b = h.base();
        assertArrayEquals(new int[3], b.stores());
        assertEquals(1, b.level("yard"), "the yard stands from the start");
        for (String p : Base.PLACES) if (!p.equals("yard")) assertEquals(0, b.level(p));
        for (String p : Base.STATIONS) assertFalse(b.news(p), "nothing asks: " + p);
        b.add(new int[]{9, 0, 0});
        assertArrayEquals(new int[]{9, 0, 0}, HomeBook.read(JsonParser.parseString(h.write().toString()).getAsJsonObject()).base().stores());
    }

    @Test
    void aPlaceIsPaidForAndStands() {
        BaseBook b = new BaseBook();
        assertEquals(List.of(), b.buildable());
        assertArrayEquals(D.places.get("forge").levels().get(0).price(), b.missing("forge"));
        b.add(new int[]{8, 0, 0});
        assertEquals(List.of("forge", "library", "kitchen", "still", "hall"), b.buildable(), "one of these; the ship and the light are not there yet");
        assertTrue(b.news("board"));
        b.looks("board");
        assertFalse(b.news("board"), "he has seen it");
        assertEquals(1, b.build("forge"));
        assertArrayEquals(new int[3], b.stores());
        assertThrows(IllegalArgumentException.class, () -> b.build("library"));
        assertTrue(b.news("forge") && b.news("table"));
        b.looks("forge");
        b.looks("table");
        assertFalse(b.news("forge") || b.news("table"));
        assertEquals(1, b.open("weapons"));
        again(b);
    }

    /** Everything can be built, one after the other, for what the prices say together; none rises. */
    @Test
    void allOfItStandsInTheEnd() {
        BaseBook b = rich();
        int[] all = new int[3];
        int built = 0;
        while (!b.whole()) {
            String p = b.buildable().get(0);
            int[] price = b.next(p).price();
            for (int i = 0; i < 3; i++) all[i] += price[i];
            b.build(p);
            built++;
        }
        assertEquals(23, built);
        for (int i = 0; i < 3; i++) {
            assertEquals(500 - all[i], b.stores()[i]);
            assertTrue(all[i] >= 100 && all[i] <= 120, "about 110 of each kind: " + all[i]);
        }
        assertNull(b.next("hall"));
        assertNull(b.missing("hall"));
        assertEquals(List.of(), b.buildable());
        again(b);
    }

    @Test
    void theShipAndTheLightComeOnTheWater() {
        BaseBook b = new BaseBook();
        b.add(new int[]{100, 100, 100});
        assertFalse(b.can("ship") || b.can("light"));
        HomeBook h = new HomeBook();
        h.base().add(new int[]{100, 100, 100});
        HomePlan plan = HomePlan.load();
        h.moors(plan);
        assertFalse(h.base().can("ship"));
        h.add(new HomeBook.Walked(true, false, ""));
        h.moors(plan);
        assertTrue(h.base().can("ship") && !h.base().can("light"));
        for (int i = 0; i < 3; i++) h.add(new HomeBook.Walked(true, false, ""));
        assertTrue(h.moors(plan).base().can("light"));
    }

    /** What is brought home is laid down once, whatever happens to the call; boats are back with it. */
    @Test
    void aHomecomingIsLaidDownOnce() {
        BaseBook b = rich();
        b.build("ship");
        int[] was = b.stores();
        BaseBook.Came c = b.comes(77, 1, false, false, new int[]{20, 0, 0}, Map.of("foe", List.of("Wolf", "Spider"), "boss", List.of("Trork Chieftain")));
        assertTrue(c.laid());
        assertEquals(List.of("boss:Trork Chieftain", "foe:Wolf", "foe:Spider"), c.first());
        assertEquals(1, c.boats()[0] + c.boats()[1] + c.boats()[2] > 0 ? 1 : 0, "a boat never comes back with nothing");
        for (int i = 0; i < 3; i++) assertEquals(was[i] + c.road()[i] + c.boats()[i], b.stores()[i]);
        assertFalse(b.comes(77, 1, false, false, new int[]{20, 0, 0}, Map.of()).laid());
        assertEquals(1, b.lands());
        assertTrue(again(b).comes(77, 2, true, false, new int[]{0, 5, 0}, Map.of("foe", List.of("Wolf"))).first().isEmpty(), "nothing is new twice");
        assertFalse(b.burdens(), "they lie there once a journey was won");
        b.comes(78, 3, true, true, new int[3], Map.of());
        assertTrue(b.burdens());
        b.build("ship");
        b.sends(0, "crystal");
        assertThrows(IllegalArgumentException.class, () -> b.sends(1, "stone"), "there is one boat");
        assertArrayEquals(new int[]{0, 0, D.boats.get(2).n()}, b.comes(79, 1, true, false, new int[3], Map.of()).boats());
        again(b);
    }

    @Test
    void threeOfOneForOneOfAnother() {
        BaseBook b = new BaseBook();
        b.add(new int[]{4, 0, 0});
        assertTrue(b.swap(0, 2));
        assertArrayEquals(new int[]{1, 0, 1}, b.stores());
        assertFalse(b.swap(0, 2) || b.swap(2, 2));
    }

    // ---- Amos's board

    @Test
    void everyDeedAsksForSomethingThatIsCounted() {
        assertEquals(36, D.deeds.size());
        for (BaseData.Deed x : D.deeds) {
            assertTrue(Tally.WORDS.containsKey(x.what()), x.id() + ": " + x.what());
            assertTrue(x.text().length() <= 60, x.text());
            assertTrue(x.pays()[0] + x.pays()[1] + x.pays()[2] > 0);
        }
    }

    @Test
    void aDoneDeedPaysAtOnceAndOpensItsNeighbours() {
        BaseBook b = new BaseBook();
        assertEquals(List.of("fights", "things", "fires", "first"), D.deeds.stream().filter(b::open).map(BaseData.Deed::id).toList());
        assertEquals(List.of(), b.counts(Map.of("won", 4)));
        assertEquals(4, b.far(deed("fights")));
        assertEquals(List.of(), b.counts(Map.of("one move", 2)), "a shut one does not count");
        assertEquals(List.of(deed("fights")), b.counts(Map.of("won", 1)));
        assertArrayEquals(deed("fights").pays(), b.stores());
        assertTrue(b.done(deed("fights")) && b.open(deed("two")) && b.open(deed("stagger")) && !b.open(deed("crits")));
        assertTrue(b.news("list"));
        b.looks("list");
        assertFalse(b.news("list"));
        assertEquals(0, b.far(deed("two")), "it begins when it is open");
        b.counts(Map.of("burn", 2));
        b.counts(Map.of("burn", 2));
        assertEquals(2, b.far(deed("fires")), "in one fight: the most there was, not together");
        assertEquals(List.of(deed("two"), deed("fires")), b.counts(Map.of("burn", 3, "one move", 3, "won", 1)));
        again(b);
    }

    /** Every square can be reached from the middle. */
    @Test
    void theWholeBoardCanBeDone() {
        BaseBook b = new BaseBook();
        Map<String, Integer> much = new HashMap<>();
        Tally.WORDS.keySet().forEach(w -> much.put(w, 1000));
        int rounds = 0;
        while (D.deeds.stream().anyMatch(x -> !b.done(x))) {
            assertFalse(b.counts(much).isEmpty());
            rounds++;
        }
        assertTrue(rounds >= 3 && rounds <= 6, "from the middle to the edge: " + rounds);
        int[] all = new int[3];
        for (BaseData.Deed x : D.deeds) for (int i = 0; i < 3; i++) all[i] += x.pays()[i];
        assertArrayEquals(all, b.stores());
    }

    // ---- the hall

    @Test
    void fiveNewThingsOneGift() {
        BaseBook b = rich();
        for (int i = 0; i < 6; i++) b.finds("foe", "Foe " + i);
        assertEquals(0, b.waiting(), "there is no hall yet");
        b.build("hall");
        assertEquals(1, b.waiting());
        assertTrue(b.news("hall"));
        assertEquals(D.gifts.get(0), b.gives());
        assertNull(b.gives());
        b.finds("spell", "Mage: Fireball");
        for (int i = 0; i < 3; i++) b.finds("weapon", "Blade " + i);
        assertEquals(0, b.waiting(), "a spell is no entry of the hall's book");
        b.finds("weapon", "Blade 3");
        assertEquals(1, b.waiting());
        assertTrue(b.news("mirror"), "the first gift is a cloak");
        b.wears("Tank", "cloak", D.gifts.get(0).name());
        assertThrows(IllegalArgumentException.class, () -> b.wears("Tank", "hat", "Straw Hat"));
        assertEquals(Map.of("cloak", "Red Cloak"), again(b).wears("Tank"));
    }

    // ---- the pack

    @Test
    void thePackIsWhatThePlacesAllow() {
        BaseBook b = rich();
        HomePack all = HomePack.words(List.of("meals=tea+soup+roast", "bottles=3", "turn=shrine", "burdens=late+haste", "first=Mage:Frost_Bolt"), List.of("Tank", "Warrior", "Mage", "Healer"));
        b.packs(all.withWeapons(Map.of(0, "Great Mace", 1, "Long Spear")).withRelics(List.of("Feast Bell")));
        assertEquals(HomePack.EMPTY.opened(b.opened()), b.pack(), "nothing stands yet");
        for (int i = 0; i < 23; i++) b.build(b.buildable().get(0));
        b.finds("weapon", "Long Spear");
        b.packs(all.withWeapons(Map.of(0, "Great Mace", 1, "Long Spear")).withRelics(List.of("Feast Bell")));
        HomePack p = b.pack();
        assertEquals(List.of("tea", "soup"), p.meals());
        assertEquals(2, p.bottles().size());
        assertEquals("shrine", p.turn());
        assertEquals(Map.of(1, "Long Spear"), p.weapons(), "what was never found cannot be taken");
        assertEquals(List.of(), p.relics());
        assertEquals(List.of(), p.burdens());
        b.comes(5, 3, true, true, new int[3], Map.of("relic", List.of("Feast Bell")));
        b.packs(all.withRelics(List.of("Feast Bell")));
        assertEquals(List.of("late", "haste"), b.pack().burdens());
        assertEquals(List.of("Feast Bell"), again(b).pack().relics());
    }

    // ---- the tally

    /** Three whole journeys, counted: what is counted fits what the fights say of themselves, and the first deeds are done on the way. */
    @Test
    void theTallyHearsWholeJourneys() {
        Rules k = Rules.play();
        k.lay("foes");
        k.set("RD.FOE", 0.65);
        for (long seed = 1; seed <= 3; seed++) {
            BaseBook b = new BaseBook();
            Map<String, Integer> sum = new HashMap<>();
            List<String> done = new ArrayList<>();
            int[] fights = new int[1];
            Journey[] j = {JourneySim.journey(k, RulesData.defaults(), "coop", new Rng(seed), null)};
            j[0].witness(new Tally(what -> {
                what.forEach((w, n) -> {
                    assertTrue(Tally.WORDS.containsKey(w), w);
                    sum.merge(w, n, Integer::sum);
                });
                if (what.containsKey("won")) {
                    fights[0]++;
                    assertTrue(what.getOrDefault("kill", 0) >= 1, "a won fight has its fallen: " + what);
                }
                b.counts(what).forEach(x -> done.add(x.id()));
            }));
            SimTraveller t = new SimTraveller(k, RulesData.defaults());
            t.foot = true;
            t.play(j[0]);
            assertTrue(j[0].end().won());
            assertEquals(3, sum.get("land"));
            assertEquals(3, sum.get("boss"));
            assertEquals(3, sum.get("mini"));
            assertEquals(fights[0], sum.get("won"));
            assertTrue(done.containsAll(List.of("fights", "things", "fires", "first")), "the middle is done on the first journey: " + done);
        }
    }
}
