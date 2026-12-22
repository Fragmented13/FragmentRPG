package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.List;

/**
 * Everything to play between two moments at which the fight waits for a player: the cues in time order, and the beats
 * they belong to. The world side plays it from 0 to {@link #length} and then asks for the next order.
 */
public final class Segment {
    public final List<Cue> cues;
    public final List<Beat> beats;
    /** Milliseconds until the last beat is over. */
    public final int length;

    Segment(List<Cue> cues, List<Beat> beats, int length) {
        this.cues = List.copyOf(cues);
        this.beats = List.copyOf(beats);
        this.length = length;
    }

    /** The first beat with this name, or null. */
    public Beat beat(String name) {
        for (Beat b : beats) if (b.name.equals(name)) return b;
        return null;
    }

    /**
     * The action a moment of the segment belongs to: the last one that has begun by then and is not over. Null between
     * actions (a round's opening, a turn's start, a Burn's tick).
     */
    public Beat action(int at) {
        Beat found = null;
        for (Beat b : beats) if (b.action && b.start <= at && at < b.end()) found = b;
        return found;
    }

    /** The scene that plays at a moment of the segment, or null: a boss's fall may play inside the blow it falls to. */
    public Beat scene(long at) {
        for (Beat b : beats) if (b.scene() && b.start <= at && at < b.end()) return b;
        return null;
    }

    /** The cues that start within a beat, in order, with their times counted from the beat's start. */
    public List<String> lines(Beat beat) {
        List<String> out = new ArrayList<>();
        for (Cue c : cues) {
            if (c.at < beat.start || c.at >= beat.end()) continue;
            String s = c.toString();
            out.add(String.format("%5d", c.at - beat.start) + s.substring(5));
        }
        return out;
    }

    public List<String> lines() {
        List<String> out = new ArrayList<>();
        for (Cue c : cues) out.add(c.toString());
        return out;
    }
}
