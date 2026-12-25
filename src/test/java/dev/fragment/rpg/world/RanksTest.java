package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.stage.Stage;

import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The two ranks on the stage, a trial (Dec 11): the d20 rules' front and back rank stood as one line in two groups and
 * as two columns, behind /rpg stage. The file ships the trial's numbers; the echelon is untouched and stays what a
 * fight stands in; the solo formation stands where the mock's sketch stands it (design/render/dice3.py seats: the rule
 * written twice, in Python and here, must give the same numbers: the line, the columns with their two searches, and
 * the plain columns at the widest spread); and in every named fight both ways stand clear of each other and of the
 * interface.
 */
class RanksTest {
    private final Look look = before();

    /** The numbers with the ranks standing as they did until Dec 24 (stage.json close.on 0): what this class holds. How they stand since is CrowdTest's. */
    private static Look before() {
        Look l = Look.load();
        assertNull(l.set("close.on", 0));
        return l;
    }

    @Test
    void theFileShipsTheTrialsNumbers() {
        assertEquals(Stage.Ranks.COLUMNS, look.ranks(), "the fight and the stage stand the two ranks as columns (Angel, Dec 11; since 0.1.32)");
        assertEquals(new Stage.RankNumbers(1.2, 2.6, 1.0, 0.5, 8, 248, 790), look.rankNumbers());
        assertEquals(new Stage.Lens(44, 0.0, 0.0, 0.7, -1.2, 10.65, 6.92, 0.04, 0.04, 2.2), look.lens(Stage.Ranks.COLUMNS));
        assertEquals(look.lens(), look.lens(Stage.Ranks.LINE));
        assertEquals(look.lens(), look.lens(Stage.Ranks.ECHELON));
        // the columns' eye is as far from what it looks at as the echelon's, and looks 33 degrees down where that one looks 14
        Stage.Lens high = look.lens(Stage.Ranks.COLUMNS), low = look.lens();
        assertEquals(Math.hypot(low.fromR(), low.fromU()), Math.hypot(high.fromR(), high.fromU()), 0.01);
        assertEquals(33.0, Math.toDegrees(Math.atan2(high.fromU(), high.fromR())), 0.05);
        assertEquals(14.4, Math.toDegrees(Math.atan2(low.fromU(), low.fromR())), 0.05);
    }

    @Test
    void aWordSetsTheWayAndOnlyForTheCopyItIsSetOn() {
        Look l = before();
        assertNull(l.set("seats.ranks", 2));
        assertEquals(Stage.Ranks.COLUMNS, l.ranks());
        assertNull(l.set("seats.ranks", 1));
        assertEquals(Stage.Ranks.LINE, l.ranks());
        assertNull(l.set("seats.ranks", 0));
        assertEquals(Stage.Ranks.ECHELON, l.ranks());
        assertNull(l.set("twoRanks.spread", 3.0));
        assertEquals(3.0, l.rankNumbers().spread(), 1e-12);
        assertEquals(2.6, look.rankNumbers().spread(), 1e-12, "another copy of the file is untouched");
    }

    @Test
    void theRanksAreTheD20Rules() {
        dev.fragment.rpg.rules.RulesData d20 = dev.fragment.rpg.rules.RulesData.defaults();
        for (String n : new String[]{"Mage", "Healer"}) assertTrue(Ranked.back(d20, n, Ranked.HERO), n);
        for (String n : new String[]{"Tank", "Warrior"}) assertFalse(Ranked.back(d20, n, Ranked.HERO), n);
        assertTrue(Ranked.back(d20, "Owl", Ranked.ALLY));
        for (String n : new String[]{"Bear", "Wolf"}) assertFalse(Ranked.back(d20, n, Ranked.ALLY), n);
        for (String n : new String[]{"Skeleton Archer", "Trork Doctor Witch"}) assertTrue(Ranked.back(d20, n, Ranked.ENEMY), n);
        for (String n : new String[]{"Zombie", "Ghoul", "Wolf", "Trork Warrior", "Aberrant Brute", "Trork Chieftain"}) assertFalse(Ranked.back(d20, n, Ranked.ENEMY), n);
        assertFalse(Ranked.back(d20, "A creature the rules do not have", Ranked.ENEMY), "it stands in front");
    }

    @Test
    void theEchelonIsWhatItWas() {
        for (String[][] f : StageTable.FIGHTS) {
            StageTable.Stood a = StageTable.stand(look, f[1], f[2], Stage.Ranks.ECHELON);
            List<Stage.Size> mine = a.seats().subList(0, a.party()).stream().map(Stage.Seat::size).toList();
            List<Stage.Size> theirs = a.seats().subList(a.party(), a.seats().size()).stream().map(Stage.Seat::size).toList();
            assertEquals(Stage.formation(mine, theirs, look.numbers(), look.lens()), a.seats(), f[0][0]);
            // and asked for through the ranked door, it is the same formation
            assertEquals(a.seats(), Stage.formation(mine, a.back().subList(0, a.party()), theirs, a.back().subList(a.party(), a.back().size()),
                    look.numbers(), look.rankNumbers(), look.lens(), Stage.Ranks.ECHELON), f[0][0]);
        }
    }

    /** name, back rank, f, r, px tall: a row of `python3 dice3.py <folder> seats`. */
    private record Row(String name, boolean back, double f, double r, double px) { }

    private StageTable.Stood sameAsTheSketch(Look look, Stage.Ranks ranks, double[] eye, double back, double[] at, Row... rows) {
        StageTable.Stood st = StageTable.stand(look, StageTable.FIGHTS[1][1], StageTable.FIGHTS[1][2], ranks);
        assertEquals("solo", StageTable.FIGHTS[1][0][0]);
        assertEquals(rows.length, st.seats().size());
        List<Stage.Seen> seen = Stage.covered(st.seats(), st.shot(), look.fov(), 1920, 1080, 4);
        for (int i = 0; i < rows.length; i++) {
            Row w = rows[i];
            // the sketch lists the enemies in the order its picture names them; find each by name and side
            int k = -1;
            for (int j = 0; j < st.names().size(); j++) {
                if (st.names().get(j).equals(w.name()) && (j >= st.party()) == (i >= 4)) k = j;
            }
            assertTrue(k >= 0, w.name());
            Stage.Seat s = st.seats().get(k);
            assertEquals(w.back(), st.back().get(k), w.name() + "'s rank");
            assertEquals(w.f(), s.f(), 0.0015, ranks + ": " + w.name() + " along the lane");
            assertEquals(w.r(), s.r(), 0.0015, ranks + ": " + w.name() + " across the lane");
            assertEquals(w.px(), seen.get(k).tallPx(), 0.15, ranks + ": " + w.name() + "'s height in the picture");
        }
        for (int i = 0; i < 3; i++) assertEquals(eye[i], st.shot().eye()[i], 0.0015, ranks + ": the eye");
        assertEquals(back, st.shot().back(), 0.005, ranks + ": how far back");
        assertEquals(at[0], st.shot().at()[0], 0.0015, ranks + ": where it looks, along");
        assertEquals(at[1], st.shot().at()[1], 0.0015, ranks + ": where it looks, across");
        return st;
    }

    @Test
    void theSoloFightStandsWhereTheSketchStandsIt() {
        // (the Ghoul's box is its stand's since 0.1.34, tools/stand_rpg.py: a little wider, longer and lower than its rest pose)
        sameAsTheSketch(look, Stage.Ranks.LINE, new double[]{-1.872, 19.488, 5.264}, 1.56, new double[]{-0.425, 0.300},
                new Row("Bear", false, -4.634, -0.900, 149.2), new Row("Wolf", false, -7.575, -0.200, 98.7),
                new Row("Mage", true, -10.441, 0.500, 130.9), new Row("Owl", true, -11.341, 1.200, 65.3),
                new Row("Wolf", false, 4.275, -0.900, 92.0), new Row("Ghoul", false, 7.260, -0.200, 138.6),
                new Row("Trork Warrior", false, 9.544, 0.500, 165.3), new Row("Skeleton Archer", true, 11.385, 1.200, 123.8));
        // the columns as the stage stands them: the party's rows 2.6 apart (true columns), the enemies' 1.0 (a slanted one)
        StageTable.Stood c = sameAsTheSketch(look, Stage.Ranks.COLUMNS, new double[]{-1.392, 12.919, 8.727}, 1.16, new double[]{0.551, 0.565},
                new Row("Bear", false, -4.634, -1.7165, 174.0), new Row("Wolf", false, -4.275, 2.203, 123.0),
                new Row("Mage", true, -6.645, -1.7165, 140.2), new Row("Owl", true, -6.565, 2.203, 74.6),
                new Row("Trork Warrior", false, 3.924, -2.107, 179.9), new Row("Ghoul", false, 5.100, 0.518, 166.5),
                new Row("Wolf", false, 6.575, 2.625, 118.0), new Row("Skeleton Archer", true, 8.921, -2.107, 126.3));
        assertEquals(2.6, c.partySpread(), 1e-9);
        assertEquals(1.0, c.enemySpread(), 1e-9);
        // and the plain rule, every row at the widest spread (the sketch's "wide"): no spread nearer is tried
        Look wide = before();
        assertNull(wide.set("twoRanks.tight", 2.6));
        StageTable.Stood w = sameAsTheSketch(wide, Stage.Ranks.COLUMNS, new double[]{-1.632, 14.903, 10.111}, 1.36, new double[]{-0.033, 0.419},
                new Row("Bear", false, -4.634, -1.7165, 148.4), new Row("Wolf", false, -4.275, 2.203, 103.5),
                new Row("Mage", true, -6.645, -1.7165, 119.4), new Row("Owl", true, -6.565, 2.203, 62.8),
                new Row("Trork Warrior", false, 3.924, -3.707, 149.5), new Row("Ghoul", false, 4.700, 0.518, 143.7),
                new Row("Wolf", false, 4.275, 4.225, 106.6), new Row("Skeleton Archer", true, 6.622, 0.518, 120.7));
        // which is what the formation's own door stands, with the columns' fit
        List<Stage.Size> mine = w.seats().subList(0, w.party()).stream().map(Stage.Seat::size).toList();
        List<Stage.Size> theirs = w.seats().subList(w.party(), w.seats().size()).stream().map(Stage.Seat::size).toList();
        assertEquals(w.seats(), Stage.formation(mine, w.back().subList(0, w.party()), theirs, w.back().subList(w.party(), w.back().size()),
                look.numbers(), look.rankNumbers(), look.lens(Stage.Ranks.COLUMNS), Stage.Ranks.COLUMNS));
    }

    /** The fights the stage names and two with two enemies in the back rank. */
    static final String[][][] FIGHTS = {
            {{"Mage", "Bear"}, {"Wolf", "Skeleton Archer", "Trork Warrior"}},
            {{"Mage", "Bear", "Wolf", "Owl"}, {"Wolf", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
            {{"Tank", "Warrior", "Mage", "Healer"}, {"Zombie", "Ghoul", "Trork Warrior", "Skeleton Archer"}},
            {{"Mage", "Bear", "Wolf", "Owl"}, {"Trork Chieftain", "Trork Warrior", "Ghoul"}},
            {{"Mage", "Bear", "Wolf", "Owl"}, {"Aberrant Brute", "Zombie", "Skeleton Archer"}},
            {{"Mage", "Bear", "Wolf", "Wolf"}, {"Wolf", "Wolf", "Wolf", "Wolf"}},
            {{"Mage"}, {"Wolf"}},
            {{"Tank", "Warrior", "Mage", "Healer"}, {"Trork Warrior", "Ghoul", "Skeleton Archer", "Trork Doctor Witch"}},
            {{"Tank", "Warrior", "Mage", "Healer"}, {"Trork Chieftain", "Trork Warrior", "Skeleton Archer", "Trork Doctor Witch"}},
            {{"Mage", "Healer"}, {"Skeleton Archer", "Trork Doctor Witch", "Zombie"}},
            {{"Tank", "Warrior", "Mage", "Healer"}, {"Wolf", "Wolf", "Ghoul", "Skeleton Archer", "Trork Doctor Witch"}},
    };

    @Test
    void inEveryFightTheLineStandsClear() {
        for (int i = 0; i < FIGHTS.length; i++) {
            StageTable.Stood st = StageTable.stand(look, FIGHTS[i][0], FIGHTS[i][1], Stage.Ranks.LINE);
            assertTrue(st.shot().back() < look.lens().maxBack() - 0.03, "fight " + i + " does not fit the picture from as far as the eye may go");
            List<Stage.Seen> seen = Stage.covered(st.seats(), st.shot(), look.fov(), 1920, 1080, 4);
            for (int k = 0; k < seen.size(); k++) {
                Stage.Seen s = seen.get(k);
                assertEquals(1.0, s.shown(), 1e-9, "fight " + i + ": " + st.names().get(k) + " is covered or cut");
                assertTrue(s.y0() > 300 - 54 * (5 - FIGHTS[i][1].length) || s.x1() < 1520, "fight " + i + ": " + st.names().get(k) + " stands under the enemies' plates: " + s);
                assertTrue(s.y0() > 176 && s.y1() < 780, "fight " + i + ": " + st.names().get(k) + " stands under the rail, the party's plates or the skill bar: " + s);
            }
            // a side's back rank stands behind its front rank with the gap kept free, and on the same slant
            for (int side = 0; side < 2; side++) {
                double far = 0, near = Double.MAX_VALUE;
                boolean fronts = false, backs = false;
                for (int k = 0; k < st.seats().size(); k++) {
                    if ((k >= st.party()) != (side == 1)) continue;
                    Stage.Seat s = st.seats().get(k);
                    if (st.back().get(k)) {
                        near = Math.min(near, s.inner());
                        backs = true;
                    } else {
                        far = Math.max(far, s.outer());
                        fronts = true;
                    }
                }
                if (fronts && backs) assertTrue(near >= far + look.rankNumbers().lineGap() - 1e-9, "fight " + i + ", side " + side + ": the back rank starts " + (near - far) + " behind the front one");
            }
        }
    }

    @Test
    void inEveryFightTheColumnsStandClear() {
        Stage.RankNumbers rn = look.rankNumbers();
        double smallest = Double.MAX_VALUE, widest = 0, furthest = 0;
        for (int i = 0; i < FIGHTS.length; i++) {
            StageTable.Stood st = StageTable.stand(look, FIGHTS[i][0], FIGHTS[i][1], Stage.Ranks.COLUMNS);
            assertTrue(st.shot().back() < look.lens().maxBack() - 0.03, "fight " + i + " does not fit the picture from as far as the eye may go");
            furthest = Math.max(furthest, st.shot().back());
            List<Stage.Seen> seen = Stage.covered(st.seats(), st.shot(), look.fov(), 1920, 1080, 4);
            int party = FIGHTS[i][0].length, enemies = FIGHTS[i][1].length;
            double lo = Double.MAX_VALUE, hi = -Double.MAX_VALUE;
            for (int k = 0; k < seen.size(); k++) {
                Stage.Seen s = seen.get(k);
                String who = "fight " + i + ": " + st.names().get(k);
                assertEquals(1.0, s.shown(), 1e-9, who + " is covered or cut");
                // the rows the file names, and the interface's own corners: the rail and the move's ribbon above, the
                // enemies' plates down the right edge, the party's plates in the lower left, the card in the lower right
                assertTrue(s.y0() >= rn.top() - 0.5 && s.y1() <= rn.bottom() + 0.5, who + " stands outside the rows: " + s);
                assertTrue(s.y0() > 300 - 54 * (5 - enemies) || s.x1() < 1520, who + " stands under the enemies' plates: " + s);
                assertTrue(s.x0() > 440 || s.y1() < 1072 - 70 * party, who + " stands under the party's plates: " + s);
                assertTrue(s.x1() < 1444 || s.y1() < 804, who + " stands under the card: " + s);
                assertTrue(s.x0() > 1920 * look.lens().left() - 1 && s.x1() < 1920 * (1 - look.lens().right()) + 1, who + " stands at the picture's edge: " + s);
                smallest = Math.min(smallest, s.tallPx() / st.seats().get(k).size().tall());
                lo = Math.min(lo, st.seats().get(k).f0());
                hi = Math.max(hi, st.seats().get(k).f1());
            }
            widest = Math.max(widest, hi - lo);
            // a side's back rank stands behind its front rank; when it is no larger, each of its units in a row of the front rank
            for (int side = 0; side < 2; side++) {
                double far = 0, near = Double.MAX_VALUE;
                int fronts = 0, backs = 0;
                for (int k = 0; k < st.seats().size(); k++) {
                    if ((k >= st.party()) != (side == 1)) continue;
                    Stage.Seat s = st.seats().get(k);
                    if (st.back().get(k)) {
                        near = Math.min(near, s.inner());
                        backs++;
                    } else {
                        far = Math.max(far, s.outer());
                        fronts++;
                    }
                }
                if (fronts > 0 && backs > 0) assertTrue(near >= far + rn.columnGap() - 1e-9, "fight " + i + ", side " + side + ": the back rank starts " + (near - far) + " behind the front one");
                if (fronts > 0 && backs > 0 && backs <= fronts) {
                    for (int k = 0; k < st.seats().size(); k++) {
                        if ((k >= st.party()) != (side == 1) || !st.back().get(k)) continue;
                        boolean row = false;
                        for (int j = 0; j < st.seats().size(); j++) {
                            if ((j >= st.party()) == (side == 1) && !st.back().get(j) && Math.abs(st.seats().get(j).r() - st.seats().get(k).r()) < 1e-9) row = true;
                        }
                        assertTrue(row, "fight " + i + ": " + st.names().get(k) + " stands between two rows");
                    }
                }
            }
        }
        System.out.printf("columns in the named fights: at most %.1f blocks end to end, seen from at most %.2f times the nearest, a block of height at least %.0f px%n", widest, furthest, smallest);
        assertTrue(widest < 20, "the columns' whole point is a short fight: " + widest + " blocks end to end");
        assertTrue(smallest > 50, "a unit a block tall is " + smallest + " px in the picture");
    }

    /**
     * The search over the spreads never loses to the plain columns: the pair it keeps is seen from as near or nearer,
     * and in the fights with a line of people in them, from a good deal nearer (their rows may stand close, since a
     * person is narrow, where three true rows of them fill the picture's height).
     */
    @Test
    void theSpreadsAreChosenForTheNearestEye() {
        Look wide = before();
        assertNull(wide.set("twoRanks.tight", wide.rankNumbers().spread()));
        double[] gain = new double[FIGHTS.length];
        for (int i = 0; i < FIGHTS.length; i++) {
            StageTable.Stood best = StageTable.stand(look, FIGHTS[i][0], FIGHTS[i][1], Stage.Ranks.COLUMNS);
            StageTable.Stood plain = StageTable.stand(wide, FIGHTS[i][0], FIGHTS[i][1], Stage.Ranks.COLUMNS);
            assertEquals(wide.rankNumbers().spread(), plain.partySpread(), 1e-9);
            assertTrue(best.shot().back() <= plain.shot().back() + 1e-9, "fight " + i + ": " + best.shot().back() + " against the plain " + plain.shot().back());
            for (double sp : new double[]{best.partySpread(), best.enemySpread()}) {
                assertTrue(sp >= look.rankNumbers().tight() - 1e-9 && sp <= look.rankNumbers().spread() + 1e-9, "fight " + i + ": a spread of " + sp);
            }
            gain[i] = plain.shot().back() / best.shot().back();
        }
        assertTrue(gain[1] > 1.1, "the solo fight is seen from " + gain[1] + " times nearer");
        assertTrue(gain[2] > 1.2, "four people against four: " + gain[2]);
        assertEquals(1.0, gain[6], 1e-9, "a duel has no rows to move");
    }

    /**
     * A back rank smaller than the front one stands in the front rank's rows: the first sketch centred each rank by
     * itself, which stood the test fight's archer between the Trork's row and the wolf's, behind the wolf, and the
     * eye then saw it two blocks further out than its column. Now it stands in the Trork's row, on the back rank's line.
     */
    @Test
    void theTestFightsArcherStandsInTheTrorksRowOnTheBackRanksLine() {
        StageTable.Stood st = StageTable.stand(look, FIGHTS[0][0], FIGHTS[0][1], Stage.Ranks.COLUMNS);
        Stage.Seat archer = st.seats().get(st.names().indexOf("Skeleton Archer")), trork = st.seats().get(st.names().indexOf("Trork Warrior"));
        Stage.Seat wolf = st.seats().get(st.names().indexOf("Wolf"));
        assertTrue(wolf.enemy() && trork.r() < wolf.r(), "the taller unit farther from the eye");
        assertEquals(trork.r(), archer.r(), 1e-9, "in the Trork's row");
        double line = Math.max(trork.outer(), wolf.outer()) + look.rankNumbers().columnGap();
        assertEquals(line, archer.inner(), 0.021, "where the back rank begins: columnGap behind the front rank's far edge, which is the wolf's tail");
    }

    /**
     * The enemies' side stood again (0.1.34, what a splitting elite leaves joins it): with the same enemies it stands
     * where the first laying stood them, from the same eye; with an elite gone and its two come in, the party stands
     * where it stood and nobody of the five is covered, cut or under the interface.
     */
    @Test
    void theEnemiesStandAgainWithWhatASplitLeft() {
        Stage.RankNumbers rn = look.rankNumbers();
        Stage.Lens lens = look.lens(Stage.Ranks.COLUMNS);
        for (int i = 0; i < FIGHTS.length; i++) {
            StageTable.Stood st = StageTable.stand(look, FIGHTS[i][0], FIGHTS[i][1], Stage.Ranks.COLUMNS);
            List<Stage.Seat> party = st.seats().subList(0, st.party());
            List<Stage.Size> theirs = st.seats().subList(st.party(), st.seats().size()).stream().map(Stage.Seat::size).toList();
            Stage.Columns again = Stage.enemiesAgain(party, st.partySpread(), theirs, st.back().subList(st.party(), st.back().size()),
                    look.numbers(), rn, lens, Lineup.ASPECT);
            assertEquals(st.seats(), again.seats(), "fight " + i + ": the same enemies stand where they stood");
            org.junit.jupiter.api.Assertions.assertArrayEquals(st.shot().eye(), again.shot().eye(), 1e-12, "fight " + i + ": the same eye");
            org.junit.jupiter.api.Assertions.assertArrayEquals(st.shot().at(), again.shot().at(), 1e-12, "fight " + i);
            assertEquals(st.shot().back(), again.shot().back(), 1e-12, "fight " + i);
            assertEquals(st.enemySpread(), again.enemySpread(), 1e-12, "fight " + i);
        }
        // the coop fight's Zombie splits: it goes, and two of its size come in where it stood
        StageTable.Stood st = StageTable.stand(look, FIGHTS[2][0], FIGHTS[2][1], Stage.Ranks.COLUMNS);
        assertEquals("Zombie", st.names().get(st.party()));
        java.util.List<Stage.Size> sizes = new java.util.ArrayList<>();
        java.util.List<Boolean> back = new java.util.ArrayList<>();
        java.util.List<String> names = new java.util.ArrayList<>();
        for (int k = st.party(); k < st.seats().size(); k++) {
            int copies = k == st.party() ? 2 : 1;
            for (int c = 0; c < copies; c++) {
                sizes.add(st.seats().get(k).size());
                back.add(st.back().get(k));
                names.add(st.names().get(k));
            }
        }
        List<Stage.Seat> party = st.seats().subList(0, st.party());
        Stage.Columns again = Stage.enemiesAgain(party, st.partySpread(), sizes, back, look.numbers(), rn, lens, Lineup.ASPECT);
        assertEquals(party, again.seats().subList(0, st.party()), "the party stands where it stood");
        assertEquals(st.party() + 5, again.seats().size());
        assertTrue(again.shot().back() < look.lens().maxBack() - 0.03, "the five fit the picture");
        List<Stage.Seen> seen = Stage.covered(again.seats(), again.shot(), look.fov(), 1920, 1080, 4);
        for (int k = st.party(); k < seen.size(); k++) {
            Stage.Seen s = seen.get(k);
            String who = names.get(k - st.party());
            assertEquals(1.0, s.shown(), 1e-9, who + " is covered or cut");
            assertTrue(s.y0() >= rn.top() - 0.5 && s.y1() <= rn.bottom() + 0.5, who + " stands outside the rows: " + s);
            assertTrue(s.y0() > 300 || s.x1() < 1520, who + " stands under the enemies' plates: " + s);
            assertTrue(s.x1() < 1444 || s.y1() < 804, who + " stands under the card: " + s);
        }
    }

    /**
     * Between the fights of a run (step 4) the party stands on the arena alone: the columns stand it with no enemies,
     * every member whole in the picture, and the overview fits it.
     */
    @Test
    void thePartyStandsAloneBetweenFights() {
        for (List<String> names : List.of(List.of("Tank", "Warrior", "Mage", "Healer"), List.of("Mage", "Bear", "Wolf", "Owl"))) {
            java.util.List<Stage.Size> sizes = new java.util.ArrayList<>();
            java.util.List<Boolean> back = new java.util.ArrayList<>();
            for (String n : names) {
                Look.UnitLook l = n.equals("Mage") ? look.player : look.unit(n);
                if (l == null) l = look.standInLook();
                sizes.add(l.box());
                back.add(n.equals("Mage") || n.equals("Healer") || n.equals("Owl"));
            }
            Stage.Columns c = Stage.columns(sizes, back, List.of(), List.of(), look.numbers(), look.rankNumbers(), look.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT);
            assertEquals(names.size(), c.seats().size(), names + ": a seat for each member and nothing else");
            assertTrue(c.shot().back() < look.lens(Stage.Ranks.COLUMNS).maxBack() + 1e-9, names + ": the shot fits within the eye's reach");
            for (Stage.Seat s : c.seats()) assertTrue(Double.isFinite(s.f()) && Double.isFinite(s.r()), names + ": " + s);
        }
    }

    /**
     * A click is read against each unit's box on the screen when the game names no entity (0.1.39): in the fitted
     * overview every unit of a fight stands whole in the picture by Stage.onScreen, and a unit behind the eye is not
     * on it.
     */
    @Test
    void everyUnitStandsOnTheScreenWhereAClickFindsIt() {
        java.util.List<Stage.Size> mine = new java.util.ArrayList<>(), theirs = new java.util.ArrayList<>();
        java.util.List<Boolean> mineBack = new java.util.ArrayList<>(), theirsBack = new java.util.ArrayList<>();
        for (String n : List.of("Tank", "Warrior", "Mage", "Healer")) {
            Look.UnitLook l = n.equals("Mage") ? look.player : look.standInLook();
            mine.add(l.box());
            mineBack.add(n.equals("Mage") || n.equals("Healer"));
        }
        for (String n : List.of("Trork Warrior", "Wolf", "Wolf")) {
            theirs.add(look.unit(n).box());
            theirsBack.add(false);
        }
        Stage.Lens lens = look.lens(Stage.Ranks.COLUMNS);
        Stage.Columns c = Stage.columns(mine, mineBack, theirs, theirsBack, look.numbers(), look.rankNumbers(), lens, Lineup.ASPECT);
        for (Stage.Seat s : c.seats()) {
            double[] r = Stage.onScreen(s, c.shot().eye(), c.shot().at(), lens.fov(), 1920, 1080);
            assertTrue(r != null && r[0] >= 0 && r[2] <= 1920 && r[1] >= 0 && r[3] <= 1080 && r[0] < r[2] && r[1] < r[3], s + " on the screen at " + java.util.Arrays.toString(r));
        }
        // a unit straight behind the eye, as far again as what it looks at: nothing of it is on the screen
        double[] e = c.shot().eye(), a = c.shot().at();
        Stage.Seat back = new Stage.Seat(2 * e[0] - a[0], 2 * e[1] - a[1], mine.get(0), false);
        assertNull(Stage.onScreen(back, e, a, lens.fov(), 1920, 1080), "a unit behind the eye");
    }
}
