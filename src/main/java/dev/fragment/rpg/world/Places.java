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
 * Where everything of the interface lies ({@code rpg/hud.json}, written by tools/hud_ui.py together with the markup), on a
 * screen of 1920 by 1080, so that no place is typed twice: the code moves a piece from where the markup put it, and reads
 * a click against the same place. And how wide the game's letters are, so that a line is broken, and a slab cut to its
 * words, before the client draws them (it says nothing back of a line that did not fit).
 */
final class Places {
    /** An element's place in its parent (parent: "" for the screen). */
    record At(String parent, int left, int top, int w, int h) { }

    private final Map<String, At> at = new HashMap<>();
    private final List<String> pieces = new ArrayList<>();
    private final Map<Character, Integer> letters = new HashMap<>();

    private Places(JsonObject o) {
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("places").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            at.put(e.getKey(), new At(a.get(0).getAsString(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt(), a.get(4).getAsInt()));
        }
        for (JsonElement e : o.getAsJsonArray("pieces")) pieces.add(e.getAsString());
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("letters").entrySet()) letters.put(e.getKey().charAt(0), e.getValue().getAsInt());
    }

    static Places load() {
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

    /** An element's place on the screen as the markup laid it: {left, top, width, height}. */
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

    /** How wide a line is at a size, in the interface's units. */
    int width(String s, int px) {
        double w = 0;
        for (int i = 0; i < s.length(); i++) w += letters.getOrDefault(s.charAt(i), 640);
        return (int) Math.ceil(w * px / 1000.0);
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
