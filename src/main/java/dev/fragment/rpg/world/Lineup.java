package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * A formation laid out in the world (P3.1): the seats Stage works out for the units that are there, the arena they
 * give when the player stands in the hero's, and the overview shot that holds them all. A fight and /rpg stage both
 * stand their units by it, so what the stage shows is what a fight will look like.
 */
final class Lineup {
    /**
     * The picture a shot is fitted to. The client does not tell the server its window's shape: 1.7 to 1 is a little
     * narrower than 16 to 9 (Angel's maximized window is 2480 by 1440, 1.72 to 1), so what fits here fits there too.
     */
    static final double ASPECT = 1.7;

    final Arena arena;
    /** The party's seats and the enemies', each in the order its units were given. */
    final List<Stage.Seat> party, enemies;
    final Stage.Shot shot;
    /** The overview's eye and what it looks at, in the world. */
    final Vector3d eye, at;

    private Lineup(Arena arena, List<Stage.Seat> party, List<Stage.Seat> enemies, Stage.Shot shot) {
        this.arena = arena;
        this.party = party;
        this.enemies = enemies;
        this.shot = shot;
        this.eye = arena.at(shot.eye()[0], shot.eye()[1], shot.eye()[2]);
        this.at = arena.at(shot.at()[0], shot.at()[1], shot.at()[2]);
    }

    /**
     * Lays a formation out around a player who stands at feet facing yaw and is the party's member number hero. The
     * party stands by threat, the highest in front (the order it was given in breaks a tie); the enemies in the order
     * given. The player is not moved: the arena's middle is found from the hero's seat.
     */
    static Lineup lay(Look look, World world, Vector3d feet, double yaw, List<Stage.Size> party, List<Double> threat, int hero, List<Stage.Size> enemies) {
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < party.size(); i++) order.add(i);
        order.sort((a, b) -> Double.compare(threat.get(b), threat.get(a)));
        List<Stage.Size> front = new ArrayList<>();
        for (int i : order) front.add(party.get(i));
        Stage.Lens lens = look.lens();
        List<Stage.Seat> seats = Stage.formation(front, enemies, look.numbers(), lens);
        Stage.Seat[] mine = new Stage.Seat[party.size()];
        for (int k = 0; k < order.size(); k++) mine[order.get(k)] = seats.get(k);
        Stage.Seat h = mine[hero];
        Arena arena = Arena.forSeat(feet, yaw, look, world, h.f(), h.r());
        return new Lineup(arena, List.of(mine), new ArrayList<>(seats.subList(party.size(), seats.size())), Stage.fit(seats, lens, ASPECT));
    }

    /**
     * The overview when some of the units lie on the ground: a person who has fallen lies behind its feet, its own
     * height long (Stage.lying), and the first hero to fall on the new stage lay with its head at the picture's left
     * edge. The shot is fitted again with that room in it (Battle.reframe). Nobody lying: the overview as laid.
     */
    Stage.Shot shot(Look look, List<Stage.Seat> lying) {
        List<Stage.Seat> held = all();
        for (Stage.Seat s : lying) {
            int i = held.indexOf(s);
            if (i >= 0) held.set(i, Stage.lying(s));
        }
        return Stage.fit(held, look.lens(), ASPECT);
    }

    /** Every seat, the party's first. */
    List<Stage.Seat> all() {
        List<Stage.Seat> out = new ArrayList<>(party);
        out.addAll(enemies);
        return out;
    }

    /** The scale the game gave a spawned creature's model (a bear is 0.9 to 1.25); 1 if it cannot be read. */
    static double scale(Store<EntityStore> store, Ref<EntityStore> ref) {
        if (ref == null || !ref.isValid()) return 1;
        ModelComponent m = store.getComponent(ref, ModelComponent.getComponentType());
        if (m == null || m.getModel() == null) return 1;
        float s = m.getModel().getScale();
        return s > 0.05f && s < 20f ? s : 1;
    }
}
