package dev.fragment.rpg.foot;

import java.util.List;

/**
 * The Lantern Fox's run without a world: it sits and looks at him until he comes close, then it runs a leg of its way, a little faster
 * each time, and looks round for him at the end of it. Is he near before its patience ends, it digs something up, trots on a few steps and
 * sits there for as long as he likes: to follow it on is to walk up to it, to leave is to walk away. Is he not, it is gone.
 */
public final class Chase {
    /** SITS: it waits to be followed; RUNS; LOOKS: at a leg's end, for him; DIGS; TROTS: to where the next leg begins; IN: in the den; GONE. */
    public enum State { SITS, RUNS, LOOKS, DIGS, TROTS, IN, GONE }

    /** What one tick brought. */
    public enum Said { NOTHING, OFF, LOOKS, DIGS, GIVES, IN, GONE }

    /** How near he must come for it to run; how near he must be at a leg's end, and at the most how much higher or lower. */
    public static final double SPOOK = 4.6, NEAR = 4.4, STOREY = 2.6;
    /** Blocks a second, leg by leg; at the end of each it looks round for him so long, seconds. */
    static final double[] FAST = {4.7, 5.2, 5.7, 6.2}, PATIENCE = {6.0, 5.4, 4.8, 4.4};
    /** From so far behind him on it goes slower, down to SLOW of its pace at FAR: it wants to be followed. */
    static final double BEHIND = 7, FAR = 13, SLOW = 0.62;
    static final double TROT = 3.4, DIGGING = 1.3;

    private final List<List<Trailing.Point>> legs;
    private int leg;
    private State state = State.SITS;
    private int next = 1;
    private double wait;
    public double x, y, z;
    /** Which way it goes, or looks: from where it is by (dx, dz). */
    public double dx, dz = 1;
    /** How far it has run in all, for the lights it leaves behind it. */
    public double run;

    /** legs: the places of each leg in their order, the first of them where it sits before it. */
    public Chase(List<List<Trailing.Point>> legs) {
        this.legs = List.copyOf(legs);
        for (List<Trailing.Point> l : legs) if (l.size() < 2) throw new IllegalArgumentException("a leg is two places at the least");
        put(legs.getFirst().getFirst());
    }

    private void put(Trailing.Point p) {
        x = p.x();
        y = p.y();
        z = p.z();
    }

    public State state() {
        return state;
    }

    /** The leg it runs, or sits before, from 0. */
    public int leg() {
        return leg;
    }

    /** Seconds it still looks round for him, while it does. */
    public double patience() {
        return state == State.LOOKS ? wait : 0;
    }

    /** It sits before leg n (a journey that was left here and is taken up again). */
    public void at(int n) {
        leg = Math.min(n, legs.size() - 1);
        state = State.SITS;
        next = 1;
        put(legs.get(leg).getFirst());
    }

    public double off(double hx, double hz) {
        return Math.hypot(hx - x, hz - z);
    }

    /** One tick of dt seconds with him at (hx, hy, hz). */
    public Said tick(double dt, double hx, double hy, double hz) {
        double off = off(hx, hz);
        boolean near = off <= NEAR && Math.abs(hy - y) <= STOREY;
        switch (state) {
            case SITS -> {
                look(hx, hz);
                if (off > SPOOK || Math.abs(hy - y) > STOREY) return Said.NOTHING;
                state = State.RUNS;
                next = 1;
                return Said.OFF;
            }
            case RUNS -> {
                double slow = Math.max(0, Math.min(1, (off - BEHIND) / (FAR - BEHIND)));
                if (go(legs.get(leg), FAST[Math.min(leg, FAST.length - 1)] * (1 - (1 - SLOW) * slow) * dt)) return Said.NOTHING;
                if (leg == legs.size() - 1 && near) {
                    state = State.IN;
                    return Said.IN;
                }
                state = State.LOOKS;
                wait = PATIENCE[Math.min(leg, PATIENCE.length - 1)];
                return Said.LOOKS;
            }
            case LOOKS -> {
                look(hx, hz);
                if (near) {
                    if (leg == legs.size() - 1) {
                        state = State.IN;
                        return Said.IN;
                    }
                    state = State.DIGS;
                    wait = DIGGING;
                    return Said.DIGS;
                }
                wait -= dt;
                if (wait > 0) return Said.NOTHING;
                state = State.GONE;
                return Said.GONE;
            }
            case DIGS -> {
                wait -= dt;
                if (wait > 0) return Said.NOTHING;
                leg++;
                next = 0;
                state = State.TROTS;
                return Said.GIVES;
            }
            case TROTS -> {
                Trailing.Point p = legs.get(leg).getFirst();
                double d = Math.hypot(p.x() - x, p.z() - z);
                if (d > 1e-6) step(p, Math.min(1, TROT * dt / d));
                if (Math.hypot(p.x() - x, p.z() - z) < 0.05) {
                    put(p);
                    state = State.SITS;
                }
                return Said.NOTHING;
            }
            default -> {
                return Said.NOTHING;
            }
        }
    }

    private void look(double hx, double hz) {
        if (Math.hypot(hx - x, hz - z) < 0.3) return;
        dx = hx - x;
        dz = hz - z;
    }

    private void step(Trailing.Point p, double t) {
        dx = p.x() - x;
        dz = p.z() - z;
        x += dx * t;
        z += dz * t;
        y += (p.y() - y) * t;
    }

    /** So many blocks on along a leg. False when it is at its end. */
    private boolean go(List<Trailing.Point> way, double far) {
        while (next < way.size()) {
            Trailing.Point p = way.get(next);
            double d = Math.sqrt((p.x() - x) * (p.x() - x) + (p.y() - y) * (p.y() - y) + (p.z() - z) * (p.z() - z));
            if (d > far) {
                step(p, far / d);
                run += far;
                return true;
            }
            if (d > 1e-6) step(p, 1);
            run += d;
            far -= d;
            next++;
        }
        return false;
    }
}
