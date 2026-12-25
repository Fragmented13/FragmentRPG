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
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * What lives over the ground a fight has changed (Dec 24): low flames over burning cells, glints over ice, motes over blessed ground, spores,
 * falling ash, threads of the dark. The ground itself is blocks (Grounds); each of these is a small worn thing (rpg/worn.json, the "lit" ones),
 * worn by a place instead of a body, which comes as the ground has changed, goes as it goes back, and is never more than a few to a look.
 * Data: ground.json "glows", by a look of the ground: which, how many at the most, how large, how far over the floor (its rows: on top of what stands).
 *
 * <p>What a status leaves under whoever wears it has none: the body wears the fire or the ice itself.
 */
public final class Glows {
    /** What lives over one look of the ground. up: blocks over the floor; rows: over what stands of it. */
    public record Row(String glow, int most, double size, double up, boolean rows) { }

    /** A place that wears one: where in the lane, how far over the floor, how large. */
    public record Spot(String key, int n, double f, double r, double up, double size) {
        /** Its box, as a body's: what is worn at the feet is sized by it. */
        public Stage.Size box() {
            return new Stage.Size(0.2, 0.2, 0.4, 1.9 * size);
        }
    }

    /** The key it is worn under. */
    static final String KEY = "glow";
    /** Blocks between two of them. */
    static final double APART = 1.5;

    private final Map<String, Row> rows;
    private final Map<String, List<Spot>> lit = new LinkedHashMap<>();

    private Glows(Map<String, Row> rows) {
        this.rows = rows;
    }

    public static Glows load() {
        try (InputStream in = Glows.class.getClassLoader().getResourceAsStream("rpg/ground.json")) {
            if (in == null) throw new IllegalStateException("rpg/ground.json is not in the jar");
            Map<String, Row> rows = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("glows").entrySet()) {
                if (e.getKey().equals("about")) continue;
                JsonObject o = e.getValue().getAsJsonObject();
                rows.put(e.getKey(), new Row(o.get("glow").getAsString(), o.get("most").getAsInt(), o.has("size") ? o.get("size").getAsDouble() : 1, o.has("up") ? o.get("up").getAsDouble() : 0,
                        o.has("rows") && o.get("rows").getAsBoolean()));
            }
            return new Glows(Collections.unmodifiableMap(rows));
        } catch (IOException e) {
            throw new IllegalStateException("cannot read rpg/ground.json", e);
        }
    }

    public Map<String, Row> rows() {
        return rows;
    }

    /** Puts on what has come and takes off what has gone; called as the ground is shown. */
    public void tick(Grounds ground, Wear wear, long now) {
        Set<String> still = new HashSet<>();
        for (Grounds.Standing s : ground.standing(now)) {
            Row row = rows.get(s.word());
            if (row == null || s.leaving() || s.key().startsWith(s.word() + "/") || ground.left(s.key().split("/")[0]) != null || row.rows && ground.lies(now)) continue;
            String id = s.key() + "|" + s.word() + "|" + s.place() + "|" + s.rows();
            still.add(id);
            if (lit.containsKey(id)) continue;
            Grounds.Look look = ground.looks().get(s.word());
            List<Spot> spots = new ArrayList<>();
            for (double[] at : places(look, s.place(), row.most)) spots.add(new Spot(id, spots.size(), at[0], at[1], row.up + (row.rows ? s.rows() : 0), row.size));
            for (Spot p : spots) wear.on(p, KEY, row.glow, 1, now);
            lit.put(id, spots);
        }
        for (Iterator<Map.Entry<String, List<Spot>>> i = lit.entrySet().iterator(); i.hasNext(); ) {
            Map.Entry<String, List<Spot>> e = i.next();
            if (still.contains(e.getKey())) continue;
            for (Spot p : e.getValue()) wear.off(p, KEY, now);
            i.remove();
        }
    }

    /** Where they stand over a look, as its shape lies: along a line, round a ring, or all over a field; never more than so many. */
    static List<double[]> places(Grounds.Look look, Grounds.Place p, int most) {
        List<double[]> out = new ArrayList<>();
        double along = p.along() > 0 ? p.along() : look.along(), across = p.across() > 0 ? p.across() : look.across();
        switch (look.shape()) {
            case "line" -> {
                double length = Math.hypot(p.toF() - p.f(), p.toR() - p.r());
                int n = Math.max(1, Math.min(most, (int) Math.round(length / APART)));
                for (int i = 0; i < n; i++) {
                    double q = (i + 0.5) / n;
                    out.add(new double[]{p.f() + (p.toF() - p.f()) * q, p.r() + (p.toR() - p.r()) * q});
                }
            }
            case "ring" -> {
                int n = Math.max(1, Math.min(most, (int) Math.round(2 * Math.PI * along / APART)));
                for (int i = 0; i < n; i++) out.add(new double[]{p.f() + along * Math.cos(2 * Math.PI * (i + 0.25) / n), p.r() + along * Math.sin(2 * Math.PI * (i + 0.25) / n)});
            }
            case "niche" -> {                                       // on the wall behind it and at its sides, never before the body
                int n = Math.max(1, Math.min(most, (int) Math.round(Math.PI * along / APART)));
                for (int i = 0; i < n; i++) out.add(new double[]{p.f() + along * Math.cos(Math.PI * (i + 0.5) / n), p.r() - along * Math.sin(Math.PI * (i + 0.5) / n)});
            }
            case "cross" -> {
                out.add(new double[]{p.f(), p.r()});
                for (int i = 0; i < 4 && out.size() < most; i++) out.add(new double[]{p.f() + 0.62 * along * (i % 2 == 0 ? 0.71 : -0.71) * (i < 2 ? 1 : -1), p.r() + 0.62 * along * (i < 2 ? 0.71 : -0.71)});
            }
            case "patch" -> {
                int rows = Math.max(1, (int) Math.round(2 * across / (APART * 1.2))), files = along > 1.5 ? 2 : 1;
                for (int i = 0; i < rows; i++) {                    // from side to side, one file ahead of the other
                    double q = rows == 1 ? 0 : -1 + 2.0 * i / (rows - 1);
                    out.add(new double[]{p.f() + (files == 1 ? 0 : i % 2 == 0 ? -0.45 : 0.45) * along, p.r() + 0.78 * across * q});
                }
            }
            default -> {
                out.add(new double[]{p.f(), p.r()});
                if (along > 2) for (int i = 0; i < 3; i++) out.add(new double[]{p.f() + 0.6 * along * Math.cos(2.1 * i + 0.4), p.r() + 0.6 * along * Math.sin(2.1 * i + 0.4)});
            }
        }
        while (out.size() > most) out.remove(out.size() / 2);
        return out;
    }

    /** Nothing lives over the ground any more (what is worn is cleared by whoever clears it). */
    public void clear() {
        lit.clear();
    }
}
