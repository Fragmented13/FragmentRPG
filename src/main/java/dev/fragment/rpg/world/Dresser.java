package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Noise;
import dev.fragment.rpg.land.Shaper;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;
import org.joml.Vector3i;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Builds a plan of rpg/sites.json at a place of the land, in the land's own dress, and knows afterwards where everything
 * is. Every clearing lies the same way (Trail): the road comes in from the west and leaves by the east, so ahead is east
 * and right is south. The work is a queue of small steps, for whoever does it to share out over the ticks. Plain (Blocks).
 */
final class Dresser {
    /** What a dresser has done to the land, in this order; the world's side keeps what was there before. */
    interface Hands {
        void lay(Patch cells);

        /** Sets a prefab of the game's down with its ground block there, turned by quarters. */
        void put(String prefab, int x, int y, int z, int quarters);
    }

    /** The four winds a thing can face, in the order a quarter turn takes them (a prefab's +z is the south). */
    static final String WINDS = "SENW";

    private final Blocks b;
    private final Hands hands;
    private final Trail t;
    private final Lands.Def def;
    /** The middle's column and the y feet stand at. */
    private final int cx, cz, cy;
    private final long salt;
    /** Whether lamps are set down lit. */
    private final boolean lit;
    /** Where one stands to look for what is raised here (Works.sight), or null. */
    private double[] eye;

    /** The columns something stands on; the dressers of one stop share them (beside). */
    private Set<Long> taken = new HashSet<>();
    private final Map<String, int[]> blocks = new LinkedHashMap<>();
    private final Map<String, SitePlans.Step> used = new HashMap<>();
    /** Every lamp that was set down. */
    final List<Lights.Switch> lamps = new ArrayList<>();
    final ArrayDeque<Runnable> work = new ArrayDeque<>();
    private Patch cells = new Patch();
    /** Where the head of what was raised here is, or null. */
    private double[] top;
    /** 1, or -1 where what a plan puts to the north stands to the south, and the other way round. */
    private int side = 1;
    /** And so many blocks farther on along the road. */
    private int nudge;
    private static final int[] NUDGES = {0, 2, -2, 4, -4};
    /** The floors this plan laid itself, where they are not the land's: by column the y of the ground block. */
    private final Map<Long, Integer> floors = new HashMap<>();

    Dresser(Blocks b, Hands hands, Trail t, Lands.Def def, int cx, int cy, int cz, long salt, boolean lit) {
        this.b = b;
        this.hands = hands;
        this.t = t;
        this.def = def;
        this.cx = cx;
        this.cy = cy;
        this.cz = cz;
        this.salt = salt;
        this.lit = lit;
    }

    /** A line of sight that is to stay open: from where one looks to what is there once it was raised. */
    private double[] from;
    private java.util.function.Supplier<double[]> to;

    /** Nothing this plan sets down stands in the line from an eye to what another one raises. */
    Dresser open(double[] from, java.util.function.Supplier<double[]> to) {
        this.from = from;
        this.to = to;
        return this;
    }

    private boolean inLine(int[][] feet, int x, int z) {
        double[] e = to == null ? null : to.get();
        if (e == null) return false;
        double dx = e[0] - from[0], dz = e[2] - from[2], len = Math.max(1e-6, Math.hypot(dx, dz));
        for (int[] f : feet) {
            double px = x + f[0] + 0.5 - from[0], pz = z + f[1] + 0.5 - from[2], along = (px * dx + pz * dz) / len;
            if (along > 0 && Math.abs(px * dz - pz * dx) / len < 1.3 && (e[1] - from[1]) * along / len < 4) return true;
        }
        return false;
    }

    /** What another one of the same stop sets down is left standing, and the other way round. */
    Dresser beside(Dresser other) {
        taken = other.taken;
        return this;
    }

    /** What is raised here should be seen from there. */
    Dresser seen(double[] eye) {
        this.eye = eye;
        return this;
    }

    double[] top() {
        return top;
    }

    /** The yaw that looks along (dx, dz). */
    static float yaw(double dx, double dz) {
        return (float) Math.atan2(-dx, -dz);
    }

    // ---- where things are

    /** Whether the way here goes south and not east: a mouth's plan is turned with it. */
    private boolean south;

    /** The plan of a mouth whose way goes south. */
    Dresser south() {
        south = true;
        return this;
    }

    private SitePlans.Step turned(SitePlans.Step s) {
        String winds = "ESWN";
        double[] use = s.use() == null || s.what().equals("scatter") ? s.use() : new double[]{s.use()[1], -s.use()[0]};
        return new SitePlans.Step(s.what(), s.of(), Math.min(s.a(), s.a2()), Math.min(-s.r(), -s.r2()), Math.max(s.a(), s.a2()), Math.max(-s.r(), -s.r2()), s.up(), s.high(), winds.charAt((winds.indexOf(s.face()) + 1) % 4), s.id(), use, s.over(), s.level(), s.n(), s.as());
    }

    private int x(double a) {
        return cx + nudge + (int) Math.round(a);
    }

    private int z(double right) {
        return cz + side * (int) Math.round(right);
    }

    /** The y of the ground block of a column: as this plan laid it, or as it is once the road's earthworks are done. */
    private int ground(int x, int z) {
        Integer own = floors.get(col(x, z));
        return own != null ? own : t.floor(x, z);
    }

    private static long col(int x, int z) {
        return ((long) x << 32) ^ (z & 0xffffffffL);
    }

    private double chance(int x, int z, int n) {
        return Noise.cell(salt + n * 104729L, x, z);
    }

    /** What a plan names, as it is in this land and turned as it should stand. */
    private record Thing(String name, int turn) {
        boolean prefab() {
            return name.contains("/");
        }
    }

    /**
     * "@role" is one of the land's things of that role ("@role.2" its third), "a|b" one of several, anything else itself;
     * "@N" at the end says which way it faces (else face does), a digit how its block is turned. Null for nothing.
     */
    private Thing thing(String what, char face, int x, int z) {
        String[] any = what.split("\\|");
        String s = any.length == 1 ? any[0] : any[(int) (chance(x, z, 3) * any.length)];
        int cut = s.lastIndexOf('@');
        Integer turn = null;
        if (cut > 0) {
            char c = s.charAt(cut + 1);
            if (Character.isDigit(c)) turn = c - '0';
            else face = c;
            s = s.substring(0, cut);
        }
        if (s.startsWith("@")) {
            int dot = s.indexOf('.');
            List<String> list = def.dress().get(dot < 0 ? s.substring(1) : s.substring(1, dot));
            if (list == null || list.isEmpty()) {
                Quiet.note("the land " + def.key() + " has no " + s);
                return null;
            }
            s = dot < 0 ? list.get((int) (chance(x, z, 7) * list.size())) : list.get(Integer.parseInt(s.substring(dot + 1)) % list.size());
        }
        if (s.isEmpty()) return null;
        char front = 'S';
        cut = s.lastIndexOf('@');
        if (cut > 0) {
            char c = s.charAt(cut + 1);
            if (Character.isDigit(c)) turn = c - '0';
            else front = c;
            s = s.substring(0, cut);
        }
        return new Thing(s, turn != null ? turn : Math.floorMod(WINDS.indexOf(face) - WINDS.indexOf(front), 4));
    }

    /** A single block of a plan into the cells that are gathered. */
    private void lay(String what, int x, int y, int z, char face) {
        if (what.equals("water")) {                             // in a basin of its own: a build holds it on every side
            cells.water(x, y, z);
            return;
        }
        Thing h = thing(what, face, x, z + y * 31);
        if (h != null && !h.prefab()) set(h.name(), x, y, z, h.turn());
    }

    /** One block by its name; a lamp is remembered, "lit>dark" one of two blocks. quarters: 0 to 3 faces it south, east, north or west; 4 and 5 lay a trunk along z or x. */
    private void set(String name, int x, int y, int z, int quarters) {
        int pair = name.indexOf('>'), id = b.index(pair < 0 ? name : name.substring(0, pair));
        if (id < 0) return;
        int off = pair < 0 ? b.dark(id) : pair == name.length() - 1 ? 0 : b.index(name.substring(pair + 1));
        if (off >= 0) lamps.add(new Lights.Switch(x, y, z, id, off, quarters));
        cells.set(x, y, z, off >= 0 && !lit ? off : id, quarters);
        if ((b.kind(id) & (Blocks.WOOD | Blocks.CROWN)) != 0) mine(x, y, z);
    }

    /** One of the game's prefabs, after whatever was gathered; its lamps are remembered. */
    private void prefab(Thing h, int x, int y, int z) {
        int[][] growth = b.growth(h.name(), h.turn());
        if (growth.length > 0) {
            grow(growth, x, y, z);
            return;
        }
        for (int[] c : b.timber(h.name(), h.turn())) mine(x + c[0], y + c[1], z + c[2]);
        flushNow();
        hands.put(h.name(), x, y, z, h.turn());
        bare(b.feet(h.name(), h.turn()), x, z);
        for (int[] l : b.lamps(h.name(), h.turn())) {
            Lights.Switch s = new Lights.Switch(x + l[0], y + l[1], z + l[2], l[3], b.dark(l[3]), l[4]);
            lamps.add(s);
            if (!lit) cells.set(s.x(), s.y(), s.z(), s.off(), s.turn());
        }
    }

    /** The cells of what was set down which a tree could be made of (Trail.ours). */
    final List<Long> mine = new ArrayList<>();

    private void mine(int x, int y, int z) {
        long k = Patch.key(x, y, z);
        t.ours(k, true);
        mine.add(k);
    }

    /** A bush or a ring of mushrooms, cell by cell: it goes up and down a slope with the ground, not into it, and no piece of it is set that would hang in the air. */
    private void grow(int[][] growth, int x, int y, int z) {
        boolean lies = y == ground(x, z);
        Map<Long, int[]> at = new LinkedHashMap<>();
        ArrayDeque<long[]> open = new ArrayDeque<>();
        for (int[] c : growth) {
            int px = x + c[0], pz = z + c[2], g = lies ? ground(px, pz) : y;
            if (g == LandMap.NONE || Math.abs(g - y) > 3 || (b.kind(Math.max(0, b.id(px, g + c[1], pz))) & Blocks.BODY) != 0) continue;
            at.put(Patch.key(px, g + c[1], pz), c);
            if ((b.kind(Math.max(0, b.id(px, g + c[1] - 1, pz))) & Blocks.BODY) != 0) open.add(new long[]{px, g + c[1], pz});
        }
        while (!open.isEmpty()) {
            long[] p = open.poll();
            int[] c = at.remove(Patch.key((int) p[0], (int) p[1], (int) p[2]));
            if (c == null) continue;
            cells.set((int) p[0], (int) p[1], (int) p[2], c[3], c[4]);
            for (int[] d : Works.SIDES) open.add(new long[]{p[0] + d[0], p[1] + d[1], p[2] + d[2]});
        }
    }

    /** What a prefab brought of its own ground is taken off a road and the strip beside it again. */
    private void bare(int[][] feet, int x, int z) {
        int x0 = 0, x1 = 0, z0 = 0, z1 = 0;
        for (int[] f : feet) {
            x0 = Math.min(x0, f[0]);
            x1 = Math.max(x1, f[0]);
            z0 = Math.min(z0, f[1]);
            z1 = Math.max(z1, f[1]);
        }
        for (int cx = x + x0 - 3; cx <= x + x1 + 3; cx++) for (int cz = z + z0 - 3; cz <= z + z1 + 3; cz++) {
            if (!t.open(cx, cz) || t.floor(cx, cz) == LandMap.NONE) continue;
            for (int y = t.floor(cx, cz) + 1; y <= t.floor(cx, cz) + 3; y++) if ((b.kind(Math.max(0, b.id(cx, y, cz))) & Blocks.SOIL) != 0) cells.set(cx, y, cz, 0, 0);
        }
    }

    // ---- the steps

    void queue(SitePlans.Plan p) {
        if (p == null) return;
        // where somebody will stand nothing is strewn and no water runs
        for (List<SitePlans.Place> l : p.places().values()) for (SitePlans.Place q : l) keep(q.r(), q.a());
        if (p.stand() != null) keep(p.stand().r(), p.stand().a());
        for (SitePlans.Step s : p.steps()) if (s.id() != null && s.use() != null) keep(s.use()[0], s.use()[1]);
        for (SitePlans.Step s : p.steps()) queue(south ? turned(s) : s);
        if (p.steps().stream().anyMatch(s -> s.what().equals("shot"))) work.add(this::mown);
    }

    private void keep(double right, double ahead) {
        taken.add(col(x(Math.floor(ahead + 0.5)), z(Math.floor(right + 0.5))));
        kept.add(col(x(Math.floor(ahead + 0.5)), z(Math.floor(right + 0.5))));
    }

    /** The columns somebody will stand on. */
    private final Set<Long> kept = new HashSet<>();

    private boolean onSomebody(int[][] feet, int x, int z) {
        for (int[] f : feet) if (kept.contains(col(x + f[0], z + f[1]))) return true;
        return false;
    }

    private void queue(SitePlans.Step s) {
        work.add(() -> {
            switch (s.what()) {
                case "put" -> put(s);
                case "mound" -> mound(s);
                case "carve" -> carve(s);
                case "water" -> water(s);
                case "ground" -> soil(s);
                case "scatter" -> scatter(s);
                case "open" -> open(s);
                case "raise" -> raise(s);
                case "sight" -> sight(s);
                case "shot" -> shot();
                case "block" -> block(s);
                case "crossing" -> crossing();
                default -> Quiet.note("a step that is not known: " + s.what());
            }
        });
    }

    /** What single blocks were gathered goes into the land, before a step that must see it and at the end. */
    void flush() {
        work.add(this::flushNow);
    }

    // ---- for a drawn place (Drawn), which has steps of its own

    /** The same at once. */
    void now() {
        flushNow();
    }

    /** Nothing else of this stop is strewn on this column. */
    void take(int x, int z) {
        taken.add(col(x, z));
    }

    /** Whether something of this stop stands on this column. */
    boolean taken(int x, int z) {
        return taken.contains(col(x, z));
    }

    /** One of the game's prefabs, or the land's own for a role, with its ground block there. turn: quarters; a role's thing has its front to the south at 0. */
    void prefab(String name, int turn, int x, int y, int z) {
        Thing h = name.startsWith("@") ? thing(name, WINDS.charAt(turn & 3), x, z) : new Thing(name, turn);
        if (h == null) return;
        if (h.prefab()) prefab(h, x, y, z);
        else set(h.name(), x, y + 1, z, h.turn());
    }

    /** One block, "" to clear a cell, "water" for water. A role's block faces the wind its turn says. */
    void block(String name, int x, int y, int z, int turn) {
        if (name.isEmpty()) cells.set(x, y, z, 0, 0);
        else if (name.equals("water")) cells.water(x, y, z);
        else if (name.startsWith("@")) lay(turn > 3 ? name + "@" + turn : name, x, y, z, WINDS.charAt(turn & 3));
        else set(name, x, y, z, turn);
    }

    /** The id of the land's own block for a role, -1 for none. */
    int role(String name) {
        Thing h = thing(name, 'S', cx, cz);
        return h == null || h.prefab() ? -1 : b.index(h.name());
    }

    private void flushNow() {
        if (cells.isEmpty()) return;
        Patch p = cells;
        cells = new Patch();
        hands.lay(p);
    }

    private void put(SitePlans.Step s) {
        int x = x(s.a()), z = z(s.r());
        Thing h = thing(s.of(), s.face(), x, z);
        if (h == null) return;
        boolean built = h.name().startsWith("#");
        int[][] feet = feet(h);
        if (!s.over()) {                                    // off the road and out of the line, straight away from it
            int step = south ? (x >= cx ? 1 : -1) : z >= cz ? 1 : -1, tries = 0;
            boolean stands = s.up() > 0 || built || h.prefab() && b.growth(h.name(), h.turn()).length == 0 || !h.prefab() && (b.kind(Math.max(0, b.index(h.name().split(">")[0]))) & Blocks.LOW) == 0;      // what lies on another goes where that goes
            boolean large = h.prefab() && feet.length > 1;                            // a tent's poles are not where somebody will stand
            while ((onRoad(feet, x, z, stands) || inLine(feet, x, z) || large && onSomebody(feet, x, z)) && ++tries <= 6) {
                if (south) x += step;
                else z += step;
            }
            if (tries > 6) return;
        }
        if (built) {
            build(h.name().substring(1), x, z, s);
            return;
        }
        int y = s.level() ? cy - 1 : ground(x, z);
        if (y == LandMap.NONE) return;
        if (h.prefab()) prefab(h, x, y + s.up(), z);
        else set(h.name(), x, y + 1 + s.up(), z, h.turn());
        for (int[] f : feet) taken.add(col(x + f[0], z + f[1]));
        if (s.id() != null) {
            blocks.put(s.id(), new int[]{x, y + 1 + s.up(), z});
            used.put(s.id(), s);
        }
    }

    /** Lays a build across the middle one of a fork's ways, as near to where they part as it lies clear of the others; what of it would still lie on one of those is left out. */
    private void block(SitePlans.Step s) {
        SitePlans.Build d = SitePlans.build(s.of().substring(1));
        int leg = -1;
        for (int i = 0; i < t.legs.size(); i++) if (t.way(i, 1) != null && t.parting(i)[0] == cx && t.parting(i)[2] == cz) leg = i;
        if (d == null || leg < 0) return;
        Set<Long> others = new HashSet<>();
        for (int road = 1; t.way(leg, road) != null; road++) for (int[] q : t.way(leg, road).way()) for (int dx = -4; dx <= 4; dx++) for (int dz = -4; dz <= 4; dz++) others.add(col(q[0] + dx, q[1] + dz));
        List<int[]> way = t.way(leg, 0).way(), cells = cells(d);
        int best = -1, least = Integer.MAX_VALUE;
        for (int k = 1; k < way.size() - 1; k++) {
            int[] p = way.get(k);
            if (p[0] < cx + Trail.PARTING + 1 || p[0] > cx + 26 || way.get(k + 1)[0] == way.get(k - 1)[0]) continue;         // it lies from north to south, so the way must go on east there
            int n = 0;
            for (int[] c : cells) if (others.contains(col(p[0] + c[0], p[1] + c[1]))) n++;
            if (n >= least) continue;
            least = n;
            best = k;
        }
        if (best < 0) return;
        int[] p = way.get(best);
        Patch kept = this.cells;
        this.cells = new Patch();
        draw(d, s.of(), p[0], t.floor(p[0], p[1]) + d.low(), p[1]);
        this.cells.each((x, y, z, id, turn) -> {
            if (!others.contains(col(x, z))) kept.set(x, y, z, id, turn);
        });
        this.cells = kept;
    }

    // ---- the frame over a fork's ways

    /** Where the frame stands: so many columns beyond the middle of the parting, or a little on or back where one of its posts would stand in a way; its posts so far to either side, its beam so much farther, and the signs over the ways to the left and right. */
    private static final int[] FRAME_AT = {12, 13, 11, 14, 10};
    /** Where a post may stand between two signs, from the middle way outward; and past the last sign, where the land leaves no room between the ways. */
    private static final int[] FRAME_POSTS = {5, 4, 6, 3, 10, 11, 12, 13, 14};
    private static final int FRAME_BEAM = 11, FRAME_SIGN = 8;
    /** The beam lies so high over the highest ground under it that a sign hangs clear of every head; and never more than this over the parting's own ground. */
    private static final int FRAME_OVER = 7, FRAME_MOST = 12;

    /** The frame of the fork whose ways part at {x, ground y, z}: {the column its posts stand in, the y of its beam, how far to the north its left post stands, how far to the south its right one}; 0 for a post there is no room for. */
    static int[] frame(Trail t, int[] parting) {
        int[] best = null;
        int least = Integer.MAX_VALUE;
        for (int k = 0; k < FRAME_AT.length; k++) {
            int x = parting[0] + FRAME_AT[k], cost = k;
            int[] at = new int[2];
            for (int side = 0; side < 2; side++) {
                int j = 0;
                while (j < FRAME_POSTS.length && t.open(x, parting[2] + (side == 0 ? -FRAME_POSTS[j] : FRAME_POSTS[j]))) j++;
                at[side] = j < FRAME_POSTS.length ? FRAME_POSTS[j] : 0;
                cost += 3 * j;
            }
            if (cost >= least) continue;
            least = cost;
            best = new int[]{x, 0, at[0], at[1]};
        }
        int high = parting[1];
        for (int z = parting[2] - FRAME_SIGN - 1; z <= parting[2] + FRAME_SIGN + 1; z++) if (t.floor(best[0], z) != LandMap.NONE) high = Math.max(high, t.floor(best[0], z));
        best[1] = Math.min(high + FRAME_OVER, parting[1] + FRAME_MOST);
        return best;
    }

    /** Two posts and a long beam over all the ways of the fork here, lamps along it: the first thing one sees of a fork, whatever way the land lies behind it. */
    private void crossing() {
        flushNow();
        int[] f = frame(t, new int[]{cx, cy - 1, cz});
        int x = f[0], top = f[1];
        Patch room = Works.open(b, t, cx - 2, x + 1, cz - FRAME_BEAM - 2, cz + FRAME_BEAM + 2, top + 3);
        if (!room.isEmpty()) hands.lay(room);
        for (int side = -1; side <= 1; side += 2) {
            int far = f[side < 0 ? 2 : 3];
            if (far > 0) {
                int z = cz + side * far, foot = ground(x, z);
                if (foot == LandMap.NONE) foot = cy - 1;
                for (int y = foot + 1; y < top; y++) lay(y == foot + 1 ? "@brick" : "@bark", x, y, z, 'S');
                for (int k = -1; k <= 1; k += 2) if (Math.abs(far + k) <= FRAME_BEAM) lay("@bark@4", x, top - 1, z + k, 'S');        // a shoulder to either side of it carries the beam
                lay("@lantern", x, top + 1, z, 'S');
                taken.add(col(x, z));
            }
            for (int z : new int[]{cz + side * (far > 0 ? far : 5), cz + side * (FRAME_BEAM + 1)}) {            // and a lamp low down on either side of every way, so that the ground of it is seen by night
                int g = ground(x - 1, z);
                if (g == LandMap.NONE || t.open(x - 1, z) || !taken.add(col(x - 1, z))) continue;
                lay("@lantern", x - 1, g + 1, z, 'S');
            }
            for (int z : new int[]{cz + side * FRAME_BEAM, cz + side * 3}) {                                      // the others hang low between the signs, where their light reaches the ground
                if (Math.abs(Math.abs(z - cz) - far) <= 1) continue;
                lay("Deco_Rope", x, top - 1, z, 'S');
                lay("Deco_Rope", x, top - 2, z, 'S');
                lay("@hang", x, top - 3, z, 'S');
            }
        }
        for (int z = cz - Math.max(FRAME_BEAM, f[2]); z <= cz + Math.max(FRAME_BEAM, f[3]); z++) lay("@bark@4", x, top, z, 'S');
        flushNow();
    }

    /** A post beside the way here with an arm over it, and on the arm the sign of what waits beyond: read from all over the clearing before. */
    void post(String sign) {
        work.add(() -> {
            for (int side : new int[]{1, -1}) for (int aside = Shaper.WIDE + 2; aside <= Shaper.WIDE + 4; aside++) {
                int z = cz + side * aside, foot = ground(cx, z);
                if (foot == LandMap.NONE || Math.abs(foot - cy + 1) > 3 || t.open(cx, z) || inLine(new int[][]{{0, 0}}, cx, z) || taken.contains(col(cx, z))) continue;
                int y = Math.max(cy - 1, foot) + FRAME_OVER;
                Patch room = Works.open(b, t, cx - 3, cx + 1, Math.min(z, cz) - 1, Math.max(z, cz) + 1, y + 2);
                if (!room.isEmpty()) hands.lay(room);
                for (int u = foot + 1; u < y; u++) lay(u == foot + 1 ? "@brick" : "@bark", cx, u, z, 'S');
                for (int k = 0; k <= aside; k++) lay("@bark@4", cx, y, z - side * k, 'S');
                lay("@bark@4", cx, y - 1, z - side, 'S');
                lay("@lantern", cx, y + 1, z, 'S');
                lay("@hang", cx, y - 1, z - side * aside, 'S');
                set(sign, cx, y - 1, z - side * (aside - 2), 3);
                taken.add(col(cx, z));
                flushNow();
                return;
            }
        });
    }

    /** Where the last sign was hung: the middle of its lower edge, for the word under it; null while none was. */
    double[] hung;

    /** Hangs a way's sign on the frame of its fork, over where it goes off: one looks at it coming in from the west. The narrow way, off to the south, has a post of its own. */
    void hang(String sign, int[] parting, int road) {
        work.add(() -> {
            int[] f = frame(t, parting);
            int x = f[0], y = f[1] - 1, z = parting[2] + (road == Lights.LEFT ? -FRAME_SIGN : road == Lights.RIGHT ? FRAME_SIGN : 0);
            if (road == Lights.NARROW) {
                x = parting[0] + 4;
                z = parting[2] + Trail.PARTING + 2;
                int foot = ground(x, z);
                if (foot == LandMap.NONE) return;
                y = foot + FRAME_OVER - 1;
                for (int u = foot + 1; u <= y; u++) lay(u == foot + 1 ? "@brick" : "@bark", x, u, z, 'S');
                for (int k = 0; k <= 5; k++) lay("@bark@5", x - k, y + 1, z, 'S');
                lay("@hang", x - 5, y, z, 'S');
                x -= 3;
            }
            set(sign, x, y, z, road == Lights.NARROW ? 2 : 3);
            hung = road == Lights.NARROW ? new double[]{x + 0.5, y - 2.4, z - 0.1} : new double[]{x - 0.1, y - 2.4, z + 0.5};
            flushNow();
        });
    }

    /** The columns a thing stands on, from the one it is set on. */
    private int[][] feet(Thing h) {
        SitePlans.Build d = h.name().startsWith("#") ? SitePlans.build(h.name().substring(1)) : null;
        return d != null ? cells(d).toArray(new int[0][]) : h.prefab() ? b.feet(h.name(), h.turn()) : b.wide(b.index(h.name().split(">")[0]), h.turn());
    }

    /** Whether any of these columns lies on a road, or, for what stands there with a body, within a block of its edge. */
    private boolean onRoad(int[][] feet, int x, int z, boolean stands) {
        for (int[] f : feet) if (stands ? t.open(x + f[0], z + f[1]) : t.trodden(x + f[0], z + f[1])) return true;
        return false;
    }

    /** One of our own drawings in letters: north is up, a blank leaves the cell, "." clears it. */
    private void build(String key, int x, int z, SitePlans.Step s) {
        SitePlans.Build d = SitePlans.build(key);
        int base = ground(x, z);
        if (d == null) Quiet.note("no build named " + key + " in sites.json");
        if (d == null || base == LandMap.NONE) return;
        draw(d, key, x, base + d.low() + s.up(), z);
        if (s.id() != null) {
            blocks.put(s.id(), new int[]{x, base + 1 + s.up(), z});
            used.put(s.id(), s);
        }
    }

    /** The layers of a drawing from y up. */
    private void draw(SitePlans.Build d, String key, int x, int y, int z) {
        for (int l = 0; l < d.layers().size(); l++) {
            List<String> rows = d.layers().get(l);
            for (int row = 0; row < rows.size(); row++) {
                for (int c = 0; c < rows.get(row).length(); c++) {
                    char ch = rows.get(row).charAt(c);
                    if (ch == ' ') continue;
                    int px = x + c - d.col(), pz = z + row - d.row(), py = y + l;
                    taken.add(col(px, pz));
                    if (ch == '.') {
                        cells.set(px, py, pz, 0, 0);
                        continue;
                    }
                    String name = d.keys().get(ch);
                    if (name == null) {
                        Quiet.note("the build " + key + " has no key " + ch);
                        continue;
                    }
                    String id = null;
                    int is = name.indexOf('=');
                    if (is > 0) {
                        id = name.substring(0, is);
                        name = name.substring(is + 1);
                    }
                    lay(name, px, py, pz, 'S');
                    if (id != null) blocks.put(id, new int[]{px, py, pz});
                }
            }
        }
    }

    /**
     * Something tall that is to be seen from the stop before: three drawings of one name, its foot, its shaft as often as
     * it takes, its head. It becomes as tall as it must to be seen from the eye over the land and the wood (n to high
     * blocks up to its head), and what still stands before it is cut away.
     */
    private void raise(SitePlans.Step s) {
        SitePlans.Build foot = SitePlans.build(s.of() + ".foot"), shaft = SitePlans.build(s.of() + ".shaft"), head = SitePlans.build(s.of() + ".head");
        if (foot == null || shaft == null || head == null) {
            Quiet.note("nothing named " + s.of() + " can be raised: it needs a foot, a shaft and a head");
            return;
        }
        flushNow();
        int least = Math.max(0, (s.n() - foot.layers().size()) / shaft.layers().size()), most = Math.max(least, (s.high() - foot.layers().size()) / shaft.layers().size()), best = least, x = 0, z = 0, base = LandMap.NONE;
        List<double[]> places = new ArrayList<>();                 // {x, z, what is against it}
        for (int way = 1; way >= -1; way -= 2) for (int n : NUDGES) {
            if (way < 0 && n > 0) continue;
            side = way;
            nudge = n;
            places.add(new double[]{x(s.a()), z(s.r()), (way < 0 ? 3 : 0) + Math.abs(n)});
        }
        side = 1;
        nudge = 0;
        int near = places.size();
        double cost = Double.POSITIVE_INFINITY;
        for (int k = 0; k < places.size(); k++) {
            double[] place = places.get(k);
            int px = (int) place[0], pz = (int) place[1], step = pz >= cz ? 1 : -1;
            for (int tries = 0; tries < 6 && under(foot, px, pz); tries++) pz += step;
            int low = ground(px, pz);
            if (low != LandMap.NONE && !under(foot, px, pz)) {
                for (int dx = -1; dx <= 1; dx++) for (int dz = -1; dz <= 1; dz++) if (ground(px + dx, pz + dz) != LandMap.NONE) low = Math.min(low, ground(px + dx, pz + dz));      // its foot stands in the slope, not over it
                for (int h = least; h <= (eye == null ? least : most); h++) {
                    double c = 1.2 * h * shaft.layers().size() + place[2] + hidden(new double[]{px + 0.5, low + foot.low() + foot.layers().size() + h * shaft.layers().size() + head.layers().size() / 2.0, pz + 0.5});
                    if (c >= cost) continue;
                    cost = c;
                    best = h;
                    x = px;
                    z = pz;
                    base = low;
                }
            }
            if (k + 1 != near || cost < BLIND || eye == null) continue;            // a hill hides all of these: then it stands on that hill, over the road that goes round it
            double ex = cx + s.a() - eye[0], ez = cz + s.r() - eye[2], far = Math.hypot(ex, ez);
            for (int on = 10; on < far - 8; on += 2) places.add(new double[]{Math.floor(eye[0] + ex * on / far), Math.floor(eye[2] + ez * on / far), 10 + (far - on) / 4});
        }
        if (base == LandMap.NONE) return;
        int y = base + foot.low(), neck = y + foot.layers().size() + best * shaft.layers().size();
        top = new double[]{x + 0.5, neck + head.layers().size() / 2.0, z + 0.5};
        Patch room = Works.open(b, t, x - 3, x + 3, z - 3, z + 3, neck + head.layers().size() + 2);
        if (!room.isEmpty()) hands.lay(room);
        if (eye != null) {
            Patch lane = Works.sight(b, t, eye, top, 2, 0);
            if (!lane.isEmpty()) hands.lay(lane);
        }
        for (int[] c : cells(foot)) for (int k = ground(x + c[0], z + c[1]) + 1; k < y; k++) lay("@dirt", x + c[0], k, z + c[1], 'S');
        draw(foot, s.of() + ".foot", x, y, z);
        for (int k = 0; k < best; k++) draw(shaft, s.of() + ".shaft", x, y + foot.layers().size() + k * shaft.layers().size(), z);
        draw(head, s.of() + ".head", x, neck, z);
        flushNow();
    }

    /** What stands so high at a place of the plan is to be seen from the clearing before: a lane is cut to it. Where a rock or a wall stands in the line, the plan is built a few steps on or back, or on the other side of the road; and where that does not help either, what the step names is raised beside it, as tall as it takes. */
    private void sight(SitePlans.Step s) {
        double cost = Double.POSITIVE_INFINITY;
        int best = 1, by = 0;
        for (int way = 1; way >= -1; way -= 2) for (int n : NUDGES) {
            if (way < 0 && n > 0) continue;                      // to the south it would come before the fight's camera
            side = way;
            nudge = n;
            double[] q = point(s);
            double c = q == null ? Double.POSITIVE_INFINITY : hidden(q) + (way < 0 ? 3 : 0) + Math.abs(n);
            if (c >= cost) continue;
            cost = c;
            best = way;
            by = n;
            top = q;
        }
        side = best;
        nudge = by;
        if (top == null || eye == null) return;
        if (cost >= BLIND && !s.of().isEmpty()) {
            raise(new SitePlans.Step("raise", s.of(), s.r() - 4, s.a() + 1, 0, 0, 0, MAST, 'S', null, null, false, false, 8, null));
            side = best;
            nudge = by;
            return;
        }
        Patch lane = Works.sight(b, t, eye, top, 2, 0);
        if (!lane.isEmpty()) hands.lay(lane);
    }

    /** What a cell of ground, rock or wall in a line of sight costs; and how high a mast may be that is raised where nothing lower shows. */
    private static final int BLIND = 60, MAST = 28;

    private double[] point(SitePlans.Step s) {
        int x = x(s.a()), z = z(s.r()), y = ground(x, z);
        return y == LandMap.NONE ? null : new double[]{x + 0.5, y + 1 + s.high(), z + 0.5};
    }

    /** What it would take to see a point from the eye: 60 for every cell of ground, rock or wall in the line, 6 for wood, 1 for leaves. */
    private double hidden(double[] to) {
        double c = 0;
        if (eye != null) for (int[] q : Works.line(eye[0], eye[1], eye[2], to[0], to[1], to[2])) {
            if (Math.hypot(q[0] + 0.5 - to[0], q[2] + 0.5 - to[2]) < 4 || !Works.blind(b, q[0], q[1], q[2])) continue;
            int what = b.kind(b.id(q[0], q[1], q[2]));
            c += (what & (Blocks.WOOD | Blocks.CROWN)) == 0 ? BLIND : (what & Blocks.WOOD) != 0 ? 6 : 1;
        }
        return c;
    }

    /**
     * How a fight is seen (stage.json, camera.columns): from the south, looking at a point over the middle of the floor,
     * from an eye that backs off along one line the more room the bodies take. {right, ahead, up} of that point and of
     * the eye from it; the farthest it goes (1.46 times was the most of 2,199 formations of Dec 22, and a fall takes a
     * little more); and the room the bodies stand in round the clearing's middle: so far right, so far ahead, so high. The
     * band stands within 6 blocks of a fight's middle and the enemies' last rank up to 11 (four ghouls, an archer behind two
     * wolves), so that middle lies MIDDLE ahead of the clearing's: then all of it is on level ground.
     */
    static final double[] SHOT_AT = {0, 0, 0.7}, SHOT_FROM = {10.65, -1.2, 6.92}, SEATS = {5.5, 9, 3.2};
    static final double SHOT_BACK = 1.7, MIDDLE = -2.5;

    /** Nothing grown stands between the eye and the bodies of a fight, however far the eye goes: trees in the way are felled, leaves taken. */
    private void shot() {
        flushNow();
        double er = SHOT_AT[0] + SHOT_FROM[0] * SHOT_BACK, ea = MIDDLE + SHOT_AT[1] + SHOT_FROM[1] * SHOT_BACK, eu = SHOT_AT[2] + SHOT_FROM[2] * SHOT_BACK;
        Patch out = new Patch();
        for (int x = cx - 11; x <= cx + 11; x++) for (int z = cz - 7; z <= cz + (int) er + 3; z++) for (int y = cy; y <= cy + (int) eu + 3; y++) {
            int id = b.id(x, y, z);
            if (id <= 0 || t.ours(Patch.key(x, y, z)) || out.holds(x, y, z) || !wedge(z - cz, x - cx, y + 0.5 - cy, er, ea, eu)) continue;
            int k = b.kind(id);
            if ((k & Blocks.WOOD) != 0) Works.fell(b, t, out, x, y, z);
            else if ((k & Blocks.CROWN) != 0 || (k & (Blocks.PLANT | Blocks.LOW)) == Blocks.PLANT && y > ground(x, z) + 1) out.clear(x, y, z);
        }
        Works.loose(b, t, out);
        if (!out.isEmpty()) hands.lay(out);
    }

    /** The floor a fight stands on and what lies before it from the eye: {from, to} right and ahead of the clearing's middle. */
    static final int[] MOWN = {-7, 9, -11, 11};

    /**
     * Where a fight stands the grass is short: in the golden land of 0.9.0 it reached the goblins' chests, and whoever was shown from near stood behind
     * blades (his game, Dec 25). Last of all, so that what the dress strewed is cut as well: tall grass becomes the same grass short, flowers and ferns go.
     */
    private void mown() {
        flushNow();
        Patch out = new Patch();
        for (int x = cx + MOWN[2]; x <= cx + MOWN[3]; x++) for (int z = cz + MOWN[0]; z <= cz + MOWN[1]; z++) {
            int g = ground(x, z);
            if (g == LandMap.NONE) continue;
            for (int y = g + 1; y <= g + 3; y++) {
                int id = b.id(x, y, z);
                if (id <= 0 || !tall(b.called(id))) continue;
                int low = y > g + 1 ? -1 : b.index(b.called(id).replace("_Tall", "") + "_Short");
                if (low > 0) out.set(x, y, z, low, b.turn(x, y, z));
                else out.clear(x, y, z);
            }
        }
        if (!out.isEmpty()) hands.lay(out);
    }

    /** Growth that would hide a foot. */
    static boolean tall(String name) {
        return (Blocks.kindOf(name, false) & Blocks.LOW) != 0 && !name.endsWith("_Short") && !name.startsWith("Plant_Moss");
    }

    /** Whether a point lies between the eye and the room the bodies stand in (a block's width to spare), or in that room, or close about the eye. */
    private static boolean wedge(double r, double a, double u, double er, double ea, double eu) {
        if (Math.sqrt((r - er) * (r - er) + (a - ea) * (a - ea) + (u - eu) * (u - eu)) < 2.5) return true;
        double[] lo = {-SEATS[0] - 0.7, -SEATS[1] - 0.7, 0}, hi = {SEATS[0] + 0.7, SEATS[1] + 0.7, SEATS[2] + 0.7}, e = {er, ea, eu}, p = {r - er, a - ea, u - eu};
        double in = 0, out = Double.POSITIVE_INFINITY;                 // the ray from the eye through the point: where it is in that room
        for (int k = 0; k < 3; k++) {
            if (Math.abs(p[k]) < 1e-9) {
                if (e[k] < lo[k] || e[k] > hi[k]) return false;
                continue;
            }
            double q = (lo[k] - e[k]) / p[k], w = (hi[k] - e[k]) / p[k];
            in = Math.max(in, Math.min(q, w));
            out = Math.min(out, Math.max(q, w));
        }
        return in <= out && out >= 1;
    }

    /** The columns a drawing's lowest layer covers, {dx, dz}. */
    private static List<int[]> cells(SitePlans.Build d) {
        List<int[]> out = new ArrayList<>();
        List<String> rows = d.layers().getFirst();
        for (int row = 0; row < rows.size(); row++) for (int c = 0; c < rows.get(row).length(); c++) if (rows.get(row).charAt(c) != ' ') out.add(new int[]{c - d.col(), row - d.row()});
        return out;
    }

    private boolean under(SitePlans.Build d, int x, int z) {
        for (int[] c : cells(d)) if (t.open(x + c[0], z + c[1])) return true;
        return false;
    }

    /** A hill of rock with the land's own turf on it: use gives how far it reaches right and ahead, high its top. */
    private void mound(SitePlans.Step s) {
        double rr = s.use()[0], ra = s.use()[1];
        for (int x = x(s.a() - ra); x <= x(s.a() + ra); x++) {
            for (int z = z(s.r() - rr); z <= z(s.r() + rr); z++) {
                double dx = (x - cx - s.a()) / ra, dz = (z - cz - s.r()) / rr, d = dx * dx + dz * dz;
                int y = ground(x, z);
                if (d >= 1 || y == LandMap.NONE || !s.over() && t.open(x, z)) continue;
                int top = cy - 1 + (int) Math.round(s.high() * Math.pow(1 - d, 0.55) - 1.1 * Noise.hills(salt, x, z, 4));
                if (top <= y) continue;
                for (int k = y; k < top; k++) lay(s.of(), x, k, z, 'S');
                lay(s.as() == null ? s.of() : s.as(), x, top, z, 'S');
                if (s.as() != null && chance(x, z, 11) < 0.4) lay("@tuft", x, top + 1, z, 'S');
                taken.add(col(x, z));
                floors.put(col(x, z), top);
            }
        }
    }

    /** Clears a box of cells, from up to high blocks over the floor; as: what its floor is laid with. */
    private void carve(SitePlans.Step s) {
        for (int x = x(s.a()); x <= x(s.a2()); x++) {
            for (int z = z(s.r()); z <= z(s.r2()); z++) {
                for (int k = 0; k < s.high(); k++) cells.set(x, cy + s.up() + k, z, 0, 0);
                if (s.as() == null) continue;
                lay(s.as(), x, cy + s.up() - 1, z, 'S');
                floors.put(col(x, z), cy + s.up() - 1);
            }
        }
    }

    /** Lays the ground of a box with something, n columns in a hundred (0: all); what grew low there goes, so that nothing lies hidden in tall grass. */
    private void soil(SitePlans.Step s) {
        for (int x = x(s.a()); x <= x(s.a2()); x++) {
            for (int z = z(s.r()); z <= z(s.r2()); z++) {
                int y = ground(x, z);
                if (y == LandMap.NONE || s.n() > 0 && chance(x, z, 13) * 100 >= s.n()) continue;
                lay(s.of(), x, y, z, 'S');
                for (int k = 1; k <= 2; k++) {
                    int id = b.id(x, y + k, z);
                    if (id > 0 && (b.kind(id) & (Blocks.LOW | Blocks.PLANT)) != 0 && (b.kind(id) & Blocks.WOOD) == 0) cells.set(x, y + k, z, 0, 0);
                }
            }
        }
    }

    /** A runnel of still water let into the ground, a block deep, wherever its banks hold it. as: what grows or lies on its banks. */
    private void water(SitePlans.Step s) {
        Set<Long> wet = new HashSet<>();
        for (int x = x(s.a()); x <= x(s.a2()); x++) {
            double mid = s.r() + (s.r2() - s.r()) / 2 + 1.6 * (Noise.hills(salt, x, 3, 6) - 0.5) * 2, half = (s.r2() - s.r()) / 2;
            for (int z = z(s.r() - 2); z <= z(s.r2() + 2); z++) {
                if (Math.abs(z - cz - mid) > half || ground(x, z) != cy - 1 || t.trodden(x, z) || taken.contains(col(x, z))) continue;
                if (ground(x + 1, z) < cy - 1 || ground(x - 1, z) < cy - 1 || ground(x, z + 1) < cy - 1 || ground(x, z - 1) < cy - 1) continue;
                wet.add(col(x, z));
            }
        }
        for (long k : wet) {
            int x = (int) (k >> 32), z = (int) k;
            cells.set(x, cy, z, 0, 0);
            cells.water(x, cy - 1, z);
            lay("@bed", x, cy - 2, z, 'S');
            taken.add(col(x, z));
            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
                int bx = x + d[0], bz = z + d[1];
                if (s.as() == null || wet.contains(col(bx, bz)) || t.trodden(bx, bz) || chance(bx, bz, 17) > 0.3 || !taken.add(col(bx, bz))) continue;
                lay(s.as(), bx, ground(bx, bz) + 1, bz, WINDS.charAt((int) (chance(bx, bz, 19) * 4)));
            }
        }
    }

    /** Sets n small things about by chance, between two distances from the place (use), off the road and clear of what stands there; high: only as far south as this. */
    private void scatter(SitePlans.Step s) {
        int set = 0;
        for (int k = 0; k < s.n() * 8 && set < s.n(); k++) {
            double turn = Noise.cell(salt + 31, k, s.of().length()) * 2 * Math.PI, far = s.use()[0] + (s.use()[1] - s.use()[0]) * Math.sqrt(Noise.cell(salt + 37, k, s.of().length()));
            int x = x(s.a() + Math.cos(turn) * far), z = z(s.r() + Math.sin(turn) * far), y = ground(x, z);
            if (y == LandMap.NONE || s.high() != 0 && z - cz > s.high() || t.trodden(x, z) || t.map.cover(x, z) == LandMap.WATER) continue;
            Thing h = thing(s.of(), WINDS.charAt(k % 4), x, z);
            int[][] feet = h != null && h.prefab() ? b.feet(h.name(), h.turn()) : new int[][]{{0, 0}};
            if (h == null || onRoad(feet, x, z, h.prefab())) continue;
            boolean free = true;
            for (int[] f : feet) if (taken.contains(col(x + f[0], z + f[1]))) free = false;
            if (!free) continue;
            for (int[] f : feet) taken.add(col(x + f[0], z + f[1]));
            set++;
            if (h.prefab()) prefab(h, x, y, z);
            else set(h.name(), x, y + 1, z, h.turn());
        }
    }

    /** Fells what stands in a box up to high blocks over the floor: nothing between the eye and the fight, open sky over a camp. */
    private void open(SitePlans.Step s) {
        flushNow();
        Patch air = Works.open(b, t, x(s.a()), x(s.a2()), z(s.r()), z(s.r2()), cy + s.high());
        if (!air.isEmpty()) hands.lay(air);
    }

    // ---- the way to a clearing

    /** Lamps along the ways to a camp stand low and on both sides, so many blocks apart and so far from the middle. */
    private static final int CAMP_EVERY = 6, CAMP_ASIDE = 5;

    /**
     * The lamps along the way to clearing i and what shuts it, set down dark and shut, and told to the lights: tall lamps
     * now on one side and now on the other; to a camp low ones on both. Gives how many lamps.
     */
    int way(Lights lights, int i) {
        boolean camp = Trail.CAMPS.contains(i);
        int leg = i - 1, n = 0;
        for (int road = 0; t.way(leg, road) != null; road++) {
            int k = i + road;
            List<String> of = def.dress().get(camp ? "waylamp" : "roadlamp");
            for (int[] p : t.beside(leg, road, camp ? CAMP_EVERY : def.lampEvery(), (camp ? CAMP_ASIDE : def.lampAside()) - Shaper.WIDE + Trail.wide(road), camp)) {
                if (road > 0 && nearer(leg, road, p[0], p[1])) continue;
                Thing h = new Thing(of.get(k++ % of.size()), p[2] == 1 ? 1 : p[2] == -1 ? 3 : p[3] == 1 ? 0 : 2);
                int x = p[0], z = p[1], y = t.floor(x, z), tries = 0;
                int[][] feet = feet(h);
                while (onRoad(feet, x, z, true) && ++tries <= 3) {                 // its arms and its foot stay off the strip beside the road too
                    x -= p[2];
                    z -= p[3];
                }
                if (tries > 3 || t.floor(x, z) == LandMap.NONE || tries > 0 && (Math.abs(t.floor(x, z) - y) > 1 || t.blocked(x, z) || t.mark(x, z) == Shaper.Plan.FLOOR)) continue;
                y = t.floor(x, z);
                int from = lamps.size();
                if (h.prefab()) prefab(h, x, y, z);
                else if (h.name().startsWith("#")) draw(SitePlans.build(h.name().substring(1)), h.name(), x, y + 1, z);
                else set(h.name(), x, y + 1, z, h.turn());
                for (Lights.Switch l : lamps.subList(from, lamps.size())) lights.way(i, road, l);
                n++;
            }
            if (t.way(leg, 1) != null) shut(lights, i, road, road == 0 ? t.half(leg) + Trail.GATE + 2 * Trail.PARTING + 2 : Trail.PARTING + 2);
        }
        shut(lights, i, Lights.ALL, t.half(leg) + 2);
        flushNow();
        return n;
    }

    /** Whether another way of the same fork, or its trunk, is as near to a column: its own lamps stand there. */
    private boolean nearer(int leg, int road, int x, int z) {
        for (int other = 0; other < road; other++) for (int[] q : t.way(leg, other).way()) if (Math.hypot(q[0] - x, q[1] - z) < 6) return true;
        return false;
    }

    /** Growth without a body across a way at its k-th column and the next, and mist in it. */
    private void shut(Lights lights, int i, int road, int k) {
        List<int[]> way = t.way(i - 1, Math.max(0, road)).way();
        if (k + 3 >= way.size()) return;
        for (int n = 0; n < 2; n++) {
            int[] a = way.get(k + n - 1), c = way.get(k + n + 1), p = way.get(k + n);
            double dx = c[0] - a[0], dz = c[1] - a[1], len = Math.max(1e-6, Math.hypot(dx, dz));
            for (int s = -4; s <= 4; s++) {
                int x = (int) Math.round(p[0] - dz / len * s), z = (int) Math.round(p[1] + dx / len * s), y = t.floor(x, z);
                if (y == LandMap.NONE || !taken.add(col(x, z))) continue;
                Thing h = thing(n == 1 && Math.abs(s) == 2 ? "@mist" : "@bramble", WINDS.charAt((s + 4) % 4), x, z);
                int id = h == null ? -1 : b.index(h.name()), was = Math.max(0, b.id(x, y + 1, z));
                if (id < 0 || (b.kind(was) & Blocks.BODY) != 0) continue;
                cells.set(x, y + 1, z, id, h.turn());
                lights.shut(i, road, new Lights.Switch(x, y + 1, z, id, was, 0));
            }
        }
    }

    // ---- what it says

    private Vector3d feet(double right, double ahead, int up) {
        int x = x(Math.floor(ahead + 0.5)), z = z(Math.floor(right + 0.5)), y = ground(x, z);
        return new Vector3d(cx + 0.5 + ahead, (y == LandMap.NONE ? cy - 1 : y) + 1 + up, cz + 0.5 + right);
    }

    private Spot spot(String id, SitePlans.Place p) {
        Vector3d at = feet(p.r(), p.a(), p.up());
        double yaw = p.at() != null ? yaw(p.at()[1] - p.a(), p.at()[0] - p.r()) : p.yaw() != null ? p.yaw() : 0;
        return new Spot(id, at, (float) yaw, 2.5, null);
    }

    /** The spot of a block with a name: one stands where the plan says, or a step from it towards the middle, and looks at it. */
    private Spot spot(String id, String name) {
        int[] c = blocks.get(name);
        SitePlans.Step s = used.get(name);
        double right = c[2] - cz, ahead = c[0] - cx, len = Math.max(1, Math.hypot(right, ahead));
        double ur = s != null && s.use() != null ? s.use()[0] : right - right / len * 1.4, ua = s != null && s.use() != null ? s.use()[1] : ahead - ahead / len * 1.4;
        Vector3d at = feet(ur, ua, 0);
        return new Spot(id, at, yaw(c[0] + 0.5 - at.x, c[2] + 0.5 - at.z), 2.6, new Vector3i(c[0], c[1], c[2]));
    }

    /** So many columns beyond the middle of the parting the ways of a fork have come apart: there each has its mouth. */
    static final int MOUTH = Trail.PARTING + 5;

    /** The mouth of way n of the fork here: where its road runs clear of the others, as it lies. */
    private Spot mouth(int n, int of, Spot drawn) {
        int[] roads = Lights.roads(of);
        for (int leg = 0; n < roads.length && leg < t.legs.size(); leg++) {
            if (t.way(leg, roads[n]) == null || t.way(leg, 1) == null || t.parting(leg)[0] != cx || t.parting(leg)[2] != cz) continue;
            boolean narrow = roads[n] == Lights.NARROW;
            for (int[] q : t.way(leg, roads[n]).way()) if (narrow ? q[1] >= cz + MOUTH : q[0] >= cx + MOUTH) return new Spot(drawn.id(), new Vector3d(q[0] + 0.5, t.floor(q[0], q[1]) + 1, q[1] + 0.5), drawn.yaw(), drawn.reach(), drawn.block());
        }
        return drawn;
    }

    /** Where everything of these plans is, once the work is done. foes: one entry a body, its width first. */
    Site site(String kind, String id, List<SitePlans.Plan> plans, List<double[]> foes) {
        Map<String, Spot> things = new LinkedHashMap<>(), stations = new LinkedHashMap<>();
        List<Spot> seats = new ArrayList<>(), ways = new ArrayList<>(), all = new ArrayList<>();
        SitePlans.Place stand = null;
        for (SitePlans.Plan p : plans) {
            if (p == null) continue;
            if (p.stand() != null) stand = p.stand();
            for (Map.Entry<String, List<SitePlans.Place>> e : p.places().entrySet()) {
                String k = e.getKey();
                int n = 0;
                for (SitePlans.Place q : e.getValue()) {
                    if (k.equals("foe")) all.add(spot("foe" + n++, q));
                    else if (k.equals("seat")) seats.add(spot("seat" + n++, q));
                    else if (k.equals("way")) ways.add(spot("way" + n++, q));
                    else if (k.startsWith("station:")) stations.put(k.substring(8), spot(k.substring(8), q));
                    else if (k.startsWith("thing:")) things.put(k.substring(6), spot(k.substring(6), q));
                    else things.put(k + ":" + ++n, spot(k + ":" + n, q));
                }
            }
        }
        for (String k : blocks.keySet()) {
            if (k.startsWith("station:")) stations.put(k.substring(8), spot(k.substring(8), k));
            else if (k.startsWith("thing:")) things.put(k.substring(6), spot(k.substring(6), k));
        }
        if (kind.equals("fork")) for (int n = 0; n < ways.size(); n++) ways.set(n, mouth(n, ways.size(), ways.get(n)));
        // the widest body gets the first place, which has the most room
        Integer[] order = new Integer[foes.size()];
        for (int k = 0; k < order.length; k++) order[k] = k;
        Arrays.sort(order, (p, q) -> Double.compare(foes.get(q)[0], foes.get(p)[0]));
        Spot[] wait = new Spot[foes.size()];
        for (int k = 0; k < order.length; k++) {
            Spot s = k < all.size() ? all.get(k) : new Spot("foe" + k, feet(-3 + k, 5, 0), (float) (Math.PI / 2), 2.5, null);
            wait[order[k]] = new Spot("foe" + order[k], s.at(), s.yaw(), s.reach(), null);
        }
        Vector3d at = stand == null ? feet(0, -4, 0) : feet(stand.r(), stand.a(), stand.up());
        float face = stand == null || stand.yaw() == null ? (float) (-Math.PI / 2) : stand.yaw().floatValue();
        return new Site(kind, id, at, face, List.of(wait), things, stations, seats, ways, new Vector3d(cx + 0.5 + MIDDLE, cy, cz + 0.5), (float) (-Math.PI / 2));
    }
}
