package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

/**
 * Where a fighter stands on the player's picture now, in the interface's units: the camera's pose (BattleCamera.picture) and
 * the unit's box at its seat (lying, if it is down), as Stage sees them. What a click is read against, and what the marks and
 * the numbers over a body are laid by. The picture is taken as 1920 by 1080; a window of another shape shows the same height
 * and more or less at its sides, so what is laid by this stands in a group centred on the screen (Marks.ui, Pops.ui).
 */
final class Sight {
    static final int W = 1920, H = 1080;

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
}
