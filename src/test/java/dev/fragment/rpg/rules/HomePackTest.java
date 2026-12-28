package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.home.Base;
import dev.fragment.rpg.rules.growth.Treasure;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

/** A journey that sets off from home with a pack is the model's, line for line; it can be saved after any call; and what cannot be packed is refused. */
class HomePackTest {
    private static final RulesData D = RulesData.defaults();
    private static final List<String> BAND = List.of("Tank", "Warrior", "Mage", "Healer");

    /** The set the game plays with its lands' own enemies, and home between the lands where home is said. */
    private static Rules rules(boolean home) {
        Rules k = Rules.play();
        k.lay("foes");
        if (home) k.set("RD.HOME", 1);
        return k;
    }

    private static Journey sets(Rules k, long seed, String words) {
        return JourneyLog.heard(k, D, BAND.stream().map(D::hero).toList(), List.of(), new Rng(seed), 2, null, HomePack.words(List.of(words.split(" ")), BAND));
    }

    /** rules/tools/run_log_base_d20.py's journeys: every meal, every burden, every switch a journey reads. */
    @Test
    void theJourneysFromHomeAreTheModels() {
        List<String> want = Fixtures.lines("rules", "traces", "d20", "run_log_base.txt");
        int journeys = 0;
        for (int at = 0; at < want.size(); ) {
            int end = at + 1;
            while (end < want.size() && !want.get(end).startsWith("run coop, seed ")) end++;
            String[] w = want.get(at).split(" ");                 // run coop, seed 3 RD.HOME=1 base=yard:3 ...
            Rules k = rules(false);
            List<String> keys = new ArrayList<>();
            JourneySim.packed.clear();
            for (String x : Arrays.asList(w).subList(4, w.length)) {
                if (HomePack.word(x)) JourneySim.packed.add(x);
                else {
                    keys.add(x);
                    k.set(x.substring(0, x.indexOf('=')), Double.parseDouble(x.substring(x.indexOf('=') + 1)));
                }
            }
            List<String> have;
            try {
                have = Fixtures.collect(out -> JourneySim.log(k, D, JourneySim.seeds(w[3]), List.of("coop"), keys, false, true, out));
            } finally {
                JourneySim.packed.clear();
            }
            for (int i = 0; i < Math.min(end - at, have.size()); i++) assertEquals(want.get(at + i), have.get(i), "line " + (at + i + 1) + " of " + want.get(at));
            assertEquals(end - at, have.size());
            at = end;
            journeys++;
        }
        assertEquals(29, journeys);
    }

    /** One journey is played through; its twin is written to a string and read back after every single call, at home too. */
    @Test
    void savedAfterEveryCallItIsTheSameJourney() {
        for (String words : List.of("base=all meals=roast+stew bottles=2 turn=elite burdens=late+elites+haste", "base=yard:3,library:3 first=Mage:Frost_Bolt form=Mage:Frost_Bolt:Splinterfrost burdens=night+dice",
                "base=all bottles=Firepot+Red_Bottle weapons=Tank:Heavy_Mace,Healer:Bell_Mace relics=Feast_Bell+Void_Eye lands=1 burdens=chests")) {
            Rules k = rules(true);
            if (words.contains("weapons=")) k.set("THINGS", 1);
            for (long seed = 1; seed <= 2; seed++) {
                SimTraveller one = new SimTraveller(k, D), two = new SimTraveller(k, D);
                one.foot = two.foot = true;
                two.each = j -> read(k, j);
                Journey a = sets(k, seed, words), b = read(k, sets(k, seed, words));
                boolean home = false;
                while (a.step() != Journey.Step.OVER) {
                    home |= a.step() == Journey.Step.HOME;
                    a = one.step(a);
                    b = two.step(b);
                    assertEquals(a.toJson().toString(), b.toJson().toString(), words + " seed " + seed + " " + a.step());
                }
                assertTrue(home, "it came home between two lands");
                assertArrayEquals(a.broughtHome(), b.broughtHome());
            }
        }
    }

    private static Journey read(Rules k, Journey j) {
        List<String> notes = new ArrayList<>();
        Journey out = Journey.fromJson(k, D, JsonParser.parseString(j.toJson().toString()).getAsJsonObject(), notes);
        assertEquals(List.of(), notes);
        assertEquals(j.toJson().toString(), out.toJson().toString());
        return out;
    }

    /** A save from before there was a base goes on with nothing from home. */
    @Test
    void anOldSaveGoesOn() {
        Rules k = rules(false);
        Journey j = JourneyLog.heard(k, D, BAND.stream().map(D::hero).toList(), List.of(), new Rng(3), 2, null);
        JsonObject saved = j.toJson();
        assertFalse(saved.has("home"));
        Journey on = Journey.fromJson(k, D, saved, new ArrayList<>());
        assertNull(on.pack());
        new SimTraveller(k, D).play(on);
        assertArrayEquals(new int[]{BaseData.defaults().least, 0, 0}, on.broughtHome(), "nothing was counted");
    }

    /** Home: the band is whole, what is packed there is on it, and what was packed at the journey's start stays. */
    @Test
    void anotherPackIsTakenAtHome() {
        Rules k = rules(true);
        Journey j = sets(k, 4, "base=library:1,kitchen:1 meals=soup first=Mage:Frost_Bolt");
        SimTraveller t = new SimTraveller(k, D);
        while (j.step() != Journey.Step.HOME) j = t.step(j);
        assertEquals(List.of(), j.eaten(), "the soup is eaten up");
        assertEquals("You are home. Walk out through the gate when you are ready.", j.todo());
        Journey at = j;
        assertThrows(IllegalArgumentException.class, () -> at.setsOut(HomePack.EMPTY.withMeals(List.of("roast"))), "a kitchen has to stand for it");
        int before = j.party().get(0).maxHp;
        HomePack other = HomePack.EMPTY.opened(BaseData.defaults().opened(Map.of("kitchen", 2, "still", 1))).withMeals(List.of("roast")).withBottles(List.of(HomePack.RED, HomePack.RED));
        j.setsOut(other);
        assertEquals(Journey.Step.WALK, j.step());
        assertEquals(List.of("roast"), j.eaten());
        assertEquals(before + BaseData.defaults().meals.get("roast").n(2), j.party().get(0).maxHp);
        for (Unit u : j.party()) assertEquals(u.maxHp, u.hp);
        assertTrue(j.purse().potions() >= 2 && j.purse().food() >= 3);
        assertEquals("Frost Bolt", j.pack().first().get(2));
    }

    private static List<String> named(List<Treasure.Item> of) {
        return of.stream().map(x -> x.id).toList();
    }

    private static List<String> hands(Journey j) {
        List<String> out = new ArrayList<>();
        for (int s = 0; s < 4; s++) out.add(j.wears(s, Treasure.Kind.WEAPON) == null ? "-" : j.wears(s, Treasure.Kind.WEAPON).called());
        return out;
    }

    /** (THINGS) Weapons, relics and bottles that were found once are on the band as it sets out; what a pack no longer has is laid down, what was found stays. */
    @Test
    void theTreasureIsPacked() {
        Rules k = rules(true);
        k.set("THINGS", 1);
        Journey j = sets(k, 2, "base=forge:2,still:2,hall:3 bottles=Firepot+Red_Bottle weapons=Tank:Heavy_Mace,Mage:Quick_Wand relics=Feast_Bell+Void_Eye lands=0");
        assertEquals(List.of("Heavy Mace", "-", "Quick Wand", "-"), hands(j));
        assertEquals(List.of("Feast Bell", "Void Eye"), named(j.relics()));
        assertEquals(List.of("Red Bottle", "Firepot"), named(j.belt()));
        assertEquals(2, j.room(), "a belt of four");
        for (Unit u : j.party()) assertEquals(u.maxHp, u.hp);
        assertEquals(20, j.stock().size(), "ten weapons, ten charms");
        SimTraveller t = new SimTraveller(k, D);
        while (j.step() != Journey.Step.HOME) j = t.step(j);
        assertEquals(22, j.stock().size(), "one more of each after a land");
        List<String> had = hands(j), won = new ArrayList<>(named(j.relics()));
        won.removeAll(List.of("Feast Bell", "Void Eye"));
        j.setsOut(HomePack.EMPTY.opened(BaseData.defaults().opened(Map.of("forge", 1, "hall", 2))).withWeapons(Map.of(3, "Bell Mace")).withRelics(List.of("Stone Crown")).withLands(1));
        List<String> now = hands(j);
        assertEquals("Bell Mace", now.get(3));
        assertEquals(had.get(1), now.get(1), "nobody lent the Warrior anything");
        assertEquals(had.get(0).equals("Heavy Mace") ? "-" : had.get(0), now.get(0), "lent, and laid down");
        assertEquals(had.get(2).equals("Quick Wand") ? "-" : had.get(2), now.get(2));
        won.add("Stone Crown");
        assertEquals(new java.util.HashSet<>(won), new java.util.HashSet<>(named(j.relics())));
        assertEquals(22, j.stock().size());
    }

    /** (THINGS) A forge's chest holds four, a burden's two; it says what it brings home, and that is what comes. */
    @Test
    void aChestHoldsStuffForHome() {
        for (Map.Entry<String, Integer> e : Map.of("base=none", 3, "base=forge:3", 4, "base=none burdens=chests", 2, "base=forge:3 burdens=chests", 3).entrySet()) {
            Rules k = rules(true);
            k.set("THINGS", 1);
            Journey j = sets(k, 5, e.getKey());
            assertEquals(e.getValue(), j.chestHolds());
            SimTraveller t = new SimTraveller(k, D);
            while (j.stuff()[0] == 0) j = t.step(j);
            assertEquals(e.getValue(), j.chest().things().size());
            Word last = j.chest().holds().getLast();
            assertEquals("timber", last.d());
            assertEquals(j.stuff()[0], last.n());
            assertEquals(2 + (e.getKey().contains("chests") ? 1 : 0) + j.chest().stars(), last.n());
        }
    }

    @Test
    void whatIsNotOpenedCannotBePacked() {
        Rules k = rules(false), things = rules(false);
        things.set("THINGS", 1);
        List<UnitDef> band = BAND.stream().map(D::hero).toList();
        for (String words : List.of("base=forge:1 weapons=Tank:Heavy_Mace,Mage:Quick_Wand", "weapons=Tank:Heavy_Mace", "base=forge:1 weapons=Tank:Quick_Wand", "base=hall:2 relics=Feast_Bell+Void_Eye",
                "base=hall:2 relics=Firepot", "base=still:1 bottles=Feast_Bell", "base=still:1 bottles=3")) {
            assertFalse(HomePack.words(List.of(words.split(" ")), BAND).problems(things, D, band, true).isEmpty(), words);
        }
        HomePack whole = HomePack.words(List.of("base=all", "bottles=Firepot+Red_Bottle", "weapons=Tank:Heavy_Mace,Mage:Quick_Wand", "relics=Feast_Bell", "lands=4"), BAND);
        assertEquals(List.of(), whole.problems(things, D, band, true));
        assertFalse(whole.problems(k, D, band, true).isEmpty(), "no weapon is packed while there is no treasure");
        assertEquals(whole, HomePack.read(whole.toJson()));
        for (String words : List.of("meals=soup", "base=kitchen:1 meals=tea", "base=kitchen:2 meals=tea+soup", "bottles=1", "turn=trader", "first=Mage:Frost_Bolt", "burdens=rain",
                "base=library:1 form=Mage:Fireball:Fire_Hawk", "base=library:2 form=Mage:Frost_Bolt:Splinterfrost")) {
            assertFalse(HomePack.words(List.of(words.split(" ")), BAND).problems(k, D, band, true).isEmpty(), words);
        }
        assertEquals(List.of(), HomePack.words(List.of("base=all", "meals=tea+soup", "bottles=2", "turn=shrine", "first=Mage:Frost_Bolt", "form=Mage:Frost_Bolt:Splinterfrost", "burdens=late"), BAND).problems(k, D, band, true));
        assertNull(HomePack.words(List.of("RD.FOE=1"), BAND));
        HomePack p = HomePack.words(List.of("base=all", "meals=tea+soup", "form=Mage:Fireball:Fire_Hawk", "burdens=late"), BAND);
        assertEquals(p, HomePack.read(p.toJson()));
    }

    /** The data and the interface name the same places, and what a player reads fits. */
    @Test
    void theDataIsWhole() {
        BaseData d = BaseData.defaults();
        assertEquals(Base.PLACES, List.copyOf(d.places.keySet()));
        for (BaseData.Place p : d.places.values()) {
            assertEquals(Base.TOP, p.levels().size());
            for (BaseData.Level l : p.levels()) assertTrue(l.text().length() <= 60, l.text());
        }
        assertEquals(List.of("dummy"), List.copyOf(d.opened(Map.of()).keySet()));
        for (BaseData.Meal m : d.meals.values()) assertTrue(m.text().length() <= 60, m.text());
        for (BaseData.Burden b : d.burdens.values()) assertTrue(b.text().length() <= 60, b.text());
    }
}
