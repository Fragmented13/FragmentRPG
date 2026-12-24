package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;

import java.util.ArrayList;
import java.util.List;

/**
 * Who does it, and to whom (Dec 24): as a move is named a cut stone hangs over whoever makes it, and a ring closes round each it is aimed at; gold for one of the
 * band, red for an enemy. The names of both stood only in the corners before that, and a glance falls in the middle. They follow the bodies while the picture
 * moves and are gone before the blow lands, so that nothing lies over a body that is hit.
 */
final class Aim {
    /** How many rings there are; how long they stand at the least and at the most, and how long before the blow they are gone, ms; how often they are laid anew. */
    static final int RINGS = 6;
    static final long LEAST = 260, MOST = 900, BEFORE = 60, EVERY = 45;
    private static final int STEPS = 3;

    private final Battle b;
    private long turn;
    private final List<Cue> cues = new ArrayList<>();

    Aim(Battle b) {
        this.b = b;
    }

    /** A segment begins: what is to come in it. */
    void begins(Segment seg) {
        cues.clear();
        cues.addAll(seg.cues);
    }

    /** What a named move is aimed at: whoever of the other side its blows land on before the next move is named, and when the first of them does (ms from the name); null for a move that strikes nobody. */
    record Whom(List<Unit> targets, int first) { }

    static Whom whom(List<Cue> cues, Cue name) {
        List<Unit> on = new ArrayList<>();
        int first = -1;
        boolean after = false;
        for (Cue c : cues) {
            if (c == name) {
                after = true;
                continue;
            }
            if (!after || name.unit == null) continue;
            if (c.kind == Cue.Kind.PANEL && (c.what.equals("skill-name") || c.what.equals("title") || c.what.equals("strip"))) break;
            if (c.kind == Cue.Kind.PANEL && c.what.equals("roll") && c.unit != name.unit) break;
            if (c.kind != Cue.Kind.NUMBER || c.unit == null || c.unit.side == name.unit.side) continue;
            if (first < 0) first = c.at - name.at;
            if (!on.contains(c.unit) && on.size() < RINGS) on.add(c.unit);
        }
        return on.isEmpty() ? null : new Whom(on, first);
    }

    /** The move that is named now: its stone and its rings, until just before it lands. */
    void show(Cue name, long now) {
        long id = ++turn;
        Whom w = whom(cues, name);
        if (w == null || !b.look.aims()) {
            away();
            return;
        }
        long until = now + Math.max(LEAST, Math.min(MOST, w.first() - BEFORE));
        boolean foe = name.unit.side == Unit.ENEMIES;
        b.runners.add(new Runner() {
            long next;

            @Override
            public boolean run(long at) {
                if (turn != id) return false;
                if (at >= until) {
                    away();
                    return false;
                }
                if (at < next) return true;
                next = at + EVERY;
                double[][] eye = Sight.eye(b, at);
                if (eye == null) return true;
                BattleUnit by = b.of(name.unit);
                List<double[]> on = new ArrayList<>();
                for (Unit u : w.targets()) {
                    BattleUnit t = b.of(u);
                    on.add(t == null ? null : Sight.box(b, t, eye));
                }
                UICommandBuilder cmd = new UICommandBuilder();
                draw(cmd, b.kit, foe, by == null ? null : Sight.box(b, by, eye), on, b.options.reduced ? STEPS - 1 : (int) Math.min(STEPS - 1, (at - now) / (2 * EVERY)));
                b.hud.send(cmd);
                return true;
            }
        });
    }

    /** Nothing is aimed any more: whoever calls it takes the pictures away themselves (none). */
    void stop() {
        turn++;
        cues.clear();
    }

    /** All of it goes. */
    void away() {
        turn++;
        UICommandBuilder cmd = new UICommandBuilder();
        none(cmd);
        b.hud.send(cmd);
    }

    static void none(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgActsOurs", false);
        BattleHud.show(cmd, "#RpgActsFoe", false);
        for (int i = 0; i < RINGS; i++) BattleHud.show(cmd, "#RpgAim" + i, false);
    }

    /** The stone over by and a ring round each of on (their boxes on the picture; null: not to be seen), closed so far (0 to 2). */
    static void draw(UICommandBuilder cmd, Kit kit, boolean foe, double[] by, List<double[]> on, int step) {
        int[] stone = by == null ? null : Marks.over(kit, by, List.of());
        if (stone != null && belt(kit, stone)) stone = null;            // (a tall one's head is under the belt that names its move: that says it already)
        BattleHud.show(cmd, "#RpgActsOurs", stone != null && !foe);
        BattleHud.show(cmd, "#RpgActsFoe", stone != null && foe);
        if (stone != null) BattleHud.place(cmd, foe ? "#RpgActsFoe" : "#RpgActsOurs", stone[0], stone[1], stone[2], stone[3]);
        for (int i = 0; i < RINGS; i++) {
            double[] box = i < on.size() ? on.get(i) : null;
            BattleHud.show(cmd, "#RpgAim" + i, box != null);
            if (box == null) continue;
            int side = side(box), x = (int) Math.round((box[0] + box[2]) / 2), y = (int) Math.round(box[1] + (box[3] - box[1]) * 0.55);
            BattleHud.tex(cmd, "#RpgAim" + i, (foe ? "ReticleFoe_" : "ReticleOurs_") + step);
            BattleHud.place(cmd, "#RpgAim" + i, x - side / 2, y - side / 2, side, side);
        }
    }

    /** Whether a stone would lie on the belt with the move's name, or on its die. */
    private static boolean belt(Kit kit, int[] r) {
        int[] all = kit.places.screen("RpgRibbon"), dish = kit.places.screen("RpgDish");
        return r[1] < dish[1] + dish[3] + 20 && r[0] + r[2] > all[0] + 200 && r[0] < all[0] + all[2] - 200;
    }

    /** A ring is as large as the body it is round, and never so small that it is lost nor so large that it is the picture. */
    static int side(double[] box) {
        return (int) Math.round(Math.clamp(1.12 * Math.max(box[2] - box[0], 0.72 * (box[3] - box[1])), 110, 230));
    }
}
