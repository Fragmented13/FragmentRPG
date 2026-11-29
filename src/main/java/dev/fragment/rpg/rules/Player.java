package dev.fragment.rpg.rules;

/**
 * Whoever decides for the party. In the game that is the people playing, through the world classes, which call
 * {@link Fight#sip()} and {@link Fight#act(Order)} as the input arrives. The simulator's player (a test helper) answers
 * at once through this interface, so {@link Fight#play} and {@link Run#play} can run a fight or a run in one call.
 */
public interface Player {
    /** As a member's turn starts: true to drink a quick potion before the action. */
    boolean sip(Fight fight, Unit member);

    /** The member's order for this action. */
    Order order(Fight fight, Unit member);

    /** Between two fights, after the camp or the event: drink what the party needs ({@link Run#drink}). */
    default void rest(Run run) { }
}
