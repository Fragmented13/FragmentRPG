package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Unit;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * What runs along the ground when a move reaches a whole rank or side (Dec 24): a wall of fire, spikes of ice, slabs that heave. Until
 * then such a move showed one of the game's small particle systems at each seat in turn. A wave is cells, each a model of ours whose one clip
 * is its whole life, and it is seen to go: the next cell sets out some fiftieth of a second after the one before. Plain rules, no game code:
 * which cells, where in the lane, how large, and when each begins. What there is is data ({@code rpg/waves.json}, written by
 * design/render/marks6.py).
 *
 * <p>Every element has a way of its own ({@link Look#way}): fire, ice and earth run as a <b>wall</b>, row after row; the storm <b>jumps</b>
 * from side to side and from one to the next; the wind sends <b>whirls</b> that weave there themselves; light comes in <b>files</b>, one to each
 * body, and opens under it; the arcane draws a <b>round</b> about all of them; nothing <b>closes</b> in on them from outside; spores and arrows
 * are <b>here and there</b>. It is told two instants, when it is to be at the first body it reaches and when at the last, and it keeps them.
 */
public final class Waves {
    /**
     * One look. ms: how long a cell lives; step: blocks from one row to the next; wide: how much of a row a cell fills; size: how large it
     * stands; lead: how long after it begins it strikes, ms (arrows fall first); most: the most cells of it that one wave may have, each of
     * so many nodes (what the player's machine has to bear); heart: the look of the one great cell in the middle of a wave that does not
     * run but drops, or null.
     */
    public record Look(String word, String model, String way, int ms, double step, double wide, double size, int lead, int most, int nodes, String heart) { }

    /**
     * One cell: where its middle is in the lane as it begins, how large, when; back: it is a wave of the enemies', which runs the other way.
     * goes: for one that travels, where it ends, how far it weaves to a side, and how long it takes: {f, r, weave, ms}; else null.
     */
    public record Cell(Look look, boolean back, double f, double r, double size, long at, double[] goes) {
        public String model() {
            return back ? look.model + "_L" : look.model;
        }

        public long until() {
            return at + look.ms;
        }

        /** Where its middle is at a moment, {f, r}. */
        public double[] where(long now) {
            if (goes == null) return new double[]{f, r};
            double p = Math.max(0, Math.min(1, (now - at) / goes[3]));
            double df = goes[0] - f, dr = goes[1] - r, far = Math.max(1e-6, Math.hypot(df, dr)), side = goes[2] * Math.sin(3.0 * Math.PI * p) * (1 - p * p);
            return new double[]{f + df * p - dr / far * side, r + dr * p + df / far * side};
        }
    }

    /** The clip that is a cell's life. */
    public static final String CLIP = "Play";
    /** Behind its own front rank it runs low, between their feet; from there on it grows. What stands round a body is lower than the rest. */
    static final double LOW = 0.42, GROWS = 2.4, BESIDE = 0.80;

    private final Map<String, Look> looks;
    private final Map<String, String> of;

    private final Map<String, Look> gone;
    private final Map<String, String> made;

    private Waves(Map<String, Look> looks, Map<String, String> of, Map<String, Look> gone, Map<String, String> made) {
        this.looks = looks;
        this.of = of;
        this.gone = gone;
        this.made = made;
    }

    /** One cell of a look by itself, where somebody stands: smaller than in a wave, for it is among bodies. */
    public static Cell one(Look look, boolean back, double f, double r, long now) {
        return new Cell(look, back, f, r, 0.72 * look.size, now, null);
    }

    // ---- a death

    /** So long a body that has fallen lies there before it goes, ms; one of the great ones, whose fall is a scene: Battle's own time. */
    public static final int LIES = 1500;
    /** What anybody falls to who is made of nothing in particular. */
    public static final String DUST = "dust";

    /** What a body goes in, by its name in the rules: it breaks into what it was made of, and a small light leaves it. A cell that is played once, sized to the body. */
    public Cell goes(String name, Stage.Seat was, long now) {
        Stage.Size box = was.size();
        double large = Math.max(box.tall(), box.nose() + box.tail()) / 1.9;
        return new Cell(gone.get(made.getOrDefault(name, DUST)), false, was.f() + (was.enemy() ? -1 : 1) * Stage.middle(box), was.r(), Math.max(0.6, Math.min(2.0, large)), now, null);
    }

    /** What a body is made of, and so breaks into, by its name in the rules. */
    public String stuff(String name) {
        return made.getOrDefault(name, DUST);
    }

    /** The looks a body goes in, by what it is made of. */
    public Map<String, Look> gone() {
        return gone;
    }

    public static Waves load() {
        try (InputStream in = Waves.class.getClassLoader().getResourceAsStream("rpg/waves.json")) {
            if (in == null) throw new IllegalStateException("rpg/waves.json is not in the jar");
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            Map<String, Look> looks = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("looks").entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                looks.put(e.getKey(), new Look(e.getKey(), o.get("model").getAsString(), o.get("way").getAsString(), o.get("ms").getAsInt(), o.get("step").getAsDouble(), o.get("wide").getAsDouble(),
                        o.get("size").getAsDouble(), o.get("lead").getAsInt(), o.get("most").getAsInt(), o.get("nodes").getAsInt(), o.has("heart") ? o.get("heart").getAsString() : null));
            }
            Map<String, String> of = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("of").entrySet()) of.put(e.getKey(), e.getValue().getAsString());
            Map<String, Look> gone = new LinkedHashMap<>();
            Map<String, String> made = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("gone").entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                gone.put(e.getKey(), new Look(e.getKey(), o.get("model").getAsString(), "once", o.get("ms").getAsInt(), 0, 0, 1, 0, 1, o.get("nodes").getAsInt(), null));
                for (JsonElement who : o.getAsJsonArray("who")) made.put(who.getAsString(), e.getKey());
            }
            return new Waves(Collections.unmodifiableMap(looks), Collections.unmodifiableMap(of), Collections.unmodifiableMap(gone), Collections.unmodifiableMap(made));
        } catch (IOException e) {
            throw new IllegalStateException("cannot read rpg/waves.json", e);
        }
    }

    public Map<String, Look> looks() {
        return looks;
    }

    /** Which moves have a wave of their own. */
    public Map<String, String> moves() {
        return of;
    }

    /** The wave of a move: the one it names (its own asset), its own by its name, else its element's; null for none. */
    public Look of(String asset, String move, String element) {
        if (asset != null && looks.containsKey(asset)) return looks.get(asset);
        String own = move == null ? null : of.get(move);
        return own != null ? looks.get(own) : element == null ? null : looks.get(element);
    }

    /** What a cue says of its wave (Cue.word): it runs there, or it drops there. */
    public static final String RUNS = "run", DROPS = "drop";

    /**
     * Whom a wave reaches: everybody of the other side on whom its move lands, passes or is caught, by the cues that follow it. (By then the
     * rules are further on: who stood in which rank when it was sent can no longer be asked of them.)
     */
    public static List<Unit> reached(Segment seg, Cue c) {
        List<Unit> out = new ArrayList<>();
        if (seg == null || c.unit == null) return out;
        for (Cue o : seg.cues) {
            if (o.kind != Cue.Kind.EFFECT || o.unit == null || o.unit.side == c.unit.side || o.at < c.at || o.at > c.at + c.lasts + 60) continue;
            if ((o.what.equals("land") || o.what.equals("miss") || o.what.equals("guard") || o.what.equals("kill")) && !out.contains(o.unit)) out.add(o.unit);
        }
        return out;
    }

    /** What a wave goes over: how far its bodies reach along and across, as seen from where it comes (ahead grows the way it runs). */
    private record Field(int way, double near, double far, double r0, double r1) {
        static Field of(List<Stage.Seat> to) {
            int way = to.get(0).enemy() ? 1 : -1;
            double near = 1e9, far = -1e9, r0 = 1e9, r1 = -1e9;
            for (Stage.Seat s : to) {
                near = Math.min(near, way > 0 ? s.f0() : -s.f1());
                far = Math.max(far, way > 0 ? s.f1() : -s.f0());
                r0 = Math.min(r0, s.r0());
                r1 = Math.max(r1, s.r1());
            }
            return new Field(way, near, far, r0, r1);
        }

        double middle() {
            return (r0 + r1) / 2;
        }
    }

    /**
     * The cells of a wave. from: where it sets out, {f, r} (the caster's feet); clear: how far out its own side stands, the front of its
     * foremost; to: whom it reaches; first and last: ms from now at which it is at the first and the last of them; calm: for a player with
     * motion reduced: fewer, and lower.
     */
    public List<Cell> cells(Look look, String word, double[] from, double clear, List<Stage.Seat> to, int first, int last, boolean calm, long now) {
        if (to.isEmpty()) return List.of();
        Field on = Field.of(to);
        Laying lay = new Laying(look, on, to, calm, now, Math.max(4, calm ? look.most * 2 / 3 : look.most));
        last = Math.max(first + 1, last);
        double start = Math.min(on.way * from[0] + 0.9, on.near - 0.5);
        if (DROPS.equals(word) && !look.way.equals("here and there")) drops(lay, first);
        else switch (look.way) {
            case "jumps" -> jumps(lay, start, from[1], first, last);
            case "whirls" -> whirls(lay, start, from[1], first, last);
            case "files" -> files(lay, Math.max(start, on.way * clear + 0.6), from[1], first, last);
            case "round" -> round(lay, first, last);
            case "closes" -> closes(lay, first);
            case "here and there" -> strewn(lay, first, last);
            default -> wall(lay, start, from[1], on.way * clear, first, last);
        }
        lay.out.sort((x, y) -> Long.compare(x.at, y.at));
        return List.copyOf(lay.out);
    }

    /** The cells as they are laid: ahead in the way the wave runs, r across the lane. */
    private final class Laying {
        final Look look;
        final Field on;
        final List<Stage.Seat> to;
        final boolean calm;
        final long now;
        final int most;
        final List<Cell> out = new ArrayList<>();

        Laying(Look look, Field on, List<Stage.Seat> to, boolean calm, long now, int most) {
            this.look = look;
            this.on = on;
            this.to = to;
            this.calm = calm;
            this.now = now;
            this.most = most;
        }

        /** Whether that place is under a body, or right before it as the eye sees it. */
        boolean beside(double ahead, double r) {
            for (Stage.Seat s : to) if (on.way * ahead > s.f0() - 0.5 && on.way * ahead < s.f1() + 0.5 && r > s.r0() - 0.4 && r < s.r1() + 1.2) return true;
            return false;
        }

        void put(Look which, double ahead, double r, double size, double at, double[] goes) {
            if (out.size() < most) out.add(new Cell(which, on.way < 0, on.way * ahead, r, which.size * size * (calm ? 0.8 : 1), now + Math.round(Math.max(0, at - which.lead)), goes));
        }

        void put(double ahead, double r, double size, double at) {
            put(look, ahead, r, size, at, null);
        }
    }

    /** When something that runs is so far on its way: at the first body at `first`, at the last one's far side at `last`. */
    private static double when(double ahead, double start, Field on, int first, int last) {
        double gone = ahead - start, all = on.near + 0.4 - start;
        return gone <= all ? first * gone / all : first + (last - first) * Math.min(1.15, (gone - all) / Math.max(0.6, on.far - 0.5 - on.near));
    }

    private void wall(Laying w, double start, double r, double clear, int first, int last) {
        double step = w.look.step * (w.calm ? 1.5 : 1), end = w.on.far + 0.2;
        for (int thin = 0; thin < 8; thin++, step *= 1.08) {                    // as many rows as may be
            w.out.clear();
            int row = 0, all = 0;
            for (double x = start; x <= end + 1e-9; x += step, row++) {
                double open = Math.min(1, (x - start) / (w.on.near + 0.2 - start)), ease = open * open * (3 - 2 * open);
                double grown = x <= clear + 0.4 ? LOW : Math.min(1, LOW + (1 - LOW) * (x - clear - 0.4) / GROWS);
                double half = (w.on.r1 - w.on.r0) / 2 * ease, mid = r + (w.on.middle() - r) * open;
                int many = Math.max(1, (int) Math.ceil((2 * half - 0.15) / w.look.wide));
                double apart = many == 1 ? 0 : Math.min(w.look.wide * 1.06, Math.max(w.look.wide * 0.82, (2 * half - w.look.wide * 0.8) / (many - 1)));
                all += many;
                for (int i = 0; i < many; i++) {
                    double off = (i - (many - 1) / 2.0) * apart + (many == 1 ? 0 : (row % 2 == 0 ? 0.20 : -0.20) * apart) + 0.24 * (chance(row, i, 1) - 0.5);     // no row stands behind another
                    double ahead = x + 0.28 * (chance(row, i, 2) - 0.5) - 0.16 * Math.abs(i - (many - 1) / 2.0);                     // its middle runs a little ahead
                    double at = when(x, start, w.on, first, last) + 26 * chance(row, i, 4);
                    w.put(ahead, mid + off, grown * (0.93 + 0.14 * chance(row, i, 3)) * (w.beside(ahead, mid + off) ? BESIDE : 1), at);
                }
            }
            if (all <= w.most) return;
        }
    }

    /** From side to side on its way there, then from one body to the next. */
    private void jumps(Laying w, double start, double r, int first, int last) {
        List<Stage.Seat> order = inOrder(w);
        double half = Math.max(1.0, (w.on.r1 - w.on.r0) / 2);
        int on = Math.max(2, Math.min(4, (int) Math.round((w.on.near - start) / 1.7)));
        for (int i = 0; i < on; i++) {
            double p = (i + 0.35) / (on + 0.1), x = start + (w.on.near - start) * p;
            w.put(x, r + (w.on.middle() - r) * p + (i % 2 == 0 ? -1 : 1) * half * (0.35 + 0.35 * p), 0.62 + 0.22 * p, first * p);
        }
        double[] was = null;
        for (int i = 0; i < order.size(); i++) {
            Stage.Seat s = order.get(i);
            double[] at = {w.on.way * middle(s), s.r() + 0.25, first + (order.size() == 1 ? 0 : (last - first) * i / (double) (order.size() - 1))};
            if (was != null && w.out.size() + 2 * (order.size() - i) <= w.most) {
                w.put((was[0] + at[0]) / 2 + 0.5 * (chance(i, 3, 1) - 0.5), (was[1] + at[1]) / 2 + (i % 2 == 0 ? 0.8 : -0.8), 0.78, (was[2] + at[2]) / 2);
            }
            w.put(at[0], at[1], 1.0, at[2]);
            was = at;
        }
        if (w.out.size() < w.most) w.put(w.on.far + 0.7, w.on.middle(), 0.7, last + 90);
    }

    private static double middle(Stage.Seat s) {
        return (s.f0() + s.f1()) / 2;
    }

    private static List<Stage.Seat> inOrder(Laying w) {
        List<Stage.Seat> order = new ArrayList<>(w.to);
        order.sort((a, b) -> Double.compare(w.on.way * middle(a), w.on.way * middle(b)));
        return order;
    }

    /** One for each body, four at the most: it goes there itself, weaving, and past it. */
    private void whirls(Laying w, double start, double r, int first, int last) {
        List<Stage.Seat> order = inOrder(w);
        int many = Math.min(w.most, Math.max(2, order.size()));
        for (int i = 0; i < many; i++) {
            Stage.Seat s = order.get(i % order.size());
            double side = i < order.size() ? 0 : 1.1, at = first + (last - first) * (many == 1 ? 0 : i / (double) (many - 1)), x = w.on.way * middle(s);
            double past = 1 + 0.9 / Math.max(1, x - start), ms = Math.max(200, at) * past, r1 = s.r() + 0.2 + side;
            w.put(w.look, start + 0.7 * (i % 2), r + 1.1 * (i - (many - 1) / 2.0), 1.0 + 0.2 * (chance(i, 1, 8) - 0.5), w.look.lead + 55 * i,
                    new double[]{w.on.way * (start + (x - start) * past), r + (r1 - r) * past, (i % 2 == 0 ? 1.2 : -1.2) * (w.calm ? 0.4 : 1), Math.max(200, ms - 55 * i)});
        }
    }

    /** A file of them to each body, and one that opens under it. */
    private void files(Laying w, double start, double r, int first, int last) {
        List<Stage.Seat> order = inOrder(w);
        int each = Math.max(1, Math.min(5, w.most / order.size()));
        for (int i = 0; i < order.size(); i++) {
            Stage.Seat s = order.get(i);
            double x = w.on.way * middle(s), at = first + (last - first) * (order.size() == 1 ? 0 : i / (double) (order.size() - 1));
            int steps = Math.min(each - 1, (int) Math.floor((x - start) / w.look.step));
            for (int j = 0; j < steps; j++) {
                double p = (j + 0.4) / (steps + 0.4), bow = Math.sin(Math.PI * p) * (s.r() > w.on.middle() ? 0.7 : -0.7);
                w.put(start + (x - start) * p, r + (s.r() - r) * p + bow, 0.74 + 0.24 * p, at * (0.10 + 0.86 * p));
            }
            w.put(x, s.r() + 0.1, 1.10, at);
        }
    }

    /** A round about all of them, drawn both ways from the side it comes from until it is shut. */
    private void round(Laying w, int first, int last) {
        double a = (w.on.far - w.on.near) / 2 + 0.9, b = (w.on.r1 - w.on.r0) / 2 + 0.7, mid = (w.on.near + w.on.far) / 2;
        int many = Math.max(8, Math.min(w.most, (int) Math.round(Math.PI * (a + b) / w.look.step)));
        double begins = Math.max(w.look.lead, first - 260);
        for (int i = 0; i < many; i++) {
            double turn = (i / 2 + (i % 2 == 0 ? 0 : 1)) / (double) many * (i % 2 == 0 ? 1 : -1), t = Math.PI * (1 + 2 * turn);
            w.put(mid + a * Math.cos(t), w.on.middle() + b * Math.sin(t), 0.92 + 0.12 * chance(i, 2, 9), begins + (last - begins) * Math.abs(turn) * 2);
        }
    }

    /** From outside inward, and the last in the middle of them. */
    private void closes(Laying w, int first) {
        double a = (w.on.far - w.on.near) / 2 + 0.9, b = (w.on.r1 - w.on.r0) / 2 + 0.6, mid = (w.on.near + w.on.far) / 2;
        int outer = Math.max(6, Math.min((int) Math.round(w.most * 0.62), (int) Math.round(Math.PI * (a + b) / w.look.step)));
        for (int i = 0; i < outer; i++) {
            double t = 2 * Math.PI * (i + 0.3 * chance(i, 1, 10)) / outer;
            w.put(mid + a * Math.cos(t), w.on.middle() + b * Math.sin(t), 0.86 + 0.16 * chance(i, 2, 10), first - 300 + 70 * chance(i, 3, 10));
        }
        int inner = Math.min(w.most - outer - 1, 5);
        for (int i = 0; i < inner; i++) {
            double t = 2 * Math.PI * (i + 0.5) / inner;
            w.put(mid + 0.48 * a * Math.cos(t), w.on.middle() + 0.48 * b * Math.sin(t), 0.78, first - 130 + 40 * chance(i, 4, 10));
        }
        w.put(mid, w.on.middle(), 1.1, first);
    }

    /** All over the ground they stand on, in no order, one of them at each body. */
    private void strewn(Laying w, int first, int last) {
        List<Stage.Seat> order = inOrder(w);
        for (int i = 0; i < order.size(); i++) {
            Stage.Seat s = order.get(i);
            w.put(w.on.way * middle(s) + 0.2, s.r() + 0.3, 0.92, first + (last - first) * (order.size() == 1 ? 0 : i / (double) (order.size() - 1)));
        }
        double a = w.on.far - w.on.near + 0.6, b = w.on.r1 - w.on.r0 + 0.6;
        int many = Math.min(w.most - w.out.size(), (int) Math.round(a * b / (w.look.step * w.look.step)));
        for (int i = 0; i < many; i++) {                                        // evenly strewn: the golden ratio and its square
            double p = (0.5 + i * 0.7548776662) % 1.0, q = (0.5 + i * 0.5698402910) % 1.0;
            w.put(w.on.near - 0.3 + a * p, w.on.r0 - 0.3 + b * q, 0.84 + 0.22 * chance(i, 1, 11), first - 120 + (last - first + 260) * chance(i, 2, 11));
        }
    }

    /** It comes down in the middle of them and spreads from there. */
    private void drops(Laying w, int first) {
        double a = (w.on.far - w.on.near) / 2 + 0.3, b = (w.on.r1 - w.on.r0) / 2 + 0.3, mid = (w.on.near + w.on.far) / 2;
        Look heart = w.look.heart == null ? null : looks.get(w.look.heart);
        boolean wall = w.look.way.equals("wall");
        w.put(heart == null ? w.look : heart, mid, w.on.middle(), heart == null ? 1.35 : 1, first, null);
        if (w.look.way.equals("whirls")) {                                      // whirls go round it and in
            for (int i = 0; i < w.most - 1; i++) {
                double t = 2 * Math.PI * i / (w.most - 1) + 0.6;
                w.put(w.look, mid + (a + 0.5) * Math.cos(t), w.on.middle() + (b + 0.4) * Math.sin(t), 0.9, first + 40 * i,
                        new double[]{w.on.way * (mid + 0.4 * Math.cos(t + 2.2)), w.on.middle() + 0.4 * Math.sin(t + 2.2), 1.5, 900});
            }
            return;
        }
        double gap = w.look.wide * (w.calm ? 1.3 : wall ? 0.98 : 1.0);
        for (int ring = 1; ring < 8 && w.out.size() < w.most; ring++) {
            double far = ring * gap;
            int many = Math.max(4, (int) Math.round(2 * Math.PI * far / (gap * 1.1)));
            for (int i = 0; i < many; i++) {
                double t = 2 * Math.PI * (i + 0.5 * (ring % 2) + 0.24 * (chance(ring, i, 5) - 0.5)) / many, da = far * Math.cos(t), db = far * Math.sin(t);
                if (Math.pow(Math.abs(da) / (a + 0.3), 3) + Math.pow(Math.abs(db) / (b + 0.3), 3) > 1) continue;
                w.put(mid + da, w.on.middle() + db, (0.94 - 0.07 * ring) * (0.92 + 0.16 * chance(ring, i, 6)) * (w.beside(mid + da, w.on.middle() + db) ? BESIDE : 1), first + 48 * far + 24 * chance(ring, i, 7));
            }
        }
    }

    private static double chance(int a, int b, int salt) {
        long h = a * 73856093L ^ b * 19349663L ^ salt * 83492791L;
        h = (h ^ h >>> 13) * 1274126177L;
        return ((h ^ h >>> 16) & 0xffff) / 65535.0;
    }
}
