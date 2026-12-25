package dev.fragment.rpg.rules;

/**
 * Whoever decides for the party. In the game that is the people playing, through the world classes, which answer the
 * fight as the input arrives ({@link Fight#asks()}). The simulator's player (a test helper) answers at once through
 * this interface, so {@link Fight#play} and {@link Run#play} can run a fight or a run in one call.
 */
public interface Player {
    /** A turn's one quick action: nothing, a potion, another bottle of the belt ({@link #bottle}), or a quick class power (Grit, Draw Deep). */
    enum Quick { NONE, POTION, BOTTLE, POWER }

    /** As a member's turn starts, before its action. Not asked before the second action of an Onrush. */
    Quick quick(Fight fight, Unit member);

    /** The member's order for this action. */
    Order order(Fight fight, Unit member);

    /** A hero with a flip left has rolled: the index of the die to turn over, or -1 to leave the dice as they lie. */
    int flip(Fight fight, Roll roll);

    /**
     * (C3) Second Sight or Thread Turner: does the holder spend a flip turning this die of another's roll (an ally's, or an
     * enemy's hit)? The rules offer it only when the model's simulated player would turn it; true takes it.
     */
    default boolean turn(Fight fight, Roll roll, Unit holder, int die) {
        return true;
    }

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
        if (run.growth() != null) return run.growth().wiseGone(learn.member(), run.party.indexOf(learn.member()), learn.learned());
        return learn.member().def.letGo(learn.member().kit, learn.learned());
    }

    /**
     * A hero's style's deed is done ({@link Run#offer()}): one of the styles offered, or null for "Not now". By default
     * the first offered, which is also the simulated player's pick (it takes the first style whose deed it sees).
     */
    default UnitDef.Style style(Run run, Run.Offer offer) {
        return offer.styles().get(0);
    }

    /**
     * A card's free Strike (the paint verb "strike"): which living enemy of the pool it goes at. By default the one it
     * would hurt most as the dice stand, the earlier slot on a tie; the simulated player answers with its attack value.
     */
    default Unit freeStrike(Fight f, Unit u, java.util.List<Unit> pool) {
        return hardest(f, u, pool);
    }

    /** The enemy of the pool a Strike of u's would hurt most as the dice stand, the earlier on a tie. */
    static Unit hardest(Fight f, Unit u, java.util.List<Unit> pool) {
        Unit best = null;
        double most = -1;
        for (Unit e : pool) {
            double x = Dice.expect(f.k, u, e, f.data.strike(), false);
            if (best == null || x > most) {
                best = e;
                most = x;
            }
        }
        return best;
    }

    /** A hero's card offer at an even level ({@link Run#cardOffer}): the slot it takes. By default the simulated player's pick, drawn with the offer. */
    default int card(Run run, CardRun.Offer offer) {
        return offer.slots().indexOf(offer.taken());
    }

    /** (THINGS) A bottle, and at whom: an enemy of the rank it is thrown at, one of the fallen, or null. */
    record Pour(dev.fragment.rpg.rules.growth.Treasure.Item bottle, Unit at) { }

    /** (THINGS) Which of {@link Fight#bottles} is opened, after {@link Quick#BOTTLE}. */
    default Pour bottle(Fight fight, Unit member) {
        return null;
    }

    /**
     * (GROWTH) A quick move before the action, when neither a potion nor a class power was the turn's quick action: one of
     * {@link Fight#quicks}, aimed; null for none.
     */
    default Order quickMove(Fight fight, Unit member) {
        return null;
    }

    /** (GROWTH) Something else to decide in the middle of a move. By default what the simulated player would do. */
    default int choose(Fight fight, dev.fragment.rpg.rules.growth.Choice c) {
        return c.wise();
    }

    /** (GROWTH) At whom a free blow goes that names nobody. By default where it is worth most, as the simulated player counts. */
    default Unit freeBlow(Fight f, Unit p, dev.fragment.rpg.rules.growth.Move s, java.util.List<Unit> pool) {
        return dev.fragment.rpg.rules.growth.Rounds.best(f.k, p, s, pool);
    }

    /** (GROWTH) The form a hero takes, and the spell that takes it. */
    record Form(String spell, String form) { }

    /** (GROWTH) A hero's three cards at an even level ({@link Run#growthOffer}): the slot it takes, or -1 to look again. By default the first. */
    default int card(Run run, dev.fragment.rpg.rules.growth.Picks.Offer offer) {
        return 0;
    }

    /** (GROWTH) A form after a mini-boss or a boss ({@link Run#evolving}). By default the first spell's first. */
    default Form form(Run run, dev.fragment.rpg.rules.growth.Picks.Evolving e) {
        String spell = e.spells().get(0);
        return new Form(spell, e.forms().get(spell).get(0));
    }

    /** An evolution after a mini-boss or a boss ({@link Run#evolution}): take it, or "Not now". By default taken, as the model's player does. */
    default boolean evolve(Run run, CardRun.Evolved e) {
        return true;
    }
}
