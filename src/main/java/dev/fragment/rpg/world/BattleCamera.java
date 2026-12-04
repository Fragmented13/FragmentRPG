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
 * speeds). A jolt is two updates a tick apart, as the forge does it: Hytale's own camera shakes move only the
 * first-person layer, not a server camera. The forge's ForgeCamera, aimed from a point at a point.
 */
final class BattleCamera {
    private final PlayerRef player;
    private Vector3d eye, at;
    private float lerp;
    private long settleAt = -1;
    /** The lens: ServerCameraSettings.baseFov, in degrees; null leaves the client's own. What the number measures is check 10's question. */
    private Float fov;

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

    /** Glide to a shot: sit at eye, look at at. */
    void shot(Vector3d eye, Vector3d at, float lerp) {
        this.eye = new Vector3d(eye);
        this.at = new Vector3d(at);
        this.lerp = lerp;
        send(eye, at, lerp, 0, 0);
    }

    Vector3d eye() {
        return eye == null ? null : new Vector3d(eye);
    }

    Vector3d at() {
        return at == null ? null : new Vector3d(at);
    }

    /** The view dips and rolls, then settles back a tick later ({@link #tick}). strength 1 for a hit, more for a crit or a kill. */
    void jolt(double strength, double scale) {
        if (eye == null) return;
        double k = Math.max(0, Math.min(2.5, strength)) * scale;
        double roll = (Math.random() < 0.5 ? -1 : 1) * (0.35 + 0.35 * k);
        send(eye, at, 0.7f, 1.7 * k, roll);
        settleAt = System.currentTimeMillis() + 60;
    }

    void tick(long now) {
        if (settleAt > 0 && now >= settleAt) {
            settleAt = -1;
            send(eye, at, Math.max(lerp, 0.3f), 0, 0);
        }
    }

    /**
     * Put the camera at once a little in front of the player's eyes, looking the way they look, so that the glide to the
     * first shot does not start inside their own head (the forge's launch).
     */
    void launch(Vector3d eyes, double yaw) {
        double fx = -Math.sin(yaw), fz = -Math.cos(yaw);
        Vector3d from = new Vector3d(eyes.x + fx * 0.7, eyes.y, eyes.z + fz * 0.7);
        send(from, new Vector3d(from.x + fx, from.y, from.z + fz), 1f, 0, 0);
    }

    /** Back to Hytale's own camera. */
    void reset() {
        player.getPacketHandler().writeNoCache(new SetServerCamera(ClientCameraView.Custom, false, null));
        eye = null;
    }

    private void send(Vector3d from, Vector3d to, float speed, double dipDeg, double rollDeg) {
        double dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
        double h = Math.hypot(dx, dz);
        double yaw = h < 1e-6 ? 0 : Math.atan2(-dx, -dz);
        double pitch = Math.atan2(dy, Math.max(h, 1e-6)) - Math.toRadians(dipDeg);
        ServerCameraSettings c = new ServerCameraSettings();
        c.positionLerpSpeed = speed;
        c.rotationLerpSpeed = speed;
        c.isFirstPerson = false;
        c.hideHeldItem = true;
        c.displayCursor = true;
        c.sendMouseMotion = true;
        c.displayReticle = false;
        c.attachedToType = AttachedToType.None;
        c.positionDistanceOffsetType = PositionDistanceOffsetType.None;
        c.positionType = PositionType.Custom;
        c.position = new Position(from.x, from.y, from.z);
        c.rotationType = RotationType.Custom;
        c.rotation = new Direction((float) yaw, (float) pitch, (float) Math.toRadians(rollDeg));
        c.movementForceRotationType = MovementForceRotationType.Custom;
        c.movementForceRotation = new Direction((float) yaw, 0f, 0f);
        c.mouseInputType = MouseInputType.LookAtTarget;
        c.mouseInputTargetType = MouseInputTargetType.Any;
        if (fov != null) c.baseFov = fov;
        // canMoveType is left at its default: a camera not attached to the player holds them still (ForgeCamera's note),
        // which is what a fight wants
        player.getPacketHandler().writeNoCache(new SetServerCamera(ClientCameraView.Custom, true, c));
    }
}
