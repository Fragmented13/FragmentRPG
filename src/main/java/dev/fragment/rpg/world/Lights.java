package dev.fragment.rpg.world;

import java.util.ArrayList;
import java.util.List;

/**
 * The land's one language of light: gold means come here, and only one thing in the land says it. Clearing `next` waits: the
 * way there is open and lit, and so is whatever stands at it and over it. What lies behind is open and dark, what lies
 * beyond is dark and looks shut. A lamp has its place and two blocks, one lit and one not; a mouth is shut by growth that
 * has no body. Plain (Blocks): it only says which cells change.
 */
final class Lights {
    /** A cell that is one of two blocks. on: the lamp lit, or the bramble standing; off: the lamp out, or nothing. */
    record Switch(int x, int y, int z, int on, int off, int turn) { }

    /** The roads that lead to a clearing: the leg itself, and a fork's others as Trail.ways lists them. A lamp before the ways part is on ALL. */
    static final int ALL = -1, MIDDLE = 0, LEFT = 1, RIGHT = 2, NARROW = 3;

    private record Lamp(Switch s, int road) { }

    /** What belongs to one clearing: the lamps at it, those on the way to it, what shuts that way. */
    private static final class Of {
        final List<Switch> stop = new ArrayList<>();
        final List<Lamp> way = new ArrayList<>(), fork = new ArrayList<>(), shut = new ArrayList<>();
        /** A fork's ways in the order one sees them, as roads; empty where there is but one way. */
        int[] ways = {};
    }

    private final List<Of> all = new ArrayList<>();
    private int next = -1, taken = -1;
    /** Whether anybody has said what is next: until then the last thing that was dressed is. */
    boolean led;

    Lights(int clearings) {
        for (int i = 0; i < clearings; i++) all.add(new Of());
    }

    int next() {
        return next;
    }

    int taken() {
        return taken;
    }

    /** The lamps of what stands at clearing i now; the ones of what stood there before are forgotten. */
    void stop(int i, List<Switch> lamps) {
        all.get(i).stop.clear();
        all.get(i).stop.addAll(lamps);
    }

    void way(int i, int road, Switch lamp) {
        all.get(i).way.add(new Lamp(lamp, road));
    }

    void shut(int i, int road, Switch bramble) {
        all.get(i).shut.add(new Lamp(bramble, road));
    }

    /** Which roads the ways of a fork are, in the order one sees them: left to right, the narrow one last. */
    static int[] roads(int ways) {
        return ways == 2 ? new int[]{LEFT, RIGHT} : ways == 3 ? new int[]{LEFT, MIDDLE, RIGHT} : ways == 4 ? new int[]{LEFT, MIDDLE, RIGHT, NARROW} : new int[]{};
    }

    /** How many ways the fork before clearing i has; what lamps stood at an earlier one there are forgotten. */
    void fork(int i, int ways) {
        all.get(i).fork.clear();
        all.get(i).ways = roads(ways);
    }

    /** A lamp of the fork before clearing i: at the mouth of its way n, or where the ways part (-1). */
    void fork(int i, int n, Switch lamp) {
        Of o = all.get(i);
        o.fork.add(new Lamp(lamp, n < 0 || n >= o.ways.length ? ALL : o.ways[n]));
    }

    /** Whether the lamps at clearing i burn as things are now. */
    boolean lit(int i) {
        return i == next;
    }

    /** Whether road is one that can be taken to clearing i, and is not given up for another. */
    private boolean open(int i, int road) {
        int[] ways = all.get(i).ways;
        if (road == ALL) return true;
        if (ways.length == 0) return road == MIDDLE;
        for (int k = 0; k < ways.length; k++) if (ways[k] == road) return i != next || taken < 0 || taken == k;
        return false;
    }

    /** Clearing i is next, by way (a fork's, left to right; -1 for all of them). The cells that must change for it; none where it is so already. */
    Patch next(Blocks b, int i, int way) {
        next = i;
        taken = way;
        return now(b);
    }

    /** The cells that are not as they should be. */
    Patch now(Blocks b) {
        Patch p = new Patch();
        for (int i = 0; i < all.size(); i++) {
            Of o = all.get(i);
            for (Switch s : o.stop) turn(b, p, s, i == next);
            for (Lamp l : o.way) turn(b, p, l.s, i == next && open(i, l.road));
            for (Lamp l : o.fork) turn(b, p, l.s, i == next && open(i, l.road));
            for (Lamp l : o.shut) turn(b, p, l.s, next < 0 || i > next || i == next && !open(i, l.road));
        }
        return p;
    }

    /** A cell that is neither of its two blocks any more is somebody else's now. */
    private static void turn(Blocks b, Patch p, Switch s, boolean on) {
        int is = b.id(s.x, s.y, s.z), want = on ? s.on : s.off;
        if (is != want && (is == s.on || is == s.off)) p.set(s.x, s.y, s.z, want, want == 0 ? 0 : s.turn);
    }
}
