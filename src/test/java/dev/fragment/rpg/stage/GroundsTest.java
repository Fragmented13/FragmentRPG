package dev.fragment.rpg.stage;

import org.junit.jupiter.api.Test;

import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The ground a fight shows (Dec 21): every look of ground.json on a flat arena turned any way, laid, standing, losing its
 * rows, going back; what lies under a body; and that nothing of it is left when it has gone.
 */
class GroundsTest {
    /** Read in Assets.zip 0.8.3 (Server/Item/Items, BlockType with its parents) on Dec 21: full solid blocks, and what may stand on one. */
    static final Set<String> CUBES = Set.of("Rock_Crystal_Yellow_Block", "Rock_Gold_Brick_Smooth", "Rock_Ice", "Rock_Ice_Permafrost", "Rock_Magma_Cooled",
            "Rock_Stone", "Rock_Stone_Cobble", "Rock_Stone_Mossy", "Rock_Volcanic", "Rock_Volcanic_Cracked_Incandescent", "Rock_Volcanic_Cracked_Lava", "Soil_Ash",
            "Soil_Dirt", "Soil_Dirt_Burnt", "Soil_Grass_Burnt", "Soil_Grass_Cold", "Soil_Grass_Sunny", "Soil_Grass_Wet", "Soil_Gravel");
    static final Set<String> HALVES = Set.of("Rock_Stone_Cobble_Half", "Soil_Dirt_Half");
    static final Set<String> STANDING = Set.of("Plant_Flower_Common_White", "Plant_Flower_Common_Yellow", "Plant_Grass_Snowy_Short", "Plant_Petals_Yellow",
            "Rubble_Ice", "Rubble_Magma_Cooled", "Rubble_Stone");

    static final int TOP = 80;

    /** A lawn: flat but for a chest's column at 3, 3 and a flower on every seventh column. */
    static final Grounds.Floor LAWN = new Grounds.Floor() {
        @Override
        public int top(int x, int z) {
            return x == 3 && z == 3 ? NONE : TOP;
        }

        @Override
        public boolean plant(int x, int z) {
            return Math.floorMod(x + 3 * z, 7) == 0;
        }
    };

    private static Grounds.Lane lane(double degrees) {
        double a = Math.toRadians(degrees);
        return new Grounds.Lane(0.5, 0.5, Math.cos(a), Math.sin(a), -Math.sin(a), Math.cos(a));
    }

    private static Grounds.Place place(Grounds.Look l) {
        return l.shape().equals("line") ? Grounds.Place.line(-2, -3, 1, 4) : Grounds.Place.spot(1, 1);
    }

    private static final Stage.Size WOLF = new Stage.Size(1.50, 1.69, 0.49, 1.76);

    @Test
    void everyLookNamesBlocksThatAreThere() {
        Grounds g = Grounds.load();
        assertTrue(g.looks().size() >= 20, "the grounds of the forms");
        for (Grounds.Look l : g.looks().values()) {
            for (Grounds.Band b : l.bands()) {
                for (String n : b.floor()) assertTrue(n.equals("same") || CUBES.contains(n) || HALVES.contains(n) && b.high() == 1, l.word() + ": " + n + " is no full block");
                assertTrue(b.under() == null || CUBES.contains(b.under()), l.word() + ": " + b.under());
                for (String n : b.walls()) assertTrue(CUBES.contains(n) && b.high() < -1, l.word() + ": " + n + " is no wall of a hole");
                assertTrue(b.high() >= -3 && b.high() <= 1, l.word() + " is " + b.high() + " high");
                assertTrue(!b.rows() || l.rows() > 0, l.word() + " has rows and does not say how many");
            }
            for (String n : l.over()) assertTrue(STANDING.contains(n), l.word() + ": " + n);
        }
        for (String word : List.of("burn", "chill", "stagger", "buffet")) assertTrue(g.looks().containsKey(g.left(word)), "what " + word + " leaves");
        assertTrue(g.left("rally") == null);
    }

    @Test
    void aLookGrowsFromItsMiddleStandsAndGoesBackTheWayItCame() {
        for (double turn : new double[]{0, 37, 90, 201}) {
            for (Grounds.Look l : Grounds.load().looks().values()) {
                Grounds g = Grounds.load();
                String at = l.word() + " turned " + turn;
                assertTrue(g.lay("a", l.word(), place(l), 0, 1000, lane(turn), LAWN, List.of()), at);
                assertTrue(g.moving(1000), at);
                if (l.hold() > 0) {                                     // a wave: it passes and is over by itself
                    boolean seen = false;
                    for (long t = 1000; t < 3000; t += 30) seen |= !g.at(t).isEmpty();
                    assertTrue(seen && g.at(3000).isEmpty() && g.standing(3000).isEmpty(), at + " passes");
                    continue;
                }
                int before = 0;
                for (long t = 1000; t <= 2600; t += 40) {
                    int now = g.at(t).size();
                    assertTrue(now >= before, at + " only grows");
                    before = now;
                }
                assertFalse(g.moving(2600), at + " has grown in " + 1.6 + " s");
                Map<Grounds.Cell, String> full = g.at(2600);
                assertTrue(full.size() >= 6 && full.size() < 420, at + " is " + full.size() + " cells");
                assertEquals(full, g.at(900000), at + " stands");
                for (Map.Entry<Grounds.Cell, String> e : full.entrySet()) {
                    assertFalse(e.getKey().x() == 3 && e.getKey().z() == 3, at + " touches the chest's column");
                    assertTrue(e.getKey().y() >= TOP - 3 && e.getKey().y() <= TOP + 3, at + " reaches " + e.getKey());
                }
                assertEquals(1, g.standing(5000).size());
                g.lift("a", 5000);
                assertTrue(g.standing(5000).get(0).leaving() && g.moving(5000), at);
                for (long t = 5000; t <= 6400; t += 40) {
                    Map<Grounds.Cell, String> now = g.at(t);
                    assertTrue(now.size() <= before && full.entrySet().containsAll(now.entrySet()), at + " only goes");
                    before = now.size();
                }
                assertTrue(g.at(6400).isEmpty() && g.standing(6400).isEmpty() && !g.moving(6400), at + " leaves nothing behind");
            }
        }
    }

    @Test
    void theGroundUnderABodyStaysAtItsHeight() {
        Stage.Seat wolf = new Stage.Seat(1, 1, WOLF, true);
        List<Grounds.Foot> feet = List.of(Grounds.Foot.of(wolf));
        for (double turn : new double[]{0, 37, 90}) {
            for (Grounds.Look l : Grounds.load().looks().values()) {
                Grounds g = Grounds.load();
                Grounds.Lane lane = lane(turn);
                g.lay("a", l.word(), place(l), 0, 0, lane, LAWN, feet);
                for (long t = 0; t < 2600; t += l.hold() > 0 ? 30 : 2599) {
                    for (Map.Entry<Grounds.Cell, String> e : g.at(t).entrySet()) {
                        Grounds.Cell c = e.getKey();
                        if (!feet.get(0).holds(lane.f(c.x() + 0.5, c.z() + 0.5), lane.r(c.x() + 0.5, c.z() + 0.5), 0.45)) continue;
                        if (l.body() && c.y() <= TOP) continue;             // a pit and a sinking floor take what stands on them down
                        if (c.y() < TOP && !e.getValue().isEmpty()) continue; // the side of a hole next to it, below the block it stands on
                        if (c.y() == TOP) assertTrue(e.getValue().startsWith("=") || CUBES.contains(e.getValue()), l.word() + " shows " + e.getValue() + " under a wolf");
                        else assertTrue(c.y() == TOP + 1 && e.getValue().isEmpty(), l.word() + " puts " + e.getValue() + " at " + c + ", where a wolf stands");
                    }
                }
            }
        }
    }

    @Test
    void aHoleIsDarkOnEverySideBelowItsTop() {
        int holes = 0;
        for (Grounds.Look l : Grounds.load().looks().values()) {
            if (l.bands().stream().allMatch(b -> b.walls().isEmpty())) continue;
            holes++;
            Grounds g = Grounds.load();
            g.lay("a", l.word(), place(l), 0, 0, lane(37), LAWN, List.of());
            Map<Grounds.Cell, String> full = g.at(2600);
            int sides = 0;
            for (Map.Entry<Grounds.Cell, String> e : full.entrySet()) {
                Grounds.Cell c = e.getKey();
                if (!e.getValue().isEmpty() || c.y() >= TOP) continue;
                for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                    if (c.x() + d[0] == 3 && c.z() + d[1] == 3) continue;       // (the chest's column is left alone)
                    String beside = full.get(new Grounds.Cell(c.x() + d[0], c.y(), c.z() + d[1]));
                    assertTrue(beside != null, l.word() + " leaves the world's own block beside its hole at " + c);
                    if (!beside.isEmpty()) sides++;
                }
            }
            assertTrue(sides >= 8, l.word() + " has " + sides + " sides");
        }
        assertEquals(2, holes);
    }

    @Test
    void aWallLosesItsTopRowAndGoesWithItsLast() {
        Grounds g = Grounds.load();
        g.lay("wall", "wall", Grounds.Place.line(0, -3, 0, 3), 3, 0, lane(0), LAWN, List.of());
        long[] rows = new long[4];
        for (int left = 3; left >= 1; left--) {
            g.rows("wall", left, 2000);
            int most = g.at(2000).entrySet().stream().filter(e -> !e.getValue().isEmpty()).mapToInt(e -> e.getKey().y()).max().orElse(0);
            assertEquals(TOP + left, most, "rows left: " + left);
            assertEquals(left, g.standing(2000).get(0).rows());
            rows[left] = g.at(2000).size();
        }
        assertTrue(rows[3] > rows[2] && rows[2] > rows[1]);
        g.rows("wall", 0, 3000);
        assertTrue(g.standing(3000).get(0).leaving());
        assertTrue(g.at(5000).isEmpty());
    }

    @Test
    void aLookLaidOverAnotherGivesItBack() {
        Grounds g = Grounds.load();
        g.lay("fire", "fire", Grounds.Place.spot(0, 0), 0, 0, lane(0), LAWN, List.of());
        Map<Grounds.Cell, String> fire = g.at(3000);
        g.lay("ice", "ice", Grounds.Place.spot(0, 0), 0, 3000, lane(0), LAWN, List.of());
        Map<Grounds.Cell, String> both = g.at(6000);
        assertTrue(both.containsValue("Rock_Ice") && both.size() >= fire.size());
        g.lift("ice", 6000);
        assertEquals(fire, g.at(9000), "the fire under the ice is as it was");
        // the same key is one look: laid again, it takes the place of the first
        g.lay("fire", "frost", Grounds.Place.spot(0, 0), 0, 9000, lane(0), LAWN, List.of());
        assertEquals(1, g.standing(9500).size());
        g.liftAll(9500);
        assertTrue(g.at(12000).isEmpty());
        g.lay("fire", "fire", Grounds.Place.spot(0, 0), 0, 12000, lane(0), LAWN, List.of());
        g.clear();
        assertTrue(g.at(13000).isEmpty(), "a stopped fight");
        assertFalse(g.lay("x", "no such look", Grounds.Place.spot(0, 0), 0, 0, lane(0), LAWN, List.of()));
    }

    @Test
    void aRanksGroundReachesUnderAllOfIt() {
        List<Stage.Seat> rank = List.of(new Stage.Seat(4.3, -1, WOLF, true), new Stage.Seat(4.3, 1.4, WOLF, true));
        Grounds.Place p = Grounds.Place.under(rank);
        assertEquals(4.3 + 0.095, p.f(), 1e-9);
        assertEquals(0.2, p.r(), 1e-9);
        assertTrue(p.along() > 1.6 + 0.7 && p.across() > 1.69 + 0.7);
        Grounds g = Grounds.load();
        g.lay("frost", "frost", p, 0, 0, lane(0), LAWN, rank.stream().map(Grounds.Foot::of).toList());
        Map<Grounds.Cell, String> at = g.at(4000);
        Set<String> under = new HashSet<>();
        for (Stage.Seat s : rank) under.add(at.get(new Grounds.Cell((int) Math.floor(0.5 + s.f()), TOP, (int) Math.floor(0.5 + s.r()))));
        for (String b : under) assertTrue(b != null && CUBES.contains(b), "ice under both wolves: " + under);
        // everybody who works it out gets the same ground
        Grounds other = Grounds.load();
        other.lay("frost", "frost", p, 0, 77, lane(0), LAWN, rank.stream().map(Grounds.Foot::of).toList());
        assertEquals(at, other.at(4077));
    }
}
