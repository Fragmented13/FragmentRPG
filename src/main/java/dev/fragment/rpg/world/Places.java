package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Where everything of the interface lies ({@code rpg/hud.json}, written by tools/hud_ui.py together with the markup), in units
 * of ours ({@link Zoom}), so that no place is typed twice: the code moves a piece from where the markup put it, and reads
 * a click against the same place. And how wide the game's letters are, so that a line is broken, and a slab cut to its
 * words, before the client draws them (it says nothing back of a line that did not fit).
 */
final class Places {
    /** An element's place in its parent (parent: "" for the screen). */
    record At(String parent, int left, int top, int w, int h) { }

    /** Which edge of the screen a root keeps to: in a window of another shape than 16 to 9 what hangs on the middle or on the right lies elsewhere. */
    enum Side { LEFT, MIDDLE, RIGHT }

    private final Map<String, At> at = new HashMap<>();
    /** Each root's own zoom, and the edge it keeps to. */
    private final Map<String, Double> zooms = new HashMap<>();
    private final Map<String, Side> sides = new HashMap<>();
    private final double zoom;
    private final int least;
    private final List<String> pieces = new ArrayList<>();
    private final Map<Character, Integer> letters = new HashMap<>();

    private Places(JsonObject o) {
        zoom = o.get("zoom").getAsDouble();
        least = o.get("least").getAsInt();
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("roots").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            zooms.put(e.getKey(), a.get(0).getAsDouble());
            sides.put(e.getKey(), Side.valueOf(a.get(1).getAsString().toUpperCase(java.util.Locale.ROOT)));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("places").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            at.put(e.getKey(), new At(a.get(0).getAsString(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt(), a.get(4).getAsInt()));
        }
        for (JsonElement e : o.getAsJsonArray("pieces")) pieces.add(e.getAsString());
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("letters").entrySet()) letters.put(e.getKey().charAt(0), e.getValue().getAsInt());
    }

    private static final class One {
        static final Places PLACES = read();
    }

    static Places load() {
        return One.PLACES;
    }

    private static Places read() {
        try (InputStream in = Places.class.getClassLoader().getResourceAsStream("rpg/hud.json")) {
            if (in == null) throw new IllegalStateException("rpg/hud.json is not in the jar");
            return new Places(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read rpg/hud.json", e);
        }
    }

    boolean has(String id) {
        return at.containsKey(id);
    }

    /** An element's place in its parent. A name the markup does not have is a fault in the code that asks. */
    At at(String id) {
        At a = at.get(id);
        if (a == null) throw new IllegalArgumentException("the markup has no #" + id);
        return a;
    }

    /** The zoom of everything, and the smallest letter there is (Zoom). */
    double zoom() {
        return zoom;
    }

    int least() {
        return least;
    }

    /** The root an element stands in; itself, if it is one or if no file of the fight's has it. */
    String root(String id) {
        String r = id;
        for (At a = at.get(id); a != null && !a.parent.isEmpty(); a = at.get(r)) r = a.parent;
        return r;
    }

    /** An element's zoom: its root's; that of everything where it is in no file of the fight's. */
    double zoom(String id) {
        return zooms.getOrDefault(root(id), zoom);
    }

    /** Which edge of the screen it keeps to with its root. */
    Side side(String id) {
        return sides.getOrDefault(root(id), Side.MIDDLE);
    }

    /** Where an element lies in the client's own units on a window of 16 to 9: {left, top, width, height}. */
    double[] real(String id) {
        int[] r = screen(id);
        double z = zoom(id);
        return new double[]{r[0] * z, r[1] * z, r[2] * z, r[3] * z};
    }

    /** An element's place on the screen as the markup laid it: {left, top, width, height}, in units of its root's zoom. */
    int[] screen(String id) {
        At a = at(id);
        int x = a.left, y = a.top;
        for (String p = a.parent; !p.isEmpty(); p = at(p).parent) {
            x += at(p).left;
            y += at(p).top;
        }
        return new int[]{x, y, a.w, a.h};
    }

    /** The things a screen is made of, none of which may lie over another. */
    List<String> pieces() {
        return java.util.Collections.unmodifiableList(pieces);
    }

    // ------------------------------------------------------------------------------------------------------- words

    /** How wide a line is at a size, in the interface's units: at the size the client sets it, which is never under the least (Zoom.type). */
    int width(String s, int px) {
        return (int) Math.ceil(drawn(s, Zoom.real(px)));
    }

    /** How wide these letters are at just this size. */
    double drawn(String s, double px) {
        double w = 0;
        for (int i = 0; i < s.length(); i++) w += letters.getOrDefault(s.charAt(i), 640);
        return w * px / 1000.0;
    }

    boolean fits(String s, int px, int w) {
        return width(s, px) <= w;
    }

    /** A text broken into lines that fit w, at its spaces. A single word wider than w stands on a line of its own. */
    List<String> wrap(String text, int px, int w) {
        List<String> out = new ArrayList<>();
        StringBuilder line = new StringBuilder();
        for (String word : text.trim().split("\\s+")) {
            if (word.isEmpty()) continue;
            if (line.isEmpty()) line.append(word);
            else if (fits(line + " " + word, px, w)) line.append(' ').append(word);
            else {
                out.add(line.toString());
                line.setLength(0);
                line.append(word);
            }
        }
        if (!line.isEmpty()) out.add(line.toString());
        return out;
    }

    /**
     * A text in as few lines as it takes, those lines as even as they can be ("Falls next turn on a / whole rank." reads
     * worse than two halves), or null if it takes more than max. For what stands centred.
     */
    List<String> even(String text, int px, int w, int max) {
        List<String> best = wrap(text, px, w);
        if (best.size() > max) return null;
        for (int narrower = w - 8; narrower > w / 3; narrower -= 8) {
            List<String> next = wrap(text, px, narrower);
            if (next.size() > best.size()) break;
            int widest = 0;
            for (String l : next) widest = Math.max(widest, width(l, px));
            if (widest > narrower) break;
            best = next;
        }
        return best;
    }
}
