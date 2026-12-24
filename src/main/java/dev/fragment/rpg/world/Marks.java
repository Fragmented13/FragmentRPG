package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/**
 * Over every living enemy while the player chooses: the move it has shown as a picture, what it would do as a number, whom it is
 * meant for (a face; an arrow or a row for several), and its health as a thin bar. A told blow burns: the turns until it falls
 * stand in a disc on its corner, and the pips that break it along its top. The marks stand while we choose and are gone while
 * the moves play, so that nothing covers a body that acts.
 */
final class Marks {
    private Marks() { }

    static final int SLOTS = 9, PIPS = 4;

    /**
     * One enemy's mark: where its head is on the picture (Sight), the move's picture, what it does as a number and that
     * number's colour (null: none), the picture of whom it is for (null: none), whether the blow is told, the turns until it falls (0: now shown without a count), the pips that break it and how many
     * it was shown with, its share of health, whether the raised move is good (1) or poor (-1) against it, and the share of health
     * a full hit of that move would leave it (its own share where none is raised; nothing: it falls, and a skull says so).
     */
    record Mark(double x, double y, String pic, String number, String colour, String at, boolean told, int count, int pips, int brace, double hp, int against, double after, int aim) {
        /** The same, with whether the move somebody has raised can hit it: 1 it can, -1 it cannot, 0 none is raised that is aimed at an enemy. */
        Mark aimed(int aim) {
            return new Mark(x, y, pic, number, colour, at, told, count, pips, brace, hp, against, after, aim);
        }
    }

    static void hide(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgMarks", false);
    }

    /** The stone over whoever has the turn (their box on the picture, null: no place to hang it), over the name the game writes there; clear of the others' faces. */
    static void mine(UICommandBuilder cmd, Kit kit, double[] box, List<double[]> others) {
        int[] at = box == null ? null : over(kit, box, others);
        BattleHud.show(cmd, "#RpgMine", at != null);
        if (at != null) BattleHud.place(cmd, "#RpgMine", at[0], at[1], at[2], at[3]);
    }

    /** How far over a head such a stone hangs: the name the game writes over it is between them. */
    private static final int NAME = 26;

    /** Where a stone hangs over a body: over its head, or a little aside where another's face is; null where there is no place on the screen. */
    static int[] over(Kit kit, double[] box, List<double[]> others) {
        Places.At size = kit.places.at("RpgMine");
        int w = size.w(), h = size.h(), x = (int) Math.round((box[0] + box[2]) / 2 - w / 2.0), y = (int) Math.round(box[1] - h - NAME);
        for (int dx : new int[]{0, 22, -22, 44, -44}) {
            int[] r = {x + dx, Math.max(170, y), w, h};
            if (r[0] < 10 || r[0] + w > Sight.W - 10 || r[1] + h > Sight.H - 230) continue;
            boolean free = true;
            for (double[] o : others) {
                if (o == null) continue;
                double face = o[1] + 0.34 * (o[3] - o[1]);
                free &= r[0] + w - 12 < o[0] || r[0] + 12 > o[2] || r[1] + h - 6 < o[1] || r[1] > face;
            }
            if (free) return r;
        }
        return null;
    }

    static void draw(UICommandBuilder cmd, Kit kit, List<Mark> all, List<int[]> taken) {
        BattleHud.show(cmd, "#RpgMarks", true);
        int[][] at = settle(kit, all, taken);
        for (int i = 0; i < SLOTS; i++) {
            String id = "#RpgI" + i;
            Mark m = i < all.size() ? all.get(i) : null;
            BattleHud.show(cmd, id, m != null);
            if (m == null) continue;
            BattleHud.place(cmd, id, at[i][0], at[i][1], at[i][2], at[i][3]);
            BattleHud.show(cmd, id + "Plate", !m.told());
            BattleHud.show(cmd, id + "Warn", m.told());
            BattleHud.tex(cmd, id + "Pic", m.pic());
            BattleHud.text(cmd, id + "Num", m.number());
            BattleHud.colour(cmd, id + "Num", m.colour() == null ? BattleHud.INK : m.colour());
            BattleHud.show(cmd, id + "At", m.at() != null);
            if (m.at() != null) {
                Places.At slot = kit.places.at("RpgI" + i + "At");
                Kit.Piece p = kit.get(m.at());
                BattleHud.tex(cmd, id + "At", m.at());
                BattleHud.place(cmd, id + "At", slot.left() + (slot.w() - p.w()) / 2, slot.top() + (slot.h() - p.h()) / 2, p.w(), p.h());
            }
            BattleHud.fill(cmd, kit, id + "HpTake", id + "HpBack", m.after() < m.hp() ? m.hp() : 0, 1);
            BattleHud.fill(cmd, kit, id + "Hp", id + "HpBack", Math.max(0, m.after()), 1);
            BattleHud.show(cmd, id + "Fell", m.after() <= 0 && m.hp() > 0);
            BattleHud.show(cmd, id + "Good", m.against() > 0 && m.aim() >= 0);
            BattleHud.show(cmd, id + "Bad", m.against() < 0 && m.aim() >= 0);
            BattleHud.show(cmd, id + "Aim", m.aim() > 0);
            BattleHud.show(cmd, id + "Far", m.aim() < 0);
            boolean count = m.told() && m.count() > 0;
            BattleHud.show(cmd, id + "Count", count);
            BattleHud.show(cmd, id + "CountNo", count);
            if (count) BattleHud.text(cmd, id + "CountNo", Integer.toString(m.count()));
            for (int k = 0; k < PIPS; k++) {
                boolean pip = m.told() && k < m.brace();
                BattleHud.show(cmd, id + "B" + k, pip);
                if (pip) BattleHud.tex(cmd, id + "B" + k, k < m.pips() ? "Brace" : "BraceOff");
            }
        }
    }

    /** Steps away from a mark's own place, the nearest first: up or down before aside, so that it stays over its own head. */
    private static final int[][] STEPS = steps();

    private static int[][] steps() {
        List<int[]> all = new ArrayList<>();
        for (int dy = -320; dy <= 240; dy += 8) for (int dx = -640; dx <= 640; dx += 8) all.add(new int[]{dx, dy});
        all.sort(Comparator.comparingDouble(s -> s[0] * (double) s[0] * 1.4 + s[1] * (double) s[1] * (s[1] > 0 ? 1.8 : 1)));       // down it would lie on its own body
        return all.toArray(new int[0][]);
    }

    /** The air a mark keeps to another and to a panel, and what stands out over its plate (the pips, the arrow, the countdown). */
    static final int AIR = 6, OVER = 14, ASIDE = 16;

    /**
     * Where each mark is laid ({left, top, width, height}): over its head, and where it would lie on another or on a panel, at the
     * nearest place that is free. The one lowest on the picture (the nearest body) keeps its own place first.
     */
    static int[][] settle(Kit kit, List<Mark> all, List<int[]> taken) {
        Places.At size = kit.places.at("RpgI0");
        int w = size.w(), h = size.h();
        int[][] out = new int[Math.min(SLOTS, all.size())][];
        List<int[]> full = new ArrayList<>(taken);
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < out.length; i++) order.add(i);
        order.sort(Comparator.comparingDouble(i -> -all.get(i).y()));
        for (int i : order) {
            Mark m = all.get(i);
            int x = (int) Math.round(m.x() - w / 2.0), y = (int) Math.round(m.y() - h - 10);
            int[] at = null;
            for (int[] s : STEPS) {
                int[] r = {Math.max(20, Math.min(Sight.W - 20 - w, x + s[0])), Math.max(20, Math.min(Sight.H - 260 - h, y + s[1])), w, h};
                if (!free(r, full)) continue;
                at = r;
                break;
            }
            out[i] = at != null ? at : new int[]{x, y, w, h};
            full.add(out[i]);
        }
        return out;
    }

    /** Whether a mark at r lies clear of everything that is taken, with what stands out over and beside it. */
    private static boolean free(int[] r, List<int[]> full) {
        for (int[] t : full) {
            if (r[0] < t[0] + t[2] + AIR + ASIDE && t[0] < r[0] + r[2] + AIR + ASIDE && r[1] < t[1] + t[3] + AIR + OVER && t[1] < r[1] + r[3] + AIR + OVER) return false;
        }
        return true;
    }

    /** How far the list reaches further in where the window is narrower than 16 to 9 (it hangs on the window's edge): 16 to 10 is 96 a side. */
    static final int NARROW = 100;

    /** The panels a mark may not lie on: the turn rail's row and the docked plates that are up. */
    static List<int[]> panels(Kit kit, int foes) {
        int[][] rows = new int[Math.min(foes, BattleHud.FOES)][];
        for (int j = 0; j < rows.length; j++) rows[j] = kit.places.screen("RpgF" + j);
        return panels(kit, rows);
    }

    /** The same, with the plates where they lie (null: one that is not shown). */
    static List<int[]> panels(Kit kit, int[][] rows) {
        List<int[]> out = new ArrayList<>();
        int[] rail = kit.places.screen("RpgRail");
        out.add(new int[]{rail[0], rail[1], rail[2], 158});
        for (int[] r : rows) {
            if (r == null) continue;
            out.add(new int[]{r[0] - NARROW, r[1], r[2] + NARROW, r[3] + 6});
        }
        return out;
    }

    // ------------------------------------------------------------------------------------------- what an enemy has shown

    /** What the mark says of an enemy's next move: its picture, number, target and wind-up; null when it has shown none. */
    static Mark of(Deck deck, List<BattleUnit> party, BattleUnit e, double[] box, int against) {
        return of(deck, party, e, box, against, null, null);
    }

    /** The same, with the move somebody has raised: what a full hit of it would leave this enemy is shown on its health. */
    static Mark of(Deck deck, List<BattleUnit> party, BattleUnit e, double[] box, int against, Unit by, Skill raised) {
        Unit u = e.unit;
        Intent it = null;
        for (Intent x : u.intents) if (!(x.told && x.broken) && (it == null || x.told && !it.told)) it = x;
        if (it == null) return null;
        Skill s = it.skill;
        double x = (box[0] + box[2]) / 2, y = box[1], hp = u.maxHp <= 0 ? 0 : e.shownHp / (double) u.maxHp;
        String pic = deck.miniPiece(u, deck.shown(u, s)), number = null, colour = null, at = null;
        switch (s.kind) {
            case ATTACK -> {
                int n = 0;
                if (s.target == Skill.Target.ONE && it.target != null) {
                    n = whole(Dice.damage(deck.k, u, it.target, s));
                    for (BattleUnit p : party) if (p.unit == it.target) at = Faces.round(deck.look, deck.kit, p);
                } else {
                    for (Unit p : reached(party, s)) n = Math.max(n, whole(Dice.damage(deck.k, u, p, s)));
                    at = s.area == Skill.Area.BACK ? "Aim_Back" : s.area == Skill.Area.FRONT ? "Aim_Front" : "Aim_All";
                }
                number = Integer.toString(n);
            }
            case HEAL -> {
                number = "+" + whole(dev.fragment.rpg.stage.Words.defaults().mends(deck.k, u, s));
                colour = BattleHud.GREEN;
            }
            default -> at = "Aim_Self";
        }
        return new Mark(x, y, pic, number, colour, at, it.told, it.told ? it.wind : 0, it.pips, it.brace, hp, against, raised == null || by == null ? hp : left(deck.k, by, e, raised), 0);
    }

    /** The share of its health a full hit of this move leaves an enemy, its shield spent first; 0 or less: it falls. */
    static double left(Rules k, Unit by, BattleUnit e, Skill s) {
        if (e.unit.maxHp <= 0) return 0;
        double over = Math.max(0, Dice.damage(k, by, e.unit, s) - Math.max(0, e.unit.shield));
        return (e.shownHp - Math.round(over)) / (double) e.unit.maxHp;
    }

    private static int whole(double x) {
        return Math.max(1, (int) Math.round(x));
    }

    /** Whom of the party a move on several reaches as they stand now. */
    static List<Unit> reached(List<BattleUnit> party, Skill s) {
        List<Unit> out = new ArrayList<>();
        for (BattleUnit p : party) {
            if (p.unit.hp <= 0) continue;
            boolean front = p.unit.rank == dev.fragment.rpg.rules.UnitDef.Rank.FRONT;
            if (s.area == Skill.Area.FRONT && !front || s.area == Skill.Area.BACK && front) continue;
            out.add(p.unit);
        }
        if (out.isEmpty()) for (BattleUnit p : party) if (p.unit.hp > 0) out.add(p.unit);       // an empty row: the other one stands for it
        return out;
    }

    /** What the shown moves would take from each member of the party together, if every one of them hit. */
    static int[] incoming(Rules k, List<BattleUnit> party, List<BattleUnit> foes) {
        int[] out = new int[party.size()];
        for (BattleUnit e : foes) {
            if (e.fallen || e.unit.hp <= 0) continue;
            for (Intent it : e.unit.intents) {
                if (it.told && (it.broken || it.wind > 0) || it.skill.kind != Skill.Kind.ATTACK) continue;
                List<Unit> hit = it.skill.target == Skill.Target.ONE ? it.target == null ? List.of() : k.FOES == 0 ? List.of(it.target) : dev.fragment.rpg.stage.StagePlayer.along(it) : reached(party, it.skill);
                for (int i = 0; i < out.length; i++) if (hit.contains(party.get(i).unit)) out[i] += whole(Dice.damage(k, e.unit, party.get(i).unit, it.skill));
            }
        }
        return out;
    }
}
