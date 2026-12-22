package dev.fragment.rpg.rules.foes;

import java.util.Locale;

/** What a creature does that no other does: seen before it matters, with an answer the band can give. The data names it by its {@link #id}. */
public enum Trick {
    /** Trork Sentry: throws its spear at the back rank, then stands unarmed in its front rank till its next turn. */
    SPEAR,
    /** Trork Doctor Witch: kneels; the others add a d4 to every roll until she is hit; she loses a turn getting up. */
    CHANT,
    /** Spider: ties the hardest hitter to it; his blows reach only the Spider till it is hit, or touched by fire. */
    THREAD,
    /** Fen Stalker: leaps among the back rank and stays; shots and spells from there keep the lower die; a hit drives it out. */
    AMONG,
    /** Mosshorn: a told run down a front hero and the one behind; if the front one guards it crashes and loses a turn. */
    LINE,
    /** Root Spirit: a cloud on one rank for two of its turns; no mana comes in there; fire or storm clears it. */
    SPORES,
    /** Hedera: each Root Spirit gives her health as her turn starts, unless she burns; she calls more. */
    FED,
    /** Trork Chieftain: at half health on his knees till each of the band has had a turn, every hit a crit; then Bloodrage. */
    KNEEL,
    /** Goblin Scrapper: when another falls it cowers for its next turn, once a fight; hurt, it is up again. */
    NERVE,
    /** Goblin Thief: takes a potion (or a hero's mana) and is gone two turns later; felled in time it gives it back, and more. */
    LOOT,
    /** Goblin Lobber: a told bomb; one hit and it goes off in its own rank. */
    FUSE,
    /** Goblin Miner: a Downstrike that does not hit sticks: a turn lost, two dice against it. */
    STUCK,
    /** Goblin Guardian: nobody in its back rank can be aimed at and it takes half, till three hits break the door. */
    DOOR,
    /** Goblin Burner: a hero it set on fire passes the fire to one beside him, unless he guards, which puts it out. */
    FIRE,
    /** Goblin Mace: a told swing on both front ranks, its own too, then a turn of rest. */
    BOTH,
    /** Magma Toad: pulls a back-rank hero to the front till his next turn ends; every blade still to come goes for him. */
    PULLS,
    /** Firesteel Golem: hotter each turn; takes little cold and much hot; white hot it spins; ice cracks it while it glows. */
    IRON,
    /** Feastmaster: bearers bring him food; at half health he throws his own goblins, and is lost without one. */
    FEAST,
    /** Goblin Food Bearer: serves on its next turn and leaves; felled first, the band eats. */
    DISH,
    /** Void Larva: a Void Crawler as its third turn starts. */
    HATCHES,
    /** Void Crawler: out of reach under the ground; comes up beneath the last member who did anything but guard. */
    UNDER,
    /** Voidtaken Goblin: a Larva crawls out as it falls, unless a crit or light felled it. */
    INSIDE,
    /** Void Spectre: blades and arrows only graze it, but for the turn after it has struck. */
    MIST,
    /** Void Eye: stares at whoever struck it last; its side rolls two dice, the higher, against that member. */
    STARE,
    /** Void Necromancer: a told call brings the last of them to fall back at half health, each once. */
    CALLS,
    /** Void Tentacle: blades reach nobody else in its front rank while it stands. */
    WAY,
    /** Void Fiend: a told blow that lands on whoever has the smallest share of health when it lands. */
    WEAKEST,
    /** Voidtaken Bear: a blow of the same kind as the last one that landed only grazes it. */
    LEARNS,
    /** Void Guardian: takes half; bent for a turn after its slam, each hit draws the blade out of its chest; drawn, it stands with the band. */
    STONE,
    /** Great Void Eye: the stare, and Tentacles in the way. */
    WITHIN;

    /** The word the data uses. */
    public final String id = name().toLowerCase(Locale.ROOT);

    static Trick of(String id) {
        for (Trick t : values()) if (t.id.equals(id)) return t;
        return null;
    }
}
