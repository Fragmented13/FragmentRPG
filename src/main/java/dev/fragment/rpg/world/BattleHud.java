package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.Anchor;
import com.hypixel.hytale.server.core.ui.Value;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;

import java.util.ArrayList;
import java.util.List;

/**
 * The fight's interface (look 5 of the art pass, Dec 21: thin slate, gold for one thing at a time, no text under 16 px, no
 * text on a frame), built from the kit's textures by the markup tools/hud_ui.py writes (Hud/FragmentRPG/*.ui): the turn
 * rail that rolls, the party's plates, the enemies' plates docked down the right edge, the ribbon, the skill bar and the
 * move's card in sentences. What stands over the bodies is Marks (what each enemy means to do) and Pops (a blow's number).
 * Every method here only adds commands to a builder; the caller sends them (a panel that moves or fills does it in steps
 * the caller sends 45 ms apart: the server's panels change in steps, not smoothly). Places come from rpg/hud.json (Places),
 * which the markup's own generator writes: no place is typed here. UiMarkupTest runs every method and looks each id and
 * each texture up, and holds every line to its box.
 */
final class BattleHud extends CustomUIHud {
    static final String KEY = "FragmentRPG:Battle";
    static final String DIR = "Hud/FragmentRPG/";
    static final String[] FILES = {"Marks.ui", "Rail.ui", "Party.ui", "Foes.ui", "Ribbon.ui", "Bar.ui", "Card.ui", "Pops.ui"};
    static final int PENNANTS = 13, PARTY_ROWS = 4, KEYS = 9, FOES = 9, STATUSES = 4, CHARGES = 5, SAY = 4, MORE = 7;

    /** Where the skill bar rests (its Bottom), and where it waits off the screen. */
    static final int BAR_IN = 0, BAR_OUT = -230;
    /** How far the chosen cell stands up, and how far the acting member's plate steps out. */
    static final int CELL_UP = 12, PLATE_STEP = 12;

    // ---- the colours of live text, as the markup has them
    static final String INK = "#f2ead6", DIM = "#a4aec0", GOLD = "#e2ac4a", NUM = "#ffecbe", RED = "#ff7a66", BLUE = "#7cc4ff", GREEN = "#a6e88e", SIG = "#ffce60";

    /**
     * A unit's picture: one of the kit's own textures (a hero's portrait, a class's mark, a plain mark), or one of the game's
     * own by its path, with the square its head fills in it (x, y, side in the picture's 128 px) if look.json names one.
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

    /**
     * A cell of the skill bar: its picture; whether it can be used now, and if not why, in a word or two over it ("Lv 5",
     * "4 more"); what it costs and that cost's colour; its name; the Signature's charge from 0 to 100 (below 0: no pips).
     */
    record Cell(String piece, boolean open, String cost, String costColour, String name, String why, int charge) { }

    /** Something on a unit: its icon in the kit, and a count or null. */
    record Status(String piece, String count) { }

    /**
     * The card: a picture, a name (baked if the kit has the word), what it does in sentences, what it costs and whom it is
     * good against as chips (null: none), the spell it came from and that spell's picture (an evolved one; else null), the
     * small print a second look opens, what to do now, and a note.
     */
    record Card(String piece, String title, String say, String cost, String costColour, String good, String from, String fromPiece, List<String> more,
                String todo, String note) {
        /** A card with a picture, a name, sentences and what to do. */
        static Card plain(String piece, String title, String say, String todo, String note) {
            return new Card(piece, title, say, null, null, null, null, null, List.of(), todo, note);
        }

        Card with(String todo, String note) {
            return new Card(piece, title, say, cost, costColour, good, from, fromPiece, more, todo, note);
        }
    }

    /** An enemy's plate. against: 1 the raised move is good against it, -1 poor, 0 neither. */
    record Foe(String name, int hp, int maxHp, double loss, boolean lit, List<Status> on, int against, boolean shown) { }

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

    /** A 9-slice of the kit drawn w by h at left, top of its parent: its texture keeps its shadow, so it is laid its pad larger. */
    static void slab(UICommandBuilder cmd, Kit kit, String id, String piece, int left, int top, int w, int h) {
        int pad = kit.get(piece).pad();
        place(cmd, id, left - pad, top - pad, w + 2 * pad, h + 2 * pad);
    }

    /** A baked word laid in a box, no wider than it: a long one is drawn smaller. mid: centred in the box, else from its left. */
    static void word(UICommandBuilder cmd, Kit kit, String id, String piece, int left, int top, int w, int h, boolean mid) {
        Kit.Piece p = kit.get(piece);
        double k = Math.min(1.0, Math.min(w / (double) p.w(), h / (double) p.h()));
        int pw = (int) Math.round(p.w() * k), ph = (int) Math.round(p.h() * k);
        tex(cmd, id, piece);
        place(cmd, id, mid ? left + (w - pw) / 2 : left, top + (h - ph) / 2, pw, ph);
    }

    /** A name in a box that has both ways of saying it: #..Word (baked in gold) if the kit has it, else #..Title (live). */
    static void name(UICommandBuilder cmd, Kit kit, String id, String name, boolean mid) {
        String word = "Word_" + Kit.key(name);
        boolean baked = kit.has(word);
        show(cmd, id + "Word", baked);
        show(cmd, id + "Title", !baked);
        Places.At t = kit.places.at(id.substring(1) + "Title");
        if (baked) word(cmd, kit, id + "Word", word, t.left(), t.top(), t.w(), t.h(), mid);
        else text(cmd, id + "Title", name);
    }

    /**
     * A face in a slot that has both ways of showing one: #..Face (a kit texture) and #..Pic (one of the game's own
     * pictures, an AssetImage), in the square x, y, side of its slot. The kit has a face at two sizes (Face_ and FaceS_):
     * the client keeps no smaller copies of a texture, so a small place is given the small one.
     */
    static void face(UICommandBuilder cmd, Kit kit, String id, Face f, Pics pics, int x, int y, int side) {
        boolean pic = pics != Pics.NONE && f != null && f.asset() != null;
        if (pics != Pics.NONE) show(cmd, id + "Pic", pic);
        show(cmd, id + "Face", f != null && !pic);
        if (f == null) return;
        if (!pic) {
            if (f.piece() != null) tex(cmd, id + "Face", side <= 72 ? small(kit, f.piece()) : f.piece());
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

    /** The small copy of a face, if the kit has one; else the piece itself. */
    static String small(Kit kit, String piece) {
        String s = piece.startsWith("Face_") ? "FaceS_" + piece.substring(5) : piece;
        return kit.has(s) ? s : piece;
    }

    /**
     * A bar's fill (#id) at value of max, inside its track (#track), 1 px in. A fill narrower than its two borders would
     * tear, so a little is shown as 5 px and nothing as nothing.
     */
    static void fill(UICommandBuilder cmd, Kit kit, String id, String track, double value, double max) {
        Places.At t = kit.places.at(track.substring(1));
        int full = t.w() - 2;
        int w = max <= 0 ? 0 : (int) Math.round(full * Math.max(0, Math.min(1, value / max)));
        if (w > 0 && w < 5) w = 5;
        show(cmd, id, w > 0);
        if (w > 0) place(cmd, id, 1, 1, w, t.h() - 2);
    }

    /** Up to n icons of what is on a unit, each with its count; what has no place is left out from the end. */
    static void statuses(UICommandBuilder cmd, String id, int n, List<Status> on) {
        for (int j = 0; j < n; j++) {
            Status s = j < on.size() ? on.get(j) : null;
            show(cmd, id + "St" + j, s != null);
            if (s == null) continue;
            tex(cmd, id + "St" + j + "Pic", s.piece());
            text(cmd, id + "St" + j + "N", s.count());
        }
    }

    /** The Signature's charge as five pips: one for each fifth of it that is full. */
    static void charge(UICommandBuilder cmd, String id, double charge) {
        for (int j = 0; j < CHARGES; j++) tex(cmd, id + "C" + j, charge >= 20 * (j + 1) - 0.5 ? "Charge" : "ChargeOff");
    }

    // ================================================================================= the turn rail

    /** The size the rail's tag is set at (tools/hud_ui.py; UiMarkupTest measures every line at the markup's own size). */
    static final int TAG_PX = 18;

    /**
     * The whole rail: the round's number, then a pennant for each unit in the order they act from now on. It rolls: the
     * acting one (its index in the round's order, or -1) stands first, large, with a tag under it; then those who have not
     * acted; then a tablet with the next round's number, where the round turns; then those who have acted, in shade.
     */
    static void rail(UICommandBuilder cmd, Kit kit, int round, List<Pennant> order, int acting, String tag, Pics pics) {
        List<Pennant> row = new ArrayList<>();
        Pennant now = acting >= 0 && acting < order.size() ? order.get(acting) : null;
        if (now != null) row.add(now);
        for (int i = 0; i < order.size(); i++) if (i != acting && !order.get(i).done()) row.add(order.get(i));
        int turnAt = Math.min(row.size(), PENNANTS);
        for (int i = 0; i < order.size(); i++) if (i != acting && order.get(i).done()) row.add(order.get(i));
        int n = Math.min(row.size(), PENNANTS);

        Kit.Piece small = kit.get("Pennant_Ally"), large = kit.get("Pennant_NowAlly");
        Places.At box = kit.places.at("RpgRound"), turn = kit.places.at("RpgTurn"), slot = kit.places.at("RpgR0"), rail = kit.places.at("RpgRail");
        int gap = 8;
        // the row keeps one length whoever acts, and when nobody does (between rounds): room for one large pennant and for the
        // tablet is always counted, so that it never slides sideways as the turn passes along
        int total = n == 0 ? 0 : large.w() + (n - 1) * (small.w() + gap) + gap + turn.w();
        int left = (rail.w() - (box.w() + 16 + total)) / 2, x = left + box.w() + 16;
        show(cmd, "#RpgRound", n > 0);
        show(cmd, "#RpgRailBar", n > 0);
        show(cmd, "#RpgTurn", n > 0);
        round(cmd, kit, round, left, box);
        Kit.Piece bar = kit.get("Rail");
        slab(cmd, kit, "#RpgRailBar", "Rail", x - 8, slot.top() - 8, Math.max(20, total + 16), bar.h() - 2 * bar.pad());
        int tagX = -1;
        for (int i = 0; i <= PENNANTS; i++) {
            if (i == turnAt) {
                place(cmd, "#RpgTurn", x, turn.top(), turn.w(), turn.h());
                x += turn.w() + gap;
            }
            if (i == PENNANTS) break;
            String id = "#RpgR" + i;
            show(cmd, id, i < n);
            if (i >= n) continue;
            Pennant p = row.get(i);
            boolean big = p == now;
            if (big) tagX = x;
            x += pennant(cmd, kit, id, p, big, x, slot.top(), pics) + gap;
        }
        text(cmd, "#RpgTurnNo", Integer.toString(Math.max(0, Math.min(99, round + 1))));
        boolean tagged = tagX >= 0 && tag != null;
        show(cmd, "#RpgRailTag", tagged);
        if (tagged) {
            Places.At t = kit.places.at("RpgRailTag"), in = kit.places.at("RpgRailTagText");
            int w = Math.max(large.w(), kit.places.width(tag, TAG_PX) + 2 * in.left() + 6), tx = Math.max(0, tagX + large.w() / 2 - w / 2);
            place(cmd, "#RpgRailTag", tx, slot.top() + large.h() + 4, w, t.h());
            slab(cmd, kit, "#RpgRailTagPlate", "SlabGold", 0, 0, w, t.h());
            place(cmd, "#RpgRailTagText", in.left(), in.top(), w - 2 * in.left(), in.h());
            text(cmd, "#RpgRailTagText", tag);
        }
    }

    /** The round's number in its box, one digit or two, cut in the title face. */
    private static void round(UICommandBuilder cmd, Kit kit, int round, int left, Places.At box) {
        place(cmd, "#RpgRound", left, box.top(), box.w(), box.h());
        String digits = Integer.toString(Math.max(0, Math.min(99, round)));
        int dw = digits.length() - 1;
        for (int i = 0; i < digits.length(); i++) dw += kit.get("Digit_" + digits.charAt(i)).w();
        Places.At d0 = kit.places.at("RpgRoundD0");
        int mid = d0.top() + d0.h() / 2, dx = box.w() / 2 - dw / 2;
        for (int i = 0; i < 2; i++) {
            String id = "#RpgRoundD" + i;
            show(cmd, id, i < digits.length());
            if (i >= digits.length()) continue;
            String name = "Digit_" + digits.charAt(i);
            Kit.Piece d = kit.get(name);
            tex(cmd, id, name);
            place(cmd, id, dx, mid - d.h() / 2, d.w(), d.h());
            dx += d.w() + 1;
        }
    }

    /** One pennant of the rail at x; returns its width. */
    private static int pennant(UICommandBuilder cmd, Kit kit, String id, Pennant p, boolean big, int x, int y, Pics pics) {
        String side = p.foe() ? "Foe" : "Ally", kind = (big ? "Now" : "") + side;
        Kit.Piece c = kit.get("Pennant_" + kind), sh = kit.get("PennantShadow_" + kind);
        place(cmd, id, x, y, c.w(), c.h());
        tex(cmd, id + "Shadow", "PennantShadow_" + kind);
        place(cmd, id + "Shadow", -sh.pad(), -sh.pad(), sh.w(), sh.h());
        tex(cmd, id + "Back", "PennantBack_" + kind);
        tex(cmd, id + "Cloth", "Pennant_" + kind);
        int[] f = c.face();
        place(cmd, id + "Face", f[0], f[1], f[2], f[2]);
        face(cmd, kit, id, p.face(), pics, f[0], f[1], f[2]);
        boolean done = p.done() && !big;
        show(cmd, id + "Done", done);
        if (done) tex(cmd, id + "Done", "PennantDone_" + side);
        return c.w();
    }

    // ================================================================================= the party's plates

    /** A member's plate: where it stands among n (the acting one steps out, in gold), its name, its face, and whether it has a Signature. */
    static void partyRow(UICommandBuilder cmd, Kit kit, int i, int n, boolean shown, boolean acting, String name, Face face, boolean signature, Pics pics) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        show(cmd, id, shown);
        if (!shown) return;
        partyActing(cmd, kit, i, n, acting);
        Places.At f = kit.places.at("RpgP" + i + "Face");
        face(cmd, kit, id, face, pics, f.left(), f.top(), f.w());
        text(cmd, id + "Name", name);
        for (int j = 0; j < CHARGES; j++) show(cmd, id + "C" + j, signature);
    }

    /** Which of the markup's four rows member i of n stands on: a small party stands at the foot. */
    private static String row(int i, int n) {
        return "RpgP" + Math.max(i, Math.min(PARTY_ROWS - 1, PARTY_ROWS - Math.min(n, PARTY_ROWS) + i));
    }

    static void partyActing(UICommandBuilder cmd, Kit kit, int i, int n, boolean acting) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        Places.At at = kit.places.at(row(i, n));
        place(cmd, id, at.left() + (acting ? PLATE_STEP : 0), at.top(), at.w(), at.h());
        show(cmd, id + "Plate", !acting);
        show(cmd, id + "On", acting);
        colour(cmd, id + "Name", acting ? NUM : INK);
    }

    static void partyHp(UICommandBuilder cmd, Kit kit, int i, int hp, int max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        fill(cmd, kit, id + "Hp", id + "HpBack", hp, max);
        text(cmd, id + "HpNow", Integer.toString(hp));
        text(cmd, id + "HpMax", "/" + max);
        colour(cmd, id + "HpNow", hp * 5 <= max ? RED : INK);
    }

    /** What a member has just lost, draining behind its health. */
    static void partyLoss(UICommandBuilder cmd, Kit kit, int i, double value, int max) {
        if (i < PARTY_ROWS) fill(cmd, kit, "#RpgP" + i + "HpLoss", "#RpgP" + i + "HpBack", value, max);
    }

    static void partyMana(UICommandBuilder cmd, Kit kit, int i, double mana, double max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        fill(cmd, kit, id + "Mp", id + "MpBack", mana, max);
        text(cmd, id + "MpText", Math.round(mana) + "/" + Math.round(max));
    }

    static void partyCharge(UICommandBuilder cmd, int i, double charge) {
        if (i < PARTY_ROWS) charge(cmd, "#RpgP" + i, charge);
    }

    /** What is on a member, as icons after its plate. */
    static void partyStatuses(UICommandBuilder cmd, int i, List<Status> on) {
        if (i < PARTY_ROWS) statuses(cmd, "#RpgP" + i, STATUSES, on);
    }

    /** What the enemies' shown moves would take from a member together, if they all hit; 0 for nothing. */
    static void partyIncoming(UICommandBuilder cmd, int i, int amount) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i + "In";
        show(cmd, id, amount > 0);
        if (amount > 0) text(cmd, id + "Text", Integer.toString(Math.min(999, amount)));
    }

    // ================================================================================= the skill bar

    /** The bar's own place: centred, its Bottom given (it slides between BAR_OUT and BAR_IN). */
    static void barAt(UICommandBuilder cmd, Kit kit, int bottom) {
        Places.At bar = kit.places.at("RpgBar");
        Anchor a = new Anchor();
        a.setBottom(Value.of(bottom));
        a.setWidth(Value.of(bar.w()));
        a.setHeight(Value.of(bar.h()));
        cmd.setObject("#RpgBar.Anchor", a);
    }

    static void barShown(UICommandBuilder cmd, boolean shown) {
        show(cmd, "#RpgBar", shown);
    }

    static void cardShown(UICommandBuilder cmd, boolean shown) {
        show(cmd, "#RpgCard", shown);
    }

    /** A cell of the bar in its own place, the chosen one standing up. */
    static void cell(UICommandBuilder cmd, Kit kit, int i, Cell c, boolean chosen) {
        if (i >= KEYS) return;
        cellAt(cmd, kit, i, kit.places.at("RpgK" + i).left(), chosen, c.name());
        String id = "#RpgK" + i;
        show(cmd, id + "Slot", chosen);
        tex(cmd, id + "Shadow", chosen ? "CellShadowUp" : "CellShadow");
        tex(cmd, id + "Pic", c.piece());
        show(cmd, id + "Veil", !c.open());
        boolean why = !c.open() && c.why() != null && !c.why().isEmpty();
        show(cmd, id + "Why", why);
        if (why) text(cmd, id + "Why", c.why());
        tex(cmd, id + "Key", (chosen ? "KeyOn_" : c.open() ? "Key_" : "KeyOff_") + (i + 1));
        cellCost(cmd, kit, i, c.cost(), c.costColour());
        if (i == Deck.SIGNATURE) {
            boolean pips = c.charge() >= 0;
            show(cmd, id + "PipPlate", pips);
            for (int j = 0; j < CHARGES; j++) show(cmd, id + "C" + j, pips);
            if (pips) charge(cmd, id, c.charge());
        }
        cellName(cmd, kit, i, c.name(), chosen && c.open() ? NUM : c.open() ? INK : DIM);
    }

    /** A cell's name under it: on one line where it fits its place, else on two. */
    private static void cellName(UICommandBuilder cmd, Kit kit, int i, String name, String hex) {
        Places.At one = kit.places.at("RpgN" + i);
        List<String> l = name == null || name.isEmpty() ? List.of("") : kit.places.even(name, CHIP_PX, one.w() - 10, 2);
        if (l == null) l = List.of(name);
        text(cmd, "#RpgN" + i, l.get(0));
        colour(cmd, "#RpgN" + i, hex);
        show(cmd, "#RpgM" + i, l.size() > 1);
        if (l.size() > 1) {
            text(cmd, "#RpgM" + i, l.get(1));
            colour(cmd, "#RpgM" + i, hex);
        }
        nameAt(cmd, kit, i, kit.places.at("RpgK" + i).left(), l.size() > 1);
    }

    /** Where a cell's name stands: its first line in the middle of the place, or a little up where a second follows. */
    private static void nameAt(UICommandBuilder cmd, Kit kit, int i, int left, boolean two) {
        Places.At cell = kit.places.at("RpgK" + i), n = kit.places.at("RpgN" + i), m = kit.places.at("RpgM" + i);
        place(cmd, "#RpgN" + i, left + n.left() - cell.left(), n.top() - (two ? 9 : 0), n.w(), n.h());
        place(cmd, "#RpgM" + i, left + m.left() - cell.left(), m.top(), m.w(), m.h());
    }

    /** A cell moved along the bar, its name with it (the road's question has fewer cells, centred). name: as it is written there. */
    static void cellAt(UICommandBuilder cmd, Kit kit, int i, int left, boolean up, String name) {
        Places.At at = kit.places.at("RpgK" + i);
        place(cmd, "#RpgK" + i, left, at.top() - (up ? CELL_UP : 0), at.w(), at.h());
        nameAt(cmd, kit, i, left, name != null && !name.isEmpty() && !kit.places.fits(name, CHIP_PX, kit.places.at("RpgN" + i).w() - 10) && name.indexOf(' ') > 0);
    }

    /** A cell's cost on the tag over its foot, as wide as it needs; none for null. */
    static void cellCost(UICommandBuilder cmd, Kit kit, int i, String cost, String hex) {
        if (i >= KEYS) return;
        String id = "#RpgK" + i;
        boolean tag = cost != null && !cost.isEmpty();
        show(cmd, id + "Tag", tag);
        if (!tag) return;
        Places.At t = kit.places.at("RpgK" + i + "Tag");
        int w = Math.max(32, kit.places.width(cost, CHIP_PX) + 16);
        place(cmd, id + "Tag", (kit.places.at("RpgK" + i).w() - w) / 2, t.top(), w, t.h());
        slab(cmd, kit, id + "TagPlate", "Pill", 0, 0, w, t.h());
        place(cmd, id + "Cost", 0, 0, w, t.h() - 1);
        text(cmd, id + "Cost", cost);
        colour(cmd, id + "Cost", hex == null ? INK : hex);
    }

    // ================================================================================= the move's card

    /** The sizes the card's texts are set at (tools/hud_ui.py). */
    static final int SAY_PX = 18, MORE_PX = 17, CHIP_PX = 16;

    /** The card, its small print open or not. */
    static void card(UICommandBuilder cmd, Kit kit, Card c, boolean open) {
        Places p = kit.places;
        tex(cmd, "#RpgCardPic", c.piece());
        name(cmd, kit, "#RpgCard", c.title(), false);
        int x = p.at("RpgCardCost").left(), y = p.at("RpgCardCost").top();
        boolean cost = c.cost() != null, from = c.from() != null, good = c.good() != null;
        show(cmd, "#RpgCardCost", cost);
        if (cost) x += chip(cmd, kit, "#RpgCardCost", BLUE.equals(c.costColour()), c.cost(), c.costColour() == null ? INK : c.costColour(), x, y) + 8;
        show(cmd, "#RpgCardFrom", from);
        if (from) {
            if (c.fromPiece() != null) tex(cmd, "#RpgCardFromPic", c.fromPiece());
            x += chip(cmd, kit, "#RpgCardFrom", true, c.from(), GOLD, x, y) + 8;
        }
        show(cmd, "#RpgCardGood", good);
        if (good) {                         // beside the others if there is room, else on a line of its own
            Places.At at = p.at("RpgCardGood");
            boolean beside = !cost && !from || x + chipW(kit, "#RpgCardGood", true, c.good()) <= p.at("RpgCardAll").w() - 16;
            chip(cmd, kit, "#RpgCardGood", true, c.good(), GREEN, beside ? x : at.left(), beside ? y : at.top());
        }
        List<String> lines = p.wrap(c.say() == null ? "" : c.say(), SAY_PX, p.at("RpgCardT0").w());
        for (int i = 0; i < SAY; i++) text(cmd, "#RpgCardT" + i, i < lines.size() ? lines.get(i) : "");
        Places.At foot = p.at("RpgCardDo"), end = p.at("RpgCardNote");
        boolean note = c.note() != null && !c.note().isEmpty();
        place(cmd, "#RpgCardDo", foot.left(), foot.top(), note ? foot.w() : end.left() + end.w() - foot.left(), foot.h());      // alone, it has the whole foot
        text(cmd, "#RpgCardDo", c.todo());
        text(cmd, "#RpgCardNote", c.note());
        more(cmd, kit, open ? c.more() : List.of());
    }

    /** A chip's width: its picture (or none), its words, and air. */
    private static int chipW(Kit kit, String id, boolean pic, String s) {
        return (pic ? kit.places.at(id.substring(1) + "Text").left() : 10) + kit.places.width(s, CHIP_PX) + 11;
    }

    /** A chip of the card at x, y of it; returns how wide it is. */
    private static int chip(UICommandBuilder cmd, Kit kit, String id, boolean pic, String s, String hex, int x, int y) {
        Places.At at = kit.places.at(id.substring(1)), t = kit.places.at(id.substring(1) + "Text");
        int w = chipW(kit, id, pic, s);
        place(cmd, id, x, y, w, at.h());
        slab(cmd, kit, id + "Plate", "Pill", 0, 0, w, at.h());
        show(cmd, id + "Pic", pic);
        place(cmd, id + "Text", pic ? t.left() : 10, t.top(), kit.places.width(s, CHIP_PX) + 4, t.h());
        text(cmd, id + "Text", s);
        colour(cmd, id + "Text", hex);
        return w;
    }

    /** The small print in its slab over the card, each line broken to fit; an empty list takes it away. */
    static void more(UICommandBuilder cmd, Kit kit, List<String> small) {
        Places p = kit.places;
        List<String> lines = new ArrayList<>();
        for (String s : small) {
            List<String> l = p.wrap(s, MORE_PX, p.at("RpgMoreL0").w());
            if (lines.size() + l.size() > MORE) break;
            lines.addAll(l);
        }
        show(cmd, "#RpgMore", !lines.isEmpty());
        if (lines.isEmpty()) return;
        Places.At all = p.at("RpgMore"), first = p.at("RpgMoreL0"), card = p.at("RpgCardAll");
        int h = first.top() + lines.size() * first.h() + 14;
        place(cmd, "#RpgMore", all.left(), card.top() - 8 - h, all.w(), h);
        slab(cmd, kit, "#RpgMorePlate", "Slab", 0, 0, all.w(), h);
        for (int i = 0; i < MORE; i++) {
            show(cmd, "#RpgMoreL" + i, i < lines.size());
            if (i < lines.size()) text(cmd, "#RpgMoreL" + i, lines.get(i));
        }
    }

    // ================================================================================= the ribbon

    /** The sizes the ribbon is set at: its one line, its name over a die, that die. */
    static final int RIBBON_PX = 28, NAME_PX = 22, DIE_PX = 18;

    /**
     * What is said across the top (nothing said takes it away): a picture (or null), a name, and under it a second line, a move's
     * die (or null: the first line alone, as large as it fits). A result (Victory, Defeat) is the kit's own great word and nothing
     * else.
     */
    static void ribbon(UICommandBuilder cmd, Kit kit, String piece, String said, String die) {
        if (said == null) {
            said = die;
            die = null;
        }
        show(cmd, "#RpgRibbon", said != null);
        if (said == null) return;
        Places.At all = kit.places.at("RpgRibbon"), slab = kit.places.at("RpgRibbonAll");
        String great = "Big_" + Kit.key(said);
        boolean big = piece == null && die == null && kit.has(great);
        show(cmd, "#RpgRibbonBig", big);
        show(cmd, "#RpgRibbonAll", !big);
        if (big) {
            word(cmd, kit, "#RpgRibbonBig", great, 0, 0, all.w(), all.h(), true);
            return;
        }
        show(cmd, "#RpgRibbonPic", piece != null);
        show(cmd, "#RpgRibbonLip", piece != null);
        if (piece != null) tex(cmd, "#RpgRibbonPic", piece);
        int tx = piece != null ? kit.places.at("RpgRibbonText").left() : 20, room = slab.w() - tx - 22;
        // one line stands in the size it fits; two are a name and a smaller line under it
        String[] at = {"Text", "Name", "Die"};
        int[] px = {RIBBON_PX, NAME_PX, DIE_PX};
        int one = die != null ? 1 : kit.places.fits(said, RIBBON_PX, room) ? 0 : kit.places.fits(said, NAME_PX, room) ? 1 : 2;
        int w = Math.min(room, Math.max(kit.places.width(said, px[one]), die == null ? 0 : kit.places.width(die, DIE_PX))) + 6, wide = tx + w + 16;
        place(cmd, "#RpgRibbonAll", (all.w() - wide) / 2, 0, wide, slab.h());
        slab(cmd, kit, "#RpgRibbonPlate", "Slab", 0, 0, wide, slab.h());
        for (int i = 0; i < 3; i++) {
            boolean on = i == one || die != null && i == 2;
            show(cmd, "#RpgRibbon" + at[i], on);
            if (!on) continue;
            Places.At t = kit.places.at("RpgRibbon" + at[i]);
            place(cmd, "#RpgRibbon" + at[i], tx, die == null ? (slab.h() - t.h()) / 2 : t.top(), w, t.h());
            text(cmd, "#RpgRibbon" + at[i], cut(kit, i == one ? said : die, px[i], w));
        }
    }

    /** A line cut to what fits, at a word, with three dots. */
    static String cut(Kit kit, String s, int px, int w) {
        if (kit.places.fits(s, px, w)) return s;
        String t = s;
        while (t.indexOf(' ') > 0 && !kit.places.fits(t + "...", px, w)) t = t.substring(0, t.lastIndexOf(' '));
        return t + "...";
    }

    // ================================================================================= the enemies' plates

    /** The size an enemy's name and health are set at. */
    static final int FOE_PX = 18;

    /** Which docked plate each of the list's foes has, in order: the shown ones fill the column from its top; -1 for none. */
    private static int[] rows(List<Foe> all) {
        int[] out = new int[all.size()];
        int n = 0;
        for (int i = 0; i < all.size(); i++) out[i] = all.get(i).shown() && n < FOES ? n++ : -1;
        return out;
    }

    /**
     * Where each enemy's docked plate stands on the screen (1920 by 1080): {left, top, width, height} for each of the
     * list's foes in order, null for one that is not shown. What a click on a plate is read against (Input.plateAt).
     */
    static int[][] foeRects(Kit kit, List<Foe> all) {
        int[] row = rows(all);
        int[][] out = new int[all.size()][];
        for (int i = 0; i < row.length; i++) if (row[i] >= 0) out[i] = kit.places.screen("RpgF" + row[i]);
        return out;
    }

    /** Where party row i of n stands on the screen (1920 by 1080), with room for the acting one's step out. */
    static int[] partyRect(Kit kit, int i, int n) {
        int[] r = kit.places.screen(row(i, n));
        return new int[]{r[0], r[1], r[2] + PLATE_STEP, r[3]};
    }

    /**
     * The docked column: each plate under the one before, a fallen one closing up, so that what a splitting elite leaves (two
     * for one, 0.1.34) still finds a plate. The one acting or aimed at is lit; an arrow inside the plate, before the name, says
     * the raised move is good or poor against it.
     */
    static void foes(UICommandBuilder cmd, Kit kit, List<Foe> all) {
        int[] row = rows(all);
        Foe[] at = new Foe[FOES];
        for (int i = 0; i < row.length; i++) if (row[i] >= 0) at[row[i]] = all.get(i);
        for (int j = 0; j < FOES; j++) {
            String id = "#RpgF" + j;
            Foe f = at[j];
            show(cmd, id, f != null);
            if (f == null) continue;
            show(cmd, id + "Plate", !f.lit());
            show(cmd, id + "On", f.lit());
            show(cmd, id + "Good", f.against() > 0);
            show(cmd, id + "Bad", f.against() < 0);
            Places.At n = kit.places.at("RpgF" + j + "Name"), hp = kit.places.at("RpgF" + j + "HpNow");
            String health = Integer.toString(f.hp());
            int shift = f.against() == 0 ? 0 : 19, w = Math.min(n.w() - shift, hp.left() + hp.w() - kit.places.width(health, FOE_PX) - n.left() - shift - 6);
            place(cmd, id + "Name", n.left() + shift, n.top(), w, n.h());
            text(cmd, id + "Name", fit(kit, f.name(), FOE_PX, w));
            colour(cmd, id + "Name", f.lit() ? NUM : f.against() > 0 ? GREEN : f.against() < 0 ? DIM : INK);
            text(cmd, id + "HpNow", health);
            fill(cmd, kit, id + "HpLoss", id + "HpBack", f.loss(), f.maxHp());
            fill(cmd, kit, id + "Hp", id + "HpBack", f.hp(), f.maxHp());
            statuses(cmd, id, STATUSES, f.on());
        }
    }

    /** A name that fits w: whole, else without its first word ("Trork Doctor Witch" is "Doctor Witch"), else its last alone. */
    static String fit(Kit kit, String name, int px, int w) {
        String s = name;
        while (!kit.places.fits(s, px, w) && s.indexOf(' ') > 0) s = s.substring(s.indexOf(' ') + 1);
        return s;
    }
}
