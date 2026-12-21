package dev.fragment.rpg.rules;

/**
 * How the band met its enemies (the journey, Rules.ROAD 2; the model's met): who opens the first round. SEEN: everyone as
 * the order was rolled. AMBUSH: the band struck first, unseen; it acts before them, and the one it struck starts Staggered.
 * CAUGHT: they act before the band, as in the Dungeon's ambush of the runs before ({@link Fight#ambush}).
 */
public enum Met {
    SEEN, AMBUSH, CAUGHT;

    public final String word = name().toLowerCase(java.util.Locale.ROOT);
}
