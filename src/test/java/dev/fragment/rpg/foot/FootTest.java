package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Met;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The plain half of the run on foot: where stops stand, who follows how, what a waiting pack notices, how it is met. */
class FootTest {
    @Test
    void everyStopAndEveryCampOfALandHasItsClearingInTheOrderOfTheRoad() {
        List<Integer> walked = new ArrayList<>(List.of(0));
        for (int i = 0; i < Stops.LAND; i++) {
            if (i > 0 && i % Stops.DAY == 0) walked.add(Stops.night(i, Stops.WHOLE));
            walked.add(Stops.stop(i, Stops.WHOLE));
            assertEquals(walked.get(walked.size() - 2), Stops.before(i, Stops.WHOLE), "the band stands at the clearing before stop " + i);
        }
        for (int i = 0; i < Stops.WHOLE; i++) assertEquals(i, walked.get(i), "clearing " + i + " of " + walked);
        assertEquals(Stops.WHOLE, walked.size());
        // a land with a clearing for every stop but none for the camps: the camp shares the last stop's
        for (int i = 0; i < Stops.LAND; i++) assertEquals(1 + i, Stops.stop(i, 11));
        assertEquals(3, Stops.night(3, 11));
        assertEquals(9, Stops.night(9, 11));
    }

    /** A leader who walks a road with a bend, then stops: the followers string out behind and close up, and nobody stands in another. */
    @Test
    void thoseWhoFollowKeepTheirPlaceBehindAndCloseUpAtAHalt() {
        for (double pace : new double[]{3.0, 5.5, 7.0}) {
            Trailing t = new Trailing();
            Trailing.Follower[] f = {new Trailing.Follower(-2, 0, 1), new Trailing.Follower(-3, 0, -1), new Trailing.Follower(-4, 0, 0)};
            double[][] places = {{2.1, -1.0}, {3.3, 1.1}, {4.7, -0.7}};
            double x = 0, z = 0, dt = 0.033, far = 0;
            for (int i = 0; i < 600; i++) {
                double s = i * dt * pace;
                x = Math.min(s, 30);
                z = Math.max(0, s - 30);
                t.lead(x, 0, z);
                for (int k = 0; k < 3; k++) f[k].toward(t.place(places[k][0], places[k][1]), dt);
                if (i > 120) for (Trailing.Follower o : f) far = Math.max(far, Math.hypot(o.x - x, o.z - z));
            }
            assertTrue(far < 9.5, "at " + pace + " blocks a second the last lags " + far);
            for (int i = 0; i < 120; i++) for (int k = 0; k < 3; k++) f[k].toward(t.place(places[k][0], places[k][1]), dt);
            for (int k = 0; k < 3; k++) {
                assertFalse(f[k].walking, "a halt: follower " + k + " stands");
                double d = Math.hypot(f[k].x - x, f[k].z - z);
                assertTrue(d > 1.2 && d < 6.5, "follower " + k + " stands " + d + " from the leader");
                for (int m = 0; m < k; m++) assertTrue(Math.hypot(f[k].x - f[m].x, f[k].z - f[m].z) > 0.9, "two stand in one another");
            }
        }
    }

    @Test
    void aStepOfAFollowerIsNeverALeapAndATeleportStartsTheTrailAnew() {
        Trailing t = new Trailing();
        t.lead(0, 0, 0);
        t.lead(3, 0, 0);
        Trailing.Follower f = new Trailing.Follower(0, 0, 0);
        double most = 0;
        for (int i = 0; i < 300; i++) {
            t.lead(3 + i * 0.3, 0, 0);
            double x = f.x;
            f.toward(t.place(2, 0), 0.033);
            most = Math.max(most, f.x - x);
        }
        assertTrue(most <= Trailing.FAST * 0.033 + 1e-9, "a step of " + most);
        t.lead(500, 0, 500);
        assertNull(t.place(4, 0), "nobody runs across the land after a teleport");
    }

    /** He has not taken a step since the trail began (a fight's end, a clearing he was set down in): nobody walks into him, and whoever was left far behind comes to his side. */
    @Test
    void whileHeStandsNobodyWalksIntoHim() {
        Trailing t = new Trailing();
        t.lead(10, 64, 10);
        double[][] stand = {{8.7, 10.2}, {11.2, 10.1}, {12.4, 9.8}, {30, 10}, {29, 11.5}, {30, 8}};
        List<double[]> stood = new ArrayList<>();
        for (int i = 0; i < stand.length; i++) {
            Trailing.Follower f = new Trailing.Follower(stand[i][0], 64, stand[i][1]);
            for (int k = 0; k < 400; k++) {
                Trailing.Point to = t.place(2 + i, 0);
                assertNull(to);
                f.toward(Trailing.close(f, 10, 64, 10, i % 3), 0.033);
            }
            assertFalse(f.walking);
            double d = Math.hypot(f.x - 10, f.z - 10);
            if (i < 3) assertEquals(stand[i][0], f.x, 1e-9, "who is with him stays where they stand");
            else assertTrue(d > 2 && d < Trailing.FAR, "one who was far off stands " + d + " from him");
            for (double[] o : stood) if (i >= 3 && o[2] >= 3) assertTrue(Math.hypot(o[0] - f.x, o[1] - f.z) > 0.9, "two of them stand in one another");
            stood.add(new double[]{f.x, f.z, i});
        }
    }

    /** Seconds until they are sure of a player who stands still or walks at a distance, dead ahead of their eyes or behind their backs. */
    private static double noticed(Notice.Doing how, double dist, boolean front, boolean crouched, boolean sprinting) {
        Notice n = new Notice();
        for (int i = 0; i < 600; i++) {
            n.tick(Notice.rate(how, dist, front ? 1 : -1, true, crouched, sprinting, true), 0.033);
            if (n.sure()) return i * 0.033;
        }
        return Double.POSITIVE_INFINITY;
    }

    @Test
    void aBackIsBlindSleepIsDeepAndThereIsTimeToStepBack() {
        for (Notice.Doing d : List.of(Notice.Doing.EATING, Notice.Doing.SHARPENING, Notice.Doing.WATCHING)) {
            assertEquals(Double.POSITIVE_INFINITY, noticed(d, d.far + 0.1, true, false, false), d + " sees no farther than it does");
            assertEquals(Double.POSITIVE_INFINITY, noticed(d, d.ears + 0.1, false, false, false), d + " is reached from behind on foot");
            assertEquals(Double.POSITIVE_INFINITY, noticed(d, d.ears * 0.6, false, true, false), d + " never hears who creeps up behind");
            assertTrue(noticed(d, d.far * 0.9, true, false, false) > 3, d + " gives three seconds at the edge of its sight");
            assertTrue(noticed(d, 2.5, true, false, false) > 1.3, d + " gives more than a second even up close");
            assertTrue(noticed(d, 4, true, false, false) < 4, d + " does see who walks up to its face");
        }
        assertEquals(Double.POSITIVE_INFINITY, noticed(Notice.Doing.ASLEEP, 2.1, true, false, false), "a walker passes sleepers at two blocks");
        assertEquals(Double.POSITIVE_INFINITY, noticed(Notice.Doing.ASLEEP, 1.2, true, true, false), "who creeps can touch them");
        assertTrue(noticed(Notice.Doing.ASLEEP, 3, true, false, true) < 5, "a runner wakes them");
        assertTrue(noticed(Notice.Doing.WATCHING, 8, true, false, false) < noticed(Notice.Doing.EATING, 8, true, false, false), "a watch is sharper than a meal");
    }

    @Test
    void theSignFillsBeforeTheyAreSureAndEmptiesWhenHeIsGone() {
        Notice n = new Notice();
        Set<String> signs = new HashSet<>();
        for (int i = 0; i < 400 && !n.sure(); i++) {
            n.tick(Notice.rate(Notice.Doing.WATCHING, 6, 1, true, false, false, true), 0.033);
            signs.add(n.sign());
        }
        assertEquals(Set.of("", "?", "? ?", "? ? ?", "!"), signs, "every step of the sign shows before they are sure");
        Notice m = new Notice();
        for (int i = 0; i < 40; i++) m.tick(0.5, 0.033);
        assertTrue(m.level() > 0.5);
        for (int i = 0; i < 120; i++) m.tick(0, 0.033);
        assertEquals(0, m.level(), 1e-9, "out of sight, they go on with what they did");
    }

    private static Met met(Encounter e, double near, boolean sure, boolean seen, double past, double seconds) {
        for (int i = 0; i < seconds / 0.033; i++) {
            Met m = e.tick(sure, near, seen, past, 0.033);
            if (m != null) return m;
        }
        return null;
    }

    @Test
    void aPackIsMetAsItIsWalkedUpToWaitedForOrRunPast() {
        List<Met> all = List.of(Met.SEEN, Met.AMBUSH, Met.CAUGHT);
        assertNull(met(new Encounter(all, false), 5, false, true, 0, 30), "unnoticed, nothing begins");
        assertEquals(Met.SEEN, met(new Encounter(all, false), 6, true, true, 0, 30), "noticed and near");
        assertNull(met(new Encounter(all, false), 6, true, true, 0, 0.5), "they shout first");
        assertNull(met(new Encounter(all, false), 12, true, true, 0, Encounter.PATIENCE - 1), "far off he has time to come or to go");
        assertEquals(Met.CAUGHT, met(new Encounter(all, false), 12, true, true, 0, Encounter.PATIENCE + 2), "left standing in their sight they come");
        assertNull(met(new Encounter(all, false), 12, true, false, 0, 60), "out of their sight they do not");
        assertEquals(Met.CAUGHT, met(new Encounter(all, false), 9, false, false, Encounter.PAST + 1, 1), "run by, they come after him");
        assertEquals(Met.SEEN, met(new Encounter(all, false), 0.8, false, false, 0, 5), "in their arms nobody is missed");
        assertNull(met(new Encounter(all, false), 2.5, false, false, 0, Encounter.WAKES - 1), "time enough to creep round a sleeper");
        assertEquals(Met.SEEN, met(new Encounter(all, false), 2.5, false, false, 0, Encounter.WAKES + 1), "but nobody stands between them for ever");
        Encounter e = new Encounter(all, false);
        assertTrue(e.mayStrike());
        met(e, 12, true, true, 0, 0.2);
        assertFalse(e.mayStrike(), "no first blow on those who know");
    }

    @Test
    void onlyWhatTheRulesAllowIsEverAnswered() {
        assertEquals(Met.SEEN, met(new Encounter(List.of(Met.SEEN), false), 20, true, true, 0, 60), "a boss is never waited into an ambush");
        assertFalse(new Encounter(List.of(Met.SEEN), false).mayStrike(), "nor struck unseen");
        Encounter blind = new Encounter(List.of(Met.SEEN, Met.AMBUSH), true);
        assertNull(met(blind, 3, false, true, 0, 60), "who knows nothing of the band never notices");
        assertTrue(blind.mayStrike());
        assertEquals(Met.SEEN, met(blind, 9, false, true, Encounter.PAST + 1, 1), "run past, they see him after all");
    }
}
