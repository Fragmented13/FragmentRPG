package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import dev.fragment.rpg.stage.Cue;
import org.joml.Vector3d;

/**
 * MOVE cues: the fight moves its held NPCs itself, a little every tick, as the lane engine moves its zombies. A dash
 * crosses to a step before the target, home goes back to the seat, a knock-back and a sidestep go out and come back. The
 * player's own character is not moved (P2 leaves that to check 3).
 */
final class MoveCue {
    private MoveCue() { }

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        if (u == null || !u.live()) return;
        if (u.player) {
            Quiet.note("the player's character is not moved: " + c.what);
            return;
        }
        int ms = Math.max(1, c.lasts);
        Vector3d from = new Vector3d(u.pos);
        switch (c.what) {
            case "dash" -> {
                BattleUnit t = b.of(c.other);
                if (t == null) return;
                Vector3d to = new Vector3d(t.pos);
                Vector3d back = new Vector3d(from).sub(to);
                back.y = 0;
                double len = back.length();
                if (len > 1e-6) to.add(back.mul(Math.min(len, b.look.num("dashStop", 1.3)) / len));
                b.runners.add(new Slide(b, u, from, to, now, ms, false));
            }
            case "home" -> b.runners.add(new Slide(b, u, from, new Vector3d(u.seat), now, ms, false));
            case "knockback" -> {
                double d = b.look.num("knockback", 0.55);
                double s = u.unit.side == 0 ? -1 : 1;           // the party is knocked back toward its own side
                Vector3d to = new Vector3d(u.seat).add(b.arena.fx * d * s, 0, b.arena.fz * d * s);
                b.runners.add(new Slide(b, u, new Vector3d(u.seat), to, now, ms, true));
            }
            case "sidestep" -> {
                double d = b.look.num("sidestep", 0.6);
                Vector3d to = new Vector3d(u.seat).add(b.arena.rx * d, 0, b.arena.rz * d);
                b.runners.add(new Slide(b, u, new Vector3d(u.seat), to, now, ms, true));
            }
            default -> Quiet.note("a move cue with no move: " + c.what);
        }
    }

    /** Moves a unit from one point to another over a time, eased; out and back for a knock-back. */
    record Slide(Battle b, BattleUnit u, Vector3d from, Vector3d to, long start, int ms, boolean outAndBack) implements Runner {
        @Override
        public boolean run(long now) {
            if (!u.live()) return false;
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            double w = outAndBack ? Math.sin(Math.PI * p) : 1 - (1 - p) * (1 - p);
            u.pos.set(from).lerp(to, w);
            if (outAndBack && p >= 1) u.pos.set(from);
            TransformComponent tc = b.store().getComponent(u.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(new Vector3d(u.pos));
            return p < 1;
        }
    }
}
