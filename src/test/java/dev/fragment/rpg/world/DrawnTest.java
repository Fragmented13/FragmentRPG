package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;
import org.joml.Vector3d;
import org.junit.jupiter.api.Assumptions;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

/**
 * The camps and places that were drawn whole (tools/places, rpg/sites), laid on paper into lands by the game's own steps:
 * every spot stands on ground, in no block, and is walked to from where one comes in; nothing hangs in the air; no water
 * runs; the band's way goes through; and when a place is taken away the land's heights are what they were.
 */
class DrawnTest {
    /** What was drawn: "camp.woods" and on. */
    static final List<String> KEYS = List.of("camp.woods", "camp.steppe", "camp.stones", "place.camp", "place.ruin", "place.seam", "place.stones", "place.fox");

    private static final List<double[]> FOES = List.of(new double[]{1.4}, new double[]{0.9}, new double[]{0.8}, new double[]{0.8});

    /** Every plan with every land it may stand in: by hand always, kept ones where there are any. */
    static Stream<String> laid() {
        List<String> out = new ArrayList<>();
        for (String k : KEYS) {
            String of = k.startsWith("camp.") ? k.substring(5) : null;
            if (of == null || of.equals("woods")) out.add(k + " in by hand 3");
            for (String land : Paper.kept()) {
                String dress = land.substring(0, land.lastIndexOf('-'));
                if ((of == null || dress.equals(of)) && (System.getProperty("fragment.lands.all") != null || List.of("woods-21", "steppe-22", "stones-21").contains(land))) out.add(k + " in " + land);
            }
        }
        return out.stream();
    }

    /** One stop with a drawn place on it, as Sites.dress makes it. */
    private record Laid(Paper p, int i, Standing s, Site site) { }

    private static Laid lay(Paper p, int i, String key) {
        String kind = key.startsWith("camp") ? "camp" : "place", id = kind.equals("camp") ? null : key.split("\\.")[1];
        Standing s = new Standing(p.b, p.b, p.t, p.def, p.seed, i, kind, id, "asleep", true);
        assertNotNull(PlacePlan.of(p.def.key(), kind, id), key);
        while (s.step()) { }
        return new Laid(p, i, s, s.done(p.lights, kind.equals("camp") ? List.of() : FOES));
    }

    /** The stops of a land this kind may stand at; three of them are enough. */
    private static List<Integer> stops(Trail t, String key) {
        if (key.startsWith("camp")) return Trail.CAMPS;
        List<Integer> out = new ArrayList<>();
        for (int i = 1; i < t.stops.size() - 1; i++) if (!Trail.CAMPS.contains(i) && PlacePlan.get(key).fits(t, i)) out.add(i);         // (where it has no room the small plan of sites.json stands in for it)
        return System.getProperty("fragment.lands.all") != null || out.size() <= 3 ? out : List.of(out.get(1), out.get(out.size() / 2), out.getLast());
    }

    @ParameterizedTest
    @MethodSource("laid")
    void everySpotIsReachedAndNothingFloats(String what) {
        String key = what.substring(0, what.indexOf(" in ")), land = what.substring(what.indexOf(" in ") + 4);
        Paper p = LandOnPaperTest.land(land);
        boolean real = !land.startsWith("by hand");
        List<String> out = new ArrayList<>();
        int laid = 0;
        for (int i : stops(p.t, key)) {
            if (!PlacePlan.get(key).fits(p.t, i)) continue;                 // no room there: the small plan of sites.json stands in for it
            laid++;
            Object[] bare = p.b.now();
            LandMap.Spot m = p.t.stops.get(i);
            Set<Long> hung = real ? LandOnPaperTest.hanging(p.b, m.x() - 45, m.x() + 46, m.z() - 45, m.z() + 46) : Set.of(), wet = LandOnPaperTest.leaks(p.b, m.x() - 45, m.x() + 46, m.z() - 45, m.z() + 46);
            Map<Long, Integer> heights = heights(p, i);
            Laid l = lay(p, i, key);
            out.addAll(faults(l));
            if (real) {
                Set<Long> now = LandOnPaperTest.hanging(p.b, m.x() - 45, m.x() + 46, m.z() - 45, m.z() + 46);
                now.removeAll(hung);
                now.removeIf(k -> p.b.called(p.b.id(Patch.x(k), Patch.y(k), Patch.z(k))).startsWith("Fragment_Rpg_"));      // lights that drift
                for (long k : now.stream().limit(4).toList()) out.add(i + ": " + p.b.called(p.b.id(Patch.x(k), Patch.y(k), Patch.z(k))) + " hangs in the air at " + from(p, i, k));
            }
            Set<Long> runs = LandOnPaperTest.leaks(p.b, m.x() - 45, m.x() + 46, m.z() - 45, m.z() + 46);
            runs.removeAll(wet);
            for (long k : runs.stream().limit(3).toList()) out.add(i + ": water runs to " + from(p, i, k));
            Object[] first = p.b.now();
            p.b.back(bare);
            undo(l);
            for (Map.Entry<Long, Integer> e : heights.entrySet()) {
                assertEquals(e.getValue(), p.t.floor(m.x() + Patch.x(e.getKey()), m.z() + Patch.z(e.getKey())), what + ": the road knows the land's own heights again");
                assertFalse(p.t.drawn(m.x() + Patch.x(e.getKey()), m.z() + Patch.z(e.getKey())), what + ": and nothing is held any more");
            }
            Laid again = lay(p, i, key);
            int other = 0;
            for (int k = 0; k < p.b.cells.length; k++) if (((char[]) first[0])[k] != p.b.cells[k]) other++;
            if (other > 60) out.add(i + ": laid again it is another in " + other + " cells");             // a crown that grew into another falls one way or the other
            p.b.back(bare);
            undo(again);
        }
        assertTrue(laid > 0, what + ": it fits nowhere");
        assertTrue(out.isEmpty(), () -> what + ", " + out.size() + ":\n" + String.join("\n", out.subList(0, Math.min(30, out.size()))));
    }

    /** What Sites.undo does besides putting the blocks back. */
    private static void undo(Laid l) {
        l.s.after();
        for (long c : l.s.mine()) l.p.t.ours(c, false);
    }

    /** The heights round a stop where no tree stands: a felled one's ground is healed for good. */
    private static Map<Long, Integer> heights(Paper p, int i) {
        LandMap.Spot m = p.t.stops.get(i);
        Map<Long, Integer> out = new LinkedHashMap<>();
        for (int x = -50; x <= 50; x++) for (int z = -50; z <= 50; z++) if (!p.t.blocked(m.x() + x, m.z() + z)) out.put(Patch.key(x, 0, z), p.t.floor(m.x() + x, m.z() + z));
        return out;
    }

    private static String from(Paper p, int i, long k) {
        LandMap.Spot m = p.t.stops.get(i);
        return (Patch.x(k) - m.x()) + " " + (Patch.y(k) - m.y()) + " " + (Patch.z(k) - m.z());
    }

    /** What is wrong with a place as it stands, in words; places are said from its middle, east, up and south. */
    static List<String> faults(Laid l) {
        List<String> out = new ArrayList<>();
        Paper p = l.p;
        LandMap.Spot m = p.t.stops.get(l.i);
        int[] in = p.t.entry(l.i), on = p.t.mouth(l.i);
        Map<Long, Integer> walked = p.walk(in[0], p.t.floor(in[0], in[1]) + 1, in[1], 60);
        if (walked.isEmpty()) out.add(l.i + ": nobody can stand where one comes in");
        if (!walked.containsKey(Patch.key(on[0], p.t.floor(on[0], on[1]) + 1, on[1]))) out.add(l.i + ": the way on is not reached");
        Map<String, Spot> all = new LinkedHashMap<>(l.site.things());
        all.putAll(l.site.stations());
        for (Spot s : l.site.seats()) all.put(s.id(), s);
        for (Spot s : l.site.foes()) all.put(s.id(), s);
        all.put("stand", new Spot("stand", l.site.stand(), 0, 1, null));
        if (l.site.kind().equals("place")) all.put("fight", new Spot("fight", l.site.fightAt(), 0, 1, null));
        for (Map.Entry<String, Spot> e : all.entrySet()) {
            Vector3d at = e.getValue().at();
            int x = (int) Math.floor(at.x), y = (int) Math.floor(at.y + 0.01), z = (int) Math.floor(at.z);
            String where = l.i + ": " + e.getKey() + " at " + (x - m.x()) + " " + (y - m.y()) + " " + (z - m.z());
            if (e.getKey().startsWith("bed:")) {                       // one lies on it: it is enough to come beside it
                boolean near = false;
                for (int a = -2; a <= 2; a++) for (int c = -2; c <= 2; c++) near |= walked.containsKey(Patch.key(x + a, y, z + c));
                if (!near) out.add(where + " cannot be come near to");
            } else if (!p.b.stands(x, y, z)) {
                out.add(where + (p.b.high(x, y - 1, z) <= 0.4 ? " has no ground under it" : " stands in " + p.b.called(p.b.high(x, y, z) > 0.4 ? p.b.id(x, y, z) : p.b.id(x, y + 1, z))));
            } else if (!walked.containsKey(Patch.key(x, y, z))) {
                out.add(where + " cannot be walked to");
            }
            if (e.getValue().block() != null) {
                var b = e.getValue().block();
                if (p.b.id(b.x, b.y, b.z) <= 0) out.add(where + ": there is nothing to use at " + (b.x - m.x()) + " " + (b.y - m.y()) + " " + (b.z - m.z()));
                else if (Math.hypot(b.x + 0.5 - at.x, b.z + 0.5 - at.z) > 3.2 || Math.abs(b.y - at.y) > 2.2) out.add(where + ": what is used there is out of reach");
            }
        }
        return out;
    }

    /** Every cell feet can come to by steps, drops of three and leaps of a block up over a gap of two at the most; not: cells nobody may touch. */
    private static Set<Long> leaps(Kept b, int x, int y, int z, java.util.function.LongPredicate not) {
        Set<Long> seen = new HashSet<>(Set.of(Patch.key(x, y, z)));
        java.util.ArrayDeque<int[]> open = new java.util.ArrayDeque<>(List.of(new int[]{x, y, z}));
        while (!open.isEmpty()) {
            int[] c = open.poll();
            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) for (int far = 1; far <= 3; far++) {
                if (Math.abs(c[0] + d[0] * far - x) > 45 || Math.abs(c[2] + d[1] * far - z) > 45) break;
                boolean free = b.high(c[0], c[1] + 2, c[2]) <= Kept.LOW_THING;                         // room for the head over where one stands and over the gap
                for (int k = 1; k < far; k++) for (int up = 0; up <= 2; up++) free &= b.high(c[0] + d[0] * k, c[1] + up, c[2] + d[1] * k) <= Kept.LOW_THING;
                for (int up = 1; up >= (far == 1 ? -3 : -1); up--) {
                    int[] n = {c[0] + d[0] * far, c[1] + up, c[2] + d[1] * far};
                    if (!b.stands(n[0], n[1], n[2]) || (up == 1 || far > 1) && !free) continue;
                    if (up < 0 && b.high(n[0], n[1] + 2, n[2]) > Kept.LOW_THING) continue;
                    long key = Patch.key(n[0], n[1], n[2]);
                    if (!not.test(key) && seen.add(key)) open.add(n);
                    break;
                }
            }
        }
        return seen;
    }

    /** Each place has two ways through: with one of them shut the last find is still come to by the other. */
    @Test
    void thereAreTwoWays() {
        Paper p = LandOnPaperTest.land("by hand 3");
        Object[] bare = p.b.now();
        for (String key : List.of("place.camp", "place.ruin", "place.seam")) {
            Laid l = lay(p, 5, key);
            LandMap.Spot m = p.t.stops.get(5);
            int[] in = p.t.entry(5);
            int from = p.t.floor(in[0], in[1]) + 1;
            for (int shut = 0; shut < 3; shut++) {
                int which = shut;
                java.util.function.LongPredicate not = c -> {
                    int x = Patch.x(c) - m.x(), y = Patch.y(c) - m.y(), z = Patch.z(c) - m.z();
                    if (which == 0) return false;
                    return switch (key) {
                        case "place.camp" -> z <= -15 && x > -13 && x < 11 && (which == 1 ? y < 6 : y >= 6);                 // the hall's floor, and the spine over it
                        case "place.ruin" -> which == 1 ? x >= 3 && z >= -17 && z <= -11 && y <= 8 : x <= -7 && z >= -20 && z <= -7;     // the first flight of the stair, and the broken edge
                        default -> which == 1 ? x < 0 && z == -10 : x > 7 && z == -10;                                         // the mouth, and the crawl in the east
                    };
                };
                Set<Long> come = leaps(p.b, in[0], from, in[1], not);
                for (String t : key.endsWith("camp") ? List.of("far") : key.endsWith("ruin") ? List.of("ledge", "loft", "top") : List.of("thin", "thick", "deep")) {
                    Vector3d at = l.site.things().get(t).at();
                    assertTrue(come.contains(Patch.key((int) Math.floor(at.x), (int) Math.floor(at.y + 0.01), (int) Math.floor(at.z))), key + ": " + t + " is not come to with way " + which + " shut (0: none)");
                }
            }
            p.b.back(bare);
            undo(l);
        }
    }

    /** A camp has all its stations and four seats and beds; a place its three finds, and foes enough. */
    @Test
    void everyPlanSaysWhatIsAskedOfIt() {
        for (String key : KEYS) {
            PlacePlan p = PlacePlan.get(key);
            assertNotNull(p, key);
            Set<String> has = p.spots.keySet(), want = new HashSet<>();
            if (key.startsWith("camp")) want.addAll(List.of("stand", "fight", "cook", "train", "sharpen", "scout", "watch", "talk", "sleep", "trader", "pack", "dummy", "road", "keeper", "seat:1", "seat:2", "seat:3", "seat:4", "bed:1", "bed:2", "bed:3", "bed:4"));
            else want.addAll(List.of("stand", "foe:1", "foe:2", "foe:3", "foe:4", "foe:5"));
            if (key.startsWith("place.camp")) want.addAll(List.of("near", "middle", "far", "noise:1", "noise:2"));
            if (key.startsWith("place.seam")) want.addAll(List.of("thin", "thick", "deep"));
            if (key.startsWith("place.ruin")) want.addAll(List.of("ledge", "loft", "top", "short", "long"));
            if (key.startsWith("place.fox")) want.addAll(List.of("den", "run:1:01", "run:2:01", "run:3:01", "run:4:01", "wait:1", "wait:2", "wait:3"));
            if (key.startsWith("place.stones")) want.addAll(List.of("round", "gift", "plate:1", "plate:2", "plate:3", "plate:4", "plate:5", "wait:1", "wait:2", "wait:3"));
            want.removeAll(has);
            assertTrue(want.isEmpty(), key + " does not say where these are: " + want);
        }
    }

    /** The line that sends him to the camp at night names what he sees of it. */
    @Test
    void theCampsMarkHasAName() {
        assertEquals("lantern", SitePlans.mark("woods"));
        assertEquals("tower", SitePlans.mark("steppe"));
        assertEquals("tower", SitePlans.mark("stones"));
    }

    /** No name is written that the game does not have: read against the blocks and prefabs of the game where those are kept. */
    @Test
    void everyNameIsTheGames() {
        Assumptions.assumeTrue(Kept.folder() != null && Kept.drawn() != null, "the game's names are not kept here");
        Kept b = Paper.of(Paper.kept().getFirst()).b;
        List<String> out = new ArrayList<>();
        for (String key : KEYS) {
            PlacePlan p = PlacePlan.get(key);
            Set<String> names = new HashSet<>();
            for (PlacePlan.Blocks g : p.blocks) for (String n : g.name().split(">")) names.add(n);
            for (int x = p.box[0]; x <= p.box[2]; x++) for (int z = p.box[1]; z <= p.box[3]; z++) if (p.soil(x, z) != null) names.add(p.soil(x, z));
            for (String n : names) if (!n.isEmpty() && !n.equals("water") && !n.startsWith("@") && !n.startsWith("Fragment_Rpg_") && b.index(n) < 0) out.add(key + ": no block " + n);
            for (Record s : p.steps) if (s instanceof PlacePlan.Prefab f && !f.name().startsWith("@") && b.feet(f.name(), 0).length == 0) out.add(key + ": no prefab " + f.name());
        }
        assertTrue(out.isEmpty(), () -> String.join("\n", out));
    }
}
