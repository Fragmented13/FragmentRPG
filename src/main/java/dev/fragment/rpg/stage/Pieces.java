package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What stands in the world in the moments between the blows (Dec 24, 2026): the band's standard, a trophy, a ring of light that runs up a hero,
 * what a spell gathers into before it is another. Models of ours, each named in {@code rpg/pieces.json} (written by design/render/moments6.py) with the
 * length of its clips. One kind stays for as long as it is wanted (clips On, Loop, Off), the other happens once (Play).
 *
 * <p>A scene of a fight stands them by its verb "piece" ({@link Moments}); what a hero shows when a level is gained or a spell evolves is a list of them
 * ({@link #grows}). Plain: which clip shows at a moment and where a thing stands are worked out here, the world side only stands it (world/PieceCue).
 */
public final class Pieces {
    public static final String FILE = "rpg/pieces.json";

    /** One of them: its model asset; for what stays the lengths of On, Loop and Off, ms; for what happens once the length of Play (ms > 0); how tall and wide it is, blocks. */
    public record Look(String word, String model, int on, int loop, int off, int ms, double tall, double wide, String idle, String goes) {
        public boolean stays() {
            return ms == 0;
        }

        /** How long it is there in all, if it is to stay for so long. */
        public int lasts(int stays) {
            return ms > 0 ? ms : Math.max(on, stays) + off;
        }

        /** The clip it plays so long after it was stood; null: it is gone. */
        public String clip(long age, int stays) {
            if (ms > 0) return age < ms ? "Play" : null;
            int until = Math.max(on, stays);
            return age < on ? "On" : age < until ? idle : age < until + off ? goes : null;
        }

        /** How long that clip has played by then, ms. */
        public long since(long age, int stays) {
            if (ms > 0 || age < on) return age;
            int until = Math.max(on, stays);
            return age < until ? age - on : age - until;
        }
    }

    /** How it is stood: its size, how high over the floor, whether it outlives the scene that stood it. Written into a cue's word and read from it. */
    public record How(double size, double up, boolean keep, double fits) {
        public How(double size, double up, boolean keep) {
            this(size, up, keep, 0);
        }

        public String write() {
            return size + " " + up + (keep ? " keep" : "") + (fits > 0 ? " fits:" + fits : "");
        }

        public static How read(String s) {
            if (s == null || s.isBlank()) return new How(1, 0, false);
            String[] w = s.trim().split(" ");
            boolean keep = false;
            double fits = 0;
            for (int i = 2; i < w.length; i++) {
                keep |= w[i].equals("keep");
                if (w[i].startsWith("fits:")) fits = Double.parseDouble(w[i].substring(5));
            }
            return new How(Double.parseDouble(w[0]), w.length > 1 ? Double.parseDouble(w[1]) : 0, keep, fits);
        }

        /** What was made for a body so tall (fits) grows and shrinks with the body it stands on, and so do the ways it stands off from it: by so much. 1: it is made for nobody. */
        public double by(double tall) {
            return fits > 0 ? tall / fits : 1;
        }
    }

    /**
     * One thing a hero shows when they grow: when, which piece, or a model of the pack by its asset's name and the clips it has; where on them (hand, arm, over,
     * chest, before, side, feet), its size, how long it stays; off: so far from there; turn: how far its painted side is turned away from the eye, degrees (what
     * was made to be seen from its side, a harpoon, a row of stones).
     */
    public record Show(int at, String piece, String where, double size, int stays, double[] off, double turn) { }

    /** Where a thing is on a body, in shares of its height: ahead, to its left, up. */
    private static final Map<String, double[]> ON = Map.of("feet", new double[]{0, 0, 0}, "hand", new double[]{0.10, -0.24, 0.98}, "arm", new double[]{0.16, 0.36, 0.62}, "over", new double[]{0, 0, 1.42},
            "chest", new double[]{0.22, 0, 0.55}, "before", new double[]{0.62, 0, 0}, "side", new double[]{0.05, -0.62, 0}, "other side", new double[]{0.05, 0.62, 0}, "head", new double[]{0, 0, 1.0});

    private final Map<String, Look> looks = new LinkedHashMap<>();
    private final Map<String, List<Show>> grows = new LinkedHashMap<>();

    private Pieces(JsonObject o) {
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("pieces").entrySet()) {
            JsonObject p = e.getValue().getAsJsonObject();
            looks.put(e.getKey(), new Look(e.getKey(), Json.str(p, "model", null), Json.whole(p, "on", 0), Json.whole(p, "loop", 0), Json.whole(p, "off", 0), Json.whole(p, "ms", 0), Json.num(p, "tall", 1), Json.num(p, "wide", 1), Json.str(p, "idle", "Loop"), Json.str(p, "goes", "Off")));
        }
        if (o.has("grows")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("grows").entrySet()) {
            List<Show> all = new ArrayList<>();
            for (JsonElement x : e.getValue().getAsJsonArray()) {
                JsonObject s = x.getAsJsonObject();
                double[] off = {0, 0, 0};
                if (s.has("off")) for (int i = 0; i < 3; i++) off[i] = s.getAsJsonArray("off").get(i).getAsDouble();
                all.add(new Show(Json.whole(s, "at", 0), Json.str(s, "piece", null), Json.str(s, "where", "feet"), Json.num(s, "size", 1), Json.whole(s, "ms", 0), off, Json.num(s, "turn", 0)));
            }
            grows.put(e.getKey(), List.copyOf(all));
        }
    }

    private static Pieces shipped;

    /** The pieces in the jar, read once. */
    public static synchronized Pieces defaults() {
        if (shipped != null) return shipped;
        try (InputStream in = Pieces.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            return shipped = new Pieces(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
    }

    /** One of them by its word; null for none. */
    public Look look(String word) {
        return looks.get(word);
    }

    public Map<String, Look> looks() {
        return Collections.unmodifiableMap(looks);
    }

    /** What a hero shows: "level Mage" when the Mage gains a level, else an evolution by its name; empty for none. */
    public List<Show> grows(String what) {
        return grows.getOrDefault(what, List.of());
    }

    public Map<String, List<Show>> grows() {
        return Collections.unmodifiableMap(grows);
    }

    /** How long what a hero shows takes, from its first piece to the going of its last, ms. */
    public int length(String what) {
        int end = 0;
        for (Show s : grows(what)) end = Math.max(end, s.at + look(s.piece).lasts(s.stays));
        return end;
    }

    /** When the last thing of what a hero shows has closed, ms: what gathers for it (Gather_...) turns on for a while after some of them, and there is nothing in it to look at. */
    public int closes(String what) {
        int end = 0;
        for (Show s : grows(what)) if (!s.piece.startsWith("Gather_")) end = Math.max(end, s.at + look(s.piece).lasts(s.stays));
        return end > 0 ? end : length(what);
    }

    /** Where a piece is on a body so tall: ahead of its middle, to its left, over its feet, blocks. */
    public static double[] on(Show s, double tall) {
        double[] p = ON.getOrDefault(s.where, ON.get("feet"));
        return new double[]{p[0] * tall + s.off[0], p[1] * tall + s.off[1], p[2] * tall + s.off[2]};
    }

    /** Whether a word is a place on a body. */
    public static boolean on(String where) {
        return ON.containsKey(where);
    }

    /**
     * Where a piece of a scene stands in the lane: band, the middle of those of the band who stand; before, on the line their front row stands on; it, where the one it is
     * about stands; ahead: so far toward the other side from there, side: so far to the side the lane is watched from. picture: from the band's middle too, but as the
     * scene's eye sees it: ahead is toward that eye, side to the right of the picture; so what is to stand beside them, or before their feet, does whatever the shot.
     * end, other end: beyond the last of them on the picture's right, or its left, by side: before nobody's face, however many they are.
     */
    public static double[] place(String where, double[] it, boolean enemy, List<Stage.Seat> band, double ahead, double side, double[] eye) {
        double way = enemy ? -1 : 1;
        if (("end".equals(where) || "other end".equals(where)) && !band.isEmpty()) {
            double f = 0, r = 0, far = 0, on = "end".equals(where) ? 1 : -1;
            for (Stage.Seat s : band) {
                f += s.f() / band.size();
                r += s.r() / band.size();
            }
            double df = eye[0] - f, dr = eye[1] - r, d = Math.max(1e-6, Math.hypot(df, dr));
            df /= d;
            dr /= d;
            for (Stage.Seat s : band) far = Math.max(far, on * ((s.f() - f) * dr - (s.r() - r) * df) + Math.max(0.39, s.size().halfWide()));
            double x = on * (far + side);
            return new double[]{f + df * ahead + dr * x, r + dr * ahead - df * x};
        }
        if (("band".equals(where) || "before".equals(where) || "picture".equals(where)) && !band.isEmpty()) {
            double f0 = 1e9, f1 = -1e9, r0 = 1e9, r1 = -1e9, front = -1e9;
            for (Stage.Seat s : band) {
                f0 = Math.min(f0, s.f());
                f1 = Math.max(f1, s.f());
                r0 = Math.min(r0, s.r());
                r1 = Math.max(r1, s.r());
                front = Math.max(front, s.f1());
            }
            double f = (f0 + f1) / 2, r = (r0 + r1) / 2;
            if ("picture".equals(where)) {
                double df = eye[0] - f, dr = eye[1] - r, d = Math.max(1e-6, Math.hypot(df, dr));
                df /= d;
                dr /= d;
                return new double[]{f + df * ahead + dr * side, r + dr * ahead - df * side};
            }
            return new double[]{("before".equals(where) ? front : f) + ahead, r + side};
        }
        return new double[]{it[0] + way * ahead, it[1] + side};
    }
}
