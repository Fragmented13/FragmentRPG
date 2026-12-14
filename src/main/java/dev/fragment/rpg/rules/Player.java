package dev.fragment.rpg.rules;

/**
 * Whoever decides for the party. In the game that is the people playing, through the world classes, which answer the
 * fight as the input arrives ({@link Fight#asks()}). The simulator's player (a test helper) answers at once through
 * this interface, so {@link Fight#play} and {@link Run#play} can run a fight or a run in one call.
 */
public interface Player {
    /** A turn's one quick action: nothing, a potion, or a quick class power (Grit, Draw Deep). */
    enum Quick { NONE, POTION, POWER }

    /** As a member's turn starts, before its action. Not asked before the second action of an Onrush. */
    Quick quick(Fight fight, Unit member);

    /** The member's order for this action. */
    Order order(Fight fight, Unit member);

    /** A hero with a flip left has rolled: the index of the die to turn over, or -1 to leave the dice as they lie. */
    int flip(Fight fight, Roll roll);

    /** The Warrior's turn starts: declare his Onrush, a second action this turn? Asked before the quick action. */
    boolean onrush(Fight fight, Unit member);

    /** Two doors before a normal stage, by their tells: which one. */
    default Run.Door door(Run run, Run.Door a, Run.Door b) {
        return a;
    }

    /** After a stage that was not an act's boss: camp, breather or on ({@link Run#may}). */
    default Run.Rest rest(Run run) {
        return Run.Rest.ON;
    }

    /** After the rest, before walking on: drink what the party needs ({@link Run#drink}). */
    default void drinks(Run run) { }

    /**
     * A hero has learned a skill past the bar ({@link Run#learning}): which of the options it lets go. By default what
     * its class lets go ({@link UnitDef#letGo}), which is also the simulated player's pick.
     */
    default Skill leave(Run run, Run.Learn learn) {
        return learn.member().def.letGo(learn.member().kit, learn.learned());
    }

    /**
     * A hero's style's deed is done ({@link Run#offer()}): one of the styles offered, or null for "Not now". By default
     * the first offered, which is also the simulated player's pick (it takes the first style whose deed it sees).
     */
    default UnitDef.Style style(Run run, Run.Offer offer) {
        return offer.styles().get(0);
    }
}
