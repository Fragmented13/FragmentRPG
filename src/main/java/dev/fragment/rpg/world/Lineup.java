package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;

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
    /** How the two ranks stand (the echelon, a line or columns): a shot fitted again is fitted the same way. */
    final Stage.Ranks ranks;
    /** The overview's eye and what it looks at, in the world. */
    final Vector3d eye, at;
    /** Stood as columns: the blocks between two rows on the party's side and on the enemies' (Stage.columns chose them); else 0. */
    double partySpread, enemySpread;
    /** Where the enemies' plates lie on the screen; null: there are none. */
    private Stage.Corner corner;

    private Lineup(Arena arena, List<Stage.Seat> party, List<Stage.Seat> enemies, Stage.Shot shot, Stage.Ranks ranks) {
        this.arena = arena;
        this.party = party;
        this.enemies = enemies;
        this.shot = shot;
        this.ranks = ranks;
        this.eye = arena.at(shot.eye()[0], shot.eye()[1], shot.eye()[2]);
        this.at = arena.at(shot.at()[0], shot.at()[1], shot.at()[2]);
    }

    /**
     * Lays a formation out around a player who stands at feet facing yaw and is the party's member number hero. The
     * party stands by threat, the highest in front (the order it was given in breaks a tie); the enemies in the order
     * given. The player is not moved: the arena's middle is found from the hero's seat.
     */
    static Lineup lay(Look look, World world, Vector3d feet, double yaw, List<Stage.Size> party, List<Double> threat, int hero, List<Stage.Size> enemies) {
        return lay(look, world, feet, yaw, party, null, threat, hero, enemies, null, Stage.Ranks.ECHELON);
    }

    /** The party by threat, the highest first (the order it was given in breaks a tie). */
    private static List<Integer> order(List<Double> threat) {
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < threat.size(); i++) order.add(i);
        order.sort((a, b) -> Double.compare(threat.get(b), threat.get(a)));
        return order;
    }

    /** All that two columns are worked out from, by value: the same question has the same answer. */
    private record Asked(List<Stage.Size> party, List<Boolean> partyBack, List<Stage.Size> enemies, List<Boolean> enemyBack, Stage.Numbers n, Stage.RankNumbers rn, Stage.Lens lens, Stage.Corner corner, double nearest) { }

    /**
     * The last formations worked out. One takes longer than a tick, and the world's thread asked for it twice at the beginning of
     * every fight on foot (Battle.lay): now it is worked out beside it while the enemies stand in sight (ahead), and asked for again it is there.
     */
    private static final Map<Asked, CompletableFuture<Stage.Columns>> KNOWN = Collections.synchronizedMap(new LinkedHashMap<>(32, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Asked, CompletableFuture<Stage.Columns>> e) {
            return size() > 24;
        }
    });

    private static Stage.Columns columns(Asked a) {
        CompletableFuture<Stage.Columns> mine = new CompletableFuture<>(), was = KNOWN.putIfAbsent(a, mine);
        if (was != null) return was.join();             // done, or nearly: whoever began it is quicker than beginning again
        try {
            mine.complete(Stage.columns(a.party, a.partyBack, a.enemies, a.enemyBack, a.n, a.rn, a.lens, ASPECT, a.corner, a.nearest));
        } catch (RuntimeException e) {
            KNOWN.remove(a);
            mine.completeExceptionally(e);
        }
        return mine.join();
    }

    /** These will meet: their formation is worked out beside the world's thread, so that it is there when the fight begins. */
    static void ahead(Look look, List<Stage.Size> party, List<Boolean> partyBack, List<Double> threat, List<Stage.Size> enemies, List<Boolean> enemyBack, Stage.Corner corner) {
        if (look.ranks() != Stage.Ranks.COLUMNS || party.isEmpty() || enemies.isEmpty()) return;
        List<Stage.Size> front = new ArrayList<>();
        List<Boolean> frontBack = new ArrayList<>();
        for (int i : order(threat)) {
            front.add(party.get(i));
            frontBack.add(partyBack.get(i));
        }
        Asked a = new Asked(List.copyOf(front), List.copyOf(frontBack), List.copyOf(enemies), List.copyOf(enemyBack), look.numbers(), look.rankNumbers(), look.lens(Stage.Ranks.COLUMNS), corner, look.nearest());
        CompletableFuture.runAsync(() -> columns(a)).whenComplete((v, ex) -> {
            if (ex != null) Quiet.once("working out a formation ahead", ex);
        });
    }

    /**
     * The same for a formation whose units have a rank (the d20 rules' front and back), stood one of the three ways
     * (Stage.Ranks): a trial behind /rpg stage. partyBack and enemyBack say of each unit whether it is of the back
     * rank; the echelon does not ask.
     */
    static Lineup lay(Look look, World world, Vector3d feet, double yaw, List<Stage.Size> party, List<Boolean> partyBack, List<Double> threat, int hero,
                      List<Stage.Size> enemies, List<Boolean> enemyBack, Stage.Ranks ranks) {
        return lay(look, world, feet, yaw, party, partyBack, threat, hero, enemies, enemyBack, ranks, null);
    }

    /** ... corner: where the enemies' plates lie on the screen (BattleHud.corner): no enemy's head is put under them; null for a picture without plates. */
    static Lineup lay(Look look, World world, Vector3d feet, double yaw, List<Stage.Size> party, List<Boolean> partyBack, List<Double> threat, int hero,
                      List<Stage.Size> enemies, List<Boolean> enemyBack, Stage.Ranks ranks, Stage.Corner corner) {
        List<Integer> order = order(threat);
        List<Stage.Size> front = new ArrayList<>();
        List<Boolean> frontBack = new ArrayList<>();
        for (int i : order) {
            front.add(party.get(i));
            frontBack.add(partyBack != null && partyBack.get(i));
        }
        Stage.Lens lens = look.lens(ranks);
        List<Stage.Seat> seats;
        Stage.Shot shot;
        double partySpread = 0, enemySpread = 0;
        if (ranks == Stage.Ranks.COLUMNS) {
            Stage.Columns c = columns(new Asked(List.copyOf(front), List.copyOf(frontBack), List.copyOf(enemies), List.copyOf(enemyBack), look.numbers(), look.rankNumbers(), lens, corner, look.nearest()));
            seats = c.seats();
            shot = overview(look, seats, corner);
            partySpread = c.partySpread();
            enemySpread = c.enemySpread();
        } else {
            seats = ranks == Stage.Ranks.ECHELON ? Stage.formation(front, enemies, look.numbers(), lens)
                    : Stage.formation(front, frontBack, enemies, enemyBack, look.numbers(), look.rankNumbers(), lens, ranks);
            shot = Stage.fit(seats, lens, ASPECT);
        }
        Stage.Seat[] mine = new Stage.Seat[party.size()];
        for (int k = 0; k < order.size(); k++) mine[order.get(k)] = seats.get(k);
        Stage.Seat h = mine[hero];
        Arena arena = Arena.forSeat(feet, yaw, look, world, h.f(), h.r());
        Lineup l = new Lineup(arena, List.of(mine), new ArrayList<>(seats.subList(party.size(), seats.size())), shot, ranks);
        l.partySpread = partySpread;
        l.enemySpread = enemySpread;
        l.corner = corner;
        return l;
    }

    /**
     * The overview when some of the units lie on the ground: a person who has fallen lies behind its feet, its own
     * height long (Stage.lying), and the first hero to fall on the new stage lay with its head at the picture's left
     * edge. The shot is fitted again with that room in it (Battle.reframe). Nobody lying: the overview as laid.
     */
    Stage.Shot shot(Look look, List<Stage.Seat> lying) {
        List<Stage.Seat> now = new ArrayList<>();
        for (Stage.Seat s : lying) now.add(Stage.lying(s));
        return shot(look, lying, now);
    }

    /** The overview when some of the units are not as they were laid: was, their seats in the formation; now, the place each has (lying, or behind the enemies). */
    Stage.Shot shot(Look look, List<Stage.Seat> was, List<Stage.Seat> now) {
        return shot(look, was, now, List.of());
    }

    /** ... with others in the picture who have no seat in the formation: a giant that has come over to the band. */
    Stage.Shot shot(Look look, List<Stage.Seat> was, List<Stage.Seat> now, List<Stage.Seat> more) {
        List<Stage.Seat> held = all();
        held.addAll(more);
        for (int k = 0; k < was.size(); k++) {
            int i = held.indexOf(was.get(k));
            if (i >= 0) held.set(i, now.get(k));
        }
        // the columns' own eye and rows (0.1.33): a fall in the first d20 fights put the camera back on the echelon's
        // low overview, the horizon in the picture (seen Dec 12)
        if (ranks == Stage.Ranks.COLUMNS) return overview(look, held, corner);
        return Stage.fit(held, look.lens(ranks), ASPECT);
    }

    /** The two columns' overview of these: as near as it holds everybody, no enemy under the plates. */
    static Stage.Shot overview(Look look, List<Stage.Seat> seats, Stage.Corner corner) {
        Stage.Lens lens = look.lens(Stage.Ranks.COLUMNS);
        return Stage.clear(Stage.fit(seats, lens, ASPECT, look.rankNumbers(), look.nearest()), seats, lens, look.rankNumbers(), corner);
    }

    /**
     * The same fight with the enemies' side stood again (0.1.34: what a splitting elite leaves joins it): the arena and
     * the party's seats as they are, the enemies' seats worked out by Stage for the enemies given, in their order, and
     * the overview fitted to everyone. Stood as columns, the side's spread is chosen again (Stage.enemiesAgain); the
     * line and the echelon lay the whole formation again with the party's sizes from its seats and keep the enemies'.
     * was: where each of them stands now, null for one that has just come in: nobody walks farther than he must. corner: where
     * the plates lie that are left of them.
     */
    Lineup again(Look look, List<Stage.Size> enemies, List<Boolean> enemyBack, List<Stage.Seat> was, Stage.Corner corner) {
        Stage.Lens lens = look.lens(ranks);
        List<Stage.Seat> theirs;
        Stage.Shot s;
        double spread = enemySpread;
        if (ranks == Stage.Ranks.COLUMNS) {
            Stage.Columns c = Stage.enemiesAgain(party, partySpread, enemies, enemyBack, was, look.numbers(), look.rankNumbers(), lens, ASPECT, corner, look.nearest());
            theirs = new ArrayList<>(c.seats().subList(party.size(), c.seats().size()));
            s = overview(look, c.seats(), corner);
            spread = c.enemySpread();
        } else {
            List<Stage.Size> ours = new ArrayList<>();
            for (Stage.Seat p : party) ours.add(p.size());
            List<Boolean> none = new ArrayList<>();
            for (int i = 0; i < ours.size(); i++) none.add(false);
            List<Stage.Seat> all = ranks == Stage.Ranks.ECHELON ? Stage.formation(ours, enemies, look.numbers(), lens)
                    : Stage.formation(ours, none, enemies, enemyBack, look.numbers(), look.rankNumbers(), lens, ranks);
            theirs = new ArrayList<>(all.subList(ours.size(), all.size()));
            List<Stage.Seat> held = new ArrayList<>(party);
            held.addAll(theirs);
            s = Stage.fit(held, lens, ASPECT);
        }
        Lineup l = new Lineup(arena, party, theirs, s, ranks);
        l.partySpread = partySpread;
        l.enemySpread = spread;
        l.corner = corner;
        return l;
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
