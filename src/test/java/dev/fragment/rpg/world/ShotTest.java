package dev.fragment.rpg.world;

import dev.fragment.rpg.world.Motif.Who;
import dev.fragment.rpg.world.Shot.Box;
import dev.fragment.rpg.world.Shot.Land;
import org.joml.Vector3d;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

/** The picture of a question on small lands by hand: open ground, a wall, a tunnel, a fire with the band round it, a tower. ShotOnPaperTest has the real stops. */
class ShotTest {
    private static final double FOV = 44, TABLET = Places.load().screen("RpgStnPlate")[0];
    private static final Shot.Frame FRAME = Shot.Frame.beside(FOV, TABLET);

    /** Ground up to y 0 (one stands at 1), and what is said to stand on it. */
    private interface Stands {
        boolean at(int x, int y, int z);
    }

    private static Land land(Stands s) {
        return (x, y, z) -> y <= 0 || s.at(x, y, z) ? Land.SOLID : Land.CLEAR;
    }

    private static final Land OPEN = land((x, y, z) -> false);

    private static Who somebody(double x, double z) {
        return new Who("A carter", new Vector3d(x, 1, z), new Vector3d(x, 1, z), 0.4, 1.95, 0, true, true, false, true);
    }

    private static Who hero(double x, double z, double tx, double tz) {
        return Who.hero("Otto", new Vector3d(x, 1, z), new Vector3d(tx, 1, tz));
    }

    /** He stands at (0, 0) and somebody asks him from so far north. */
    private static Shot.Scene asked(Land l, List<Who> band) {
        return Motif.of(l, null, null, new Vector3d(0.5, 1, 0.5), 0, List.of(somebody(0.5, -6.5)), band);
    }

    private static double[] eye(Shot.View v) {
        return new double[]{v.eye().x, v.eye().y, v.eye().z};
    }

    private static double[][] basis(Shot.View v) {
        Vector3d w = new Vector3d(v.at()).sub(v.eye()).normalize();
        return Shot.basis(new double[]{w.x, w.y, w.z});
    }

    private static double[] span(Shot.View v, Box b) {
        return Shot.span(FRAME, eye(v), basis(v), b);
    }

    // ---- somebody who asks

    @Test
    void whoAsksIsLargeAndWholeBesideTheTablet() {
        Shot.Scene s = asked(OPEN, List.of());
        Shot.View v = Shot.best(OPEN, s, FRAME);
        assertTrue(v.good(), v.wrong().toString());
        double[] r = span(v, s.main());
        assertTrue(r[0] > -1.55 && r[1] < (TABLET - 960) / 540, "between the picture's left edge and the tablet: " + r[0] + " to " + r[1]);
        assertTrue(r[2] > -1 && r[3] < 1 && r[3] - r[2] > 1 && r[3] - r[2] < 1.7, "half to five sixths of the height: " + (r[3] - r[2]) / 2);
        double[] m = s.main().mid(), e = eye(v);
        assertTrue(Math.abs(Shot.turn(Math.atan2(0, 1), Math.atan2(e[0] - m[0], e[2] - m[2]))) < Math.toRadians(55), "from the front, a little aside: " + v.eye());
        assertNull(Shot.meets(OPEN, e, s.main().head(), null, null));
        assertNull(span(v, s.him()), "he stands behind the lens");
        assertTrue(Shot.room(OPEN, e, 3) >= Shot.ROOM - 1e-6);
    }

    @Test
    void aWallBesideHimIsNotLookedThrough() {
        // a wall runs from him to whoever asks, two blocks to the left of the line, and a stone stands to the right
        Land l = land((x, y, z) -> y < 6 && (x == -2 || x >= 3 && x <= 4 && z >= -4 && z <= -2));
        Shot.Scene s = asked(l, List.of());
        Shot.View v = Shot.best(l, s, FRAME);
        assertTrue(v.good(), v.wrong().toString());
        assertTrue(v.eye().x > -1, "on this side of it");
        assertTrue(Shot.walls(l, s, FRAME, eye(v), basis(v)[0], 64, 36) <= Shot.WALL);
    }

    @Test
    void nobodyComesByUnderTheLens() {
        for (double x : new double[]{-3, -1.5, 0, 1.5, 3}) {
            List<Who> band = List.of(hero(x, -5, x / 2, 2), hero(-x, -4, 1.5, 3), hero(1.2, -3.5, -1, 4));
            Shot.View v = Shot.best(OPEN, asked(OPEN, band), FRAME);
            assertTrue(v.good(), v.wrong().toString());
            for (Who w : band) for (double t = 0; t <= 1; t += 0.05) {
                Vector3d head = new Vector3d(w.at()).lerp(w.goes(), t).add(0, 1.66, 0);
                assertTrue(head.distance(v.eye()) > Shot.HEAD - 0.2, w + " at " + t + ": " + head.distance(v.eye()));
            }
        }
    }

    // ---- where there is no room

    @Test
    void aNarrowPlaceHasTheBestOfTheBadOnes() {
        Land tunnel = land((x, y, z) -> x < 0 || x > 1 || y > 3);
        Shot.View v = Shot.best(tunnel, asked(tunnel, List.of(hero(1.2, 2, 1.2, 2))), FRAME);
        assertFalse(v.good());
        assertTrue(v.eye().x > 0 && v.eye().x < 2 && v.eye().y > 1 && v.eye().y < 4, "still in the tunnel: " + v.eye());
        assertNull(Shot.meets(tunnel, eye(v), asked(tunnel, List.of()).main().mid(), null, null), "and sees who asks");
        Land shut = land((x, y, z) -> !(x == 0 && z == 0 && y <= 2));
        Shot.View w = Shot.best(shut, Motif.of(shut, null, null, new Vector3d(0.5, 1, 0.5), 0, List.of(), List.of()), FRAME);
        assertFalse(w.good());
        assertNotNull(w.eye(), "never a refusal");
        assertTrue(w.eye().distance(0.5, 2.6, 0.5) < 1.5 && w.from().distance(w.eye()) < 1e-9, "his own eyes, and no step: " + w.eye());
    }

    // ---- the last half step

    @Test
    void theLastHalfStepIsAsFreeAsThePlaceItself() {
        Land l = land((x, y, z) -> y < 5 && (x == -3 || z == 4));
        List<Who> band = List.of(hero(1.5, -2, 1.5, 2));
        Shot.View v = Shot.best(l, asked(l, band), FRAME);
        assertTrue(v.good(), v.wrong().toString());
        double step = v.from().distance(v.eye());
        assertTrue(step > 0.5 && step <= Shot.STEP + 1e-9, "step " + step);
        for (double t = 0; t <= 1; t += 0.1) {
            Vector3d q = new Vector3d(v.from()).lerp(v.eye(), t);
            assertTrue(Shot.room(l, new double[]{q.x, q.y, q.z}, 3) > 0.6, "a wall at " + t);
            assertTrue(q.distance(0.5, 2.67, 0.5) > 1.7, "his own head at " + t);
        }
        // at the fights' speed what is left of the step after half a second is less than a tenth of it
        double[] shown = {0, 0, 0, 0, 0}, goal = {step, 0, 0, 0, 0};
        BattleCamera.glide(shown, goal, 0.12f, 480);
        assertTrue(goal[0] - shown[0] < 0.1 * step, "left " + (goal[0] - shown[0]));
    }

    // ---- a camp

    private static Site camp(Map<String, Spot> stations, Map<String, Spot> things, List<Spot> seats) {
        return new Site("camp", null, new Vector3d(-9, 1, 0), 0, List.of(), things, stations, seats, List.of(), new Vector3d(0.5, 1, 0.5), 0);
    }

    private static Spot spot(String id, double x, double z, double yaw) {
        return new Spot(id, new Vector3d(x, 1, z), (float) yaw, 2.4, null);
    }

    @Test
    void theFireHasEveryoneRoundIt() {
        Map<String, Spot> stations = Map.of("talk", spot("talk", 0.5, 2.5, 0), "keeper", spot("keeper", 0.5, -3.5, Math.PI));
        List<Spot> seats = List.of(spot("seat:1", -2.6, -1.5, 0), spot("seat:2", -2.6, 0.5, 0), spot("seat:3", 3.5, -1.0, 0));
        List<Who> band = seats.stream().map(s -> hero(s.at().x, s.at().z, s.at().x, s.at().z)).toList();
        Who tally = new Who("Tally", new Vector3d(0.5, 1, -4.0), new Vector3d(0.5, 1, -4.0), 0.44, 2.1, Math.PI, true, false, true, true);
        Shot.Scene s = Motif.of(OPEN, camp(stations, Map.of(), seats), "talk", new Vector3d(0.5, 1, 2.5), 0, List.of(tally), band);
        assertEquals(4, s.also().size());
        assertEquals(-0.5, s.main().mid()[2], 1e-9, "the fire burns half way between the keeper and who comes to talk");
        Shot.View v = Shot.best(OPEN, s, FRAME);
        assertTrue(v.good(), v.wrong().toString());
        assertEquals(4, v.seen());
        double[] r = span(v, s.main());
        assertTrue(Math.abs((r[0] + r[1]) / 2 - (FRAME.left() + FRAME.right()) / 2) < 0.55, "the fire stands about the middle of what is free: " + (r[0] + r[1]) / 2);
    }

    @Test
    void aLookOutLooksOverTheLand() {
        // a tower ten high, three by three, a tree behind it
        Land l = land((x, y, z) -> Math.abs(x) <= 1 && Math.abs(z) <= 1 && y <= 10 || x >= -3 && x <= 3 && z >= 3 && z <= 6 && y <= 20);
        Map<String, Spot> stations = Map.of("scout", new Spot("scout", new Vector3d(0.5, 11, 0.5), 0, 2.4, null));
        Shot.Scene s = Motif.of(l, camp(stations, Map.of(), List.of()), "scout", new Vector3d(0.5, 11, 0.5), 0, List.of(), List.of());
        assertTrue(s.out());
        Shot.View v = Shot.best(l, s, FRAME);
        assertTrue(v.good(), v.wrong().toString());
        Vector3d w = new Vector3d(v.at()).sub(v.eye()).normalize();
        assertTrue(w.z < 0.3, "away from the tree: " + w);
        assertTrue(w.y < -0.05 && w.y > -0.6, "a little down, over the land: " + w);
    }

    // ---- what it is made of

    @Test
    void leavesHideAndGrassDoesNot() {
        assertEquals(Land.CLEAR, Land.fill(0, 0, false));
        assertEquals(Land.SOLID, Land.fill(0, 0, true), "water");
        assertEquals(Land.SOLID, Land.fill(-1, 0, false), "what is not loaded");
        assertEquals(Land.SOLID, Land.fill(7, Blocks.kindOf("Plant_Leaves_Oak", false), false));
        assertEquals(Land.SOLID, Land.fill(7, Blocks.kindOf("Rock_Stone", true), false));
        assertEquals(Land.THIN, Land.fill(7, Blocks.kindOf("Plant_Grass_Lush", false), false));
        assertEquals(Land.THIN, Land.fill(7, Blocks.kindOf("Plant_Moss_Rug", false), false));
    }

    @Test
    void aLineStopsAtWhatStandsAsHighAsIt() {
        Land stool = new Land() {
            @Override
            public int fill(int x, int y, int z) {
                return y == 1 && x == 3 && z == 0 ? SOLID : CLEAR;
            }

            @Override
            public double high(int x, int y, int z) {
                return 0.5;
            }
        };
        assertNull(Shot.meets(stool, new double[]{0.5, 1.6, 0.5}, new double[]{6.5, 1.6, 0.5}, null, null), "over a stool");
        assertArrayEquals(new int[]{3, 1, 0}, Shot.meets(stool, new double[]{0.5, 1.3, 0.5}, new double[]{6.5, 1.3, 0.5}, null, null));
        assertArrayEquals(new int[]{3, 1, 0}, Shot.meets(stool, new double[]{0.5, 2.6, 0.5}, new double[]{6.5, 0.4, 0.5}, null, null), "down onto it");
    }

    @Test
    void thereIsNoHytaleInTheChoosing() throws IOException {
        for (String c : List.of("Shot", "Motif")) assertFalse(Files.readString(Path.of("src/main/java/dev/fragment/rpg/world/" + c + ".java")).contains("com.hypixel"), c);
    }
}
