package dev.fragment.rpg.rules;

import java.util.List;

/**
 * What a fight begins with beside its two sides (the journey): how the enemies were met; for an ambush the enemy the first
 * blow struck and the seat whose blow it was (-1: none); and what waits for the band at this start (an event's words, a
 * cooked supper's mana, a sharpened blade), in order.
 */
public record Opening(Met met, int struck, int seat, List<Start> starts) {
    /** One thing a member starts the fight with (the model's ev_start). share: MANA's, of its pool; it may be below 0. SHIELD's is how much it takes. */
    public record Start(What what, int seat, double share) { }

    public enum What { MANA, EDGE, CHILL, STAGGER, SHIELD }

    public static final Opening PLAIN = new Opening(Met.SEEN, -1, -1, List.of());

    /** The Dungeon's ambush, or none: what a fight of a run of stages begins with. */
    static Opening of(boolean ambush) {
        return ambush ? new Opening(Met.CAUGHT, -1, -1, List.of()) : PLAIN;
    }
}
