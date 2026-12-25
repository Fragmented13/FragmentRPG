package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.Waves;
import org.joml.Vector3d;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;

/**
 * A wave that runs along the ground (stage.Waves says which cells, where and when): each cell is stood when its row sets out, a model of
 * ours that plays its one clip from its first frame, and is taken away when that has ended. A fight that is stopped takes them all with it.
 */
final class WaveCue implements Runner {
    private record Stood(Ref<EntityStore> ref, Waves.Cell cell, long since) { }

    private final Battle b;
    private final Deque<Waves.Cell> due;
    private final List<Stood> stood = new ArrayList<>();
    /** How long time has stood still for the player since it set out, ms: what is due comes as much later. */
    private long held;

    private WaveCue(Battle b, List<Waves.Cell> cells) {
        this.b = b;
        this.due = new ArrayDeque<>(cells);
    }

    /** Sends the wave of an EFFECT travel cue that is aimed at nobody in particular; false if its move has none of ours. */
    static boolean send(Battle b, Cue c, long now) {
        List<Waves.Cell> cells = cells(b, b.playing, c, now);
        if (cells.isEmpty()) return false;
        b.runners.add(new WaveCue(b, cells));
        return true;
    }

    /** The cells of such a cue's wave as everybody stands now, the first of them at `now` or after; none if its move has no wave of ours. */
    static List<Waves.Cell> cells(Battle b, dev.fragment.rpg.stage.Segment seg, Cue c, long now) {
        BattleUnit u = b.of(c.unit);
        if (u == null || b.arena == null || u.place == null || seg == null) return List.of();
        Beat act = seg.action(c.at);
        Waves.Look look = b.waves().of(c.asset, act == null ? null : act.move, c.text);
        if (look == null) return List.of();
        List<Stage.Seat> to = new ArrayList<>();
        double clear = Double.NaN;
        int way = u.unit.side == 0 ? 1 : -1;
        List<Unit> reached = Waves.reached(seg, c);
        for (BattleUnit o : b.all()) {
            if (o.place == null || !o.live() || o.down) continue;
            if (o.unit.side != u.unit.side) {
                if (reached.isEmpty() || reached.contains(o.unit)) to.add(o.place);
            } else {
                double front = way > 0 ? o.place.f1() : o.place.f0();
                clear = Double.isNaN(clear) ? front : way > 0 ? Math.max(clear, front) : Math.min(clear, front);
            }
        }
        double[] at = b.arena.lane(u.pos);
        int first = Double.isNaN(c.from) ? c.lasts / 3 : (int) c.from, last = Double.isNaN(c.to) ? c.lasts : (int) c.to;
        return b.waves().cells(look, c.word, new double[]{at[0], at[1]}, Double.isNaN(clear) ? at[0] : clear, to, first, last, b.options.reduced, now);
    }

    /** One cell of a wave where a body stands (spores at somebody's feet). */
    static void stands(Battle b, BattleUnit u, String word, long now) {
        Waves.Look look = word == null ? null : b.waves().looks().get(word);
        if (look == null || b.arena == null || u.place == null) return;
        double[] at = b.arena.lane(u.pos);
        b.runners.add(new WaveCue(b, List.of(Waves.one(look, u.unit.side != 0, at[0], at[1], now))));
    }

    /** A fallen body goes: in its place stands what it breaks into, once. */
    static void goes(Battle b, BattleUnit u, long now) {
        if (b.arena == null || u.place == null) return;
        double[] at = b.arena.lane(u.pos);                  // where it fell, which need not be its seat
        Stage.Seat was = u.place;
        b.runners.add(new WaveCue(b, List.of(b.waves().goes(u.unit.name, new Stage.Seat(at[0], at[1], was.size(), was.enemy()), now))));
    }

    @Override
    public boolean run(long now) {
        Store<EntityStore> store = b.store();
        while (!due.isEmpty() && due.peek().at() + held <= now) {
            Waves.Cell cell = due.poll();
            Vector3d at = place(cell, cell.at());
            Ref<EntityStore> ref = WornCue.stand(store, cell.model(), Waves.CLIP, new WornCue.Placed(at, Prop.yaw(b.arena), cell.size()));
            if (ref != null) stood.add(new Stood(ref, cell, now));
        }
        for (Stood s : stood) {                             // those that go there themselves
            if (s.cell.goes() == null || !s.ref.isValid()) continue;
            TransformComponent at = store.getComponent(s.ref, TransformComponent.getComponentType());
            if (at != null) at.setPosition(place(s.cell, s.cell.at() + now - s.since));
        }
        stood.removeIf(s -> {
            if (now < s.since + s.cell.look().ms() + Prop.GONE_AFTER + held) return false;
            take(s);
            return true;
        });
        return !due.isEmpty() || !stood.isEmpty();
    }

    private Vector3d place(Waves.Cell cell, long when) {
        double[] at = cell.where(when);
        return b.arena.at(at[0], at[1], Prop.LIFT);
    }

    private void take(Stood s) {
        if (s.ref.isValid()) b.store().removeEntity(s.ref, RemoveReason.REMOVE);
    }

    @Override
    public void drop() {
        stood.forEach(this::take);
        stood.clear();
        due.clear();
    }

    @Override
    public void held(int ms) {
        held += Math.max(0, ms);
    }
}
