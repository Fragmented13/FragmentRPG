package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.universe.world.ParticleUtil;
import dev.fragment.rpg.stage.Cue;
import org.joml.Vector3d;

/**
 * EFFECT cues: Hytale's own particle systems for now (look.json), at the unit, along a bolt's path, or rolling along the
 * side an area skill hits. Our own systems (gather, travel, land, stay) are P3's work; the roles are already the ones
 * they will play.
 */
final class EffectCue {
    private EffectCue() { }

    static void play(Battle b, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        String role = c.what;
        String key = c.text;
        switch (role) {
            case "gather" -> {
                if (u != null) particle(b, pick(b, c, "gather", key), chest(u), b.look.seconds("gather"));
            }
            case "travel" -> {
                if (u == null) return;
                BattleUnit to = b.of(c.other);
                String id = to != null ? pick(b, c, "travel", key) : pick(b, c, "ground", key);
                if (id == null) return;
                int ms = Math.max(1, c.lasts);
                if (to != null) b.runners.add(new Trail(b, id, chest(u), chest(to), now, ms, 0));
                else b.runners.add(new Wave(b, id, u.unit.side == 0, now, ms));
            }
            case "land" -> {
                if (u != null) particle(b, pick(b, c, "land", key), chest(u), 0f);
            }
            case "shield" -> {
                if (u != null) particle(b, b.look.effect("shield", null), chest(u), b.look.seconds("shield"));
            }
            case "stay-unit" -> {
                if (u != null) particle(b, b.look.effect("stay-unit", key), new Vector3d(u.pos).add(0, 0.6, 0), b.look.seconds("stay-unit"));
            }
            case "stay-ground" -> {
                if (u != null) particle(b, b.look.effect("stay-ground", key), new Vector3d(u.pos).add(0, 0.05, 0), b.look.seconds("stay-ground"));
            }
            default -> Quiet.note("an effect cue with no system: " + role);
        }
    }

    /** The system the cue names (actions.json's asset), or look.json's stand-in for its role and element. */
    private static String pick(Battle b, Cue c, String role, String key) {
        return c.asset != null ? c.asset : b.look.effect(role, key);
    }

    static Vector3d chest(BattleUnit u) {
        return new Vector3d(u.pos).add(0, u.player ? 1.1 : 0.9, 0);
    }

    /** One system at a point; seconds caps how long it plays (0: as authored). */
    static void particle(Battle b, String id, Vector3d at, float seconds) {
        if (id == null) return;
        try {
            ParticleUtil.spawnParticleEffect(id, at, 0f, 0f, 0f, 1f, seconds, b.store());
        } catch (RuntimeException e) {
            Quiet.once("particle " + id, e);
        }
    }

    /** A bolt: the system laid down along the path, a little further every other tick, so it reads as one thing flying. */
    record Trail(Battle b, String id, Vector3d from, Vector3d to, long start, int ms, int unused) implements Runner {
        @Override
        public boolean run(long now) {
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            particle(b, id, new Vector3d(from).lerp(to, p), 0.35f);
            return p < 1;
        }
    }

    /** An area skill's wave: the system rolls along the side it hits, front seat to back. */
    record Wave(Battle b, String id, boolean atEnemies, long start, int ms) implements Runner {
        @Override
        public boolean run(long now) {
            var seats = atEnemies ? b.arena.enemySeats : b.arena.partySeats;
            int n = Math.min(seats.size(), atEnemies ? b.foes.size() : b.party.size());
            if (n == 0) return false;
            double p = Math.max(0, Math.min(1, (now - start) / (double) ms));
            int i = Math.min(n - 1, (int) (p * n));
            particle(b, id, new Vector3d(seats.get(i)).add(0, 0.1, 0), 0.6f);
            return p < 1;
        }
    }
}
