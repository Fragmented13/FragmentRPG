package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Cue;

/**
 * HOLD cues: the hold on a hit. The fight waits it out in its timing (the unit answers as it ends), and since 0.1.25
 * a part of it is a real stop: for the ms the cue carries (a hit's weight: none on a light hit), a tick after the
 * hit, time stops for the player. Both units, the hit's picture and the camera's glide stand still on the player's
 * machine, and the server runs on; the hit's sound plays through (check 18 stop, Dec 5, measured frame by frame).
 *
 * <p>The tab once said a mod cannot slow the player's game, and the hold was to be drawn into our own clips. It can:
 * {@link Tempo}.
 */
final class HoldCue {
    private HoldCue() { }

    /** How near its time a step may be taken, ms: the fight's ticks do not fall on the cues' own times. */
    private static final int SLACK = 8;

    static void play(Battle b, Cue c, long now) {
        if (c.what.equals("slows")) {                      // the blow that fells a boss is seen to come
            b.runners.add(new SceneCue.Slow(b, (float) c.to, now, c.lasts));
            return;
        }
        if (Double.isNaN(c.to) || c.to < 1) return;        // a light hit, or one the next hit follows too closely
        b.runners.add(new Stop(b, now + b.actions.stopAfter, (int) Math.round(c.to)));
    }

    /**
     * One stop: it begins at its time, tells whatever is in step with the player's machine (the camera hears it from
     * Battle.slower), and gives time back when it has lasted, to whoever else has slowed it if somebody has. A fight that ends inside it gives time back at once.
     */
    static final class Stop implements Runner {
        private final Battle b;
        private final long due;
        private final int ms;
        private long began = -1;

        Stop(Battle b, long due, int ms) {
            this.b = b;
            this.due = due;
            this.ms = ms;
        }

        @Override
        public boolean run(long now) {
            if (began < 0) {
                if (now < due - SLACK) return true;
                began = now;
                if (!b.slower(this, Tempo.STOPPED, now)) return false;
                for (Runner r : b.runners) if (r != this) r.held(ms);
                return true;
            }
            if (now - began < ms - SLACK) return true;
            end(now);
            return false;
        }

        @Override
        public void drop() {
            if (began >= 0) end(System.currentTimeMillis());
        }

        private void end(long now) {
            b.faster(this, now);
        }
    }
}
