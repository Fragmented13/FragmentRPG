package dev.fragment.rpg.foot;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/** Who stands before his eyes steps out of them, once, and comes back when it is free (Angel's play of Dec 23). */
class RoomTest {
    private static final double DT = 1 / 20.0;

    /** One of the band by its own feet: where it stands after so many seconds before one who stands at (0, 0) and looks to +x; tx, tz: where it would be. */
    private static double[] after(Trailing.Follower f, Room room, double tx, double tz, double lx, double lz, double seconds, Room.Ground g, int[] steps) {
        for (double t = 0; t < seconds; t += DT) {
            double[] to = room.tick(DT, 0, 0, lx, lz, f.x, f.z, tx, tz, g);
            boolean was = f.walking;
            f.toward(to == null ? new Trailing.Point(tx, 0, tz) : new Trailing.Point(to[0], 0, to[1]), DT);
            if (f.walking && !was) steps[0]++;
        }
        return new double[]{f.x, f.z};
    }

    @Test
    void whoStandsBeforeHisEyesStepsAsideOnceAndStays() {
        for (double side : new double[]{0.0, 0.3, -0.7, 1.1}) {
            Trailing.Follower f = new Trailing.Follower(1.4, 0, side);
            int[] steps = {0};
            double[] at = after(f, new Room(), 1.4, side, 1, 0, 8, (x, z) -> true, steps);
            assertTrue(Math.abs(at[1]) > 1.9, "it still stands " + at[1] + " beside the middle of what he sees");
            assertTrue(at[0] > 0.8, "and not in his back");
            assertEquals(1, steps[0], "it goes aside once and does not come back while he looks there");
        }
    }

    /** A shoulder at arm's length is a third of the picture, though it is not in the middle of it (his game, Dec 24: the fork, and after a pick). */
    @Test
    void nobodyStandsSoCloseThatTheyFillASide() {
        for (double[] p : new double[][]{{1.0, 1.3}, {0.9, -1.4}, {1.5, 1.4}, {1.2, -1.7}}) {
            Trailing.Follower f = new Trailing.Follower(p[0], 0, p[1]);
            int[] steps = {0};
            double[] at = after(f, new Room(), p[0], p[1], 1, 0, 6, (x, z) -> true, steps);
            assertTrue(Math.hypot(at[0], at[1]) > Room.CLOSE, "it still stands " + Math.hypot(at[0], at[1]) + " before his eyes");
            assertEquals(1, steps[0], "it goes once and stays there");
        }
    }

    @Test
    void itComesBackOnceHeLooksElsewhere() {
        Trailing.Follower f = new Trailing.Follower(1.6, 0, 0.2);
        Room room = new Room();
        int[] steps = {0};
        after(f, room, 1.6, 0.2, 1, 0, 3, (x, z) -> true, steps);
        double[] at = after(f, room, 1.6, 0.2, -1, 0, 4, (x, z) -> true, steps);
        assertEquals(1.6, at[0], 0.4);
        assertEquals(0.2, at[1], 0.4);
    }

    @Test
    void aWallSendsItTheOtherWayAndTwoWallsLeaveIt() {
        Trailing.Follower f = new Trailing.Follower(1.5, 0, 0.3);
        double[] at = after(f, new Room(), 1.5, 0.3, 1, 0, 4, (x, z) -> z < 1, new int[1]);
        assertTrue(at[1] < -1.9, "over to the other side: " + at[1]);
        f = new Trailing.Follower(1.5, 0, 0.3);
        at = after(f, new Room(), 1.5, 0.3, 1, 0, 4, (x, z) -> false, new int[1]);
        assertEquals(0.3, at[1], 0.01);
    }

    @Test
    void whoIsFarOffOrBesideHimIsLeftAlone() {
        for (double[] p : new double[][]{{5, 0}, {1.5, 2}, {-1.5, 0}, {0.3, 1.6}}) {
            Trailing.Follower f = new Trailing.Follower(p[0], 0, p[1]);
            int[] steps = {0};
            after(f, new Room(), p[0], p[1], 1, 0, 3, (x, z) -> true, steps);
            assertEquals(0, steps[0]);
        }
    }

    /** In a road cut into the ground neither side has room: they go behind him, each a step farther than the one before, and nobody stands in what he sees (his game, Dec 24). */
    @Test
    void betweenTwoWallsTheyGoBehindHim() {
        double last = 0;
        for (int n = 0; n < 3; n++) {
            Trailing.Follower f = new Trailing.Follower(1.8, 0, n % 2 == 0 ? 0.9 : -0.9);
            double[] at = after(f, new Room(n), 1.8, n % 2 == 0 ? 0.9 : -0.9, 1, 0, 5, (x, z) -> Math.abs(z) < 1.6, new int[1]);
            assertTrue(at[0] < -1.2, "the " + (n + 1) + ". stands at " + at[0]);
            assertTrue(at[0] < last - 0.5, "two of them stand in one another");
            last = at[0];
        }
    }
}
