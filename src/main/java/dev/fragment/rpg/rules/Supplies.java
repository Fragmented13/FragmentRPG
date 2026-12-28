package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** What the party carries from fight to fight. */
public final class Supplies {
    public int potions;
    /** (THINGS) The other bottles on the belt, by name, in the order they came: the potions are its red ones ({@link dev.fragment.rpg.rules.growth.Hoard}). */
    public final List<String> belt = new ArrayList<>(3);
    /** (THINGS) What the band has won in the lands' halls, by name, in that order. */
    public final List<String> relics = new ArrayList<>(3);
    /** (THINGS, from home: {@link HomePack}) So many bottles the belt holds on this journey; 0: as many as the treasure's file says. */
    public int holds;
    /** Potions bought at camps so far in this run. */
    public int bought;
    /** A camp costs one. */
    public int food;
    /** (A burden from home, {@link HomePack}) As this round of every fight begins, so many more enemies come; 0: none do. */
    public int lateRound, lateCome;
    /**
     * Each Seer's kept dice, by her seat (her index in the party; Dec 16, as the model keeps them): two d20 rolled at
     * each camp while she is a Seer, kept from fight to fight until they are placed (on an enemy's shown attack, or as
     * her own roll) or the next camp rolls two more.
     */
    public final Map<Integer, List<Integer>> kept = new TreeMap<>();

    /** The kept dice of the Seer in this seat: a list of her own, empty for none. */
    public List<Integer> kept(int seat) {
        return kept.computeIfAbsent(seat, s -> new ArrayList<>());
    }

    /** A copy of every seat's kept dice, for a checkpoint. */
    public Map<Integer, List<Integer>> keptCopy() {
        Map<Integer, List<Integer>> out = new TreeMap<>();
        for (Map.Entry<Integer, List<Integer>> e : kept.entrySet()) out.put(e.getKey(), new ArrayList<>(e.getValue()));
        return out;
    }

    public Supplies() { }

    public Supplies(int potions) {
        this.potions = potions;
    }
}
