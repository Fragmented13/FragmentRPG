package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Lie;
import dev.fragment.rpg.land.Trail;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * A camp or a place as it was drawn (tools/places, one file each under rpg/sites): which columns are its own and how they
 * lie, the game's prefabs by name, single blocks, and named spots. x is east, z south, y up, all from the stop's middle, and
 * the road runs along z = 0 from west to east. Every thing stands on a level piece of the place, whose ground block is y = 0
 * (feet at y = 1), or on whatever ground its own column gets.
 */
final class PlacePlan {
    /** The piece of a thing that stands on its own column's ground. */
    static final int OWN = Lie.FREE;

    /** One of the game's prefabs, or one of the land's roles: its ground block at (x, y, z) on a piece, turned by quarters; facing: how it faces, for a role, else ' '. */
    record Prefab(String name, int x, int y, int z, int turn, int piece) { }

    /** A box of leaves that are taken out of what was set there: {x0, y0, z0, x1, y1, z1}. */
    record Cut(int[] box, int piece) { }

    /** A kind of block and the cells it stands in, three numbers a cell; name "" clears them. turn: the game's rotation index. from, to: the nights of a land it is there (a camp's; 1 and 9 for what always stands). */
    record Blocks(String name, int turn, int[] cells, int piece, int from, int to) { }

    /** A named place: feet, which way one looks (radians, the game's), how near one must be, and the block one uses there or null. */
    record Point(double x, double y, double z, float yaw, double reach, int[] block, int piece) { }

    final String key;
    /** {west, north, east, south}. */
    final int[] box;
    /** How high the air over the place is cleared of what grew there. */
    final int sky;
    /** By column, row by row from the north: what it is (Lie) and how high it lies over its piece. */
    final byte[] parts;
    final short[] over;
    private final String[] soil;
    /** How many level pieces there are, the stop's floor among them. */
    final int pieces;
    /** Prefabs and cuts, in their order. */
    final List<Record> steps = new ArrayList<>();
    final List<Blocks> blocks = new ArrayList<>();
    final Map<String, Point> spots = new LinkedHashMap<>();

    private PlacePlan(String key, JsonObject o) {
        this.key = key;
        box = ints(o.getAsJsonArray("box"));
        sky = o.get("sky").getAsInt();
        int w = box[2] - box[0] + 1, d = box[3] - box[1] + 1, most = 0;
        parts = new byte[w * d];
        over = new short[w * d];
        soil = new String[w * d];
        Arrays.fill(parts, (byte) Lie.NOT);
        List<String> soils = strings(o.getAsJsonArray("soils"));
        String[][] rows = new String[3][];
        for (int k = 0; k < 3; k++) rows[k] = strings(o.getAsJsonArray(List.of("parts", "over", "soil").get(k))).toArray(new String[0]);
        for (String[] r : rows) if (r.length != d) throw new IllegalStateException(key + ": " + r.length + " rows for " + d);
        for (int z = 0; z < d; z++) {
            for (int x = 0; x < rows[0][z].length(); x++) most = Math.max(most, parts[z * w + x] = (byte) piece(rows[0][z].charAt(x)));
            for (int x = 0; x < rows[1][z].length(); x++) if (rows[1][z].charAt(x) != ' ') over[z * w + x] = height(rows[1][z].charAt(x));
            for (int x = 0; x < rows[2][z].length(); x++) if (rows[2][z].charAt(x) != ' ') soil[z * w + x] = soils.get(LETTERS.indexOf(rows[2][z].charAt(x)));
        }
        pieces = most + 1;
        for (JsonElement e : o.getAsJsonArray("steps")) {
            JsonArray a = e.getAsJsonArray();
            if (a.get(0).getAsString().equals("cut")) steps.add(new Cut(ints(a.get(1).getAsJsonArray()), piece(a.get(2).getAsString().charAt(0))));
            else steps.add(new Prefab(a.get(0).getAsString(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt(), a.get(4).getAsInt(), piece(a.get(5).getAsString().charAt(0))));
        }
        blocks(o.getAsJsonObject("blocks"), 1, 9);
        if (o.has("later")) for (JsonElement e : o.getAsJsonArray("later")) blocks(e.getAsJsonObject().getAsJsonObject("blocks"), e.getAsJsonObject().get("from").getAsInt(), e.getAsJsonObject().get("to").getAsInt());
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("spots").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            spots.put(e.getKey(), new Point(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), (float) Math.toRadians(a.get(3).getAsDouble()), a.get(4).getAsDouble(),
                    a.size() > 6 ? ints(a.get(6).getAsJsonArray()) : null, piece(a.get(5).getAsString().charAt(0))));
        }
    }

    private void blocks(JsonObject of, int from, int to) {
        for (Map.Entry<String, JsonElement> g : of.entrySet()) for (Map.Entry<String, JsonElement> e : g.getValue().getAsJsonObject().entrySet()) {
            int cut = e.getKey().lastIndexOf('@');                       // "@role", "@role@2" and "Name@2" have their turn behind the last one
            blocks.add(new Blocks(cut <= 0 ? e.getKey() : e.getKey().substring(0, cut), cut <= 0 ? 0 : Integer.parseInt(e.getKey().substring(cut + 1)),
                    Arrays.stream(e.getValue().getAsString().split("[ ,]")).mapToInt(Integer::parseInt).toArray(), piece(g.getKey().charAt(0)), from, to));
        }
    }

    private static final String LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

    /** ' ' is not the place's, '.' lies as the land does, '+' is filled up to the floor and never cut, '0' is the stop's own floor, 'A' and on are its other level pieces. */
    private static int piece(char c) {
        return c == ' ' ? Lie.NOT : c == '.' ? Lie.FREE : c == '+' ? Lie.FILLED : c == '0' ? 0 : c - 'A' + 1;
    }

    private static short height(char c) {
        return (short) (c >= '0' && c <= '9' ? c - '0' : c >= 'a' ? c - 'a' + 10 : -(c - 'A' + 1));
    }

    private static int[] ints(JsonArray a) {
        int[] v = new int[a.size()];
        for (int i = 0; i < v.length; i++) v[i] = a.get(i).getAsInt();
        return v;
    }

    private static List<String> strings(JsonArray a) {
        List<String> out = new ArrayList<>();
        for (JsonElement e : a) out.add(e.getAsString());
        return out;
    }

    /** So much of what stands in a place may fall to another stretch of the road (or lie beyond the land) before the small plan of sites.json is built there instead. */
    static final double MAY_LOSE = 0.08;
    private static final String GROWS = "Plant_.*|Rubble_.*|@(tuft|flower|fern|bush|rubble)|Deco_Bone_Pile";
    /** The columns that matter: those something of ours stands on, and level ground beyond the stop's own floor. */
    private boolean[] counts;

    /** Whether there is room round a stop for what is drawn: every spot of it on ground of its own, and little of the rest lost. */
    boolean fits(Trail t, int stop) {
        for (Map.Entry<String, Point> e : spots.entrySet()) {
            Point q = e.getValue();
            if (Camp.room(e.getKey())) continue;                        // a trophy more or less: what has no room stays away
            if (lost(t, stop, (int) Math.floor(q.x()), (int) Math.floor(q.z()))) return false;
            if (q.block() != null && lost(t, stop, q.block()[0], q.block()[2])) return false;
        }
        return lost(t, stop) <= MAY_LOSE;
    }

    /** How much of a place is lost at a stop, 0 to 1. */
    double lost(Trail t, int stop) {
        int w = box[2] - box[0] + 1, all = 0, lost = 0;
        if (counts == null) {
            boolean[] c = new boolean[parts.length];
            for (int k = 0; k < c.length; k++) c[k] = parts[k] > 0 || parts[k] == Lie.FILLED || parts[k] == 0 && Math.hypot(box[0] + k % w, box[1] + k / w) > Trail.HALF + 1;
            for (Blocks g : blocks) if (!g.name().isEmpty() && !g.name().matches(GROWS)) for (int k = 0; k < g.cells().length; k += 3) if (part(g.cells()[k], g.cells()[k + 2]) != Lie.NOT) c[(g.cells()[k + 2] - box[1]) * w + g.cells()[k] - box[0]] = true;
            counts = c;
        }
        for (int k = 0; k < counts.length; k++) if (counts[k]) {
            all++;
            if (lost(t, stop, box[0] + k % w, box[1] + k / w)) lost++;
        }
        return all == 0 ? 0 : lost / (double) all;
    }

    /** Whether a column of the place belongs to a road beyond the stop's floor or to another stop, or lies where the land ends. */
    private static boolean lost(Trail t, int stop, int x, int z) {
        LandMap.Spot s = t.stops.get(stop);
        int wx = s.x() + x, wz = s.z() + z;
        boolean floor = t.mark(wx, wz) == dev.fragment.rpg.land.Shaper.Plan.FLOOR;
        return t.floor(wx, wz) == LandMap.NONE || (floor ? Math.hypot(x, z) > t.half(stop) + 1 : t.open(wx, wz));
    }

    /** Whether a spot of the land is this place's own ground at a stop, or one step beside it; a road that runs through it stays a road. */
    boolean own(Trail t, int stop, double x, double z) {
        LandMap.Spot s = t.stops.get(stop);
        int wx = (int) Math.floor(x), wz = (int) Math.floor(z);
        if (t.open(wx, wz) && t.mark(wx, wz) != dev.fragment.rpg.land.Shaper.Plan.FLOOR) return false;
        for (int a = -1; a <= 1; a++) for (int c = -1; c <= 1; c++) if (part(wx + a - s.x(), wz + c - s.z()) != Lie.NOT) return true;
        return false;
    }

    /** What a column was drawn as (Lie). */
    int part(int x, int z) {
        return x < box[0] || x > box[2] || z < box[1] || z > box[3] ? Lie.NOT : parts[(z - box[1]) * (box[2] - box[0] + 1) + x - box[0]];
    }

    /** What a column is topped with, or null for the land's own. */
    String soil(int x, int z) {
        return x < box[0] || x > box[2] || z < box[1] || z > box[3] ? null : soil[(z - box[1]) * (box[2] - box[0] + 1) + x - box[0]];
    }

    private static final Map<String, PlacePlan> READ = new HashMap<>();

    /** The plan of this key, or null where none was drawn. */
    static synchronized PlacePlan get(String key) {
        if (READ.containsKey(key)) return READ.get(key);
        PlacePlan p = null;
        try (InputStream in = PlacePlan.class.getResourceAsStream("/rpg/sites/" + key + ".json")) {
            if (in != null) p = new PlacePlan(key, JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (Exception e) {
            throw new IllegalStateException("rpg/sites/" + key + ".json cannot be read", e);
        }
        READ.put(key, p);
        return p;
    }

    /** Turned off by hand (/rpg check, or a build that must do without them): every stop is dressed from sites.json then, as before. */
    static volatile boolean off = Boolean.getBoolean("fragment.rpg.plainsites");

    /** What was drawn for a stop in a land: its own, or one for any land; null where nothing was. kind and id as Sites.dress has them, in small letters. */
    static PlacePlan of(String land, String kind, String id) {
        if (off || !kind.equals("camp") && !kind.equals("place")) return null;
        String k = kind.equals("camp") ? "camp" : "place." + id;
        PlacePlan p = get(k + "." + land);
        return p != null ? p : get(k);
    }
}
