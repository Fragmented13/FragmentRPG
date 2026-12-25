package dev.fragment.rpg.world;

import dev.fragment.rpg.land.LandMap;
import dev.fragment.rpg.land.Trail;

import java.util.ArrayList;
import java.util.List;

/**
 * One stop as it is being built, a small step at a time: what is raised over it to be seen from the clearing before, then what stands
 * at it and frames its mouth, then the mark at that one's way out which says what waits here (a fork's mouths have marks of
 * their own). Plain (Blocks): the game and a land on paper build a stop by the same steps.
 */
final class Standing {
    private final Trail t;
    private final int i;
    private final String kind, id;
    private final boolean fork;
    private final List<SitePlans.Plan> plans;
    private final Dresser at;
    /** The stop as it was drawn whole (tools/places), or null where it is built from the plans of sites.json. */
    private final Drawn drawn;
    private final List<Dresser> order = new ArrayList<>();

    /** kind, id, doing: as Sites.dress has them, the kind in small letters and a fork's id its number of ways. lit: whether its lamps are set down burning. */
    Standing(Blocks b, Dresser.Hands hands, Trail t, Lands.Def def, long seed, int i, String kind, String id, String doing, boolean lit) {
        this.t = t;
        this.i = i;
        this.kind = kind;
        this.id = id;
        fork = kind.equals("fork");
        LandMap.Spot s = t.stops.get(i);
        int[] m = fork ? t.parting(i) : new int[]{s.x(), s.y(), s.z()};
        plans = SitePlans.stop(kind, id, doing, def.key(), seed, i);
        at = new Dresser(b, hands, t, def, m[0], m[1] + 1, m[2], salt(seed, i, fork ? 13 : 0), lit);
        boolean seen = !fork && i > 0;
        Dresser tall = new Dresser(b, hands, t, def, s.x(), s.y() + 1, s.z(), salt(seed, i, 29), lit).seen(seen ? eye(t, i) : null), frame = new Dresser(b, hands, t, def, s.x() + 10 - t.half(i), s.y() + 1, s.z(), salt(seed, i, 37), lit).beside(tall);
        at.beside(tall);
        if (seen) {
            tall.queue(SitePlans.tall(kind, id, def.key()));
            tall.flush();
            order.add(tall);                                    // first of all: the wood is cut before anything of ours stands in it
        }
        PlacePlan whole = PlacePlan.of(def.key(), kind, id);
        if (whole != null && !whole.fits(t, i)) whole = null;
        drawn = whole == null ? null : new Drawn(b, hands, t, def, at, whole, i);
        if (drawn != null) drawn.queue();
        else for (SitePlans.Plan p : plans) at.queue(p);
        at.flush();
        order.add(at);
        if (!seen) return;
        if (drawn == null) {                                    // a drawn place has a mouth of its own
            frame.queue(SitePlans.get("frame"));
            frame.flush();
            order.add(frame);
        }
        if (Trail.FORKS.contains(i)) return;
        int[] q = t.legs.get(i - 1).way().get(t.half(i - 1) + 3);
        Dresser mark = new Dresser(b, hands, t, def, q[0], t.floor(q[0], q[1]) + 1, q[1], salt(seed, i, 31), lit).beside(tall).open(eye(t, i), tall::top);
        mark.queue(SitePlans.mouth(kind));
        mark.flush();
        String sign = SAID.contains(kind) ? Camp.way(kind) : null;
        if (sign != null) mark.post(sign);
        order.add(mark);
    }

    /** The stops whose sign stands at the way to them. Of enemies only their own flags and bones say so: what waits there may not want to be seen. */
    private static final java.util.Set<String> SAID = java.util.Set.of("event", "place", "trader", "shrine", "camp");

    private static long salt(long seed, int i, int n) {
        return seed * 31 + i * 7919L + n;
    }

    /** What makes the way to clearing i: its lamps and what shuts it. */
    static Dresser way(Blocks b, Dresser.Hands hands, Trail t, Lands.Def def, long seed, int i) {
        return new Dresser(b, hands, t, def, 0, 0, 0, salt(seed, i, 17), false);
    }

    /** The mark at the mouth of way n of a fork that stands. */
    static Dresser mouth(Blocks b, Dresser.Hands hands, Trail t, Lands.Def def, long seed, Site fork, int n, String kind) {
        Spot at = fork.ways().get(n);
        Dresser d = new Dresser(b, hands, t, def, (int) Math.floor(at.at().x), (int) Math.round(at.at().y), (int) Math.floor(at.at().z), seed + n * 131L, false);
        if (n == 3) d.south();                                  // the narrow one turns off to the right
        d.queue(SitePlans.mouth(kind));
        d.flush();
        String sign = Camp.way(kind);
        int[] parting = null;                                   // its fork's: the nearest one
        for (int i = 0; i < t.legs.size(); i++) if (t.way(i, 1) != null && (parting == null || far(t.parting(i), at) < far(parting, at))) parting = t.parting(i);
        int[] roads = Lights.roads(fork.ways().size());
        if (sign != null && parting != null && n < roads.length) d.hang(sign, parting, roads[n]);
        return d;
    }

    private static double far(int[] p, Spot at) {
        return Math.hypot(p[0] - at.at().x, p[2] - at.at().z);
    }

    /** Where the eyes of a walker are who leaves the clearing before i by its road, {x, y, z}: just outside it, and at the gate past its stones. */
    static double[] eye(Trail t, int i) {
        int[] m = i == 1 ? t.legs.getFirst().way().get(t.half(0) + 6) : t.mouth(i - 1);
        return new double[]{m[0] + 0.5, t.floor(m[0], m[1]) + 1 + 1.6, m[1] + 0.5};
    }

    /** Does the next small step. False when all is built. */
    boolean step() {
        t.logging(healed);
        try {
            return next();
        } finally {
            t.logging(null);
        }
    }

    /** The columns whose trees were felled for this stop. */
    private final List<int[]> healed = new ArrayList<>();

    private boolean next() {
        for (Dresser d : order) {
            if (d.work.isEmpty()) continue;
            d.work.poll().run();
            return true;
        }
        return false;
    }

    /** Where everything is, once all is built; and its lamps are told to the lights. foes: one entry a body, its width first. */
    Site done(Lights lights, List<double[]> foes) {
        for (Dresser d : order) {
            if (fork) for (Lights.Switch l : d.lamps) lights.fork(i + 1, -1, l);
            else if (i == 0) for (Lights.Switch l : d.lamps) lights.way(1, Lights.ALL, l);           // the gate's lamps light the way out of it
        }
        if (!fork && i > 0) lights.stop(i, lamps());
        return drawn != null ? drawn.site(kind, id, foes) : at.site(kind, id, plans, foes);
    }

    /** What must be put right once its blocks are taken away again: its trees stand, and the land has its own heights. */
    void after() {
        for (int[] c : healed) t.heal(c[0], c[1], LandMap.NONE);
        if (drawn != null) drawn.undo();
    }

    /** The cells of its prefabs a tree could be made of: when it is taken away again they are the land's (Trail.ours). */
    List<Long> mine() {
        List<Long> out = new ArrayList<>();
        for (Dresser d : order) out.addAll(d.mine);
        return out;
    }

    private List<Lights.Switch> lamps() {
        List<Lights.Switch> out = new ArrayList<>();
        for (Dresser d : order) out.addAll(d.lamps);
        return out;
    }

    /** The head of what is raised over it, {x, y, z}, or null. */
    double[] top() {
        for (Dresser d : order) if (d.top() != null) return d.top();
        return null;
    }
}
