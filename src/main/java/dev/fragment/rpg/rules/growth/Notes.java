package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;

/**
 * What growth counts on a unit within one fight ({@link Unit#notes}; the model's {@code u.gn}). The first group is of use on
 * the screen; the rest is the rules' own.
 */
public final class Notes {
    // ---- to show
    /** Plates broken off an enemy, or put on by the hero; how much lower that enemy's Armour is. */
    public int plates, bared;
    /** Loose stones that circle a Tank. */
    public int stones;
    /** Arrows that stick in an enemy. */
    public int arrows;
    /** Flames of the Burn on a body (1 for a plain one). */
    public int flames = 1;
    /** A hero's lucky number; 0 while none is set. */
    public int number;
    /** Faces cut into a Tank's shield. */
    public final TreeSet<Integer> scars = new TreeSet<>();
    /** What a quarry does, and whose word that is; null for none. */
    public Words.Quarry mark;
    public String markSrc;
    /** Whose card holds a die over this enemy ({@link Unit#fate}); null for none. */
    public String held;
    /** A stolen move that waits for the quick action. */
    public Move loot;
    /** Its next move that costs mana is free. */
    public boolean nextFree;
    /** Rings on {@link #ringed} (Bullseye). */
    public int rings;
    public Unit ringed;
    /** Dice of these sizes its next roll adds. */
    public final List<Integer> owed = new ArrayList<>(0);
    /** The beat of Strike and spell he has reached (One-Two). */
    public int beat;

    /** (POINTS) So much more each hit of his does since the kills of this fight (Red Streak). */
    public int streak;

    // ---- the rules' own
    /** (POINTS) The spells he has paid for in this fight, and the last one; an action of his had a crit; the turn he had one more for that. */
    int spells;
    String lastSpell;
    boolean critNow;
    int hotHand = -1;
    /** Its fall has been told. */
    boolean fell;
    /** Its Burn's turns and its shield before the upkeep of this turn; who lit the ground it fell on. */
    int burn0;
    double shield0;
    Unit litBy;
    int clung;
    /** Blows that landed on it; how many of them each hero had counted as its own turn ended. */
    int struck;
    final Map<Integer, Integer> struckBy = new HashMap<>(0);
    /** The last blow at it: when, what it took, the health before it. */
    Last last;
    /** The largest wound it dealt in its last attack: to whom, how much, when. */
    Wound wound;
    Intent robbed;
    boolean dared, truce, blank, foeFlip, overdrawn, threw;
    /** The round it was nailed in, until asked; -1 for none. */
    int late = -1;
    /** This round's: Follow Shots, Paybacks, Vigils. */
    int follows, paid, vigils;
    /** The rhythm: what he did last, and before that; the count of quick uses by spell. */
    Did did = Did.NOTHING, before = Did.NOTHING;
    boolean nextRing;
    /** When its last turn ended. */
    int ended;
    int felled;
    int hot = -1;
    boolean straw, straw2, strawNow, rushing;
    /** The enemies' health, by slot, at the start of his last turn, and of this one. */
    Map<Integer, Integer> seenLast = Map.of(), seenNow = Map.of();
    final Map<String, Integer> quick = new HashMap<>(0), times = new HashMap<>(0), nth = new HashMap<>(0);

    enum Did { NOTHING, STRIKE, SPELL }

    record Last(int when, int lost, int before) { }

    record Wound(Unit who, int lost, int when) { }
}
