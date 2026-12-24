package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Throw;

import java.util.ArrayList;
import java.util.List;

/**
 * The die on the screen (Dec 24): it is thrown as the move is named, tumbles into its dish under the turn rail and stops on its number while the move still
 * gathers, so that the number is read before the blow lands and the fight waits for nothing. The dish's rim is the rule: a notch for each of the twenty faces,
 * lit where it hits, dim where it does half, a white gate where a hit begins ({@link Throw#ring}). A die that does not count lies small beside it; dice that count
 * alike lie in a row; ours is violet, theirs blood red. A 20 blazes, a 1 breaks. The drawing is plain commands (static, held by the tests); the clock is one
 * runner of the fight's, and a newer throw takes its place at any moment.
 */
final class Throws {
    /** The die that counts, the one beside it, and the first of a row. */
    static final int BIG = 0, LESS = 1, ROW = 2, STONES = ROW + Throw.ROW;
    /** How long a die is in the air at the most and at the least, how long after a throw it lies still, ms. */
    static final long AIR = 420, LEAST = 200, SETTLE = 400;
    private static final int STEP = 45, GAP = 6;
    private static final int[] LANDS = {0, 1, 2, 3}, TWENTY = {0, 1, 2, 3, 4, 5, 6, 7}, SHATTER = {0, 1, 2, 3, 4, 5};
    /** How wide and how high a die is as it meets the dish, step by step: pressed flat, stretched, at rest. */
    private static final double[][] PRESS = {{1.24, 0.84}, {0.93, 1.12}, {1.06, 0.97}, {1.0, 1.0}};

    private final Battle b;
    /** The throw that is up: a newer one takes its place. */
    private long turn;
    private Throw up;
    private long landed;
    /** What this segment still has to throw, in order. */
    private final List<Cue> ahead = new ArrayList<>();

    Throws(Battle b) {
        this.b = b;
    }

    // ---- the clock

    /** A segment begins: the throws in it, so that each can be thrown before it lands. */
    void begins(Segment seg) {
        ahead.clear();
        for (Cue c : seg.cues) if (c.kind == Cue.Kind.PANEL && c.thrown != null) ahead.add(c);
    }

    /** The throw this move is about to make: a move's name is shown, and its die is in the air from then on. Null where it has none, or one too far off. */
    Throw soon(Cue name) {
        for (Cue c : ahead) if (c.at >= name.at && c.at - name.at <= 1400 && c.unit == name.unit && java.util.Objects.equals(c.text, name.text)) return c.thrown;
        return null;
    }

    /** How long until that throw lands, ms from the name. */
    int until(Cue name, Throw t) {
        for (Cue c : ahead) if (c.thrown == t) return Math.max(0, c.at - name.at);
        return 0;
    }

    /** Whether this throw is up, in the air or lying. */
    boolean up(Throw t) {
        return t != null && up == t;
    }

    /** Thrown now, it lands lands ms from now. The belt it belongs to has been drawn with it. */
    void fly(Throw t, long now, long lands) {
        long id = ++turn, air = Math.max(LEAST, lands), from = now + Math.max(0, air - AIR);
        up = t;
        landed = now + air;
        boolean calm = b.options.reduced;
        b.runners.add(new Runner() {
            int done = -1;

            @Override
            public boolean run(long at) {
                if (turn != id) return false;
                if (at < landed && !calm) {
                    if (at < from) return true;
                    UICommandBuilder cmd = new UICommandBuilder();
                    if (done < 0) air(cmd, b.kit, RIBBON, t);
                    done = 0;
                    fall(cmd, b.kit, RIBBON, t, (at - from) / (double) Math.max(1, landed - from));
                    b.hud.send(cmd);
                    return true;
                }
                int step = calm ? LAST : (int) ((at - landed) / STEP);
                if (step + 1 <= done) return true;
                UICommandBuilder cmd = new UICommandBuilder();
                if (done < 1) lie(cmd, b.kit, RIBBON, t);
                settle(cmd, b.kit, RIBBON, t, step, calm);
                b.hud.send(cmd);
                done = step + 1;
                return step < LAST;
            }
        });
    }

    /** Nothing is thrown any more: the belt is away, or another has taken its place. */
    void away() {
        turn++;
        up = null;
    }

    // ---- the drawing

    /** The last step in which anything still moves. */
    static final int LAST = 9;
    /** Where a throw is drawn: on the ribbon over a fight, and on the tablet an event's die falls on (the first letters of the markup's ids). */
    static final String RIBBON = "Rpg", TABLET = "RpgTell";

    /** The dish's middle in the group it stands in. */
    private static int[] middle(Kit kit, String on) {
        Places.At d = kit.places.at(on + "Dish");
        return new int[]{d.left() + d.w() / 2, d.top() + d.h() / 2};
    }

    /** How far a throw reaches from its middle to either side: where the belt with its name begins. */
    static int half(Kit kit, Throw t) {
        if (t.way() == Throw.Way.ONE) return kit.places.at(RIBBON + "Dish").w() / 2 - 2;
        int n = shown(t), w = kit.places.at(RIBBON + "Throw" + ROW).w();
        return (n * w + (n - 1) * GAP) / 2 + 2;
    }

    /** Which place each die of a throw has. */
    private static int slot(Throw t, int i) {
        return t.way() == Throw.Way.ONE ? i : ROW + i;
    }

    private static int shown(Throw t) {
        return t.way() == Throw.Way.ONE ? Math.min(2, t.stones().size()) : Math.min(Throw.ROW, t.stones().size());
    }

    /** Where a die lies: its middle in the group. On the ribbon the one that does not count lies on the side the belt is not. */
    private static int[] place(Kit kit, String on, Throw t, int i) {
        int[] m = middle(kit, on);
        if (t.way() == Throw.Way.ONE) {
            if (i == 0) return new int[]{m[0], m[1] - 1};
            Places.At l = kit.places.at(on + "Throw" + LESS);
            int off = l.left() + l.w() / 2 - m[0];
            return new int[]{m[0] + (t.foe() ? -off : off), l.top() + l.h() / 2};
        }
        int n = shown(t), w = kit.places.at(on + "Throw" + ROW).w();
        return new int[]{m[0] + (int) Math.round((i - (n - 1) / 2.0) * (w + GAP)), m[1]};
    }

    /** All of it hidden. */
    static void none(UICommandBuilder cmd, String on) {
        BattleHud.show(cmd, "#" + on + "Throw", false);
        BattleHud.show(cmd, "#" + on + "Blaze", false);
        BattleHud.show(cmd, "#" + on + "ShineOurs", false);
        if (on.equals(RIBBON)) BattleHud.show(cmd, "#RpgShineFoe", false);
    }

    /** Thrown: the dish with its ring stands there, what is needed under it, and the dice are in the air. */
    static void air(UICommandBuilder cmd, Kit kit, String on, Throw t) {
        none(cmd, on);
        BattleHud.show(cmd, "#" + on + "Throw", true);
        boolean one = t.way() == Throw.Way.ONE;
        BattleHud.show(cmd, "#" + on + "Dish", one);
        BattleHud.show(cmd, "#" + on + "Shard", false);
        BattleHud.show(cmd, "#" + on + "Notch", false);
        String side = t.foe() ? "Foe" : "Ours";
        int need = t.need();
        if (one) {
            BattleHud.tex(cmd, "#" + on + "DishBack", "Dish_" + side);
            for (int f = 1; f <= 20; f++) BattleHud.tex(cmd, "#" + on + "Ring" + f, "Seg" + side + "_" + state(t.ring() == null ? Throw.MISS : t.ring().charAt(f - 1)) + f);
            BattleHud.show(cmd, "#" + on + "Gate", need > 1);
            if (need > 1) {
                BattleHud.tex(cmd, "#" + on + "Gate", "Gate_" + need);
                over(cmd, kit, on, "Gate", need);
            }
        }
        boolean needs = one && need > 1;
        BattleHud.show(cmd, "#" + on + "Needs", needs);
        if (needs) {
            String s = "needs " + need;
            Places.At pill = kit.places.at(on + "Needs"), text = kit.places.at(on + "NeedsText");
            int w = BattleHud.roomy(kit, s, NEEDS_PX) + 20;
            BattleHud.place(cmd, "#" + on + "Needs", middle(kit, on)[0] - w / 2, pill.top(), w, pill.h());
            BattleHud.slab(cmd, kit, "#" + on + "NeedsPlate", "Pill", 0, 0, w, pill.h());
            BattleHud.place(cmd, "#" + on + "NeedsText", 0, 0, w, text.h());
            BattleHud.text(cmd, "#" + on + "NeedsText", s);
            BattleHud.colour(cmd, "#" + on + "NeedsText", BattleHud.NUM);
        }
        for (int i = 0; i < (on.equals(RIBBON) ? STONES : ROW); i++) BattleHud.show(cmd, "#" + on + "Throw" + i, false);
        for (int i = 0; i < shown(t); i++) {
            String id = "#" + on + "Throw" + slot(t, i);
            boolean foe = t.stones().get(i).foe();
            BattleHud.show(cmd, id + "Ours", !foe);
            if (on.equals(RIBBON)) BattleHud.show(cmd, id + "Foe", foe);
            BattleHud.show(cmd, id + "Stone", false);
            BattleHud.show(cmd, id + "Crack", false);
            for (int k = 0; k < 2; k++) BattleHud.show(cmd, id + "D" + k, false);
            BattleHud.show(cmd, id, true);
        }
    }

    static final int NEEDS_PX = 18;

    private static String state(char does) {
        return switch (does) {
            case Throw.HALF -> "Half";
            case Throw.HIT -> "Lit";
            case Throw.CRIT -> "Gold";
            default -> "Shut";
        };
    }

    /** Something of a face's own laid over its notch. */
    private static void over(UICommandBuilder cmd, Kit kit, String on, String what, int face) {
        Places.At n = kit.places.at(on + "Ring" + face), own = kit.places.at(on + what);
        BattleHud.place(cmd, "#" + on + what, n.left() + (n.w() - own.w()) / 2, n.top() + (n.h() - own.h()) / 2, own.w(), own.h());
    }

    /** On its way down, p from 0 to 1: it comes from above, from the side of whoever throws it, faster and faster. */
    static void fall(UICommandBuilder cmd, Kit kit, String on, Throw t, double p) {
        for (int i = 0; i < shown(t); i++) {
            int s = slot(t, i), side = kit.places.at(on + "Throw" + s).w();
            int[] to = place(kit, on, t, i);
            double q = Math.clamp(p, 0, 1), up = 1 - q * q, aside = (1 - q) * (t.stones().get(i).foe() ? 1 : -1);
            BattleHud.place(cmd, "#" + on + "Throw" + s, to[0] - side / 2 + (int) Math.round(aside * (i == 0 ? 78 : 40)), to[1] - side / 2 - (int) Math.round(up * 74), side, side);
        }
    }

    /** Down: the stones lie with their numbers, the pointer stands where the die came to, and what it needed says how that went. */
    static void lie(UICommandBuilder cmd, Kit kit, String on, Throw t) {
        for (int i = 0; i < shown(t); i++) {
            Throw.Stone st = t.stones().get(i);
            int s = slot(t, i);
            String id = "#" + on + "Throw" + s;
            BattleHud.show(cmd, id + "Ours", false);
            if (on.equals(RIBBON)) BattleHud.show(cmd, id + "Foe", false);
            BattleHud.tex(cmd, id + "Stone", (s == LESS ? "DieS_" : "Die_") + kind(st));
            BattleHud.show(cmd, id + "Stone", true);
            BattleHud.show(cmd, id + "Crack", st.how() == Throw.How.BROKEN);
        }
        if (t.way() != Throw.Way.ONE) return;
        int f = t.stones().getFirst().face();
        boolean marks = t.ring() != null && f > 0;
        BattleHud.show(cmd, "#" + on + "Notch", marks);
        if (marks) {
            BattleHud.tex(cmd, "#" + on + "Notch", "Notch" + (t.foe() ? "Foe" : "Ours") + "_" + f);
            over(cmd, kit, on, "Notch", f);
        }
        if (t.need() > 1) BattleHud.colour(cmd, "#" + on + "NeedsText", switch (t.did()) {
            case Throw.HIT, Throw.CRIT -> t.foe() ? BattleHud.RED : BattleHud.GREEN;
            case Throw.HALF -> HALF;
            default -> t.foe() ? BattleHud.GREEN : BattleHud.RED;
        });
    }

    /** What a throw needed, where it does half. */
    static final String HALF = "#f0b86a";

    /** The stone a die is drawn as: ours or theirs, gold for a 20 or a double, broken by a 1, its own colour without its light where it does not count. */
    private static String kind(Throw.Stone st) {
        return switch (st.how()) {
            case GOLD -> st.foe() ? "Foe" : "Best";
            case BROKEN -> "Worst";
            case DULL, LESS -> st.foe() ? "FoeDim" : "OursDim";
            case PLAIN -> st.foe() ? "Foe" : "Ours";
        };
    }

    /** A moment after it came down: the die springs, its light runs out. calm: it lies at once, and nothing flashes. */
    static void settle(UICommandBuilder cmd, Kit kit, String on, Throw t, int step, boolean calm) {
        double[] k = calm || step >= PRESS.length ? new double[]{1, 1} : PRESS[step];
        if (calm || step < PRESS.length) {
            for (int i = 0; i < shown(t); i++) {
                int s = slot(t, i), side = kit.places.at(on + "Throw" + s).w(), w = (int) Math.round(side * k[0]), h = (int) Math.round(side * k[1]);
                int[] to = place(kit, on, t, i);
                BattleHud.place(cmd, "#" + on + "Throw" + s, to[0] - w / 2, to[1] + side / 2 - h, w, h);          // (it stands on its foot)
                digits(cmd, kit, on, s, t.stones().get(i), w, h, k[1]);
            }
        }
        Throw.Stone first = t.stones().getFirst();
        boolean one = t.way() == Throw.Way.ONE, twenty = one && first.how() == Throw.How.GOLD && first.face() == 20, broken = one && first.how() == Throw.How.BROKEN;
        String side = t.foe() ? "Foe" : "Ours";
        Places.At blaze = kit.places.at(on + "Blaze");
        int[] run = twenty ? TWENTY : LANDS;
        boolean blazes = !calm && one && step < run.length && !broken;
        BattleHud.show(cmd, "#" + on + "Blaze", blazes);
        if (blazes) {
            String piece = (twenty ? "Twenty" : "Land") + side + "_" + run[step];
            int n = kit.get(piece).w();
            BattleHud.tex(cmd, "#" + on + "Blaze", piece);
            BattleHud.place(cmd, "#" + on + "Blaze", blaze.left() + (blaze.w() - n) / 2, blaze.top() + (blaze.h() - n) / 2, n, n);
        }
        boolean shards = !calm && broken && step < SHATTER.length;
        BattleHud.show(cmd, "#" + on + "Shard", shards);
        if (shards) BattleHud.tex(cmd, "#" + on + "Shard", "Shatter_" + SHATTER[step]);
        if (twenty) BattleHud.show(cmd, "#" + on + "Shine" + side, calm || step >= 2);             // the wheel of light stays behind the dish as long as the die lies
    }

    /** A die's number on its face: one digit or two, as large as the die. */
    private static void digits(UICommandBuilder cmd, Kit kit, String on, int slot, Throw.Stone st, int w, int h, double tall) {
        String id = "#" + on + "Throw" + slot, n = st.face() > 0 ? Integer.toString(st.face()) : "", set = "DieNo" + kind(st) + "_";
        double k = kit.places.at(on + "Throw" + slot).w() / (double) kit.places.at(on + "Throw" + BIG).w() * (slot == LESS ? 1.12 : 1.0);
        int lap = 2 * EDGE, wide = lap;
        for (char c : n.toCharArray()) wide += kit.get(set + c).w() - lap;
        double x = w / 2.0 - wide * k / 2;
        for (int i = 0; i < 2; i++) {
            BattleHud.show(cmd, id + "D" + i, i < n.length());
            if (i >= n.length()) continue;
            Kit.Piece p = kit.get(set + n.charAt(i));
            int dh = (int) Math.round(p.h() * k * tall);
            BattleHud.tex(cmd, id + "D" + i, set + n.charAt(i));
            BattleHud.place(cmd, id + "D" + i, (int) Math.round(x), (h - dh) / 2 + 1, Math.max(1, (int) Math.round(p.w() * k)), dh);
            x += (p.w() - lap) * k;
        }
    }

    /** The dark edge round a digit (design/render/kit6.py numerals, pad): two side by side share it. */
    static final int EDGE = 4;
}
