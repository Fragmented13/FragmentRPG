package dev.fragment.rpg.foot;

/**
 * What a waiting pack knows of the one who comes near: it fills while one of them may see or hear him, the faster the
 * nearer, and empties while none may. Full, they are sure. It is made easy: this is a turn-based game, not a test of
 * stealth, so eyes are short, backs are blind and there is time to stop and step back.
 */
public final class Notice {
    /** What they do (road.json's doings), and BIG: a mini-boss or a boss, which faces the road. far: how far they see ahead of them; ears: how near a walker is heard behind them. */
    public enum Doing {
        ASLEEP(0, 2.0), EATING(8.5, 2.2), SHARPENING(10, 2.4), WATCHING(14, 2.8), BIG(16, 4);

        public final double far, ears;

        Doing(double far, double ears) {
            this.far = far;
            this.ears = ears;
        }

        public static Doing of(String word) {
            if (word == null) return BIG;
            for (Doing d : values()) if (d.name().equalsIgnoreCase(word)) return d;
            return WATCHING;
        }
    }

    /** What crouching leaves of every distance, and what a sprint makes of the ears. */
    static final double CROUCH = 0.5, SPRINT = 2.6;
    /** Seconds until they are sure: seen at the edge of their sight, and right before them. */
    static final double SLOW = 4.0, QUICK = 1.4;
    /** How long a full meter takes to empty once nobody sees him. */
    static final double FORGET = 3.5;
    /** The cosine of half the angle they see: sixty degrees to either side. */
    static final double SIDE = 0.5;

    private double level;

    /**
     * How much of the meter one enemy fills in a second. dist: blocks to him; ahead: the cosine between where it looks and
     * where he is; clear: nothing solid between them; crouched, sprinting, moving: how he goes.
     */
    public static double rate(Doing doing, double dist, double ahead, boolean clear, boolean crouched, boolean sprinting, boolean moving) {
        double k = crouched ? CROUCH : 1;
        double ears = moving ? doing.ears * k * (sprinting && !crouched ? SPRINT : 1) : 0;
        double sees = doing.far * k;
        double in = -1;
        if (dist < ears) in = dist / Math.max(1e-6, ears);
        if (clear && ahead > SIDE && dist < sees) in = in < 0 ? dist / sees : Math.min(in, dist / sees);
        return in < 0 ? 0 : 1 / (QUICK + (SLOW - QUICK) * in);
    }

    /** dt seconds in which the sharpest of them filled at this rate (0: nobody sees or hears him). */
    public void tick(double rate, double dt) {
        level = rate > 0 ? Math.min(1, level + rate * dt) : Math.max(0, level - dt / FORGET);
    }

    public double level() {
        return level;
    }

    public boolean sure() {
        return level >= 1;
    }

    public void startle() {
        level = 1;
    }

    /** What stands over their heads: nothing, one to three question marks as it fills, an exclamation mark once they are sure. */
    public String sign() {
        return level >= 1 ? "!" : level > 0.66 ? "? ? ?" : level > 0.33 ? "? ?" : level > 0.04 ? "?" : "";
    }
}
