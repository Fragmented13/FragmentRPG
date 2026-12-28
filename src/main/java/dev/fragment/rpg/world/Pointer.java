package dev.fragment.rpg.world;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Where the pointer is on the interface. The game tells a point of its window in units: x from -1 at the left edge to +1 at the right, y from -1 at the top to +1 at the foot
 * (check 19). The interface is laid on a screen of 16 to 9, and the client keeps each part of it to its own edge or to the middle, so in a window of another shape a point has
 * another place for each of them. Angel's window is 1.722 to 1: read as 16 to 9, a click on the ninth cell was 9 units off its middle, and the cells are 60 since Dec 25.
 * <p>
 * Nobody tells the server a window's shape. But the game names the block that is under the pointer, and the server knows the eye and the lens: a shape is right if the line from the
 * eye through the point meets that block. Each block leaves a stretch of shapes, and what is common to them all is soon narrow ({@link #sees}).
 */
final class Pointer {
    private Pointer() { }

    /** The shape everything is laid for; it holds until something is known. */
    static final double USUAL = Zoom.SCREEN_W / (double) Zoom.SCREEN_H;
    /** The shapes a window can have, and how fine they are told apart. */
    private static final double LEAST = 1.2, MOST = 3.8, STEP = 0.002;
    /** How far beside a block's own cube the line may pass (its point is told in few digits, and the camera glides), blocks; how much must be known before a shape is believed. */
    private static final double SLACK = 0.03, SURE = 0.12;

    /** What is known of a player's window: its shape lies between lo and hi, and so many blocks in a row said so. */
    private record Known(double lo, double hi, int agree) { }

    /** So many blocks have to agree before a shape is believed; and only those well off the window's middle count, where a wrong shape would show. */
    private static final int AGREE = 8;
    private static final double OFF = 0.25;

    private static final Known ALL = new Known(LEAST, MOST, 0);
    private static final Map<UUID, Known> KNOWN = new ConcurrentHashMap<>();

    /** A window's shape, width over height, as far as it is known. */
    static double shape(UUID player) {
        Known k = player == null ? null : KNOWN.get(player);
        if (k == null || k.agree < AGREE || k.hi - k.lo > SURE) return USUAL;
        double mid = (k.lo + k.hi) / 2;
        return USUAL >= k.lo && USUAL <= k.hi ? USUAL : mid;
    }

    static void forget(UUID player) {
        KNOWN.remove(player);
    }

    /**
     * The point x, y of the window lies on the block whose corner is block: eye is where the camera sits and where it looks ({x, y, z, yaw, pitch}, BattleCamera.picture), lens how high its
     * picture is, degrees. Near the window's middle that says nothing and leaves everything as it was. A block that fits none of the shapes left (the camera was on its way) begins anew.
     */
    static void sees(UUID player, double x, double y, double[] eye, double lens, int[] block) {
        if (player == null || eye == null || block == null || Math.abs(x) > 1 || Math.abs(y) > 1 || Math.abs(x) < OFF) return;
        Known was = KNOWN.getOrDefault(player, ALL), now = through(x, y, eye, lens, block, was);
        if (now == null) now = through(x, y, eye, lens, block, ALL);
        if (now == null) KNOWN.remove(player);
        else KNOWN.put(player, now);
    }

    /** The shapes of these for which the line through the point meets the block; null for none. */
    private static Known through(double x, double y, double[] eye, double lens, int[] block, Known in) {
        double t = Math.tan(Math.toRadians(lens) / 2), sy = Math.sin(eye[3]), cy = Math.cos(eye[3]), sp = Math.sin(eye[4]), cp = Math.cos(eye[4]);
        double[] ahead = {-sy * cp, sp, -cy * cp}, right = {cy, 0, -sy}, up = {sy * sp, cp, cy * sp};
        double lo = Double.NaN, hi = Double.NaN;
        for (double a = in.lo; a <= in.hi + 1e-9; a += STEP) {
            double[] d = new double[3];
            for (int i = 0; i < 3; i++) d[i] = ahead[i] + right[i] * x * a * t - up[i] * y * t;
            if (!meets(eye, d, block)) continue;
            if (Double.isNaN(lo)) lo = a;
            hi = a;
        }
        return Double.isNaN(lo) ? null : new Known(lo, Math.max(hi, lo), in.agree + 1);
    }

    private static boolean meets(double[] from, double[] d, int[] block) {
        double near = 0, far = Double.MAX_VALUE;
        for (int i = 0; i < 3; i++) {
            double a = block[i] - SLACK - from[i], b = block[i] + 1 + SLACK - from[i];
            if (Math.abs(d[i]) < 1e-9) {
                if (a > 0 || b < 0) return false;
                continue;
            }
            double p = a / d[i], q = b / d[i];
            near = Math.max(near, Math.min(p, q));
            far = Math.min(far, Math.max(p, q));
        }
        return near <= far;
    }

    /**
     * A point of the window as the interface reads it, each number from -1 to +1 on a screen of 16 to 9: {x for what hangs on the middle (and for the world's picture), y, x for what keeps to
     * the left edge, x for what keeps to the right one}.
     */
    static float[] read(double x, double y, double shape) {
        double k = shape / USUAL;
        return new float[]{(float) (x * k), (float) y, (float) ((x + 1) * k - 1), (float) (1 - (1 - x) * k)};
    }

    /** Where such a point lies on the screen for an element that keeps to this side, in units of ours: {x, y}. */
    static double[] on(float[] point, Places.Side side) {
        float x = side == Places.Side.MIDDLE || point.length < 4 ? point[0] : point[side == Places.Side.LEFT ? 2 : 3];
        return new double[]{(x + 1) / 2 * Sight.W, (point[1] + 1) / 2 * Sight.H};
    }

    /** Whether such a point lies on an element of the markup, where the markup has it. */
    static boolean over(Kit kit, String id, float[] point) {
        double[] p = on(point, kit.places.side(id));
        return Input.in(kit.places.screen(id), p[0], p[1]);
    }
}
