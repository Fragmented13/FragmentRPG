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
        assertEquals(new Stage.HitNumbers(0.5, 1.0, 1.4, 0.05, 0.62, 0.515), look.hit());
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

    /**
     * Every unit the rules have, hit by every prop a fight can stand on it, at the smallest and the largest the game
     * makes a creature (0.8 to 1.25 covers the roles read so far): the drawing hangs in front of the unit's near
     * side, and its middle within the unit's height.
     */
    @Test
    void aHitFitsEveryUnitOfTheRules() {
        List<Stage.Size> boxes = new ArrayList<>();
        boxes.add(look.player.box());
        for (UnitDef d : data.enemies()) boxes.add(look.unit(d.name).box());
        for (UnitDef d : data.allies()) boxes.add(look.unit(d.name).box());
        int fitted = 0;
        for (Prop.Def def : Prop.all().values()) {
            if (def.fits() <= 0 || def.of() != null) continue;             // a copy is stood through its prop
            fitted++;
            for (Stage.Size at1 : boxes) {
                for (double s : new double[]{0.8, 1, 1.25}) {
                    for (boolean special : new boolean[]{false, true}) {
                        Stage.Size box = at1.scaled(s);
                        Prop.Def copy = Prop.level(def, box, special, look.hit());
                        Stage.Hit h = copy.fit(box, special, look.hit());
                        assertTrue(h.scale() >= look.hit().least() && h.scale() <= (special ? look.hit().special() : look.hit().most()));
                        assertTrue(copy.front() * h.scale() + h.out() >= box.halfWide() + look.hit().clear() - 1e-9,
                                copy.id() + ": its drawing would hang inside a unit " + 2 * box.halfWide() + " wide");
                        double middle = copy.chest() * h.scale(), want = Stage.want(box, look.hit());
                        assertTrue(middle > 0.4 * box.tall() && middle < 0.8 * box.tall(), copy.id() + ": its middle at " + middle + " of a unit " + box.tall() + " tall");
                        assertTrue(Math.abs(middle - want) <= 0.2 * box.tall(), copy.id() + ": its middle at " + middle + ", wanted at " + want);
                        assertTrue(copy.wide() * h.scale() < 3.3, copy.id() + " would be " + copy.wide() * h.scale() + " blocks across");
                        // and for the overview's eye, wherever along the line the unit stands and whichever side it is on
                        // (0.1.18): the drawing in front of the box as that eye sees it, never further out than a unit's length
                        for (double f = -9; f <= 9; f += 3) {
                            for (boolean enemy : new boolean[]{true, false}) {
                                double[] feet = {f, 0.3}, eye = {-1.2, 13.1};
                                Stage.HitPlace p = copy.place(box, enemy, special, feet, eye, look.hit());
                                double along = (p.f() - f) * p.toF() + (p.r() - 0.3) * p.toR();
                                double reach = Stage.reach(box, enemy ? -p.toF() : p.toF(), p.toR());
                                assertTrue(along + copy.front() * p.scale() >= reach + look.hit().clear() - 1e-9, copy.id() + " would hang inside a unit at " + f);
                                assertTrue(along < 1.6, copy.id() + " would stand " + along + " from a unit's feet");
                            }
                        }
                    }
                }
            }
        }
        // who is special: the rules' mini-boss and boss, and nobody else; every other unit of the rules has a hit at its own size or smaller
        assertEquals("Aberrant Brute", data.lead(UnitDef.Role.MINI).name);
        assertEquals("Trork Chieftain", data.lead(UnitDef.Role.BOSS).name);
        Prop.Def claws = Prop.def("Rpg_Prop_Claw_Swipe");
        for (UnitDef d : data.enemies()) {
            boolean special = d.role != UnitDef.Role.NORMAL;
            double scale = claws.fit(look.unit(d.name).box(), special, look.hit()).scale();
            if (special) assertTrue(scale > 1.2, d.name + " is special and has its hits at " + scale);
            else assertTrue(scale <= 1.0, d.name + " is an ordinary enemy and has its hits at " + scale);
        }
        assertTrue(fitted >= 2);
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

    static final String[][][] FIGHTS = {
            {{"Mage", "Bear"}, {"Wolf", "Skeleton Archer", "Trork Warrior"}},                  // /rpg fight
            {{"Mage", "Bear", "Wolf", "Owl"}, {"Wolf", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
            {{"Mage", "Bear", "Wolf", "Wolf"}, {"Wolf", "Wolf", "Wolf", "Wolf"}},              // the longest line there is
            {{"Tank", "Warrior", "Mage", "Healer"}, {"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
            {{"Tank", "Warrior", "Mage", "Healer"}, {"Trork Chieftain", "Trork Warrior", "Ghoul"}},
            {{"Mage", "Bear", "Wolf", "Owl"}, {"Aberrant Brute", "Zombie", "Skeleton Archer"}},
    };

    /**
     * In the fights the rules can make, a bolt from anyone at anyone on the other side has a way that passes everybody
     * else, and it is a quiet one: held out or swung a little toward the camera, never over heads, never through.
     */
    @Test
    void inTheFightsTheRulesMakeABoltPassesEverybodyElse() {
        int ways = 0, plain = 0, swung = 0;
        double widest = 0, sharpest = 0, longest = 1;
        for (int i = 0; i < FIGHTS.length; i++) {
            List<Stage.Seat> seats = stand(FIGHTS[i][0], FIGHTS[i][1]);
            for (Stage.Seat c : seats) {
                for (Stage.Seat t : seats) {
                    if (c.enemy() == t.enemy()) continue;
                    List<Stage.Seat> other = new ArrayList<>(seats);
                    other.remove(c);
                    other.remove(t);
                    double d = Math.hypot(t.f() - c.f(), t.r() - c.r());
                    double[] from = {c.f() + 0.5 * (t.f() - c.f()) / d, c.r() + 0.5 * (t.r() - c.r()) / d, 1.0};
                    double[] to = {t.f(), t.r(), 0.9};
                    Stage.Path way = Stage.path(from, to, other, EffectCue.BOLT_CLEAR, c.size().halfWide() + 0.1, t.size().halfWide() * 0.9);
                    assertEquals(0, Stage.struck(way, other, EffectCue.BOLT_CLEAR, null), "fight " + i + ": a bolt from " + c + " at " + t + " flies through somebody");
                    if (way.straight()) plain++;
                    else {
                        swung++;
                        assertTrue(way.via[1] > Math.max(way.from[1], way.to[1]), "fight " + i + ": a bolt goes over heads from " + c + " at " + t);
                        double[] h = way.heading(0);
                        sharpest = Math.max(sharpest, Math.toDegrees(Math.abs(Math.atan2(h[1], Math.abs(h[0])) - Math.atan2(way.to[1] - way.from[1], Math.abs(way.to[0] - way.from[0])))));
                    }
                    widest = Math.max(widest, way.swing());
                    longest = Math.max(longest, way.length() / new Stage.Path(from, null, to).length());
                    ways++;
                }
            }
        }
        System.out.printf("bolts in the rules' fights: %d ways, %d straight, %d swung; widest %.2f blocks, sharpest start %.0f degrees, longest %.3f of the line%n",
                ways, plain, swung, widest, sharpest, longest);
        // the widest is a back seat's bolt at a back seat down two lines of beasts, 25 blocks of flight
        assertTrue(widest <= 2.2, "a bolt swings " + widest + " blocks from its line");
        assertTrue(sharpest <= 45, "a bolt leaves its caster " + sharpest + " degrees off its line");
    }

    @Test
    void theFightsTheRulesMakeStandClear() {
        String[][][] fights = FIGHTS;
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
