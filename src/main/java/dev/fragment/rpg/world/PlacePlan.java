package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * A camp or a place as it was drawn (tools/places, one file each under rpg/sites): its own ground as heights and soils, the
 * game's prefabs by name, single blocks, and named spots. x is east, z south, y up; block (0, 0, 0) is the ground block
 * in the clearing's middle, so feet stand at y = 1 on level ground; the road runs along z = 0 from west to east.
 */
final class PlacePlan {
    /** What a column has when it is not the place's own. */
    static final short NONE = Short.MIN_VALUE;

    /** One of the game's prefabs, its ground block at (x, y, z), turned by quarters. cut: boxes {x0, y0, z0, x1, y1, z1} in which its leaves are left out. */
    record Prefab(String name, int x, int y, int z, int turn, List<int[]> cut) { }

    /** A kind of block and the cells it stands in, three numbers a cell; name "" clears them. turn: the game's rotation index. */
    record Blocks(String name, int turn, int[] cells) { }

    /** A named place: feet, which way one looks (radians, the game's), how near one must be, and the block one uses there or null. */
    record Point(double x, double y, double z, float yaw, double reach, int[] block) { }

    final String key;
    final int west, north, east, south;
    /** Columns over which the ground eases into the land; how high the air over the place is cleared. */
    final int ease, sky;
    private final short[] ground;
    private final String[] soil;
    final List<Prefab> prefabs = new ArrayList<>();
    final List<Blocks> blocks = new ArrayList<>();
    final Map<String, Point> spots = new LinkedHashMap<>();
    /** By spot: where the camera stands while a thing is asked about (x, y, z) and what it looks at (x, y, z). */
    final Map<String, double[]> shots = new LinkedHashMap<>();

    private PlacePlan(String key, JsonObject o) {
        this.key = key;
        JsonArray b = o.getAsJsonArray("box");
        west = b.get(0).getAsInt();
        north = b.get(1).getAsInt();
        east = b.get(2).getAsInt();
        south = b.get(3).getAsInt();
        ease = o.get("ease").getAsInt();
        sky = o.get("sky").getAsInt();
        int w = east - west + 1, d = south - north + 1;
        ground = new short[w * d];
        soil = new String[w * d];
        java.util.Arrays.fill(ground, NONE);
        List<String> soils = strings(o.getAsJsonArray("soils"));
        JsonArray g = o.getAsJsonArray("ground"), s = o.getAsJsonArray("soil");
        if (g.size() != d || s.size() != d) throw new IllegalStateException(key + ": " + g.size() + " rows of ground for " + d);
        for (int z = 0; z < d; z++) {
            String rg = g.get(z).getAsString(), rs = s.get(z).getAsString();
            for (int x = 0; x < rg.length(); x++) if (rg.charAt(x) != ' ') ground[z * w + x] = height(rg.charAt(x));
            for (int x = 0; x < rs.length(); x++) if (rs.charAt(x) != ' ') soil[z * w + x] = soils.get(LETTERS.indexOf(rs.charAt(x)));
        }
        for (JsonElement e : o.getAsJsonArray("prefabs")) {
            JsonArray a = e.getAsJsonArray();
            List<int[]> cut = new ArrayList<>();
            if (a.size() > 5) for (JsonElement c : a.get(5).getAsJsonArray()) cut.add(ints(c.getAsJsonArray()));
            prefabs.add(new Prefab(a.get(0).getAsString(), a.get(1).getAsInt(), a.get(2).getAsInt(), a.get(3).getAsInt(), a.get(4).getAsInt(), cut));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("blocks").entrySet()) {
            String[] n = e.getKey().split("@"), cells = e.getValue().getAsString().split("[ ,]");
            int[] c = new int[cells.length];
            for (int i = 0; i < c.length; i++) c[i] = Integer.parseInt(cells[i]);
            blocks.add(new Blocks(n[0], n.length > 1 ? Integer.parseInt(n[1]) : 0, c));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("spots").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            spots.put(e.getKey(), new Point(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble(), (float) Math.toRadians(a.get(3).getAsDouble()), a.get(4).getAsDouble(),
                    a.size() > 5 ? ints(a.get(5).getAsJsonArray()) : null));
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("shots").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            double[] v = new double[6];
            for (int i = 0; i < 6; i++) v[i] = a.get(i).getAsDouble();
            shots.put(e.getKey(), v);
        }
    }

    private static final String LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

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

    /** How high the ground of a column lies over the clearing's floor, or NONE where the column is the land's. */
    short ground(int x, int z) {
        return x < west || x > east || z < north || z > south ? NONE : ground[(z - north) * (east - west + 1) + x - west];
    }

    /** What a column is topped with, or null for the land's own. */
    String soil(int x, int z) {
        return x < west || x > east || z < north || z > south ? null : soil[(z - north) * (east - west + 1) + x - west];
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
}
