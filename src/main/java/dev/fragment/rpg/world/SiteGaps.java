package dev.fragment.rpg.world;

import dev.fragment.rpg.foot.Trailing;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * A site as a journey reads it: its names in the rules' own small letters, and a place for everything the rules ask about that the
 * site has none for, on the free ground round the middle. A plan that forgets a station must not end a run.
 */
final class SiteGaps {
    private SiteGaps() { }

    /** Where a thing or a station lies if the site does not say: ahead and to the right of the middle. */
    private static final Map<String, double[]> STATIONS = Map.ofEntries(Map.entry("cook", new double[]{1.8, 1.8}), Map.entry("train", new double[]{5, -4.5}),
            Map.entry("sharpen", new double[]{5, 4.5}), Map.entry("scout", new double[]{-5.5, 5}), Map.entry("watch", new double[]{-5.5, -5}), Map.entry("talk", new double[]{-1.8, 0}),
            Map.entry("sleep", new double[]{0, -6}), Map.entry("trader", new double[]{0, 6.5}), Map.entry("pack", new double[]{-3, 3.4}), Map.entry("road", new double[]{8.5, 0}));
    private static final Map<String, Map<String, double[]>> THINGS = Map.of(
            "camp", Map.of("near", new double[]{0, -5}, "middle", new double[]{5.5, 0}, "far", new double[]{6.5, 5}),
            "seam", Map.of("thin", new double[]{-1, -6}, "thick", new double[]{4, -6}, "deep", new double[]{7, 1}),
            "ruin", Map.of("ledge", new double[]{0, 6}, "loft", new double[]{4, 6}, "top", new double[]{7, 3}));

    static Site fill(Realm r, Clearing c, Site s) {
        Map<String, Spot> stations = low(s.stations()), things = low(s.things());
        if (s.kind().equalsIgnoreCase("camp")) fill(r, c, stations, STATIONS);
        if (s.kind().equalsIgnoreCase("place") && s.id() != null) fill(r, c, things, THINGS.getOrDefault(s.id(), Map.of()));
        return new Site(s.kind().toLowerCase(Locale.ROOT), s.id(), s.stand(), s.face(), s.foes(), things, stations, s.seats() == null ? List.of() : s.seats(),
                s.ways() == null ? List.of() : s.ways(), s.fightAt(), s.fightYaw(), s.rooms());
    }

    /** A stop on ground that could not be dressed: its enemies in a row beyond the middle, a fork's ways where the road parts; fill has the rest. */
    static Site bare(Realm r, Clearing c, String kind, String id, int foes, List<Trailing.Point> mouths) {
        double fx = -Math.sin(c.yawIn()), fz = -Math.cos(c.yawIn());
        List<Spot> wait = new ArrayList<>(), ways = new ArrayList<>();
        for (int i = 0; i < foes; i++) {
            double o = (i - (foes - 1) / 2.0) * 2.4;
            wait.add(new Spot("foe" + i, new Vector3d(c.middle().x + fx * 5 - fz * o, c.middle().y, c.middle().z + fz * 5 + fx * o), (float) (c.yawIn() + Math.PI), 2.5, null));
        }
        if (kind.equals("fork")) for (Trailing.Point p : mouths) ways.add(new Spot("way" + ways.size(), new Vector3d(p.x(), p.y(), p.z()), c.yawOut(), 2.5, null));
        return new Site(kind, id, new Vector3d(c.middle().x - fx * 4, c.middle().y, c.middle().z - fz * 4), c.yawIn(), wait, Map.of(), Map.of(), List.of(), ways, c.middle(), c.yawIn());
    }

    private static Map<String, Spot> low(Map<String, Spot> m) {
        Map<String, Spot> out = new LinkedHashMap<>();
        if (m != null) for (Map.Entry<String, Spot> e : m.entrySet()) out.put(e.getKey().toLowerCase(Locale.ROOT), e.getValue());
        return out;
    }

    private static void fill(Realm r, Clearing c, Map<String, Spot> into, Map<String, double[]> all) {
        double fx = -Math.sin(c.yawIn()), fz = -Math.cos(c.yawIn());
        for (Map.Entry<String, double[]> e : all.entrySet()) {
            if (into.containsKey(e.getKey())) continue;
            Quiet.note("the site at clearing " + c.index() + " has no place for " + e.getKey() + ": put on the free ground");
            double f = e.getValue()[0], o = e.getValue()[1], x = c.middle().x + fx * f - fz * o, z = c.middle().z + fz * f + fx * o;
            double y = Feet.floor(r.world(), x, c.middle().y, z, 2, 3);
            into.put(e.getKey(), new Spot(e.getKey(), new Vector3d(x, Double.isNaN(y) ? c.middle().y : y, z), Realm.yaw(c.middle().x - x, c.middle().z - z), 2.2, null));
        }
    }
}
