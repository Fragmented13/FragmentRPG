package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Lands;
import dev.fragment.rpg.land.Shaper;
import dev.fragment.rpg.land.Trail;
import dev.fragment.rpg.stage.Stage;
import org.joml.Vector3d;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Every clearing of a land with every kind of stop on it, built on paper by the game's own steps (Paper): each spot can be
 * stood on and walked to, the stop is seen from the one before it, and a fight's camera sees its seats. Lands by hand
 * always; the ones the game made where they are kept (Kept.folder), which is only where they were made.
 */
class LandOnPaperTest {
    /** Lands by hand by their number, and up to three kept ones (all of them with -Dfragment.lands.all). */
    static Stream<String> lands() {
        List<String> kept = Paper.kept();
        if (System.getProperty("fragment.lands.all") == null) kept = kept.stream().filter(n -> List.of("woods-21", "steppe-22", "stones-21").contains(n)).toList();
        return Stream.concat(Stream.of("by hand 3", "by hand 5"), kept.stream());
    }

    static Paper land(String name) {
        if (!name.startsWith("by hand")) return Paper.of(name);
        return byHand(Long.parseLong(name.substring(8)), "woods");
    }

    /** A land by hand in the dress of one of the game's. None of the game's own prefabs stand in it. */
    static Paper byHand(long seed, String dress) {
        return Paper.make("by hand " + seed, Kept.grown(Lands.wooded(896, 224, seed), seed), dev.fragment.rpg.world.Lands.get(dress), seed);
    }

    /** Every plan that makes a stop, thirteen at a time: kind, id, what the enemies are at. */
    static List<List<String[]>> rounds() {
        List<String[]> all = new ArrayList<>();
        String[] doing = {"eating", "asleep", "sharpening", "watching", "waiting"};
        for (int k = 0; k < 6; k++) all.add(new String[]{"fight", null, doing[k % 5]});
        for (String d : new String[]{"asleep", "watching"}) all.add(new String[]{"elite", null, d});
        for (String e : List.of("mini", "boss", "trader", "shrine", "camp")) all.add(new String[]{e, null, null});
        for (String k : SitePlans.keys()) {
            if (k.startsWith("place.")) all.add(new String[]{"place", k.substring(6), "asleep"});
            if (k.startsWith("event.")) all.add(new String[]{"event", k.substring(6), null});
        }
        List<List<String[]>> out = new ArrayList<>();
        for (int k = 0; k < all.size(); k += 13) out.add(all.subList(k, Math.min(all.size(), k + 13)));
        return out;
    }

    private static final List<double[]> FOES = List.of(new double[]{1.4}, new double[]{0.9}, new double[]{0.8}, new double[]{0.8});

    /** What is wrong with a stop, in words. */
    static List<String> faults(Paper p, int i) {
        List<String> out = new ArrayList<>();
        Site s = p.sites.get(i);
        String what = i + " " + p.kinds.get(i) + ": ";
        LandMap.Spot m = p.t.stops.get(i);
        int[] in = i == 0 ? new int[]{m.x() - 6, m.z()} : p.t.entry(i);
        Map<Long, Integer> walked = p.walk(in[0], p.t.floor(in[0], in[1]) + 1, in[1], 60);
        if (walked.isEmpty()) out.add(what + "nobody can stand where one comes in, at " + in[0] + " " + in[1]);
        if (i < p.t.legs.size()) {
            int[] o = p.t.mouth(i);
            if (!walked.containsKey(Patch.key(o[0], p.t.floor(o[0], o[1]) + 1, o[1]))) out.add(what + "the way out is not reached");
        }
        Map<String, Spot> all = new LinkedHashMap<>();
        for (Spot f : s.foes()) all.put(f.id(), f);
        for (Spot f : s.seats()) all.put(f.id(), f);
        all.putAll(s.things());
        all.putAll(s.stations());
        for (Map.Entry<String, Spot> e : all.entrySet()) {
            Vector3d at = e.getValue().at();
            int x = (int) Math.floor(at.x), y = (int) Math.floor(at.y + 0.01), z = (int) Math.floor(at.z);
            if (e.getKey().startsWith("bed:")) continue;                    // one lies on it (DrawnTest has the drawn camps' beds)
            String where = what + e.getKey() + " at " + (z - m.z()) + " " + (x - m.x()) + (y - m.y() - 1 == 0 ? "" : " up " + (y - m.y() - 1));
            if (!p.b.stands(x, y, z)) out.add(where + (p.b.high(x, y - 1, z) <= 0.4 ? " has no ground under it" : " stands in " + (p.b.high(x, y, z) > Kept.LOW_THING ? p.b.called(p.b.id(x, y, z)) : p.b.called(p.b.id(x, y + 1, z)) + " at head height")));
            else if (y - m.y() - 1 <= 1 && !walked.containsKey(Patch.key(x, y, z))) out.add(where + " cannot be walked to");
        }
        if (i > 0 && !Trail.FORKS.contains(i)) {                       // at a fork the mouths say what waits
            double[] eye = Standing.eye(p.t, i), top = p.tops.get(i);
            if (top == null) {
                out.add(what + "nothing of it shows from the stop before");
            } else {
                int[] c = p.b.meets(eye[0], eye[1], eye[2], top[0], top[1], top[2]);
                if (c != null && Math.hypot(c[0] + 0.5 - top[0], c[2] + 0.5 - top[2]) > (p.b.since(p.bare, c[0], c[1], c[2]) && Math.hypot(c[0] - m.x(), c[2] - m.z()) < p.t.half(i) + 12 ? 20 : 4)) out.add(what + "hidden from the stop before by " + p.b.called(p.b.id(c[0], c[1], c[2])) + " " + Math.round(Math.hypot(c[0] - eye[0], c[2] - eye[2])) + " blocks from the eye");
            }
        }
        if (List.of("fight", "elite", "mini", "boss", "place").contains(p.kinds.get(i).split(" ")[0])) out.addAll(shot(p, i, s, what));
        if (List.of("fight", "elite", "mini", "boss").contains(p.kinds.get(i).split(" ")[0])) out.addAll(high(p, i, what));
        return out;
    }

    /** Tall growth on the floor a fight stands on: it hides feet, and whoever is shown from near stands behind it (his game, Dec 25). */
    private static List<String> high(Paper p, int i, String what) {
        List<String> out = new ArrayList<>();
        LandMap.Spot m = p.t.stops.get(i);
        for (int x = m.x() + Dresser.MOWN[2]; x <= m.x() + Dresser.MOWN[3]; x++) for (int z = m.z() + Dresser.MOWN[0]; z <= m.z() + Dresser.MOWN[1]; z++) {
            int g = p.t.floor(x, z);
            if (g == LandMap.NONE) continue;
            for (int y = g + 1; y <= g + 2; y++) {
                String n = p.b.called(Math.max(0, p.b.id(x, y, z)));
                if (Dresser.tall(n) && out.size() < 3) out.add(what + n + " stands on the fight's floor at " + (x - m.x()) + " " + (z - m.z()));
            }
        }
        return out;
    }

    /** What stands between the camera of a fight here and the bodies in its seats: formations small and large, laid as Stage lays them. */
    private static List<String> shot(Paper p, int i, Site site, String what) {
        List<String> out = new ArrayList<>();
        LandMap.Spot m = p.t.stops.get(i);
        double x = site.fightAt().x, y = site.fightAt().y, z = site.fightAt().z;
        for (Stage.Columns c : FIGHTS) {
            double[] e = c.shot().eye();
            for (Stage.Seat s : c.seats()) for (double up : new double[]{0.35, 0.9}) {
                double sx = x + s.f(), sz = z + s.r(), sy = y + up * s.size().tall();
                int[] h = p.b.meets(x + e[0], y + e[2], z + e[1], sx, sy, sz);
                if (h == null) continue;
                out.add(what + "the fight's eye does not see the seat at " + Math.round(s.r()) + " " + Math.round(s.f()) + " for " + p.b.called(p.b.id(h[0], h[1], h[2])) + " at " + (h[2] - m.z()) + " " + (h[0] - m.x()) + " up " + (h[1] - m.y() - 1));
                break;
            }
        }
        return out;
    }

    private static final List<Stage.Columns> FIGHTS = fights();

    private static List<Stage.Columns> fights() {
        Look look = Look.load();
        List<Stage.Columns> out = new ArrayList<>();
        for (List<String> foes : List.of(List.of("Trork Warrior", "Trork Warrior", "Trork Doctor Witch"), List.of("Wolf", "Wolf", "Skeleton Archer"), List.of("Ghoul", "Ghoul", "Ghoul", "Ghoul"), List.of("Aberrant Brute", "Ghoul", "Trork Chieftain", "Ghoul"))) {
            List<Stage.Size> theirs = foes.stream().map(n -> look.unit(n).box()).toList();
            List<Boolean> back = new ArrayList<>();
            for (int k = 0; k < foes.size(); k++) back.add(k >= 2);
            out.add(Stage.columns(List.of(Look.PERSON, Look.PERSON, Look.PERSON, Look.PERSON), Arrays.asList(false, false, true, true), theirs, back, look.numbers(), look.rankNumbers(), look.lens(Stage.Ranks.COLUMNS), Lineup.ASPECT));
        }
        return out;
    }

    /** All that is wrong with every kind of stop in a land, round after round. */
    static List<String> faults(Paper p) {
        List<String> out = new ArrayList<>();
        p.bare = p.b.now();
        for (List<String[]> round : rounds()) {
            p.b.back(p.bare);
            p.sites.clear();
            p.tops.clear();
            p.dress(0, "gate", null, null, List.of());
            for (int k = 0; k < round.size(); k++) p.dress(k + 1, round.get(k)[0], round.get(k)[1], round.get(k)[2], List.of("fight", "elite", "mini", "boss", "place").contains(round.get(k)[0]) ? FOES : List.of());
            for (int i = 0; i <= round.size(); i++) out.addAll(faults(p, i));
        }
        return out;
    }

    /** The y of the ground of a column as its blocks lie now, looked for near a height; -1 for none. */
    private static int ground(Kept b, int x, int z, int near) {
        for (int y = near + 8; y >= near - 8; y--) if ((b.kind(Math.max(0, b.id(x, y, z))) & Blocks.SOIL) != 0) return y;
        return -1;
    }

    /**
     * What Angel asked for on Dec 22 ("the path I think could be a few blocks wider and the areas that have events/fights
     * could be more flat"): the ground of a stop is one height from edge to edge, 27 blocks across (the gate 21, the last
     * fight 31), and the land round it rises and falls by single blocks; a road is seven blocks wide, no step in it is
     * higher than one, and beside it one block more is free of anything that stands.
     */
    @ParameterizedTest
    @MethodSource("lands")
    void everyStopIsLevelAndEveryRoadIsWide(String name) {
        Paper p = land(name);
        Trail t = p.t;
        List<String> out = new ArrayList<>();
        for (int i = 0; i < t.stops.size(); i++) {
            LandMap.Spot s = t.stops.get(i);
            int half = t.half(i), low = Integer.MAX_VALUE, high = Integer.MIN_VALUE, soft = half + 8;
            assertEquals(i == 0 ? 10 : i == t.stops.size() - 1 ? 15 : 13, half);
            for (int x = -soft; x <= soft; x++) for (int z = -soft; z <= soft; z++) {
                double d = Math.hypot(x, z);
                if (d <= half + 0.5) {
                    int y = ground(p.b, s.x() + x, s.z() + z, s.y());
                    low = Math.min(low, y);
                    high = Math.max(high, y);
                }
                if (d > soft || t.map.cover(s.x() + x, s.z() + z) == LandMap.WATER) continue;
                for (int[] o : new int[][]{{1, 0}, {0, 1}}) {
                    int a = s.x() + x + o[0], c = s.z() + z + o[1];
                    if (Math.hypot(x + o[0], z + o[1]) > soft || t.map.cover(a, c) == LandMap.WATER) continue;
                    if (Math.abs(t.floor(a, c) - t.floor(s.x() + x, s.z() + z)) > (d <= half + 4 ? 1 : 2)) out.add("a step of " + Math.abs(t.floor(a, c) - t.floor(s.x() + x, s.z() + z)) + " beside stop " + i + " at " + z + " " + x);
                }
            }
            if (low != s.y() || high != s.y()) out.add("stop " + i + " lies from " + (low - s.y()) + " to " + (high - s.y()));
        }
        p.show().next(-1, -1);
        int all = 0, tilted = 0;
        for (int leg = 0; leg < t.legs.size(); leg++) for (int road = 0; t.way(leg, road) != null; road++) {
            if (road == 0 && p.forks.containsKey(leg + 1) && p.forks.get(leg + 1).ways().size() == 2) continue;                    // a trunk lies across it
            List<int[]> way = t.way(leg, road).way();
            for (int k = 2; k < way.size() - 2; k++) {
                int[] q = way.get(k), a = way.get(k - 2), c = way.get(k + 2);
                if (t.mark(q[0], q[1]) == Shaper.Plan.FLOOR) continue;
                double dx = c[0] - a[0], dz = c[1] - a[1], len = Math.hypot(dx, dz);
                int wide = Trail.wide(road), y = t.floor(q[0], q[1]);
                boolean level = true;
                for (int s = -wide - 1; s <= wide + 1; s++) {
                    int x = (int) Math.round(q[0] - dz / len * s), z = (int) Math.round(q[1] + dx / len * s), f = t.floor(x, z);
                    String where = "way " + road + " from " + leg + " at " + q[0] + " " + q[1] + ", " + s + " from its middle: ";
                    if (!t.open(x, z)) continue;                                            // a cell farther off than that, by the rounding
                    if (Math.abs(s) > wide && t.mark(x, z) == Shaper.Plan.FLOOR) continue;   // beside the road, and already the stop's own ground: a post of its fence may stand there
                    if (p.b.high(x, f + 1, z) > Kept.LOW_THING || p.b.high(x, f + 2, z) > Kept.LOW_THING) out.add(where + p.b.called(Math.max(p.b.id(x, f + 1, z), p.b.id(x, f + 2, z))) + " stands there");
                    if (Math.abs(s) > wide) continue;
                    if (Math.abs(f - y) > Math.max(1, Math.abs(x - q[0]) + Math.abs(z - q[1]))) out.add(where + (f - y) + " higher");
                    level &= Math.abs(f - y) <= 1;
                    if (!p.b.stands(x, f + 1, z)) out.add(where + "nobody can walk there");
                }
                all++;
                if (!level) tilted++;
            }
        }
        assertTrue(tilted * 20 <= all, tilted + " of " + all + " places on the ways of " + name + " are not level across to within a block");
        assertTrue(out.isEmpty(), () -> name + ", " + out.size() + ":\n" + String.join("\n", out.subList(0, Math.min(20, out.size()))));
    }

    /** Every way of a land as /rpg walk shows it, from mouth to mouth on foot: lamps, marks and frames stand beside it, and a shut mouth can be stepped through. */
    @ParameterizedTest
    @MethodSource("lands")
    void everyWayCanBeWalked(String name) {
        Paper p = land(name).show();
        p.next(-1, -1);
        List<String> out = new ArrayList<>();
        for (int leg = 0; leg < p.t.legs.size(); leg++) {
            boolean two = p.forks.containsKey(leg + 1) && p.forks.get(leg + 1).ways().size() == 2;
            for (int road = 0; p.t.way(leg, road) != null; road++) {
                if (road == 0 && two || road == 3) continue;                     // a trunk lies across the middle one of two
                List<int[]> way = p.t.way(leg, road).way();
                for (int[] q : way) {
                    int y = p.t.floor(q[0], q[1]) + 1;
                    if (Trail.CAMPS.stream().anyMatch(c -> Math.hypot(q[0] - p.t.stops.get(c).x(), q[1] - p.t.stops.get(c).z()) < 5)) continue;         // round the fire
                    if (!p.b.stands(q[0], y, q[1])) out.add("way " + road + " from " + leg + " at " + q[0] + " " + q[1] + " is stopped by " + p.b.called(Math.max(p.b.id(q[0], y, q[1]), p.b.id(q[0], y + 1, q[1]))) + " on " + p.b.called(p.b.id(q[0], y - 1, q[1])) + (p.b.wet(q[0], y - 1, q[1]) ? " (water)" : ""));
                }
            }
            int[] a = p.t.mouth(leg), b = p.t.entry(leg + 1);
            if (!two && !p.walk(a[0], p.t.floor(a[0], a[1]) + 1, a[1], 90).containsKey(Patch.key(b[0], p.t.floor(b[0], b[1]) + 1, b[1]))) out.add("from " + leg + " one does not come to " + (leg + 1));
        }
        assertTrue(out.isEmpty(), () -> name + ":\n" + String.join("\n", out.subList(0, Math.min(20, out.size()))));
    }

    /**
     * Cells that hang in the air: a clump of wood and leaves that touches nothing else, and anything else that touches
     * nothing at all.
     */
    static java.util.Set<Long> hanging(Kept b) {
        return hanging(b, b.x0 + 1, b.x0 + b.w - 1, b.z0 + 1, b.z0 + b.d - 1);
    }

    /** The same among some columns alone. */
    static java.util.Set<Long> hanging(Kept b, int x0, int x1, int z0, int z1) {
        java.util.Set<Long> out = new java.util.HashSet<>();
        java.util.BitSet seen = new java.util.BitSet();
        int tree = Blocks.WOOD | Blocks.CROWN;
        for (int x = Math.max(x0, b.x0 + 1); x < Math.min(x1, b.x0 + b.w - 1); x++) for (int z = Math.max(z0, b.z0 + 1); z < Math.min(z1, b.z0 + b.d - 1); z++) for (int y = b.y0 + 1; y < b.y0 + b.h - 1; y++) {
            int id = b.id(x, y, z), k = id <= 0 ? 0 : b.kind(id);
            if (id <= 0 || (k & Blocks.SOIL) != 0) continue;
            if ((k & tree) == 0) {
                boolean held = false;
                for (int d = 0; d < 27; d++) held |= d != 13 && (b.id(x + d % 3 - 1, y + d / 3 % 3 - 1, z + d / 9 - 1) > 0 || b.wet(x + d % 3 - 1, y + d / 3 % 3 - 1, z + d / 9 - 1));
                if (!held) out.add(Patch.key(x, y, z));
                continue;
            }
            if (seen.get(b.at(x, y, z))) continue;
            java.util.ArrayDeque<int[]> open = new java.util.ArrayDeque<>(List.of(new int[]{x, y, z}));
            seen.set(b.at(x, y, z));
            List<Long> clump = new ArrayList<>();
            boolean held = false;
            while (!open.isEmpty()) {
                int[] c = open.poll();
                clump.add(Patch.key(c[0], c[1], c[2]));
                for (int d = 0; d < 27; d++) {
                    int a = c[0] + d % 3 - 1, u = c[1] + d / 3 % 3 - 1, e = c[2] + d / 9 - 1, is = b.id(a, u, e), what = is <= 0 ? 0 : b.kind(is);
                    if (!b.in(a, u, e)) held = true;
                    else if ((what & tree) == 0) held |= (what & Blocks.BODY) != 0;
                    else if (!seen.get(b.at(a, u, e))) {
                        seen.set(b.at(a, u, e));
                        open.add(new int[]{a, u, e});
                    }
                }
            }
            if (!held) out.addAll(clump);
        }
        return out;
    }

    /** No tree is left without its foot, no flame without its tree, no lantern without its post. */
    @ParameterizedTest
    @MethodSource("lands")
    void nothingHangsInTheAir(String name) throws java.io.IOException {
        org.junit.jupiter.api.Assumptions.assumeFalse(name.startsWith("by hand"), "the game's prefabs, and so what lies on them, are not there");
        java.util.Set<Long> before = hanging(Kept.read(Kept.folder().resolve("raw-" + name + ".gz"), Kept.folder()));
        Kept b = land(name).show().b;
        java.util.Set<Long> after = hanging(b);
        after.removeAll(before);
        after.removeIf(k -> b.called(b.id(Patch.x(k), Patch.y(k), Patch.z(k))).contains("Fragment_Rpg_Gl"));             // lights that drift
        assertTrue(after.isEmpty(), () -> name + ": " + after.size() + " cells hang in the air: " + after.stream().limit(8).map(k -> b.called(b.id(Patch.x(k), Patch.y(k), Patch.z(k))) + " " + Patch.x(k) + " " + Patch.y(k) + " " + Patch.z(k)).toList());
    }

    /** Cells that water stands beside or over and could run into. */
    static java.util.Set<Long> leaks(Kept b) {
        return leaks(b, b.x0 + 1, b.x0 + b.w - 1, b.z0 + 1, b.z0 + b.d - 1);
    }

    static java.util.Set<Long> leaks(Kept b, int x0, int x1, int z0, int z1) {
        java.util.Set<Long> out = new java.util.HashSet<>();
        for (int x = Math.max(x0, b.x0 + 1); x < Math.min(x1, b.x0 + b.w - 1); x++) for (int z = Math.max(z0, b.z0 + 1); z < Math.min(z1, b.z0 + b.d - 1); z++) for (int y = b.y0 + 1; y < b.y0 + b.h; y++) {
            if (!b.wet(x, y, z)) continue;
            for (int[] d : new int[][]{{1, 0, 0}, {-1, 0, 0}, {0, 0, 1}, {0, 0, -1}, {0, -1, 0}}) {
                if (b.in(x + d[0], y + d[1], z + d[2]) && !b.wet(x + d[0], y + d[1], z + d[2]) && b.high(x + d[0], y + d[1], z + d[2]) < 0.9) out.add(Patch.key(x + d[0], y + d[1], z + d[2]));
            }
        }
        return out;
    }

    /** No earthwork opens a bank: water that stood still before stands still after it. */
    @ParameterizedTest
    @MethodSource("lands")
    void noWaterRuns(String name) throws java.io.IOException {
        java.util.Set<Long> before = leaks(name.startsWith("by hand") ? Kept.grown(Lands.wooded(896, 224, Long.parseLong(name.substring(8))), Long.parseLong(name.substring(8))) : Kept.read(Kept.folder().resolve("raw-" + name + ".gz"), Kept.folder()));
        java.util.Set<Long> after = leaks(land(name).show().b);
        after.removeAll(before);
        assertTrue(after.isEmpty(), () -> name + ": water runs into " + after.size() + " cells: " + after.stream().limit(5).map(k -> Patch.x(k) + " " + Patch.y(k) + " " + Patch.z(k)).toList());
    }

    @ParameterizedTest
    @MethodSource("lands")
    void everyStopStandsAndIsSeen(String name) {
        Paper p = land(name);
        assertNotNull(p, "no road in " + name);
        List<String> f = faults(p);
        assertTrue(f.isEmpty(), () -> name + ", " + f.size() + " faults:\n" + String.join("\n", f.subList(0, Math.min(40, f.size()))));
    }
}
