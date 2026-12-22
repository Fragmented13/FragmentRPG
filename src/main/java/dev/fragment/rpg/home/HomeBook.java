package dev.fragment.rpg.home;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.List;

/**
 * What a player's home is built from: every run that came home, won or lost, in order. The place itself is never saved; it
 * is put up again from this. A lost run brings the next stage one step nearer, a won one two.
 */
public final class HomeBook {
    public static final int LOST = 1, WON = 2;

    /** One run as the path remembers it: won or not, walked with a burden or not, and what was brought home ("" for nothing). */
    public record Walked(boolean won, boolean burden, String brought) {
        public int steps() {
            return won ? WON : LOST;
        }
    }

    private final List<Walked> runs = new ArrayList<>();
    /** The runs whose homecoming was shown already: what came after is put up in front of the player. */
    private int seen;

    public List<Walked> runs() {
        return List.copyOf(runs);
    }

    public void add(Walked w) {
        runs.add(w);
    }

    public int steps() {
        return steps(runs.size());
    }

    /** The steps after the first so many runs. */
    public int steps(int first) {
        int n = 0;
        for (int i = 0; i < Math.min(first, runs.size()); i++) n += runs.get(i).steps();
        return n;
    }

    public int seen() {
        return Math.min(seen, runs.size());
    }

    public void seeAll() {
        seen = runs.size();
    }

    /** What stands on the shelf, in the order it came. */
    public List<String> brought() {
        List<String> out = new ArrayList<>();
        for (Walked w : runs) if (!w.brought.isEmpty() && !out.contains(w.brought)) out.add(w.brought);
        return out;
    }

    public JsonObject write() {
        JsonObject o = new JsonObject();
        o.addProperty("version", 1);
        o.addProperty("seen", seen());
        JsonArray a = new JsonArray();
        for (Walked w : runs) {
            JsonObject r = new JsonObject();
            r.addProperty("won", w.won);
            if (w.burden) r.addProperty("burden", true);
            if (!w.brought.isEmpty()) r.addProperty("brought", w.brought);
            a.add(r);
        }
        o.add("runs", a);
        return o;
    }

    public static HomeBook read(JsonObject o) {
        HomeBook b = new HomeBook();
        if (o.has("runs")) for (JsonElement e : o.getAsJsonArray("runs")) {
            JsonObject r = e.getAsJsonObject();
            b.runs.add(new Walked(r.has("won") && r.get("won").getAsBoolean(), r.has("burden") && r.get("burden").getAsBoolean(), r.has("brought") ? r.get("brought").getAsString() : ""));
        }
        b.seen = o.has("seen") ? o.get("seen").getAsInt() : 0;
        return b;
    }
}
