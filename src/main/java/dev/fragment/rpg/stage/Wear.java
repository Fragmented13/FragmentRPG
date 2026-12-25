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
 *
 * <p>A shield (Dec 24; design/render/wards6.py) shows how much of it is left: whole, cracked from under two thirds, one plate from
 * under a third of what it held when it was laid. It answers a blow it holds against (Hit and its count, Fall when the blow took it
 * down to its last plate), bursts under the one it does not (Break) and folds up when its time is over (Off). What it is, and that a
 * blow did it, it is told by the fight's own cues: PLATE shield says from and to, and the EFFECT shield before it says that it was struck.
 */
public final class Wear {
    /**
     * One thing that can be worn. at: feet (round the body, on the floor), head, or body (its near side). steps: the counts it has a look
     * for (0: none). hit, fall, bursts: how long a shield answers a blow, comes down to its last plate, goes to pieces, ms (0: it is no shield).
     */
    public record Look(String word, String model, boolean beast, String at, int on, int loop, int off, int steps, int hit, int fall, int bursts) {
        /** A shield: how much of it is left is seen. */
        public boolean shields() {
            return hit > 0;
        }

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
        /** A shield: when it was struck last and until when it answers, whether that took it down to its last plate, whether a blow ended it. */
        long struck = -1, answers = -1;
        boolean fell, broken;
        /** How much longer its last clip takes: time stood still for the player while it played. */
        long late;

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
    /** What each body's shield holds now and what it held when it was laid. */
    private final Map<Object, double[]> holds = new IdentityHashMap<>();
    /** Whose shield a blow has just met: the cue that says what is left of it follows in the same instant. */
    private final Map<Object, Long> blows = new IdentityHashMap<>();
    /** Whose shield has just held less with no blow told: when, and how it looked before. */
    private final Map<Object, long[]> fell = new IdentityHashMap<>();
    /** What is told within so long is told in one instant, ms. */
    private static final int SAME = 60;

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
                        o.get("on").getAsInt(), o.get("loop").getAsInt(), o.get("off").getAsInt(), o.get("steps").getAsInt(),
                        o.has("hit") ? o.get("hit").getAsInt() : 0, o.has("fall") ? o.get("fall").getAsInt() : 0, o.has("bursts") ? o.get("bursts").getAsInt() : 0));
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

    private static Map<String, String> stuffs;

    /** The same for whoever has nobody dressed before him (the sounds): what the shield of a move is made of; null for a move that is not known: one of light. Read once. */
    public static synchronized String madeOf(String move) {
        if (stuffs == null) stuffs = load(true).shields;
        return stuffs.getOrDefault(move == null ? "" : move, "ward");
    }

    // ---- told by the fight's cues

    /** A plate's cue: a word that is worn (keyword-on, -again, -off), or a shield, which the move that laid it says the make of. */
    public void plate(Object who, Cue c, String move, long now) {
        if (c.what.equals("shield")) {
            shield(who, c.from, c.to, Cue.OWN.equals(c.asset), move, now);
            return;
        }
        if (Cue.OWN.equals(c.asset)) {                          // a form shows it itself (a WORN or a GROUND cue of its own)
            off(who, c.text, now);
            return;
        }
        switch (c.what) {
            case "keyword-on", "keyword-again" -> {
                String look = of(c.text);
                if (look != null) on(who, c.text, look, 1, now);
            }
            case "keyword-off" -> off(who, c.text, now);
            default -> { }
        }
    }

    /** A blow has met this body's shield (the EFFECT shield cue): what is left of it is told next, or was told just before (a form that makes a mend of what it took). */
    public void struck(Object who, long now) {
        blows.put(who, now);
        long[] f = fell.remove(who);
        if (f == null || now - f[0] > SAME || calm) return;
        for (Worn w : worn.getOrDefault(who, Map.of()).values()) {
            if (!w.look.shields()) continue;
            if (w.left < 0) answer(w, (int) f[1], now);
            else if (w.left >= f[0]) w.broken = true;
        }
    }

    /** It answers a blow it held against; had: how it looked before. */
    private static void answer(Worn w, int had, long now) {
        w.fell = w.count == 1 && had > 1;
        w.struck = now;
        w.answers = now + (w.fell ? w.look.fall : w.look.hit);
    }

    /** Time stands still for the player for so long from now (a hit's stop): a clip that is on its way has as much longer to play. */
    public void held(int ms, long now) {
        for (Worn w : all) {
            if (w.left >= 0) w.late += ms;
            else if (now < w.answers) w.answers += ms;
        }
    }

    /** A shield that is laid or grows comes; one that is struck answers; at nothing it bursts, or folds up if it was no blow. own: a form has put on one of its own, which does the same. */
    private void shield(Object who, double from, double to, boolean own, String move, long now) {
        Long at = blows.remove(who);
        boolean blow = at != null && now - at < 200 && to < from;
        double[] h = holds.computeIfAbsent(who, k -> new double[2]);
        h[0] = to;
        h[1] = to > from ? Math.max(to, h[1]) : Math.max(h[1], from);
        if (!(to > 0)) holds.remove(who);
        if (own) off(who, "shield", now);
        else if (to > 0 && (to > from || get(who, "shield") == null)) {
            on(who, "shield", shield(move == null ? "" : move), left(to, h[1]), now);
            return;
        }
        for (Worn w : List.copyOf(worn.getOrDefault(who, Map.of()).values())) {
            if (w.left >= 0 || !w.look.shields()) continue;
            int had = w.count;
            if (!blow && to < from) fell.put(who, new long[]{now, had});
            if (!(to > 0)) {
                w.broken = blow && !calm;
                off(who, w.key, now);
                continue;
            }
            w.count = count(w.look, left(to, h[1]));
            if (blow && !calm) answer(w, had, now);
        }
    }

    /** How a shield that holds so much of what it held looks: 3 whole, 2 cracked, 1 its last plate. */
    public static int left(double now, double most) {
        double share = most > 0 ? now / most : 1;
        return share > 0.66 ? 3 : share > 0.33 ? 2 : 1;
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
        if (look.shields()) {                                  // as much of it as there is, whoever puts it on
            double[] h = holds.get(who);
            count = h == null ? look.steps : left(h[0], h[1]);
        }
        Map<String, Worn> mine = worn.computeIfAbsent(who, k -> new LinkedHashMap<>());
        Worn w = mine.get(key);
        if (w != null && w.left < 0 && w.look == look) {
            w.count = count(look, count);
            w.came = now;
            w.until = 0;
            w.struck = w.answers = -1;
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
        if (w == null || w.look.steps == 0 && count > 0) return;
        if (count <= 0) off(who, key, now);
        else if (!w.look.shields()) w.count = count(w.look, count);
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
        holds.clear();
        blows.clear();
        fell.clear();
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
            if (w.left < 0 || now < w.left + w.late + (w.broken ? w.look.bursts : w.look.off)) return false;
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

    /** Whether a die lies open over a body's head: what else hangs there makes room for it. */
    public boolean die(Object who) {
        for (Worn w : worn.getOrDefault(who, Map.of()).values()) if (w.left < 0 && w.look.word().endsWith("die")) return true;
        return false;
    }

    /** The clip that plays on it at a moment. */
    public String clip(Worn w, long now) {
        boolean last = w.look.shields() && w.count == 1;       // of three plates one is there
        if (w.left >= 0) return (w.broken ? "Break" : "Off") + (last ? "1" : "");
        if (now < w.answers) return w.fell ? "Fall1" : "Hit" + w.count;
        if (!calm && now < w.came + w.look.on) return "On";
        return w.look.steps > 0 ? "Loop" + w.count : "Loop";
    }

    /** When that clip began: a thing that comes again plays its coming from the start. */
    public long began(Worn w, long now) {
        if (w.left >= 0) return w.left;
        if (now < w.answers) return w.struck;
        if (!calm && now < w.came + w.look.on) return w.came;
        return Math.max(w.answers, w.came + (calm ? 0 : w.look.on));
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
