package dev.fragment.rpg.rules;

/** What the party carries from fight to fight. */
public final class Supplies {
    public int potions;
    /** Potions bought at camps so far in this run. */
    public int bought;
    /** A camp costs one. */
    public int food;

    public Supplies() { }

    public Supplies(int potions) {
        this.potions = potions;
    }
}
