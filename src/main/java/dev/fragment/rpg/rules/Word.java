package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * One word of what a find, a chest or an event's answer does ("gold 30", "hurt 10% roller"): the journey's small language, the
 * model's WORDS (road_d20.py). {@link Journey} does each; this reads and checks them.
 *
 * @param n how many, else 0
 * @param share a share of health, mana or a price, else 0
 * @param who each or roller, for a word on members; else null
 * @param name a creature that joins, a status, or a find already drawn; else null
 * @param orElse pay_or's other words, else none
 */
public record Word(String d, int n, double share, String who, String name, List<Word> orElse) {
    /** Each word's fields, as the data writes them. */
    static final Map<String, Set<String>> FIELDS = Map.ofEntries(Map.entry("gold", Set.of("n")), Map.entry("food", Set.of("n")),
            Map.entry("potion", Set.of("n")), Map.entry("find", Set.of("n")), Map.entry("view", Set.of()), Map.entry("heal", Set.of("share", "who")),
            Map.entry("hurt", Set.of("share", "who")), Map.entry("mana", Set.of("share", "who")), Map.entry("flip", Set.of("n", "who")),
            Map.entry("dice", Set.of("n")), Map.entry("ways", Set.of("n")), Map.entry("caught", Set.of()), Map.entry("unseen", Set.of()),
            Map.entry("elite", Set.of()), Map.entry("join", Set.of("name")), Map.entry("edge", Set.of("who")), Map.entry("status", Set.of("s", "who")),
            Map.entry("redraw", Set.of("n")), Map.entry("lesson", Set.of("n")), Map.entry("price", Set.of("share")), Map.entry("late", Set.of()),
            Map.entry("pay_or", Set.of("n", "else")));
    private static final Set<String> NOT_BELOW = Set.of("find", "potion", "flip", "ways", "redraw", "lesson", "pay_or");

    static Word of(String d, int n) {
        return new Word(d, n, 0.0, null, null, List.of());
    }

    /** A cost a helper shares with the roller on a graze or a miss. */
    boolean cost() {
        return d.equals("hurt") || d.equals("status") || d.equals("mana") && share < 0;
    }

    /** This find, drawn. */
    Word drawn(String find) {
        return new Word(d, n, share, who, find, orElse);
    }

    static Word read(JsonObject o) {
        return new Word(Json.str(o, "do", null), Json.whole(o, "n", 0), Json.num(o, "share", 0.0), Json.str(o, "who", null),
                Json.str(o, "name", Json.str(o, "s", Json.str(o, "id", null))), Json.has(o, "else") ? list(o.getAsJsonArray("else")) : List.of());
    }

    static List<Word> list(JsonArray a) {
        List<Word> out = new ArrayList<>();
        for (JsonElement e : a) out.add(read(e.getAsJsonObject()));
        return List.copyOf(out);
    }

    /** Words as a save holds them: a chest's, its find drawn. */
    static JsonArray json(List<Word> words) {
        JsonArray a = new JsonArray();
        for (Word w : words) {
            JsonObject o = new JsonObject();
            o.addProperty("do", w.d);
            if (w.n != 0) o.addProperty("n", w.n);
            if (w.share != 0) o.addProperty("share", w.share);
            if (w.who != null) o.addProperty("who", w.who);
            if (w.name != null) o.addProperty("name", w.name);
            if (!w.orElse.isEmpty()) o.add("else", json(w.orElse));
            a.add(o);
        }
        return a;
    }

    /** What is wrong with a list of words (the model's word_errors): each a known word with exactly its fields, each of its kind. */
    static List<String> errors(String at, JsonElement e, Set<String> creatures) {
        List<String> err = new ArrayList<>();
        if (e == null || !e.isJsonArray()) {
            err.add(at + ": not a list");
            return err;
        }
        for (JsonElement x : e.getAsJsonArray()) {
            JsonObject w = x.getAsJsonObject();
            String d = Json.str(w, "do", null);
            if (d == null || !FIELDS.containsKey(d)) {
                err.add(at + ": word '" + d + "'");
                continue;
            }
            Set<String> has = new TreeSet<>(w.keySet());
            has.remove("do");
            if (!has.equals(FIELDS.get(d))) {
                err.add(at + ": " + d + " takes " + (FIELDS.get(d).isEmpty() ? "nothing" : String.join(", ", new TreeSet<>(FIELDS.get(d)))));
                continue;
            }
            if (has.contains("who") && !Set.of("each", "roller").contains(Json.str(w, "who", ""))) err.add(at + ": who '" + Json.str(w, "who", "") + "'");
            if (has.contains("n")) {
                double v = Json.num(w, "n", 0);
                if (v != Math.rint(v) || v == 0) err.add(at + ": " + d + " n " + w.get("n"));
                else if (NOT_BELOW.contains(d) && v < 0) err.add(at + ": " + d + " n below 0");
            }
            if (has.contains("share")) {
                double v = Json.num(w, "share", 0);
                if (v == 0 || Math.abs(v) > 1) err.add(at + ": " + d + " share " + v);
                else if (Set.of("heal", "hurt", "price").contains(d) && v < 0) err.add(at + ": " + d + " share below 0");
            }
            if (d.equals("status") && !Set.of("chill", "stagger").contains(Json.str(w, "s", ""))) err.add(at + ": status '" + Json.str(w, "s", "") + "'");
            if (d.equals("join") && !creatures.contains(Json.str(w, "name", ""))) err.add(at + ": creature '" + Json.str(w, "name", "") + "'");
            if (d.equals("pay_or")) err.addAll(errors(at + " else", w.get("else"), creatures));
        }
        return err;
    }

    /** Words as the run's log writes them (the model's words_told): "gold 30+hurt 10% roller". */
    static String told(List<Word> words) {
        StringBuilder b = new StringBuilder();
        for (Word w : words) {
            if (b.length() > 0) b.append('+');
            b.append(w.d);
            boolean find = w.d.equals("find");
            if (find && w.name != null) b.append(' ').append(w.name);
            if (w.n != 0) b.append(' ').append(w.n);
            if (!find && w.name != null) b.append(' ').append(w.name);
            if (w.share != 0) b.append(' ').append((int) (100 * w.share + (w.share > 0 ? 0.5 : -0.5))).append('%');
            if (w.who != null) b.append(' ').append(w.who);
        }
        return b.length() == 0 ? "nothing" : b.toString();
    }
}
