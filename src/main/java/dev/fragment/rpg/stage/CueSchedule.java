package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.List;

/**
 * Plays a {@link Segment} against a clock: each call hands over the cues whose time has come since the last call, in
 * the segment's order, each exactly once. The world side calls it once a server tick with the milliseconds since the
 * segment began; nothing here knows what a tick is, so it is tested without the game.
 */
public final class CueSchedule {
    private final Segment segment;
    private int next;
    private long last = -1;

    public CueSchedule(Segment segment) {
        this.segment = segment;
    }

    public Segment segment() {
        return segment;
    }

    /**
     * The cues due by this time (milliseconds since the segment began), in order. A clock that goes backwards is
     * held where it was: nothing is played twice.
     */
    public List<Cue> due(long elapsedMs) {
        long now = Math.max(elapsedMs, last);
        last = now;
        List<Cue> out = new ArrayList<>();
        List<Cue> cues = segment.cues;
        while (next < cues.size() && cues.get(next).at <= now) out.add(cues.get(next++));
        return out;
    }

    /** True once every cue has been handed over and the segment's length has passed. */
    public boolean done(long elapsedMs) {
        return next >= segment.cues.size() && Math.max(elapsedMs, last) >= segment.length;
    }

    /** The first tick on which a cue at this time is played, ticks being tickMs apart from tick 0 at time 0. */
    public static long tickOf(int atMs, int tickMs) {
        return (atMs + tickMs - 1) / tickMs;
    }
}
