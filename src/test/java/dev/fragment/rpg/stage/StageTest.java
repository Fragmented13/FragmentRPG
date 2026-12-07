package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.stage.Stage.Lens;
import dev.fragment.rpg.stage.Stage.Numbers;
import dev.fragment.rpg.stage.Stage.Seat;
import dev.fragment.rpg.stage.Stage.Seen;
import dev.fragment.rpg.stage.Stage.Shot;
import dev.fragment.rpg.stage.Stage.Size;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

/**
 * The stage's maths (P3.1): what the camera sees of a box against cases worked by hand, then the formation and its shot
 * for every size of fight: nobody stands in anybody, nobody covers anybody, both sides stand as tall, and an attacker
 * never stands in front of its target.
 */
class StageTest {
    /** The numbers stage.json ships (StageDataTest holds the file to them being the ones in use). */
    static final Numbers N = new Numbers(3.0, 0.3, -0.9, 0.7);
    static final Lens L = new Lens(44, 0.0, 0.3, 0.35, -1.2, 12.3, 3.15, 0.04, 0.04, 2.2);

    // sizes as the game's models give them (clips.json "box", at each role's middle scale)
    static final Size HUMAN = new Size(0.23, 0.20, 0.39, 1.89);
    static final Size ARCHER = new Size(0.41, 0.16, 0.40, 1.87);
    static final Size WOLF = new Size(1.50, 1.69, 0.49, 1.76).scaled(0.85);
    static final Size BEAR = new Size(1.52, 1.08, 0.84, 2.17).scaled(1.08);
    static final Size BIG_BEAR = new Size(1.52, 1.08, 0.84, 2.17).scaled(1.25);
    static final Size TRORK = new Size(0.84, 0.21, 0.85, 2.31).scaled(1.1);
    static final Size BRUTE = new Size(0.98, 0.49, 1.05, 2.67).scaled(1.1);
    static final Size OWL = new Size(0.27, 0.28, 0.48, 0.92);
    static final Size[] POOL = {HUMAN, ARCHER, WOLF, BEAR, BIG_BEAR, TRORK, BRUTE, OWL};

    // ---- what the camera sees, against cases worked by hand ------------------------------------------------------
    // A camera at (f 0, r 10, u 1) looks level across the lane with a 90 degree lens into a picture 1000 by 1000, so a
    // point d blocks from it and x blocks off its line stands 500 x / d px from the picture's middle.

    private static final Shot LEVEL = new Shot(new double[]{0, 10, 1}, new double[]{0, 0, 1}, 1);

    /** A box f from -1 to 1 and r from 4 to 5: its near face is 5 from the eye, so it is 200 px across (and 200 tall when 2 tall). */
    private static Seat near(double tall) {
        return new Seat(0, 4.5, new Size(1, 1, 0.5, tall), false);
    }

    /** A panel with no depth at r 0, 2 wide and 2 tall, its middle at f: 10 from the eye, so 100 px across and 100 tall. */
    private static Seat panel(double f) {
        return new Seat(f, 0, new Size(1, 1, 0, 2), false);
    }

    private static List<Seen> see(Seat... seats) {
        return Stage.covered(List.of(seats), LEVEL, 90, 1000, 1000, 2);
    }

    @Test
    void aUnitBehindAnotherIsNotSeen() {
        List<Seen> s = see(near(2), panel(0));
        assertEquals(1.0, s.get(0).shown(), 1e-9, "the near box hides behind nothing");
        assertEquals(0.0, s.get(1).shown(), 1e-9, "the panel stands wholly inside the near box's outline");
        assertEquals(200, s.get(0).x1() - s.get(0).x0(), 1e-6, "2 blocks across at 5 blocks is 200 px at this lens");
        assertEquals(100, s.get(1).x1() - s.get(1).x0(), 1e-6);
        assertEquals(100, s.get(1).tallPx(), 1e-6, "2 blocks tall at 10 blocks");
    }

    @Test
    void aUnitHalfBehindAnotherIsHalfSeen() {
        // the panel from f 1 to 3 bears 0.1 to 0.3; the near box covers out to 0.2 (its near corner: 1 block at 5)
        List<Seen> s = see(near(2), panel(2));
        assertEquals(0.5, s.get(1).shown(), 0.02);
        assertEquals(1.0, s.get(0).shown(), 1e-9);
        // a near box 1 block tall reaches from the floor to the eye's own height: it hides the panel's lower half
        s = see(near(1), panel(0));
        assertEquals(0.5, s.get(1).shown(), 0.02);
    }

    @Test
    void whatThePictureDoesNotHoldIsNotSeenAndThePartyStandsOnTheLeft() {
        // the picture's left edge is 10 blocks off the line at 10 blocks' distance: a panel from f -11 to -9 is cut in half
        List<Seen> s = see(panel(-10));
        assertEquals(0.5, s.get(0).shown(), 0.02);
        assertTrue(s.get(0).x1() < 500, "a unit on the party's side (f below 0) stands left of the picture's middle");
        assertTrue(see(panel(6)).get(0).x0() > 500, "and one on the enemies' side right of it");
    }

    // ---- the formation and its shot ---------------------------------------------------------------------------

    /** A picture wide and tall enough to hold any formation from any eye: it asks who covers whom, not what a frame cuts. */
    static final double WIDE_FOV = 60;
    static final int WIDE_W = 12000, WIDE_H = 3000;

    private static List<Seat> formation(List<Size> party, List<Size> enemies) {
        return Stage.formation(party, enemies, N, L);
    }

    private static boolean standIn(Seat a, Seat b) {
        return a.f0() < b.f1() && a.f1() > b.f0() && a.r0() < b.r1() && a.r1() > b.r0();
    }

    private static List<Size> pick(Random rng, int n) {
        List<Size> out = new ArrayList<>();
        for (int i = 0; i < n; i++) out.add(POOL[rng.nextInt(POOL.length)]);
        return out;
    }

    @Test
    void nobodyStandsInAnybodyAndNobodyCoversAnybody() {
        Random rng = new Random(31);
        int fights = 0;
        double farthest = 1;
        for (int p = 1; p <= 4; p++) {
            for (int e = 1; e <= 5; e++) {
                for (int k = 0; k < 12; k++) {
                    List<Seat> seats = formation(pick(rng, p), pick(rng, e));
                    for (int i = 0; i < seats.size(); i++) {
                        for (int j = i + 1; j < seats.size(); j++) {
                            assertFalse(standIn(seats.get(i), seats.get(j)), p + " against " + e + ": seats " + i + " and " + j + " stand in each other");
                        }
                    }
                    assertEquals(N.front(), seats.get(0).inner(), 1e-9, "the party's front unit stands with its nose at the front line");
                    assertEquals(N.front(), seats.get(p).inner(), 1e-9, "and the enemies'");
                    Shot shot = Stage.fit(seats, L, 16.0 / 9);
                    farthest = Math.max(farthest, shot.back());
                    // from the shot the fight gets, and from the nearest and the farthest the eye may stand
                    for (double back : new double[]{shot.back(), 1.0, L.maxBack()}) {
                        Shot at = Stage.shot(seats, L, back);
                        List<Seen> seen = Stage.covered(seats, at, WIDE_FOV, WIDE_W, WIDE_H, 16);
                        for (int i = 0; i < seen.size(); i++) {
                            assertTrue(seen.get(i).shown() >= 0.999, p + " against " + e + ", eye " + back + ": unit " + i + " is only " + seen.get(i).shown() + " shown");
                        }
                    }
                    if (shot.back() < L.maxBack() - 0.03) {
                        double left = 1920, right = 0;
                        for (Seen s : Stage.covered(seats, shot, L.fov(), 1920, 1080, 8)) {
                            assertTrue(s.shown() >= 0.999, "the fitted shot cuts a unit: " + s);
                            assertTrue(s.x0() >= 1920 * L.left() - 1 && s.x1() <= 1920 * (1 - L.right()) + 1, "a unit stands in the picture's margin: " + s);
                            assertTrue(s.y0() > 176 && s.y1() < 939, "a unit stands under the rail or the skill bar: " + s);
                            left = Math.min(left, s.x0());
                            right = Math.max(right, s.x1());
                        }
                        // the formation stands in the picture's middle: as far from the left edge as from the right
                        assertEquals(left, 1920 - right, 3, p + " against " + e + ": the units stand " + left + " px from the left edge and " + (1920 - right) + " from the right");
                    }
                    fights++;
                }
            }
        }
        assertEquals(240, fights);
        assertTrue(farthest > 1.2, "some of these fights are big enough to push the eye back");
    }

    @Test
    void theTestFightStandsAsTheNotesSay() {
        // a bear and a mage against a wolf, a skeleton archer and a trork warrior: the fight /rpg fight plays
        List<Seat> seats = formation(List.of(BEAR, HUMAN), List.of(WOLF, ARCHER, TRORK));
        Shot shot = Stage.fit(seats, L, 16.0 / 9);
        assertEquals(1.0, shot.back(), 0.05, "the test fight is seen from the nearest the eye stands");
        List<Seen> seen = Stage.covered(seats, shot, L.fov(), 1920, 1080, 4);
        for (Seen s : seen) assertEquals(1.0, s.shown(), 1e-9);
        assertTrue(seen.get(1).tallPx() > 185, "the hero stands " + seen.get(1).tallPx() + " px tall at 1080p (160 before P3.1)");
        assertTrue(seen.get(3).tallPx() > 165, "the archer " + seen.get(3).tallPx() + " (105 before)");
        // 6 blocks between the two fronts (3.9 before; the plan asks for 6 to 7)
        assertEquals(6.0, seats.get(2).f0() - seats.get(0).f1(), 1e-9);
    }

    @Test
    void bothSidesStandAsTall() {
        // the same four on each side: a unit at an enemy seat stands at least four fifths as tall as at the ally seat across
        for (Size s : POOL) {
            List<Size> four = List.of(s, s, s, s);
            List<Seat> seats = formation(four, four);
            List<Seen> seen = Stage.covered(seats, Stage.fit(seats, L, 16.0 / 9), L.fov(), 1920, 1080, 8);
            for (int i = 0; i < 4; i++) {
                double ratio = seen.get(4 + i).tallPx() / seen.get(i).tallPx();
                assertTrue(ratio >= 0.8 && ratio <= 1.0, "seat " + i + ": the enemy stands " + ratio + " as tall as the ally across");
            }
        }
    }

    @Test
    void anAttackerStandsBesideItsTargetAndNeverInFrontOfIt() {
        Random rng = new Random(7);
        double leastTarget = 1, leastAttacker = 1, farthestReach = 0, reachSum = 0;
        int stances = 0, madeWay = 0;
        for (int k = 0; k < 150; k++) {
            int p = 1 + rng.nextInt(4), e = 1 + rng.nextInt(5);
            List<Seat> seats = formation(pick(rng, p), pick(rng, e));
            Shot shot = Stage.fit(seats, L, 16.0 / 9);
            for (int a = 0; a < seats.size(); a++) {
                for (int t = 0; t < seats.size(); t++) {
                    Seat att = seats.get(a), tar = seats.get(t);
                    if (att.enemy() == tar.enemy()) continue;
                    double[] st = Stage.stance(att, tar, shot.eye(), 0.3);
                    Seat moved = att.at(st[0], st[1]);
                    assertTrue(moved.r() <= tar.r() + 1e-12, "the attacker stands no nearer the camera than its target");
                    // further in along the lane, at least 0.3 from its target's nose and seldom much more
                    double between = tar.enemy() ? tar.f0() - moved.f1() : moved.f0() - tar.f1();
                    assertTrue(between >= 0.3 - 1e-9, "an attacker stands " + between + " from its target's nose");
                    double reach = Math.hypot(between, tar.r() - moved.r());
                    farthestReach = Math.max(farthestReach, reach);
                    reachSum += reach;
                    List<Seat> then = new ArrayList<>(seats);
                    then.set(a, moved);
                    double[] way = Stage.makeWay(moved, tar, then, shot.eye());
                    for (int j = 0; j < then.size(); j++) {
                        if (Double.isNaN(way[j])) continue;
                        assertTrue(way[j] < then.get(j).r(), "whoever makes way goes deeper, away from the camera");
                        assertEquals(tar.enemy(), then.get(j).enemy(), "only the target's own side stands where an attacker comes");
                        then.set(j, then.get(j).at(then.get(j).f(), way[j]));
                        madeWay++;
                    }
                    for (int i = 0; i < then.size(); i++) {
                        for (int j = i + 1; j < then.size(); j++) assertFalse(standIn(then.get(i), then.get(j)), "units " + i + " and " + j + " stand in each other");
                    }
                    List<Seen> seen = Stage.covered(then, shot, WIDE_FOV, WIDE_W, WIDE_H, 16);
                    leastTarget = Math.min(leastTarget, seen.get(t).shown());
                    leastAttacker = Math.min(leastAttacker, seen.get(a).shown());
                    stances++;
                }
            }
        }
        assertTrue(stances > 1500 && madeWay > 300, stances + " stances, " + madeWay + " steps back");
        System.out.printf("stances: %d, %d steps back; reach on average %.2f, at most %.2f; least shown: target %.3f, attacker %.3f%n",
                stances, madeWay, reachSum / stances, farthestReach, leastTarget, leastAttacker);
        assertTrue(farthestReach <= 2.0, "an attacker stands " + farthestReach + " blocks from its target");
        assertTrue(leastTarget >= 0.9, "an attacker covered its target: only " + leastTarget + " of it showed");
        assertTrue(leastAttacker >= 0.9, "an attacker was covered where it stood: only " + leastAttacker + " of it showed");
    }

    /** A point is inside a unit's box, grown by grow on every side and on top. */
    private static boolean inside(double[] p, Seat s, double grow) {
        return p[0] > s.f0() - grow && p[0] < s.f1() + grow && p[1] > s.r0() - grow && p[1] < s.r1() + grow && p[2] < s.size().tall() + grow;
    }

    private static boolean clear(Stage.Path way, List<Seat> other, double grow) {
        for (int i = 18; i <= 282; i++) {
            double[] p = way.at(i / 300.0);
            for (Seat s : other) {
                if (inside(p, s, grow)) return false;
            }
        }
        return true;
    }

    @Test
    void aBoltPassesWhoeverStandsBetweenItsCasterAndItsTarget() {
        Random rng = new Random(11);
        int ways = 0, straight = 0, heldOut = 0, toSide = 0, swung = 0, over = 0, through = 0;
        double widest = 0, longest = 1, sharpest = 0;
        for (int k = 0; k < 150; k++) {
            int p = 1 + rng.nextInt(4), e = 1 + rng.nextInt(5);
            List<Seat> seats = formation(pick(rng, p), pick(rng, e));
            for (Seat c : seats) {
                for (Seat t : seats) {
                    if (c.enemy() == t.enemy()) continue;
                    List<Seat> other = new ArrayList<>(seats);
                    other.remove(c);
                    other.remove(t);
                    // a hand half a block toward the target, as the world side holds it; a chest
                    double d = Math.hypot(t.f() - c.f(), t.r() - c.r());
                    double[] from = {c.f() + 0.5 * (t.f() - c.f()) / d, c.r() + 0.5 * (t.r() - c.r()) / d, Math.min(1.1, 0.6 * c.size().tall())};
                    double[] to = {t.f(), t.r(), Math.min(0.9, 0.6 * t.size().tall())};
                    double reach = c.size().halfWide() + 0.1, side = t.size().halfWide() * 0.9;
                    Stage.Path way = Stage.path(from, to, other, 0.15, reach, side);
                    Stage.Path line = new Stage.Path(from, null, to);
                    if (clear(line, other, 0.16)) assertTrue(way.straight() && way.from == from && way.to == to, "a clear line was left: fight " + k);
                    assertTrue(way.from[0] == from[0] && way.from[2] == from[2] && way.from[1] - from[1] <= reach + 1e-9 && way.from[1] >= from[1],
                            "a bolt starts where its caster cannot hold it");
                    assertTrue(way.to[0] == to[0] && way.to[2] == to[2] && way.to[1] - to[1] <= side + 1e-9 && way.to[1] >= to[1], "a bolt lands off its target");
                    // looked at more finely than the rule looks, and against boxes a little smaller than its margin
                    if (!clear(way, other, 0.1)) through++;
                    else if (way.straight() && way.from == from) straight++;
                    else if (way.straight() && way.to == to) heldOut++;
                    else if (way.straight()) toSide++;
                    else if (way.via[1] <= Math.max(way.from[1], way.to[1]) + 1e-9) over++;
                    else swung++;
                    widest = Math.max(widest, way.swing());
                    longest = Math.max(longest, way.length() / line.length());
                    double[] h = way.heading(0);
                    double turn = Math.toDegrees(Math.abs(Math.atan2(h[1], Math.abs(h[0])) - Math.atan2(to[1] - way.from[1], Math.abs(to[0] - way.from[0]))));
                    sharpest = Math.max(sharpest, turn);
                    ways++;
                }
            }
        }
        System.out.printf("bolts: %d ways; %d straight, %d from a hand held out, %d to the target's near side, %d swung past, %d over, %d through; widest swing %.2f, longest %.2f of the line, sharpest start %.0f degrees%n",
                ways, straight, heldOut, toSide, swung, over, through, widest, longest, sharpest);
        assertTrue(ways > 1500 && swung > 50, ways + " ways, " + swung + " swung");
        assertEquals(0, through, "a bolt flew through a unit");
        // these are the stage's hardest formations (four against five, bears and brutes among them): even there
        assertTrue(widest <= 3.0, "a bolt swings " + widest + " blocks from its line");
        assertTrue(longest <= 1.2, "a bolt's way is " + longest + " of the straight line");
    }

    @Test
    void aBoltFliesAtOneSpeedAlongACurve() {
        // drawn hard toward a point near its start, the curve's own parameter runs slow, then fast; the bolt must not
        Stage.Path way = new Stage.Path(new double[]{-6, 0.2, 1.1}, new double[]{-4.3, 1.0, 1.7}, new double[]{4.3, -0.9, 0.9});
        assertEquals(-6, way.at(0)[0], 1e-9);
        assertEquals(4.3, way.at(1)[0], 1e-9);
        double step = way.length() / 20, last = way.at(0)[0];
        for (int i = 0; i < 20; i++) {
            double[] a = way.at(i / 20.0), b = way.at((i + 1) / 20.0);
            double d = Math.sqrt((b[0] - a[0]) * (b[0] - a[0]) + (b[1] - a[1]) * (b[1] - a[1]) + (b[2] - a[2]) * (b[2] - a[2]));
            assertEquals(step, d, step * 0.03, "step " + i + " of the flight");
            assertTrue(b[0] > last, "it never turns back along the lane");
            last = b[0];
        }
        // it leaves toward the point it is drawn to and arrives from it
        double[] h0 = way.heading(0), h1 = way.heading(1);
        assertTrue(h0[1] > 0 && h0[2] > 0, "it starts toward the camera and upward");
        assertTrue(h1[1] < 0 && h1[2] < 0, "and comes back in and down");
        // a straight way is the line itself
        Stage.Path line = new Stage.Path(new double[]{0, 0, 1}, null, new double[]{10, 0, 1});
        assertEquals(2.5, line.at(0.25)[0], 1e-9);
        assertEquals(10, line.length(), 1e-9);
        assertEquals(0, line.swing(), 0);
    }

    @Test
    void theOverviewMakesRoomForAHeroWhoHasFallen() {
        List<Seat> seats = formation(List.of(BEAR, HUMAN), List.of(WOLF, ARCHER, TRORK));
        Shot standing = Stage.fit(seats, L, 16.0 / 9);
        List<Seat> fallen = new ArrayList<>(seats);
        fallen.set(1, Stage.lying(seats.get(1)));
        assertEquals(HUMAN.tall(), fallen.get(1).f() - fallen.get(1).f0(), 1e-9, "a person lies behind its feet, as long as it stood");
        assertEquals(seats.get(0), Stage.lying(seats.get(0)), "a bear is longer than it is tall and lies within its own length");
        // the standing shot cuts into the margin where the body lies; the shot fitted again holds it
        Seen cut = Stage.covered(fallen, standing, L.fov(), 1920, 1080, 8).get(1);
        assertTrue(cut.x0() < 1920 * L.left(), "the lying hero reaches " + cut.x0() + " px from the left edge in the standing shot");
        Shot again = Stage.fit(fallen, L, 16.0 / 9);
        for (Seen s : Stage.covered(fallen, again, L.fov(), 1920, 1080, 8)) {
            assertTrue(s.shown() >= 0.999 && s.x0() >= 1920 * L.left() - 1 && s.x1() <= 1920 * (1 - L.right()) + 1, "the shot fitted again cuts a unit: " + s);
        }
        assertTrue(again.back() - standing.back() < 0.12, "the eye goes " + (again.back() - standing.back()) + " further back for it");
    }

    @Test
    void aJoltScalesWithTheLens() {
        assertEquals(1.0, Stage.angleScale(96, 96), 1e-12);
        // at 44 degrees the picture is 0.36 as tall in angle as at 96: the same dip would look 2.7 times as hard
        assertEquals(0.3638, Stage.angleScale(44, 96), 1e-3);
    }

    // ---- a hit's picture, fitted to the unit it lands on -----------------------------------------------------------
    // The numbers stage.json ships. A picture drawn for a wolf 1.76 tall, its drawing 0.469 toward the camera.

    static final Stage.HitNumbers H = new Stage.HitNumbers(0.5, 1.0, 1.4, 0.05, 0.62, 0.515);
    static final double FITS = 1.76, FRONT = 0.469;
    /** How high the middles of a prop and its two higher copies hang, at scale 1: 58, 77 and 99 texels of 64 to a block. */
    static final double[] CHESTS = {58 / 64.0, 77 / 64.0, 99 / 64.0};

    @Test
    void aHitIsOneSizeOnEveryOrdinaryUnitAndStoodClearOfItsNearSide() {
        // the wolf it was drawn for, at the game's scale 1: as it was built. Its flank is 0.49 from its middle, the
        // drawing hangs 0.469 from the prop's place: 0.49 + 0.05 - 0.469 nearer the camera
        Stage.Hit wolf = Stage.hit(new Size(1.50, 1.69, 0.49, 1.76), false, FITS, FRONT, H);
        assertEquals(1.0, wolf.scale(), 1e-12);
        assertEquals(0.071, wolf.out(), 1e-9);
        // a bear 2.17 tall has it no larger (Angel, Dec 5: sizes normal); its flank at 0.84, the drawing at 0.469
        Size bearBox = new Size(1.52, 1.08, 0.84, 2.17);
        Stage.Hit bear = Stage.hit(bearBox, false, FITS, FRONT, H);
        assertEquals(1.0, bear.scale(), 1e-12);
        assertEquals(0.84 + 0.05 - 0.469, bear.out(), 1e-12);
        // the hero and a Trork Warrior the same; the hero is narrow enough that the drawing already hangs clear
        Stage.Hit hero = Stage.hit(HUMAN, false, FITS, FRONT, H);
        assertEquals(1.0, hero.scale(), 1e-12);
        assertEquals(0, hero.out(), 1e-12);
        assertEquals(1.0, Stage.hit(new Size(0.84, 0.21, 0.85, 2.31), false, FITS, FRONT, H).scale(), 1e-12);
        assertEquals(1.0, Stage.hit(BRUTE, false, FITS, FRONT, H).scale(), 1e-12);
        // a unit shorter than a wolf still has it smaller: an owl at half its size, stood well toward the camera
        // (it is as wide as a wolf and half as tall); a unit 0.6 tall would have it at a third, and gets a half
        assertEquals(0.92 / 1.76, Stage.hit(OWL, false, FITS, FRONT, H).scale(), 1e-12);
        assertEquals(0.48 + 0.05 - 0.469 * 0.92 / 1.76, Stage.hit(OWL, false, FITS, FRONT, H).out(), 1e-12);
        assertEquals(0.5, Stage.hit(new Size(0.3, 0.3, 0.3, 0.6), false, FITS, FRONT, H).scale(), 1e-12);
    }

    @Test
    void aSpecialEnemyHasItLargerUpToTheMost() {
        // a mini-boss or a boss: by its height, as every unit was fitted before Dec 5
        Size chieftain = new Size(0.84, 0.21, 0.85, 2.31);
        assertEquals(2.31 / 1.76, Stage.hit(chieftain, true, FITS, FRONT, H).scale(), 1e-12);
        assertEquals(0.85 + 0.05 - 0.469 * 2.31 / 1.76, Stage.hit(chieftain, true, FITS, FRONT, H).out(), 1e-12);
        // a brute would have it at 1.67 of its size: 1.4 is the most
        assertEquals(1.4, Stage.hit(BRUTE, true, FITS, FRONT, H).scale(), 1e-12);
        // being special makes nothing smaller, and a small special unit is still fitted by its height
        assertEquals(1.0, Stage.hit(new Size(1.50, 1.69, 0.49, 1.76), true, FITS, FRONT, H).scale(), 1e-12);
        assertEquals(0.92 / 1.76, Stage.hit(OWL, true, FITS, FRONT, H).scale(), 1e-12);
    }

    @Test
    void aUnitThatStandsUprightIsHitAtTheChestAndABeastAtTheFlank() {
        Size wolf = new Size(1.50, 1.69, 0.49, 1.76), bear = new Size(1.52, 1.08, 0.84, 2.17), trork = new Size(0.84, 0.21, 0.85, 2.31);
        assertFalse(Stage.upright(wolf), "a wolf is longer than it is tall");
        assertFalse(Stage.upright(bear));
        assertTrue(Stage.upright(HUMAN));
        assertTrue(Stage.upright(trork));
        assertTrue(Stage.upright(OWL));
        assertEquals(0.515 * 1.76, Stage.want(wolf, H), 1e-12);
        assertEquals(0.62 * 1.89, Stage.want(HUMAN, H), 1e-12);
        // the copy whose middle is nearest: a wolf the prop as it was drawn (0.906), the hero the one at 1.20,
        // a Trork Warrior the one at 1.55; a bear's flank is nearer 1.20 than 0.906
        assertEquals(0, Stage.level(CHESTS, 1, Stage.want(wolf, H)));
        assertEquals(1, Stage.level(CHESTS, 1, Stage.want(HUMAN, H)));
        assertEquals(1, Stage.level(CHESTS, 1, Stage.want(ARCHER, H)));
        assertEquals(2, Stage.level(CHESTS, 1, Stage.want(trork, H)));
        assertEquals(1, Stage.level(CHESTS, 1, Stage.want(bear, H)));
        // a scaled prop's middle is scaled with it: a Chieftain at 1.31 is reached by the middle copy (1.58), not the high one (2.03)
        assertEquals(1, Stage.level(CHESTS, 2.31 / 1.76, Stage.want(trork, H)));
        // of two as near, the lower; one copy is itself
        assertEquals(0, Stage.level(new double[]{1.0, 1.4}, 1, 1.2));
        assertEquals(0, Stage.level(new double[]{0.9}, 1, 5));
    }

    @Test
    void aHitsDrawingHangsInFrontOfEveryUnitAndItsMiddleNearItsChest() {
        for (Size u : POOL) {
            for (double s : new double[]{0.8, 1, 1.25}) {
                for (boolean special : new boolean[]{false, true}) {
                    Size box = u.scaled(s);
                    Stage.Hit h = Stage.hit(box, special, FITS, FRONT, H);
                    assertTrue(h.scale() >= H.least() && h.scale() <= (special ? H.special() : H.most()), "scale " + h.scale());
                    assertTrue(h.out() >= 0);
                    assertTrue(FRONT * h.scale() + h.out() >= box.halfWide() + H.clear() - 1e-9, "the drawing would hang inside a unit " + 2 * box.halfWide() + " wide");
                    double want = Stage.want(box, H), middle = CHESTS[Stage.level(CHESTS, h.scale(), want)] * h.scale();
                    assertTrue(Math.abs(middle - want) <= 0.2 * box.tall(), "the middle at " + middle + " where " + want + " is wanted, of a unit " + box.tall() + " tall");
                    assertTrue(middle > 0.4 * box.tall() && middle < 0.8 * box.tall(), "the middle at " + middle + " of a unit " + box.tall() + " tall");
                }
            }
        }
    }

    // ---- a hit's picture for the eye that sees it (0.1.18) ----------------------------------------------------------
    // In the game the overview's eye stood 1.2 behind the lane's middle and 13.1 to its side, and saw a Trork Warrior
    // 8.34 ahead from 37 degrees off: a claw hung toward the lane's side lay a block behind the Trork.

    @Test
    void aBoxReachesFurtherTowardAnEyeThatSeesItFromAhead() {
        Size wolf = new Size(1.50, 1.69, 0.49, 1.76);
        assertEquals(0.49, Stage.reach(wolf, 0, 1), 1e-12, "side on: half its width");
        assertEquals(0.49, Stage.reach(wolf, 0, -1), 1e-12);
        assertEquals(1.50, Stage.reach(wolf, 1, 0), 1e-12, "from straight ahead: its nose");
        assertEquals(1.69, Stage.reach(wolf, -1, 0), 1e-12, "from straight behind: its tail");
        assertEquals(1.50 * 0.6 + 0.49 * 0.8, Stage.reach(wolf, 0.6, 0.8), 1e-12);
        assertEquals(1.69 * 0.6 + 0.49 * 0.8, Stage.reach(wolf, -0.6, 0.8), 1e-12);
    }

    @Test
    void aHitFacesTheEyeAndStandsOnTheLineToIt() {
        Size wolf = new Size(1.50, 1.69, 0.49, 1.76);
        // an eye square on to the unit: the side-on fit, and the picture a lean to the left of the box's middle, which
        // for a wolf that faces the party (-f) lies a tenth of a block behind its feet (+f): its tail is the longer end
        Stage.HitPlace square = Stage.hit(wolf, true, false, new double[]{4, -0.9}, new double[]{4.095, 13.1}, FITS, FRONT, 0.22, H);
        Stage.Hit side = Stage.hit(wolf, false, FITS, FRONT, H);
        assertEquals(side.scale(), square.scale(), 1e-12);
        assertEquals(-0.095, Stage.middle(wolf), 1e-12);
        assertEquals(4 + 0.095 - 0.22, square.f(), 1e-12);
        assertEquals(-0.9 + side.out(), square.r(), 1e-12);
        // a box even about its feet: on the line from the feet, as before 0.1.27
        Size even = new Size(0.5, 0.5, 0.4, 1.8);
        Stage.HitPlace same = Stage.hit(even, true, false, new double[]{4, -0.9}, new double[]{-2, 13.1}, FITS, FRONT, 0, H);
        double evenFar = Math.hypot(-6, 14), outEven = Stage.reach(even, 6 / evenFar, 14 / evenFar) + 0.05 - FRONT;
        assertEquals(4 + -6 / evenFar * outEven, same.f(), 1e-12);
        assertEquals(-0.9 + 14 / evenFar * outEven, same.r(), 1e-12);
        assertEquals(0, square.toF(), 1e-12);
        assertEquals(1, square.toR(), 1e-12);

        // the Trork Warrior of that fight, at the game's scale 1: seen from (-9.54, 12.6) away. As a special enemy it
        // would have the picture at 2.31 / 1.76 of its size, which is what every unit had on the day of that fight
        Size trork = new Size(0.84, 0.21, 0.85, 2.31);
        // it stands hunched: its box's middle is 0.315 ahead of its feet, which for an enemy is toward the party
        // (0.1.27: a fire burst hung over its feet began at its back, seen from the far end of the lane). The line
        // to the eye starts at that middle: from (8.025, 0.5) the eye is (-9.225, 12.6) away
        double far = Math.hypot(-9.225, 12.6), df = -9.225 / far, dr = 12.6 / far;
        Stage.HitPlace p = Stage.hit(trork, true, true, new double[]{8.34, 0.5}, new double[]{-1.2, 13.1}, FITS, FRONT, 0.22, H);
        assertEquals(df, p.toF(), 1e-12);
        assertEquals(dr, p.toR(), 1e-12);
        assertEquals(-0.5907, p.toF(), 1e-4);
        double scale = 2.31 / 1.76;
        assertEquals(scale, p.scale(), 1e-12);
        assertEquals(0.315, Stage.middle(trork), 1e-12);
        double middle = 8.34 - 0.315;
        // and from that middle its box reaches half its length along its way and half its width across
        double reach = (0.84 + 0.21) / 2 * -df + 0.85 * dr;
        assertEquals(0.9959, reach, 1e-4);
        assertEquals(reach, Stage.reachFromMiddle(trork, -df, dr), 1e-12);
        double out = reach + 0.05 - FRONT * scale;
        assertEquals(middle + df * out - dr * 0.22 * scale, p.f(), 1e-12);
        assertEquals(0.5 + dr * out + df * 0.22 * scale, p.r(), 1e-12);
        // the same unit on the party's side faces the other way: its middle is on the other side of its feet
        Stage.HitPlace ally = Stage.hit(trork, false, true, new double[]{8.34, 0.5}, new double[]{-1.2, 13.1}, FITS, FRONT, 0, H);
        double farAlly = Math.hypot(-9.855, 12.6), dfAlly = -9.855 / farAlly, drAlly = 12.6 / farAlly;
        double outAlly = Math.max(0, (0.84 + 0.21) / 2 * -dfAlly + 0.85 * drAlly + 0.05 - FRONT * scale);
        assertEquals(8.34 + 0.315 + dfAlly * outAlly, ally.f(), 1e-12);
        // an ordinary Trork Warrior has it at its own size, on the same line and further out (the drawing hangs less far in front)
        Stage.HitPlace plain = Stage.hit(trork, true, false, new double[]{8.34, 0.5}, new double[]{-1.2, 13.1}, FITS, FRONT, 0.22, H);
        assertEquals(1.0, plain.scale(), 1e-12);
        double outPlain = reach + 0.05 - FRONT;
        assertEquals(middle + df * outPlain - dr * 0.22, plain.f(), 1e-12);
        assertEquals(0.5 + dr * outPlain + df * 0.22, plain.r(), 1e-12);
        // seen straight from ahead the two ways agree: the middle and half the length are the nose
        Stage.HitPlace ahead = Stage.hit(trork, true, false, new double[]{8.34, 0.5}, new double[]{-5, 0.5}, FITS, FRONT, 0, H);
        assertEquals(8.34 - (0.84 + 0.05 - FRONT), ahead.f(), 1e-12);
        // an eye straight over the box's middle: as from the camera's side
        Stage.HitPlace over = Stage.hit(wolf, true, false, new double[]{2, 0}, new double[]{2 - Stage.middle(wolf), 0}, FITS, FRONT, 0, H);
        assertEquals(0, over.toF(), 1e-12);
        assertEquals(1, over.toR(), 1e-12);
        // and no eye at all (a check with no camera of its own): square on to the unit, over its box's middle
        Stage.HitPlace none = Stage.hit(trork, true, false, new double[]{8.34, 0.5}, null, FITS, FRONT, 0.22, H);
        assertEquals(0, none.toF(), 1e-12);
        assertEquals(1, none.toR(), 1e-12);
        assertEquals(8.34 - 0.315 - 0.22, none.f(), 1e-12);
        assertEquals(0.5 + Stage.hit(trork, false, FITS, FRONT, H).out(), none.r(), 1e-12);
    }

    @Test
    void aHitsInkLiesOnTheLineToTheEyeInFrontOfTheBoxWhateverTheAngle() {
        for (Size u : POOL) {
            for (boolean enemy : new boolean[]{true, false}) {
                for (double lean : new double[]{0, 0.22, -0.15}) {
                    for (double ahead = -9; ahead <= 9; ahead += 1.5) {
                        double[] feet = {ahead, 0.4}, eye = {-1.2, 13.1};
                        boolean special = lean < 0;                     // a third of the cases as a special enemy
                        Stage.HitPlace p = Stage.hit(u, enemy, special, feet, eye, FITS, FRONT, lean, H);
                        assertEquals(1, Math.hypot(p.toF(), p.toR()), 1e-12);
                        // the middle of the unit's box, along the way it faces: where the line to the eye starts
                        double[] mid = {feet[0] + (enemy ? -1 : 1) * Stage.middle(u), feet[1]};
                        double far = Math.hypot(eye[0] - mid[0], eye[1] - mid[1]);
                        assertEquals((eye[0] - mid[0]) / far, p.toF(), 1e-12, "it faces the eye");
                        assertEquals((eye[1] - mid[1]) / far, p.toR(), 1e-12);
                        // the eye's right, and the picture's place from that middle along the line to the eye and across it
                        double rightF = p.toR(), rightR = -p.toF();
                        double along = (p.f() - mid[0]) * p.toF() + (p.r() - mid[1]) * p.toR();
                        double across = (p.f() - mid[0]) * rightF + (p.r() - mid[1]) * rightR;
                        assertEquals(0, across + lean * p.scale(), 1e-9, "the middle of the ink is on the line from the box's middle to the eye");
                        double reach = Stage.reachFromMiddle(u, enemy ? -p.toF() : p.toF(), p.toR());
                        assertTrue(along + FRONT * p.scale() >= reach + H.clear() - 1e-9, "the drawing would hang inside the unit's box");
                        assertTrue(along >= -1e-9, "it stands toward the eye, never behind the unit");
                        // and from the feet it reaches as far toward the eye as the box does that way: the two measures agree
                        double fromFeet = (p.f() - feet[0]) * p.toF() + (p.r() - feet[1]) * p.toR();
                        assertTrue(fromFeet + FRONT * p.scale() >= Stage.reach(u, enemy ? -p.toF() : p.toF(), p.toR()) + H.clear() - 1e-9, "outside the box as measured from the feet");
                    }
                }
            }
        }
    }
}
