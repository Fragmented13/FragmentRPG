package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.rules.growth.Picks;
import dev.fragment.rpg.rules.points.Attribute;
import dev.fragment.rpg.rules.points.Placed;
import dev.fragment.rpg.rules.points.Points;
import dev.fragment.rpg.rules.sim.JourneySim;
import dev.fragment.rpg.rules.sim.SimTraveller;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

/**
 * Attribute points (Rules.POINTS): their words, what one of them changes, who is asked and when, a journey saved from before there were any, and
 * what a hero brings along. That every number and every roll is the model's is {@code growth.PointsScenesTest}'s and {@code growth.PointsRunTest}'s.
 */
class PointsTest {
    private static final RulesData D = RulesData.defaults();
    private static final Points P = Points.defaults();
    private static final List<String> CLASSES = List.of("Tank", "Warrior", "Mage", "Healer", "Ranger");

    private static Rules rules(boolean points) {
        Rules k = Rules.play();
        k.lay("foes");
        k.set("POINTS", points ? 1 : 0);
        return k;
    }

    private static Journey journey(Rules k, long seed) {
        return JourneySim.journey(k, D, "coop", new Rng(seed), null);
    }

    private static Journey read(Rules k, Journey j, List<String> notes) {
        return Journey.fromJson(k, D, JsonParser.parseString(j.toJson().toString()).getAsJsonObject(), notes);
    }

    /** Eighteen steps, each told in sixty letters with its number in them, no two of one name, none of a card's, a spell's or a trophy's; no percentages. */
    @Test
    void everyStepIsToldInSixtyLetters() {
        Set<String> names = new HashSet<>();
        Growth g = D.growth();
        g.cards().forEach(c -> names.add(c.id));
        g.forms().forEach(f -> names.add(f.id));
        g.trophies().forEach(t -> names.add(t.name));
        int n = 0;
        for (Attribute a : Attribute.values()) {
            assertFalse(P.name(a).isEmpty());
            for (Points.Step s : P.steps(a)) {
                n++;
                String say = s.say().replace(Points.N, String.valueOf((int) s.number(10)));
                assertTrue(say.length() <= 60, say.length() + ": " + say);
                assertTrue(names.add(s.id()), s.id() + " is the name of something else");
                assertFalse((s.say() + s.more()).contains("%"), s.id());
                assertEquals(s.say().contains(Points.N), s.shows() != null, s.id());
            }
        }
        assertEquals(18, n);
    }

    /** At level 1 nobody has placed any: the heroes are those the game has without points. */
    @Test
    void whoBeginsIsWhoItWas() {
        for (String c : CLASSES) {
            Unit a = Unit.hero(rules(false), D.hero(c), 1), b = Unit.hero(rules(true), D.hero(c), 1);
            assertEquals(List.of(a.maxHp, a.power, a.magic, a.maxMana, a.flow, a.flipsMax, a.sidesMax), List.of(b.maxHp, b.power, b.magic, b.maxMana, b.flow, b.flipsMax, b.sidesMax), c);
        }
    }

    /** A point is there as it is placed: what the hero can use up now is there now, and a hurt hero stays as hurt as he was. */
    @Test
    void aPointIsThereAtOnce() {
        Rules k = rules(true);
        Journey j = journey(k, 3);
        Picks g = j.run().growth();
        Unit u = j.party().get(1);
        u.hp -= 20;
        int hp = u.hp, most = u.maxHp, flips = u.flips, sides = u.sides;
        double mana = u.maxMana, power = u.power;
        g.points(1, 7);
        assertEquals(0, g.placing(), "the first by the seats");
        for (int i = 0; i < 6; i++) g.place(Attribute.VITALITY);
        assertEquals(1, g.placing());
        for (Attribute a : Attribute.values()) g.place(a);
        assertEquals(2, g.placing());
        int health = (int) k.PT.get("HEALTH", 0);
        assertEquals(List.of(hp + health, most + health, flips + 1, sides + 1), List.of(u.hp, u.maxHp, u.flips, u.sides));
        assertEquals(mana + k.PT.get("MANA", 0), u.maxMana);
        assertEquals(power + k.PT.get("MIGHT", 0), u.power);
        assertEquals("{\"might\":1,\"mind\":1,\"vitality\":1,\"spirit\":1,\"agility\":1,\"luck\":1,\"last\":\"luck\"}", g.placed(1).toJson().toString());
        assertEquals(List.of("Deep Breath", "Dug In"), P.learned(g.placed(0)).stream().map(Points.Step::id).toList());
        assertEquals(Attribute.LUCK, P.ready("Warrior", g.placed(1)), "the raised tile is the last one's");
        assertEquals(Attribute.MIGHT, P.ready("Warrior", new Placed()), "at first the class's own");
    }

    /** Hero by hero: a hero's points, then its forms, then its cards; whoever is left alone keeps what is due. */
    @Test
    void aPointComesBeforeTheCard() {
        Rules k = rules(true);
        Journey j = journey(k, 3);
        Picks g = j.run().growth();
        g.first(2);
        g.points(1, 4);
        g.levels(2, 4);
        g.first(2);
        assertEquals(2, g.asked());
        g.place(Attribute.LUCK);
        assertEquals(2, g.pointsLeft(2));
        g.first(0);
        assertEquals(0, g.placing());
        for (int i = 0; i < 3; i++) g.place(Attribute.MIGHT);
        assertEquals(-1, g.placing());
        assertEquals(0, g.offer().seat(), "his card, once his points are placed");
        g.first(2);
        assertEquals(2, g.placing());
        assertTrue(g.waits(0) && g.waits(1) && g.waits(3));
        g.place(Attribute.LUCK);
        g.place(Attribute.LUCK);
        assertEquals(2, g.offer().seat());
        assertThrows(IllegalStateException.class, () -> g.place(Attribute.LUCK));
    }

    /** A journey from before there were points goes on: its heroes keep their numbers at the level they have, each new level brings one point, and no step back. */
    @Test
    void aJourneyFromBeforeGoesOnWithThem() {
        Rules was = rules(false), now = rules(true);
        int turned = 0;
        for (long seed = 1; seed <= 16; seed++) {
            for (boolean foot : new boolean[]{false, true}) {
                Journey j = journey(was, seed);
                SimTraveller t = new SimTraveller(was, D);
                t.foot = foot;
                int stop = (int) (seed * 7 % 27);
                while (j.step() != Journey.Step.OVER && (j.where().passed() < stop || seed % 2 == 0 && j.step() == Journey.Step.PICK)) j = t.step(j);
                if (j.step() == Journey.Step.OVER) continue;
                String at = "seed " + seed + (foot ? " on foot" : "") + " at " + j.where() + ", " + j.step() + ": ";
                List<String> notes = new ArrayList<>();
                Journey n = read(now, j, notes);
                assertEquals(1, notes.stream().filter(x -> x.startsWith("attribute points")).count(), at + notes);
                assertEquals(j.step(), n.step(), at);
                for (int s = 0; s < 4; s++) {
                    Unit a = j.party().get(s), b = n.party().get(s);
                    assertEquals(List.of(a.level, a.hp, a.maxHp, a.power, a.magic, a.maxMana, a.flow, a.flips, a.sides), List.of(b.level, b.hp, b.maxHp, b.power, b.magic, b.maxMana, b.flow, b.flips, b.sides), at + a.name);
                }
                int level = j.run().level();
                SimTraveller u = new SimTraveller(now, D);
                u.foot = foot;
                u.each = x -> read(now, x, new ArrayList<>());
                n = u.play(n);
                assertEquals(Journey.Step.OVER, n.step(), at);
                if (n.run().level() == 15) for (int s = 0; s < 4; s++) assertEquals(15 - level, n.run().growth().placed(s).total(), at + "a point for every level since");
                turned++;
            }
        }
        assertTrue(turned >= 25, turned + " journeys were still under way");
    }

    /** ... and one with points goes on where the game plays without them; what was placed is still in its save. */
    @Test
    void aJourneyWithThemGoesOnWithout() {
        Rules with = rules(true), without = rules(false);
        for (long seed = 1; seed <= 6; seed++) {
            Journey j = journey(with, seed);
            SimTraveller t = new SimTraveller(with, D);
            while (j.step() != Journey.Step.OVER && j.where().passed() < 12) j = t.step(j);
            if (j.step() == Journey.Step.OVER) continue;
            Journey n = read(without, j, new ArrayList<>());
            assertEquals(-1, n.run().placing());
            assertEquals(j.run().growth().placed(0), n.run().growth().placed(0));
            assertNotNull(new SimTraveller(without, D).play(n).end());
        }
    }

    /** What the heroes bring along is theirs from the first step, whole, and still theirs when a lost fight brings the band back. */
    @Test
    void whatTheyBringAlongIsThere() {
        Rules k = rules(true);
        Run run = new Run(k, D, List.of(D.hero("Tank"), D.hero("Warrior"), D.hero("Mage"), D.hero("Healer")), List.of(), new Rng(4), 2);
        Placed his = new Placed().set(Attribute.VITALITY, 3).set(Attribute.LUCK, 2);
        int most = run.party.get(0).maxHp, flips = run.party.get(0).flips;
        run.growth().begins(0, his);
        Journey j = new Journey(run, Set.of());
        Unit u = j.party().get(0);
        assertEquals(List.of(most + 3 * (int) k.PT.get("HEALTH", 0), u.maxHp, flips + 2), List.of(u.maxHp, u.hp, u.flips));
        assertEquals(his, j.run().growth().placed(0));
        assertEquals(new Placed(), j.run().growth().placed(1));
        assertNull(read(k, j, new ArrayList<>()).run().growth().offer());
        j.run().back();
        assertEquals(his, j.run().growth().placed(0));
        assertEquals(u.maxHp, j.party().get(0).maxHp);
    }

    /** A tester's jump places by each class's plan. */
    @Test
    void aJumpPlacesByThePlan() {
        Rules k = rules(true);
        Journey j = journey(k, 2);
        j.jump(3, 1, 1);
        for (int s = 0; s < 4; s++) assertEquals(P.planned(k, j.party().get(s).name, j.run().level()), j.run().growth().placed(s));
    }
}
