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
     * number's colour (null: none), the picture of whom it is for (null: none), whether that is one of us (a ring round it),
     * whether the blow is told, the turns until it falls (0: now shown without a count), the pips that break it and how many
     * it was shown with, its share of health, and whether the raised move is good (1) or poor (-1) against it.
     */
    record Mark(double x, double y, String pic, String number, String colour, String at, boolean ring, boolean told, int count, int pips, int brace, double hp, int against) { }

    static void hide(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgMarks", false);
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
            if (m.at() != null) BattleHud.tex(cmd, id + "At", m.at());
            BattleHud.show(cmd, id + "Ring", m.at() != null && m.ring());
            BattleHud.fill(cmd, kit, id + "Hp", id + "HpBack", m.hp(), 1);
            BattleHud.show(cmd, id + "Good", m.against() > 0);
            BattleHud.show(cmd, id + "Bad", m.against() < 0);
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

    /**
     * Where each mark is laid ({left, top, width, height}): over its head, and where it would lie on another or on a panel, at the
     * nearest place that is free. The one lowest on the picture (the nearest body) keeps its own place first.
     */
    static int[][] settle(Kit kit, List<Mark> all, List<int[]> taken) {
        Places.At size = kit.places.at("RpgI0");
        int w = size.w(), h = size.h(), air = 6;
        int[][] out = new int[Math.min(SLOTS, all.size())][];
        List<int[]> full = new ArrayList<>(taken);
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < out.length; i++) order.add(i);
        order.sort(Comparator.comparingDouble(i -> -all.get(i).y()));
        for (int i : order) {
            Mark m = all.get(i);
            int x = (int) Math.round(m.x() - w / 2.0), y = (int) Math.round(m.y() - h - 10);
            int[] best = null;
            double nearest = Double.POSITIVE_INFINITY;
            for (int dy = -240; dy <= 96; dy += 8) {
                for (int dx = -320; dx <= 320; dx += 8) {
                    double far = dx * dx * 1.4 + dy * dy;                // up or down before aside: it stays over its own head
                    if (far >= nearest) continue;
                    int[] r = {Math.max(20, Math.min(Sight.W - 20 - w, x + dx)), Math.max(20, Math.min(Sight.H - 260 - h, y + dy)), w, h};
                    boolean free = true;
                    for (int[] t : full) free &= r[0] + w + air <= t[0] || t[0] + t[2] + air <= r[0] || r[1] + h + air <= t[1] - 14 || t[1] + t[3] + air <= r[1] - 14;
                    if (!free) continue;
                    nearest = far;
                    best = r;
                }
            }
            out[i] = best != null ? best : new int[]{x, y, w, h};
            full.add(out[i]);
        }
        return out;
    }

    /** The panels a mark may not lie on: the turn rail's row and the docked plates that are up. */
    static List<int[]> panels(Kit kit, int foes) {
        List<int[]> out = new ArrayList<>();
        int[] rail = kit.places.screen("RpgRail");
        out.add(new int[]{rail[0], rail[1], rail[2], 158});
        for (int j = 0; j < Math.min(foes, BattleHud.FOES); j++) {
            int[] r = kit.places.screen("RpgF" + j);
            out.add(new int[]{r[0] - 128, r[1], r[2] + 128, r[3]});       // its icons beside it, and a window narrower than 16 to 9
        }
        return out;
    }

    // ------------------------------------------------------------------------------------------- what an enemy has shown

    /** What the mark says of an enemy's next move: its picture, number, target and wind-up; null when it has shown none. */
    static Mark of(Deck deck, List<BattleUnit> party, BattleUnit e, double[] box, int against) {
        Unit u = e.unit;
        Intent it = null;
        for (Intent x : u.intents) if (!(x.told && x.broken) && (it == null || x.told && !it.told)) it = x;
        if (it == null) return null;
        Skill s = it.skill;
        double x = (box[0] + box[2]) / 2, y = box[1], hp = u.maxHp <= 0 ? 0 : e.shownHp / (double) u.maxHp;
        String pic = deck.miniPiece(u, deck.shown(u, s)), number = null, colour = null, at = null;
        boolean ring = false;
        switch (s.kind) {
            case ATTACK -> {
                int n = 0;
                if (s.target == Skill.Target.ONE && it.target != null) {
                    n = whole(Dice.damage(deck.k, u, it.target, s));
                    for (BattleUnit p : party) if (p.unit == it.target) at = BattleHud.small(deck.kit, Faces.mark(deck.look, deck.kit, p));
                    ring = true;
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
        return new Mark(x, y, pic, number, colour, at, ring, it.told, it.told ? it.wind : 0, it.pips, it.brace, hp, against);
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
                List<Unit> hit = it.skill.target == Skill.Target.ONE ? it.target == null ? List.of() : List.of(it.target) : reached(party, it.skill);
                for (int i = 0; i < out.length; i++) if (hit.contains(party.get(i).unit)) out[i] += whole(Dice.damage(k, e.unit, party.get(i).unit, it.skill));
            }
        }
        return out;
    }
}
