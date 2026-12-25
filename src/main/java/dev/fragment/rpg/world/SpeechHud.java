package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.server.core.entity.entities.player.hud.CustomUIHud;
import com.hypixel.hytale.server.core.ui.Anchor;
import com.hypixel.hytale.server.core.ui.Value;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import com.hypixel.hytale.server.core.universe.PlayerRef;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

/**
 * The caption a line is read in: the speaker's face, their name in their own colour, what they lost while the player gets to know
 * them, and the line. A HUD of its own under its own key, from the markup and the measures tools/speech_ui.py writes
 * (Say/Say.ui, rpg/speech.json), so the fight's panels need not know of it. The plate is as wide as its words; the keeper's lip is
 * lamplight, Linnet's plate is her slate. Every method only adds commands to a builder; {@link Speech} sends them.
 */
final class SpeechHud extends CustomUIHud {
    static final String KEY = "FragmentRPG:Speech", DIR = "Hud/FragmentRPG/Say/", FILE = DIR + "Say.ui", ROAD = DIR + "Road.ui";
    static final String KEEPER = DIR + "Art/Keeper.png";
    static final String INK = "#f2ead6", CHALK = "#eef2f0", DRAWN = "#a9b7b4";
    /** The same on the road, where it stands on paper, on the keeper's dark stick or on the slate. */
    static final String PEN = "#3a1a14", PENCIL = "#7a4a30", LAMP = "#ffe9b8";

    /** The caption's measures, as its generator wrote them; letters: the widths of space to ~, 1000 an em. */
    record Measures(int w, int h, int top, int topFoot, int face, int plateH, int plateTop, int under, int textLeft, int textRight, double pad, int name, int tag, int text, int key,
                    double margin, int[] letters, Road road) {
        /** How wide the client draws these words at this size. */
        int width(String s, int px) {
            double sum = 0;
            for (char c : s.toCharArray()) sum += c >= 32 && c < 127 ? letters[c - 32] : 700;
            return (int) Math.ceil(sum * Zoom.real(px) * margin / 1000);
        }
    }

    /** The measures of the caption on the road: the head in its frame, the sheet that begins behind it, the slat with the name on the sheet's upper edge. */
    record Road(int w, int h, int top, int face, int frame, int plateH, int plateTop, int under, int textLeft, int textRight, double pad, int name, int tag, int text, int key, int slat, int slatTop, int least) { }

    static final Measures M = read();

    /** One line as it is shown. cls: whose class's enamel the frame has on the road, or null; face: a texture's path. tag: beside the name, or null. his: the keeper's. slate: written, not said. more: another line follows, F reads on. */
    record Line(String by, String colour, String cls, String face, String tag, String text, boolean his, boolean slate, boolean more) { }

    SpeechHud(PlayerRef player) {
        super(player, KEY);
    }

    private static Measures read() {
        try (InputStream in = SpeechHud.class.getClassLoader().getResourceAsStream("rpg/speech.json")) {
            if (in == null) throw new IllegalStateException("rpg/speech.json is not in the jar");
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            JsonArray a = o.getAsJsonArray("letters");
            int[] letters = new int[a.size()];
            for (int i = 0; i < letters.length; i++) letters[i] = a.get(i).getAsInt();
            JsonObject r = o.getAsJsonObject("road");
            Road road = new Road(n(r, "w"), n(r, "h"), n(r, "top"), n(r, "face"), n(r, "frame"), n(r, "plateH"), n(r, "plateTop"), n(r, "under"), n(r, "textLeft"), n(r, "textRight"), r.get("pad").getAsDouble(), n(r, "name"), n(r, "tag"),
                    n(r, "text"), n(r, "key"), n(r, "slat"), n(r, "slatTop"), n(r, "least"));
            return new Measures(n(o, "w"), n(o, "h"), n(o, "top"), n(o, "topFoot"), n(o, "face"), n(o, "plateH"), n(o, "plateTop"), n(o, "under"), n(o, "textLeft"), n(o, "textRight"), o.get("pad").getAsDouble(),
                    n(o, "name"), n(o, "tag"), n(o, "text"), n(o, "key"), o.get("margin").getAsDouble(), letters, road);
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read rpg/speech.json", e);
        }
    }

    private static int n(JsonObject o, String key) {
        return o.get(key).getAsInt();
    }

    @Override
    protected void build(UICommandBuilder cmd) {
        cmd.append(FILE);
        cmd.append(ROAD);
    }

    void send(UICommandBuilder cmd) {
        try {
            update(false, cmd);
        } catch (RuntimeException e) {
            Quiet.once("sending a caption", e);
        }
    }

    /** The whole of a line in brackets is a thing done or drawn: it is shown without them, in another chalk. */
    static boolean drawn(String text) {
        return text.length() > 2 && text.startsWith("[") && text.indexOf(']') == text.length() - 1;
    }

    /** The words as they are shown: what is done or drawn begins as a sentence does. */
    static String words(String text) {
        return drawn(text) ? Character.toUpperCase(text.charAt(1)) + text.substring(2, text.length() - 1) : text;
    }

    /** Where the face begins, where the plate begins and how wide it is, and how wide the words are, for this line. */
    static int[] place(Line l) {
        String text = words(l.text);
        int top = M.width(l.by, M.name) + (l.tag == null ? 0 : 12 + M.width(l.tag, M.tag));
        int words = Math.max(150, Math.max(M.width(text, M.text), top));
        int plate = M.textLeft + words + M.textRight + (l.more ? M.key + 12 : 0);
        int left = Math.max(0, (M.w - (M.face - M.under + plate)) / 2);
        return new int[]{left, left + M.face - M.under, plate, words};
    }

    /** Shows a line in place of whatever was there; its own place on the screen is {@link #at}'s. */
    static void line(UICommandBuilder cmd, Line l) {
        int[] p = place(l);
        String shown = l.slate ? "#SpeechSlate" : l.his ? "#SpeechPlateHis" : "#SpeechPlate";
        for (String id : new String[]{"#SpeechPlate", "#SpeechPlateHis", "#SpeechSlate"}) {
            BattleHud.show(cmd, id, id.equals(shown));
            if (id.equals(shown)) BattleHud.place(cmd, id, p[1] - M.pad, M.plateTop - M.pad, p[2] + 2 * M.pad, M.plateH + 2 * M.pad);
        }
        BattleHud.place(cmd, "#SpeechWho", p[0], 4, M.face, M.face);
        cmd.set("#SpeechFace.Background", l.face);
        BattleHud.show(cmd, "#SpeechLip", !l.his);
        BattleHud.show(cmd, "#SpeechLipHis", l.his);
        int x = p[1] + M.textLeft, name = M.width(l.by, M.name);
        BattleHud.place(cmd, "#SpeechName", x, M.plateTop + 8, name + 8, 24);
        BattleHud.text(cmd, "#SpeechName", l.by);
        BattleHud.colour(cmd, "#SpeechName", l.colour);
        BattleHud.show(cmd, "#SpeechTag", l.tag != null);
        if (l.tag != null) {
            BattleHud.place(cmd, "#SpeechTag", x + name + 12, M.plateTop + 9, M.width(l.tag, M.tag) + 8, 24);
            BattleHud.text(cmd, "#SpeechTag", l.tag);
        }
        boolean drawn = drawn(l.text);
        BattleHud.place(cmd, "#SpeechText", x, M.plateTop + 31, p[3] + 8, 36);
        BattleHud.text(cmd, "#SpeechText", words(l.text));
        BattleHud.colour(cmd, "#SpeechText", drawn ? DRAWN : l.slate ? CHALK : INK);
        BattleHud.show(cmd, "#SpeechKey", l.more);
        if (l.more) BattleHud.place(cmd, "#SpeechKey", p[1] + p[2] - M.key - 16, M.plateTop + (M.plateH - M.key) / 2, M.key, M.key);
    }

    /** On the road: where the head's frame begins, where the sheet begins and how wide it is, how wide the words are, how wide the slat is. */
    static int[] road(Line l) {
        Road r = M.road;
        int slat = M.width(l.by, r.name) + (l.tag == null ? 0 : 14 + M.width(l.tag, r.tag)) + 40;
        int words = Math.max(r.least, Math.max(M.width(words(l.text), r.text), slat + 10));
        int plate = r.textLeft + words + r.textRight + (l.more ? r.key + 14 : 0);
        int left = Math.max(0, (r.w - (r.frame - r.under + plate)) / 2);
        return new int[]{left, left + r.frame - r.under, plate, words, slat};
    }

    /** Shows a line on the road, in the road's own hand: paper for the band, the slate for whoever writes, his stick for the keeper. */
    static void onRoad(UICommandBuilder cmd, Line l) {
        Road r = M.road;
        int[] p = road(l);
        String shown = l.slate ? "#SpeechRoadSlate" : l.his ? "#SpeechRoadStick" : "#SpeechRoadPaper";
        for (String id : new String[]{"#SpeechRoadPaper", "#SpeechRoadStick", "#SpeechRoadSlate"}) {
            BattleHud.show(cmd, id, id.equals(shown));
            double pad = l.slate ? M.pad : r.pad;
            if (id.equals(shown)) BattleHud.place(cmd, id, p[1] - pad, r.plateTop - pad, p[2] + 2 * pad, r.plateH + 2 * pad);
        }
        int x = p[1] + r.textLeft, name = M.width(l.by, r.name), top = (r.h - r.frame) / 2;
        BattleHud.place(cmd, "#SpeechRoadBoard", x - 14, r.slatTop, p[4], r.slat);
        BattleHud.place(cmd, "#SpeechRoadName", x + 6, r.slatTop, name + 8, r.slat - 2);
        BattleHud.text(cmd, "#SpeechRoadName", l.by);
        BattleHud.colour(cmd, "#SpeechRoadName", l.colour);
        BattleHud.show(cmd, "#SpeechRoadTag", l.tag != null);
        if (l.tag != null) {
            BattleHud.place(cmd, "#SpeechRoadTag", x + 6 + name + 14, r.slatTop, M.width(l.tag, r.tag) + 8, r.slat - 1);
            BattleHud.text(cmd, "#SpeechRoadTag", l.tag);
        }
        BattleHud.place(cmd, "#SpeechRoadText", x, r.plateTop + 38, p[3] + 8, 56);
        BattleHud.text(cmd, "#SpeechRoadText", words(l.text));
        boolean drawn = drawn(l.text);
        BattleHud.colour(cmd, "#SpeechRoadText", l.slate ? drawn ? DRAWN : CHALK : l.his ? LAMP : drawn ? PENCIL : PEN);
        BattleHud.place(cmd, "#SpeechRoadFace", p[0] + (r.frame - r.face) / 2, top + (r.frame - r.face) / 2, r.face, r.face);
        cmd.set("#SpeechRoadFace.Background", l.face);
        BattleHud.place(cmd, "#SpeechRoadFrame", p[0], top, r.frame, r.frame);
        String ring = "Head" + (l.his ? "Keeper" : l.cls == null ? "Other" : l.cls);
        cmd.set("#SpeechRoadFrame.Background", WayHud.path(WayHud.DATA.getAsJsonObject("pieces").has(ring) ? ring : "HeadOther"));
        BattleHud.show(cmd, "#SpeechRoadKey", l.more);
        if (l.more) BattleHud.place(cmd, "#SpeechRoadKey", p[1] + p[2] - r.key - 24, r.plateTop + (r.plateH - r.key) / 2 + 8, r.key, r.key);
    }

    /** The whole caption's place: over a fight's bar, or on the road over what the hand can do; so many units under where it rests (it rises into it as it comes). */
    static void at(UICommandBuilder cmd, boolean foot, int below) {
        Anchor a = new Anchor();
        a.setTop(Value.of(Zoom.out((foot ? M.road.top : M.top) + below, Zoom.ALL)));
        a.setWidth(Value.of(Zoom.out(foot ? M.road.w : M.w, Zoom.ALL)));
        a.setHeight(Value.of(Zoom.out(foot ? M.road.h : M.h, Zoom.ALL)));
        cmd.setObject((foot ? "#SpeechRoad" : "#Speech") + ".Anchor", a);
    }

    /** One of the two is there, or neither. */
    static void shown(UICommandBuilder cmd, boolean on, boolean foot) {
        BattleHud.show(cmd, "#Speech", on && !foot);
        BattleHud.show(cmd, "#SpeechRoad", on && foot);
    }
}
