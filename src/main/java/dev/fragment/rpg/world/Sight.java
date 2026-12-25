package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Crowd;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

/**
 * Where a fighter stands on the player's picture now, in the interface's units: the camera's pose (BattleCamera.picture) and
 * the unit's box at its seat (lying, if it is down), as Stage sees them. What a click is read against, and what the marks and
 * the numbers over a body are laid by. The picture is taken as one of 16 to 9; a window of another shape shows the same height
 * and more or less at its sides, so what is laid by this stands in a group centred on the screen (Marks.ui, Pops.ui). What says "of a fight" answers in
 * units of ours ({@link Zoom}), as everything of the interface is laid; what is given a seat and a shot (the tests' too) in the picture's own 1920 by 1080, as the stage counts.
 */
final class Sight {
    static final int W = Zoom.WIDE, H = Zoom.HIGH;

    private Sight() { }

    /** The camera's eye and what it looks at, in the arena's lane; null when there is no picture to read. */
    static double[][] eye(Battle b, long now) {
        if (b.arena == null || b.camera.lens() == null) return null;
        double[] pic = b.camera.picture(now);
        if (pic == null) return null;
        double yaw = pic[3], pitch = pic[4];
        Vector3d eye = new Vector3d(pic[0], pic[1], pic[2]);
        Vector3d at = new Vector3d(eye.x - Math.sin(yaw) * Math.cos(pitch), eye.y + Math.sin(pitch), eye.z - Math.cos(yaw) * Math.cos(pitch));
        double[] e = b.arena.lane(eye), a = b.arena.lane(at);
        return new double[][]{{e[0], e[1], eye.y - b.arena.middle.y}, {a[0], a[1], at.y - b.arena.middle.y}};
    }

    /** A unit's box on the picture: {left, top, right, bottom, depth}, or null if it has no place or stands behind the eye. */
    static double[] box(Battle b, BattleUnit u, double[][] eye) {
        if (eye == null || u.place == null || !u.player && !u.live()) return null;
        return Stage.onScreen(u.down ? Stage.lying(u.place) : u.place, eye[0], eye[1], b.camera.lens(), W, H);
    }

    /**
     * A unit's body on the picture as it is seen, without what stands out from it (Crowd), from a share of its height up: {left, top, right, bottom}. What hangs over a head hangs by
     * this: over a giant's box, as wide as his arms reach, it hung a head's height too high.
     */
    static double[] body(Battle b, BattleUnit u, double[][] eye, double from) {
        return box(b, u, eye) == null ? null : ours(body(u.place, new Stage.Shot(eye[0], eye[1], 1), b.camera.lens(), from));
    }

    /** Where its face is, {left, top, width, height}; null if it is not to be seen. */
    static int[] face(Battle b, BattleUnit u, double[][] eye) {
        if (box(b, u, eye) == null) return null;
        int[] f = face(u.place, new Stage.Shot(eye[0], eye[1], 1), b.camera.lens());
        double[] o = ours(new double[]{f[0], f[1], f[2], f[3]});
        return new int[]{(int) o[0], (int) o[1], (int) o[2], (int) o[3]};
    }

    /** Places in the picture's 1920 by 1080, in units of ours. */
    static double[] ours(double[] picture) {
        double[] out = new double[picture.length];
        for (int i = 0; i < out.length; i++) out[i] = picture[i] / Zoom.ALL;
        return out;
    }

    static int[] face(Stage.Seat s, Stage.Shot shot, double fov) {
        double[] f = Crowd.face(s, shot, fov);
        return new int[]{(int) f[0], (int) f[1], (int) (f[2] - f[0]), (int) (f[3] - f[1])};
    }

    static double[] body(Stage.Seat s, Stage.Shot shot, double fov, double from) {
        double[] h = Crowd.outline(s, shot, fov, from), out = {Double.MAX_VALUE, Double.MAX_VALUE, -Double.MAX_VALUE, -Double.MAX_VALUE};
        for (int k = 0; k < h.length; k += 2) {
            out[0] = Math.min(out[0], h[k]);
            out[1] = Math.min(out[1], h[k + 1]);
            out[2] = Math.max(out[2], h[k]);
            out[3] = Math.max(out[3], h[k + 1]);
        }
        return out;
    }
}
