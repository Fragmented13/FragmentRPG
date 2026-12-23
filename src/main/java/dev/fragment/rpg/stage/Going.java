package dev.fragment.rpg.stage;

/**
 * One body on a form's way (Dec 22): thrown over its side, dragged, lifted, behind the enemies. {@link Paths} knows how each way
 * goes; this holds when it set out, where from and what it is to do when it is there: go back to being a body in its seat, hang or
 * stand there until it is told otherwise, or be gone. Plain, no game code: world/MoveCue moves the body along it.
 *
 * <p>Where it goes to is asked for at every moment, not once: a side that stands again meanwhile (two bodies change places in one
 * blow) has given it another seat.
 */
public final class Going {
    /** How far a body that hangs or is held goes in one tick at the most when its place is moved, blocks. */
    static final double STEP = 0.3;

    public final String way;
    private final double[] from;
    private final double size;
    private final boolean enemy;
    private final long start;
    private final int ms;
    private double[] last;
    private long shoved = -1;
    private int shoveMs = 1;
    private double shove;

    /** from: where its feet are as it sets out, {f, r, u}. size: what its way is told (how high it is lifted). */
    public Going(String way, double[] from, double size, boolean enemy, long start, int ms) {
        this.way = way;
        this.from = from.clone();
        this.size = Double.isNaN(size) ? 1 : size;
        this.enemy = enemy;
        this.start = start;
        this.ms = Math.max(1, ms);
    }

    /** Whether it has come to the end of its way. */
    public boolean over(long now) {
        return now >= start + ms;
    }

    /** Whether it then stays where it is until it is told to go on. */
    public boolean stays() {
        return stays(way);
    }

    public static boolean stays(String way) {
        return way.equals("lifted") || way.equals("held") || way.equals("behind") || way.equals("out")
                || way.equals("among") || way.equals("pulled") || way.equals("aloft") || way.equals("crosses");
    }

    /**
     * Where its feet are at a moment and how far it has turned about itself, {f, r, u, turns}. seat: its seat as it stands now, {f, r};
     * other: where the feet of the other body of its cue are now, or null; edge: how far out along the lane the last body of the other side
     * reaches, for one that goes behind them.
     */
    public double[] at(long now, double[] seat, double[] other, double edge) {
        double[] to = Paths.end(way, from, seat, other, enemy, size, edge);
        double p = (now - start) / (double) ms;
        double[] at = Paths.body(way, from, to, p, size);
        if (p >= 1 && stays()) {
            if (last != null) {                             // it follows whoever holds it, and a seat that was moved, at a pace that can be seen
                double df = at[0] - last[0], dr = at[1] - last[1], far = Math.hypot(df, dr);
                if (far > STEP) {
                    at[0] = last[0] + df / far * STEP;
                    at[1] = last[1] + dr / far * STEP;
                }
            }
            last = at.clone();
            if (way.equals("lifted")) at[2] += Paths.bob(now - start - ms);
        }
        if (shoved >= 0) {
            double q = (now - shoved) / (double) shoveMs;
            if (q >= 1) shoved = -1;
            else at[0] += shove * Math.sin(Math.PI * Math.max(0, q));
        }
        return at;
    }

    /** A blow shoves it so far along the lane and it comes back, while it goes on hanging or standing where it is. */
    public void shove(double by, long now, int ms) {
        shove = by;
        shoved = now;
        shoveMs = Math.max(1, ms);
    }
}
