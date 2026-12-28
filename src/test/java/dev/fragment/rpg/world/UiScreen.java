package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.hypixel.hytale.protocol.packets.interface_.CustomUICommand;
import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.sim.Fixtures;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * The interface laid out as the client lays it, for a test: the .ui files, the commands the code sends, and a window's size. It says
 * what a player could not read: a text wider than its box, a text on the rim of the frame it stands in, a piece over another, a
 * piece off the screen, a text too small. The same arithmetic as tools/hud_proof.py (which also paints it, and sees what covers
 * what); a proof of ours, never of the client. Everything here is in the client's own units, the window's height over 1080: what the markup and the commands say (what the
 * code counts in is another: Zoom).
 */
final class UiScreen {
    /** The windows it is looked at in: a small one, a common one, his own. */
    static final int[][] WINDOWS = {{1280, 720}, {1920, 1080}, {2559, 1461}};
    /** The frames of the kit a text can stand in: how thick each one's rim is, and the room a text keeps to it. */
    private static final Map<String, Integer> RIMS = Map.of("Slab", 4, "SlabGold", 4, "SlabFoe", 4, "SlabFoeOn", 4, "SlabAlly", 4, "SlabDim", 4, "Pill", 1, "PillWarn", 4, "LeafRow", 1, "PillWood", 2);
    /** Whole pieces a number stands in, which are a frame of their own. */
    private static final Map<String, Integer> OWN = Map.of("LeafOn", 2, "Countdown", 3);
    /** A letter's ink over and under the middle of its line, in shares of its size (Nunito Sans): capitals, and what hangs under. */
    private static final double CAPS = 0.36, HANGS = 0.20;

    static final class El {
        final String kind, id;
        final Map<String, Object> props = new HashMap<>();
        final List<El> kids = new ArrayList<>();
        double[] rect;

        El(String kind, String id) {
            this.kind = kind;
            this.id = id;
        }

        El copy() {
            El e = new El(kind, id);
            e.props.putAll(props);
            for (El k : kids) e.kids.add(k.copy());
            return e;
        }

        @SuppressWarnings("unchecked")
        Map<String, Object> map(String prop) {
            return props.get(prop) instanceof Map<?, ?> m ? (Map<String, Object>) m : Map.of();
        }

        boolean shown() {
            return !Boolean.FALSE.equals(props.get("Visible"));
        }
    }

    private static final Map<String, List<El>> FILES = new HashMap<>();
    final List<El> roots = new ArrayList<>();
    private final Map<String, El> byId = new HashMap<>();
    private final Kit kit;

    UiScreen(Kit kit, UICommandBuilder cmd) {
        this.kit = kit;
        for (CustomUICommand c : cmd.getCommands()) apply(c);
    }

    /** Every text that is to be seen, as it is said. */
    List<String> texts() {
        List<String> out = new ArrayList<>();
        for (El e : roots) said(e, out, false);
        return out;
    }

    /** The names cut in gold that are to be seen (the kit's Word_ and Big_), by their keys. */
    List<String> baked() {
        List<String> out = new ArrayList<>();
        for (El e : roots) said(e, out, true);
        return out;
    }

    private static void said(El e, List<String> out, boolean baked) {
        if (!e.shown()) return;
        if (!baked && e.props.get("Text") instanceof String t && !t.isBlank()) out.add(t);
        if (baked) {
            Matcher m = Pattern.compile("Kit/(?:Word|Big)_([A-Za-z0-9]+)\\.png").matcher(String.valueOf(e.props.get("Background")));
            if (m.find()) out.add(m.group(1));
        }
        for (El k : e.kids) said(k, out, baked);
    }

    // ------------------------------------------------------------------------------------------------- the markup read

    private static List<El> file(String name) {
        return FILES.computeIfAbsent(name, n -> {
            try {
                return new Reader(Files.readString(Fixtures.root().resolve(Path.of("assets", "Common", "UI", "Custom", n)), StandardCharsets.UTF_8)).all();
            } catch (IOException e) {
                throw new UncheckedIOException(e);
            }
        });
    }

    private static final class Reader {
        private static final Pattern HEAD = Pattern.compile("\\s*([A-Za-z]+)\\s*(?:#([A-Za-z0-9]+))?\\s*\\{"), PROP = Pattern.compile("\\s*([A-Za-z]+)\\s*:");
        private final String s;
        private int at;

        Reader(String text) {
            s = text.replaceAll("//[^\n]*", "");
        }

        List<El> all() {
            List<El> out = new ArrayList<>();
            for (Matcher m = HEAD.matcher(s); m.find(at) && m.start() == at || !s.substring(at).isBlank(); m = HEAD.matcher(s)) out.add(element());
            return out;
        }

        private El element() {
            Matcher m = HEAD.matcher(s);
            if (!m.find(at) || !s.substring(at, m.start()).isBlank()) throw new AssertionError("not an element: " + s.substring(at, Math.min(s.length(), at + 60)));
            El e = new El(m.group(1), m.group(2));
            at = m.end();
            while (true) {
                while (Character.isWhitespace(s.charAt(at))) at++;
                if (s.charAt(at) == '}') {
                    at++;
                    return e;
                }
                Matcher h = HEAD.matcher(s), p = PROP.matcher(s);
                h.region(at, s.length());
                p.region(at, s.length());
                if (h.lookingAt()) e.kids.add(element());
                else if (p.lookingAt()) {
                    at = p.end();
                    int from = at, depth = 0;
                    boolean quoted = false;
                    for (; s.charAt(at) != ';' || depth > 0 || quoted; at++) {
                        char c = s.charAt(at);
                        if (c == '"') quoted = !quoted;
                        else if (!quoted && c == '(') depth++;
                        else if (!quoted && c == ')') depth--;
                    }
                    e.props.put(p.group(1), value(s.substring(from, at).trim()));
                    at++;
                } else throw new AssertionError("neither a property nor an element: " + s.substring(at, Math.min(s.length(), at + 60)));
            }
        }

        private static Object value(String v) {
            if (v.startsWith("\"")) return v.substring(1, v.length() - 1);
            if (v.equals("true") || v.equals("false")) return v.equals("true");
            if (v.matches("-?\\d+")) return Integer.parseInt(v);
            if (!v.startsWith("(")) return v;
            Map<String, Object> out = new LinkedHashMap<>();
            int depth = 0, from = 1;
            for (int i = 1; i < v.length(); i++) {
                char c = v.charAt(i);
                if (c == '(') depth++;
                if (c == ')') depth--;
                if (c == ',' && depth == 0 || i == v.length() - 1) {
                    String part = v.substring(from, i).trim();
                    int colon = part.indexOf(':');
                    if (colon > 0) out.put(part.substring(0, colon).trim(), value(part.substring(colon + 1).trim()));
                    from = i + 1;
                }
            }
            return out;
        }
    }

    private void apply(CustomUICommand c) {
        switch (c.type) {
            case Append -> {
                for (El e : file(c.text)) {
                    El mine = e.copy();
                    roots.add(mine);
                    name(mine);
                }
            }
            case Set -> {
                int dot = c.selector.indexOf('.');
                El e = byId.get(c.selector.substring(1, dot));
                if (e == null) throw new AssertionError("a command for " + c.selector + ", which the markup does not have");
                String prop = c.selector.substring(dot + 1);
                JsonElement v = JsonParser.parseString(c.data).getAsJsonObject().get("0");
                if (prop.equals("Anchor")) {
                    Map<String, Object> a = new HashMap<>();
                    for (Map.Entry<String, JsonElement> x : ((JsonObject) v).entrySet()) if (x.getValue().isJsonPrimitive()) a.put(x.getKey(), x.getValue().getAsInt());
                    e.props.put(prop, a);
                } else if (prop.equals("Visible")) e.props.put(prop, v.getAsBoolean());
                else if (prop.equals("Style.TextColor")) {
                    Map<String, Object> st = new HashMap<>(e.map("Style"));
                    st.put("TextColor", v.getAsString());
                    e.props.put("Style", st);
                } else e.props.put(prop, v.getAsString());
            }
            default -> throw new AssertionError("a command this does not know: " + c.type);
        }
    }

    private void name(El e) {
        if (e.id != null) byId.put(e.id, e);
        for (El k : e.kids) name(k);
    }

    El at(String id) {
        return byId.get(id);
    }

    // ------------------------------------------------------------------------------------------------- the layout

    private double wide;            // how much wider a letter is set here than hud.json says: a small window rounds each to a whole pixel

    /** Everything laid out in a window of w by h pixels; what a player could not read in it. */
    /** Where an element lies in units on a window, {left, top, width, height}; null where it does not show. */
    double[] rect(String id, int w, int h) {
        double units = w * 1080.0 / h;
        for (El r : roots) lay(r, place(r, new double[]{0, 0, units, 1080}));
        List<El> drawn = new ArrayList<>();
        for (El r : roots) walk(r, List.of(), drawn, new HashMap<>());
        for (El e : drawn) if (id.equals(e.id)) return e.rect;
        return null;
    }

    /** The same in units of ours, as the code counts (Zoom); null where it does not show. */
    double[] ours(String id, int w, int h) {
        double[] r = rect(id, w, h);
        return r == null ? null : ours(id, r);
    }

    static double[] ours(String id, double[] rect) {
        double z = Zoom.of(id);
        return new double[]{rect[0] / z, rect[1] / z, rect[2] / z, rect[3] / z};
    }

    List<String> faults(int w, int h) {
        double units = w * 1080.0 / h;
        wide = h < 1000 ? 1.03 : 1;
        for (El r : roots) lay(r, place(r, new double[]{0, 0, units, 1080}));
        List<String> out = new ArrayList<>();
        List<El> drawn = new ArrayList<>(), pieces = new ArrayList<>();
        Map<El, List<El>> over = new HashMap<>();
        for (El r : roots) walk(r, List.of(), drawn, over);
        // a page puts the whole screen back under a dark (RpgDim): what lies behind them is seen, not read
        for (int i = drawn.size() - 1; i >= 0; i--) {
            if (drawn.get(i).id == null || !drawn.get(i).id.matches("Rpg\\w*Dim")) continue;
            drawn.subList(0, i).clear();
            break;
        }
        Set<String> piece = Set.copyOf(kit.places.pieces());
        for (El e : drawn) if (e.id != null && piece.contains(e.id)) pieces.add(e);
        for (int i = 0; i < pieces.size(); i++) {
            El a = pieces.get(i);
            for (int j = i + 1; j < pieces.size(); j++) {
                El b = pieces.get(j);
                if (over.get(b).contains(a) || over.get(a).contains(b)) continue;
                double m = meet(a.rect, b.rect);
                if (m > 1) out.add("overlap: #" + a.id + " and #" + b.id + " by " + Math.round(m));
            }
            if (a.rect[0] < -1 || a.rect[1] < -1 || a.rect[0] + a.rect[2] > units + 1 || a.rect[1] + a.rect[3] > 1081) out.add("off the screen: #" + a.id);
        }
        for (int i = 0; i < drawn.size(); i++) {
            El e = drawn.get(i);
            String t = text(e);
            if (t.isEmpty()) continue;
            int px = size(e);
            String who = "#" + e.id + " \"" + t + "\"";
            if (px < Zoom.LEAST) out.add("small: " + who + " is " + px);
            double tw = width(t, px);
            if (e.rect[2] > 0 && tw > e.rect[2] + 1) out.add("wide: " + who + " is " + Math.round(tw) + " in " + Math.round(e.rect[2]));
            Object align = e.map("Style").get("HorizontalAlignment");
            double x0 = e.rect[0] + ("Center".equals(align) ? (e.rect[2] - tw) / 2 : "End".equals(align) ? e.rect[2] - tw : 0), mid = e.rect[1] + e.rect[3] / 2;
            double y0 = mid - CAPS * px, y1 = mid + CAPS * px + (t.matches(".*[gjpqy,;].*") ? HANGS * px : 0);
            El frame = null;
            double[] in = null;
            int rim = 0;
            for (El o : drawn.subList(0, i)) {
                String name = slab(o);
                Integer r = name == null ? null : RIMS.getOrDefault(name, OWN.get(name));
                if (r == null) continue;
                double pad = kit.get(name).pad() * Zoom.ALL;
                double[] f = {o.rect[0] + pad, o.rect[1] + pad, o.rect[2] - 2 * pad, o.rect[3] - 2 * pad};
                double cx = x0 + tw / 2;
                if (cx < f[0] || cx > f[0] + f[2] || mid < f[1] || mid > f[1] + f[3] || in != null && in[2] * in[3] <= f[2] * f[3]) continue;
                frame = o;
                in = f;
                rim = r;
            }
            if (frame == null) continue;
            double runs = Math.max(Math.max(in[0] + rim - x0, x0 + tw - (in[0] + in[2] - rim)), Math.max(in[1] + rim - y0, y1 - (in[1] + in[3] - rim)));
            if (runs > 0.5) out.add("on its frame: " + who + " runs " + Math.round(runs * 10) / 10.0 + " into the rim of #" + frame.id);
        }
        return out;
    }

    private static void walk(El e, List<El> above, List<El> drawn, Map<El, List<El>> over) {
        if (!e.shown() || e.rect == null) return;
        over.put(e, above);
        drawn.add(e);
        List<El> mine = new ArrayList<>(above);
        mine.add(e);
        for (El k : e.kids) walk(k, mine, drawn, over);
    }

    private static double meet(double[] a, double[] b) {
        double w = Math.min(a[0] + a[2], b[0] + b[2]) - Math.max(a[0], b[0]), h = Math.min(a[1] + a[3], b[1] + b[3]) - Math.max(a[1], b[1]);
        return w > 0 && h > 0 ? Math.min(w, h) : 0;
    }

    private static String text(El e) {
        return e.kind.equals("Label") && e.props.get("Text") instanceof String s ? s : "";
    }

    private static int size(El e) {
        return e.map("Style").get("FontSize") instanceof Integer i ? i : 14;
    }

    private double width(String s, int px) {
        return Math.ceil(kit.places.drawn(s, px)) * wide;
    }

    /** The kit's piece an element draws; null for a colour or nothing. */
    private static String slab(El e) {
        Object path = e.props.get("Background") instanceof String s ? s : e.map("Background").get("TexturePath");
        return path instanceof String p && p.endsWith(".png") ? p.substring(p.lastIndexOf('/') + 1, p.length() - 4) : null;
    }

    private void lay(El e, double[] box) {
        e.rect = box;
        if ("Left".equals(e.props.get("LayoutMode"))) {
            double x = box[0];
            for (El k : e.kids) {
                k.rect = null;
                if (!k.shown()) continue;
                Map<String, Object> a = k.map("Anchor");
                double w = a.get("Width") instanceof Integer i ? i : k.kind.equals("Label") ? width(text(k), size(k)) : 0, top = a.get("Top") instanceof Integer i ? i : 0;
                double left = a.get("Left") instanceof Integer i ? i : 0;
                lay(k, new double[]{x + left, box[1] + top, w, a.get("Height") instanceof Integer i ? i : box[3] - top});
                x += left + w;
            }
            return;
        }
        for (El k : e.kids) lay(k, place(k, box));
    }

    private static double[] place(El e, double[] b) {
        Map<String, Object> a = e.map("Anchor");
        if (a.get("Full") instanceof Integer f) return new double[]{b[0] + f, b[1] + f, b[2] - 2 * f, b[3] - 2 * f};
        double[] x = span(b[0], b[2], (Integer) a.get("Left"), (Integer) a.get("Right"), (Integer) a.get("Width"));
        double[] y = span(b[1], b[3], (Integer) a.get("Top"), (Integer) a.get("Bottom"), (Integer) a.get("Height"));
        return new double[]{x[0], y[0], x[1], y[1]};
    }

    private static double[] span(double lo, double size, Integer near, Integer far, Integer length) {
        if (near != null && length != null) return new double[]{lo + near, length};
        if (far != null && length != null) return new double[]{lo + size - far - length, length};
        if (near != null && far != null) return new double[]{lo + near, size - near - far};
        if (length != null) return new double[]{lo + (size - length) / 2, length};
        if (near != null) return new double[]{lo + near, size - near};
        return far != null ? new double[]{lo, size - far} : new double[]{lo, size};
    }
}
