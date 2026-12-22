package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

/** The traits of the shield a member bears ({@link Unit#aegis}), as the move that gave it has them ({@link Move}); null for a plain one. */
public final class Aegis {
    public final Unit by;
    public final String src;
    /** What it does as it ends: on their front rank; goes on to another. */
    public final double burst;
    double wander;
    /** What it does while it holds. */
    public final int stead, brave, leftover;
    /** The share of what it soaks that mends its bearer. */
    public final double soak;
    public final Skill.Element brand;
    public final double grow, growMax;
    /** What it has soaked; its size as it was given; its turns. */
    public double took;
    public final double full;
    public final int turns;

    Aegis(Move s, Unit by, String src, double full, int turns) {
        this.by = by;
        this.src = src;
        burst = s.burst;
        wander = s.wander;
        stead = s.stead;
        soak = s.soak;
        brave = s.brave;
        leftover = s.leftover;
        brand = s.brand;
        grow = s.grow;
        growMax = s.growMax;
        this.full = full;
        this.turns = turns;
    }

    /** The same shield on another: it has soaked nothing yet, and goes on no further. */
    Aegis(Aegis a, double full) {
        by = a.by;
        src = a.src;
        burst = a.burst;
        wander = 0.0;
        stead = a.stead;
        soak = a.soak;
        brave = a.brave;
        leftover = a.leftover;
        brand = a.brand;
        grow = a.grow;
        growMax = a.growMax;
        this.full = full;
        turns = a.turns;
    }

    /** Has a move any trait a plain shield does not have? */
    static boolean any(Move s) {
        return s.burst != 0 || s.stead != 0 || s.brand != null || s.soak != 0 || s.brave != 0 || s.leftover != 0 || s.wander != 0 || s.grow != 0 || s.growMax != 0;
    }

    /** May its bearer be staggered, buffeted or moved? */
    public boolean steadies() {
        return stead > 0;
    }
}
