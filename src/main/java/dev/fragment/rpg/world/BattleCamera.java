package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.AttachedToType;
import com.hypixel.hytale.protocol.ClientCameraView;
import com.hypixel.hytale.protocol.Direction;
import com.hypixel.hytale.protocol.MouseInputTargetType;
import com.hypixel.hytale.protocol.MouseInputType;
import com.hypixel.hytale.protocol.MovementForceRotationType;
import com.hypixel.hytale.protocol.Position;
import com.hypixel.hytale.protocol.PositionDistanceOffsetType;
import com.hypixel.hytale.protocol.PositionType;
import com.hypixel.hytale.protocol.RotationType;
import com.hypixel.hytale.protocol.ServerCameraSettings;
import com.hypixel.hytale.protocol.packets.camera.SetServerCamera;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import org.joml.Vector3d;

/**
 * The battle camera: one server camera for the whole fight, with the cursor shown so the player clicks the units in
 * the world. A shot is where the camera sits and what it looks at; moving to a new shot glides there (Hytale's lerp
 * speeds). A shake is camera updates a tick apart, as the forge does it: Hytale's own camera shakes move only the
 * first-person layer, not a server camera. The forge's ForgeCamera, aimed from a point at a point.
 *
 * <p>A glide is the client's: it covers a share of what is left of the way, the packet's lerp speed, every sixtieth
 * of a second (measured Dec 5 in a recording: at 0.12 the step shrinks to 0.77 of itself from one frame of 30 a
 * second to the next, which is 0.88 squared). The camera keeps where the client's picture is by that law
 * ({@link #shown}), because a shake has to start from there: a hit that lands while a glide is still on its way
 * (a bolt's hit, 0.16 s after the camera set off for its target) used to throw the view from the glide's end, at the
 * shake's own speed, and so snapped the rest of the glide in one frame (65 px of 2480 at a Frost Bolt) and lost most
 * of its dip in it. Now a shake rides on the glide: every tick it sends where the glide has got to, thrown by the
 * beat's dip and roll, and when it is over the glide goes on from there.
 *
 * <p>The glide stops when time stops for the player (a hit's stop: measured Dec 5, check 18 stop: a camera thrown a
 * tick before a stop stayed where it was until time ran again, and the throws sent meanwhile were lost). So the
 * camera keeps a clock of its own that stands still through a stop ({@link #pause}, {@link #resume}): where the
 * picture is, and which beat a shake is on, are counted on it. A shake's swings then come after the stop, not in it.
 * While time runs slowly (a boss's fall) that clock runs as slowly ({@link #pace}).
 */
final class BattleCamera {
    private final PlayerRef player;
    private Vector3d eye, at;
    private float lerp;
    /** The lens: ServerCameraSettings.baseFov, in degrees; null leaves the client's own. What the number measures is check 10's question. */
    private Float fov;
    /** The player's own hero holds a weapon (world/Hands): the picture shows what is in their hand. */
    boolean armed;
    /** Where the shot's glide ends, and where the client's picture is by now: x, y, z, yaw, pitch. */
    private final double[] goal = new double[5], shown = new double[5];
    private long shownAt = -1;
    /** The camera's own clock: what it showed at the world's time since, and how fast it runs on from there. */
    private double told, rate = 1;
    private long since;

    BattleCamera(PlayerRef player) {
        this.player = player;
    }

    /** Sets the lens for every shot from now on (null: the client's own field of view). */
    void lens(Float degrees) {
        fov = degrees;
    }

    Float lens() {
        return fov;
    }

    /** The lens on its way: from, to, since when, how long. Between a player's own eyes and a shot the two lie far apart, and a jump of it reads as a cut. */
    private float lensFrom, lensTo;
    private long lensStart = -1;
    private int lensMs;

    /** The lens goes from what it is to degrees over ms, with whatever glide is on its way. */
    void lens(float degrees, int ms) {
        if (fov == null || ms <= 0) {
            fov = degrees;
            return;
        }
        lensFrom = fov;
        lensTo = degrees;
        lensMs = ms;
        lensStart = clock(System.currentTimeMillis());
    }

    private void lensTick(long now) {
        if (lensStart < 0 || shownAt < 0) return;
        double p = Math.max(0, Math.min(1, (now - lensStart) / (double) lensMs));
        p = 1 - (1 - p) * (1 - p);
        fov = (float) (lensFrom + (lensTo - lensFrom) * p);
        if (p >= 1) lensStart = -1;
        if (shakeStart < 0) send(goal, lerp, 0, 0);
    }

    /** Time stops for the player: the client's glide stands still, and so does this camera's clock. */
    void pause(long now) {
        pace(now, 0);
    }

    /** Time runs again. */
    void resume(long now) {
        pace(now, 1);
    }

    /** Time runs at this speed for the player from now on: the client's glide with it, and so this camera's clock (0: a stop, 1: as the world's). */
    void pace(long now, double speed) {
        told += Math.max(0, now - since) * rate;
        since = Math.max(since, now);
        rate = speed;
    }

    /** The camera's own time: the world's, less the stops and what a slow moment held back. */
    long clock(long now) {
        return Math.round(told + Math.max(0, now - since) * rate);
    }

    /** Glide to a shot: sit at eye, look at at. */
    void shot(Vector3d eye, Vector3d at, float lerp) {
        long now = clock(System.currentTimeMillis());
        advance(now);
        this.eye = new Vector3d(eye);
        this.at = new Vector3d(at);
        this.lerp = lerp;
        pose(eye, at, goal);
        if (shownAt < 0 || lerp >= 1f) System.arraycopy(goal, 0, shown, 0, 5);
        shownAt = now;
        // a shake in progress keeps the camera: its next tick sends the new glide's place, thrown as the beat says
        if (shakeStart < 0) send(goal, lerp, 0, 0);
    }

    /**
     * Cuts to a shot: at speed 1 nothing is left of the way after the first frame, and the lens is taken at once (checks 10 and 18 set their still
     * cameras so). From a player's own eyes, and back into them, it is the only way that does not lead through their head.
     */
    void cut(Vector3d eye, Vector3d at, float degrees) {
        lensStart = -1;
        fov = degrees;
        shot(eye, at, 1f);
    }

    Vector3d eye() {
        return eye == null ? null : new Vector3d(eye);
    }

    /**
     * Where the client's picture is now, by the glide's law: {x, y, z, yaw, pitch} (pose's), or null before the first
     * shot. A shake's throw is left out: it lasts a few ticks, and a click is read against the shot.
     */
    double[] picture(long now) {
        if (shownAt < 0) return null;
        advance(clock(now));
        return shown.clone();
    }

    Vector3d at() {
        return at == null ? null : new Vector3d(at);
    }

    /** A pose from where the camera sits and what it looks at: x, y, z, yaw, pitch. */
    static void pose(Vector3d from, Vector3d to, double[] out) {
        double dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
        double h = Math.hypot(dx, dz);
        out[0] = from.x;
        out[1] = from.y;
        out[2] = from.z;
        out[3] = h < 1e-6 ? 0 : Math.atan2(-dx, -dz);
        out[4] = Math.atan2(dy, Math.max(h, 1e-6));
    }

    /**
     * Where a glide has got to: of what was left of the way, the share the client's law leaves after ms at this lerp
     * speed ((1 - speed) to the power of the sixtieths of a second gone by). The yaw goes the short way round.
     */
    static void glide(double[] shown, double[] goal, float speed, long ms) {
        double left = speed >= 1f ? 0 : speed <= 0f ? 1 : Math.pow(1 - speed, Math.max(0, ms) * 60 / 1000.0);
        for (int i = 0; i < 5; i++) {
            double d = goal[i] - shown[i];
            if (i == 3) d = Math.atan2(Math.sin(d), Math.cos(d));
            shown[i] = goal[i] - d * left;
        }
    }

    private void advance(long now) {
        if (shownAt < 0) return;
        glide(shown, goal, lerp, now - shownAt);
        shownAt = now;
    }

    /** How long one beat of a shake is, ms: two ticks. Shorter, and the client's glide cancels a throw with the next (check 18, Dec 5). */
    static final int BEAT_MS = 66;
    /** A shake's beats: the first throw, and each throw back smaller. */
    private static final double[] BEATS = {1.0, -0.55, 0.3, -0.16, 0.08};
    /** How fast the client takes a beat's throw (0.7 covers nine tenths of it in a thirtieth of a second), and how long the view takes to come level after the last. */
    private static final float THROW = 0.7f;
    private static final int LEVEL_MS = 66;
    private long shakeStart = -1;
    private int shakeBeats;
    private double shakeK, shakeRoll;

    /**
     * The view is thrown and settles: it dips and rolls, swings back and forth for as many beats as asked, each
     * smaller, then comes level. One beat is the jolt every hit had until 0.1.21; a heavier hit is thrown harder and
     * swings longer. All of it is camera moves: the game's own shakes, sent by packet at any strength, leave a
     * server camera's picture still (check 18). The shake rides on whatever glide is on its way (the class's comment).
     * strength 1 dips the view by 1.7 degrees times scale (16 px on a 1440 px picture at the fight's lens, measured).
     */
    void shake(double strength, double scale, int beats) {
        if (eye == null) return;
        shakeK = Math.max(0, Math.min(3, strength)) * scale;
        shakeRoll = (Math.random() < 0.5 ? -1 : 1) * (0.35 + 0.35 * shakeK);
        shakeBeats = Math.max(1, Math.min(BEATS.length, beats));
        long now = System.currentTimeMillis();
        shakeStart = clock(now);
        tick(now);
    }

    /** How many beats a shake of this length has. */
    static int beats(int ms) {
        return Math.max(1, Math.round(ms / (float) BEAT_MS));
    }

    void tick(long world) {
        lensTick(clock(world));
        if (shakeStart < 0 || eye == null) return;
        long now = clock(world);
        advance(now);
        long gone = now - shakeStart;
        int beat = (int) (gone / BEAT_MS);
        if (beat < shakeBeats) {
            send(shown, THROW, 1.7 * shakeK * BEATS[beat], shakeRoll * BEATS[beat]);
        } else if (gone < (long) shakeBeats * BEAT_MS + LEVEL_MS) {
            send(shown, THROW, 0, 0);               // level again, quickly, where the glide has got to
        } else {
            shakeStart = -1;
            send(goal, lerp, 0, 0);                 // and the glide goes on by itself
        }
    }

    /**
     * Put the camera at once a little in front of the player's eyes, looking the way they look, so that the glide to the
     * first shot does not start inside their own head (the forge's launch).
     */
    void launch(Vector3d eyes, double yaw) {
        double fx = -Math.sin(yaw), fz = -Math.cos(yaw);
        Vector3d from = new Vector3d(eyes.x + fx * 0.7, eyes.y, eyes.z + fz * 0.7);
        pose(from, new Vector3d(from.x + fx, from.y, from.z + fz), goal);
        System.arraycopy(goal, 0, shown, 0, 5);
        shownAt = clock(System.currentTimeMillis());
        lerp = 1f;
        send(goal, 1f, 0, 0);
    }

    /** A player's camera is the game's own again, whoever held it. */
    static void free(PlayerRef player) {
        player.getPacketHandler().writeNoCache(new SetServerCamera(ClientCameraView.Custom, false, null));
    }

    /** Back to Hytale's own camera. */
    void reset() {
        free(player);
        eye = null;
        shownAt = -1;
        shakeStart = -1;
        pace(System.currentTimeMillis(), 1);
        lensStart = -1;
    }

    /** A pose (x, y, z, yaw, pitch), with the view dipped and rolled by so many degrees, taken by the client at this lerp speed. */
    private void send(double[] p, float speed, double dipDeg, double rollDeg) {
        ServerCameraSettings c = new ServerCameraSettings();
        c.positionLerpSpeed = speed;
        c.rotationLerpSpeed = speed;
        c.isFirstPerson = false;
        c.hideHeldItem = !armed;
        c.displayCursor = true;
        c.sendMouseMotion = true;
        c.displayReticle = false;
        c.attachedToType = AttachedToType.None;
        c.positionDistanceOffsetType = PositionDistanceOffsetType.None;
        c.positionType = PositionType.Custom;
        c.position = new Position(p[0], p[1], p[2]);
        c.rotationType = RotationType.Custom;
        c.rotation = new Direction((float) p[3], (float) (p[4] - Math.toRadians(dipDeg)), (float) Math.toRadians(rollDeg));
        c.movementForceRotationType = MovementForceRotationType.Custom;
        c.movementForceRotation = new Direction((float) p[3], 0f, 0f);
        c.mouseInputType = MouseInputType.LookAtTarget;
        c.mouseInputTargetType = MouseInputTargetType.Any;
        if (fov != null) c.baseFov = fov;
        // canMoveType is left at its default: a camera not attached to the player holds them still (ForgeCamera's note),
        // which is what a fight wants
        player.getPacketHandler().writeNoCache(new SetServerCamera(ClientCameraView.Custom, true, c));
    }
}
