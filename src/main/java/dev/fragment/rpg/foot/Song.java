package dev.fragment.rpg.foot;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * The game of the Singing Stones without a world: whoever stands on the round plate hears and sees a tune, stone after stone, and
 * walks it back over the five plates. The next tune is the same one, a note longer; so nobody has to learn a new one. He may
 * go back to the round plate and hear it again as often as he likes. What a wrong note costs is the rules' ({@code road.json}).
 */
public final class Song {
    /** So many stones, each with a note of its own. */
    public static final int STONES = 5;
    /** REST: nothing is asked of him; SINGS: they sing; HIS: he walks it back. */
    public enum State { REST, SINGS, HIS }

    /**
     * What one tick brought. sings: the stone that sings now, or -1; steps: the plate he has just come onto, or -1; right, wrong: while he walks a
     * tune back, whether that was the next one or another (neither: nothing was asked of him); whole: that was the last of it; turn: the tune
     * is sung, it is his now.
     */
    public record Out(int sings, int steps, boolean right, boolean wrong, boolean whole, boolean turn) {
        static final Out NOTHING = step(-1);

        private static Out step(int plate) {
            return new Out(-1, plate, false, false, false, false);
        }
    }

    /** Seconds: from the round plate to the first note; from note to note at three notes, and how much quicker for each more; from the last one to his turn. */
    public static final double FIRST = 0.8, EACH = 0.78, QUICKER = 0.03, LAST = 0.55;
    /** So long his feet are on a plate before it counts: who runs over a corner of one has not stepped on it. */
    public static final double DWELL = 0.13;

    private final List<Integer> tune = new ArrayList<>();
    private final Random rng;
    private State state = State.REST;
    private int notes, sung, walked;
    private double time;
    /** The plate he is on as it counts, the one his feet are over, and for how long. */
    private int on = -1, over = -1;
    private double stood;
    private boolean heard;

    public Song(long seed) {
        rng = new Random(seed * 0x9E3779B97F4A7C15L + 5);
    }

    /** A tune of so many notes is what waits now: the same as the last one as far as that went. Never twice the same stone in a row. */
    public void of(int notes) {
        this.notes = notes;
        while (tune.size() < notes) {
            int s = rng.nextInt(STONES), last = tune.isEmpty() ? -1 : tune.getLast();
            if (s == last || tune.size() == 2 && s == tune.getFirst()) continue;            // and the first three are three
            tune.add(s);
        }
        state = State.REST;
        sung = walked = 0;
        heard = false;
    }

    public State state() {
        return state;
    }

    public int notes() {
        return notes;
    }

    /** How many notes of it he has walked back. */
    public int walked() {
        return walked;
    }

    /** The plate that is right next, while it is his turn; -1 otherwise. */
    public int wants() {
        return state == State.HIS ? tune.get(walked) : -1;
    }

    /** Whether this tune was sung to its end at least once. */
    public boolean heard() {
        return heard;
    }

    /** The plate he stands on now, as it counts, or -1. */
    public int on() {
        return on;
    }

    /** A wrong note was paid for: he hears it again before he tries again. */
    public void again() {
        state = State.REST;
        walked = 0;
    }

    /** One tick of dt seconds. plate: the plate his feet are over, 0 to 4, or -1; round: whether he stands on the round one. */
    public Out tick(double dt, int plate, boolean round) {
        int stepped = -1;
        if (plate != over) {
            over = plate;
            stood = 0;
        }
        stood += dt;
        if (over != on && stood >= DWELL) {
            on = over;
            stepped = on;
        }
        if (notes == 0) return stepped < 0 ? Out.NOTHING : Out.step(stepped);
        if (round && (state == State.REST || state == State.HIS && walked > 0 || state == State.HIS && time > 1.5)) {
            state = State.SINGS;
            sung = walked = 0;
            time = -FIRST;
            return Out.step(stepped);
        }
        time += dt;
        if (state == State.SINGS) {
            double each = EACH - QUICKER * Math.max(0, notes - 3);
            if (sung < notes && time >= sung * each) return new Out(tune.get(sung++), stepped, false, false, false, false);
            if (sung < notes || time < (notes - 1) * each + LAST + 0.2) return stepped < 0 ? Out.NOTHING : Out.step(stepped);
            state = State.HIS;
            heard = true;
            time = 0;
            return new Out(-1, stepped, false, false, false, true);
        }
        if (round && state == State.HIS) time = 0;          // he has not left it since: it does not begin again by itself
        if (state != State.HIS || stepped < 0) return stepped < 0 ? Out.NOTHING : Out.step(stepped);
        if (walked > 0 && tune.get(walked - 1) == stepped) return Out.step(stepped);        // off it and on again: that one he has had
        boolean right = tune.get(walked) == stepped;
        if (right) walked++;
        boolean whole = right && walked == notes;
        if (whole) state = State.REST;
        return new Out(-1, stepped, right, !right, whole, false);
    }
}
