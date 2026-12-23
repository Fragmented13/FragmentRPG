package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.Anchor;
import com.hypixel.hytale.server.core.ui.Value;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import dev.fragment.rpg.foot.Guide;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * The screen of a walk: the mark of what waits, sliding along the top as the player turns and sitting at the end he must turn to;
 * the line that says what to do now, whose plate lights up when it changes; what has just happened; and what F does where he
 * stands. tools/way_ui.py writes its markup, its textures and way.json (sizes, places, letters). A HUD of its own beside the fight's. Only what has
 * changed is sent, once a tick at the most.
 */
final class WayHud extends CustomUIHud {
    static final String KEY = "FragmentRPG:Way", DIR = "Hud/FragmentRPG/Way/";
    /** One root a file, as in every panel the client has been seen to take. */
    static final String[] FILES = {"Mark.ui", "MarkA.ui", "MarkB.ui", "MarkC.ui", "Line.ui", "Told.ui", "Hand.ui"};
    /** The client draws its text this much wider than the face's own measure (the interface lane, measured on five labels). */
    private static final double WIDER = 1.02;
    /** How long a new line's plate is lit, ms. */
    private static final long NEW = 1400;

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

    private static int n(String part, String key) {
        return DATA.getAsJsonObject(part).get(key).getAsInt();
    }

    private UICommandBuilder cmd = new UICommandBuilder();
    private String line, said, handName, handDoes;
    private boolean lineOn, toldOn, handOn, handKey = true;
    private long lit = -1;

    private final boolean sent;

    /** sent: false where the walk goes without this screen (look.json walk.screen); its words are still kept (now). */
    WayHud(PlayerRef player, boolean sent) {
        super(player, KEY);
        this.sent = sent;
    }

    /** What stands on it now: what has happened before what to do; null for nothing. */
    String now() {
        return toldOn ? said : lineOn ? line : null;
    }

    @Override
    protected void build(UICommandBuilder b) {
        for (String f : FILES) b.append(DIR + f);
    }

    /** How wide a text is drawn at a size. */
    static double width(String s, double px) {
        double w = 0;
        for (int i = 0; i < s.length(); i++) w += s.charAt(i) < 128 ? LETTERS[s.charAt(i)] : 0.6;
        return w * px * WIDER;
    }

    /** A plate's width for its words: never less than its least. */
    static int plate(String part, String s) {
        return Math.max(n(part, "least"), (int) Math.ceil(width(s, n(part, "px")) + 2 * n(part, "side")));
    }

    private static void anchor(UICommandBuilder b, String id, Integer left, int top, int w, int h) {
        Anchor a = new Anchor();
        if (left != null) a.setLeft(Value.of(left));
        a.setTop(Value.of(top));
        a.setWidth(Value.of(w));
        a.setHeight(Value.of(h));
        b.setObject(id + ".Anchor", a);
    }

    private void show(String id, boolean on) {
        cmd.set(id + ".Visible", on);
    }

    /** One mark on the row along the top: what waits, or one way of a fork. */
    private final class Pin {
        private final String id;
        private int at = Integer.MIN_VALUE, side = 9;
        private String text, picture;
        private boolean on;

        Pin(String id) {
            this.id = id;
        }

        void put(Guide.Mark m) {
            if (m == null) {
                if (on) show(id + "Mark", false);
                on = false;
                return;
            }
            int w = n("mark", "w"), x = (int) Math.round(m.x()) - w / 2;
            if (x != at) anchor(cmd, id + "Mark", x, n("mark", "top"), w, n("mark", "h"));
            at = x;
            if (m.side() != side) {
                show(id + "Left", m.side() < 0);
                show(id + "Right", m.side() > 0);
                side = m.side();
            }
            if (!m.picture().equals(picture)) {
                cmd.set(id + "Picture.Background", DIR + WayHud.picture(m.picture()) + ".png");
                picture = m.picture();
            }
            if (!m.text().equals(text)) {
                int t = plate("tag", m.text()), pad = n("tag", "pad");
                cmd.set(id + "Text.Text", m.text());
                if (text == null || t != plate("tag", text)) anchor(cmd, id + "Tag", (w - t) / 2 - pad, n("tag", "top"), t + 2 * pad, n("tag", "h"));
                text = m.text();
            }
            if (!on) show(id + "Mark", true);
            on = true;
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

    /** The texture of one of foot.Next's pictures. */
    static String picture(String name) {
        String p = Character.toUpperCase(name.charAt(0)) + name.substring(1);
        return DATA.getAsJsonObject("pieces").has(p) ? p : "Road";
    }

    /** What to do now, or null for nothing; a new line lights its plate for a moment. */
    void line(String s, long now) {
        if (s == null) {
            if (lineOn) show("#RpgWayLine", false);
            lineOn = false;
            line = null;
            return;
        }
        if (!s.equals(line)) {
            int pad = n("line", "pad"), w = plate("line", s) + 2 * pad;
            cmd.set("#RpgWayNow.Text", s);
            anchor(cmd, "#RpgWayLine", null, n("line", "top"), w, n("line", "h"));
            show("#RpgWayNew", true);
            lit = now + NEW;
            line = s;
        } else if (lit >= 0 && now >= lit) {
            show("#RpgWayNew", false);
            lit = -1;
        }
        if (!lineOn) show("#RpgWayLine", true);
        lineOn = true;
    }

    /** What has just happened, or null for nothing. It stands apart from what to do: also while a choice is told and the camera is out. */
    void told(String s) {
        if (s == null) {
            if (toldOn) show("#RpgWayTold", false);
            toldOn = false;
            return;
        }
        if (!s.equals(said)) {
            int pad = n("told", "pad");
            cmd.set("#RpgWaySaid.Text", s);
            anchor(cmd, "#RpgWayTold", null, n("told", "top"), plate("told", s) + 2 * pad, n("told", "h"));
        }
        said = s;
        if (!toldOn) show("#RpgWayTold", true);
        toldOn = true;
    }

    /** A text over at most so many lines, each no wider than the hand's plate has room for; what is left over ends in a dot-dot-dot. */
    static List<String> wrap(String s, double px, double room, int most) {
        List<String> out = new ArrayList<>();
        StringBuilder b = new StringBuilder();
        String[] words = s.trim().split("\\s+");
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

    /** What is near and what F does with it (key), or why it does nothing; null for nothing near. */
    void hand(String name, String does, boolean key) {
        if (name == null) {
            if (handOn) show("#RpgWayHand", false);
            handOn = false;
            return;
        }
        if (!name.equals(handName)) cmd.set("#RpgWayName.Text", name);
        handName = name;
        String d = does == null ? "" : does;
        if (!d.equals(handDoes)) {
            List<String> l = d.isBlank() ? List.of() : wrap(d, n("hand", "px"), n("hand", "text"), 2);
            cmd.set("#RpgWayDoesA.Text", l.isEmpty() ? "" : l.getFirst());
            cmd.set("#RpgWayDoesB.Text", l.size() < 2 ? "" : l.get(1));
        }
        handDoes = d;
        if (key != handKey) show("#RpgWayKey", key);
        handKey = key;
        if (!handOn) show("#RpgWayHand", true);
        handOn = true;
    }

    /** What leads him goes: a question, a fight, the camera out. What is told stays the caller's. */
    void hide() {
        mark(null);
        ways(List.of());
        line(null, 0);
        hand(null, null, true);
    }

    /** What has changed since the last time goes out. */
    void send() {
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
        if (cmd.getCommands().length == 0) return null;
        UICommandBuilder b = cmd;
        cmd = new UICommandBuilder();
        return b;
    }
}
