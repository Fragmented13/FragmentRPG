package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.Anchor;
import com.hypixel.hytale.server.core.ui.Value;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;

import java.util.ArrayList;
import java.util.List;

/**
 * The fight's interface, built from the kit's textures by the markup tools/hud_ui.py writes (Hud/FragmentRPG/*.ui). Since Dec 25 it is the calm one ("too much words",
 * "the ui is too big", "the enemies have all this clutter above their names"): the turn order as pictures alone, the party's plates without a name, the raised move's card
 * right above the bar, a plate for a boss and for no other enemy, and each fact in one place. What stands over the bodies is Marks (what each enemy means to do, and the one
 * under the pointer) and Pops (a blow's number).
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
    static final int PENNANTS = 8, PARTY_ROWS = 4, KEYS = 9, STATUSES = 4, CHARGES = 5, MORE = 9;

    /** Where the skill bar rests (its Bottom), and where it waits off the screen. */
    static final int BAR_IN = 0, BAR_OUT = -Zoom.units(150);
    /** How far the chosen cell stands up, and how far the acting member's plate steps out. */
    static final int CELL_UP = Zoom.units(9), PLATE_STEP = Zoom.units(6);

    // ---- the colours of live text, as the markup has them
    static final String INK = "#f2ead6", DIM = "#a4aec0", GOLD = "#e2ac4a", NUM = "#ffecbe", RED = "#ff7a66", BLUE = "#7cc4ff", GREEN = "#a6e88e", SIG = "#ffce60";
    /** What a move does, and what explains it. */
    static final String BRIGHT = "#fbf6e8", CALM = "#ccd4e2";
    /** A blow's number that has no element, a Burn's, and a shield's. */
    static final String BLOW = "#ffc56a", BURN = "#ff9a4a", SHIELD = "#a8d4ff";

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
     * A cell of the skill bar: its picture; whether it can be used now, and if not why ("Lv 5", "4 more", which is mana: the cell shows the number alone, in a
     * drop or under a lock); what it costs and that cost's colour; its name, which the card says when it is raised; the Signature's charge from 0 to 100 (below 0: no pips).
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

    /** One thing to know at a glance: a picture, and beside it a number or nothing. */
    record Fact(String piece, String text, String colour) { }

    /**
     * The card over the bar: a picture (a move's by its cell's name, "Skill_Fireball", or a face), a name (baked if the kit has the word), what it does (a marked text,
     * stage.Words) and the colour of its own numbers; what it costs (null: nothing), and whom it reaches and of what element, as pictures; the long text a second look
     * opens; why it cannot be used now, which then stands in the text's place (null: it can); and of a question, what the left and the right button of the mouse do
     * (empty: it asks nothing).
     */
    record Card(String piece, String title, String say, String tint, Fact cost, List<Fact> facts, List<String> more, String why, List<String> answers) {
        /** A picture, a name and what is said of it. */
        static Card plain(String piece, String title, String say) {
            return new Card(piece, title, say, BLOW, null, List.of(), List.of(), null, List.of());
        }

        /** The same card, saying why it cannot be used. */
        Card refused(String why) {
            return new Card(piece, title, say, tint, cost, facts, more, why, answers);
        }
    }

    /**
     * What a boss and a mini boss show on their plate (null: there is none). key: whose head it is; great: a land's own boss, not a mini boss; half: the share of his health
     * where he changes (0: he does not), rages: he has; pip: what builds up in him one by one ("Bloat", "Heat", "Blade"; null: nothing), on of of.
     */
    record Boss(String key, String name, int hp, int maxHp, double loss, boolean lit, List<Status> on, boolean great, double half, boolean rages, String pip, int count, int of) { }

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

    /**
     * The whole rail: a pennant for each unit in the order they act from now on, eight at the most. It rolls: the acting one (its index in the round's order, or -1) stands
     * first, large; then those who have not acted; then a stone with the next round's number, where the round turns; then those who have acted, in shade.
     */
    static void rail(UICommandBuilder cmd, Kit kit, int round, List<Pennant> order, int acting, Pics pics) {
        List<Pennant> row = new ArrayList<>();
        Pennant now = acting >= 0 && acting < order.size() ? order.get(acting) : null;
        if (now != null) row.add(now);
        for (int i = 0; i < order.size(); i++) if (i != acting && !order.get(i).done()) row.add(order.get(i));
        int turnAt = row.size();
        for (int i = 0; i < order.size(); i++) if (i != acting && order.get(i).done()) row.add(order.get(i));
        int n = Math.min(row.size(), PENNANTS);
        boolean turns = n > 0 && turnAt <= n;                               // (a crowd: the round turns beyond the last that is shown)

        Kit.Piece small = kit.get("Pennant_Ally"), large = kit.get("Pennant_NowAlly");
        Places.At turn = kit.places.at("RpgTurn"), slot = kit.places.at("RpgR0"), rail = kit.places.at("RpgRail"), rod = kit.places.at("RpgRailBar");
        int gap = Zoom.units(6);
        // the row keeps one length whoever acts, and when nobody does (between rounds): room for one large pennant is always counted, so that it never slides as the turn passes along
        int total = n == 0 ? 0 : large.w() + (n - 1) * (small.w() + gap) + (turns ? gap + turn.w() : 0), x = (rail.w() - total) / 2;
        show(cmd, "#RpgRailBar", n > 0);
        show(cmd, "#RpgTurn", turns);
        slab(cmd, kit, "#RpgRailBar", "Rail", x - Zoom.units(9), rod.top(), Math.max(20, total + 2 * Zoom.units(9)), rod.h());
        for (int i = 0; i <= PENNANTS; i++) {
            if (i == turnAt && turns) {
                place(cmd, "#RpgTurn", x, turn.top(), turn.w(), turn.h());
                x += turn.w() + gap;
            }
            if (i == PENNANTS) break;
            String id = "#RpgR" + i;
            show(cmd, id, i < n);
            if (i < n) x += pennant(cmd, kit, id, row.get(i), row.get(i) == now, x, slot.top(), pics) + gap;
        }
        text(cmd, "#RpgTurnNo", Integer.toString(Math.max(0, Math.min(99, round + 1))));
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

    /** The size of the numbers that decide, of what is read, and of a count on an icon (tools/hud_ui.py NUMB, READ, TINY). */
    static final int NUMB = 34, READ = 26, TINY = 21;

    /**
     * A member's plate: where it stands among n (the acting one steps out, in gold), whether it is the player's own hero (a rim of bone round the face: no word says it), its
     * face, and whether it has a Signature.
     */
    static void partyRow(UICommandBuilder cmd, Kit kit, int i, int n, boolean shown, boolean acting, boolean mine, Face face, boolean signature, Pics pics) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        show(cmd, id, shown);
        if (!shown) return;
        partyActing(cmd, kit, i, n, acting);
        Places.At f = kit.places.at("RpgP" + i + "Face");
        face(cmd, kit, id, face, pics, f.left(), f.top(), f.w());
        show(cmd, id + "Lip", !mine);
        show(cmd, id + "Mine", mine);
        show(cmd, id + "Pips", signature);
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
    }

    static void partyHp(UICommandBuilder cmd, Kit kit, int i, int hp, int max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        fill(cmd, kit, id + "Hp", id + "HpBack", hp, max);
        text(cmd, id + "HpNow", Integer.toString(hp));
        colour(cmd, id + "HpNow", hp * 5 <= max ? RED : INK);
    }

    /** (WOUNDS) The end of a member's bar that stays empty till the fight is over: hatched, behind a pale mark. */
    static void partyWound(UICommandBuilder cmd, Kit kit, int i, int wound, int max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        boolean on = wound > 0;
        show(cmd, id + "HpWound", on);
        if (on) {
            int full = kit.places.at("RpgP" + i + "HpBack").w() - 2;            // however small, it is seen
            fill(cmd, kit, id + "HpRoom", id + "HpBack", Math.min(max - wound, max * (full - 5.0) / full), max);
        } else show(cmd, id + "HpRoom", false);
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
    static void partyStatuses(UICommandBuilder cmd, int i, List<Status> on) {
        if (i < PARTY_ROWS) statuses(cmd, "#RpgP" + i, STATUSES, on);
    }

    /** What the enemies' shown moves would take from a member together, if they all hit; 0 for nothing. What is on them makes room for it. */
    static void partyIncoming(UICommandBuilder cmd, Kit kit, int i, int amount) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        Places.At in = kit.places.at("RpgP" + i + "In"), on = kit.places.at("RpgP" + i + "Sts"), no = kit.places.at("RpgP" + i + "InText");
        String said = Integer.toString(Math.min(999, amount));
        show(cmd, id + "In", amount > 0);
        if (amount > 0) text(cmd, id + "InText", said);
        place(cmd, id + "Sts", amount > 0 ? in.left() + no.left() + roomy(kit, said, NUMB) + Zoom.units(6) : on.left(), on.top(), on.w(), on.h());
    }

    /** What the raised move would give a member back: a fresh end on their bar, and "+14" beside their health; a shield stands there in its own colour. 0 takes it away. */
    static void partyGain(UICommandBuilder cmd, Kit kit, int i, int amount, boolean shield, int hp, int max) {
        if (i >= PARTY_ROWS) return;
        String id = "#RpgP" + i;
        text(cmd, id + "HpMax", amount > 0 ? "+" + Math.min(999, amount) : "");
        if (amount > 0) colour(cmd, id + "HpMax", shield ? SHIELD : GREEN);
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

    /**
     * Whose turn it is, at the bar's left end: their face in a ring of their class's enamel, their name on their class's cloth over it; no name takes it away (the road's
     * question has no turn). The cloth is as long as the name.
     */
    static void who(UICommandBuilder cmd, Kit kit, String face, String cls, String name) {
        show(cmd, "#RpgWho", name != null);
        show(cmd, "#RpgWhoName", name != null);
        if (name == null) return;
        String of = kit.has("Medal_" + cls) ? cls : "Band";
        tex(cmd, "#RpgWhoRing", "Medal_" + of);
        tex(cmd, "#RpgWhoFace", face);
        tex(cmd, "#RpgWhoCloth", "Named_" + of);
        Places.At at = kit.places.at("RpgWhoName"), text = kit.places.at("RpgWhoText");
        String said = fit(kit, name, READ, Zoom.units(150));
        int w = Math.max(Zoom.units(72), roomy(kit, said, READ) + 2 * Zoom.units(18));
        place(cmd, "#RpgWhoName", at.left() + (at.w() - w) / 2, at.top(), w, at.h());
        place(cmd, "#RpgWhoCloth", 0, 0, w, at.h());
        place(cmd, "#RpgWhoText", 0, text.top(), w, text.h());
        text(cmd, "#RpgWhoText", said);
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
        // why it is shut: a drop with the mana that is missing, or a lock over the level it is learnt at. No word stands on a cell: what is used up is dark, and the card says it
        String lack = c.lack();
        show(cmd, id + "Poor", lack != null);
        show(cmd, id + "Lack", lack != null);
        if (lack != null) text(cmd, id + "Lack", lack);
        show(cmd, id + "Shut", c.later());
        show(cmd, id + "Lv", c.later());
        if (c.later()) text(cmd, id + "Lv", c.why().substring(3));
        show(cmd, id + "Evo", c.evolved());
        tex(cmd, id + "Key", (chosen ? "KeyOn_" : c.open() ? "Key_" : "KeyOff_") + (i + 1));
        cellCost(cmd, kit, i, lack != null || c.later() ? null : c.cost(), c.costColour());
        if (i == Deck.SIGNATURE) {
            boolean pips = c.charge() >= 0;
            show(cmd, id + "Blaze", c.charge() >= 100);
            show(cmd, id + "PipPlate", pips);
            for (int j = 0; j < CHARGES; j++) show(cmd, id + "C" + j, pips);
            if (pips) charge(cmd, id, c.charge());
        }
    }

    /** A cell moved along the bar (the road's question has fewer cells, centred). */
    static void cellAt(UICommandBuilder cmd, Kit kit, int i, int left, boolean up) {
        Places.At at = kit.places.at("RpgK" + i);
        place(cmd, "#RpgK" + i, left, at.top() - (up ? CELL_UP : 0), at.w(), at.h());
    }

    /** A cell's cost at its foot; none for null. */
    static void cellCost(UICommandBuilder cmd, Kit kit, int i, String cost, String hex) {
        if (i >= KEYS) return;
        String id = "#RpgK" + i;
        boolean tag = cost != null && !cost.isEmpty();
        show(cmd, id + "Tag", tag);
        if (!tag) return;
        Places.At t = kit.places.at("RpgK" + i + "Tag");
        int w = Math.max(t.w(), roomy(kit, cost, READ) + Zoom.units(12));
        place(cmd, id + "Tag", (kit.places.at("RpgK" + i).w() - w) / 2, t.top(), w, t.h());
        text(cmd, id + "Cost", cost);
        colour(cmd, id + "Cost", hex == null ? INK : hex);
    }

    // ================================================================================= the move's card

    /** The size the card's text is set at, how high a line is, how many there are at the most; and the long text's size. */
    static final int SAY_PX = READ, SAY_LINE = Zoom.units(23), SAYS = 5, MORE_PX = 23;
    /** How many lines a card has room for whatever is on it, so that it does not change its height from one move to the next. */
    private static final int USUAL = 2;
    private static final String[] FACTS = {"Reach", "El"};

    /** The large picture of what a cell or a plate shows: the raised move's own, else its figure before its ground, else (a face, a move that has none) that picture itself. */
    static void large(UICommandBuilder cmd, Kit kit, String id, String piece) {
        String key = piece.substring(piece.indexOf('_') + 1), near = "Near_" + key, art = "Art_" + key;
        Places.At at = kit.places.at("RpgCardPic"), mat = kit.places.at("RpgCardMat");
        boolean stands = !kit.has(near) && kit.has(art);
        show(cmd, id + "Mat", stands);
        tex(cmd, id + "Pic", stands ? art : kit.has(near) ? near : piece);
        if (stands) {                                                       // a figure on nothing: before its ground, and its head over the window's edge
            tex(cmd, id + "Mat", kit.mat(art));
            int side = at.w() + Zoom.units(6), left = at.left() + (at.w() - side) / 2;
            place(cmd, id + "Pic", left, mat.top() + mat.h() - side + Zoom.units(3), side, side);
        } else if (kit.has(near)) place(cmd, id + "Pic", at.left(), at.top(), at.w(), at.h());
        else place(cmd, id + "Pic", mat.left(), mat.top(), mat.w(), mat.h());
    }

    /** The card, its long text open or not. It is as tall as its text; its foot stays where the markup has it. */
    static void card(UICommandBuilder cmd, Kit kit, Card c, boolean open) {
        Places p = kit.places;
        Places.At all = p.at("RpgCardAll"), t = p.at("RpgCardTitle"), line = p.at("RpgCardS0"), price = p.at("RpgCardCost"), row = p.at("RpgCardReach"), pic = p.at("RpgCardPic");
        large(cmd, kit, "#RpgCard", c.piece());
        nameAt(cmd, kit, "#RpgCard", c.title(), t.left(), t.top(), t.w(), t.h());
        boolean asks = !c.answers().isEmpty();
        show(cmd, "#RpgCardHint", !asks && !open && !c.more().isEmpty());
        List<List<Lines.Run>> say = Lines.of(p, c.why() != null ? c.why() : c.say(), SAY_PX, line.w(), c.why() != null ? RED : BRIGHT, tints(c.tint()));
        int first = line.top() + (say.size() < USUAL ? SAY_LINE / 2 : 0);                   // (one line alone stands in the middle of the place of two)
        for (int i = 0; i < SAYS; i++) Lines.draw(cmd, "#RpgCardS" + i, i < say.size() ? say.get(i) : null, line.left(), first + SAY_LINE * i, line.w(), line.h());
        int y = row.top() + SAY_LINE * Math.max(0, Math.min(SAYS, say.size()) - USUAL), high = all.h() + y - row.top();
        // what it costs stands under its picture, in the middle of it; whom it reaches and its element, or a question's two answers, under the text
        show(cmd, "#RpgCardCost", c.cost() != null);
        if (c.cost() != null) {
            int w = fact(cmd, kit, "#RpgCardCost", c.cost());
            place(cmd, "#RpgCardCost", pic.left() + (pic.w() - w) / 2, price.top(), w, price.h());
        }
        int x = row.left();
        for (int i = 0; i < FACTS.length; i++) {
            String id = "#RpgCard" + FACTS[i];
            Fact f = !asks && i < c.facts().size() ? c.facts().get(i) : null;
            show(cmd, id, f != null);
            if (f == null) continue;
            int w = fact(cmd, kit, id, f);
            place(cmd, id, x, y, w, row.h());
            x += w + Zoom.units(12);
        }
        x = row.left();
        for (int i = 0; i < 2; i++) {
            String id = "#RpgCardAns" + i;
            show(cmd, id, i < c.answers().size());
            if (i >= c.answers().size()) continue;
            Places.At a = p.at("RpgCardAns" + i), words = p.at("RpgCardAns" + i + "Text");
            int w = roomy(kit, c.answers().get(i), READ);
            place(cmd, id, x, y, words.left() + w, a.h());
            place(cmd, id + "Text", words.left(), words.top(), w, words.h());
            text(cmd, id + "Text", c.answers().get(i));
            x += words.left() + w + Zoom.units(24);
        }
        int top = all.top() + all.h() - high;
        place(cmd, "#RpgCardAll", all.left(), top, all.w(), high);
        slab(cmd, kit, "#RpgCardPanel", "Slab", 0, 0, all.w(), high);
        more(cmd, kit, open ? c.more() : List.of(), top + pic.top());
    }

    /** A picture and its number in a group of theirs; how wide the two are together. */
    static int fact(UICommandBuilder cmd, Kit kit, String id, Fact f) {
        Places.At pic = kit.places.at(id.substring(1) + "Pic"), text = kit.places.at(id.substring(1) + "Text");
        tex(cmd, id + "Pic", f.piece());
        boolean says = f.text() != null && !f.text().isEmpty();
        show(cmd, id + "Text", says);
        if (!says) return pic.left() + pic.w();
        int w = roomy(kit, f.text(), NUMB);
        place(cmd, id + "Text", text.left(), text.top(), w, text.h());
        text(cmd, id + "Text", f.text());
        colour(cmd, id + "Text", f.colour());
        return text.left() + w;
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

    /** The long text in its slab over the card (whose picture begins at top), each line broken to fit; an empty list takes it away. */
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
        int h = 2 * first.top() + lines.size() * first.h();
        place(cmd, "#RpgMore", all.left(), top - Zoom.units(6) - h, all.w(), h);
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

    // ================================================================================= a boss

    /** The sizes his name is set at where it is not cut in gold, and his health; how many pips he has room for. */
    static final int BOSS_PX = READ, BOSS_HP = NUMB, BOSS_PIPS = 5;

    /**
     * A boss's plate: his head breaking out of its ring, his name in gold, a long bar with a tooth where he changes, what builds up in him as pips, what is on him. What he
     * means to do stands over his head, as every enemy's does. Once he has changed, his plate cracks and burns. null: there is none.
     */
    static void boss(UICommandBuilder cmd, Kit kit, Boss b) {
        String id = "#RpgBoss";
        show(cmd, id, b != null);
        if (b == null) return;
        Places p = kit.places;
        tex(cmd, id + "Head", "Boss_" + b.key());
        tex(cmd, id + "Plate", "BossPlate_" + (b.great() ? "Great" : "Mini") + (b.rages() ? "Rage" : ""));
        show(cmd, id + "Fire", b.rages());
        show(cmd, id + "On", b.lit());
        name(cmd, kit, id, b.name(), false);
        text(cmd, id + "HpNow", Integer.toString(b.hp()));
        Places.At bar = p.at("RpgBossHpBack");
        bossFill(cmd, id + "HpLoss", bar, b.loss(), b.maxHp());
        bossFill(cmd, id + "Hp", bar, b.hp(), b.maxHp());
        Places.At n = p.at("RpgBossNotch0");
        show(cmd, id + "Notch0", b.half() > 0);
        show(cmd, id + "Notch1", false);
        if (b.half() > 0) {
            tex(cmd, id + "Notch0", b.rages() ? "BossNotchOff" : "BossNotch");
            place(cmd, id + "Notch0", bar.left() + 2 + (int) Math.round((bar.w() - 4) * b.half()) - n.w() / 2, n.top(), n.w(), n.h());
        }
        int pips = b.pip() == null ? 0 : Math.min(BOSS_PIPS, b.of());
        for (int i = 0; i < BOSS_PIPS; i++) {
            show(cmd, id + "Pip" + i, i < pips);
            if (i < pips) tex(cmd, id + "Pip" + i, "Boss" + b.pip() + (i < b.count() ? "_On" : "_Off"));
        }
        statuses(cmd, id, STATUSES, b.on());
    }

    /** A boss's bar is thicker than the others and lies two of the client's units deep in its groove. */
    private static void bossFill(UICommandBuilder cmd, String id, Places.At bar, double value, double max) {
        double in = 2 * Zoom.HAIR, full = bar.w() - 2 * in, w = max <= 0 ? 0 : full * Math.clamp(value / max, 0, 1);
        if (w > 0 && w < 9) w = 9;
        show(cmd, id, w > 0);
        if (w > 0) place(cmd, id, in, in, w, bar.h() - 2 * in);
    }

    /**
     * The corner of the picture no enemy's head is put under (Stage.clear), in its own 1920 by 1080. Until Dec 25 the list of the enemies stood there. Only a boss's plate does now,
     * and it is smaller; but what the corner was is what the seats and the lens of every fight were fitted to, so its measures stay as they were.
     */
    static dev.fragment.rpg.stage.Stage.Corner corner(boolean star, int foes) {
        return star ? new dev.fragment.rpg.stage.Stage.Corner(1424, 206 + 80 * (foes / 2)) : new dev.fragment.rpg.stage.Stage.Corner(1574, 16 + 80 * foes);
    }

    /** How far to the right of a member's plate its icons and the hits that come at it reach: they are the plate's too, for a click. */
    static final int BESIDE = Zoom.units(120);

    /** Where party row i of n stands on the screen (in units of ours), with room for the acting one's step out and for what stands beside it. */
    static int[] partyRect(Kit kit, int i, int n) {
        int[] r = kit.places.screen(row(i, n));
        return new int[]{r[0], r[1], r[2] + PLATE_STEP + BESIDE, r[3]};
    }

    /** A name that fits w: whole, else without its first word ("Trork Doctor Witch" is "Doctor Witch"), else its last alone. */
    static String fit(Kit kit, String name, int px, int w) {
        String s = name;
        while (roomy(kit, s, px) > w + 2 && s.indexOf(' ') > 0) s = s.substring(s.indexOf(' ') + 1);
        return s;
    }
}
