package dev.fragment.rpg.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.land.LandMap;

import java.io.BufferedInputStream;
import java.io.BufferedReader;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.zip.GZIPInputStream;
import java.util.zip.GZIPOutputStream;

/**
 * A land kept in numbers: what the works, a dresser and the lights see and change without the game. One is read from a land
 * the game made and LandCheck wrote down (with the blocks' bodies and the prefabs' cells from files that are Hytale's and
 * stay out of the repository: see {@link #folder}), or grown by hand: rolling ground with trees, where a prefab is nothing.
 */
final class Kept implements Blocks, Dresser.Hands {
    final int x0, y0, z0, w, h, d;
    /** Ids by place, y first, then z, then x; and how each is turned, with FILL on every cell of a large block but its own. */
    final char[] cells;
    final byte[] turns;
    static final int FILL = 64;
    /** Where the cell of its own lies of every other cell of a large block. */
    private final Map<Integer, Integer> base = new HashMap<>();

    private final List<String> names = new ArrayList<>(List.of("", "water"));
    private final Map<String, Integer> ids = new HashMap<>(Map.of("", 0, "water", 1));
    private final List<Integer> kinds = new ArrayList<>(List.of(0, 0));
    /** A block's body: x0 y0 z0 x1 y1 z1 as it stands unturned, or null for none. */
    private final List<double[]> bodies = new ArrayList<>(Arrays.asList(null, null));

    private record Fact(boolean body, double[] box) { }

    /** cells: {x, y, z, id, turn} from its ground block. */
    private record Piece(List<int[]> cells) { }

    private final Map<String, Fact> facts;
    private final Map<String, JsonObject> pieces;
    private final Map<String, Piece> turned = new HashMap<>();

    Kept(int x0, int y0, int z0, int w, int h, int d, Map<String, Fact> facts, Map<String, JsonObject> pieces) {
        this.x0 = x0;
        this.y0 = y0;
        this.z0 = z0;
        this.w = w;
        this.h = h;
        this.d = d;
        cells = new char[w * h * d];
        turns = new byte[cells.length];
        this.facts = facts;
        this.pieces = pieces;
    }

    /** Where lands the game made are kept with the facts to build on them (blocks.txt.gz, pieces.json.gz, raw-<land>-<seed>.gz), or null: only on the machine they were made on. */
    static Path folder() {
        String f = System.getProperty("fragment.lands", System.getenv().getOrDefault("FRAGMENT_LANDS", "/home/claude/swarm-2026-12-21/land/offline"));
        Path p = Path.of(f);
        return Files.isRegularFile(p.resolve("blocks.txt.gz")) && Files.isRegularFile(p.resolve("pieces.json.gz")) ? p : null;
    }

    /** The cells of the prefabs the drawn places name, or null: Hytale's too, and kept beside the lands. */
    static Path drawn() {
        Path p = Path.of(System.getProperty("fragment.places", System.getenv().getOrDefault("FRAGMENT_PLACES", "/home/claude/swarm-2026-12-21/sites/offline"))).resolve("pieces-sites.json.gz");
        return Files.isRegularFile(p) ? p : null;
    }

    private static Map<String, Fact> facts(Path f) throws IOException {
        Map<String, Fact> out = new HashMap<>();
        try (BufferedReader r = new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(f)), StandardCharsets.UTF_8))) {
            for (String s; (s = r.readLine()) != null; ) {
                String[] c = s.split("\t", -1);
                out.put(c[0], new Fact(c[1].equals("1"), Arrays.stream(c[2].split(" ")).mapToDouble(Double::parseDouble).toArray()));
            }
        }
        ours(out);
        return out;
    }

    /** The pack's own blocks, which may be younger than the list of the game's: with a body, or nothing at all, as their files say. */
    private static void ours(Map<String, Fact> out) throws IOException {
        Path own = Path.of("assets/Server/Item/Items/FragmentRPG");
        if (!Files.isDirectory(own)) return;
        try (java.util.stream.Stream<Path> all = Files.walk(own)) {
            for (Path f : all.filter(q -> q.toString().endsWith(".json")).sorted().toList()) {
                JsonObject o = JsonParser.parseString(Files.readString(f)).getAsJsonObject();
                if (!o.has("BlockType")) continue;
                boolean body = !"Empty".equals(o.getAsJsonObject("BlockType").get("Material").getAsString());
                String name = f.getFileName().toString().replace(".json", "");
                out.putIfAbsent(name, new Fact(body, name.contains("_Bed_") ? new double[]{0.1, 0, 0, 0.9, 0.3, 1.95} : new double[]{0.1, 0, 0.1, 0.9, 1, 0.9}));
            }
        }
    }

    static Kept read(Path land, Path folder) throws IOException {
        Map<String, JsonObject> pieces = new HashMap<>();
        try (InputStreamReader r = new InputStreamReader(new GZIPInputStream(Files.newInputStream(folder.resolve("pieces.json.gz"))), StandardCharsets.UTF_8)) {
            for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(r).getAsJsonObject().entrySet()) pieces.put(e.getKey(), e.getValue().getAsJsonObject());
        }
        Path more = drawn();                                        // what the drawn places name (tools/places)
        if (more != null) try (InputStreamReader r = new InputStreamReader(new GZIPInputStream(Files.newInputStream(more)), StandardCharsets.UTF_8)) {
            for (Map.Entry<String, JsonElement> e : JsonParser.parseReader(r).getAsJsonObject().entrySet()) pieces.putIfAbsent(e.getKey(), e.getValue().getAsJsonObject());
        }
        try (DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(Files.newInputStream(land), 1 << 16), 1 << 16))) {
            int x0 = in.readInt(), y0 = in.readInt(), z0 = in.readInt(), w = in.readInt(), h = in.readInt(), d = in.readInt(), n = in.readInt();
            Kept k = new Kept(x0, y0, z0, w, h, d, facts(folder.resolve("blocks.txt.gz")), pieces);
            int[] as = new int[n + 2];
            as[1] = 1;
            for (int i = 0; i < n; i++) as[i + 2] = k.index(in.readUTF());
            byte[] row = new byte[2 * w];
            for (int i = 0; i < k.cells.length; i += w) {
                in.readFully(row);
                for (int q = 0; q < w; q++) k.cells[i + q] = (char) Math.max(0, as[(row[2 * q] & 255) << 8 | row[2 * q + 1] & 255]);
            }
            return k;
        }
    }

    /** A land by hand on given heights: earth on rock, water, a tree or a boulder wherever a column is blocked, grass between. */
    static Kept grown(LandMap m, long seed) {
        int low = Integer.MAX_VALUE, high = Integer.MIN_VALUE;
        for (short g : m.ground) if (g != LandMap.NONE) {
            low = Math.min(low, g);
            high = Math.max(high, g);
        }
        Kept k = new Kept(m.x0, low - 6, m.z0, m.w, high - low + 46, m.d, null, Map.of());
        int rock = k.index("Rock_Stone"), dirt = k.index("Soil_Dirt"), grass = k.index("Soil_Grass"), blade = k.index("Plant_Grass_Lush"), wood = k.index("Wood_Oak_Trunk"), leaf = k.index("Plant_Leaves_Oak");
        Random r = new Random(seed);
        for (int x = m.x0; x < m.x0 + m.w; x++) for (int z = m.z0; z < m.z0 + m.d; z++) {
            int y = m.y(x, z);
            if (y == LandMap.NONE) continue;
            boolean wet = m.cover(x, z) == LandMap.WATER;
            for (int q = k.y0; q <= y; q++) k.set(x, q, z, wet && q > y - 3 ? 1 : q < y - 3 ? rock : q < y ? dirt : grass, 0);
            if (!wet && r.nextInt(5) == 0) k.set(x, y + 1, z, blade, 0);
        }
        for (int x = m.x0 + 4; x < m.x0 + m.w - 4; x++) for (int z = m.z0 + 4; z < m.z0 + m.d - 4; z++) {
            if (m.cover(x, z) != LandMap.BLOCKED) continue;
            int y = m.y(x, z), tall = 5 + r.nextInt(9);
            for (int q = -1; q <= tall; q++) k.set(x, y + q, z, wood, 0);                 // its root stands in the ground
            for (int a = -3; a <= 3; a++) for (int c = -3; c <= 3; c++) for (int q = -2; q <= 2; q++)
                if (a * a + c * c + q * q * 2 <= 10 && k.id(x + a, y + tall + q, z + c) == 0) k.set(x + a, y + tall + q, z + c, leaf, 0);
        }
        return k;
    }

    /** The cells and turns as they are, to go back to. */
    Object[] now() {
        return new Object[]{cells.clone(), turns.clone()};
    }

    void back(Object[] was) {
        System.arraycopy(was[0], 0, cells, 0, cells.length);
        System.arraycopy(was[1], 0, turns, 0, turns.length);
    }

    /** Whether a cell is another than it was then. */
    boolean since(Object[] then, int x, int y, int z) {
        return in(x, y, z) && ((char[]) then[0])[i(x, y, z)] != cells[i(x, y, z)];
    }

    boolean in(int x, int y, int z) {
        return x >= x0 && y >= y0 && z >= z0 && x < x0 + w && y < y0 + h && z < z0 + d;
    }

    private int i(int x, int y, int z) {
        return ((y - y0) * d + z - z0) * w + x - x0;
    }

    /** A number of its own for every cell of the land. */
    int at(int x, int y, int z) {
        return i(x, y, z);
    }

    // ---- reading

    @Override
    public int id(int x, int y, int z) {
        if (x < x0 || z < z0 || x >= x0 + w || z >= z0 + d || y < 0 || y > 319) return -1;
        if (y < y0) return index("Rock_Stone");
        int c = y >= y0 + h ? 0 : cells[i(x, y, z)];
        return c == 1 ? 0 : c;
    }

    @Override
    public int turn(int x, int y, int z) {
        return in(x, y, z) ? turns[i(x, y, z)] & FILL - 1 : 0;
    }

    @Override
    public boolean wet(int x, int y, int z) {
        return in(x, y, z) && cells[i(x, y, z)] == 1;
    }

    @Override
    public String called(int id) {
        return id < 0 ? "" : names.get(id);
    }

    @Override
    public int index(String name) {
        Integer i = ids.get(name);
        if (i != null) return i;
        Fact f = facts != null ? facts.get(name) : new Fact(byName(name), new double[]{0, 0, 0, 1, low(name) ? 0.2 : 1, 1});
        if (f == null) {
            ids.put(name, -1);
            return -1;
        }
        names.add(name);
        kinds.add(Blocks.kindOf(name, f.body));
        bodies.add(f.body ? f.box : null);
        ids.put(name, names.size() - 1);
        return names.size() - 1;
    }

    /** What has a body in a land by hand. */
    private static boolean byName(String n) {
        String s = n.startsWith("*") ? n.substring(1) : n;
        return !s.startsWith("Plant_") && !s.startsWith("Rubble_") && !s.contains("Torch") && !s.contains("Flag") && !s.contains("Glow") && !s.contains("Glint") && !s.contains("Mist") && !s.contains("Smoke") && !s.contains("Plate") && !s.contains("Sticks");
    }

    private static boolean low(String n) {
        return n.contains("_Bed") || n.contains("Sticks") || n.contains("Rail") || n.contains("Plate") || n.contains("Mug") || n.contains("Scroll") || n.contains("Fish");
    }

    @Override
    public int kind(int id) {
        return id <= 1 ? 0 : kinds.get(id);
    }

    @Override
    public int dark(int id) {
        if (id <= 1) return -1;
        String n = names.get(id), base = n.startsWith("*") && n.contains("_State_Definitions_") ? n.substring(1, n.indexOf("_State_Definitions_")) : n, off = "*" + base + "_State_Definitions_Off";
        if (facts == null ? !(n.contains("Lantern") || n.contains("Lamp") || n.contains("Torch") || n.contains("Candle") || n.startsWith("Fragment_Rpg_")) || n.contains("Pot") : !facts.containsKey(off)) return -1;
        int i = index(off);
        return i == id ? -1 : i;
    }

    /** The body of what stands in a cell, seen from that cell: {x0 y0 z0 x1 y1 z1} within it, or null. */
    double[] body(int x, int y, int z) {
        if (!in(x, y, z)) return null;
        int c = cells[i(x, y, z)], t = turns[i(x, y, z)];
        if (c <= 1 || bodies.get(c) == null) return null;
        double[] b = turn(bodies.get(c), t & 3);
        if ((t & FILL) != 0) {
            Integer own = base.get(i(x, y, z));
            if (own == null || cells[own] != c) return null;
            int ox = own % w + x0 - x, oz = own / w % d + z0 - z, oy = own / w / d + y0 - y;
            b = new double[]{b[0] + ox, b[1] + oy, b[2] + oz, b[3] + ox, b[4] + oy, b[5] + oz};
        }
        return new double[]{Math.max(0, b[0]), Math.max(0, b[1]), Math.max(0, b[2]), Math.min(1, b[3]), Math.min(1, b[4]), Math.min(1, b[5])};
    }

    /** A body turned by quarters about the middle of its own cell; each takes (x, z) to (z, -x). */
    static double[] turn(double[] b, int q) {
        double[] o = b;
        for (int k = 0; k < q; k++) o = new double[]{o[2], o[1], 1 - o[3], o[5], o[4], 1 - o[0]};
        return o;
    }

    // ---- writing

    void set(int x, int y, int z, int id, int turn) {
        if (!in(x, y, z)) return;
        int i = i(x, y, z);
        if (cells[i] > 1 && (turns[i] & FILL) == 0) fill(x, y, z, false);
        cells[i] = (char) id;
        turns[i] = (byte) (turn & 63);
        fill(x, y, z, true);
    }

    /** The other cells of a block larger than one. */
    private void fill(int x, int y, int z, boolean on) {
        int id = cells[i(x, y, z)], t = turns[i(x, y, z)];
        double[] b = id <= 1 || bodies.get(id) == null ? null : turn(bodies.get(id), t & 3);
        if (b == null || b[0] > -0.02 && b[1] > -0.02 && b[2] > -0.02 && b[3] < 1.02 && b[4] < 1.02 && b[5] < 1.02) return;
        for (int a = (int) Math.floor(b[0] + 0.02); a < b[3] - 0.02; a++) for (int c = (int) Math.floor(b[1] + 0.02); c < b[4] - 0.02; c++) for (int e = (int) Math.floor(b[2] + 0.02); e < b[5] - 0.02; e++) {
            if (a == 0 && c == 0 && e == 0 || !in(x + a, y + c, z + e)) continue;
            int i = i(x + a, y + c, z + e);
            if (on) {
                cells[i] = (char) id;
                turns[i] = (byte) (t & 3 | FILL);
                base.put(i, i(x, y, z));
            } else if (cells[i] == id && (turns[i] & FILL) != 0) {
                cells[i] = 0;
                turns[i] = 0;
            }
        }
    }

    @Override
    public void lay(Patch p) {
        p.each((x, y, z, id, turn) -> set(x, y, z, id == Patch.WATER ? 1 : id, turn));
    }

    @Override
    public void put(String prefab, int x, int y, int z, int quarters) {
        Piece p = piece(prefab, quarters);
        if (p != null) for (int[] c : p.cells) set(x + c[0], y + c[1], z + c[2], c[3], c[4]);
    }

    private Piece piece(String prefab, int quarters) {
        int q = Math.floorMod(quarters, 4);
        return turned.computeIfAbsent(prefab + "@" + q, k -> {
            JsonObject o = pieces.get(prefab);
            if (o == null) return null;
            JsonArray n = o.getAsJsonArray("n"), c = o.getAsJsonArray("c");
            List<int[]> out = new ArrayList<>();
            int low = Integer.MAX_VALUE;
            for (int i = 0; i < c.size(); i += 5) {
                String name = n.get(c.get(i + 3).getAsInt()).getAsString();
                if (!name.equals("Empty") && !name.endsWith("_Spawner_Block")) low = Math.min(low, c.get(i + 1).getAsInt());
            }
            int lift = low >= 0 ? 1 : 0;                                // as Ground.tidy
            for (int i = 0; i < c.size(); i += 5) {
                int dx = c.get(i).getAsInt(), dz = c.get(i + 2).getAsInt(), r = c.get(i + 4).getAsInt();
                String name = n.get(c.get(i + 3).getAsInt()).getAsString();
                if (name.endsWith("_Spawner_Block")) continue;
                int id = name.equals("Empty") ? 0 : index(name);
                if (id < 0) continue;
                for (int t = 0; t < q; t++) {
                    int was = dx;
                    dx = dz;
                    dz = -was;
                }
                out.add(new int[]{dx, c.get(i + 1).getAsInt() + lift, dz, id, turned(r, q)});
            }
            return new Piece(out);
        });
    }

    /** The rotation index (yaw + 4 pitch + 16 roll, in quarters) of a block of index r in a thing turned by q quarters. */
    static int turned(int r, int q) {
        if (q == 0 || r < 4) return r + q & 3;
        int[] want = by(matrix(q), matrix(r));
        for (int k = 0; k < 64; k++) if (Arrays.equals(matrix(k), want)) return k;
        return r;
    }

    private static int[] matrix(int i) {
        int[] cos = {1, 0, -1, 0}, sin = {0, 1, 0, -1};
        int cy = cos[i & 3], sy = sin[i & 3], cp = cos[i >> 2 & 3], sp = sin[i >> 2 & 3], cr = cos[i >> 4 & 3], sr = sin[i >> 4 & 3];
        return new int[]{cy * cr + sy * sp * sr, -cy * sr + sy * sp * cr, sy * cp, cp * sr, cp * cr, -sp, -sy * cr + cy * sp * sr, sy * sr + cy * sp * cr, cy * cp};
    }

    private static int[] by(int[] a, int[] b) {
        int[] o = new int[9];
        for (int r = 0; r < 3; r++) for (int c = 0; c < 3; c++) for (int k = 0; k < 3; k++) o[3 * r + c] += a[3 * r + k] * b[3 * k + c];
        return o;
    }

    @Override
    public int[][] wide(int id, int quarters) {
        double[] b = id <= 1 || bodies.get(id) == null ? null : turn(bodies.get(id), quarters & 3);
        return b == null ? new int[][]{{0, 0}} : Blocks.columns(b[0], b[2], b[3], b[5]);
    }

    @Override
    public int[][] feet(String prefab, int quarters) {
        Piece p = piece(prefab, quarters);
        Map<Long, int[]> at = new HashMap<>();
        if (p != null) for (int[] c : p.cells) if (c[1] >= 1 && c[1] <= 3 && c[3] != 0) at.put(Patch.key(c[0], 0, c[2]), new int[]{c[0], c[2]});
        return p == null ? new int[][]{{0, 0}} : at.values().toArray(new int[0][]);
    }

    @Override
    public int[][] timber(String prefab, int quarters) {
        Piece p = piece(prefab, quarters);
        return p == null ? new int[0][] : p.cells.stream().filter(c -> (kind(c[3]) & (WOOD | CROWN)) != 0).toArray(int[][]::new);
    }

    @Override
    public int[][] growth(String prefab, int quarters) {
        Piece p = piece(prefab, quarters);
        return p == null || p.cells.stream().anyMatch(c -> (kind(c[3]) & BODY) != 0) ? new int[0][] : p.cells.stream().filter(c -> c[3] != 0).toArray(int[][]::new);
    }

    @Override
    public int[][] lamps(String prefab, int quarters) {
        Piece p = piece(prefab, quarters);
        return p == null ? new int[0][] : p.cells.stream().filter(c -> dark(c[3]) >= 0).toArray(int[][]::new);
    }

    // ---- standing and walking

    /** How high what is in a cell stands up in it: 0 for nothing, 1 for a whole block. */
    double high(int x, int y, int z) {
        double[] b = body(x, y, z);
        return b == null ? 0 : b[4];
    }

    /** Whether a person can stand with the feet in this cell: something under them, nothing but low things (LOW_THING) at feet and head. */
    boolean stands(int x, int y, int z) {
        return !wet(x, y, z) && high(x, y, z) <= LOW_THING && high(x, y + 1, z) <= LOW_THING && (high(x, y - 1, z) > 0.4 || wet(x, y - 1, z) && !wet(x, y, z));
    }

    /** What is no higher than this is walked over. */
    static final double LOW_THING = 0.45;

    /** What of the land a line from one point to another meets first, {x, y, z}: bodies as they are, leaves whole. */
    int[] meets(double ax, double ay, double az, double bx, double by, double bz) {
        double[] o = {ax, ay, az}, v = {bx - ax, by - ay, bz - az};
        for (int[] c : Works.line(ax, ay, az, bx, by, bz)) {
            int k = kind(Math.max(0, id(c[0], c[1], c[2])));
            if ((k & CROWN) != 0 && (k & LOW) == 0) return c;
            double[] q = body(c[0], c[1], c[2]);
            if (q == null) continue;
            double in = 0, out = 1;
            for (int a = 0; a < 3; a++) {
                double lo = c[a] + q[a] - o[a], hi = c[a] + q[a + 3] - o[a];
                if (Math.abs(v[a]) < 1e-9) {
                    if (lo > 0 || hi < 0) out = -1;
                    continue;
                }
                in = Math.max(in, Math.min(lo / v[a], hi / v[a]));
                out = Math.min(out, Math.max(lo / v[a], hi / v[a]));
            }
            if (in <= out) return c;
        }
        return null;
    }

    // ---- written down for a picture

    /** The cells as LandCheck writes a land, with how each is turned behind them. */
    void write(Path f, List<int[]> stops, List<List<int[]>> legs) throws IOException {
        try (DataOutputStream o = new DataOutputStream(new java.io.BufferedOutputStream(new GZIPOutputStream(Files.newOutputStream(f), 1 << 16), 1 << 16))) {
            for (int v : new int[]{x0, y0, z0, w, h, d, names.size() - 2}) o.writeInt(v);
            for (String n : names.subList(2, names.size())) o.writeUTF(n);
            byte[] b = new byte[2 * cells.length];
            for (int i = 0; i < cells.length; i++) {
                b[2 * i] = (byte) (cells[i] >> 8);
                b[2 * i + 1] = (byte) cells[i];
            }
            o.write(b);
            o.writeInt(stops.size());
            for (int[] s : stops) for (int v : s) o.writeInt(v);
            for (List<int[]> l : legs) {
                o.writeInt(l.size());
                for (int[] p : l) for (int v : p) o.writeInt(v);
            }
            o.write(turns);
        }
    }
}
