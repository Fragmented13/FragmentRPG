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
    static final String[] FILES = {"Marks.ui", "Rail.ui", "Party.ui", "Foes.ui", "Ribbon.ui", "Bar.ui", "Card.ui", "Pops.ui", "Moment.ui", "Title.ui"};
    /** What lies over all that between the fights: a pick, a page of rows, the die in sight, the end of a run (PageView). */
    static final String[] PAGES = {"Panel.ui", "Tell.ui", "Pick.ui", "End.ui"};
    static final int PENNANTS = 13, PARTY_ROWS = 4, KEYS = 9, FOES = 9, STATUSES = 4, FOE_STATUSES = 3, CHARGES = 5, MORE = 7;

    /** Where the skill bar rests (its Bottom), and where it waits off the screen. */
    static final int BAR_IN = 0, BAR_OUT = -230;
    /** How far the chosen cell stands up, and how far the acting member's plate steps out. */
    static final int CELL_UP = 12, PLATE_STEP = 12;

    // ---- the colours of live text, as the markup has them
    static final String INK = "#f2ead6", DIM = "#a4aec0", GOLD = "#e2ac4a", NUM = "#ffecbe", RED = "#ff7a66", BLUE = "#7cc4ff", GREEN = "#a6e88e", SIG = "#ffce60";
    /** What a move does, and what explains it. */
    static final String BRIGHT = "#fbf6e8", CALM = "#ccd4e2";
    /** A blow's number that has no element, a Burn's, and a shield's. */
    static final String BLOW = "#ffc56a", BURN = "#ff9a4a", SHIELD = "#a8d4ff";
    /** What a member can still be brought to, beside its health, while a deep wound holds the rest. */
    static final String SCAR = "#e0aca0";

    /** The colour an element's numbers and word have; a blow with none is amber. */
    static String tint(dev.fragment.rpg.rules.Skill.Element e) {
        return e == null ? BLOW : switch (e) {
            case FIRE -> BURN;
            case ICE -> "#8fe0ff";
            case EARTH -> "#e0b880";
            case STORM -> "#c4b8ff";
            case LIGHT -> "#ffe27c";
            case VOID -> "#d3a4ff";
        };
    }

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
     * "4 more", which is mana and has its colour); what it costs and that cost's colour; its name; the Signature's charge from 0 to 100 (below 0: no pips).
     */
    record Cell(String piece, boolean open, String cost, String costColour, String name, String why, int charge, boolean evolved) {
        Cell(String piece, boolean open, String cost, String costColour, String name, String why, int charge) {
            this(piece, open, cost, costColour, name, why, charge, false);
        }

        /** Whether it is mana that it lacks, and how much: the first of its words. */
        String lack() {
            return !open && RED.equals(costColour) && why != null ? why.split(" ")[0] : null;
        }

        /** Whether it is still to be learnt: "Lv 7". */
        boolean later() {
            return !open && why != null && why.startsWith("Lv ");
        }
    }

    /** Something on a unit: its icon in the kit, and a count or null. */
    record Status(String piece, String count) { }

    /** One thing to know at a glance: a picture, a word or two, and their colour. */
    record Fact(String piece, String text, String colour) { }

    /**
     * The card: a picture, a name (baked if the kit has the word), what it does in sentences (a marked text, stage.Words: the first
     * says what happens, the rest explains it) and the colour of its own numbers; up to three facts (what it costs, whom it
     * reaches, its element); whom it is good against and the spell it came from (null: none); the small print a second look opens;
     * what to do now, and whether that is why it cannot be used; and a note.
     */
    record Card(String piece, String title, String say, String tint, List<Fact> facts, String good, String from, List<String> more, String todo, boolean stuck, String note) {
        /** A card with a picture, a name, sentences and what to do. */
        static Card plain(String piece, String title, String say, String todo, String note) {
            return new Card(piece, title, say, BLOW, List.of(), null, null, List.of(), todo, false, note);
        }

        Card with(String todo, String note) {
            return new Card(piece, title, say, tint, facts, good, from, more, todo, stuck, note);
        }

        /** The same card, saying why nothing happened. */
        Card refused(String why) {
            return new Card(piece, title, say, tint, facts, good, from, more, why, true, "");
        }
    }

    /**
     * An enemy's plate. against: 1 the raised move is good against it, -1 poor, 0 neither. trick: the word of its trick ("Door: 3 hits"),
     * "" while it has none to say; null with today's enemies, whose rows are laid as the markup has them. boss: what a boss and a mini boss
     * show beside that, in a block of their own at the column's head; null for all others.
     */
    record Foe(String name, int hp, int maxHp, double loss, boolean lit, List<Status> on, int against, boolean shown, String trick, Boss boss) {
        Foe(String name, int hp, int maxHp, double loss, boolean lit, List<Status> on, int against, boolean shown) {
            this(name, hp, maxHp, loss, lit, on, against, shown, null, null);
        }

        Foe(String name, int hp, int maxHp, double loss, boolean lit, List<Status> on, int against, boolean shown, String trick) {
            this(name, hp, maxHp, loss, lit, on, against, shown, trick, null);
        }
    }

    /**
     * What a boss shows. great: a land's own boss, not a mini boss; half: the share of his health where he changes (0: he does not), rages: he has;
     * pip: what builds up in him one by one ("Bloat", "Heat", "Blade"; null: nothing), on of of; omen: the blow he has wound up, or null.
     */
    record Boss(String key, boolean great, double half, boolean rages, String pip, int on, int of, Omen omen) { }

    /** A blow told a turn ahead: its name, its picture, how many turns until it falls (0: with his next), and the hits that break it: how many there still are of how many. */
    record Omen(String name, String piece, int wind, int pips, int brace) { }

    final Kit kit;
    /** Whether this one has the pages: a journey's has (its fights play on the same HUD), and a run's; a single fight's has none, for nothing is asked beside it. */
    final boolean pages;

    BattleHud(PlayerRef player, Kit kit, boolean pages) {
        super(player, KEY);
        this.kit = kit;
        this.pages = pages;
    }

    @Override
    protected void build(UICommandBuilder cmd) {
        for (String f : FILES) cmd.append(DIR + f);
        if (pages) for (String f : PAGES) cmd.append(DIR + f);
    }

    void send(UICommandBuilder cmd) {
        try {
            update(false, cmd);
        } catch (RuntimeException e) {
            Quiet.once("sending the battle panels", e);
        }
    }

    // ================================================================================= small things

    /** An element laid in its parent, in units of ours: one of the doors where they become the client's ({@link Zoom}), by the zoom of the root it stands in. */
    static void place(UICommandBuilder cmd, String id, double left, double top, double w, double h) {
        double z = Zoom.of(id);
        Anchor a = new Anchor();
        a.setLeft(Value.of(Zoom.out(left, z)));
        a.setTop(Value.of(Zoom.out(top, z)));
        a.setWidth(Value.of(Math.max(1, Zoom.out(w, z))));
        a.setHeight(Value.of(Math.max(1, Zoom.out(h, z))));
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

    /** The width a line of text is given: its own and a little more, because a small window sets each letter on a whole pixel. */
    static int roomy(Kit kit, String s, int px) {
        return (int) Math.ceil(kit.places.width(s, px) * 1.04) + 3;
    }

    /** One of the kit's textures as an element's Background (drawn to the element's own size). */
    static void tex(UICommandBuilder cmd, String id, String piece) {
        cmd.set(id + ".Background", Kit.path(piece));
    }

    /** A 9-slice of the kit drawn w by h at left, top of its parent: its texture keeps its shadow, so it is laid its pad larger. */
    static void slab(UICommandBuilder cmd, Kit kit, String id, String piece, double left, double top, double w, double h) {
        double pad = kit.get(piece).pad() * Zoom.ALL / Zoom.of(id);         // (a frame has one size of its own, whatever is drawn larger beside it)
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

    /** The same, from the left of a place the caller works out. */
    static void nameAt(UICommandBuilder cmd, Kit kit, String id, String name, int left, int top, int w, int h) {
        String word = "Word_" + Kit.key(name);
        boolean baked = kit.has(word);
        show(cmd, id + "Word", baked);
        show(cmd, id + "Title", !baked);
        if (baked) word(cmd, kit, id + "Word", word, left, top, w, h, false);
        else {
            place(cmd, id + "Title", left, top, w, h);
            text(cmd, id + "Title", name);
        }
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
     * A bar's fill (#id) at value of max, inside its track (#track), one of the client's units in. A fill narrower than its two borders would
     * tear, so a little is shown as 5 px and nothing as nothing.
     */
    static void fill(UICommandBuilder cmd, Kit kit, String id, String track, double value, double max) {
        Places.At t = kit.places.at(track.substring(1));
        fillIn(cmd, id, t.w(), t.h(), value, max);
    }

    /** The same in a track the caller has laid w by h. */
    private static void fillIn(UICommandBuilder cmd, String id, int tw, int th, double value, double max) {
        double full = tw - 2 * Zoom.HAIR, w = max <= 0 ? 0 : full * Math.max(0, Math.min(1, value / max));
        if (w > 0 && w < 5) w = 5;
        show(cmd, id, w > 0);
        if (w > 0) place(cmd, id, Zoom.HAIR, Zoom.HAIR, w, th - 2 * Zoom.HAIR);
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
        // (a short row begins no further in than this: who acts stands where they always do, clear of the die in the middle)
        int left = Math.min((rail.w() - (box.w() + 16 + total)) / 2, FIRST), x = left + box.w() + 16;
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
            int w = Math.max(large.w(), roomy(kit, tag, TAG_PX) + 2 * in.left()), tx = Math.max(0, tagX + large.w() / 2 - w / 2);
            place(cmd, "#RpgRailTag", tx, slot.top() + large.h() + 4, w, t.h());
            slab(cmd, kit, "#RpgRailTagPlate", "SlabGold", 0, 0, w, t.h());
            place(cmd, "#RpgRailTagText", in.left(), in.top(), w - 2 * in.left(), in.h());
            text(cmd, "#RpgRailTagText", tag);
        }
    }

    /** Where the rail's row begins at the furthest, in its own group. */
    static final int FIRST = 210;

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

    /** The sizes a plate's name and what stands beside it are set at. */
    static final int PLATE_PX = 19, KIND_PX = 16;

    /** A member's plate: where it stands among n (the acting one steps out, in gold), its name and what it is, its face, and whether it has a Signature. */
    static void partyRow(UICommandBuilder cmd, Kit kit, int i, int n, boolean shown, boolean acting, String name, String kind, Face face, boolean signature, Pics pics) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        show(cmd, id, shown);
        if (!shown) return;
        partyActing(cmd, kit, i, n, acting);
        Places.At f = kit.places.at("RpgP" + i + "Face");
        face(cmd, kit, id, face, pics, f.left(), f.top(), f.w());
        // the name whole, what it is beside it where there is room
        Places.At row = kit.places.at("RpgP" + i + "NameRow");
        String called = fit(kit, name, PLATE_PX, row.w());
        text(cmd, id + "Name", called);
        text(cmd, id + "Kind", kind != null && kit.places.width(called, PLATE_PX) + 6 + kit.places.width(kind, KIND_PX) <= row.w() ? kind : "");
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

    /**
     * (WOUNDS) The end of a member's bar that stays empty till the fight is over: hatched, behind a pale mark, and what stands beside the
     * health is what it can still be brought to.
     */
    static void partyWound(UICommandBuilder cmd, Kit kit, int i, int wound, int max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        boolean on = wound > 0;
        show(cmd, id + "HpWound", on);
        if (on) {
            int full = kit.places.at("RpgP" + i + "HpBack").w() - 2;            // however small, it is seen
            fill(cmd, kit, id + "HpRoom", id + "HpBack", Math.min(max - wound, max * (full - 5.0) / full), max);
        } else show(cmd, id + "HpRoom", false);
        text(cmd, id + "HpMax", "/" + (max - Math.max(0, wound)));
        colour(cmd, id + "HpMax", on ? SCAR : DIM);
    }

    /** What a member has just lost, draining behind its health. */
    static void partyLoss(UICommandBuilder cmd, Kit kit, int i, double value, int max) {
        if (i < PARTY_ROWS) fill(cmd, kit, "#RpgP" + i + "HpLoss", "#RpgP" + i + "HpBack", value, max);
    }

    static void partyMana(UICommandBuilder cmd, Kit kit, int i, double mana, double max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        fill(cmd, kit, id + "Mp", id + "MpBack", mana, max);
        text(cmd, id + "MpText", Long.toString(Math.round(mana)));
    }

    static void partyCharge(UICommandBuilder cmd, int i, double charge) {
        if (i < PARTY_ROWS) charge(cmd, "#RpgP" + i, charge);
    }

    /** What is on a member, as icons after its plate. */
    static void partyStatuses(UICommandBuilder cmd, Kit kit, int i, List<Status> on) {
        if (i >= PARTY_ROWS) return;
        statuses(cmd, "#RpgP" + i, STATUSES, on);
        // three have the room to be large; a fourth makes all of them smaller (the bar begins where they end)
        Places.At one = kit.places.at("RpgP" + i + "St0"), next = kit.places.at("RpgP" + i + "St1"), no = kit.places.at("RpgP" + i + "St0N");
        boolean large = on.size() < STATUSES;
        int side = large ? 36 : one.w(), pitch = large ? 38 : next.left() - one.left();
        for (int j = 0; j < Math.min(STATUSES, on.size()); j++) {
            place(cmd, "#RpgP" + i + "St" + j, one.left() + pitch * j, large ? 0 : one.top(), side, side);
            place(cmd, "#RpgP" + i + "St" + j + "N", side - no.w(), side - no.h() + 2, no.w(), no.h());
        }
    }

    /** What the enemies' shown moves would take from a member together, if they all hit; 0 for nothing. */
    static void partyIncoming(UICommandBuilder cmd, int i, int amount) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i + "In";
        show(cmd, id, amount > 0);
        if (amount > 0) text(cmd, id + "Text", Integer.toString(Math.min(999, amount)));
    }

    /**
     * What the raised move would give a member back: a fresh end on their bar and "+14" where the most they can have stands; a shield stands there in its own colour.
     * 0 puts back what stood there.
     */
    static void partyGain(UICommandBuilder cmd, Kit kit, int i, int amount, boolean shield, int hp, int max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        text(cmd, id + "HpMax", amount > 0 ? " +" + Math.min(999, amount) : "/" + max);
        colour(cmd, id + "HpMax", amount <= 0 ? DIM : shield ? BLUE : GREEN);
        if (amount > 0 && !shield) fill(cmd, kit, id + "HpGain", id + "HpBack", hp + amount, max);
        else show(cmd, id + "HpGain", false);
    }

    // ================================================================================= the skill bar

    /** The bar's own place: centred, its Bottom given (it slides between BAR_OUT and BAR_IN). */
    static void barAt(UICommandBuilder cmd, Kit kit, int bottom) {
        Places.At bar = kit.places.at("RpgBar");
        Anchor a = new Anchor();
        a.setBottom(Value.of(Zoom.out(bottom, Zoom.ALL)));
        a.setWidth(Value.of(Zoom.out(bar.w(), Zoom.ALL)));
        a.setHeight(Value.of(Zoom.out(bar.h(), Zoom.ALL)));
        cmd.setObject("#RpgBar.Anchor", a);
    }

    /** Whose skills the bar shows: their face in a ring over its left end, and what is said beside it on their class's cloth; nothing said takes it away (the road's question has no turn). */
    static void tab(UICommandBuilder cmd, Kit kit, String face, String cls, String said) {
        for (String id : new String[]{"#RpgTab", "#RpgTabFace", "#RpgTabName"}) show(cmd, id, said != null);
        if (said == null) return;
        tex(cmd, "#RpgTab", kit.has("Tab_" + cls) ? "Tab_" + cls : "Tab_Band");
        tex(cmd, "#RpgTabFace", face);
        text(cmd, "#RpgTabName", said);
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
        cellAt(cmd, kit, i, kit.places.at("RpgK" + i).left(), chosen);
        String id = "#RpgK" + i;
        show(cmd, id + "Slot", chosen);
        tex(cmd, id + "Shadow", chosen ? "CellShadowUp" : "CellShadow");
        tex(cmd, id + "Pic", c.piece());
        show(cmd, id + "Veil", !c.open());
        // why it is shut: a drop with the mana that is missing, a lock over its level, or a word
        String lack = c.lack();
        boolean why = !c.open() && c.why() != null && !c.why().isEmpty() && lack == null && !c.later();
        show(cmd, id + "Why", why);
        if (why) text(cmd, id + "Why", c.why());
        show(cmd, id + "Poor", lack != null);
        show(cmd, id + "Lack", lack != null);
        if (lack != null) text(cmd, id + "Lack", lack);
        show(cmd, id + "Shut", c.later());
        show(cmd, id + "Lv", c.later());
        if (c.later()) text(cmd, id + "Lv", c.why());
        show(cmd, id + "Evo", c.evolved());
        tex(cmd, id + "Key", (chosen ? "KeyOn_" : c.open() ? "Key_" : "KeyOff_") + (i + 1));
        cellCost(cmd, kit, i, c.cost(), c.costColour());
        if (i == Deck.SIGNATURE) {
            boolean pips = c.charge() >= 0;
            show(cmd, id + "Blaze", c.charge() >= 100);
            show(cmd, id + "PipPlate", pips);
            for (int j = 0; j < CHARGES; j++) show(cmd, id + "C" + j, pips);
            if (pips) charge(cmd, id, c.charge());
        }
        cellName(cmd, kit, i, c.name(), chosen && c.open() ? NUM : c.open() ? INK : DIM);
    }

    /** The sizes a cell's name and its cost are set at. */
    static final int NAMED_PX = 18, COST_PX = 18;

    /** A cell's name under it: on one line where it fits its place, else on two; a single word too long for that, smaller. */
    private static void cellName(UICommandBuilder cmd, Kit kit, int i, String name, String hex) {
        Places.At one = kit.places.at("RpgN" + i);
        String said = name == null ? "" : name;
        List<String> l = said.isEmpty() ? List.of("") : kit.places.even(said, NAMED_PX, one.w() - 4, 2);
        boolean small = l == null || l.stream().anyMatch(x -> !kit.places.fits(x, NAMED_PX, one.w() - 2)), two = !small && l.size() > 1;
        show(cmd, "#RpgN" + i, !small);
        show(cmd, "#RpgM" + i, two);
        show(cmd, "#RpgNs" + i, small);
        String[] ids = {small ? "#RpgNs" + i : "#RpgN" + i, "#RpgM" + i};
        for (int j = 0; j < (two ? 2 : 1); j++) {
            text(cmd, ids[j], small ? said : l.get(j));
            colour(cmd, ids[j], hex);
        }
        if (!small) place(cmd, ids[0], one.left(), two ? 0 : one.top(), one.w(), one.h());
    }

    /** A cell moved along the bar, its name with it (the road's question has fewer cells, centred). */
    static void cellAt(UICommandBuilder cmd, Kit kit, int i, int left, boolean up) {
        Places.At at = kit.places.at("RpgK" + i), n = kit.places.at("RpgName" + i);
        place(cmd, "#RpgK" + i, left, at.top() - (up ? CELL_UP : 0), at.w(), at.h());
        place(cmd, "#RpgName" + i, left + n.left() - at.left(), n.top(), n.w(), n.h());
    }

    /** A cell's cost on the tag over its foot, as wide as it needs; none for null. */
    static void cellCost(UICommandBuilder cmd, Kit kit, int i, String cost, String hex) {
        if (i >= KEYS) return;
        String id = "#RpgK" + i;
        boolean tag = cost != null && !cost.isEmpty();
        show(cmd, id + "Tag", tag);
        if (!tag) return;
        Places.At t = kit.places.at("RpgK" + i + "Tag");
        int w = Math.max(34, roomy(kit, cost, COST_PX) + 12);
        place(cmd, id + "Tag", (kit.places.at("RpgK" + i).w() - w) / 2, t.top(), w, t.h());
        slab(cmd, kit, id + "TagPlate", "Pill", 0, 0, w, t.h());
        place(cmd, id + "Cost", 0, 0, w, t.h() - 1);
        text(cmd, id + "Cost", cost);
        colour(cmd, id + "Cost", hex == null ? INK : hex);
    }

    // ================================================================================= the move's card

    /** The sizes the card's texts are set at (tools/hud_ui.py), how high their lines are, and how many lines and facts there are. */
    static final int SAY_PX = 21, WHY_PX = 17, SAY_LINE = 27, WHY_LINE = 23, SAYS = 4, WHYS = 5, FACT_PX = 17, MORE_PX = 17, CHIP_PX = 16;
    private static final String[] FACTS = {"Cost", "Reach", "El"};

    /** The card, its small print open or not. It is as tall as its text; its foot stays where the markup has it. */
    static void card(UICommandBuilder cmd, Kit kit, Card c, boolean open) {
        Places p = kit.places;
        Places.At all = p.at("RpgCardAll"), pic = p.at("RpgCardPic"), t = p.at("RpgCardTitle");
        tex(cmd, "#RpgCardPic", c.piece());
        // beside the picture, about its middle: the name, the spell it came from, whom it is good against
        boolean from = c.from() != null, good = c.good() != null;
        int block = t.h() + (from ? 22 : 0) + (good ? 34 : 0), y = Math.max(10, pic.top() + pic.h() / 2 - block / 2), under = y + block;
        nameAt(cmd, kit, "#RpgCard", c.title(), t.left(), y, t.w(), t.h());
        y += t.h();
        show(cmd, "#RpgCardFrom", from);
        if (from) {
            Places.At f = p.at("RpgCardFrom");
            place(cmd, "#RpgCardFrom", f.left(), y - 2, f.w(), f.h());
            text(cmd, "#RpgCardFrom", c.from());
            y += 22;
        }
        show(cmd, "#RpgCardGood", good);
        if (good) pill(cmd, kit, "#RpgCardGood", c.good(), CHIP_PX, p.at("RpgCardGood").left(), y + 4);
        // what it does: the first sentence large, what explains it calm under it
        String[] half = dev.fragment.rpg.stage.Words.halves(c.say() == null ? "" : c.say());
        Places.At line = p.at("RpgCardS0");
        java.util.function.Function<dev.fragment.rpg.stage.Words.Amount, String> tint = tints(c.tint());
        List<List<Lines.Run>> say = Lines.of(p, half[0], SAY_PX, line.w(), BRIGHT, tint), why = Lines.of(p, half[1], WHY_PX, line.w(), CALM, tint);
        y = Math.max(line.top(), under + 8);
        for (int i = 0; i < SAYS; i++) {
            Lines.draw(cmd, "#RpgCardS" + i, i < say.size() ? say.get(i) : null, line.left(), y, line.w(), SAY_LINE);
            if (i < say.size()) y += SAY_LINE;
        }
        y += 3;
        for (int i = 0; i < WHYS; i++) {
            Lines.draw(cmd, "#RpgCardW" + i, i < why.size() ? why.get(i) : null, line.left(), y, line.w(), WHY_LINE);
            if (i < why.size()) y += WHY_LINE;
        }
        // the facts, then what to do now
        y += 10;
        facts(cmd, kit, "#RpgCard", c.facts(), y);
        if (!c.facts().isEmpty()) y += p.at("RpgCardCost").h() + 9;
        Places.At rule = p.at("RpgCardRule"), foot = p.at("RpgCardDo"), end = p.at("RpgCardNote");
        place(cmd, "#RpgCardRule", rule.left(), y, rule.w(), rule.h());
        y += 3;
        boolean note = c.note() != null && !c.note().isEmpty();
        place(cmd, "#RpgCardDo", foot.left(), y, note ? foot.w() : end.left() + end.w() - foot.left(), foot.h());      // alone, it has the whole foot
        text(cmd, "#RpgCardDo", c.todo());
        colour(cmd, "#RpgCardDo", c.stuck() ? RED : GOLD);
        place(cmd, "#RpgCardNote", end.left(), y, end.w(), end.h());
        text(cmd, "#RpgCardNote", c.note());
        y += foot.h() + 7;
        int top = all.top() + all.h() - y;
        place(cmd, "#RpgCardAll", all.left(), top, all.w(), y);
        slab(cmd, kit, "#RpgCardPanel", "Slab", 0, 0, all.w(), y);
        more(cmd, kit, open ? c.more() : List.of(), top);
    }

    /** A row of facts at y of a card: each its picture and its words, one after the other. */
    static void facts(UICommandBuilder cmd, Kit kit, String card, List<Fact> facts, int y) {
        facts(cmd, kit, card, facts, y, FACT_PX, 18);
    }

    /** The same in letters of px, so far from one another. */
    static void facts(UICommandBuilder cmd, Kit kit, String card, List<Fact> facts, int y, int px, int gap) {
        Places p = kit.places;
        Places.At at = p.at(card.substring(1) + "Cost"), words = p.at(card.substring(1) + "CostText");
        int x = at.left();
        for (int i = 0; i < FACTS.length; i++) {
            String id = card + FACTS[i];
            Fact f = i < facts.size() ? facts.get(i) : null;
            show(cmd, id, f != null);
            if (f == null) continue;
            tex(cmd, id + "Pic", f.piece());
            int side = Math.min(24, kit.get(f.piece()).h()), w = roomy(kit, f.text(), px);
            place(cmd, id, x, y, words.left() + w, at.h());
            place(cmd, id + "Pic", (24 - side) / 2, (at.h() - side) / 2, side, side);
            place(cmd, id + "Text", words.left(), words.top(), w, words.h());
            text(cmd, id + "Text", f.text());
            colour(cmd, id + "Text", f.colour());
            x += words.left() + w + gap;
        }
    }

    /** The colour each kind of number has, in a text whose own numbers are this colour. */
    static java.util.function.Function<dev.fragment.rpg.stage.Words.Amount, String> tints(String own) {
        return a -> switch (a) {
            case DAMAGE -> own;
            case BURN -> BURN;
            case HEAL -> GREEN;
            case SHIELD -> SHIELD;
            case MANA -> BLUE;
        };
    }

    /** A pill at x, y of its parent, its picture before its words, as wide as they are. */
    static void pill(UICommandBuilder cmd, Kit kit, String id, String s, int px, int x, int y) {
        Places.At at = kit.places.at(id.substring(1)), t = kit.places.at(id.substring(1) + "Text");
        int words = roomy(kit, s, px), w = t.left() + words + 8;
        place(cmd, id, x, y, w, at.h());
        slab(cmd, kit, id + "Plate", "Pill", 0, 0, w, at.h());
        place(cmd, id + "Text", t.left(), t.top(), words, t.h());
        text(cmd, id + "Text", s);
    }

    /** The small print in its slab over the card (whose top is at top), each line broken to fit; an empty list takes it away. */
    static void more(UICommandBuilder cmd, Kit kit, List<String> small, int top) {
        Places p = kit.places;
        List<String> lines = new ArrayList<>();
        for (String s : small) {
            List<String> l = p.wrap(s, MORE_PX, (int) (p.at("RpgMoreL0").w() / 1.04));
            if (lines.size() + l.size() > MORE) break;
            lines.addAll(l);
        }
        show(cmd, "#RpgMore", !lines.isEmpty());
        if (lines.isEmpty()) return;
        Places.At all = p.at("RpgMore"), first = p.at("RpgMoreL0");
        int h = first.top() + lines.size() * first.h() + 14;
        place(cmd, "#RpgMore", all.left(), top - 8 - h, all.w(), h);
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
     * die in words (or null: the first line alone, as large as it fits). A result (Victory, Defeat) is the kit's own great word and nothing
     * else.
     */
    static void ribbon(UICommandBuilder cmd, Kit kit, String piece, String said, String die) {
        ribbon(cmd, kit, piece, said, die, null, false);
    }

    /**
     * The same with a move's throw ({@link Throws}): its name stands on a belt that goes in behind the dish, on the left for one of the band and on the right
     * for one of the enemies, and its dice are in the middle of the screen. great: the belt is gold (a Signature).
     */
    static void ribbon(UICommandBuilder cmd, Kit kit, String piece, String said, String die, dev.fragment.rpg.stage.Throw thrown, boolean great) {
        if (said == null) {
            said = die;
            die = null;
        }
        show(cmd, "#RpgRibbon", said != null);
        if (thrown == null) Throws.none(cmd, Throws.RIBBON);
        if (said == null) return;
        Places.At all = kit.places.at("RpgRibbon"), slab = kit.places.at("RpgRibbonAll");
        String title = "Big_" + Kit.key(said);
        boolean big = piece == null && die == null && thrown == null && kit.has(title);
        show(cmd, "#RpgRibbonBig", big);
        show(cmd, "#RpgRibbonAll", !big);
        if (big) {
            word(cmd, kit, "#RpgRibbonBig", title, 0, slab.top() - 10, all.w(), slab.h() + 20, true);
            return;
        }
        boolean foe = thrown != null && thrown.foe(), pic = piece != null;
        show(cmd, "#RpgRibbonPlate", !foe && !great);
        show(cmd, "#RpgRibbonFoe", foe);
        show(cmd, "#RpgRibbonGold", great && !foe);
        show(cmd, "#RpgRibbonPic", pic);
        show(cmd, "#RpgRibbonLip", pic);
        if (pic) tex(cmd, "#RpgRibbonPic", piece);
        Places.At square = kit.places.at("RpgRibbonLip"), text = kit.places.at("RpgRibbonText");
        int side = square.w(), room = 520;
        if (thrown != null) {                       // the belt goes in behind the dish: its picture at the outer end, its name beside the die
            String word = "Word_" + Kit.key(said);
            boolean cut = kit.has(word);
            int one = kit.places.fits(said, RIBBON_PX, 300) ? RIBBON_PX : NAME_PX, w = cut ? kit.get(word).w() : roomy(kit, said, one), half = Throws.half(kit, thrown), tuck = thrown.way() == dev.fragment.rpg.stage.Throw.Way.ONE ? 40 : 2 * half + 10;
            int long_ = (pic ? 6 + side + 12 : 18) + w + 14 + tuck, mid = all.w() / 2, left = foe ? mid + half - tuck : mid - half - long_ + tuck;
            place(cmd, "#RpgRibbonAll", left, slab.top(), long_, slab.h());
            for (String[] s : new String[][]{{"Plate", "Slab"}, {"Foe", "SlabFoe"}, {"Gold", "SlabGold"}}) slab(cmd, kit, "#RpgRibbon" + s[0], s[1], 0, 0, long_, slab.h());
            int px = foe ? long_ - 6 - side : 6, tx = foe ? tuck + 14 : pic ? 6 + side + 12 : 18;
            place(cmd, "#RpgRibbonPic", px + 1, square.top() + 1, side - 2, side - 2);
            place(cmd, "#RpgRibbonLip", px, square.top(), side, side);
            show(cmd, "#RpgRibbonWord", cut);
            show(cmd, "#RpgRibbonText", !cut && one == RIBBON_PX);
            show(cmd, "#RpgRibbonName", !cut && one != RIBBON_PX);
            show(cmd, "#RpgRibbonDie", false);
            if (cut) word(cmd, kit, "#RpgRibbonWord", word, tx, 0, w, slab.h() - 2, false);
            else {
                String id = one == RIBBON_PX ? "#RpgRibbonText" : "#RpgRibbonName";
                Places.At t = kit.places.at(id.substring(1));
                place(cmd, id, tx, (slab.h() - t.h()) / 2, w, t.h());
                text(cmd, id, said);
            }
            return;
        }
        show(cmd, "#RpgRibbonWord", false);
        int tx = pic ? text.left() : 20;
        room = Math.min(all.w(), 700) - tx - 22;
        // one line stands in the size it fits; two are a name and a smaller line under it
        String[] at = {"Text", "Name", "Die"};
        int[] px = {RIBBON_PX, NAME_PX, DIE_PX};
        int one = die != null ? 1 : kit.places.fits(said, RIBBON_PX, room) ? 0 : kit.places.fits(said, NAME_PX, room) ? 1 : 2;
        int w = Math.min(room, Math.max(roomy(kit, said, px[one]), die == null ? 0 : roomy(kit, die, DIE_PX))), wide = tx + w + 18;
        place(cmd, "#RpgRibbonAll", (all.w() - wide) / 2, slab.top(), wide, slab.h());
        for (String[] s : new String[][]{{"Plate", "Slab"}, {"Gold", "SlabGold"}}) slab(cmd, kit, "#RpgRibbon" + s[0], s[1], 0, 0, wide, slab.h());
        if (pic) {
            place(cmd, "#RpgRibbonPic", square.left() + 1, square.top() + 1, side - 2, side - 2);
            place(cmd, "#RpgRibbonLip", square.left(), square.top(), side, side);
        }
        for (int i = 0; i < 3; i++) {
            boolean on = i == one || die != null && i == 2;
            show(cmd, "#RpgRibbon" + at[i], on);
            if (!on) continue;
            Places.At t = kit.places.at("RpgRibbon" + at[i]);
            place(cmd, "#RpgRibbon" + at[i], tx, die == null ? (slab.h() - t.h()) / 2 : t.top(), w, t.h());
            text(cmd, "#RpgRibbon" + at[i], cut(kit, i == one ? said : die, px[i], (int) (w / 1.04)));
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

    /** The size an enemy's name and health are set at, and how much of its row each thing on it takes. */
    static final int FOE_PX = 19, FOE_HP_PX = 21, FOE_STATUS = 38;

    /** Which docked plate each of the list's foes has, in order: the shown ones fill the column from its top; -1 for none, and for a boss, whose block stands over them. */
    private static int[] rows(List<Foe> all) {
        int[] out = new int[all.size()];
        int n = 0, star = star(all);
        for (int i = 0; i < all.size(); i++) out[i] = i != star && all.get(i).shown() && n < FOES ? n++ : -1;
        return out;
    }

    /** The one of them with a boss's block: the first who has one to show, or -1. */
    private static int star(List<Foe> all) {
        for (int i = 0; i < all.size(); i++) if (all.get(i).boss() != null && all.get(i).shown()) return i;
        return -1;
    }

    /** How high a boss's block is, with the blow he has wound up under it. */
    private static int blockHigh(Kit kit, Foe f) {
        Places.At o = kit.places.at("RpgBossOmen");
        return f.boss().omen() == null ? kit.places.at("RpgBoss").h() : o.top() + o.h() + 4;
    }

    /**
     * Where each enemy's docked plate stands on the screen (in units of ours): {left, top, width, height} for each of the
     * list's foes in order, null for one that is not shown. What a click on a plate is read against (Input.plateAt).
     */
    static int[][] foeRects(Kit kit, List<Foe> all) {
        int[] row = rows(all);
        int[][] out = new int[all.size()][];
        int star = star(all);
        int[][] lies = column(kit, row, all);
        int[] group = kit.places.screen("RpgFoes");
        for (int i = 0; i < row.length; i++) if (row[i] >= 0) out[i] = new int[]{group[0] + lies[row[i]][0], group[1] + lies[row[i]][1], lies[row[i]][2], lies[row[i]][3]};
        if (star >= 0) {
            int[] r = kit.places.screen("RpgBoss");
            out[star] = new int[]{r[0], r[1], r[2], blockHigh(kit, all.get(star))};
        }
        return out;
    }

    /**
     * The corner so many enemies' plates take on the screen at their largest: a boss's block with a blow wound up and the rest two by two under it, or a column of rows; every
     * row with its trick's word. What no enemy's head is put under (Stage.clear).
     */
    static dev.fragment.rpg.stage.Stage.Corner corner(Kit kit, boolean star, int foes) {
        Places.At first = kit.places.at("RpgF0"), o = kit.places.at("RpgBossOmen");
        int gap = kit.places.at("RpgF1").top() - first.top() - first.h(), rows = star ? (foes) / 2 : foes, high = first.h() + TRICK_H + gap;
        int[] block = kit.places.screen("RpgBoss"), row = kit.places.screen("RpgF0");
        double left = star ? block[0] : row[0], bottom = star ? block[1] + o.top() + o.h() + 4 + gap + rows * high : row[1] + rows * high;
        // (the stage counts in the picture's 1920 by 1080. The room it leaves them is what it was before they were drawn smaller, so that nobody stands elsewhere for it)
        return new dev.fragment.rpg.stage.Stage.Corner(Zoom.SCREEN_W - (Sight.W - left), bottom);
    }

    /** How much taller the row of an enemy is that says its trick's word under its bar. */
    static final int TRICK_H = 20;

    /** Between two rows that stand side by side under a boss's block. */
    private static final int BETWEEN = 8;

    /**
     * Where each row of the column lies in it, {left, top, width, height}, with those taller that say a trick. Under a boss's block they stand two by two, each
     * half as wide as he is: a column under him would hang over the head of whoever stands at the far end.
     */
    private static int[][] column(Kit kit, int[] row, List<Foe> all) {
        Places.At first = kit.places.at("RpgF0"), block = kit.places.at("RpgBoss");
        int star = star(all), gap = kit.places.at("RpgF1").top() - first.top() - first.h(), y = star < 0 ? first.top() : block.top() + blockHigh(kit, all.get(star)) + gap;
        int side = star < 0 ? 1 : 2, w = star < 0 ? first.w() : (block.w() - BETWEEN) / 2, left = star < 0 ? first.left() : block.left();
        int[][] out = new int[FOES][];
        for (int j = 0; j < FOES; j += side) {
            int high = first.h();
            for (int i = 0; i < row.length; i++) if (row[i] >= j && row[i] < j + side && all.get(i).trick() != null && !all.get(i).trick().isEmpty()) high = first.h() + TRICK_H;
            for (int k = 0; k < side && j + k < FOES; k++) out[j + k] = new int[]{left + k * (w + BETWEEN), y, w, high};
            y += high + gap;
        }
        return out;
    }

    /** The sizes a boss's block is set at: his name where it is not cut in gold, his health, his trick's word, the blow he winds up. */
    static final int BOSS_PX = 26, BOSS_HP = 26, BOSS_TRICK = 18, OMEN_PX = 20, WHEN_PX = 18, BOSS_PIPS = 5, BRACES = 6;

    /**
     * A boss's block: his head breaking out of its ring, his name in gold, a long bar with a tooth where he changes, what builds up in him as pips, his trick's
     * word, what is on him; under it the blow he has wound up, with the hits that break it and when it falls. Once he has changed, his plate cracks and burns.
     */
    private static void boss(UICommandBuilder cmd, Kit kit, Foe f) {
        String id = "#RpgBoss";
        show(cmd, id, f != null);
        if (f == null) return;
        Boss b = f.boss();
        Places p = kit.places;
        tex(cmd, id + "Head", "Boss_" + b.key());
        tex(cmd, id + "Plate", "BossPlate_" + (b.great() ? "Great" : "Mini") + (b.rages() ? "Rage" : ""));
        show(cmd, id + "Fire", b.rages());
        show(cmd, id + "On", f.lit());
        name(cmd, kit, id, f.name(), false);
        text(cmd, id + "HpNow", Integer.toString(f.hp()));
        Places.At bar = p.at("RpgBossHpBack");
        bossFill(cmd, id + "HpLoss", bar, f.loss(), f.maxHp());
        bossFill(cmd, id + "Hp", bar, f.hp(), f.maxHp());
        Places.At n = p.at("RpgBossNotch0");
        show(cmd, id + "Notch0", b.half() > 0);
        show(cmd, id + "Notch1", false);
        if (b.half() > 0) {
            tex(cmd, id + "Notch0", b.rages() ? "BossNotchOff" : "BossNotch");
            place(cmd, id + "Notch0", bar.left() + 2 + (int) Math.round((bar.w() - 4) * b.half()) - n.w() / 2, n.top(), n.w(), n.h());
        }
        int pips = b.pip() == null ? 0 : Math.min(BOSS_PIPS, b.of()), x = bar.left() + 1;
        for (int i = 0; i < BOSS_PIPS; i++) {
            show(cmd, id + "Pip" + i, i < pips);
            if (i >= pips) continue;
            Places.At at = p.at("RpgBossPip" + i);
            tex(cmd, id + "Pip" + i, "Boss" + b.pip() + (i < b.on() ? "_On" : "_Off"));
            x = at.left() + at.w() + 8;
        }
        show(cmd, id + "Good", f.against() > 0);
        show(cmd, id + "Bad", f.against() < 0);
        statuses(cmd, id, STATUSES, f.on());
        String trick = f.trick() == null ? "" : f.trick();
        show(cmd, id + "Trick", !trick.isEmpty());
        if (!trick.isEmpty()) {
            Places.At t = p.at("RpgBossTrick");
            int room = bar.left() + bar.w() - 35 * Math.min(STATUSES, f.on().size()) - 6 - x;
            place(cmd, id + "Trick", x, t.top(), room, t.h());
            text(cmd, id + "Trick", cut(kit, trick, BOSS_TRICK, (int) (room / 1.04)));
        }
        Omen o = b.omen();
        show(cmd, id + "Omen", o != null);
        if (o == null) return;
        Places.At all = p.at("RpgBossOmen"), when = p.at("RpgBossOmenWhen"), called = p.at("RpgBossOmenName");
        String at = o.wind() <= 0 ? "now" : o.wind() == 1 ? "next turn" : "in " + o.wind() + " turns";
        int braces = Math.min(BRACES, o.brace()), ww = roomy(kit, at, WHEN_PX), room = all.w() - called.left() - 12 - ww - 8 - (braces == 0 ? 0 : 17 * braces + 6), wide = Math.min(room, roomy(kit, o.name(), OMEN_PX));
        tex(cmd, id + "OmenPic", o.piece());
        place(cmd, id + "OmenName", called.left(), called.top(), wide, called.h());
        text(cmd, id + "OmenName", cut(kit, o.name(), OMEN_PX, (int) (wide / 1.03)));
        for (int i = 0; i < BRACES; i++) {
            show(cmd, id + "Brace" + i, i < braces);
            if (i >= braces) continue;
            Places.At pip = p.at("RpgBossBrace" + i);
            tex(cmd, id + "Brace" + i, i < o.pips() ? "Brace" : "BraceOff");
            place(cmd, id + "Brace" + i, called.left() + wide + 10 + 17 * i, pip.top(), pip.w(), pip.h());
        }
        place(cmd, id + "OmenWhen", all.w() - 12 - ww, when.top(), ww, when.h());
        text(cmd, id + "OmenWhen", at);
    }

    /** A boss's bar is thicker than the others and lies two of the client's units deep in its groove. */
    private static void bossFill(UICommandBuilder cmd, String id, Places.At bar, double value, double max) {
        double in = 2 * Zoom.HAIR, full = bar.w() - 2 * in, w = max <= 0 ? 0 : full * Math.clamp(value / max, 0, 1);
        if (w > 0 && w < 9) w = 9;
        show(cmd, id, w > 0);
        if (w > 0) place(cmd, id, in, in, w, bar.h() - 2 * in);
    }

    /** How far to the right of a member's plate its icons and the hits that come at it reach: they are the plate's too, for a click. */
    static final int BESIDE = 130;

    /** Where party row i of n stands on the screen (in units of ours), with room for the acting one's step out and for what stands beside it. */
    static int[] partyRect(Kit kit, int i, int n) {
        int[] r = kit.places.screen(row(i, n));
        return new int[]{r[0], r[1], r[2] + PLATE_STEP + BESIDE, r[3]};
    }

    /**
     * The docked column: each plate under the one before, a fallen one closing up, so that what a splitting elite leaves (two
     * for one, 0.1.34) still finds a plate. The one acting or aimed at is lit; an arrow inside the plate, before the name, says
     * the raised move is good or poor against it. What is on it stands inside its right end, and the health gives it room.
     */
    static void foes(UICommandBuilder cmd, Kit kit, List<Foe> all) {
        int[] row = rows(all);
        Foe[] at = new Foe[FOES];
        for (int i = 0; i < row.length; i++) if (row[i] >= 0) at[row[i]] = all.get(i);
        int[][] lies = column(kit, row, all);              // (always: a boss who falls first leaves his helpers a whole column again)
        int star = star(all);
        boss(cmd, kit, star < 0 ? null : all.get(star));
        for (int j = 0; j < FOES; j++) {
            String id = "#RpgF" + j;
            Foe f = at[j];
            show(cmd, id, f != null);
            if (f == null) continue;
            int[] l = lies[j];
            int narrow = kit.places.at("RpgF" + j).w() - l[2];                  // how much less wide this row is than the markup has it
            place(cmd, id, l[0], l[1], l[2], l[3]);
            slab(cmd, kit, id + "Plate", "SlabFoe", 0, 0, l[2], l[3]);
            slab(cmd, kit, id + "On", "SlabFoeOn", 0, 0, l[2], l[3]);
            boolean says = f.trick() != null && !f.trick().isEmpty();
            show(cmd, id + "Trick", says);
            if (says) {
                Places.At t = kit.places.at("RpgF" + j + "Trick");
                place(cmd, id + "Trick", t.left(), t.top(), t.w() - narrow, t.h());
                text(cmd, id + "Trick", cut(kit, f.trick(), 17, (int) ((t.w() - narrow) / 1.04)));
            }
            for (int k = 0; k < FOE_STATUSES; k++) {
                Places.At t = kit.places.at("RpgF" + j + "St" + k);
                place(cmd, id + "St" + k, t.left() - narrow, t.top(), t.w(), t.h());
            }
            show(cmd, id + "Plate", !f.lit());
            show(cmd, id + "On", f.lit());
            show(cmd, id + "Good", f.against() > 0);
            show(cmd, id + "Bad", f.against() < 0);
            Places.At n = kit.places.at("RpgF" + j + "Name"), hp = kit.places.at("RpgF" + j + "HpNow"), bar = kit.places.at("RpgF" + j + "HpBack");
            String health = Integer.toString(f.hp());
            int on = Math.min(narrow > 0 ? 2 : FOE_STATUSES, f.on().size()), given = on == 0 ? 0 : on * FOE_STATUS + 4, end = hp.left() + hp.w() - given - narrow;
            int shift = f.against() == 0 ? 0 : 20, digits = kit.places.width(health, FOE_HP_PX), w = Math.min(n.w() - shift, end - digits - n.left() - shift - 8);
            place(cmd, id + "Name", n.left() + shift, n.top(), w, n.h());
            text(cmd, id + "Name", fit(kit, f.name(), FOE_PX, w));
            colour(cmd, id + "Name", f.lit() ? NUM : f.against() > 0 ? GREEN : f.against() < 0 ? DIM : INK);
            place(cmd, id + "HpNow", hp.left() - given - narrow, hp.top(), hp.w(), hp.h());
            text(cmd, id + "HpNow", health);
            place(cmd, id + "HpBack", bar.left(), bar.top(), bar.w() - given - narrow, bar.h());
            fillIn(cmd, id + "HpLoss", bar.w() - given - narrow, bar.h(), f.loss(), f.maxHp());
            fillIn(cmd, id + "Hp", bar.w() - given - narrow, bar.h(), f.hp(), f.maxHp());
            statuses(cmd, id, FOE_STATUSES, f.on().subList(0, on));
        }
    }

    /** A name that fits w: whole, else without its first word ("Trork Doctor Witch" is "Doctor Witch"), else its last alone. */
    static String fit(Kit kit, String name, int px, int w) {
        String s = name;
        while (roomy(kit, s, px) > w + 2 && s.indexOf(' ') > 0) s = s.substring(s.indexOf(' ') + 1);
        return s;
    }
}
