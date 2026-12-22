package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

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
 * Small things that fly from one body to another (Dec 21): a drop, a spark, a coin, a slab of armour. Plain rules and a state, no
 * game code: which are in the air ({@link #send}), where each and its tail is at a moment ({@link #at}), which have landed. What
 * flies is data ({@code rpg/motes.json}, written by design/render/worn3.py). Places are {f, r, u} in the lane and are asked for as it
 * flies: a body that moves meanwhile is still where it lands.
 */
public final class Motes {
    /** One thing that can fly. ms: how long one takes; gap: how long after it the next goes; arc, stray: blocks up and to a side; tail: smaller ones behind it. */
    public record Look(String word, String model, int ms, int gap, double arc, double stray, int tail, int off) { }

    /** Where a body is, for what leaves it and what comes to it. */
    public interface Where {
        /** {f, r, u} in the lane, or null if there is no such body any more (what flies to it goes out where it is). */
        double[] of(Object who);
    }

    /** One thing in the air: nth of so many sent together. */
    public static final class Mote {
        public final Look look;
        public final Object from, to;
        public final int nth, of;
        /** When it leaves and when it lands. */
        public final long start, lands;
        private final Runnable landed;
        private double[] a, b;
        private boolean down;

        Mote(Look look, Object from, Object to, int nth, int of, long start, int ms, Runnable landed) {
            this.look = look;
            this.from = from;
            this.to = to;
            this.nth = nth;
            this.of = of;
            this.start = start;
            this.lands = start + ms;
            this.landed = landed;
        }
    }

    /** One thing to be drawn now: a mote (behind 0) or one of its tail, where it is, how large, and whether it has landed. */
    public record Spot(Mote mote, int behind, double[] at, double size, boolean landed) { }

    /** How far apart in time a tail's pieces follow, ms. */
    static final int FOLLOW = 45;

    private final Map<String, Look> looks;
    private final List<Mote> flying = new ArrayList<>();

    private Motes(Map<String, Look> looks) {
        this.looks = looks;
    }

    public static Motes load() {
        try (InputStream in = Motes.class.getClassLoader().getResourceAsStream("rpg/motes.json")) {
            if (in == null) throw new IllegalStateException("rpg/motes.json is not in the jar");
            Map<String, Look> all = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("motes").entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                all.put(e.getKey(), new Look(e.getKey(), o.get("model").getAsString(), o.get("ms").getAsInt(), o.get("gap").getAsInt(), o.get("arc").getAsDouble(),
                        o.get("stray").getAsDouble(), o.get("tail").getAsInt(), o.get("off").getAsInt()));
            }
            return new Motes(Collections.unmodifiableMap(all));
        } catch (IOException e) {
            throw new IllegalStateException("cannot read rpg/motes.json", e);
        }
    }

    public Map<String, Look> looks() {
        return looks;
    }

    /** How long after they are sent the last of so many lands, ms (ms: how long one flies; 0: its own). */
    public int last(String word, int count, int ms) {
        Look l = looks.get(word);
        return l == null ? 0 : (Math.max(1, count) - 1) * l.gap + (ms > 0 ? ms : l.ms);
    }

    /** Sends so many from one body to another, one after another. landed: told each time one lands (a tick on a plate); may be null. False if there is no such thing. */
    public boolean send(String word, Object from, Object to, int count, int ms, long now, Runnable landed) {
        Look l = looks.get(word);
        if (l == null || count <= 0) return false;
        for (int i = 0; i < count; i++) flying.add(new Mote(l, from, to, i, count, now + (long) i * l.gap, ms > 0 ? ms : l.ms, landed));
        return true;
    }

    public void clear() {
        flying.clear();
    }

    /** Whether anything is in the air, or waits to leave. */
    public boolean any() {
        return !flying.isEmpty();
    }

    /** Everything that shows at a moment. What has landed is told to whoever sent it, once, and stays for as long as its going takes. */
    public List<Spot> at(long now, Where where) {
        List<Spot> out = new ArrayList<>();
        flying.removeIf(m -> now >= m.lands + m.look.off);
        for (Mote m : List.copyOf(flying)) {
            if (now < m.start) continue;
            double[] a = where.of(m.from), b = where.of(m.to);
            if (a != null && m.a == null) m.a = a.clone();                  // it leaves from where the body was then
            if (b != null) m.b = b.clone();
            if (m.a == null || m.b == null) {
                flying.remove(m);
                continue;
            }
            boolean landed = now >= m.lands;
            if (landed && !m.down) {
                m.down = true;
                if (m.landed != null) m.landed.run();
            }
            out.add(new Spot(m, 0, way(m, Math.min(1, (now - m.start) / (double) (m.lands - m.start))), 1, landed));
            for (int i = 1; i <= m.look.tail; i++) {
                double p = (now - (long) i * FOLLOW - m.start) / (double) (m.lands - m.start);
                if (p > 0 && p < 1) out.add(new Spot(m, i, way(m, p), 0.86 - 0.62 * i / (m.look.tail + 1.0), false));
            }
        }
        return out;
    }

    /** Where it is at a share of its time: slow to leave, quick to land, over an arc, swung to one side and the other by turns. */
    static double[] way(Mote m, double share) {
        double p = Math.pow(share, 1.55), bow = Math.sin(Math.PI * p);
        double df = m.b[0] - m.a[0], dr = m.b[1] - m.a[1], far = Math.hypot(df, dr);
        double side = m.look.stray * bow * (m.nth % 2 == 0 ? 1 : -1) * (0.45 + 0.55 * ((m.nth * 37 % 10) / 9.0));
        double nf = far < 1e-9 ? 0 : -dr / far, nr = far < 1e-9 ? 1 : df / far;
        return new double[]{m.a[0] + df * p + nf * side, m.a[1] + dr * p + nr * side, m.a[2] + (m.b[2] - m.a[2]) * p + m.look.arc * bow * (0.85 + 0.3 * ((m.nth * 53 % 10) / 9.0))};
    }
}
