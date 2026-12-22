package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * /rpg check 23 ground [word]: the stage's parts one after another without a fight, through the fight's own eye, each with its
 * name over the creature it is shown at. ground: what the ground can be shown as (ground.json), at a wolf's feet, before it
 * and between it and the player; with a word, that one alone, three times. A look with rows loses them one by one.
 */
final class StageCheck {
    private StageCheck() { }

    static final int N = 23;

    static String run(Checks.Run r, String arg, String more) {
        String part = arg == null ? "ground" : arg.toLowerCase(Locale.ROOT);
        String word = more == null || more.isBlank() ? null : more.trim().split("\\s+")[0].toLowerCase(Locale.ROOT);
        Look look = RpgPlugin.get().look();
        Arena a = r.arena;
        Look.UnitLook wolf = look.unit("Wolf");
        Vector3d feet = Checks.front(r, 7, 0);
        Ref<EntityStore> unit = Checks.spawn(r, wolf.role(), feet, a.enemyYaw, "check 23");
        if (unit == null) return "Could not bring in a wolf.";
        double[] at = a.lane(feet), me = a.lane(a.partySeats.get(0));
        Stage.Seat its = new Stage.Seat(at[0], at[1], wolf.box().scaled(Lineup.scale(r.store(), unit)), true);
        Stage.Seat mine = new Stage.Seat(me[0], me[1], look.player.box(), false);
        // the fight's eye: as far, as high and as steep as the two ranks are seen from
        Vector3d mid = new Vector3d(feet).add(a.partySeats.get(0)).mul(0.5).add(0, 0.7, 0);
        Vector3d eye = new Vector3d(mid).add(a.rx * 11.5, 11.5 * look.hit().slope() * 1.12, a.rz * 11.5);
        BattleCamera cam = new BattleCamera(r.player);
        cam.lens((float) look.fov());
        cam.shot(eye, mid, 1f);
        r.eye = eye;
        return switch (part) {
            case "ground" -> ground(r, unit, its, mine, word);
            default -> "Check 23 shows: ground [word].";
        };
    }

    // ---- the ground

    /** Where a check lays a look: a wall across the lane, a furrow and a crack from the player to the wolf, the rest at the wolf. */
    private static Grounds.Place place(Grounds.Look l, Stage.Seat its, Stage.Seat mine) {
        double f = Grounds.Foot.of(its).f(), between = (its.f0() + mine.f1()) / 2;
        return switch (l.shape()) {
            case "line" -> l.rows() > 0 ? Grounds.Place.line(between, its.r() - 3, between, its.r() + 3)
                    : Grounds.Place.line(mine.f1() + 1.2, mine.r(), its.f0() - 0.6, its.r());
            case "round" -> l.body() || l.rows() > 0 || l.word().equals("crater") ? Grounds.Place.spot(between, its.r()) : Grounds.Place.spot(f, its.r());
            case "ring" -> GroundCue.place("around", its, null, List.of(its), List.of(its));
            default -> Grounds.Place.spot(f, its.r());
        };
    }

    private static String ground(Checks.Run r, Ref<EntityStore> unit, Stage.Seat its, Stage.Seat mine, String word) {
        Grounds state = Grounds.load();
        if (word != null && !state.looks().containsKey(word)) return "The ground knows: " + String.join(", ", state.looks().keySet()) + ".";
        List<Grounds.Look> shown = new ArrayList<>();
        if (word == null) shown.addAll(state.looks().values());
        else for (int i = 0; i < 3; i++) shown.add(state.looks().get(word));
        GroundCue ground = new GroundCue(r.world, r.arena, state, () -> List.of(r.player));
        List<Grounds.Foot> feet = List.of(Grounds.Foot.of(its), Grounds.Foot.of(mine));
        r.everyTick = () -> ground.run(System.currentTimeMillis());
        r.end = ground::drop;
        long t = 1200;
        for (Grounds.Look l : shown) {
            int stands = l.hold() > 0 ? 1200 : 2300;
            r.after(t, () -> {
                Checks.label(r, unit, l.word());
                boolean ok = ground.lay("check", l.word(), place(l, its, mine), 0, feet, System.currentTimeMillis());
                Checks.log(N, "ground %s: %s, %d cells once it has grown", l.word(), ok ? "laid" : "NOT laid (no ground for it here)", state.at(System.currentTimeMillis() + 5000).size());
            });
            for (int left = l.rows() - 1; left >= 1; left--) {
                int rows = left;
                r.after(t + 900 + 550L * (l.rows() - 1 - left), () -> ground.rows("check", rows, System.currentTimeMillis()));
            }
            r.after(t + stands, () -> ground.lift("check", System.currentTimeMillis()));
            t += stands + (l.hold() > 0 ? 0 : 900);
        }
        r.until = t + 900;
        Checks.ask(r, shown.size() == 3 && word != null ? word + ", three times: does it grow out, stand and go back, and is the lawn as it was after it?"
                : shown.size() + " looks of the ground, one after another, each named over the wolf (" + t / 1000 + " s). Does each read as its name from here, does the wolf "
                + "stay where it stands, and is the lawn as it was after each?");
        return null;
    }
}
