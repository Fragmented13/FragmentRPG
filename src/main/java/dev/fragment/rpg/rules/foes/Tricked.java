package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Unit;

import java.util.Locale;

/**
 * Something one of the lands' creatures did, or something that was done to its trick, the moment it happens: health, places and marks are
 * already changed. {@link dev.fragment.rpg.rules.FightLog#tricked} is told of each, beside what every fight tells ({@code action},
 * {@code hit}, {@code fell} ...). The page for whoever shows them is {@code docs/design/enemies-events.md}.
 *
 * @param on    whose it is, or whom it happens to
 * @param other the other one it is about, or null
 * @param n     its number, 0 for none
 * @param left  health left, 0 where nothing is said of it
 * @param word  its word (what was taken, which rank, a move's name), or null
 * @param line  the text log's line, the model's to the letter; not for the player, who reads {@link Foes#over}
 */
public record Tricked(What what, Unit on, Unit other, int n, int left, String word, String line) {
    /** Its fields: on, other, n, left, word as each says. */
    public enum What {
        /** A creature joins their side; it shows a move when the next round starts. on: it; other: who brought it. */
        JOINS,
        /** It leaves; nobody felled it and nothing that waits for a fall happens. on. */
        LEAVES,
        /** The Sentry has thrown and stands in its front row, without its spear. on. */
        ARMS,
        /** It has the spear again and stands in its back row. on. */
        ARMED,
        /** The Witch kneels: the others roll up to 4 higher until she is hit. on. */
        KNEELS,
        /** She chants on. on. */
        CHANTS,
        /** A hit has stopped her; she shows Gets Up and loses that turn. on. */
        HUSHED,
        /** A turn in which it does nothing. on; word: the move. */
        RESTS,
        /** A thread ties a hero to the Spider: he can aim at nobody else. on: the Spider; other: he. */
        TIES,
        /** The thread is gone (a hit on the Spider, fire, its fall, his fall, another Spider's thread). on: the Spider. */
        CUT,
        /** The Stalker stays in the band's back row. on. */
        LANDS_AMONG,
        /** A hit throws it back to its own place; what it showed is gone, it shows Claw. on. */
        DRIVEN_OUT,
        /** The Mosshorn ran into a guard: it loses its next turn. on; other: who stood there. */
        CRASHES,
        /** A cloud lies on one of the band's rows for two of the Spirit's turns: no mana comes in there. on; word: front or back. */
        SPORES,
        /** Fire or lightning blew it off. on: the Spirit. */
        CLEARED,
        /** Its time is over, or the Spirit fell. on. */
        SETTLED,
        /** A Root Spirit gives Hedera health as her turn starts. on: she; other: the Spirit; n; left: her health now. */
        FED,
        /** Its root has fed Hedera as often as it can: nothing more comes from this one. on: the Spirit. */
        DRY,
        /** Hedera was staggered: nothing grows, and the Stagger is used up. on. */
        SPROUT_LOST,
        /** The Chieftain is at half health: what he showed is gone, every hit on him is critical. He shows Stays Down till each of the band who stands has had a turn (a Guard is one), then Rises. on. */
        FALLS_TO_HIS_KNEES,
        /** He stands up: Bloodrage from now on. on. */
        RISES,
        /** A Scrapper lost its nerve: it cowers on its next turn unless it is hurt. on. */
        SCARED,
        /** The Thief has a potion, or all the mana of the hero it hit. on; other: he; word: what. */
        STEALS,
        /** The Thief packs up; it is gone on its next turn. on. */
        PACKS,
        /** It fell with it: the band has it back, and more. on; word: what. */
        LOOT_BACK,
        /** The Lobber was hit: the bomb goes off at its feet; an own hurt follows for each of its row. on. */
        DROPS_IT,
        /** Its own side hurt it: the bomb, the mace, a throw. on; n; left. */
        OWN_HURT,
        /** The Miner's pick is stuck: it loses its next turn, and attacks on it keep the better of two dice. on. */
        STICKS,
        /** It lost the turn and has its pick again; the move it showed waits. on. */
        PULLS_FREE,
        /** A hit on the door. on; n: how many it still takes. */
        DOOR,
        /** The door is gone; the Guardian loses its next turn. on. */
        DOOR_BREAKS,
        /** The Burner's fire goes from one hero to the one beside him. on: from whom; other: to whom. */
        JUMPS,
        /** A burning hero guarded: the fire is out. on: he. */
        OUT,
        /** The Toad's tongue has a hero of the back row; he stands in the front row till his next turn ends. on: the Toad; other: he. */
        PULLED,
        /** An enemy's shown blow goes for the hero who was pulled forward. on; other: he. */
        TURNS_TO,
        /** He is let go and stands in his own row again. on: the hero. */
        STEPS_BACK,
        /** The Golem is one step hotter. on; n: 1 to 3. */
        HEATS,
        /** It has spun, or its spin was broken: it is cold. on. */
        COOLS,
        /** Ice on hot iron: cold, easier to hit, its next turn lost. on. */
        CRACKS,
        /** The Feastmaster rings; a joins follows. on. */
        RINGS,
        /** The dinner arrives; the bearer leaves after it. on: the bearer; other: the Feastmaster; n; left. */
        SERVES,
        /** The bearer fell first: every hero who stands heals. on: the bearer. */
        THE_BAND_EATS,
        /** There is nobody left to throw: the turn is lost and he is easier to hit. on. */
        LOOKS_ROUND,
        /** He picks up the goblin beside him; the roll follows, then own hurt on the goblin. on; other: the goblin. */
        TOSSES,
        /** He is at half health: from now on he throws his goblins. on. */
        ENOUGH,
        /** The Larva is gone and a Crawler of full health stands in its place. on: the Larva; other: the Crawler. */
        HATCHES,
        /** The Crawler is under the ground: nobody can aim at it. on. */
        GOES_UNDER,
        /** The one it will come up under is another now. on; other: that hero. */
        FEELS,
        /** The one it felt guards: it feels nobody. on. */
        FEELS_NOBODY,
        /** It comes up beneath nobody, and stands again. on. */
        FINDS_NOBODY,
        /** The Spectre is mist again as its turn starts. on. */
        FADES,
        /** It has struck and is solid till its next turn starts. on. */
        SOLID,
        /** The Eye looks at another hero now. on: the Eye; other: he. */
        STARES,
        /** The Headsman's mark is over another hero now. on: the Fiend; other: he. */
        HANGS_OVER,
        /** A fallen enemy stands again, with nothing on it; it shows a move when the next round starts. on: the Necromancer; other: it; n: its health. */
        CALLS_BACK,
        /** She called and nobody can come (or their side is full). on. */
        NOBODY_TO_CALL,
        /** The Bear's hide knows another kind now. on; word: fire, ice, earth, storm, light, blade, arrow, spell. */
        LEARNS,
        /** The Guardian stays bent over after its slam: all blows land in full, hits draw the sword. on. */
        BENDS,
        /** Its turn starts and it is stone again. on. */
        STRAIGHTENS,
        /** The sword came a bit further out. on; n: hits still to go. */
        NOTCH,
        /** The sword is out: the Guardian leaves their side and stands with the band from now on. on: it; other: the hero who drew it. */
        FREED,
        /** The Guardian was broken before the sword was out: nobody will help. on. */
        RUBBLE,
        /** A round starts and the freed giant strikes one of their front row. on: whom; n; left. */
        HELPS,
        /** The others of the band have fallen: from here on this one hits harder and is hit harder (Rules.LAST). on: the member. */
        LAST;

        /** The model's name for it. */
        public final String key = name().toLowerCase(Locale.ROOT).replace('_', ' ');
    }

    /** The word that stands over the body for a moment (22 letters at the most); empty where the picture says it. */
    public String over(Foes foes) {
        return foes.over(what).replace("{n}", String.valueOf(n)).replace("{m}", String.valueOf(word));
    }
}
