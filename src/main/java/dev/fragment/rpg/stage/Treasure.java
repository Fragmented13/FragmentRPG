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
 * What a won fight leaves, as it is seen (Dec 25, 2026): a chest that has stood behind the enemies from the first moment on, jolts once, bursts open, and three things that stand
 * over it, each in the light of its kind. Which things they are and what they do is the rules' (rpg/things.json, by the same names); how each looks is {@code rpg/treasure.json},
 * written by design/render/things6.py. Plain: the rhythm, where everything stands and flies, and which of the three he means are worked out here; world/Chest only stands it.
 */
public final class Treasure {
    public static final String FILE = "rpg/treasure.json";

    /** The kinds, the dearest last: what comes last, in the middle, and whose colour shines out of the shut chest. */
    public static final List<String> KINDS = List.of("bottle", "charm", "weapon", "relic");

    /**
     * How a thing looks: its word among the pieces (rpg/pieces.json), its model, its picture in the interface's kit, its kind, how tall and wide it is, blocks; for a weapon whose it is, its item for
     * a fight and for the road (null: his own stays in the hand there), and whether it goes in the off hand; great: found again it becomes its great version.
     */
    public record Thing(String name, String word, String model, String kit, String kind, double tall, double wide, String cls, String hand, String road, boolean off, boolean great) {
        private String of(String s, boolean richer) {
            return s == null || !richer || !great ? s : s + "_Great";
        }

        public String word(boolean richer) {
            return of(word, richer);
        }

        public String model(boolean richer) {
            return of(model, richer);
        }

        public String kit(boolean richer) {
            return of(kit, richer);
        }

        public String hand(boolean richer) {
            return of(hand, richer);
        }

        public String road(boolean richer) {
            return of(road, richer);
        }
    }

    /** A chest: its word among the pieces, how high its lid is where stars stand on it, how wide it is, blocks. */
    public record Box(String word, double lid, double wide) { }

    private final Map<String, Thing> things = new LinkedHashMap<>();
    private final Map<String, Box> boxes = new LinkedHashMap<>();
    private final Map<String, String> lights = new LinkedHashMap<>(), stuff = new LinkedHashMap<>();

    private Treasure(JsonObject o) {
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("things").entrySet()) {
            JsonObject t = e.getValue().getAsJsonObject();
            things.put(e.getKey(), new Thing(e.getKey(), Json.str(t, "word", null), Json.str(t, "model", null), Json.str(t, "kit", null), Json.str(t, "kind", null), Json.num(t, "tall", 1), Json.num(t, "wide", 1),
                    Json.str(t, "cls", null), Json.str(t, "hand", null), Json.str(t, "road", null), t.has("off") && t.get("off").getAsBoolean(), t.has("great") && t.get("great").getAsBoolean()));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("chests").entrySet()) {
            JsonObject c = e.getValue().getAsJsonObject();
            boxes.put(e.getKey(), new Box(Json.str(c, "word", null), Json.num(c, "lid", 1), Json.num(c, "wide", 1.4)));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("lights").entrySet()) lights.put(e.getKey(), e.getValue().getAsString());
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("stuff").entrySet()) stuff.put(e.getKey(), e.getValue().getAsString());
    }

    private static Treasure shipped;

    /** The looks in the jar, read once. */
    public static synchronized Treasure defaults() {
        if (shipped != null) return shipped;
        try (InputStream in = Treasure.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            return shipped = new Treasure(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("reading " + FILE, e);
        }
    }

    public Map<String, Thing> things() {
        return Collections.unmodifiableMap(things);
    }

    /** How a thing looks, by the rules' name for it; null: nobody has drawn it. */
    public Thing thing(String name) {
        return things.get(name);
    }

    public Map<String, Box> boxes() {
        return Collections.unmodifiableMap(boxes);
    }

    /** The chest of that name (wood, iron, gold); the wooden one for any other. */
    public Box box(String name) {
        return boxes.getOrDefault(name, boxes.get("wood"));
    }

    /** The word of a kind's light; by night a quieter one. */
    public String light(String kind, boolean night) {
        String s = lights.get(kind);
        return s == null || !night ? s : s + "_Night";
    }

    /** The word of a piece of a land's material (timber, stone, crystal); null for none. */
    public String stuff(String what) {
        return stuff.get(what);
    }

    // ---- the rhythm, in ticks of a thirtieth of a second, as three chests of other games have it (s7-refs, Dec 25)

    private static final int TICK = 1000 / 30;

    /** From the moment he has his own eyes back, ms: the chest jolts, its lid flies up, the two outer things come, the best one comes, he may take. */
    public record Rhythm(int jolts, int opens, int outer, int best, int may) { }

    /** The light and his eyes find it by 12 ticks; it stands still for 15, a golden one for 30: that second is the best one of a run; one jolt of 9; the outer things 6 after the lid, the best 12, and from 18 on he may take. */
    public static Rhythm rhythm(String box) {
        int jolts = 12 + ("gold".equals(box) ? 30 : 15), opens = jolts + 9;
        return new Rhythm(jolts * TICK, opens * TICK, (opens + 6) * TICK, (opens + 12) * TICK, (opens + 18) * TICK);
    }

    // ---- where the three stand

    /** So far from each other, so far before the chest toward him, and so high their middles are, blocks: at the height of his chest. */
    public static final double APART = 1.55, BEFORE = 1.35, HIGH = 1.28;
    /** ... and so much nearer to him and larger the one he means. */
    public static final double NEARER = 0.45, LARGER = 1.22;

    /** In which order they come out and stand, from his left to his right: the best of them (its kind, a great one before a plain one of its kind) in the middle. */
    public static List<Integer> order(List<String> kinds, List<Boolean> great) {
        int best = 0;
        for (int i = 1; i < kinds.size(); i++) if (worth(kinds.get(i), great.get(i)) > worth(kinds.get(best), great.get(best))) best = i;
        List<Integer> out = new ArrayList<>();
        for (int i = 0; i < kinds.size(); i++) if (i != best) out.add(i);
        if (!kinds.isEmpty()) out.add(out.size() / 2 + out.size() % 2, best);
        return List.copyOf(out);
    }

    private static double worth(String kind, boolean great) {
        return KINDS.indexOf(kind) + (great ? 0.5 : 0);
    }

    /** The dearest kind among them: the colour in the shut chest's gap. */
    public static String dearest(List<String> kinds) {
        return kinds.stream().max(java.util.Comparator.comparingInt(KINDS::indexOf)).orElse("bottle");
    }

    /**
     * The floor under the i-th of n as they stand from his left to his right: an arc before the chest, open to him. chest: the middle of its foot; to him: the way from it to him, x and z, of length 1.
     */
    public static double[] place(int i, int n, double[] chest, double hx, double hz) {
        double k = i - (n - 1) / 2.0, side = k * APART, ahead = BEFORE + 0.22 * k * k;          // (the outer ones a little nearer: he sees all three from the front)
        // he looks along (-hx, -hz): his right is (hz, -hx)
        return new double[]{chest[0] + hx * ahead + hz * side, chest[1], chest[2] + hz * ahead - hx * side};
    }

    /** How large a thing hangs there: a weapon as in the hand; what is small enough for a pocket so that it can be seen. */
    public static double size(Thing t) {
        return switch (t.kind()) {
            case "weapon" -> 1.0;
            case "relic" -> 0.85;
            default -> 0.72;
        };
    }

    /** How high its middle hangs: a long weapon's foot stays off the ground. */
    public static double high(Thing t) {
        return Math.max(HIGH, t.tall() * size(t) / 2 + 0.22);
    }

    // ---- which of them he means

    /** So far off the middle of his look he may still mean it, degrees; and so near it is meant whatever he looks at, blocks. */
    private static final double LOOKS = 17, NEAR = 1.3, REACH = 9;

    /**
     * The one he looks at, or stands nearest to; -1: none. eye: his eyes; yaw, pitch: the way he looks (yaw 0 along -z, pitch up); at: the middles of the things, null for one that is gone; was: the one he meant before,
     * which he keeps until he plainly means another.
     */
    public static int means(double[] eye, double yaw, double pitch, List<double[]> at, int was) {
        double lx = -Math.sin(yaw) * Math.cos(pitch), ly = Math.sin(pitch), lz = -Math.cos(yaw) * Math.cos(pitch), best = Double.MAX_VALUE;
        int is = -1;
        for (int i = 0; i < at.size(); i++) {
            double[] p = at.get(i);
            if (p == null) continue;
            double x = p[0] - eye[0], y = p[1] - eye[1], z = p[2] - eye[2], flat = Math.hypot(x, z), d = Math.sqrt(flat * flat + y * y);
            if (flat > REACH) continue;
            // up and down counts little: he looks over them as often as at them
            double off = Math.toDegrees(Math.atan2(Math.abs(lx * z - lz * x), lx * x + lz * z)), up = Math.toDegrees(Math.abs(Math.asin(Math.max(-1, Math.min(1, y / Math.max(d, 1e-6)))) - Math.asin(ly)));
            double how = off + 0.25 * up - (i == was ? 5 : 0);
            if (flat < NEAR) how = Math.min(how, 6 + 4 * flat);
            if (how < LOOKS && how < best) {
                best = how;
                is = i;
            }
        }
        return is;
    }

    // ---- how they fly

    /** So long one takes from the chest to its place, from there to whom it is for, and back into the chest, ms. */
    public static final int RISES = 380, GOES = 460, SINKS = 280;

    /** On its way from one place to another at so much of it (0 to 1): fast at first, over a bow of so many blocks. */
    public static double[] flight(double[] from, double[] to, double t, double bow) {
        double p = Math.max(0, Math.min(1, t)), k = 1 - (1 - p) * (1 - p), up = bow * 4 * p * (1 - p);
        return new double[]{from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k + up, from[2] + (to[2] - from[2]) * k};
    }

    /** He has gone so far from the chest: he leaves the rest of it, the lid shuts, and what that is worth in gold flies after him. */
    public static final double LEFT = 12;
    public static final int LEFT_GOLD = 10;
}
