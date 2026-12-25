package dev.fragment.rpg.rules.growth;

/** A hero's own numbers that only growth reads, by name, and what they are without a card or a thing (the model's OWN). */
public enum Own {
    /** How many Burns of the hero's one body holds, all on one clock. */
    BURN_FLAMES(1),
    /** So many turns longer a Burn that a row lays (a move's own is changed by "turns@kw:burn"). */
    BURN_MORE(0),
    /** Her Chill's spell rolls the enemy's next die at once: 1 seen, 2 she may take it, 3 any hero may. */
    HELD_DIE(0),
    /** Afterglow: on one enemy more; with the spell's status; on 1 to this too. */
    ECHO_MORE(0), ECHO_KW(0), ECHO_LOW(0),
    /** Her first face of a fight is her number: 1 on heroes' dice, 2 enemies' too, 3 the faces beside it. */
    LUCKY(0),
    /** 1: on her own spell's die the spell comes again in place of the bolt. */
    LUCKY_SPELL(0),
    /** A spell paid with health: 1 once a fight, 2 always, 3 and it is keen. */
    OVERDRAW(0),
    /** Health paid so stands round her as a shield of this many times it. */
    STONE_BLOOD(0),
    /** Her light answers others' marks: 1 Chill, 2 and Stagger, 3 her Strike too. */
    PRISM(0),
    /** 1: whoever strikes next at one her Mend mended is Clumsy; 2: failing, dazzled; 3: Circle, Vigil too. */
    WARY(0),
    /** Vigils a round. */
    VIGIL_COUNT(1),
    /** 1: Daybreak is a quick action. */
    DAWN_QUICK(0),
    /** A potion as a quick action: 1 at an ally, 2 at an enemy too, 3 the first one each fight is free. */
    THROW_POTION(0),
    /** Flips more for this fight alone, from its start. */
    FLIP_FREE(0),
    /** 1: a low face her flip turns away is an enemy's next roll, a high one the most hurt ally's. */
    FLIP_FATE(0),
    /** 1: a shield cast as a quick action covers the caster too, at half. */
    QUICK_SELF(0),
    /** Quarries at once; 1: a fallen one's mark jumps; 1: each fight starts with one. */
    MARK_COUNT(1), MARK_JUMPS(0), MARK_OPENS(0),
    /** Follow Shots a round; 1: an ally's kill calls one; 1: hers that kills does. */
    FOLLOW_COUNT(1), FOLLOW_KILLS(0), FOLLOW_CHAIN(0),
    /** 1: a crit of anyone's on her quarry calls one. */
    FOLLOW_CRIT(0),
    /** Her arrow that hits nobody: 1 its mana back, 2 her next shot is keen, 3 a graze counts as well. */
    NEXT_TIME(0),
    /** 1: each fight starts with a free Strike of hers. */
    OPENING(0),
    /** The die she does not keep flies too: 1 on Steady, 2 on any two dice, 3 and Steady comes back. */
    BOTH_DICE(0),
    /** Her sidestep: 1 she shoots back, 2 nobody aims at her, 3 it may save the one beside her. */
    LIGHT_FEET(0),
    /** Payback for a neighbour; times a round; into either rank. */
    PAYBACK_BESIDE(0), PAYBACK_COUNT(1), PAYBACK_REACH(0),
    /** An Onrush that fells: 1 comes back, 2 gives a third action, 3 one more for each. */
    HOT_BLOOD(0),
    /** Brought under half health he acts at once: 2 half of what he deals mends him, 3 again under a fifth. */
    LAST_STRAW(0),
    /** 1: that turn is an Onrush. */
    LAST_RUSH(0),
    /** Strike and spell in turn: 1 the Strike swings twice, 2 the spell costs half, 3 the fourth beat crits. */
    BEATS(0),
    /** A missed face turns gold: 1 with those beside it, 2 a graze's too, 3 till a camp; 1: the band's. */
    GOLD(0), GOLD_SHARED(0),
    /** 1: a reaction of his does not use up the ill. */
    KEEP_ILL(0),
    /** So many times a fight a blow that would fell him leaves 1. */
    CLING(0),
    /** Dice more for a wall he rolls. */
    WALL_DICE(0),
    /** 1: while he taunts, blows on a rank come at him alone too. */
    TAUNT_RANKS(0),
    /** 1: a goaded enemy's blow at him is Clumsy. */
    GOAD_CLUMSY(0),
    /** Loose stones at a fight's start (three at most at once). */
    STONES(0),
    /** While he guards, 1 his rank has his Armour, 2 the whole band his Armour and Ward. */
    GUARD_PHALANX(0),
    /** 1: Step In covers him as well. */
    STEP_SELF(0),
    /** A face that hit him never does again: 1 him, 2 his rank, 3 the band. */
    SCARS(0),
    // (THINGS) what only a thing gives (Gear)
    /** His Strike throws a spark of each turn, so many at most. */
    SPARKS(0),
    /** 1: his Strike must be loaded again after each shot: any other move does it. */
    LOADED(0),
    /** 1: what fells him leaves him one turn first, once a fight. */
    LAST_ACT(0),
    /** 1: what he drinks the friend who needs it most has too. */
    SHARE_DRINK(0),
    /** 1: his hits are crits, and hits on him. */
    ALL_CRIT(0),
    /** 1: two actions in round 1, none in round 2. */
    RUSH(0),
    /** 1: the first blow of a fight that would take SIDE_AT of a member's health does nothing. */
    CROWN(0);

    /** What it is without a card. */
    public final double plain;

    Own(double plain) {
        this.plain = plain;
    }

    /** The number of this name, or null. */
    static Own find(String name) {
        for (Own o : values()) if (o.name().equals(name)) return o;
        return null;
    }
}
