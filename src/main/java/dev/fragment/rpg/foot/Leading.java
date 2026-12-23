package dev.fragment.rpg.foot;

import java.util.Arrays;

/**
 * The band goes ahead of him toward what waits: a few steps before him along the road, each on its own side of it, and never
 * past the place where it is to wait (before enemies that is well out of their sight). There it stands and looks back until he
 * comes. When he falls far behind it comes back for him, and once he is past the place it follows him again (Trailing). Into a
 * place he goes alone: the band waits at its near side, and does not tread among sleepers.
 */
public final class Leading {
    /** How many steps before him each goes, and how far to the road's right: along its two sides, so that its middle, where he walks and looks, stays free. */
    static final double[] AHEAD = {8.4, 7.0, 5.7, 4.6}, SIDE = {-2.0, 2.0, -2.3, 2.4};
    /** So many steps behind the one who waits, they come back for him. */
    static final double COME = 17;
    /** So near the fire, they go on by themselves and sit down round it. */
    static final double HOME = 24;

    private final double[] front = new double[AHEAD.length];
    private Next of;

    public Leading() {
        Arrays.fill(front, Double.NaN);
    }

    /** Whether the band goes ahead now. */
    public boolean leads(Guide g) {
        Next n = g.next();
        Route.On on = g.at();
        if (n == null || on == null || on.off() > 30) return false;
        return switch (n.kind()) {
            case FOES, QUIET -> on.steps() < limit(g) - 0.5;
            case MEET, FORK, FIRE, DAWN -> true;
            case INSIDE, OUT -> true;
            default -> false;
        };
    }

    /** Dusk: near enough to the fire that they go and sit down. */
    public boolean home(Guide g) {
        return g.next() != null && g.next().kind() == Next.Kind.FIRE && g.at() != null && g.at().steps() > g.aimSteps() - HOME;
    }

    private static double limit(Guide g) {
        Next n = g.next();
        if (n.kind() == Next.Kind.INSIDE || n.kind() == Next.Kind.OUT && n.patient()) return g.road().steps(n.clearing()) - g.road().stop(n.clearing()).half() + 1.5;
        return g.aimSteps() - n.hold();
    }

    /** Where the k-th of them goes now, and the way it looks along the road there. */
    public Route.Pose place(Guide g, int k) {
        k = Math.min(k, AHEAD.length - 1);
        if (of == null || of.kind() != g.next().kind() || of.clearing() != g.next().clearing()) {
            Arrays.fill(front, Double.NaN);
            of = g.next();
        }
        double me = g.at().steps(), want = Math.min(limit(g) - 1.1 * k, me + AHEAD[k]);
        front[k] = Double.isNaN(front[k]) || me < front[k] - COME ? want : Math.max(front[k], want);
        Route.Pose p = g.road().at(front[k], g.way());
        double s = SIDE[k];
        return new Route.Pose(p.x() - p.dz() * s, p.y(), p.z() + p.dx() * s, p.dx(), p.dz());
    }
}
