package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Stage;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * stage.json and clips.json against the stage's maths (P3.1): the file ships the numbers StageTest holds, every unit of
 * the rules has a box read from its model, and the fights the rules can make stand clear at those numbers.
 */
class StageDataTest {
    private final Look look = Look.load();
    private final RulesData data = RulesData.defaults();

    @Test
    void theFileShipsTheNumbersTheTestsHold() {
        assertEquals(new Stage.Numbers(3.0, 0.3, -0.9, 0.7), look.numbers());
        assertEquals(new Stage.Lens(44, 0.0, 0.3, 0.35, -1.2, 12.3, 3.15, 0.04, 0.04, 2.2), look.lens());
        assertEquals(0.3, look.clear(), 1e-12);
        assertEquals(44, look.fov(), 1e-12);
        // the Motion tab's jolt was set at the client's own 96 degrees: at 44 it is 0.36 of the angle
        assertEquals(Math.tan(Math.toRadians(22)) / Math.tan(Math.toRadians(48)), look.angleScale(), 1e-12);
        assertEquals(0, look.lightHour(), 1e-12, "no hour is chosen for a fight until Angel picks one");
        assertNotNull(look.checks().getAsJsonArray("partySeats"));
        assertNotNull(look.checks().getAsJsonObject("overview").getAsJsonObject("eye"));
    }

    @Test
    void aNumberCanBeSetAndOnlyANumberThatIsThere() {
        Look l = Look.load();
        assertNull(l.set("camera.fov", 58));
        assertEquals(58, l.fov(), 1e-12);
        assertNull(l.set("camera.overview.from.u", 4.5));
        assertEquals(4.5, l.lens().fromU(), 1e-12);
        assertNull(l.set("light.hour", 17.5));
        assertEquals(17.5, l.lightHour(), 1e-12);
        assertNotNull(l.set("camera.nothing", 1));
        assertNotNull(l.set("seats", 1));
        assertNotNull(l.set("standIn", 1));
        assertNotNull(l.set("camera.overview.from.u.deeper", 1));
        assertTrue(l.stageJson().contains("\"fov\": 58"));
        assertEquals(44, look.fov(), 1e-12, "another copy of the file is untouched");
    }

    @Test
    void everyUnitOfTheRulesHasABoxFromItsModel() {
        List<UnitDef> all = new ArrayList<>(data.enemies());
        all.addAll(data.allies());
        assertTrue(all.size() >= 10);
        for (UnitDef d : all) {
            Look.UnitLook l = look.unit(d.name);
            assertNotNull(l, "clips.json has no look for " + d.name);
            Stage.Size b = l.box();
            assertNotSame(Look.PERSON, b, d.name + " has no box in clips.json: it would be taken for a person");
            assertTrue(b.nose() > 0.1 && b.nose() < 2.5 && b.tail() > 0.05 && b.tail() < 2.5, d.name + " reaches " + b.nose() + " ahead and " + b.tail() + " behind");
            assertTrue(b.halfWide() > 0.2 && b.halfWide() < 1.5 && b.tall() > 0.5 && b.tall() < 3.5, d.name + " is " + 2 * b.halfWide() + " wide and " + b.tall() + " tall");
        }
        assertEquals(1.89, look.player.box().tall(), 1e-9, "the player's own model");
        // a wolf and a bear are long: their length is what sets how far apart a line of them stands
        assertTrue(look.unit("Wolf").box().nose() + look.unit("Wolf").box().tail() > 3.0);
        assertTrue(look.unit("Bear").box().nose() + look.unit("Bear").box().tail() > 2.5);
    }

    /** The party the rules name, standing by threat as Lineup stands it; each creature at the middle of its scale. */
    private List<Stage.Seat> stand(String[] party, String[] enemies) {
        List<UnitDef> p = new ArrayList<>();
        for (String n : party) {
            UnitDef d;
            try {
                d = data.hero(n);
            } catch (IllegalArgumentException e) {
                d = data.ally(n);
            }
            p.add(d);
        }
        p.sort((a, b) -> Double.compare(b.threat, a.threat));
        List<Stage.Size> mine = new ArrayList<>(), theirs = new ArrayList<>();
        for (UnitDef d : p) mine.add(look.unit(d.name) == null ? look.player.box() : look.unit(d.name).box().scaled(scale(d.name)));
        for (String n : enemies) theirs.add(look.unit(n).box().scaled(scale(n)));
        return Stage.formation(mine, theirs, look.numbers(), look.lens());
    }

    /** The middle of the scale the game gives a role (its model asset's MinScale and MaxScale, 0.7.7). */
    private static double scale(String unit) {
        return switch (unit) {
            case "Wolf" -> 0.85;
            case "Bear" -> 1.075;
            case "Trork Warrior", "Trork Doctor Witch", "Aberrant Brute" -> 1.1;
            case "Trork Chieftain" -> 1.15;
            default -> 1.0;
        };
    }

    @Test
    void theFightsTheRulesMakeStandClear() {
        String[][][] fights = {
                {{"Mage", "Bear"}, {"Wolf", "Skeleton Archer", "Trork Warrior"}},                  // /rpg fight
                {{"Mage", "Bear", "Wolf", "Owl"}, {"Wolf", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
                {{"Mage", "Bear", "Wolf", "Wolf"}, {"Wolf", "Wolf", "Wolf", "Wolf"}},              // the longest line there is
                {{"Tank", "Warrior", "Mage", "Healer"}, {"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
                {{"Tank", "Warrior", "Mage", "Healer"}, {"Trork Chieftain", "Trork Warrior", "Ghoul"}},
                {{"Mage", "Bear", "Wolf", "Owl"}, {"Aberrant Brute", "Zombie", "Skeleton Archer"}},
        };
        double[] back = new double[fights.length];
        for (int i = 0; i < fights.length; i++) {
            List<Stage.Seat> seats = stand(fights[i][0], fights[i][1]);
            Stage.Shot shot = Stage.fit(seats, look.lens(), Lineup.ASPECT);
            back[i] = shot.back();
            assertTrue(shot.back() < look.lens().maxBack() - 0.03, "fight " + i + " does not fit the picture from as far as the eye may go");
            for (Stage.Seen s : Stage.covered(seats, shot, look.fov(), 1920, 1080, 4)) {
                assertEquals(1.0, s.shown(), 1e-9, "fight " + i + ": a unit is covered or cut");
                assertTrue(s.y0() > 300 - 54 * (5 - fights[i][1].length) || s.x1() < 1520, "fight " + i + ": a unit stands under the enemies' plates: " + s);
                assertTrue(s.y0() > 176 && s.y1() < 780, "fight " + i + ": a unit stands under the rail, the party's plates or the skill bar: " + s);
            }
        }
        assertTrue(back[0] <= 1.1, "the test fight is seen from nearly the nearest: " + back[0]);
        assertTrue(back[3] <= 1.1, "and four people against four: " + back[3]);
        assertTrue(back[1] > 1.2 && back[2] > back[1], "a line of long beasts is seen from further away: " + back[1] + ", " + back[2]);
    }
}
