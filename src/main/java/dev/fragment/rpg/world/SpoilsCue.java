package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.stage.Pieces;
import dev.fragment.rpg.stage.Spoils;
import org.joml.Vector3d;

import java.util.List;
import java.util.function.IntFunction;

/**
 * What a won fight gave, seen (stage.Spoils): coins, a loaf, a flask, a die, a find burst up where the last of the enemies lay and fly to the band, while the player
 * already walks. Nothing hangs on it: the rules have given it all.
 */
final class SpoilsCue implements Runner {
    private final Store<EntityStore> store;
    private final List<Spoils.Bit> all;
    private final Vector3d from;
    private final IntFunction<Vector3d> to;
    private final long start;
    private final PieceCue[] stood;
    /** Told once for each that has reached somebody, and which of them it is. */
    private final java.util.function.ObjIntConsumer<Spoils.Bit> lands;
    private final boolean[] landed;

    SpoilsCue(Store<EntityStore> store, List<Spoils.Bit> all, Vector3d from, IntFunction<Vector3d> to, java.util.function.ObjIntConsumer<Spoils.Bit> lands, long now) {
        this.store = store;
        this.all = all;
        this.from = new Vector3d(from);
        this.to = to;
        this.lands = lands;
        this.start = now;
        this.stood = new PieceCue[all.size()];
        this.landed = new boolean[all.size()];
    }

    /** What of a fight's changes is something to see: gold, food, potions, dice, a find; find: whether something was found besides. */
    static List<Spoils.Bit> of(Journey.Told t, boolean find, int band) {
        int gold = 0, food = 0, potions = 0, dice = 0;
        for (Journey.Change c : t.changes()) {
            int more = c.to() - c.from();
            if (c.seat() >= 0 || more <= 0) continue;
            switch (c.what()) {
                case GOLD -> gold += more;
                case FOOD -> food += more;
                case POTIONS -> potions += more;
                case DICE, REDRAWS -> dice += more;
                default -> { }
            }
        }
        return Spoils.of(gold, food, potions, dice, find, band);
    }

    @Override
    public boolean run(long now) {
        long age = now - start;
        boolean more = false;
        for (int i = 0; i < stood.length; i++) {
            Spoils.Bit b = all.get(i);
            if (b.over(age)) {
                if (stood[i] != null) stood[i].drop();
                stood[i] = null;
                continue;
            }
            more = true;
            Vector3d chest = to.apply(b.to());
            double[] p = b.at(age, new double[]{from.x, from.y + 0.25, from.z}, new double[]{chest.x, chest.y + 1.05, chest.z});
            if (p == null) continue;
            Vector3d at = new Vector3d(p[0], p[1], p[2]);
            if (stood[i] == null && !landed[i]) stood[i] = PieceCue.stand(store, b.piece(), at, i * 0.7f, 1, 60_000, false, now);
            if (stood[i] == null) continue;
            if (b.landed(age) && !landed[i]) {
                landed[i] = true;
                stood[i].goes(now);
                if (lands != null) lands.accept(b, i);
            }
            stood[i].moves(at, Float.NaN);
            if (!stood[i].run(now)) stood[i] = null;
        }
        return more;
    }

    @Override
    public void drop() {
        for (int i = 0; i < stood.length; i++) {
            if (stood[i] != null) stood[i].drop();
            stood[i] = null;
        }
    }

    /** Whether the pack has what this shows. */
    static boolean there() {
        return Pieces.defaults().look("Loot_Coin") != null;
    }
}
