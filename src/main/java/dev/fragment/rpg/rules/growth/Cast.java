package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** One use of a move, whole: every roll it throws. */
public final class Cast {
    public final Unit u;
    public final Move s;
    /** Called by a card, or come again by itself: it calls no free blow of its own. */
    public final boolean free;
    /** Of the roll in hand: each body's share (a body that is not in it: 1), and which are no splash. */
    Map<Unit, Double> shares = Map.of();
    Set<Unit> mains = Set.of();
    /** Bodies the roll in hand landed on; bodies the cast landed on, and those it hit or crit. */
    List<Unit> hit = new ArrayList<>();
    final List<Unit> landed = new ArrayList<>(), struck = new ArrayList<>();
    int hits, grazes, kills, rolls;
    /** Afterglow, the weakness's mana, Kill Draw: once a cast each. */
    boolean glowed, fed, drawn;
    /** Taken off told blows by this cast (two at the most). */
    int pips;
    /** Rows with "once": "cast"; and what "again" has been asked, by source. */
    final Set<String> fired = new HashSet<>();
    final Map<String, Integer> asked = new java.util.HashMap<>(0);
    /** Casts more and free blows its rows asked for. */
    final List<Again> again = new ArrayList<>(0);
    List<Free> strikers = new ArrayList<>(0);
    Place place;
    /** The face the next roll is given (0: none): nothing is drawn for it. */
    int die;
    /** Faces that two of its dice show. */
    Set<Integer> pairs = Set.of();
    /** Every reading is a crit (a contest won). */
    boolean forced;
    /** The first roll's die as it lay (0: none yet), the last's, and the one that did not keep (0: none). */
    int first, last, other;
    /** Hits its body took while it waited. */
    int waited;
    /** Bodies its own status is not laid on. */
    final Set<Unit> unlit = Collections.newSetFromMap(new IdentityHashMap<>());
    /** The mana it cost; what comes again by itself, or is called by a card, cost none. */
    double paid;
    /** Bodies a roll of it has been read on; those that have paid its striker once (a lantern, a quarry). */
    final List<Unit> touched = new ArrayList<>(), paidFor = new ArrayList<>();
    /** The bodies the last roll was aimed at. */
    List<Unit> landedOn = List.of();

    /** A cast more: whose word, where, at what share, at one body alone. */
    record Again(String src, Place place, double share, boolean solo) { }

    /** A free blow: whose, whose word, at what share, at whom (null: where it is worth most), which spell, how it is changed. */
    record Free(Unit p, String src, double share, Unit at, String skill, boolean thrown, dev.fragment.rpg.rules.Skill.Element element) { }

    Cast(Unit u, Move s, boolean free) {
        this.u = u;
        this.s = s;
        this.free = free;
    }

    double share(Unit t) {
        return shares.getOrDefault(t, 1.0);
    }
}
