package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Met;

import java.util.List;

/**
 * How a pack on the road is met, from what happens with feet: noticed and walked up to (SEEN), noticed and left standing in
 * their sight too long, or run past (CAUGHT); a blow is the world's to tell (AMBUSH). One answer, and only one that may be.
 */
public final class Encounter {
    /** How near a noticed player is when the fight begins, how long they shout first, and how long they wait for him in their sight. */
    public static final double NEAR = 7.5, SHOUT = 0.7, PATIENCE = 9;
    /** So near that nobody misses him, whatever they do. */
    static final double TOUCH = 1.1;
    /** Among them, touching nobody, for so long: one of them wakes, or looks up. Long enough to creep round a body and strike. */
    public static final double AMONG = 4, WAKES = 12;
    /** Past the pack by so much of the way, he has run by them. */
    public static final double PAST = 6;

    private final List<Met> may;
    private final boolean unseen;
    private double sure = -1, inSight, touching, among;

    public Encounter(List<Met> may, boolean unseen) {
        this.may = List.copyOf(may);
        this.unseen = unseen;
    }

    /**
     * dt seconds. sure: their meter is full; near: blocks to the nearest of them; seen: one of them has him in sight; past: how far beyond them he
     * is along the road (0 or less: he is not). Null while nothing is decided.
     */
    public Met tick(boolean sureNow, double near, boolean seen, double past, double dt) {
        if (near < TOUCH) touching += dt;
        else touching = 0;
        if (touching > 1.2) return allowed(Met.SEEN);           // he stands in their arms and strikes nobody
        if (past > PAST) return allowed(Met.CAUGHT);            // run by: they come after him
        if (unseen) return null;
        among = near < AMONG ? among + dt : 0;
        if (among > WAKES) return allowed(Met.SEEN);            // nor does he go: nobody is left standing between sleepers for ever
        if (!sureNow) {
            sure = -1;
            inSight = 0;
            return null;
        }
        sure = Math.max(0, sure) + dt;
        inSight = seen ? inSight + dt : 0;
        if (sure < SHOUT) return null;
        if (near <= NEAR) return allowed(Met.SEEN);
        return inSight > PATIENCE ? allowed(Met.CAUGHT) : null;
    }

    /** Whether a blow may still open the fight. */
    public boolean mayStrike() {
        return sure < 0 && may.contains(Met.AMBUSH);
    }

    private Met allowed(Met m) {
        if (may.contains(m)) return m;
        return may.contains(Met.SEEN) ? Met.SEEN : may.getFirst();
    }
}
