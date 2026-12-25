package dev.fragment.rpg.foot;

/**
 * Room before his eyes: one of the band who stands right before him steps aside, out of the middle of what he sees, and comes back
 * once it is free. A back and a name that fill the screen are no company (Angel's play of Dec 23: he turned round and stood face
 * to face with the Healer, and walked up to the Tank until there was nothing but his hair). One of these for each who follows.
 */
public final class Room {
    /** So near before him, and so near the line he looks along, somebody is in his way; so long, s, before they notice. */
    public static final double NEAR = 3.4, WIDE = 1.2, NOTICE = 0.2;
    /** Nearer than this nobody stands in what he sees at all: a back at arm's length fills a side of it (his game, Dec 24: at a fork, and after a pick). */
    public static final double CLOSE = 2.3;
    /** So far to the side of that line they go; so long, s, their own place has to be free before they come back to it; and so long until they step aside again. */
    public static final double ASIDE = 2.4, FREE = 0.7, AGAIN = 1.1;

    /** Whether somebody can stand at a point of the ground. */
    public interface Ground {
        boolean stands(double x, double z);
    }

    /** Where neither side has room (a road cut into the ground, his game, Dec 24: two of them filled half of what he saw), they go behind him: so far, each a step farther than the one before. */
    static final double BEHIND = 1.9, EACH = 0.9;

    private final int nth;
    private double before, free, since = AGAIN;
    private boolean aside;
    private double x, z;

    public Room() {
        this(0);
    }

    /** nth: which of the band this one is. */
    public Room(int nth) {
        this.nth = nth;
    }

    /** Whether a point is in the way of who looks from (mx, mz) along (lx, lz), a vector of length one. */
    static boolean inWay(double mx, double mz, double lx, double lz, double x, double z) {
        double along = (x - mx) * lx + (z - mz) * lz, side = (z - mz) * lx - (x - mx) * lz;
        if (along > -0.3 && along < NEAR && Math.abs(side) < WIDE) return true;
        // so close at his side that a shoulder is a third of the picture: anywhere he sees (about 60 degrees to either side)
        return along > 0.55 * Math.abs(side) && along * along + side * side < CLOSE * CLOSE;
    }

    /**
     * One tick of dt seconds. He is at (mx, mz) and looks along (lx, lz); the one who follows stands at (hx, hz) and would go to (tx, tz).
     * Where it goes now: null for where it would.
     */
    public double[] tick(double dt, double mx, double mz, double lx, double lz, double hx, double hz, double tx, double tz, Ground g) {
        since += dt;
        before = inWay(mx, mz, lx, lz, hx, hz) ? before + dt : 0;
        free = inWay(mx, mz, lx, lz, tx, tz) ? 0 : free + dt;
        if (before >= NOTICE && since >= AGAIN) {
            double along = Math.max(1.2, (hx - mx) * lx + (hz - mz) * lz), side = (hz - mz) * lx - (hx - mx) * lz;
            double[] ways = side >= 0 ? new double[]{1, -1} : new double[]{-1, 1};
            for (int k = 0; k < 4; k++) {
                double s = ways[k % 2], far = Math.max(ASIDE, Math.abs(side) + Trailing.SET_OUT + 0.15);       // a place less than a step away is not gone to
                double on = along;
                if (k >= 2) {
                    on = -BEHIND - EACH * nth;
                    far = 1.1;
                }
                double ax = mx + lx * on - lz * s * far, az = mz + lz * on + lx * s * far;
                if (!g.stands(ax, az)) continue;
                x = ax;
                z = az;
                aside = true;
                since = 0;
                break;
            }
        } else if (aside && free >= FREE && before == 0) {
            aside = false;
        }
        return aside ? new double[]{x, z} : null;
    }

    /** Somebody has sent it somewhere, or he was taken away: it is nobody's way any more. */
    public void clear() {
        aside = false;
        before = 0;
        since = AGAIN;
    }
}
