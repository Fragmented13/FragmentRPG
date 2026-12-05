package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import dev.fragment.rpg.stage.Cue;
import org.joml.Vector3d;

/**
 * CAMERA cues: the shots of the Motion tab's Camera section, worked out from the arena. The overview sits off the
 * party's side looking across at the enemies; a push moves part of the way toward the unit acting; a pull (a Signature)
 * moves back; a follow looks at both the unit and its target, or at the side it hits when it hits everyone; a jolt
 * throws the view (a dip and a roll) and lets it swing back, harder and longer the heavier the hit.
 */
final class CameraCue {
    private CameraCue() { }

    static void play(Battle b, Cue c) {
        JsonObject cam = b.look.camera();
        float glide = cam.get("glide").getAsFloat();
        switch (c.what) {
            case "overview", "return" -> overview(b, glide);
            case "push" -> {
                BattleUnit u = b.of(c.unit);
                if (u == null) return;
                Vector3d[] o = overviewShot(b);
                Vector3d at = new Vector3d(u.pos).add(0, cam.get("followHeight").getAsDouble(), 0);
                Vector3d eye = new Vector3d(o[0]).lerp(at, cam.get("push").getAsDouble());
                b.camera.shot(eye, new Vector3d(o[1]).lerp(at, 0.5), glide);
            }
            case "pull" -> {
                Vector3d[] o = overviewShot(b);
                Vector3d eye = new Vector3d(o[0]).sub(o[1]).mul(cam.get("pull").getAsDouble()).add(o[1]);
                b.camera.shot(eye, o[1], glide);
            }
            case "follow" -> {
                BattleUnit u = b.of(c.unit);
                if (u == null) return;
                Vector3d[] o = overviewShot(b);
                Vector3d to;
                BattleUnit other = b.of(c.other);
                if (other != null) to = new Vector3d(u.pos).add(other.pos).mul(0.5);
                else to = b.arena.line(u.unit.side == 0, 3);
                to.add(0, cam.get("followHeight").getAsDouble(), 0);
                Vector3d at = new Vector3d(o[1]).lerp(to, 0.6);
                Vector3d eye = new Vector3d(o[0]).add(new Vector3d(at).sub(o[1]).mul(0.5));
                b.camera.shot(eye, at, glide);
            }
            // the Motion tab's jolt is an angle at the client's own lens: at ours it is scaled to the same share of the
            // picture; how hard and for how long is the hit's weight (the cue's to and lasts)
            case "jolt" -> b.camera.shake(Double.isNaN(c.to) ? 1.0 : c.to, cam.get("jolt").getAsDouble() * b.look.angleScale(), BattleCamera.beats(c.lasts));
            default -> Quiet.note("a camera cue with no shot: " + c.what);
        }
    }

    /** The fight's overview: the shot its formation was given when it was laid out (Stage.fit). */
    static Vector3d[] overviewShot(Battle b) {
        return new Vector3d[]{new Vector3d(b.overEye), new Vector3d(b.overAt)};
    }

    /** The engine checks' overview (P2's fixed shot, stage.json "checks"): its eye and what it looks at, for an arena. */
    static Vector3d[] overviewShot(Arena arena, Look look) {
        JsonObject o = look.checks().getAsJsonObject("overview");
        return new Vector3d[]{arena.at(o.getAsJsonObject("eye")), arena.at(o.getAsJsonObject("at"))};
    }

    static void overview(Battle b, float glide) {
        Vector3d[] o = overviewShot(b);
        b.camera.shot(o[0], o[1], glide);
    }
}
