package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Who wears what, and since when (Dec 21): a status, a shield, a mark, a charge that swells, arrows that stay. Plain rules and a
 * state, no game code. What can be worn is data ({@code rpg/worn.json}, written by design/render/worn3.py): a model with a clip
 * for its coming, one for each count of it that goes round and round, and one for its going. {@link #clip} says which of them
 * plays at a moment, so whoever comes late is shown what everybody sees; {@link #anchor} says where on a body it sits.
 *
 * <p>A body wears one thing under a key: put on again under the same key it comes again (its large moment), and keeps its place.
 */
public final class Wear {
    /** One thing that can be worn. at: feet (round the body, on the floor), head, or body (its near side). steps: the counts it has a look for (0: none). */
    public record Look(String word, String model, boolean beast, String at, int on, int loop, int off, int steps) {
        /** The model for a body: a long one has its own where there is one. */
        public String model(Stage.Size box) {
            return beast && !Stage.upright(box) ? model + "_Beast" : model;
        }
    }

    /** Where a worn thing's own floor is, in blocks from a body's feet: ahead along the way it faces, and up; and its size. */
    public record Anchor(double ahead, double up, double scale) { }

    /** One thing worn now. */
    public static final class Worn {
        public final Object who;
        public final String key;
        public final Look look;
        public final long since;
        int count;
        long came;
        long left = -1;
        /** When it goes by itself; 0: it stays until it is taken off. */
        long until;

        Worn(Object who, String key, Look look, int count, long now) {
            this.who = who;
            this.key = key;
            this.look = look;
            this.count = count;
            this.since = now;
            this.came = now;
        }

        public int count() {
            return count;
        }

        public boolean leaving() {
            return left >= 0;
        }
    }

    private final Map<String, Look> looks;
    private final Map<String, String> same, shields;
    private final Map<String, double[]> heads;
    private final boolean calm;
    private final Map<Object, Map<String, Worn>> worn = new IdentityHashMap<>();
    private final List<Worn> all = new ArrayList<>();

    private Wear(Map<String, Look> looks, Map<String, String> same, Map<String, String> shields, Map<String, double[]> heads, boolean calm) {
        this.looks = looks;
        this.same = same;
        this.shields = shields;
        this.heads = heads;
        this.calm = calm;
    }

    // ---- the data

    /** What rpg/worn.json has, with nobody wearing anything. calm: for a player with motion reduced: nothing bursts on, it is there. */
    public static Wear load(boolean calm) {
        try (InputStream in = Wear.class.getClassLoader().getResourceAsStream("rpg/worn.json")) {
            if (in == null) throw new IllegalStateException("rpg/worn.json is not in the jar");
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            Map<String, Look> looks = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("worn").entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                looks.put(e.getKey(), new Look(e.getKey(), o.get("model").getAsString(), o.get("beast").getAsBoolean(), o.get("at").getAsString(),
                        o.get("on").getAsInt(), o.get("loop").getAsInt(), o.get("off").getAsInt(), o.get("steps").getAsInt()));
            }
            Map<String, double[]> heads = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("heads").entrySet()) {
                JsonArray a = e.getValue().getAsJsonArray();
                heads.put(e.getKey(), new double[]{a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble()});
            }
            return new Wear(Collections.unmodifiableMap(looks), words(root, "same"), words(root, "shields"), heads, calm);
        } catch (IOException e) {
            throw new IllegalStateException("cannot read rpg/worn.json", e);
        }
    }

    private static Map<String, String> words(JsonObject root, String key) {
        Map<String, String> out = new LinkedHashMap<>();
        for (Map.Entry<String, JsonElement> e : root.getAsJsonObject(key).entrySet()) out.put(e.getKey(), e.getValue().getAsString());
        return Collections.unmodifiableMap(out);
    }

    public Map<String, Look> looks() {
        return looks;
    }

    /** The look a plate's word wears, or null: most words are words only. */
    public String of(String plateWord) {
        String own = same.getOrDefault(plateWord, plateWord);
        return looks.containsKey(own) ? own : null;
    }

    /** What a shield is made of, by the move that laid it. */
    public String shield(String move) {
        return shields.getOrDefault(move, "ward");
    }

    // ---- told by the fight's cues

    /** A plate's cue: a word that is worn (keyword-on, -again, -off), or a shield, which the move that laid it says the make of. */
    public void plate(Object who, Cue c, String move, long now) {
        if (Cue.OWN.equals(c.asset)) {                          // a form shows it itself (a WORN or a GROUND cue of its own)
            off(who, c.what.equals("shield") ? "shield" : c.text, now);
            return;
        }
        switch (c.what) {
            case "keyword-on", "keyword-again" -> {
                String look = of(c.text);
                if (look != null) on(who, c.text, look, 1, now);
            }
            case "keyword-off" -> off(who, c.text, now);
            case "shield" -> {
                if (!(c.to > 0)) off(who, "shield", now);
                else if (c.to > c.from || get(who, "shield") == null) on(who, "shield", shield(move == null ? "" : move), 1, now);
                else again(who, "shield", now);                     // it was struck, and holds
            }
            default -> { }
        }
    }

    /** A WORN cue: on (a look, so many of it, under a key), count, off. False if it says something else, or names no look there is. */
    public boolean cue(Object who, Cue c, long now) {
        String key = c.asset != null ? c.asset : c.text;
        int count = Double.isNaN(c.to) ? 1 : (int) c.to;
        switch (c.what) {
            case "on" -> {
                return on(who, key, c.text, count, now);
            }
            case "count" -> count(who, key, count, now);
            case "off" -> off(who, key, now);
            default -> {
                return false;
            }
        }
        return true;
    }

    // ---- put on, counted, taken off

    /** ... for so long, ms: it goes by itself (whom a move is aimed at). */
    public boolean on(Object who, String key, String word, int count, long now, int lasts) {
        if (!on(who, key, word, count, now)) return false;
        get(who, key).until = now + lasts;
        return true;
    }

    /** Puts a thing on a body under a key, or, if it wears that already, has it come again. False if there is no such thing. */
    public boolean on(Object who, String key, String word, int count, long now) {
        Look look = looks.get(word);
        if (look == null) return false;
        Map<String, Worn> mine = worn.computeIfAbsent(who, k -> new LinkedHashMap<>());
        Worn w = mine.get(key);
        if (w != null && w.left < 0 && w.look == look) {
            w.count = count(look, count);
            w.came = now;
            w.until = 0;
            return true;
        }
        if (w != null) all.remove(w);
        w = new Worn(who, key, look, count(look, count), now);
        mine.put(key, w);
        all.add(w);
        return true;
    }

    /** How many of it there are now; at 0 it goes. */
    public void count(Object who, String key, int count, long now) {
        Worn w = get(who, key);
        if (w == null || w.look.steps == 0) return;
        if (count <= 0) off(who, key, now);
        else w.count = count(w.look, count);
    }

    /** How many of it a body wears; 0 where it does not, or where its look has no counts. */
    public int count(Object who, String key) {
        Worn w = get(who, key);
        return w == null ? 0 : w.count;
    }

    /** Everybody who wears something. */
    public List<Object> wearers() {
        return List.copyOf(worn.keySet());
    }

    /** What is worn answers: it comes again for a moment, as it is (a shield that is struck and holds). */
    public void again(Object who, String key, long now) {
        Worn w = get(who, key);
        if (w != null) w.came = now;
    }

    public void off(Object who, String key, long now) {
        Worn w = get(who, key);
        if (w != null) w.left = now;
    }

    /** Whatever a body wears goes with it. */
    public void offAll(Object who, long now) {
        for (Worn w : worn.getOrDefault(who, Map.of()).values()) if (w.left < 0) w.left = now;
    }

    /** Nobody wears anything any more, at once. */
    public void clear() {
        worn.clear();
        all.clear();
    }

    private static int count(Look look, int count) {
        return look.steps == 0 ? 0 : Math.max(1, Math.min(look.steps, count));
    }

    private Worn get(Object who, String key) {
        Worn w = worn.getOrDefault(who, Map.of()).get(key);
        return w == null || w.left >= 0 ? null : w;
    }

    // ---- what is worn

    /** Everything worn, what is on its way off with it, in the order it was put on. What has gone by this moment is forgotten. */
    public List<Worn> worn(long now) {
        for (Worn w : all) if (w.until > 0 && w.left < 0 && now >= w.until) w.left = w.until;
        all.removeIf(w -> {
            if (w.left < 0 || now < w.left + w.look.off) return false;
            Map<String, Worn> mine = worn.get(w.who);
            if (mine != null && mine.get(w.key) == w) mine.remove(w.key);
            if (mine != null && mine.isEmpty()) worn.remove(w.who);
            return true;
        });
        return List.copyOf(all);
    }

    /** What a body wears and keeps, by key. */
    public List<String> keys(Object who) {
        List<String> out = new ArrayList<>();
        for (Worn w : worn.getOrDefault(who, Map.of()).values()) if (w.left < 0) out.add(w.key);
        return out;
    }

    /** The clip that plays on it at a moment. */
    public String clip(Worn w, long now) {
        if (w.left >= 0) return "Off";
        if (!calm && now < w.came + w.look.on) return "On";
        return w.look.steps > 0 ? "Loop" + w.count : "Loop";
    }

    /** When that clip began: a thing that comes again plays its coming from the start. */
    public long began(Worn w, long now) {
        return w.left >= 0 ? w.left : !calm && now < w.came + w.look.on ? w.came : w.came + (calm ? 0 : w.look.on);
    }

    // ---- where it sits

    /** Where a creature's head is: ahead and up from its feet, and how large beside a person's; worked out from its box where the data has none. */
    public double[] head(String name, Stage.Size box) {
        double[] own = heads.get(name);
        if (own != null) return own;
        boolean up = Stage.upright(box);
        return new double[]{box.nose() * (up ? 0.6 : 0.72), box.tall() * (up ? 0.86 : 0.6), Math.max(0.7, Math.min(1.5, box.tall() / 1.9))};
    }

    /** Where a thing worn at the feet or the head sits on a body, and its size; null for one on its near side (that is a hit's place: Stage.hit). */
    public Anchor anchor(Look look, String name, Stage.Size box) {
        return switch (look.at) {
            case "feet" -> new Anchor(Stage.middle(box), 0, Math.max(0.55, Math.min(1.45, box.tall() / (look.beast && !Stage.upright(box) ? 1.76 : 1.9))));
            case "head" -> {
                double[] h = head(name, box);
                yield new Anchor(h[0], h[1], h[2]);
            }
            default -> null;
        };
    }
}
