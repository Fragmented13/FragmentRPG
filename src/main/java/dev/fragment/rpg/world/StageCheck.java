package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Motes;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.Wear;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * /rpg check 23 ground [word]: the stage's parts one after another without a fight, through the fight's own eye, each with its
 * name over the creature it is shown at. ground: what the ground can be shown as (ground.json), at a wolf's feet, before it
 * and between it and the player; with a word, that one alone, three times. A look with rows loses them one by one.
 *
 * <p>/rpg check 23 worn [word]: what a body can wear (worn.json), on the wolf and on an archer that stands beside it: each comes,
 * is worn, is counted up if it has a count, and goes; the wolf takes a step to the side in the middle of it, and what it wears
 * goes with it.
 *
 * <p>/rpg check 23 mote [word]: what flies from body to body (motes.json): four of each from the wolf to you, then four back.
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
            case "worn" -> worn(r, unit, feet, word);
            case "mote", "motes" -> motes(r, unit, its, mine, word);
            default -> "Check 23 shows: ground [word], worn [word], mote [word].";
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

    // ---- what a body wears

    /** A creature of a check as a body to dress. */
    private record Dressed(Vector3d feet, Stage.Size box, String name, Ref<EntityStore> ref) implements WornCue.Body {
        @Override
        public boolean enemy() {
            return true;
        }

        @Override
        public boolean there() {
            return ref.isValid();
        }
    }

    private static String worn(Checks.Run r, Ref<EntityStore> wolf, Vector3d feet, String word) {
        Look look = RpgPlugin.get().look();
        Wear state = Wear.load(false);
        if (word != null && !state.looks().containsKey(word)) return "A body can wear: " + String.join(", ", state.looks().keySet()) + ".";
        Look.UnitLook archer = look.unit("Skeleton Archer");
        Vector3d beside = Checks.front(r, 7, 2.6);
        Ref<EntityStore> second = Checks.spawn(r, archer.role(), beside, r.arena.enemyYaw, null);
        if (second == null) return "Could not bring in an archer.";
        List<Wear.Look> shown = new ArrayList<>();
        if (word == null) shown.addAll(state.looks().values());
        else for (int i = 0; i < 3; i++) shown.add(state.looks().get(word));
        WornCue worn = new WornCue(state, r::store, () -> r.arena, () -> r.eye, look.hit());
        Dressed one = new Dressed(new Vector3d(feet), look.unit("Wolf").box().scaled(Lineup.scale(r.store(), wolf)), "Wolf", wolf);
        Dressed two = new Dressed(new Vector3d(beside), archer.box().scaled(Lineup.scale(r.store(), second)), "Skeleton Archer", second);
        for (Dressed d : List.of(one, two)) worn.dress(d, d);
        long[] step = {-1};
        r.everyTick = () -> {
            long now = System.currentTimeMillis();
            if (step[0] >= 0) {                     // half a block aside and back, in 0.6 s: what it wears goes with it
                double p = Math.min(1, (now - step[0]) / 600.0), w = p >= 1 ? 0 : 0.6 * Math.sin(Math.PI * p);
                one.feet().set(feet.x + r.arena.fx * w, feet.y, feet.z + r.arena.fz * w);
                TransformComponent tc = wolf.isValid() ? r.store().getComponent(wolf, TransformComponent.getComponentType()) : null;
                if (tc != null) tc.setPosition(new Vector3d(one.feet()));
                if (p >= 1) step[0] = -1;
            }
            worn.run(now);
        };
        r.end = worn::drop;
        long t = 1200;
        for (Wear.Look l : shown) {
            int counts = Math.max(1, l.steps());
            boolean down = l.word().equals("target");       // its rings are shot away; everything else adds up
            r.after(t, () -> {
                Checks.label(r, wolf, l.word());
                for (Dressed d : List.of(one, two)) state.on(d, "check", l.word(), down ? counts : 1, System.currentTimeMillis());
                Checks.log(N, "worn %s: %s, at the %s", l.word(), l.model(one.box()), l.at());
            });
            for (int i = 2; i <= counts; i++) {
                int count = down ? counts + 1 - i : i;
                r.after(t + 700 + 420L * (i - 2), () -> {
                    for (Dressed d : List.of(one, two)) state.count(d, "check", count, System.currentTimeMillis());
                });
            }
            long stands = 2600 + 420L * (counts - 1);
            r.after(t + 1500, () -> step[0] = System.currentTimeMillis());
            r.after(t + stands, () -> {
                for (Dressed d : List.of(one, two)) state.off(d, "check", System.currentTimeMillis());
            });
            t += stands + 600;
        }
        r.until = t + 600;
        Checks.ask(r, (word != null ? word + ", three times" : shown.size() + " things a body can wear, one after another") + ", on the wolf and on the archer (" + t / 1000
                + " s). Is each told by its shape, does it sit on the body and go with it, and is it calm enough to look at for a whole round?");
        return null;
    }

    // ---- what flies from body to body

    private static String motes(Checks.Run r, Ref<EntityStore> wolf, Stage.Seat its, Stage.Seat mine, String word) {
        Look look = RpgPlugin.get().look();
        Motes state = Motes.load();
        if (word != null && !state.looks().containsKey(word)) return "What flies: " + String.join(", ", state.looks().keySet()) + ".";
        MoteCue motes = new MoteCue(state, r::store, () -> r.arena, () -> r.eye, who -> {
            Stage.Seat s = (Stage.Seat) who;
            return new double[]{Grounds.Foot.of(s).f(), s.r(), Stage.want(s.size(), look.hit())};
        });
        r.everyTick = () -> motes.run(System.currentTimeMillis());
        r.end = motes::drop;
        List<Motes.Look> shown = new ArrayList<>();
        if (word == null) shown.addAll(state.looks().values());
        else for (int i = 0; i < 3; i++) shown.add(state.looks().get(word));
        long t = 1200;
        for (Motes.Look l : shown) {
            int[] landed = {0};
            long back = state.last(l.word(), 4, 0) + 500L;
            r.after(t, () -> {
                Checks.label(r, wolf, l.word());
                state.send(l.word(), its, mine, 4, 0, System.currentTimeMillis(), () -> landed[0]++);
            });
            r.after(t + back, () -> state.send(l.word(), mine, its, 4, 0, System.currentTimeMillis(), () -> landed[0]++));
            r.after(t + 2 * back, () -> Checks.log(N, "mote %s: %d of 8 landed", l.word(), landed[0]));
            t += 2 * back + 100;
        }
        r.until = t + 400;
        Checks.ask(r, (word != null ? word + ", three times" : shown.size() + " small things") + ", four from the wolf to you and four back (" + t / 1000 + " s). Is each told by what it is, "
                + "and can you follow it from the one body to the other?");
        return null;
    }
}
