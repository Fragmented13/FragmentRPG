package dev.fragment.rpg.land;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * How the ground of a drawn place lies on the land that is there. Its level pieces lie each as high as the land about them,
 * the ground between them as the land has it wherever feet can walk on that, and round it all the land comes to meet it,
 * a block in two columns at first. So no hill is dug away for a place and no hollow filled: only what it takes to walk
 * everywhere in it is moved. The first piece is the stop's own floor, which stays as it is. Plain: heights alone.
 */
public final class Lie {
    /**
     * What a column is to the place: not its own; its own and lying as the land does; filled up to the floor where the land is
     * lower and left where it is higher (something of ours stands on it, and nobody walks there); or, 0 and on, one of its
     * level pieces.
     */
    public static final int FILLED = -3, NOT = -2, FREE = -1;
    /** So many columns round it the land is brought to meet it. */
    static final int MEETS = 9;

    /** Whether something stands on a column. */
    public interface Stands {
        boolean on(int x, int z);
    }

    private final boolean[] fixed;

    /** The columns looked at: x0 to x0 + w - 1 and z0 to z0 + d - 1, in the land's measure. */
    public final int x0, z0, w, d;
    /** The height each column had and gets, LandMap.NONE where it is left alone. */
    private final int[] had, gets;
    private final byte[] part;
    /** How high each level piece lies over the stop's floor. */
    public final int[] lift;

    /**
     * box: {west, north, east, south} from the stop's middle; parts: what each of its columns is, row by row from the north;
     * over: how high a column of a level piece lies over that piece; pieces: how many there are, the floor among them;
     * others: columns something else of ours stands on already, whose ground stays as it is.
     */
    public Lie(Trail t, int stop, int[] box, byte[] parts, short[] over, int pieces, Stands others) {
        LandMap.Spot s = t.stops.get(stop);
        x0 = s.x() + box[0] - MEETS;
        z0 = s.z() + box[1] - MEETS;
        w = box[2] - box[0] + 1 + 2 * MEETS;
        d = box[3] - box[1] + 1 + 2 * MEETS;
        had = new int[w * d];
        gets = new int[w * d];
        part = new byte[w * d];
        fixed = new boolean[w * d];
        lift = new int[Math.max(1, pieces)];
        Arrays.fill(gets, LandMap.NONE);
        Arrays.fill(part, (byte) NOT);
        int inner = box[2] - box[0] + 1;
        int[] rel = new int[w * d];
        for (int k = 0; k < had.length; k++) {
            int x = x0 + k % w, z = z0 + k / w, a = k % w - MEETS, c = k / w - MEETS;
            had[k] = t.floor(x, z);
            fixed[k] = others.on(x, z);
            if (fixed[k] || had[k] == LandMap.NONE || a < 0 || c < 0 || a >= inner || c > box[3] - box[1]) continue;
            int is = parts[c * inner + a];
            if (is == NOT || is != 0 && t.open(x, z) && t.mark(x, z) != Shaper.Plan.FLOOR) continue;      // another stretch of the road stays a road
            if (is != 0 && t.mark(x, z) == Shaper.Plan.FLOOR && Math.hypot(x - s.x(), z - s.z()) > t.half(stop) + 1) continue;     // nor another stop's floor
            part[k] = (byte) (is == FREE && t.mark(x, z) == Shaper.Plan.FLOOR ? 0 : is);
            rel[k] = over[c * inner + a];
        }
        solve(t, s.y(), rel);
        meet(t);
    }

    /** The pieces' heights and those of the ground between them: near the land's, and no step over one block anywhere. */
    private void solve(Trail t, int floor, int[] rel) {
        int n = lift.length;
        int[] node = new int[had.length];
        for (int k = 0; k < had.length; k++) node[k] = part[k] <= NOT || part[k] == 0 ? -1 : part[k] > 0 ? part[k] : n++;
        Heights h = new Heights(n);
        for (int p = 0; p < lift.length; p++) {
            List<Integer> lies = new ArrayList<>();
            for (int k = 0; k < had.length; k++) if (part[k] == p) lies.add(had[k]);
            lies.sort(null);
            h.wish(p, p == 0 || lies.isEmpty() ? floor : lies.get(lies.size() / 2));
        }
        h.hold(0, floor, floor);
        for (int k = 0; k < had.length; k++) {
            if (node[k] < 0) continue;
            if (part[k] == FREE) h.wish(node[k], had[k]);
            int x = x0 + k % w, z = z0 + k / w;
            if (t.map.cover(x, z) == LandMap.WATER) h.over(node[k], had[k]);
            for (int[] o : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int a = k % w + o[0], c = k / w + o[1], j = c * w + a;
                if (a < 0 || c < 0 || a >= w || c >= d || had[j] == LandMap.NONE) continue;
                if (part[j] == NOT) {
                    if (t.map.cover(x0 + a, z0 + c) == LandMap.WATER) h.over(node[k], had[j]);
                    else if (fixed[j] || t.mark(x0 + a, z0 + c) == Shaper.Plan.FLOOR || t.mark(x0 + a, z0 + c) >= Shaper.Plan.ROAD) h.hold(node[k], had[j] - 1, had[j] + 1);
                } else if (part[j] == FILLED) {
                    continue;
                } else if (node[j] != node[k] && j > k || part[j] == 0) h.touch(node[k], part[j] == 0 ? 0 : node[j]);
            }
        }
        int[] y = h.climbing(1, 1);                                   // as steep as feet can walk: a gentler place would cost a hill
        if (y == null) y = h.gentlest();
        for (int p = 0; p < lift.length; p++) lift[p] = p == 0 ? 0 : y[p] - floor;
        for (int k = 0; k < had.length; k++) if (part[k] != NOT) gets[k] = part[k] == FILLED ? Math.max(had[k], floor) : part[k] == FREE ? y[node[k]] : floor + lift[part[k]] + rel[k];
    }

    /** The land round the place: no farther above or below the nearest column of it than a slope one can walk; water, roads and other floors stay. */
    private void meet(Trail t) {
        for (int k = 0; k < had.length; k++) {
            int x = k % w, z = k / w;
            if (part[k] != NOT || fixed[k] || had[k] == LandMap.NONE || t.map.cover(x0 + x, z0 + z) == LandMap.WATER || t.open(x0 + x, z0 + z) || t.mark(x0 + x, z0 + z) == Shaper.Plan.FLOOR) continue;
            double best = MEETS + 0.01;
            int to = 0, wet = LandMap.NONE;
            for (int c = Math.max(0, z - MEETS); c <= Math.min(d - 1, z + MEETS); c++) for (int a = Math.max(0, x - MEETS); a <= Math.min(w - 1, x + MEETS); a++) {
                double far = Math.hypot(a - x, c - z);
                if (far <= 1 && t.map.cover(x0 + a, z0 + c) == LandMap.WATER && had[c * w + a] != LandMap.NONE) wet = Math.max(wet, had[c * w + a]);
                if (part[c * w + a] == NOT || far >= best) continue;
                best = far;
                to = gets[c * w + a];
            }
            if (best > MEETS) continue;
            int may = Shaper.lift(best), y = Math.max(wet, Math.max(to - may, Math.min(to + may, had[k])));
            if (y != had[k]) gets[k] = y;
        }
    }

    private int at(int x, int z) {
        return x < x0 || z < z0 || x >= x0 + w || z >= z0 + d ? -1 : (z - z0) * w + x - x0;
    }

    /** What a column of the land is to the place. */
    public int part(int x, int z) {
        int k = at(x, z);
        return k < 0 ? NOT : part[k];
    }

    /** The height a column gets, LandMap.NONE where nothing is done to it. */
    public int gets(int x, int z) {
        int k = at(x, z);
        return k < 0 ? LandMap.NONE : gets[k];
    }

    /** The height it had. */
    public int had(int x, int z) {
        int k = at(x, z);
        return k < 0 ? LandMap.NONE : had[k];
    }
}
