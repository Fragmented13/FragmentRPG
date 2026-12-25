package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * The interface kit's manifest ({@code rpg/kit.json}, written by design/render/kit3.py with the textures themselves):
 * every piece's size in units of ours ({@link Zoom}), and for some its 9-slice border (in its picture's own px), the room it keeps
 * round itself for its shadows (pad: no whole number where a frame is painted in the client's units) and the square a face fills in it. The textures lie in the pack under Hud/FragmentRPG/Kit; the Java names one from
 * Common/UI/Custom, as the fishing plugin found a texture set from Java must be.
 */
final class Kit {
    static final String DIR = "Hud/FragmentRPG/Kit/";

    /** One piece: w by h as drawn (pad included), its border if it is a 9-slice source, its pad, its face square (x, y, side). */
    record Piece(int w, int h, int border, double pad, int[] face) { }

    private final Map<String, Piece> pieces = new HashMap<>();
    /** A large picture and what lies over it so that it fills a wide place (Art_Meteor under Mat_Fire). */
    private final Map<String, String> mats = new HashMap<>();
    /** The pieces that have one file alone, and how large it is, px (tools/atlas.py); and how large the smaller file of the others is. */
    private final Map<String, int[]> once = new HashMap<>(), file = new HashMap<>();
    /** The strips a Sprite plays: one file, its frames no larger than they are drawn. */
    private final java.util.Set<String> sheets = new java.util.HashSet<>();
    /** A status' icon by the word the stage writes on a plate ("winds up" is St_Omen). */
    private final Map<String, String> statuses = new HashMap<>();
    /** Where the markup lays everything, and how wide the game's letters are. */
    final Places places = Places.load();

    private Kit(JsonObject o) {
        for (Map.Entry<String, JsonElement> e : o.entrySet()) {
            JsonObject p = e.getValue().getAsJsonObject();
            int[] face = null;
            if (p.has("face")) {
                JsonArray a = p.getAsJsonArray("face");
                face = new int[]{a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()};
            }
            pieces.put(e.getKey(), new Piece(p.get("w").getAsInt(), p.get("h").getAsInt(), p.has("border") ? p.get("border").getAsInt() : 0,
                    p.has("pad") ? p.get("pad").getAsDouble() : 0, face));
            if (p.has("file")) (p.has("once") ? once : file).put(e.getKey(), new int[]{p.getAsJsonArray("file").get(0).getAsInt(), p.getAsJsonArray("file").get(1).getAsInt()});
            if (p.has("sheet")) sheets.add(e.getKey());
            if (p.has("mat")) mats.put(e.getKey(), p.get("mat").getAsString());
            if (p.has("word")) statuses.put(p.get("word").getAsString(), e.getKey());
        }
    }

    static Kit load() {
        try (InputStream in = Kit.class.getClassLoader().getResourceAsStream("rpg/kit.json")) {
            if (in == null) throw new IllegalStateException("rpg/kit.json is not in the jar");
            return new Kit(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read rpg/kit.json", e);
        }
    }

    int size() {
        return pieces.size();
    }

    java.util.Set<String> names() {
        return java.util.Collections.unmodifiableSet(pieces.keySet());
    }

    boolean has(String name) {
        return name != null && pieces.containsKey(name);
    }

    /** A piece by name. A name the kit does not have is a fault in the code that asks, so it fails loudly. */
    Piece get(String name) {
        Piece p = pieces.get(name);
        if (p == null) throw new IllegalArgumentException("the kit has no piece " + name);
        return p;
    }

    /** How large the picture of a piece is that has one file alone (its place says how large it is shown); null for one that has an @2x beside it (tools/atlas.py says which). */
    int[] once(String name) {
        return once.get(name);
    }

    /** How large the smaller of a piece's two files is, px: as large as it is drawn, in the client's units. */
    int[] file(String name) {
        return file.get(name);
    }

    /** Whether a piece is a strip of frames, for a Sprite and never for a Background. */
    boolean sheet(String name) {
        return sheets.contains(name);
    }

    /** What a large picture lies under in a card's head; null for a piece that has none. */
    String mat(String name) {
        return mats.get(name);
    }

    /** The icon of a status by the stage's word for it; null for a word with no icon. */
    String status(String word) {
        return statuses.get(word);
    }

    /** The words that have an icon. */
    java.util.Set<String> statusWords() {
        return java.util.Collections.unmodifiableSet(statuses.keySet());
    }

    /** A piece's texture, as the Java names it. */
    static String path(String name) {
        return DIR + name + ".png";
    }

    /** A move's or a unit's name as the kit spells it in a file name: "Frost Bolt" is FrostBolt. */
    static String key(String name) {
        return name == null ? "" : name.replaceAll("[^A-Za-z0-9]", "");
    }
}
