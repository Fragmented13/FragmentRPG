package dev.fragment.rpg.home;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.points.Attribute;
import dev.fragment.rpg.rules.points.Placed;
import dev.fragment.rpg.rules.points.Points;
import dev.fragment.rpg.rules.sim.SimTraveller;
import dev.fragment.rpg.stage.Profile;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

/** What the heroes keep between journeys: gathered once a homecoming, a point a level, ten at the most, placed and taken back at home. */
class MasteryTest {
    private static final RulesData D = RulesData.defaults();
    private static final List<String> BAND = List.of("Tank", "Warrior", "Mage", "Healer");
    private static final Points.Mastered K = Points.defaults().mastery();

    private static Mastery kept(Mastery m) {
        return Mastery.read(JsonParser.parseString(m.toJson().toString()).getAsJsonObject());
    }

    /** The first land won brings two points, the first land lost at its middle one; each homecoming counts once, and who stayed at home gathers nothing. */
    @Test
    void whoWalkedAlongGathers() {
        Mastery m = new Mastery();
        assertTrue(m.isEmpty());
        List<Mastery.Gain> got = m.comes(77, 1, 10, true, BAND);
        assertEquals(BAND, got.stream().map(Mastery.Gain::hero).toList());
        assertEquals(new Mastery.Gain("Tank", 0, 15, 2, 2), got.get(0));
        assertEquals(List.of(), m.comes(77, 1, 10, true, BAND), "the same homecoming again");
        assertEquals(15, m.experience("Tank"));
        assertEquals(0, m.points("Ranger"));
        assertEquals(new Mastery.Gain("Mage", 15, 18, 2, 0), m.comes(77, 2, 3, false, BAND).get(2), "the next land of the same journey");
        assertEquals(1, m.comes(78, 1, 5, false, List.of("Ranger", "Ranger")).size(), "two of one class are one hero here");
        assertEquals(1, m.points("Ranger"));
        assertArrayEquals(new int[]{1, 11}, m.far("Ranger"));
    }

    /** Ten at the most, however far they walk; the way there is long and every homecoming of a land won brings the next one nearer. */
    @Test
    void tenAtTheMost() {
        Mastery m = new Mastery();
        int lands = 0, last = 0, most = 0, since = 0;
        while (m.points("Mage") < 10) {
            int now = m.comes(++lands, 1, 10, true, List.of("Mage")).get(0).points();
            since = now > last ? 0 : since + 1;
            most = Math.max(most, since);
            last = now;
        }
        assertTrue(lands >= 12 && lands <= 18, "ten points after " + lands + " lands won");
        assertTrue(most <= 2, most + " lands in a row without a point");
        assertEquals(10, K.levels().size());
        m.comes(99, 3, 10, true, List.of("Mage"));
        assertEquals(10, m.points("Mage"));
        assertArrayEquals(new int[]{0, 0}, m.far("Mage"));
    }

    @Test
    void pointsArePlacedAndTakenBack() {
        Mastery m = new Mastery();
        assertThrows(IllegalStateException.class, () -> m.place("Tank", Attribute.LUCK));
        for (int i = 1; i <= 3; i++) m.comes(i, 1, 10, true, BAND);
        assertEquals(4, m.left("Tank"));
        for (int i = 0; i < 3; i++) m.place("Tank", Attribute.VITALITY);
        m.place("Tank", Attribute.LUCK);
        assertEquals(0, m.left("Tank"));
        assertThrows(IllegalStateException.class, () -> m.place("Tank", Attribute.LUCK));
        assertEquals("the Nine Lives", Points.defaults().title(m.placed("Tank")));
        Mastery again = kept(m);
        assertEquals(m.toJson(), again.toJson());
        assertEquals(new Placed().set(Attribute.VITALITY, 3).set(Attribute.LUCK, 1), again.placed("Tank"));
        assertEquals(List.of(), again.comes(3, 1, 10, true, BAND), "which homecoming was the last is kept too");
        again.takeBack("Tank");
        assertEquals(4, again.left("Tank"));
        assertEquals(Attribute.LUCK, again.placed("Tank").last, "where the last one went is not forgotten");
        assertEquals(4, again.left("Warrior"));
        again.takeBack("Nobody");
        assertFalse(again.toJson().getAsJsonObject("heroes").has("Nobody"));
    }

    /** It lies in the profile beside what was there; a profile from before it has none, and a hero with more placed than it has now places them anew. */
    @Test
    void itIsKeptInTheProfile() {
        Profile p = Profile.fromJson(JsonParser.parseString("{\"v\":1,\"styles\":[\"fire\"],\"later\":{\"x\":1}}").getAsJsonObject());
        assertTrue(p.mastery().isEmpty());
        assertFalse(p.toJson().has("mastery"));
        p.mastery().comes(5, 2, 10, true, BAND);
        p.mastery().place("Healer", Attribute.SPIRIT);
        JsonObject o = p.toJson();
        Profile q = Profile.fromJson(JsonParser.parseString(o.toString()).getAsJsonObject());
        assertEquals(o, q.toJson());
        assertEquals(1, q.mastery().placed("Healer").of(Attribute.SPIRIT));
        assertTrue(q.unlocked("fire") && q.toJson().has("later"));
        o.getAsJsonObject("mastery").getAsJsonObject("heroes").getAsJsonObject("Healer").addProperty("experience", 0);
        assertEquals(0, Profile.fromJson(o).mastery().placed("Healer").total());
    }

    /** They set off with what was placed; what was not is asked for on the road; at home everything may be placed anew. */
    @Test
    void theySetOffWithTheirPoints() {
        Rules k = Rules.play();
        k.lay("foes");
        k.set("POINTS", 1);
        Mastery m = new Mastery();
        for (int i = 1; i <= 3; i++) m.comes(i, 1, 10, true, BAND);
        for (int i = 0; i < 4; i++) m.place("Tank", Attribute.VITALITY);
        m.place("Mage", Attribute.MIND);
        Run run = new Run(k, D, BAND.stream().map(D::hero).toList(), List.of(), new Rng(9), 2);
        int plain = run.party.get(0).maxHp;
        m.setsOff(run);
        assertEquals(List.of(), run.notes(), "nothing is said of it");
        Journey j = new Journey(run, Set.of());
        Unit tank = j.party().get(0);
        assertEquals(List.of(plain + 4 * (int) k.PT.get("HEALTH", 0), tank.maxHp), List.of(tank.maxHp, tank.hp));
        assertEquals(List.of(0, 4, 3, 4), List.of(0, 1, 2, 3).stream().map(s -> j.run().growth().pointsLeft(s)).toList());
        assertEquals(Journey.Step.WALK, j.step());
        // at home: one goes from hero to hero
        var g = j.run().growth();
        g.takeBack(0);
        assertEquals(4, g.pointsLeft(0));
        assertEquals(List.of(plain, plain), List.of(tank.maxHp, tank.hp));
        for (int i = 0; i < 4; i++) g.place(3, Attribute.SPIRIT);
        for (int i = 0; i < 4; i++) g.place(0, Attribute.LUCK);
        assertThrows(IllegalStateException.class, () -> g.place(0, Attribute.LUCK));
        assertEquals("the Clover Leaf", Points.defaults().title(g.placed(0)));
        // ... and the rest is asked for on the road
        SimTraveller t = new SimTraveller(k, D);
        t.foot = true;
        Journey over = t.play(j);
        assertEquals(Journey.Step.OVER, over.step());
        if (over.run().level() == 15) for (int s = 0; s < 4; s++) assertEquals(18, over.run().growth().placed(s).total());
        else assertTrue(over.run().growth().placed(1).total() >= 4);
    }

    /** Twenty-one names, no two alike, none longer than a line under a hero's name; every one can be had. */
    @Test
    void everyBuildHasItsName() {
        Set<String> all = new HashSet<>();
        for (Attribute a : Attribute.values()) {
            all.add(Points.defaults().title(new Placed().add(a)));
            for (Attribute b : Attribute.values()) if (a != b) all.add(Points.defaults().title(new Placed().set(a, 5).set(b, 4)));
        }
        assertEquals(21, all.size());
        List<String> long_ = new ArrayList<>(all);
        long_.removeIf(s -> s.length() <= 20 && s.startsWith("the "));
        assertEquals(List.of(), long_);
        Points p = Points.defaults();
        assertEquals("the Gambler", p.title(new Placed().set(Attribute.LUCK, 6).set(Attribute.MIGHT, 7).set(Attribute.SPIRIT, 5)));
        assertEquals("the Dancing Bear", p.title(new Placed().set(Attribute.LUCK, 2).set(Attribute.AGILITY, 2).set(Attribute.VITALITY, 2)), "of equals the first shown");
        assertEquals(null, p.title(new Placed()));
    }
}
