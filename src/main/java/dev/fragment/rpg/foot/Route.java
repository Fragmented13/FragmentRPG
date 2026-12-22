package dev.fragment.rpg.foot;

import dev.fragment.rpg.land.RoadFinder;
import dev.fragment.rpg.land.Trail;

import java.util.ArrayList;
import java.util.List;

/**
 * A land's road as feet know it: its clearings in the order they are walked, and the legs between them as points about a
 * block apart. A fork's leg has other ways beside the main one. A place on the road is told in steps from the gate, a
 * step being a block, counted along the main ways; on another way of a fork it runs with the main one's count.
 */
public final class Route {
    /** A clearing: where its middle is, and how many level blocks lie from there to its edge. */
    public record Stop(double x, double y, double z, double half) { }

    /** Where somebody is by the road: the leg (from clearing leg to the next) and which of its ways, how many steps from the gate, how far off the road, and the road's point there. */
    public record On(int leg, int way, double steps, double off, double x, double z) { }

    /** A point of the road and the way one walks on from it. */
    public record Pose(double x, double y, double z, double dx, double dz) { }

    private static final class Path {
        final double[] x, y, z, at;

        Path(List<Trailing.Point> p) {
            int n = p.size();
            x = new double[n];
            y = new double[n];
            z = new double[n];
            at = new double[n];
            for (int i = 0; i < n; i++) {
                x[i] = p.get(i).x();
                y[i] = p.get(i).y();
                z[i] = p.get(i).z();
                if (i > 0) at[i] = at[i - 1] + Math.hypot(x[i] - x[i - 1], z[i] - z[i - 1]);
            }
        }

        double first() {
            return at[0];
        }

        double last() {
            return at[at.length - 1];
        }

        /** Lays this way's count over the main one's, from where it leaves that to where it comes back. */
        void beside(double from, double to) {
            double k = (to - from) / Math.max(1e-9, last());
            for (int i = 0; i < at.length; i++) at[i] = from + at[i] * k;
        }
    }

    private final List<Stop> stops;
    private final List<List<Path>> legs = new ArrayList<>();
    private final double[] start;

    /** legs.get(i): the ways from clearing i to i + 1, the main one first and from middle to middle; the others from where they part to where they meet it again. */
    public Route(List<Stop> stops, List<List<List<Trailing.Point>>> legs) {
        if (stops.isEmpty()) throw new IllegalArgumentException("a road without a clearing");
        int n = Math.min(stops.size(), legs.size() + 1);
        this.stops = List.copyOf(stops.subList(0, n));
        start = new double[n];
        for (int i = 0; i + 1 < n; i++) {
            List<Path> all = new ArrayList<>();
            for (List<Trailing.Point> p : legs.get(i)) {
                if (p.size() < 2) {
                    if (all.isEmpty()) p = List.of(point(stops.get(i)), point(stops.get(i + 1)));
                    else continue;
                }
                Path w = new Path(p);
                if (!all.isEmpty()) {
                    Path main = all.getFirst();
                    double from = near(main, w.x[0], w.z[0])[0], to = near(main, w.x[w.x.length - 1], w.z[w.z.length - 1])[0];
                    w.beside(from, to > from + 1 ? to : main.last());
                }
                all.add(w);
            }
            this.legs.add(all);
            start[i + 1] = start[i] + all.getFirst().last();
        }
    }

    /** The first n clearings of a land's trail and the ways between them. */
    public static Route of(Trail t, int n) {
        List<Stop> stops = new ArrayList<>();
        List<List<List<Trailing.Point>>> legs = new ArrayList<>();
        for (int i = 0; i < Math.min(n, t.stops.size()); i++) {
            stops.add(new Stop(t.stops.get(i).x() + 0.5, t.stops.get(i).y() + 1, t.stops.get(i).z() + 0.5, t.half(i)));
            if (i == 0) continue;
            List<List<Trailing.Point>> ways = new ArrayList<>(List.of(points(t, t.legs.get(i - 1))));
            for (RoadFinder.Leg l : t.ways.getOrDefault(i - 1, List.of())) ways.add(points(t, l));
            legs.add(ways);
        }
        return new Route(stops, legs);
    }

    private static List<Trailing.Point> points(Trail t, RoadFinder.Leg l) {
        List<Trailing.Point> out = new ArrayList<>();
        for (int[] p : l.way()) out.add(new Trailing.Point(p[0] + 0.5, t.floor(p[0], p[1]) + 1, p[1] + 0.5));
        return out;
    }

    private static Trailing.Point point(Stop s) {
        return new Trailing.Point(s.x(), s.y(), s.z());
    }

    /** How many clearings are known. */
    public int size() {
        return stops.size();
    }

    public Stop stop(int i) {
        return stops.get(i);
    }

    /** Steps from the gate to the middle of clearing i. */
    public double steps(int i) {
        return start[i];
    }

    /** How many ways leg i has. */
    public int ways(int leg) {
        return leg < 0 || leg >= legs.size() ? 0 : legs.get(leg).size();
    }

    /** {count, distance, x, z} of the way's nearest point. */
    private static double[] near(Path p, double x, double z) {
        double[] best = {p.first(), Double.MAX_VALUE, p.x[0], p.z[0]};
        for (int i = 0; i + 1 < p.x.length; i++) {
            double ax = p.x[i], az = p.z[i], dx = p.x[i + 1] - ax, dz = p.z[i + 1] - az, l = dx * dx + dz * dz;
            double t = l < 1e-12 ? 0 : Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l)), px = ax + dx * t, pz = az + dz * t, d = Math.hypot(x - px, z - pz);
            if (d < best[1]) best = new double[]{p.at[i] + (p.at[i + 1] - p.at[i]) * t, d, px, pz};
        }
        return best;
    }

    /** Where a place lies by the road, looked for on the legs from clearing a to clearing b alone: a road that bends back on itself further on does not take one there. */
    public On on(double x, double z, int a, int b) {
        int from = Math.max(0, Math.min(a, legs.size() - 1)), to = Math.max(from, Math.min(b, legs.size()) - 1);
        if (legs.isEmpty()) return new On(0, 0, 0, Math.hypot(x - stops.getFirst().x(), z - stops.getFirst().z()), stops.getFirst().x(), stops.getFirst().z());
        On best = null;
        for (int i = from; i <= to; i++) {
            for (int w = 0; w < legs.get(i).size(); w++) {
                double[] n = near(legs.get(i).get(w), x, z);
                if (best == null || n[1] < best.off() - 1e-9) best = new On(i, w, start[i] + n[0], n[1], n[2], n[3]);
            }
        }
        return best;
    }

    /** On the whole road. */
    public On on(double x, double z) {
        return on(x, z, 0, size() - 1);
    }

    /** The road's point so many steps from the gate; on a fork's leg by the way given, where that way runs. */
    public Pose at(double steps, int way) {
        if (legs.isEmpty()) return new Pose(stops.getFirst().x(), stops.getFirst().y(), stops.getFirst().z(), 1, 0);
        double s = Math.max(0, Math.min(start[start.length - 1], steps));
        int leg = 0;
        while (leg + 1 < legs.size() && start[leg + 1] <= s) leg++;
        double at = s - start[leg];
        Path p = legs.get(leg).getFirst();
        if (way > 0 && way < legs.get(leg).size()) {
            Path w = legs.get(leg).get(way);
            if (at >= w.first() && at <= w.last()) p = w;
        }
        int i = 0;
        while (i + 2 < p.at.length && p.at[i + 1] <= at) i++;
        double span = p.at[i + 1] - p.at[i], t = span < 1e-9 ? 0 : Math.max(0, Math.min(1, (at - p.at[i]) / span));
        // the way on is read over a few blocks, so that a road of single blocks has no corners
        int a = Math.max(0, i - 2), b = Math.min(p.x.length - 1, i + 3);
        double dx = p.x[b] - p.x[a], dz = p.z[b] - p.z[a], l = Math.max(1e-9, Math.hypot(dx, dz));
        return new Pose(p.x[i] + (p.x[i + 1] - p.x[i]) * t, p.y[i] + (p.y[i + 1] - p.y[i]) * t, p.z[i] + (p.z[i + 1] - p.z[i]) * t, dx / l, dz / l);
    }

    /** The way of leg i that a place lies nearest to: which way a fork's mouth opens. */
    public int way(int leg, double x, double z) {
        int best = 0;
        double d = Double.MAX_VALUE;
        for (int w = 0; w < ways(leg); w++) {
            double n = near(legs.get(leg).get(w), x, z)[1];
            if (n < d - 1e-6) {
                d = n;
                best = w;
            }
        }
        return best;
    }

    /** How many steps from the gate leg i's ways part: where the first of them leaves the main one; the middle of the leg where there is none. */
    public double parting(int leg) {
        double s = Double.MAX_VALUE;
        for (int w = 1; w < ways(leg); w++) s = Math.min(s, legs.get(leg).get(w).first());
        return start[leg] + (s == Double.MAX_VALUE ? legs.get(leg).getFirst().last() / 2 : s);
    }
}
