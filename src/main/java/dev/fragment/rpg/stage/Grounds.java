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
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * What the ground remembers (Dec 21): which blocks of the arena are shown as something else, since when, and what is left
 * of it at any moment. Plain rules and a state, no game code: a move lays a look of {@code rpg/ground.json} somewhere
 * under a key ({@link #lay}), the look grows out from its middle, stands, may lose rows ({@link #rows}), and goes back
 * the way it came ({@link #lift}). {@link #at} says what every changed cell shows at a moment, so whoever comes late, or
 * comes back, is shown the same ground as everybody.
 *
 * <p>The world's own blocks are never written. The world side sends what {@link #at} says to the players of the fight
 * and, where a cell is no longer in it, the block that is really there: nothing can be left behind by a fight that is
 * stopped, a server that dies or a crash, because nothing was changed.
 *
 * <p>Looks lie over each other in the order they were laid; when the upper one goes, the lower one shows again.
 *
 * <p>While a scene's own eye looks at somebody, whatever stood up from the ground before it is down ({@link #low}): the rim of a crater, a wall, a
 * coffin of ice; it comes up again as the fight is watched again ({@link #high}).
 */
public final class Grounds {
    /** A cell of the world. */
    public record Cell(int x, int y, int z) { }

    /** Where a look lies in the lane: its middle, or a line's start and end ({toF, toR}); half its lengths (0: the look's own). */
    public record Place(double f, double r, double toF, double toR, double along, double across) {
        public static Place spot(double f, double r) {
            return new Place(f, r, f, r, 0, 0);
        }

        public static Place line(double f, double r, double toF, double toR) {
            return new Place(f, r, toF, toR, 0, 0);
        }

        /** A field round these units' boxes, for a rank: a block of room about them. */
        public static Place under(List<Stage.Seat> rank) {
            double f0 = 1e9, f1 = -1e9, r0 = 1e9, r1 = -1e9;
            for (Stage.Seat s : rank) {
                double m = s.f() + (s.enemy() ? -1 : 1) * Stage.middle(s.size()), half = (s.size().nose() + s.size().tail()) / 2;
                f0 = Math.min(f0, m - half);
                f1 = Math.max(f1, m + half);
                r0 = Math.min(r0, s.r() - s.size().halfWide());
                r1 = Math.max(r1, s.r() + s.size().halfWide());
            }
            return new Place((f0 + f1) / 2, (r0 + r1) / 2, (f0 + f1) / 2, (r0 + r1) / 2, (f1 - f0) / 2 + 0.8, (r1 - r0) / 2 + 0.8);
        }
    }

    /** The ground a body stands on: its middle in the lane and how far it reaches along and across. */
    public record Foot(double f, double r, double along, double across) {
        public static Foot of(Stage.Seat s) {
            return new Foot(s.f() + (s.enemy() ? -1 : 1) * Stage.middle(s.size()), s.r(), (s.size().nose() + s.size().tail()) / 2, s.size().halfWide());
        }

        boolean holds(double pf, double pr, double room) {
            return Math.abs(pf - f) <= along + room && Math.abs(pr - r) <= across + room;
        }
    }

    /** How the lane lies in the world: its middle and its two directions on the ground. */
    public record Lane(double x, double z, double fx, double fz, double rx, double rz) {
        double f(double px, double pz) {
            return (px - x) * fx + (pz - z) * fz;
        }

        double r(double px, double pz) {
            return (px - x) * rx + (pz - z) * rz;
        }
    }

    /** The arena's own ground, as the world reads it. */
    public interface Floor {
        int NONE = Integer.MIN_VALUE;

        /**
         * The height of a column's top block, or NONE if it is not to be touched: no full block near the arena's height, a
         * chest or anything else that holds something, or something solid standing on it.
         */
        int top(int x, int z);

        /** Whether something that is no block stands on that top block: grass, a flower. */
        boolean plant(int x, int z);
    }

    /** One band of a look, from the middle out. high: blocks up, or down under 0; rows: as high as the look is told. */
    record Band(double to, double share, List<String> floor, String under, int high, boolean rows, List<String> walls) { }

    /** One look of ground.json. */
    public record Look(String word, String shape, double along, double across, double rough, int grow, int fade, int hold, int rows, boolean open, boolean body,
                       List<Band> bands, List<String> over, double overShare, double overTo) {
        /** How far out its last band reaches, in shares of its half lengths. */
        double edge() {
            double e = overTo;
            for (Band b : bands) e = Math.max(e, b.to);
            return e;
        }
    }

    /** One cell a look changes: what it shows ("" for air, null for the column's own block), when it comes, until when, when it goes, its row; above: so many blocks over the floor it stands (0: it lies, or is under it). */
    private record Change(Cell cell, String block, int in, int until, int out, int row, int above) {
        Change(Cell cell, String block, int in, int until, int out, int row) {
            this(cell, block, in, until, out, row, 0);
        }
    }

    /** A look that lies on the ground now. rows: how high what stands of it is (0 for a look with none). leaving: it is on its way back. */
    public record Standing(String key, String word, Place place, int rows, long since, boolean leaving) { }

    private static final class Laid {
        final String key;
        final Look look;
        final Place place;
        final List<Change> changes;
        final long born;
        final int last, gone, tall;
        int rows;
        long left = -1;

        Laid(String key, Look look, Place place, List<Change> changes, int rows, long born) {
            this.key = key;
            this.look = look;
            this.place = place;
            this.changes = changes;
            this.rows = rows;
            this.born = born;
            int in = 0, out = 0, high = 0;
            for (Change c : changes) {
                in = Math.max(in, Math.max(c.in, c.until));
                out = Math.max(out, c.out);
                high = Math.max(high, c.above);
            }
            tall = high;
            last = in;
            gone = out;
        }

        boolean over(long now) {
            return left >= 0 && now >= left + gone || look.hold > 0 && now >= born + last;
        }
    }

    private final Map<String, Look> looks;
    private final Map<String, String> leaves;
    private final Map<String, Laid> laid = new LinkedHashMap<>();

    public Grounds(Map<String, Look> looks, Map<String, String> leaves) {
        this.looks = looks;
        this.leaves = leaves;
    }

    // ---- the data

    /** The looks of rpg/ground.json. */
    public static Grounds load() {
        try (InputStream in = Grounds.class.getClassLoader().getResourceAsStream("rpg/ground.json")) {
            if (in == null) throw new IllegalStateException("rpg/ground.json is not in the jar");
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            Map<String, Look> all = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("looks").entrySet()) all.put(e.getKey(), look(e.getKey(), e.getValue().getAsJsonObject()));
            Map<String, String> left = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("left").entrySet()) if (!e.getKey().equals("about")) left.put(e.getKey(), e.getValue().getAsString());
            return new Grounds(Collections.unmodifiableMap(all), Collections.unmodifiableMap(left));
        } catch (IOException e) {
            throw new IllegalStateException("cannot read rpg/ground.json", e);
        }
    }

    private static double num(JsonObject o, String key, double none) {
        return o.has(key) ? o.get(key).getAsDouble() : none;
    }

    private static List<String> names(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        if (o.has(key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(e.getAsString());
        return List.copyOf(out);
    }

    private static Look look(String word, JsonObject o) {
        List<Band> bands = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("bands")) {
            JsonObject b = e.getAsJsonObject();
            bands.add(new Band(b.get("to").getAsDouble(), num(b, "share", 1), names(b, "floor"), b.has("under") ? b.get("under").getAsString() : null,
                    (int) num(b, "high", 0), b.has("rows") && b.get("rows").getAsBoolean(), names(b, "walls")));
        }
        JsonObject over = o.has("over") ? o.getAsJsonObject("over") : new JsonObject();
        return new Look(word, o.get("shape").getAsString(), num(o, "along", 1), num(o, "across", num(o, "along", 1)), num(o, "rough", 0), (int) num(o, "grow", 40),
                (int) num(o, "fade", 40), (int) num(o, "hold", 0), (int) num(o, "rows", 0), o.has("open") && o.get("open").getAsBoolean(), o.has("body") && o.get("body").getAsBoolean(), List.copyOf(bands),
                names(over, "blocks"), num(over, "share", 0), num(over, "to", 0));
    }

    public Map<String, Look> looks() {
        return looks;
    }

    /** The look a status leaves under whoever wears it (its plate's word), or null. */
    public String left(String word) {
        return leaves.get(word);
    }

    // ---- laying it

    /**
     * Lays a look under a key; a look that already lies under that key is taken over at once. rows: how high what stands of it
     * is, for a look with rows (0: its own). feet: what stands on the arena now: the ground under a body stays at its height
     * unless the look moves bodies. False if there is no such look or no ground for it.
     */
    public boolean lay(String key, String word, Place at, int rows, long now, Lane lane, Floor floor, List<Foot> feet) {
        return lay(key, word, at, rows, 1, now, lane, floor, feet);
    }

    /**
     * ... at so large a share of its full size (1: whole). A look that grows (what is about to land) is laid again, larger, under
     * its key: what it showed already stays, and only what is new comes.
     */
    public boolean lay(String key, String word, Place at, int rows, double size, long now, Lane lane, Floor floor, List<Foot> feet) {
        Look look = looks.get(word);
        if (look == null) return false;
        Laid was = laid.get(key);
        if (size != 1) at = new Place(at.f, at.r, at.toF, at.toR, (at.along > 0 ? at.along : look.along) * size, (at.across > 0 ? at.across : look.across) * size);
        boolean grows = was != null && was.look == look && was.left < 0;
        long since = grows ? now - was.last : now;
        int high = look.rows > 0 ? rows > 0 ? rows : look.rows : 0;
        List<Change> changes = plan(look, at, high, seed(key), lane, floor, feet);
        if (changes.isEmpty()) return false;
        laid.remove(key);
        laid.put(key, new Laid(key, look, at, changes, high, since));
        return true;
    }

    /** What stands of a look goes down (or up again) to so many rows; at 0 the look goes. */
    public void rows(String key, int rows, long now) {
        Laid l = laid.get(key);
        if (l == null || l.look.rows == 0) return;
        l.rows = Math.max(0, rows);
        if (l.rows == 0) lift(key, now);
    }

    /** A look goes back the way it came: its edge first, its middle last. */
    public void lift(String key, long now) {
        Laid l = laid.get(key);
        if (l != null && l.left < 0) l.left = now;
    }

    /** Every look goes back (a fight that ends well). */
    public void liftAll(long now) {
        for (Laid l : laid.values()) if (l.left < 0) l.left = now;
    }

    /** All of it at once (a fight that is stopped). */
    public void clear() {
        laid.clear();
        down = up = -1;
        over = false;
    }

    // ---- out of a scene's way

    /** How long a row of blocks takes to sink, and to come up again, ms. */
    static final int SINKS = 50, RISES = 70;
    /** Since when what stands up from the ground is down, and since when it comes up again; -1: it is not. */
    private long down = -1, up = -1;

    /** A scene's own eye looks: what stands up from the ground goes down, the top row first. What the scene itself lays after this stands. */
    public void low(long now) {
        if (down >= 0 && up < 0) return;
        down = now;
        up = -1;
    }

    /** The fight is watched again: it comes up, the lowest row first. */
    public void high(long now) {
        if (down >= 0 && up < 0 && !over) up = now;
    }

    /** Whether the fight is over. */
    private boolean over;

    /** The last enemy has fallen, or the band has: what stands up from the ground goes down and does not come up again. */
    public void over(long now) {
        over = true;
        if (down < 0 || up >= 0) down = now;
        up = -1;
    }

    /** Whether what stands up from the ground is down now, for a scene. */
    public boolean lies(long now) {
        return down >= 0 && (up < 0 || now < up);
    }

    /** Whether so high a block of a look is out of a scene's way. */
    private boolean sunk(Laid l, int above, long now) {
        if (above == 0 || down < 0 || l.born > down) return false;
        return up < 0 ? now >= down + SINKS * (l.tall - above) : now < up + RISES * (above - 1);
    }

    // ---- what is there

    /** What lies on the ground now, in the order it was laid. */
    public List<Standing> standing(long now) {
        List<Standing> out = new ArrayList<>();
        for (Laid l : laid.values()) if (!l.over(now)) out.add(new Standing(l.key, l.look.word, l.place, l.rows, l.born, l.left >= 0));
        return out;
    }

    /** Whether any cell still changes by itself after this moment: something grows, passes or goes back. */
    public boolean moving(long now) {
        for (Laid l : laid.values()) if (now <= l.born + l.last || l.left >= 0) return true;
        return down >= 0 && now <= (up < 0 ? down : up) + 600;
    }

    /**
     * Every cell that shows something else than its own block at a moment, and what: a block's name, "" for air. "same" in a
     * look is a column's own top block, told as "=x,y,z" with that block's cell, for the world to look up.
     */
    public Map<Cell, String> at(long now) {
        Map<Cell, String> out = new LinkedHashMap<>();
        laid.values().removeIf(l -> l.over(now));
        for (Laid l : laid.values()) {
            for (Change c : l.changes) {
                if (now < l.born + c.in || c.until > 0 && now >= l.born + c.until) continue;
                if (l.left >= 0 && now >= l.left + c.out) continue;
                if (c.row > l.rows && l.look.rows > 0 || sunk(l, c.above, now)) continue;
                out.put(c.cell, c.block);
            }
        }
        return out;
    }

    // ---- a look worked out on the ground that is there

    private static List<Change> plan(Look look, Place p, int rows, long seed, Lane lane, Floor floor, List<Foot> feet) {
        boolean line = look.shape.equals("line"), cross = look.shape.equals("cross"), ring = look.shape.equals("ring"), patch = look.shape.equals("patch"), niche = look.shape.equals("niche");
        double along = p.along > 0 ? p.along : look.along, across = p.across > 0 ? p.across : look.across, edge = look.edge();
        Foot whom = null;                                           // whom a niche is built round: its wall follows that body's own box, a cell away from it
        if (niche) for (Foot o : feet) if (whom == null && o.holds(p.f, p.r, 0.05)) whom = o;
        if (niche && whom == null) whom = new Foot(p.f, p.r, Math.max(0.4, along - 1.1), Math.max(0.4, along - 1.1));
        double length = Math.hypot(p.toF - p.f, p.toR - p.r);
        double df = length > 1e-9 ? (p.toF - p.f) / length : 1, dr = length > 1e-9 ? (p.toR - p.r) / length : 0;
        // the columns it may reach: a square of the world about its middle
        double midF = line ? (p.f + p.toF) / 2 : p.f, midR = line ? (p.r + p.toR) / 2 : p.r;
        double far = 1.5 + (line ? length / 2 + across * edge : niche ? Math.max(whom.along, whom.across) + WALL + look.across * edge : ring ? along + across * edge : Math.max(along, patch ? across : along) * edge * (1 + look.rough));
        double cx = lane.x + lane.fx * midF + lane.rx * midR, cz = lane.z + lane.fz * midF + lane.rz * midR;
        List<Change> out = new ArrayList<>();
        List<double[]> when = new ArrayList<>();
        List<int[]> deep = new ArrayList<>();                       // each column that was dug: x, top, z, how deep, its band, the first of its changes
        double last = 0;
        for (int x = (int) Math.floor(cx - far); x <= (int) Math.floor(cx + far); x++) {
            for (int z = (int) Math.floor(cz - far); z <= (int) Math.floor(cz + far); z++) {
                double f = lane.f(x + 0.5, z + 0.5), r = lane.r(x + 0.5, z + 0.5);
                double a = (f - p.f) * df + (r - p.r) * dr, b = -(f - p.f) * dr + (r - p.r) * df;
                double wander = 1 + look.rough * (2 * noise(x, z, 2.4, seed) - 1);
                double q, away;                                         // how far out (1: its edge), and how far from where it starts, in blocks
                if (line) {
                    double past = Math.max(0, Math.max(-a, a - length));
                    q = Math.max(Math.abs(b), past) / (across * wander);
                    away = Math.max(0, a);
                } else if (cross) {
                    double u = Math.abs(a - b) * Math.sqrt(0.5), v = Math.abs(a + b) * Math.sqrt(0.5);
                    away = Math.hypot(a, b);
                    q = Math.max(Math.min(u, v) / (across * wander), away / along);
                } else if (ring) {
                    away = Math.hypot(f - p.f, r - p.r);
                    q = Math.abs(away - along) / (across * wander);
                } else if (niche) {
                    double u = Math.max(0, Math.abs(f - p.f) - whom.along), v = Math.max(0, Math.abs(r - p.r) - whom.across);
                    away = Math.hypot(f - p.f, r - p.r);
                    q = Math.abs(Math.pow(Math.pow(u, 4) + Math.pow(v, 4), 0.25) - WALL) / look.across;
                } else if (patch) {
                    double u = Math.abs(f - p.f) / along, v = Math.abs(r - p.r) / across;
                    away = Math.hypot(f - p.f, r - p.r);
                    q = Math.pow(Math.pow(u, 4) + Math.pow(v, 4), 0.25) / wander;
                } else {
                    away = Math.hypot(f - p.f, r - p.r);
                    q = away / (along * wander);
                }
                if (q > edge) continue;
                int top = floor.top(x, z);
                if (top == Floor.NONE) continue;
                boolean foot = false, near = false;
                for (Foot o : feet) {
                    foot |= o.holds(f, r, 0.5);
                    near |= o.holds(f, r, 0.9);
                }
                int before = out.size();
                Band band = null;
                for (int i = 0; i < look.bands.size() && band == null; i++) {
                    Band o = look.bands.get(i);
                    if (q <= o.to && chance(x, z, 11 + 7 * i, seed) < o.share) band = o;
                }
                if (foot && band != null && (band.rows || band.high > 0 || band.high < 0 && !look.body)) {
                    Band level = null;                                  // the ground under a body stays where it is: a band that is level there, or none
                    for (Band o : look.bands) if (level == null && o.high == 0 && !o.rows && q <= o.to) level = o;
                    band = level;
                }
                boolean flat = true;
                if (band != null) {
                    int high = !band.rows ? band.high > 0 && look.hold == 0 && (r > p.r + 0.3 * along && !line || hides(f, r, band.high, feet)) ? 0 : band.high : niche ? niche((f - p.f) / (whom.along + WALL), (r - p.r) / (whom.across + WALL), rows, chance(x, z, 9, seed)) : look.open && r > p.r + 0.6 ? Math.min(rows, 1) : rows;
                    while (niche && high > 0 && hides(f, r, high, feet)) high--;           // (no higher than whoever stands behind it is seen over)
                    flat = high == 0;
                    column(out, x, top, z, high, band, look, floor.plant(x, z), chance(x, z, 5, seed));
                    if (high < -1 && !band.walls.isEmpty()) deep.add(new int[]{x, top, z, -high, look.bands.indexOf(band), before});
                }
                if (flat && !near && !look.over.isEmpty() && q <= look.overTo && chance(x, z, 3, seed) < look.overShare) {
                    out.add(new Change(new Cell(x, top + 1, z), pick(look.over, chance(x, z, 4, seed)), 0, 0, 0, 0));
                }
                if (out.size() > before) {
                    last = Math.max(last, away);
                    double jitter = look.hold > 0 ? 0 : 0.8 * chance(x, z, 6, seed);
                    for (int i = before; i < out.size(); i++) when.add(new double[]{away, jitter});
                }
            }
        }
        // the walls of what was dug: what stands beside a hole below the top block, so that it is dark in there from any side
        Set<Cell> known = new HashSet<>();
        if (!deep.isEmpty()) for (Change c : out) known.add(c.cell);
        for (int[] d : deep) {
            for (int i = 1; i < d[3]; i++) {
                for (int[] side : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                    int x = d[0] + side[0], z = d[2] + side[1], beside = floor.top(x, z);
                    Cell at = new Cell(x, d[1] - i, z);
                    if (beside == Floor.NONE || beside <= at.y || !known.add(at)) continue;
                    out.add(new Change(at, pick(look.bands.get(d[4]).walls, chance(x, z, 20 + i, seed)), 45 * i, 0, 0, 0));
                    when.add(when.get(d[5]));
                }
            }
        }
        // when each comes and goes: outward from the middle, and back from the edge
        for (int i = 0; i < out.size(); i++) {
            Change c = out.get(i);
            double[] w = when.get(i);
            int in = (int) Math.round(look.grow * (w[0] + w[1])) + c.in;
            int back = (int) Math.round(look.fade * (last - w[0] + w[1])) + 1;
            out.set(i, new Change(c.cell, c.block, in, look.hold > 0 ? in + look.hold : 0, back, c.row, c.above));
        }
        return out;
    }

    /** How far a block that stands up hides the ground behind it from the fight's eye, which stands on the near side (r) and looks 33 degrees down, blocks a block of height. */
    private static final double SHADE = 1.54;

    /**
     * Whether what a move throws up there would stand before somebody's legs (Dec 24: the rim of a meteor's crater hid the front row up to the waist): then it lies level. On
     * the near side of its middle nothing is thrown up at all.
     */
    private static boolean hides(double f, double r, int high, List<Foot> feet) {
        for (Foot o : feet) {
            double behind = r - (o.r + o.across);
            if (Math.abs(f - o.f) < o.along + 0.7 && behind > -0.5 && behind < SHADE * high + 0.5) return true;
        }
        return false;
    }

    /** How far from a body's box the middle of the wall round it is, blocks: the cells next to it stay level. */
    static final double WALL = 1.0;

    /**
     * How high the wall round a body is at a place of it, -1 to 1 along and across (Dec 24: round a large one it was a half-open box with a pillar standing apart): whole
     * behind it, stepped down along its sides, a row or none before it, where the fight is watched from, so that the body stands in it as in a niche.
     */
    static int niche(double f, double r, int rows, double chance) {
        if (r > 0.3) return Math.abs(f) < 0.6 ? 0 : Math.min(rows, 1);
        if (r > -0.4) return Math.max(1, rows - 1 - (r > 0 && rows > 2 ? 1 : 0));
        return Math.max(1, rows - (chance < 0.3 ? 1 : 0));
    }

    /** How many rows what stands round a body has where nobody says it: as high behind it as it is itself, three at the least (a larva: two). */
    public static int rows(Look look, Stage.Size box) {
        return look == null || !look.shape.equals("niche") || look.rows == 0 ? 0 : (int) Math.max(box.tall() < 1 ? 2 : 3, Math.min(5, Math.round(0.95 * box.tall()) + 1));
    }

    /** The cells of one column: flat, raised by so many blocks, or sunk. */
    private static void column(List<Change> out, int x, int top, int z, int high, Band band, Look look, boolean plant, double pick) {
        String floor = pick(band.floor, pick), own = "=" + x + "," + top + "," + z;
        if (floor == null || floor.equals("same")) floor = own;
        if (high == 0 && floor.endsWith("_Half")) floor = floor.substring(0, floor.length() - 5);        // (what was to stand up lies level)
        if (high >= 1) {
            String under = band.under != null ? band.under : own;
            boolean half = floor.endsWith("_Half");
            out.add(new Change(new Cell(x, top, z), under, 0, 0, 0, 0));
            for (int i = 1; i <= high; i++) out.add(new Change(new Cell(x, top + i, z), i == high || band.rows && !half ? i == high ? floor : under : under, 45 * (i - 1), 0, 0, band.rows ? i : 0, i));
            return;
        }
        if (plant) out.add(new Change(new Cell(x, top + 1, z), "", 0, 0, 0, 0));       // what grew there is gone while this lies there
        for (int i = 0; i > high; i--) out.add(new Change(new Cell(x, top + i, z), "", 45 * -i, 0, 0, 0));
        if (high < 0 || !floor.equals(own)) out.add(new Change(new Cell(x, top + high, z), floor, high < 0 ? 45 * (-high - 1) : 0, 0, 0, 0));
    }

    private static String pick(List<String> of, double chance) {
        return of.isEmpty() ? null : of.get(Math.min(of.size() - 1, (int) (chance * of.size())));
    }

    // ---- chance that is the same for everyone who works it out

    private static long seed(String key) {
        long h = 1125899906842597L;
        for (int i = 0; i < key.length(); i++) h = 31 * h + key.charAt(i);
        return h;
    }

    private static double chance(int x, int z, int salt, long seed) {
        long n = x * 374761393L + z * 668265263L + salt * 2147483647L + seed * 1442695040888963407L;
        n = (n ^ (n >>> 13)) * 1274126177L;
        n = (n ^ (n >>> 29)) * 0x9E3779B97F4A7C15L;
        return ((n >>> 24) & 0xffffff) / (double) 0x1000000;
    }

    private static double noise(int x, int z, double cell, long seed) {
        double u = x / cell, v = z / cell;
        int i = (int) Math.floor(u), j = (int) Math.floor(v);
        double a = u - i, b = v - j;
        a = a * a * (3 - 2 * a);
        b = b * b * (3 - 2 * b);
        return (chance(i, j, 1, seed) * (1 - a) + chance(i + 1, j, 1, seed) * a) * (1 - b) + (chance(i, j + 1, 1, seed) * (1 - a) + chance(i + 1, j + 1, 1, seed) * a) * b;
    }
}
