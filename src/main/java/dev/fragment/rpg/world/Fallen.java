package dev.fragment.rpg.world;

import dev.fragment.rpg.stage.Pieces;
import org.joml.Vector3d;

/**
 * What of a hero burns on while they lie there (Dec 24, 2026): a cut stone of their colour that turns over them, and a ring of light on the ground, so that whoever lies
 * between the enemies is found at a glance, and that they can be raised is seen. It comes when the body has reached the ground, goes up and opens as they stand up, and
 * goes with the fight. ClipCue calls it where it lays a body down and lets it rise.
 */
final class Fallen {
    private Fallen() { }

    /** How long after the fall begins it comes, ms: the body is down by then. */
    static final int AFTER = 850;
    private static final int STAYS = 1_800_000;

    static void falls(Battle b, BattleUnit u, long now) {
        if (u.unit.side != 0 || u.spark != null && u.spark.there()) return;
        String word = word(u.unit.name);
        if (word == null) return;
        b.runners.add(t -> {
            if (!u.down || !u.live()) return false;
            if (t < now + AFTER) return true;
            if (u.spark != null && u.spark.there()) return false;
            Vector3d eye = b.camera.eye() != null ? b.camera.eye() : b.overEye, at = new Vector3d(u.pos);
            u.spark = PieceCue.stand(b.store(), word, at, eye == null ? 0 : PieceCue.toward(at, eye), 1, STAYS, false, t);
            if (u.spark != null) {
                b.runners.add(u.spark);
                if (b.look.ours()) SoundCue.role(b.player, b.look, "spark", null, 1f);
            }
            return false;
        });
    }

    /** They stand up, or the fight is over and they are helped up. */
    static void rises(BattleUnit u, long now) {
        if (u.spark != null) u.spark.goes(now);
        u.spark = null;
    }

    /** The piece of whoever fell: their class's, or a warm one for a friend who has none; null: the pack has none. */
    static String word(String name) {
        Pieces p = Pieces.defaults();
        return p.look("Spark_" + name) != null ? "Spark_" + name : p.look("Spark_Warrior") != null ? "Spark_Warrior" : null;
    }
}
