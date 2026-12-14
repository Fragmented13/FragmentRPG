package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;

/** What the party carries from fight to fight. */
public final class Supplies {
    public int potions;
    /** Potions bought at camps so far in this run. */
    public int bought;
    /** A camp costs one. */
    public int food;
    /**
     * The Seer's kept dice: two d20 rolled at each camp while she is a Seer, kept from fight to fight until they are
     * placed (on an enemy's shown attack, or as her own roll) or the next camp rolls two more.
     */
    public final List<Integer> kept = new ArrayList<>();

    public Supplies() { }

    public Supplies(int potions) {
        this.potions = potions;
    }
}
