package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import dev.fragment.rpg.foot.Guide;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * The screen of a walk, in a storybook's hand (paper, brass, things built of blocks), where a fight's is a war table of slate: a compass over what waits,
 * with the thing itself in it and a needle that turns; a strip with the one thing to do now, or what has just happened, that unrolls as it is news and
 * rolls up again into the compass; what F does; what was found; the four of them as heads with a line of health, whole plates where it matters; what they
 * carry; the ways of a fork, a sheet each. tools/way_ui.py writes its markup and way.json (sizes, places, letters), design/render/map6.py its pictures. A HUD of
 * its own beside the fight's. Only what has changed is sent, once a tick at the most.
 */
final class WayHud extends CustomUIHud {
    static final String KEY = "FragmentRPG:Way", DIR = "Hud/FragmentRPG/Way/";
    /** One root a file, as in every panel the client has been seen to take; what is drawn over the rest comes last. */
    static final String[] FILES = {"Band.ui", "Purse.ui", "Row.ui", "Told.ui", "Line.ui", "Found.ui", "Hand.ui", "Fork.ui"};
    /** The client draws its text this much wider than the face's own measure (the interface lane, measured on five labels). */
    private static final double WIDER = 1.02;
    /** How long a thing to do is news, and what was found stands, ms; how many ticks the strip takes to unroll and a plate to come out. */
    static final long NEWS = 6500, FINDS = 2900;
    static final int ROLL = 6, GROW = 4;
    /** How long a member's whole plate stands after its health has changed, ms; and below which share of it it stays. */
    static final long PLATE = 6000;
    static final double HURT = 0.6;
    private static final String GAIN = "#1c6c2c", LOSS = "#a02418", INK = "#3a1a14";

    /** way.json. */
    static final JsonObject DATA = data();
    private static final double[] LETTERS = new double[128];

    static {
        JsonObject l = DATA.getAsJsonObject("letters");
        for (String c : l.keySet()) LETTERS[c.charAt(0)] = l.get(c).getAsDouble();
    }

    private static JsonObject data() {
        try (InputStream in = WayHud.class.getResourceAsStream("/rpg/way.json")) {
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (Exception e) {
            throw new IllegalStateException("rpg/way.json cannot be read", e);
        }
    }

    /** The zoom of the road's screen ("all") and of its map ("map"), as the generator wrote them at ({@link Zoom}). */
    static double zoomOf(String which) {
        return DATA.getAsJsonObject("zoom").get(which).getAsDouble();
    }

    static int n(String part, String key) {
        return DATA.getAsJsonObject(part).get(key).getAsInt();
    }

    private static int[] four(String part, String key) {
        JsonArray a = DATA.getAsJsonObject(part).getAsJsonArray(key);
        return new int[]{a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt()};
    }

    /** The side of a square piece, in units. */
    static int side(String piece) {
        return DATA.getAsJsonObject("pieces").getAsJsonObject(piece).get("w").getAsInt();
    }

    private final Sent s = new Sent();
    private final boolean sent;
    /** Reduced motion: nothing unrolls, grows or hops; it is there, or it is gone. */
    private boolean calm;

    /** sent: false where the walk goes without this screen (look.json walk.screen); its words are still kept (now). */
    WayHud(PlayerRef player, boolean sent) {
        super(player, KEY);
        this.sent = sent;
        s.hidden("#RpgWayLine", "#RpgWayTold", "#RpgWayFound", "#RpgWayHand", "#RpgWayBand", "#RpgWayPurse", "#RpgWayFork", "#RpgWayMark", "#RpgWayAMark", "#RpgWayBMark", "#RpgWayCMark");
        for (int i = 0; i < n("band", "rows"); i++) s.hidden("#RpgWayP" + i, "#RpgWayP" + i + "Plate", "#RpgWayP" + i + "Name", "#RpgWayP" + i + "Now", "#RpgWayP" + i + "Eve", "#RpgWayP" + i + "EveText");
        for (int i = 0; i < CARDS; i++) s.hidden("#RpgWayC" + i);
    }

    void calm(boolean on) {
        calm = on;
    }

    @Override
    protected void build(UICommandBuilder b) {
        for (String f : FILES) b.append(DIR + f);
    }

    /** How wide a text is drawn at a size, in units of ours. */
    static double width(String t, double px) {
        return width(t, px, Zoom.ALL);
    }

    /** The same for what has a zoom of its own (the map): no letter is set smaller than the least. */
    static double width(String t, double px, double zoom) {
        double w = 0;
        for (int i = 0; i < t.length(); i++) w += t.charAt(i) < 128 ? LETTERS[t.charAt(i)] : 0.6;
        return w * Zoom.real(px, zoom) * WIDER;
    }

    /** A tag's width for its words: never less than its least. */
    static int plate(String part, String t) {
        return Math.max(n(part, "least"), (int) Math.ceil(width(t, n(part, "px")) + 2 * n(part, "side")));
    }

    /** The strip's width for its words, the thing at its head and its torn end. */
    static int strip(String t) {
        return Math.max(n("line", "least"), (int) Math.ceil(width(t, n("line", "px"))) + n("line", "left") + n("line", "right"));
    }

    /** The picture of a place of the road (foot.Next.PICTURES) in one of its sizes: "Pin", "Stop", "Now", "Side". */
    static String piece(String size, String name) {
        String p = size + (name == null || name.isEmpty() ? "Road" : Character.toUpperCase(name.charAt(0)) + name.substring(1));
        return DATA.getAsJsonObject("pieces").has(p) ? p : size + (size.equals("Side") ? "Event" : "Road");
    }

    static String path(String piece) {
        return DIR + piece + ".png";
    }

    // ================================================================================= the marks

    /** One mark on the row along the top: what waits, or one way of a fork. */
    private final class Pin {
        private final String id;

        Pin(String id) {
            this.id = id;
        }

        void put(Guide.Mark m) {
            if (m == null) {
                s.show(id + "Mark", false);
                return;
            }
            int w = n("mark", "w"), pad = n("tag", "pad"), t = plate("tag", m.text()), size = n("mark", "needle");
            s.place(id + "Mark", (int) Math.round(m.x() / Zoom.ALL) - w / 2, n("mark", "top"), w, n("mark", "h"));
            s.tex(id + "Picture", path(piece("Pin", m.picture())));
            int turn = Math.floorMod((int) Math.round(m.turn() / 15), 24);
            double a = Math.toRadians(turn * 15), orbit = n("mark", "orbit");
            s.tex(id + "Needle", path(String.format("Needle%02d", turn)));
            s.place(id + "Needle", (int) Math.round(w / 2.0 + orbit * Math.sin(a) - size / 2.0), (int) Math.round(n("mark", "mid") - orbit * Math.cos(a) - size / 2.0), size, size);
            s.place(id + "Tag", (w - t) / 2 - pad, n("tag", "top"), t + 2 * pad, n("tag", "h"));
            s.text(id + "Text", m.text());
            s.show(id + "Mark", true);
        }
    }

    private final Pin mark = new Pin("#RpgWay");
    private final Pin[] ways = {new Pin("#RpgWayA"), new Pin("#RpgWayB"), new Pin("#RpgWayC")};

    /** The mark as the guide has it, or none. */
    void mark(Guide.Mark m) {
        mark.put(m);
    }

    /** The marks of a fork's ways, each over its mouth; none for none. */
    void ways(List<Guide.Mark> m) {
        for (int i = 0; i < ways.length; i++) ways[i].put(i < m.size() ? m.get(i) : null);
    }

    // ================================================================================= the strip

    /** What there is to do, what has just happened (it goes first), and what stands on the strip. */
    private String line, picture, said, on;
    private long news = -1;
    private int open;

    /** What stands on it now: what has happened before what to do; null for nothing. */
    String now() {
        return said != null ? said : line;
    }

    /** What to do now, or null for nothing, and the piece it is about. It is on the strip while it is news; then the mark alone goes on saying it. */
    void line(String t, String piece, long now) {
        if (t != null && !t.equals(line)) news = now + NEWS;
        line = t;
        picture = piece;
    }

    /** A crest stands where the strip does (a land's name, a level): the strip is away for as long, and says what it had to say after it. */
    private boolean quiet;

    void quiet(boolean on, long now) {
        quiet = on;
        if (on && line != null) news = now + NEWS;
    }

    /** What has just happened, or null for nothing: it takes the strip for as long as it is told. */
    void told(String t) {
        said = t == null || t.isBlank() ? null : t;
    }

    /** What is counted in the place he is in, or null: a small tag that hangs under the strip, or in its place. */
    private String counts;

    void status(String t) {
        counts = t == null || t.isBlank() ? null : t;
    }

    private void unroll(long now) {
        String want = quiet ? null : said != null ? said : line != null && now < news ? line : null;
        if (want != null && !want.equals(on)) {
            if (on != null && open > ROLL / 2) open = ROLL / 2;                 // the next thing: the strip starts out of itself again, so that it is seen
            on = want;
            s.text("#RpgWayNow", want);
            s.tex("#RpgWayPic", path(piece("Pin", picture)));
        }
        int to = want != null ? ROLL : 0;
        boolean rises = open <= to;
        open = calm ? to : open < to ? open + 1 : open > to ? open - 1 : open;
        if (on != null) {
            // it comes quickly and settles, with its words before the last step; and it goes at once, never a wide strip with nothing on it (his game, Dec 24)
            double k = open / (double) ROLL, e = rises ? 1 - (1 - k) * (1 - k) : k * k;
            int pad = n("line", "pad"), full = strip(on), rolled = n("line", "rolled");
            s.place("#RpgWayLine", null, n("line", "top"), rolled + (int) Math.round((full - rolled) * e) + 2 * pad, n("line", "h"));
            s.show("#RpgWayNow", open >= (rises ? ROLL - 1 : ROLL));
        }
        s.show("#RpgWayLine", open > 0);
        if (open == 0) on = null;
        if (counts == null || quiet) {
            s.show("#RpgWayTold", false);
            return;
        }
        int pad = n("told", "pad");
        s.text("#RpgWaySaid", counts);
        s.place("#RpgWayTold", null, n("told", open > 0 ? "top" : "up"), plate("told", counts) + 2 * pad, n("told", "h"));
        s.show("#RpgWayTold", true);
    }

    // ================================================================================= what was found

    private record Find(String good, String num, String text) { }

    private final java.util.ArrayDeque<Find> finds = new java.util.ArrayDeque<>();
    private long foundFrom = -1;
    private Find shown;

    /** Something found: the thing (a good's name), how much of it, and a line beside it. One after another. How long until it has been read, ms. */
    long found(String good, String num, String text, long now) {
        finds.add(new Find(good, num, text));
        return (shown == null ? 0 : Math.max(0, foundFrom + FINDS - now)) + FINDS * finds.size();
    }

    private void find(long now) {
        if (shown != null && now - foundFrom >= FINDS) {
            shown = null;
            s.show("#RpgWayFound", false);
        }
        if (shown == null && !finds.isEmpty()) {
            shown = finds.poll();
            foundFrom = now;
            String p = "Good" + Character.toUpperCase(shown.good.charAt(0)) + shown.good.substring(1);
            s.tex("#RpgWayFoundPic", path(DATA.getAsJsonObject("pieces").has(p) ? p : "GoodGold"));
            s.text("#RpgWayFoundNum", shown.num);
            s.text("#RpgWayFoundText", cut(shown.text, n("found", "px"), n("found", "text")));
            s.show("#RpgWayFound", true);
        }
        if (shown == null) return;
        // it hops up out of the sheet, a little too far, and lies still
        int size = side("GoodGold"), i = calm ? HOP.length - 1 : (int) Math.min(HOP.length - 1, (now - foundFrom) / 33);
        int w = (int) Math.round(size * HOP[i][0]);
        s.place("#RpgWayFoundPic", n("found", "left") + (size - w) / 2, n("found", "top") + (size - w) + (int) Math.round(HOP[i][1]), w, w);
    }

    /** Its size and how far under its place it is, a tick each. */
    private static final double[][] HOP = {{0.5, 30}, {0.78, 6}, {1.04, -12}, {1.10, -16}, {1.05, -9}, {1.0, -2}, {0.98, 2}, {1.0, 0}};

    /** A text that fits its room, or its beginning and three dots. */
    static String cut(String t, double px, double room) {
        return cut(t, px, room, Zoom.ALL);
    }

    static String cut(String t, double px, double room, double zoom) {
        if (t == null) return "";
        if (width(t, px, zoom) <= room) return t;
        StringBuilder b = new StringBuilder(t);
        while (!b.isEmpty() && width(b + "...", px, zoom) > room) b.setLength(b.length() - 1);
        return b.toString().stripTrailing() + "...";
    }

    /** A text over at most so many lines, each no wider than its room; what is left over ends in a dot-dot-dot. */
    static List<String> wrap(String t, double px, double room, int most) {
        List<String> out = new ArrayList<>();
        StringBuilder b = new StringBuilder();
        String[] words = t.trim().split("\\s+");
        for (int i = 0; i < words.length; i++) {
            String more = b.isEmpty() ? words[i] : b + " " + words[i];
            if (b.isEmpty() || width(more, px) <= room) {
                b.setLength(0);
                b.append(more);
                continue;
            }
            if (out.size() + 1 == most) {
                while (!b.isEmpty() && width(b + "...", px) > room) b.setLength(b.length() - 1);
                out.add(b.toString().stripTrailing() + "...");
                return out;
            }
            out.add(b.toString());
            b.setLength(0);
            b.append(words[i]);
        }
        if (!b.isEmpty()) out.add(b.toString());
        return out;
    }

    /** The same in whole sentences: where not all of it fits, the last of them go, and only a first one that is too long by itself is cut. */
    static List<String> sentences(String t, double px, double room, int most) {
        for (String rest = t.trim(); ; ) {
            List<String> l = wrap(rest, px, room, most);
            int end = rest.lastIndexOf(". ", rest.length() - 2);
            if (l.isEmpty() || !l.getLast().endsWith("...") || end < 0) return l;
            rest = rest.substring(0, end + 1);
        }
    }

    /** How wide a way's sheet is among so many: its name in way.json and in the kit's pictures. */
    static String card(int ways) {
        return ways <= 2 ? "wide" : ways == 3 ? "mid" : "slim";
    }

    /** How wide a way's words may be among so many ways, in units. */
    static int words(int ways) {
        String on = card(ways).equals("slim") ? "Slim" : "";
        return n("fork", card(ways)) - n("fork", "text" + on) - n("fork", "end" + on);
    }

    // ================================================================================= what the hand can do

    /** What is near and what F does with it (key), or why it does nothing; null for nothing near. */
    void hand(String name, String does, boolean key) {
        if (name == null) {
            s.show("#RpgWayHand", false);
            return;
        }
        s.text("#RpgWayName", name);
        List<String> l = does == null || does.isBlank() ? List.of() : wrap(does, n("hand", "px"), n("hand", "text"), 2);
        s.text("#RpgWayDoesA", l.isEmpty() ? "" : l.getFirst());
        s.text("#RpgWayDoesB", l.size() < 2 ? "" : l.get(1));
        s.show("#RpgWayKey", key);
        s.show("#RpgWayHand", true);
    }

    // ================================================================================= the band

    /** One of them on foot. face: the path of a painted head; cls: whose colours the ring has; eve: what they do tonight, or null. */
    record Member(String face, String cls, String name, int hp, int max, String eve) { }

    private List<Member> four = List.of();
    private final int[] had = new int[8], out = new int[8];
    private final long[] until = new long[8];
    private boolean bandOn, whole;

    /** The band as it is now; whole: every plate, whatever their health (at a camp). None for none: a page or a fight shows them its own way. */
    void band(List<Member> all, boolean whole, long now) {
        for (int i = 0; i < all.size() && i < had.length; i++) {
            int now_ = all.get(i).hp * 10_000 + all.get(i).max;
            if (had[i] != 0 && had[i] != now_) until[i] = now + PLATE;
            had[i] = now_;
        }
        four = all;
        this.whole = whole;
        bandOn = !all.isEmpty();
    }

    private static String cls(String c) {
        return DATA.getAsJsonObject("pieces").has("Ring" + c) ? c : "Other";
    }

    private void plates(long now) {
        s.show("#RpgWayBand", bandOn);
        if (!bandOn) return;
        s.place("#RpgWayBandIn", 0, crowd ? 0 : n("band", "top"), n("band", "w"), n("band", "h"));    // (the sheets of four ways reach to the screen's edge)
        int[] small = four("band", "small"), full = four("band", "full"), sheet = four("band", "plate");
        int rows = n("band", "rows"), pad = n("band", "pad"), first = n("band", "first"), none = Math.max(0, rows - four.size());
        for (int r = 0; r < rows; r++) {
            String id = "#RpgWayP" + r;
            int i = r - none;                               // (a small band stands at the foot, as its plates do in a fight)
            s.show(id, i >= 0);
            if (i < 0) continue;
            Member m = four.get(i);
            boolean wide = whole || m.hp < HURT * m.max || now < until[i];
            out[i] = calm ? wide ? GROW : 0 : Math.max(0, Math.min(GROW, out[i] + (wide ? 1 : -1)));
            boolean read = out[i] == GROW;
            s.tex(id + "Face", m.face);
            s.tex(id + "Ring", path("Ring" + cls(m.cls)));
            s.show(id + "Plate", out[i] > 0);
            if (out[i] > 0) s.place(id + "Plate", sheet[0], sheet[1], first + (sheet[2] - first) * out[i] / GROW, sheet[3]);
            s.show(id + "Name", read);
            s.show(id + "Now", read);
            s.text(id + "Name", cut(m.name, n("band", "name"), n("band", "nameRoom")));
            s.text(id + "Now", m.hp + "/" + m.max);
            int[] b = read ? full : small;
            s.place(id + "Bed", b[0], b[1], b[2], b[3]);
            int room = b[2] - 2, w = m.hp <= 0 ? 0 : Math.max(3, (int) Math.round(room * Math.min(1.0, m.hp / (double) Math.max(1, m.max))));
            s.show(id + "Fill", w > 0);
            if (w > 0) s.place(id + "Fill", b[0] + 1, b[1] + 1, w, b[3] - 2);
            boolean eve = read && m.eve != null;
            s.show(id + "Eve", eve);
            s.show(id + "EveText", eve);
            if (eve) {
                int px = n("band", "eve"), w2 = (int) Math.ceil(width(m.eve, px)) + 28;
                s.text(id + "EveText", m.eve);
                s.place(id + "Eve", n("band", "eveLeft"), n("band", "eveTop"), w2 + 2 * pad, n("band", "eveH"));
            }
        }
    }

    // ================================================================================= what they carry

    private final int[] purse = {-1, -1, -1};
    private final long[] moved = new long[3];
    private static final String[] CARRIED = {"#RpgWayGold", "#RpgWayFood", "#RpgWayPotions"};

    /** Gold, food, potions; null for a time when a page shows them. What has just changed is green or red for a moment. */
    void purse(int[] p, long now) {
        s.show("#RpgWayPurse", p != null);
        if (p == null) return;
        for (int i = 0; i < 3; i++) {
            if (purse[i] >= 0 && purse[i] != p[i]) moved[i] = p[i] > purse[i] ? now + 2200 : -(now + 2200);
            purse[i] = p[i];
            s.text(CARRIED[i], Integer.toString(p[i]));
            boolean fresh = Math.abs(moved[i]) > now;
            s.colour(CARRIED[i], !fresh ? INK : moved[i] > 0 ? GAIN : LOSS);
        }
        s.place("#RpgWayPurseIn", 0, forked ? aside : n("purse", "top"), n("purse", "w"), n("purse", "h"));
    }

    // ================================================================================= a fork

    static final int CARDS = 4;
    private boolean forked, crowd;
    /** How much lower a fork's sheets are than the tallest. */
    private int aside;

    /** One way of a fork: what lies on it, what its sign says, and what is known of it. */
    record Way(String piece, String sign, String text) { }

    /** The ways of a fork, a sheet each, in the order of their mouths; near: the one he stands before (lit, a little higher), or -1. None for none. */
    void fork(List<Way> all, int near) {
        forked = !all.isEmpty();
        crowd = all.size() >= CARDS;
        s.show("#RpgWayFork", forked);
        if (!forked) return;
        int n = Math.min(CARDS, all.size()), w = n("fork", card(n)), gap = n("fork", "gap"), pad = n("fork", "pad"), room = n("fork", "room");
        int left = (room - (n * w + (n - 1) * gap)) / 2, px = n("fork", "px"), lines = n("fork", "lines"), h = n("fork", "h");
        boolean slim = card(n).equals("slim");              // four ways: a smaller painting each, so that the words have room
        int text = n("fork", slim ? "textSlim" : "text"), words = words(n);
        List<List<String>> said = new ArrayList<>();
        int most = 0;
        for (int i = 0; i < n; i++) {
            said.add(sentences(all.get(i).text, px, words, lines));
            most = Math.max(most, said.get(i).size());
        }
        String sheet = piece("", card(n)), size = slim ? "Stop" : "Now";
        boolean low = most <= 2;                            // little to read: a lower sheet, and the paintings stand out over its edge
        int down = low ? h - n("fork", "low") : 0;
        aside = down;
        h -= down;
        if (low) sheet += "Low";
        JsonArray foot = DATA.getAsJsonObject("map").getAsJsonObject("foot").getAsJsonArray(size);
        for (int i = 0; i < CARDS; i++) {
            String id = "#RpgWayC" + i;
            s.show(id, i < n);
            if (i >= n) continue;
            Way x = all.get(i);
            s.place(id, left + i * (w + gap) - pad, down + n("fork", i == near ? "raised" : "top"), w + 2 * pad, h + 2 * pad);
            s.tex(id + "Sheet", path(i == near ? sheet + "On" : sheet));
            String pic = piece(size, x.piece);
            s.tex(id + "Pic", path(pic));
            s.place(id + "Pic", pad + (slim ? 4 : 10), pad + h - 26 - (int) Math.round(foot.get(1).getAsDouble()), side(pic), side(pic));
            List<String> l = said.get(i);
            int lead = pad + (int) Math.round(10.4 * ((low ? 2 : lines) - l.size()));       // few words stand nearer the sheet's middle
            s.place(id + "Name", pad + text, lead + 14, w - text - 12, 34);
            for (int k = 0; k < lines; k++) s.place(id + "L" + k, pad + text, lead + 49 + 26 * k, w - text - 6, 26);
            s.text(id + "Name", cut(x.sign, n("fork", "name"), words));
            for (int k = 0; k < lines; k++) s.text(id + "L" + k, k < l.size() ? l.get(k) : "");
        }
    }

    // ================================================================================= every tick

    /** What leads him goes: a question, a fight, the camera out, the map before his eyes. What is told, the band and the purse stay the caller's. */
    void hide() {
        mark(null);
        ways(List.of());
        line = null;
        news = -1;
        hand(null, null, true);
        fork(List.of(), -1);
        counts = null;
    }

    /** What is told and found goes as well: another screen begins. */
    void bare() {
        hide();
        said = null;
        finds.clear();
        shown = null;
        open = 0;
        on = null;
        s.show("#RpgWayLine", false);
        s.show("#RpgWayTold", false);
        s.show("#RpgWayFound", false);
        band(List.of(), false, 0);
        s.show("#RpgWayBand", false);
        s.show("#RpgWayPurse", false);
    }

    /** One tick: the strip rolls, a plate comes out, a found thing hops. */
    void tick(long now) {
        unroll(now);
        find(now);
        plates(now);
    }

    /** One tick, and what has changed since the last time goes out. */
    void send(long now) {
        tick(now);
        UICommandBuilder b = taken();
        if (b == null || !sent) return;
        try {
            update(false, b);
        } catch (RuntimeException e) {
            Quiet.once("sending the walk's screen", e);
        }
    }

    /** The commands gathered so far, or null for none (a test reads them here). */
    UICommandBuilder taken() {
        return s.taken();
    }
}
