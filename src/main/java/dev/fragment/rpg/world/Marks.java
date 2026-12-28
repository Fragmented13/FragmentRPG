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
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Over every living enemy while the player chooses: what it means to do as one shape and one number on a soft dark shadow, and its health as a thin line (Angel, Dec 25: "the
 * enemies have all this clutter above their names"). Red strikes this round, pale only gets ready, dark cannot be reached by the raised move. Whom it means stands on that hero's
 * own plate, as the number that is coming. The enemy under the pointer opens ({@link Look}): its name, its health as a number, what the die has to show and what the raised move
 * takes, and what is on it with a word each. The marks stand while we choose and are gone while the moves play, so that nothing covers a body that acts.
 */
final class Marks {
    private Marks() { }

    static final int SLOTS = 9, WARDS = 6, ILLS = 4;

    /**
     * One enemy's mark. x, y: the middle and the top of its body on the picture (Sight). shape: a blade, two of them (it hits several), a shield, a cross (it mends), arrows up (it
     * makes its side stronger), a skull (a great blow), a broken blade (it does nothing): the kit's Plan_. now: whether that comes this round or only gets ready. number: what it
     * does (null: none). side, left: what is counted down beside it, and how far (the kit's Count_: "Glass", the turns until a great blow falls; "Door", the hits it still takes; null:
     * nothing). wards, brace: the hits that still break a great blow, of how many. hp: its share of health (below 0: no line, a boss has it on his plate); after: what a full
     * hit of the raised move would leave of it. aim: 1 the raised move can hit it, -1 it cannot, 0: none is raised that is aimed at an enemy.
     */
    record Mark(double x, double y, String shape, boolean now, String number, String side, int left, int wards, int brace, double hp, double after, int aim) {
        /** The same, with whether the move somebody has raised can hit it. */
        Mark aimed(int aim) {
            return new Mark(x, y, shape, now, number, side, left, wards, brace, hp, aim < 0 ? hp : after, aim);
        }

        /** Which of the three tones its shape is drawn in, and the colour of its number. */
        String tone() {
            return aim < 0 ? "Off" : now ? "Red" : "Pale";
        }

        String colour() {
            return aim < 0 ? OFF : now ? BattleHud.RED : BattleHud.INK;
        }
    }

    /**
     * What the raised move would do to this enemy: the number the die has to show (its bonus taken off; 0: no die is thrown), whether the better (1) or the worse (-1) of
     * two dice counts, what a full hit takes, that number's element and colour, whether the enemy is weak to it (1) or shrugs it off (-1), and whether it falls of it.
     */
    record Cast(int need, int mode, int blow, String element, String colour, int against, boolean fells) { }

    /** Something on it, with its word: "Burning". */
    record Ill(String piece, String word) { }

    /**
     * The enemy under the pointer: its name, its health and which share of the whole that is, its mark, what the raised move would do to it (null: none is raised, or it does not get
     * there), what is on it, and the word of its trick ("": none).
     */
    record Look(String name, int hp, double share, Mark mark, Cast cast, List<Ill> ills, String trick) { }

    /** The number of one that cannot be reached. */
    private static final String OFF = "#6c7486";

    static void hide(UICommandBuilder cmd) {
        BattleHud.show(cmd, "#RpgMarks", false);
    }

    // ------------------------------------------------------------------------------------------- how large they are, in ours

    private static final int NUM = BattleHud.NUMB, READ = BattleHud.READ, PLAN = Zoom.units(30), NEXT = Zoom.units(3), BETWEEN = Zoom.units(6), COUNT = Zoom.units(18), LINE = Zoom.units(54), SOFT = Zoom.units(12);
    private static final int HIGH = Zoom.units(36), BARE = Zoom.units(30), WARDED = Zoom.units(52), WARD = Zoom.units(14), WARD_PITCH = Zoom.units(15);

    /** How wide a mark's shape and numbers are in a row. */
    private static int row(Kit kit, Mark m) {
        return PLAN + (m.number() == null ? 0 : NEXT + BattleHud.roomy(kit, m.number(), NUM)) + (m.side() == null ? 0 : BETWEEN + COUNT + NEXT + BattleHud.roomy(kit, "" + m.left(), READ));
    }

    /** How large a mark is, {width, height}. */
    static int[] size(Kit kit, Mark m) {
        return new int[]{Math.max(Math.max(LINE, row(kit, m)), WARD_PITCH * Math.min(WARDS, m.brace())), m.brace() > 0 ? WARDED : m.hp() < 0 ? BARE : HIGH};
    }

    // ------------------------------------------------------------------------------------------- drawn

    static void draw(UICommandBuilder cmd, Kit kit, List<Mark> all, int[][] at) {
        draw(cmd, kit, all, at, -1, null, null);
    }

    /** The marks where they lie (settle); the one that is open is shown as its look instead, at a place of its own (beside). */
    static void draw(UICommandBuilder cmd, Kit kit, List<Mark> all, int[][] at, int open, Look look, int[] there) {
        BattleHud.show(cmd, "#RpgMarks", true);
        for (int i = 0; i < SLOTS; i++) {
            String id = "#RpgI" + i;
            Mark m = i < all.size() && i != open ? all.get(i) : null;
            BattleHud.show(cmd, id, m != null);
            if (m == null) continue;
            int w = at[i][2], h = at[i][3], x = (w - row(kit, m)) / 2;
            BattleHud.place(cmd, id, at[i][0], at[i][1], w, h);
            BattleHud.show(cmd, id + "Soft", true);
            BattleHud.show(cmd, id + "Pic", true);
            BattleHud.place(cmd, id + "Soft", -SOFT, -SOFT, w + 2 * SOFT, h + 2 * SOFT);
            plan(cmd, kit, id, m, x, 0);
            boolean line = m.hp() >= 0 && m.aim() >= 0;
            BattleHud.show(cmd, id + "HpBack", line);
            if (line) {
                Places.At bar = kit.places.at("RpgI" + i + "HpBack");
                BattleHud.place(cmd, id + "HpBack", (w - bar.w()) / 2, bar.top(), bar.w(), bar.h());
                health(cmd, kit, id, m);
            }
            for (int k = 0; k < WARDS; k++) {
                boolean on = k < m.brace();
                BattleHud.show(cmd, id + "B" + k, on);
                if (!on) continue;
                BattleHud.tex(cmd, id + "B" + k, k < m.wards() && m.aim() >= 0 ? "WardPip_On" : "WardPip_Off");
                BattleHud.place(cmd, id + "B" + k, (w - (WARD_PITCH * (Math.min(WARDS, m.brace()) - 1) + WARD)) / 2 + WARD_PITCH * k, kit.places.at("RpgI" + i + "B0").top(), WARD, WARD);
            }
        }
        BattleHud.show(cmd, "#RpgLook", look != null);
        if (look != null) look(cmd, kit, look, there);
    }

    /** An enemy whose health has just changed while the moves play: the middle and the top of its body, its share of health, and what of the lost part is still drawn. */
    record Struck(double x, double y, double hp, double loss) { }

    /** The thin line of health alone, over whoever was just hit; an empty list takes them all away. */
    static void struck(UICommandBuilder cmd, Kit kit, List<Struck> all) {
        BattleHud.show(cmd, "#RpgMarks", !all.isEmpty());
        if (all.isEmpty()) return;
        BattleHud.show(cmd, "#RpgLook", false);
        for (int i = 0; i < SLOTS; i++) {
            String id = "#RpgI" + i;
            Struck s = i < all.size() ? all.get(i) : null;
            BattleHud.show(cmd, id, s != null);
            if (s == null) continue;
            for (String part : new String[]{"Soft", "Pic", "Num", "Side", "SideN"}) BattleHud.show(cmd, id + part, false);
            for (int k = 0; k < WARDS; k++) BattleHud.show(cmd, id + "B" + k, false);
            Places.At bar = kit.places.at("RpgI" + i + "HpBack");
            BattleHud.place(cmd, id, s.x() - bar.w() / 2.0, Math.max(EDGE, s.y() - bar.h() - AIR), bar.w(), bar.h());
            BattleHud.show(cmd, id + "HpBack", true);
            BattleHud.place(cmd, id + "HpBack", 0, 0, bar.w(), bar.h());
            BattleHud.fill(cmd, kit, id + "HpTake", id + "HpBack", s.loss() > s.hp() ? s.loss() : 0, 1);
            BattleHud.fill(cmd, kit, id + "Hp", id + "HpBack", s.hp(), 1);
        }
    }

    /** What it means to do: its shape, its number, what is counted down beside them; from x of their group, at y. How far they reach. */
    private static int plan(UICommandBuilder cmd, Kit kit, String id, Mark m, int x, int y) {
        BattleHud.tex(cmd, id + "Pic", "Plan_" + m.shape() + m.tone());
        BattleHud.place(cmd, id + "Pic", x, y, PLAN, PLAN);
        x += PLAN;
        BattleHud.show(cmd, id + "Num", m.number() != null);
        if (m.number() != null) {
            int w = BattleHud.roomy(kit, m.number(), NUM);
            BattleHud.place(cmd, id + "Num", x + NEXT, y, w, PLAN);
            BattleHud.text(cmd, id + "Num", m.number());
            BattleHud.colour(cmd, id + "Num", m.colour());
            x += NEXT + w;
        }
        BattleHud.show(cmd, id + "Side", m.side() != null);
        BattleHud.show(cmd, id + "SideN", m.side() != null);
        if (m.side() != null) {
            String n = Integer.toString(m.left());
            int w = BattleHud.roomy(kit, n, READ);
            BattleHud.tex(cmd, id + "Side", "Count_" + m.side() + (m.aim() < 0 ? "Off" : "Pale"));
            BattleHud.place(cmd, id + "Side", x + BETWEEN, y + (PLAN - COUNT) / 2, COUNT, COUNT);
            x += BETWEEN + COUNT + NEXT;
            BattleHud.place(cmd, id + "SideN", x, y + Zoom.units(2), w, Zoom.units(26));
            BattleHud.text(cmd, id + "SideN", n);
            BattleHud.colour(cmd, id + "SideN", m.aim() < 0 ? OFF : BattleHud.INK);
            x += w;
        }
        return x;
    }

    /** Its health, and its pale end: what the raised move would take. */
    private static void health(UICommandBuilder cmd, Kit kit, String id, Mark m) {
        BattleHud.fill(cmd, kit, id + "HpTake", id + "HpBack", m.after() < m.hp() ? m.hp() : 0, 1);
        BattleHud.fill(cmd, kit, id + "Hp", id + "HpBack", Math.max(0, m.after()), 1);
    }

    private static final int LOOK_ROW = Zoom.units(24), ILL_PX = BattleHud.TINY;

    /** How large the look at this enemy is, {width, height}. */
    static int[] size(Kit kit, Look l) {
        Places.At all = kit.places.at("RpgLook");
        int plan = row(kit, l.mark()) + (l.cast() == null ? 0 : Zoom.units(15) + cast(kit, l.cast()));
        int name = BattleHud.roomy(kit, l.name(), READ) + Zoom.units(12) + BattleHud.roomy(kit, Integer.toString(l.hp()), NUM);
        return new int[]{Math.max(all.w(), Math.max(plan, name)), all.h() + LOOK_ROW * ((Math.min(ILLS, l.ills().size()) + 1) / 2 + (l.trick().isEmpty() ? 0 : 1))};
    }

    /** How wide the forecast of a move is: a die and what it has to show, an element and what the blow takes, and a split heart if the enemy falls. */
    private static int cast(Kit kit, Cast c) {
        int icon = Zoom.units(24);
        return (c.need() > 0 ? icon + NEXT + BattleHud.roomy(kit, need(c), NUM) + BETWEEN : 0) + icon + NEXT + BattleHud.roomy(kit, "" + c.blow(), NUM) + (c.fells() ? NEXT + icon : 0);
    }

    private static String need(Cast c) {
        return c.need() >= 20 ? "20" : c.need() + "+";
    }

    /** The enemy under the pointer, at {left, top, width, height}. */
    private static void look(UICommandBuilder cmd, Kit kit, Look l, int[] at) {
        String id = "#RpgLook";
        Places p = kit.places;
        int w = at[2], soft = Zoom.units(18);
        BattleHud.place(cmd, id, at[0], at[1], w, at[3]);
        for (String s : new String[]{"Soft", "Dark"}) BattleHud.place(cmd, id + s, -soft, -soft, w + 2 * soft, at[3] + 2 * soft);
        Places.At name = p.at("RpgLookName"), hp = p.at("RpgLookHpNow"), bar = p.at("RpgLookHpBack"), pic = p.at("RpgLookPic"), blow = p.at("RpgLookCast");
        BattleHud.place(cmd, id + "Name", 0, name.top(), w - hp.w(), name.h());
        BattleHud.text(cmd, id + "Name", l.name());
        BattleHud.place(cmd, id + "HpNow", w - hp.w(), hp.top(), hp.w(), hp.h());
        BattleHud.text(cmd, id + "HpNow", Integer.toString(l.hp()));
        BattleHud.place(cmd, id + "HpBack", 0, bar.top(), w, bar.h());
        double full = w - 2 * Zoom.HAIR, now = Math.max(0, l.share());
        part(cmd, id + "HpTake", l.cast() != null ? full * now : 0, bar.h());
        part(cmd, id + "Hp", full * (l.cast() != null ? Math.clamp(l.mark().after(), 0, now) : now), bar.h());
        plan(cmd, kit, id, l.mark(), 0, pic.top());
        Cast c = l.cast();
        BattleHud.show(cmd, id + "Cast", c != null);
        if (c != null) {
            int icon = Zoom.units(24), y = Zoom.units(3), wide = cast(kit, c), x = 0, mode = c.mode() != 0 ? c.mode() : c.against(), off = Zoom.units(-6);
            boolean die = c.need() > 0;
            BattleHud.place(cmd, id + "Cast", w - wide, blow.top(), wide, blow.h());
            BattleHud.show(cmd, id + "Die", die);
            BattleHud.show(cmd, id + "Need", die);
            if (die) {
                int nw = BattleHud.roomy(kit, need(c), NUM);
                BattleHud.place(cmd, id + "Need", icon + NEXT, 0, nw, blow.h());
                BattleHud.text(cmd, id + "Need", need(c));
                x = icon + NEXT + nw + BETWEEN;
            }
            // two dice, or what it is weak to: the arrow stands on what it is about
            BattleHud.show(cmd, id + "Up", mode > 0);
            BattleHud.show(cmd, id + "Down", mode < 0);
            int on = c.mode() != 0 && die ? 0 : x;
            if (mode != 0) BattleHud.place(cmd, id + (mode > 0 ? "Up" : "Down"), on + off, Zoom.units(-3), Zoom.units(15), Zoom.units(15));
            String el = "El_" + c.element();
            BattleHud.tex(cmd, id + "El", kit.has(el) ? el : "El_Steel");
            BattleHud.place(cmd, id + "El", x, y, icon, icon);
            int bw = BattleHud.roomy(kit, "" + c.blow(), NUM);
            BattleHud.place(cmd, id + "Blow", x + icon + NEXT, 0, bw, blow.h());
            BattleHud.text(cmd, id + "Blow", Integer.toString(c.blow()));
            BattleHud.colour(cmd, id + "Blow", c.colour());
            BattleHud.show(cmd, id + "Fell", c.fells());
            if (c.fells()) BattleHud.place(cmd, id + "Fell", x + icon + NEXT + bw + NEXT, y, icon, icon);
        }
        int y = p.at("RpgLook").h(), half = w / 2;
        for (int j = 0; j < ILLS; j++) {
            String t = id + "St" + j;
            boolean on = j < l.ills().size();
            BattleHud.show(cmd, t, on);
            if (!on) continue;
            Ill ill = l.ills().get(j);
            BattleHud.place(cmd, t, half * (j % 2), y + LOOK_ROW * (j / 2), half, LOOK_ROW);
            BattleHud.tex(cmd, t + "Pic", ill.piece());
            Places.At word = p.at("RpgLookSt" + j + "Text");
            BattleHud.place(cmd, t + "Text", word.left(), word.top(), half - word.left(), word.h());
            BattleHud.text(cmd, t + "Text", ill.word());
        }
        boolean trick = !l.trick().isEmpty();
        BattleHud.show(cmd, id + "Trick", trick);
        if (trick) {
            BattleHud.place(cmd, id + "Trick", 0, y + LOOK_ROW * ((Math.min(ILLS, l.ills().size()) + 1) / 2), w, LOOK_ROW);
            BattleHud.text(cmd, id + "Trick", l.trick());
        }
    }

    /** So much of a line that is laid by hand, w of ours in it. */
    private static void part(UICommandBuilder cmd, String id, double w, int high) {
        BattleHud.show(cmd, id, w > 0);
        if (w > 0) BattleHud.place(cmd, id, Zoom.HAIR, Zoom.HAIR, Math.max(5, w), high - 2 * Zoom.HAIR);
    }

    /** What the rules would do with this move at this enemy now: the same terms the die is read against once it is thrown (Dice.rolled), and a full hit's damage. */
    static Cast cast(Rules k, Unit by, BattleUnit e, Skill s) {
        Dice.Terms t = Dice.rolled(k, by, e.unit, s, false);
        int blow = whole(Dice.damage(k, by, e.unit, s));
        Skill.Element el = Dice.element(k, by, s);
        return new Cast(Math.clamp(t.need() + t.off(), 2, 20), Integer.signum(t.mode()), blow, el == null ? "Steel" : Deck.cap(el.name().toLowerCase(java.util.Locale.ROOT)), el == null ? BattleHud.NUM : BattleHud.tint(el),
                k.ELEMENTS == 0 ? 0 : Dice.weakTo(k, by, e.unit, s), left(k, by, e, s) <= 0 && e.shownHp > 0);
    }

    // ------------------------------------------------------------------------------------------- where they lie

    /** Steps away from a mark's own place, the nearest first: up or down before aside, so that it stays over its own head. */
    private static final int[][] STEPS = steps();

    private static int[][] steps() {
        List<int[]> all = new ArrayList<>();
        for (int dy = -320; dy <= 320; dy += 8) for (int dx = -640; dx <= 640; dx += 8) all.add(new int[]{dx, dy});
        all.sort(Comparator.comparingDouble(s -> s[0] * (double) s[0] * 1.4 + s[1] * (double) s[1] * (s[1] > 0 ? 1.8 : 1)));       // down it would lie on its own body
        return all.toArray(new int[0][]);
    }

    /** The air a mark keeps to another and to a panel, and to its own head; and to the screen's edges. */
    static final int AIR = Zoom.units(6), EDGE = Zoom.units(24);

    static int[][] settle(Kit kit, List<Mark> all, List<int[]> taken) {
        return settle(kit, all, taken, List.of());
    }

    /**
     * Where each mark is laid ({left, top, width, height}): over its head, and where it would lie on another or on a panel, at the nearest place that is free; and over nobody's
     * face ({left, top, width, height} each) wherever another place is free: since Dec 24 they stand close, some of them right under their plates, where a mark has to go aside.
     * Laid from the lowest to the highest and the other way round, and kept as it lies over the fewest faces, and nearest to its own heads.
     */
    static int[][] settle(Kit kit, List<Mark> all, List<int[]> taken, List<int[]> faces) {
        int[][] up = settle(kit, all, taken, faces, 1);
        if (faces.isEmpty() || worth(all, up, faces) < 1000) return up;
        int[][] down = settle(kit, all, taken, faces, -1);
        return worth(all, down, faces) < worth(all, up, faces) ? down : up;
    }

    /** How ill a set of marks lies: a thousand for each face under one, and how far each hangs from its head. */
    private static double worth(List<Mark> all, int[][] at, List<int[]> faces) {
        double ill = 0;
        for (int i = 0; i < at.length; i++) {
            Mark m = all.get(i);
            if (!free(at[i], faces, 0)) ill += 1000;
            ill += Math.hypot(at[i][0] + at[i][2] / 2.0 - m.x(), at[i][1] + at[i][3] - m.y());
        }
        return ill;
    }

    private static int[][] settle(Kit kit, List<Mark> all, List<int[]> taken, List<int[]> faces, int way) {
        int[][] out = new int[Math.min(SLOTS, all.size())][];
        List<int[]> full = new ArrayList<>(taken);
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < out.length; i++) order.add(i);
        order.sort(Comparator.comparingDouble(i -> -way * all.get(i).y()));
        for (int i : order) {
            Mark m = all.get(i);
            int[] size = size(kit, m);
            int w = size[0], h = size[1], x = (int) Math.round(m.x() - w / 2.0), y = (int) Math.round(m.y() - h - AIR);
            int[] at = null, over = null;
            for (int[] s : STEPS) {
                int[] r = {Math.clamp(x + s[0], EDGE, Sight.W - EDGE - w), Math.clamp(y + s[1], EDGE, Sight.H - EDGE - h), w, h};
                if (over != null && Math.hypot(r[0] - x, r[1] - y) > FAR) continue;                     // too far from its own head for that: better before a face
                if (!free(r, full)) continue;
                if (!free(r, faces, 0)) {
                    if (over == null) over = r;
                    continue;
                }
                at = r;
                break;
            }
            out[i] = at != null ? at : over != null ? over : new int[]{x, y, w, h};
            full.add(out[i]);
        }
        return out;
    }

    /** Whether a mark at r lies clear of everything that is taken. */
    private static boolean free(int[] r, List<int[]> full) {
        return free(r, full, AIR);
    }

    private static boolean free(int[] r, List<int[]> full, int air) {
        for (int[] t : full) if (lies(r, t, air)) return false;
        return true;
    }

    /** Whether two places lie on one another, or nearer than that. */
    static boolean lies(int[] r, int[] t, int air) {
        return r[0] < t[0] + t[2] + air && t[0] < r[0] + r[2] + air && r[1] < t[1] + t[3] + air && t[1] < r[1] + r[3] + air;
    }

    /** How far from its head a mark goes at the most for a place where it lies before no face. */
    private static final int FAR = 270;

    /**
     * Where the look at an enemy opens ({left, top, width, height}): where its mark was, and it grows upward; nearest to that where it lies on no panel, not on the enemy's own face
     * nor, if it can be helped, on another's or on another's mark. mark: its own; own: its face (null: not to be seen); others: the faces and the marks of the others.
     */
    static int[] beside(int[] mark, int[] size, List<int[]> panels, int[] own, List<int[]> others) {
        int w = size[0], h = size[1], x = mark[0] + mark[2] / 2 - w / 2, y = mark[1] + mark[3] - h, step = 12, far = 50;
        int[] best = null;
        double least = Double.MAX_VALUE;
        for (int i = -far; i <= far; i++) {
            for (int j = -far; j <= far; j++) {
                int[] r = {Math.clamp(x + i * step, EDGE, Sight.W - EDGE - w), Math.clamp(y + j * step, EDGE, Sight.H - EDGE - h), w, h};
                double ill = Math.hypot(r[0] - x, r[1] - y);
                if (ill >= least) continue;
                for (int[] p : panels) if (lies(r, p, AIR)) ill += 4000;
                if (own != null && lies(r, own, 0)) ill += 900;
                for (int[] o : others) if (lies(r, o, 0)) ill += 150;
                if (ill < least) {
                    least = ill;
                    best = r;
                }
            }
        }
        return best;
    }

    /** How far a panel that hangs on the window's edge reaches further in where the window is narrower than 16 to 9: 16 to 10 is 96 of the client's a side. */
    static final int NARROW = Zoom.units(96);

    /** The panels nothing over a body may lie on: the turn order, the boss's plate if he has one, the band's plates, the bar and the card over it. */
    static List<int[]> panels(Kit kit, boolean boss) {
        List<int[]> out = new ArrayList<>();
        int[] rail = kit.places.screen("RpgRail"), party = BattleHud.partyRect(kit, 0, BattleHud.PARTY_ROWS), bar = kit.places.screen("RpgBarPanel"), card = kit.places.screen("RpgCardAll"), pic = kit.places.screen("RpgCardPic");
        out.add(new int[]{(Sight.W - Zoom.units(520)) / 2, rail[1], Zoom.units(520), rail[3]});
        out.add(new int[]{party[0], party[1], party[2] + NARROW, Sight.H - party[1]});
        out.add(bar);
        out.add(new int[]{pic[0], pic[1], card[0] + card[2] - pic[0], card[1] + card[3] - pic[1]});
        if (boss) {
            int[] b = kit.places.screen("RpgBoss");
            out.add(new int[]{b[0] - NARROW, b[1], b[2] + NARROW, b[3]});
        }
        return out;
    }

    // ------------------------------------------------------------------------------------------- what an enemy has shown

    static Mark of(Deck deck, List<BattleUnit> party, BattleUnit e, double[] box) {
        return of(deck, party, e, box, null, null);
    }

    /** What an enemy's mark says of its next move, with the move somebody has raised: what a full hit of that would leave it is shown on its health. */
    static Mark of(Deck deck, List<BattleUnit> party, BattleUnit e, double[] box, Unit by, Skill raised) {
        Unit u = e.unit;
        Intent it = null;
        for (Intent x : u.intents) if (!(x.told && x.broken) && (it == null || x.told && !it.told)) it = x;
        double x = (box[0] + box[2]) / 2, y = box[1], hp = u.maxHp <= 0 ? 0 : e.shownHp / (double) u.maxHp, after = raised == null || by == null ? hp : left(deck.k, by, e, raised);
        boolean plate = Star.has(deck, e);
        String shape = "Broken", number = null, side = null;
        int left = 0;
        boolean now = false;
        if (it != null) {
            Skill s = it.skill;
            shape = it.told ? "Skull" : switch (s.kind) {
                case ATTACK -> s.target == Skill.Target.ONE ? "Blade" : "Blades";
                case HEAL, REVIVE -> "Mend";
                case SHIELD, COVER, BULWARK, BASTION, HOLD, TAUNT -> "Shield";
                default -> "Rally";
            };
            now = s.kind == Skill.Kind.ATTACK && !(it.told && it.wind > 0);
            number = number(deck, party, u, it);
            if (it.told && it.wind > 0) {
                side = "Glass";
                left = it.wind;
            }
        }
        Object[] counts = side != null ? null : counted(e.trick());
        if (counts != null) {
            side = (String) counts[0];
            left = (Integer) counts[1];
        }
        return new Mark(x, y, shape, now, number, side, left, it != null && it.told ? it.pips : 0, it != null && it.told ? Math.min(WARDS, it.brace) : 0, plate ? -1 : hp, after, 0);
    }

    /** What its move does, as a number: the most it takes of one of those it hits; what it gives back, with a plus; a shield. Null for what has none. */
    private static String number(Deck deck, List<BattleUnit> party, Unit u, Intent it) {
        Skill s = it.skill;
        dev.fragment.rpg.stage.Words w = dev.fragment.rpg.stage.Words.defaults();
        return switch (s.kind) {
            case ATTACK -> {
                int n = 0;
                if (s.target == Skill.Target.ONE && it.target != null) n = whole(Dice.damage(deck.k, u, it.target, s));
                else for (Unit p : reached(party, s)) n = Math.max(n, whole(Dice.damage(deck.k, u, p, s)));
                yield Integer.toString(n);
            }
            case HEAL -> "+" + whole(w.mends(deck.k, u, s));
            case SHIELD, BULWARK -> w.shields(deck.k, u, s) > 0 ? Integer.toString(whole(w.shields(deck.k, u, s))) : null;
            default -> null;
        };
    }

    /** The words of a trick that count something down (rules/foes/Plates.word), and the shape that counts it. */
    private static final Pattern DOOR = Pattern.compile("^Door: (\\d+) hits?$"), EGG = Pattern.compile("^Hatches in (\\d+) turns?$"), GONE = Pattern.compile("^Gone in (\\d+) turns?$"), SPORES = Pattern.compile("^Spores: (\\d+) turns?$");

    /** {the kit's Count_, how far}, or null for a trick that counts nothing (the look says its word). */
    static Object[] counted(String trick) {
        if (trick == null || trick.isEmpty()) return null;
        if (trick.equals("Hatches now")) return new Object[]{"Egg", 1};
        if (trick.equals("Gone next turn")) return new Object[]{"Boot", 1};
        Object[][] all = {{"Door", DOOR}, {"Egg", EGG}, {"Boot", GONE}, {"Puff", SPORES}};
        for (Object[] a : all) {
            Matcher m = ((Pattern) a[1]).matcher(trick);
            if (m.find()) return new Object[]{a[0], Integer.parseInt(m.group(1))};
        }
        return null;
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

    /** What this move would give each member back if it were made now: a mend no more than is missing, a shield whole; 0 where it reaches nobody or is no such move. */
    static int[] gains(Rules k, List<BattleUnit> party, Unit by, Skill s) {
        int[] out = new int[party.size()];
        if (s == null || by == null) return out;
        boolean shield = s.kind == Skill.Kind.SHIELD || s.kind == Skill.Kind.BULWARK;
        if (!shield && s.kind != Skill.Kind.HEAL) return out;
        dev.fragment.rpg.stage.Words w = dev.fragment.rpg.stage.Words.defaults();
        int full = (int) Math.round(shield ? w.shields(k, by, s) : w.mends(k, by, s));
        for (int i = 0; i < out.length; i++) {
            BattleUnit u = party.get(i);
            if (u.unit.hp <= 0 || s.target == Skill.Target.SELF && u.unit != by) continue;
            out[i] = shield ? full : (int) Math.min(full, Math.max(0, u.unit.maxHp - u.shownHp));
        }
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
