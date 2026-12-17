package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.Anchor;
import com.hypixel.hytale.server.core.ui.Value;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;

import java.util.List;

/**
 * The fight's interface (prompt P3.2: look A, Hewn), built from the kit's textures by the markup tools/hud_ui.py writes
 * (Hud/FragmentRPG/*.ui): the turn rail, the party's plates, the enemies' plates docked down the right edge, the
 * ribbon, the skill bar and its card. Every method here only adds commands to a builder; the caller sends them (a
 * panel that moves or fills does it in steps the caller sends 45 ms apart: the server's panels change in steps, not
 * smoothly). The ids and the places must match the markup's: UiMarkupTest runs every method here and looks each id and
 * each texture up.
 */
final class BattleHud extends CustomUIHud {
    static final String KEY = "FragmentRPG:Battle";
    static final String DIR = "Hud/FragmentRPG/";
    static final String[] FILES = {"Rail.ui", "Party.ui", "Foes.ui", "Ribbon.ui", "Bar.ui", "Card.ui"};
    static final int PENNANTS = 9, PARTY_ROWS = 4, KEYS = 9, FOES = 5, CARD_LINES = 4;

    // ---- places, as tools/hud_ui.py lays them at 1920 by 1080
    static final int RAIL_W = 1060, PARTY_H = 320, BAR_W = 900, BAR_H = 190, FOES_W = 400;
    /** Where the skill bar rests (its Bottom), and where it waits off the screen. */
    static final int BAR_IN = 0, BAR_OUT = -210;
    static final int CELL = 72, CELL_TOP = 66, CELL_UP = 12, BAR_PANEL_LEFT = 20, BAR_PANEL_W = 860;
    static final int CARD_X = 24, CARD_Y = 24;
    static final int PLATE_W = 392, PLATE_H = 62, HP_W = 214, SIG_W = 52, CELL_SIG_W = 60;
    /** A party plate's face: a square of 52 at 5, 5. */
    static final int PLATE_FACE = 5, PLATE_FACE_SIDE = 52;

    // ---- look A's colours for live text
    static final String INK = "#f2ead6", DIM = "#9ea0a8", GOLD = "#deac4e", RED = "#f4564c", BLUE = "#68b8fa", SIG = "#ffce60";

    /**
     * A unit's picture: one of the kit's own textures (a hero's mark, a plain mark), or one of the game's own by its
     * path, with the square its head fills in it (x, y, side in the picture's 128 px) if look.json names one.
     */
    record Face(String piece, String asset, int[] head) {
        static Face piece(String name) {
            return new Face(name, null, null);
        }

        static Face asset(String path) {
            return new Face(null, path, null);
        }

        static Face asset(String path, int[] head) {
            return new Face(null, path, head);
        }
    }

    /**
     * How this interface shows the game's own pictures (look.json kit.portraits and kit.heads). NONE: never, and then
     * nothing here names a #..Pic at all. WHOLE: each in its face's square. HEADS: a picture with a head square is drawn
     * larger, so that the head fills the face, and cut to it by a mask (the client draws a picture times its
     * MaskTexturePath: check 11); every picture is then given a mask, the whole one for a picture shown whole, because
     * a slot keeps the last mask it was given.
     */
    enum Pics { NONE, WHOLE, HEADS }

    /** The side of the game's own pictures of creatures (Icons/ModelsGenerated). */
    static final int PICTURE = 128;

    static String headMask(int[] head) {
        return head == null ? "HeadMask_Full" : "HeadMask_" + head[0] + "_" + head[1] + "_" + head[2];
    }

    /** A unit's place in the turn order. */
    record Pennant(Face face, boolean foe, boolean done) { }

    /** A skill bar cell: its picture, whether its key is lit, its cost and that cost's colour, its name, a veil, a charge bar (below 0: none). */
    record Cell(String piece, boolean keyOn, String cost, String costColour, String name, boolean veil, double charge) { }

    /** One line of the card: a label, a value, the value's colour. */
    record Line(String name, String value, String colour) { }

    /** The card: the skill's picture, its name (baked if the kit has the word), its kind, up to four lines, what to do, a note. */
    record Card(String piece, String title, String kind, List<Line> lines, String todo, String note) { }

    /** An enemy's plate. intent: a skill's picture or null; at: whom it will hit (a kit texture) or null; status: a word or null. */
    record Foe(String name, int level, int hp, int maxHp, double loss, boolean aimed, String intent, String at, String status, boolean shown) { }

    final Kit kit;

    BattleHud(PlayerRef player, Kit kit) {
        super(player, KEY);
        this.kit = kit;
    }

    @Override
    protected void build(UICommandBuilder cmd) {
        for (String f : FILES) cmd.append(DIR + f);
    }

    void send(UICommandBuilder cmd) {
        try {
            update(false, cmd);
        } catch (RuntimeException e) {
            Quiet.once("sending the battle panels", e);
        }
    }

    // ================================================================================= small things

    static void place(UICommandBuilder cmd, String id, int left, int top, int w, int h) {
        Anchor a = new Anchor();
        a.setLeft(Value.of(left));
        a.setTop(Value.of(top));
        a.setWidth(Value.of(w));
        a.setHeight(Value.of(h));
        cmd.setObject(id + ".Anchor", a);
    }

    static void show(UICommandBuilder cmd, String id, boolean shown) {
        cmd.set(id + ".Visible", shown);
    }

    static void text(UICommandBuilder cmd, String id, String s) {
        cmd.set(id + ".Text", s == null ? "" : s);
    }

    static void colour(UICommandBuilder cmd, String id, String hex) {
        cmd.set(id + ".Style.TextColor", hex);
    }

    /** One of the kit's textures as an element's Background (drawn to the element's own size). */
    static void tex(UICommandBuilder cmd, String id, String piece) {
        cmd.set(id + ".Background", Kit.path(piece));
    }

    /**
     * A face in a slot that has both ways of showing one: #..Face (a kit texture) and #..Pic (one of the game's own
     * pictures, an AssetImage), in the square x, y, side of its slot.
     */
    static void face(UICommandBuilder cmd, Kit kit, String id, Face f, Pics pics, int x, int y, int side) {
        boolean pic = pics != Pics.NONE && f != null && f.asset() != null;
        if (pics != Pics.NONE) show(cmd, id + "Pic", pic);
        show(cmd, id + "Face", f != null && !pic);
        if (f == null) return;
        if (!pic) {
            if (f.piece() != null) tex(cmd, id + "Face", f.piece());
            return;
        }
        int[] head = pics == Pics.HEADS && f.head() != null && kit.has(headMask(f.head())) ? f.head() : null;
        if (head == null) {
            place(cmd, id + "Pic", x, y, side, side);
        } else {                                    // the picture larger, so that its head's square lies on the face's
            double zoom = side / (double) head[2];
            int size = (int) Math.round(PICTURE * zoom);
            place(cmd, id + "Pic", x - (int) Math.round(head[0] * zoom), y - (int) Math.round(head[1] * zoom), size, size);
        }
        if (pics == Pics.HEADS) cmd.set(id + "Pic.MaskTexturePath", Kit.path(headMask(head)));
        cmd.set(id + "Pic.AssetPath", f.asset());
    }

    /**
     * A bar's fill at value of max inside a track trackW wide (the fill sits 1 px in). A fill narrower than its two
     * borders would tear, so a little is shown as 5 px and nothing as nothing.
     */
    static void fill(UICommandBuilder cmd, Kit kit, String id, String piece, int trackW, double value, double max) {
        int full = trackW - 2;
        int w = max <= 0 ? 0 : (int) Math.round(full * Math.max(0, Math.min(1, value / max)));
        if (w > 0 && w < 5) w = 5;
        show(cmd, id, w > 0);
        if (w > 0) place(cmd, id, 1, 1, w, kit.get(piece).h());
    }

    // ================================================================================= the turn rail

    /**
     * The whole rail: the round's number, a pennant for each unit in the order they act, the acting one (its index, or
     * -1) larger with a tag under it. The row is centred, so every piece is placed here.
     */
    static void rail(UICommandBuilder cmd, Kit kit, int round, List<Pennant> units, int acting, String tag, Pics pics) {
        int n = Math.min(units.size(), PENNANTS);
        Kit.Piece small = kit.get("Pennant_Ally"), large = kit.get("Pennant_NowAlly");
        // the row keeps one length whoever acts, and when nobody does (between rounds): room for one large pennant is
        // always counted, so the row never slides sideways as the turn passes along it
        int total = n == 0 ? 0 : n * small.w() + (n - 1) * 12 + (large.w() - small.w());
        int left = (RAIL_W - (140 + total)) / 2;
        Kit.Piece box = kit.get("PanelRound");
        place(cmd, "#RpgRound", left - box.pad(), 22 - box.pad(), box.w(), box.h());
        show(cmd, "#RpgRound", n > 0);
        String digits = Integer.toString(Math.max(0, Math.min(99, round)));
        int dw = digits.length() - 1;
        for (int i = 0; i < digits.length(); i++) dw += kit.get("Digit_" + digits.charAt(i)).w();
        int dx = box.pad() + 59 - dw / 2;
        for (int i = 0; i < 2; i++) {
            String id = "#RpgRoundD" + i;
            show(cmd, id, i < digits.length());
            if (i >= digits.length()) continue;
            String name = "Digit_" + digits.charAt(i);
            Kit.Piece d = kit.get(name);
            tex(cmd, id, name);
            place(cmd, id, dx, box.pad() + 39 - d.h() / 2, d.w(), d.h());
            dx += d.w() + 1;
        }
        Kit.Piece bar = kit.get("Rail");
        int x = left + 140;
        place(cmd, "#RpgRailBar", x - 10 - bar.pad(), 20 - bar.pad(), total + 20 + 2 * bar.pad(), 10 + 2 * bar.pad());
        show(cmd, "#RpgRailBar", n > 0);
        int tagAt = -1;
        for (int i = 0; i < PENNANTS; i++) {
            String id = "#RpgR" + i;
            show(cmd, id, i < n);
            if (i >= n) continue;
            Pennant p = units.get(i);
            boolean now = i == acting;
            Kit.Piece c = now ? large : small;
            String kind = (now ? "Now" : "") + (p.foe() ? "Foe" : "Ally");
            place(cmd, id, x, 28, c.w(), c.h());
            String shadow = now ? "PennantShadow_L" : "PennantShadow_S";
            Kit.Piece sh = kit.get(shadow);
            tex(cmd, id + "Shadow", shadow);
            place(cmd, id + "Shadow", -sh.pad(), -sh.pad(), sh.w(), sh.h());
            tex(cmd, id + "Back", "PennantBack_" + kind);
            tex(cmd, id + "Cloth", "Pennant_" + kind);
            int[] f = kit.get("Pennant_" + kind).face();
            place(cmd, id + "Face", f[0], f[1], f[2], f[2]);
            face(cmd, kit, id, p.face(), pics, f[0], f[1], f[2]);
            show(cmd, id + "Done", p.done() && !now);
            if (now) tagAt = x;
            x += c.w() + 12;
        }
        boolean tagged = tagAt >= 0 && tag != null;
        show(cmd, "#RpgRailTag", tagged);
        if (tagged) {
            Kit.Piece t = kit.get("TagGold");
            place(cmd, "#RpgRailTag", tagAt - 2 - t.pad(), 28 + large.h() + 2 - t.pad(), 96 + 2 * t.pad(), 26 + 2 * t.pad());
            text(cmd, "#RpgRailTagText", tag);
        }
    }

    // ================================================================================= the party's plates

    /** A member's plate: where it stands among n (the acting one stands out to the right), and who it is. */
    static void partyRow(UICommandBuilder cmd, Kit kit, int i, int n, boolean shown, boolean acting, String name, String role, int level,
                         Face face, boolean signature, Pics pics) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        show(cmd, id, shown);
        if (!shown) return;
        partyActing(cmd, i, n, acting);
        face(cmd, kit, id, face, pics, PLATE_FACE, PLATE_FACE, PLATE_FACE_SIDE);
        text(cmd, id + "Name", name);
        text(cmd, id + "Role", role);
        text(cmd, id + "LvText", Integer.toString(level));
        show(cmd, id + "SigBack", signature);
        show(cmd, id + "SigText", signature);
    }

    static void partyActing(UICommandBuilder cmd, int i, int n, boolean acting) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        place(cmd, id, acting ? 40 : 24, PARTY_H - 8 - PLATE_H - 70 * (n - 1 - i), PLATE_W, PLATE_H);
        tex(cmd, id + "Panel", acting ? "PanelPartyNow" : "PanelParty");
        tex(cmd, id + "Edge", acting ? "FaceEdgeNow" : "FaceEdge");
    }

    static void partyHp(UICommandBuilder cmd, Kit kit, int i, int hp, int max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        fill(cmd, kit, id + "Hp", "FillHp", HP_W, hp, max);
        text(cmd, id + "HpNow", Integer.toString(hp));
        text(cmd, id + "HpMax", "/" + max);
        colour(cmd, id + "HpNow", hp * 5 <= max ? RED : INK);
    }

    /** What a member has just lost, draining behind its health. */
    static void partyLoss(UICommandBuilder cmd, Kit kit, int i, double value, int max) {
        if (i < PARTY_ROWS) fill(cmd, kit, "#RpgP" + i + "HpLoss", "FillLost", HP_W, value, max);
    }

    static void partyMana(UICommandBuilder cmd, Kit kit, int i, double mana, double max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        fill(cmd, kit, id + "Mp", "FillMp", HP_W, mana, max);
        text(cmd, id + "MpText", Math.round(mana) + "/" + Math.round(max));
    }

    static void partyCharge(UICommandBuilder cmd, Kit kit, int i, double charge) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        fill(cmd, kit, id + "Sig", "FillSig", SIG_W, charge, 100);
        text(cmd, id + "SigText", Math.round(Math.max(0, charge)) + "%");
    }

    /** (R6) Does a member's tag hold this text: its 20 px of edge and 8 px a letter inside the 104 px before the Signature's charge? */
    static boolean partyTagFits(String status) {
        return 20 + 8 * status.length() <= 104;
    }

    /** A status on a member's plate (TAUNT, BURN +1 ...), or none: a tag as wide as its word, after the name. */
    static void partyTag(UICommandBuilder cmd, Kit kit, int i, String status) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i + "Tag";
        show(cmd, id, status != null);
        if (status == null) return;
        Kit.Piece t = kit.get("TagAlly");
        int w = Math.min(104, Math.max(48, 20 + 8 * status.length()));          // it ends before the Signature's charge
        place(cmd, id, 196 - t.pad(), 4 - t.pad(), w + 2 * t.pad(), 20 + 2 * t.pad());
        text(cmd, id + "Text", status);
    }

    /** A number over a member's plate (its own character takes no real damage, so the game shows none), or "" to clear it. */
    static void partyPop(UICommandBuilder cmd, int i, String text, String hex) {
        if (i >= PARTY_ROWS) return;
        text(cmd, "#RpgP" + i + "Pop", text);
        if (hex != null) colour(cmd, "#RpgP" + i + "Pop", hex);
    }

    // ================================================================================= the skill bar

    static int cellLeft(int i) {
        int x0 = BAR_PANEL_LEFT + (BAR_PANEL_W - (KEYS * CELL + (KEYS - 1) * 20 + 16)) / 2;
        return x0 + 92 * i + (i >= 6 ? 16 : 0);
    }

    /** The bar's own place: centred, its Bottom given (it slides between BAR_OUT and BAR_IN). */
    static void barAt(UICommandBuilder cmd, int bottom) {
        Anchor a = new Anchor();
        a.setBottom(Value.of(bottom));
        a.setWidth(Value.of(BAR_W));
        a.setHeight(Value.of(BAR_H));
        cmd.setObject("#RpgBar.Anchor", a);
    }

    static void barShown(UICommandBuilder cmd, boolean shown) {
        show(cmd, "#RpgBar", shown);
    }

    static void cardShown(UICommandBuilder cmd, boolean shown) {
        show(cmd, "#RpgCard", shown);
    }

    static void cell(UICommandBuilder cmd, Kit kit, int i, Cell c, boolean chosen) {
        if (i >= KEYS) return;
        String id = "#RpgK" + i;
        place(cmd, id, cellLeft(i), CELL_TOP - (chosen ? CELL_UP : 0), CELL, CELL);
        show(cmd, id + "Slot", chosen);
        tex(cmd, id + "Shadow", chosen ? "CellShadowUp" : "CellShadow");
        tex(cmd, id + "Pic", c.piece());
        show(cmd, id + "Veil", c.veil());
        tex(cmd, id + "Key", (c.keyOn() ? "Key_" : "KeyOff_") + (i + 1));
        cellCost(cmd, kit, i, c.cost(), c.costColour());
        boolean bar = c.charge() >= 0;
        show(cmd, id + "SigBack", bar);
        if (bar) fill(cmd, kit, id + "Sig", "FillSig", CELL_SIG_W, c.charge(), 100);
        text(cmd, "#RpgN" + i, c.name());
        colour(cmd, "#RpgN" + i, chosen && c.keyOn() ? GOLD : c.keyOn() ? INK : DIM);
    }

    /** A cell's cost on the tag over its foot (a tag two letters wide, or four); none for a locked cell. */
    static void cellCost(UICommandBuilder cmd, Kit kit, int i, String cost, String hex) {
        if (i >= KEYS) return;
        String id = "#RpgK" + i;
        boolean tag = cost != null && !cost.isEmpty();
        show(cmd, id + "Tag", tag);
        if (!tag) return;
        int w = cost.length() <= 2 ? 34 : 44;
        Kit.Piece t = kit.get("Tag");
        place(cmd, id + "Tag", (CELL - w) / 2 - t.pad(), CELL - 9 - t.pad(), w + 2 * t.pad(), 20 + 2 * t.pad());
        text(cmd, id + "Cost", cost);
        colour(cmd, id + "Cost", hex == null ? INK : hex);
    }

    static void card(UICommandBuilder cmd, Kit kit, Card c) {
        tex(cmd, "#RpgCardPic", c.piece());
        String word = "Word_" + Kit.key(c.title());
        boolean baked = kit.has(word);
        show(cmd, "#RpgCardWord", baked);
        show(cmd, "#RpgCardTitle", !baked);
        if (baked) {
            Kit.Piece w = kit.get(word);
            tex(cmd, "#RpgCardWord", word);
            place(cmd, "#RpgCardWord", CARD_X + 100, CARD_Y + 8, w.w(), w.h());
        } else {
            text(cmd, "#RpgCardTitle", c.title());
        }
        text(cmd, "#RpgCardKind", c.kind());
        for (int i = 0; i < CARD_LINES; i++) {
            String id = "#RpgCardL" + i;
            Line l = i < c.lines().size() ? c.lines().get(i) : null;
            show(cmd, id, l != null);
            if (l == null) continue;
            text(cmd, id + "Name", l.name());
            text(cmd, id + "Mark", "»");
            text(cmd, id + "Value", l.value());
            colour(cmd, id + "Value", l.colour() == null ? INK : l.colour());
        }
        text(cmd, "#RpgCardDo", c.todo());
        text(cmd, "#RpgCardNote", c.note());
    }

    // ================================================================================= the ribbon

    /** A move's name across the top while it plays (null takes it away): the baked word if the kit has it, else live text. */
    static void ribbon(UICommandBuilder cmd, Kit kit, String move) {
        ribbon(cmd, kit, move, null);
    }

    /** The most letters and spaces the ribbon's one line holds (26 px, spaced 3: "Fireball  7 · needs 6" fits). */
    static final int RIBBON_LINE = 22;
    /** The widest the ribbon's second line holds: its 420 px at the 16 pt letters with their spacing, about 12 px a letter. */
    static final int RIBBON_DIE = 34;

    /**
     * A move's name and its die (null: the name alone). Both on one line where they fit it; else the name above and the
     * die below in smaller letters (the first d20 fights in the game cut "Heavy Blow 12 · nee...": Dec 12).
     */
    static void ribbon(UICommandBuilder cmd, Kit kit, String move, String die) {
        show(cmd, "#RpgRibbon", move != null);
        if (move == null) return;
        boolean two = die != null && move.length() + 2 + die.length() > RIBBON_LINE;
        show(cmd, "#RpgRibbonName", two);
        show(cmd, "#RpgRibbonDie", two);
        if (two) {
            show(cmd, "#RpgRibbonWord", false);
            show(cmd, "#RpgRibbonText", false);
            text(cmd, "#RpgRibbonName", move);
            text(cmd, "#RpgRibbonDie", die);
            return;
        }
        if (die != null) move = move + "  " + die;
        String caps = "Caps_" + Kit.key(move);
        boolean baked = kit.has(caps);
        show(cmd, "#RpgRibbonWord", baked);
        show(cmd, "#RpgRibbonText", !baked);
        if (baked) {
            Kit.Piece w = kit.get(caps), r = kit.get("PanelRibbon");
            tex(cmd, "#RpgRibbonWord", caps);
            place(cmd, "#RpgRibbonWord", (r.w() - w.w()) / 2, r.pad() + (r.h() - 2 * r.pad() - w.h()) / 2 - 2, w.w(), w.h());
        } else {
            text(cmd, "#RpgRibbonText", move);
        }
    }

    // ================================================================================= the enemies' plates

    /**
     * The docked column: each plate under the one before, a hidden one closing up; the aimed one larger and drawn out.
     * The plates are the shown enemies' in their order: one that fell gives its place up, so what a splitting elite
     * leaves (two for one, 0.1.34) still finds a plate among the FOES.
     */
    /**
     * Where each enemy's docked plate stands on the screen (1920 by 1080), as foes() lays them: {left, top, width,
     * height} for each of the list's foes in order, null for one that is not shown. What a click on a plate is read
     * against (Input.plateAt), and held to foes() by UiMarkupTest.
     */
    static int[][] foeRects(List<Foe> all) {
        int[][] out = new int[all.size()][];
        int y = 20, shown = 0;
        for (int i = 0; i < all.size(); i++) {
            Foe f = all.get(i);
            if (!f.shown() || shown >= FOES) continue;
            shown++;
            boolean aim = f.aimed();
            int w = (aim ? 252 : 204) + Math.max(0, f.name().length() - 8) * (aim ? 9 : 8);
            int h = aim ? 60 : 46;
            out[i] = new int[]{1920 - FOES_W + FOES_W - 24 - w - (aim ? 16 : 0), FOES_TOP + y, w, h};
            y += h + 8 + (f.status() != null ? 20 : 0);
        }
        return out;
    }

    /** The enemies' column's top on the screen (tools/hud_ui.py: RpgFoes at top 8). */
    static final int FOES_TOP = 8;

    /** Where party row i stands on the screen (1920 by 1080; tools/hud_ui.py's party rows, with room for the acting one's step out). */
    static int[] partyRect(int i) {
        return new int[]{24, 1080 - 70 * (PARTY_ROWS - i), PLATE_W + 24, PLATE_H};
    }

    /** A plate's width as foes() lays it out: wider when aimed, and for a long name. */
    static int plateW(String name, boolean aim) {
        return (aim ? 252 : 204) + Math.max(0, name.length() - 8) * (aim ? 9 : 8);
    }

    /** A tag's width as foes() lays it out: as wide as its words. */
    static int tagW(String text) {
        return Math.max(56, 22 + 7 * text.length());
    }

    /** The tag fits under its plate: it starts 24 in, and ends inside the plate. */
    static boolean tagFits(String name, boolean aim, String text) {
        return 24 + tagW(text) <= plateW(name, aim);
    }

    static void foes(UICommandBuilder cmd, Kit kit, List<Foe> all) {
        List<Foe> list = new java.util.ArrayList<>();
        for (Foe f : all) if (f.shown()) list.add(f);
        int y = 20;
        for (int j = 0; j < FOES; j++) {
            String id = "#RpgF" + j;
            Foe f = j < list.size() ? list.get(j) : null;
            boolean on = f != null && f.shown();
            show(cmd, id, on);
            if (!on) continue;
            boolean aim = f.aimed();
            int w = (aim ? 252 : 204) + Math.max(0, f.name().length() - 8) * (aim ? 9 : 8);
            int h = aim ? 60 : 46;
            place(cmd, id, FOES_W - 24 - w - (aim ? 16 : 0), y, w, h);
            show(cmd, id + "N", !aim);
            show(cmd, id + "A", aim);
            String v = id + (aim ? "A" : "N");
            Kit.Piece plate = kit.get(aim ? "PlateAim" : "PlateFoe");
            place(cmd, v + "Plate", -plate.pad(), -plate.pad(), w + 2 * plate.pad(), h + 2 * plate.pad());
            text(cmd, v + "Name", f.name());
            String bar = aim ? "AimHp" : "FoeHp";
            int tw = aim ? w - 84 : w - 70;
            place(cmd, v + "HpBack", 24, aim ? 33 : 27, tw, kit.get("Track" + bar).h());
            fill(cmd, kit, v + "HpLoss", "Fill" + bar, tw, f.loss(), f.maxHp());
            fill(cmd, kit, v + "Hp", "Fill" + bar, tw, f.hp(), f.maxHp());
            if (aim) {
                place(cmd, v + "Name", 26, 6, w - 26 - 136, 22);
                place(cmd, v + "HpNow", w - 70 - 62, 5, 60, 24);
                place(cmd, v + "HpMax", w - 70, 9, 36, 18);
                text(cmd, v + "HpNow", Integer.toString(f.hp()));
                text(cmd, v + "HpMax", "/" + f.maxHp());
            } else {
                place(cmd, v + "Name", 26, 4, w - 26 - 44, 20);
            }
            show(cmd, v + "Intent", f.intent() != null);
            if (f.intent() != null) {
                tex(cmd, v + "Intent", f.intent());
                if (aim) place(cmd, v + "Intent", w - 40, 22, 30, 30);
                else place(cmd, v + "Intent", w - 36, 12, 26, 26);
            }
            place(cmd, id + "Lv", -8, h / 2 - 14, 28, 28);
            text(cmd, id + "LvText", Integer.toString(f.level()));
            show(cmd, id + "At", f.at() != null);
            if (f.at() != null) {
                tex(cmd, id + "At", f.at());
                place(cmd, id + "At", w - 18, -12, 24, 24);
            }
            show(cmd, id + "Tag", f.status() != null);
            if (f.status() != null) {
                Kit.Piece t = kit.get("TagFire");
                int tagW = Math.max(56, 22 + 7 * f.status().length());           // as wide as its words: Burn; Rally, Burn
                place(cmd, id + "Tag", 24 - t.pad(), h + 4 - t.pad(), tagW + 2 * t.pad(), 22 + 2 * t.pad());
                text(cmd, id + "TagText", f.status());
            }
            y += h + 8 + (f.status() != null ? 20 : 0);
        }
    }
}
