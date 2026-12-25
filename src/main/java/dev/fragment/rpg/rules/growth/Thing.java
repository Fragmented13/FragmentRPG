package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * What a hero has laid and what still has turns to run ({@link Unit#things}, in the order laid): a cast that waits or comes
 * again, ground, a stance, shut faces, a beast, a wall, a banner, a pit, a watch, a die. It counts down as its owner's turn
 * starts and ends when its owner falls. Read it; only the rules change it.
 */
public final class Thing {
    /**
     * CAST: a cast that lands later or comes again, at {@link #place} (on {@link #body}). COIL: a blow rolled and not yet
     * struck; {@link #n} its die. PERCH: what sits on {@link #body} and pecks or dives. BEAST: one that strikes beside the
     * band ({@link #name}). WALL: stone before the band's front rank, {@link #n} rows. POOL: one shield before the whole
     * band, {@link #amt} left. BANNER: a die of {@link #n} sides on the band's attack rolls. DIE: an open die, {@link #n},
     * each hero may take once ({@link #used}). SNARE: a pit before the band. WATCH: whoever moves is shot. HELD:
     * {@link #body} stands before the hero. LINK: {@link #body} and {@link #other} suffer together (no other: the shaft
     * waits in the body). SHAFT: a shaft in {@link #body} that calls lightning. SHUT: faces of the enemies' dice do nothing,
     * 1 to {@link #n}, for the whole {@link #band} or for the hero. STANCE: {@link #stance} holds. GROUND: {@link #ground}
     * lies under {@link #rank} of {@link #side}. LANTERN: a light on {@link #body}. FOG: (THINGS) nobody of either side reaches
     * a back rank that has a front.
     */
    public enum Kind {
        CAST, COIL, PERCH, BEAST, WALL, POOL, BANNER, DIE, SNARE, WATCH, HELD, LINK, SHAFT, SHUT, STANCE, GROUND, LANTERN, FOG;

        public final String word = name().toLowerCase(Locale.ROOT);
    }

    /** What wakes a wall of faces when it is no plain number of turns. */
    enum Wall { PLAIN, HIGHEST, BEATEN }

    public final Kind kind;
    public final Unit by;
    public final String src;
    /** Turns of its owner's left; 99: it has no end of its own. */
    public int turns;
    public UnitDef.Rank rank;
    /** GROUND: whose rank, Unit.PARTY or Unit.ENEMIES. */
    public int side;
    public Unit body, other;
    /** The move that lands, strikes or is shot. */
    public Move s;
    public String name;
    public Place place;
    public Words.Ground ground;
    public Words.Stance stance;
    /** SHUT: for the whole band; else for the hero alone. */
    public boolean band;
    Wall wall = Wall.PLAIN;
    /** CAST: an aftershock. */
    boolean shock;
    /** LANTERN: the cast that lit it, which it does not mend for. */
    Cast lit;
    public int n;
    public double x, amt;
    double paid;
    /** Slots that have used it this round or at all: a stance's, a watch's, a die's. */
    public final Set<Integer> used = new HashSet<>(0);
    /** SHUT: the faces of the turns to come. */
    public final List<Integer> next = new ArrayList<>(0);

    Thing(Kind kind, Unit by, int turns, String src) {
        this.kind = kind;
        this.by = by;
        this.turns = turns;
        this.src = src;
    }

    /** Does it still hold: laid, and not over? */
    public boolean stands() {
        return by.things.contains(this);
    }

    @Override
    public String toString() {
        return kind.word + " " + src;
    }
}
