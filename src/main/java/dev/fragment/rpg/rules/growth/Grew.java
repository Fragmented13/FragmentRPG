package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.List;

/**
 * One thing growth did in a fight, told as it happens ({@link dev.fragment.rpg.rules.FightLog#grew}): what a card, a form or
 * a trophy did, whose it is, to whom, with its numbers. What today's rules already tell (a roll, a hit, a status a move
 * brings, a Payback) is told as today; this is everything beside it.
 *
 * @param what   what happened ({@link What} says which of the fields below it fills)
 * @param by     the hero whose card or form it is; null for what is nobody's (a body that steps back)
 * @param src    the card's, form's or trophy's name, for the word over the hero; null with {@code by}
 * @param on     the body it happens to
 * @param other  the second body: where it came from, who is taken in its place
 * @param thing  what was laid, has changed or is over
 * @param rank   the rank it is about
 * @param n      the first number, {@code m} the second: 0 where the kind names none
 * @param word   a word: a status, a mark's name, a move's name
 * @param faces  faces of dice
 * @param bodies several bodies
 * @param line   the fight log's own line, the reference model's to the letter; null when the log says nothing
 */
public record Grew(What what, Unit by, String src, Unit on, Unit other, Thing thing, UnitDef.Rank rank, int n, int m, String word,
                   int[] faces, List<Unit> bodies, String line) {

    /** Everything growth tells, in groups. Of each: when it is told, then its fields. */
    public enum What {
        // ---- a move's shape: each is told before the rolls it announces
        /** The move is cast once more, at the next place, with a die of its own. n: which one (2: the second); word: the spell. */
        EXTRA,
        /** The move comes back through those it passed, the hindmost first, on the die's other side. n: that side. */
        BACK,
        /** The move is cast again, free (a card's row, the hero's lucky number). word: the move; on: at whom, if a body was named. */
        AGAIN,
        /** The next die beats the last: he spins again. n: the new die; m: the last. */
        SPINS,
        /** The next die does not: he stops. n, m: as above. */
        SPIN_STOPS,
        /** The dice of one throw, all of them, before any is read; a face two of them show is a pair and crits. faces: in the order they are read. */
        DICE,
        /** A flip turned a die that is no attack roll (a spin's, a throw's, a contest's, a mend's, a wall's, a waiting blow's). n: the face it was; m: the face it is. */
        FLIPPED,
        /** A blow that costs nothing follows, by {@code by}. word: the spell (Strike, Shield Bash, Heavy Blow); on: at whom. */
        FREE,
        /** A cast that waited lands now; its rolls follow. thing: it. */
        LANDS,
        /** A lasting cast comes again; its rolls follow. thing: it. */
        COMES_AGAIN,
        /** What sat on a body that fell dives on the next. on: the next; other: the fallen. */
        DIVES,
        /** His die against the enemy's. on: the enemy; n: his total; m: its total, -1 when it shows no attack and has no die; word: "won" or "lost". */
        CONTEST,
        /** A blow rolled earlier falls. n: the die it falls on; thing: it. */
        BLOW_FALLS,
        /** The move takes another hero's element. other: whose; word: the element. */
        BORROWS,
        /** The die she did not keep flies as a second arrow. n: that die; on: at whom. */
        BOTH_DICE,
        /** His Strike swings a second time. on: at whom. */
        SWINGS_AGAIN,

        // ---- where bodies stand
        /** A body is thrown or dragged into a rank. on; rank: where it stands now. */
        MOVED,
        /** A body of the back rank takes a thrown one's place. on; other: whose place; rank: where it stands now. */
        STANDS_IN,
        /** A body that held another's place steps back to its own. on; rank: its own. */
        STEPS_BACK,
        /** A moved body spends its action walking back. on; rank: its own. */
        WALKS_BACK,
        /** A hero runs out of everyone's reach (no line). on. */
        RUNS_OUT,
        /** ... and is back at his place. on. */
        RUNS_HOME,

        // ---- damage and health
        /** Damage without a roll. on; n: how much; m: health left; word: "hit", "bleeds" (a barb), "link" (it suffers with another), "carried" (left over from a kill), "fire", "light" (the ground it stands on). */
        HARM,
        /** A Burn bites at once, off its turn. on; n; m: health left. */
        BURNS,
        /** Afterglow on one enemy more. on; n; m: health left. */
        ECHO,
        /** A blow that would have felled a member leaves it at 1. on; word: "undying" (the band's light), "cling" (his own) or "candle" (THINGS: n turns more, then it falls if nobody mended it). */
        CAUGHT,
        /** Health given. on; n: how much it truly gained; m: health now; word: "soak" when its shield gives it, "leftover" when what is left of one does, "wound" when an enemy gives back what it took, else null; other: that enemy. */
        MENDED,
        /** The band's health is shared out evenly. n: the share each has now, in hundredths. */
        EVENED,
        /** A fallen member stands up as if it never fell. on; n: health now. */
        STANDS_UP,
        /** A shield is put on a member by a card or a row (a shield spell's own is told as today). on; n: its size. */
        SHIELDED,
        /** A shield that bursts ends over their front rank; HARM on each follows. on: its bearer; word: "broken" or "over". */
        SHIELD_BURSTS,
        /** A broken shield goes on. on: to whom; other: from whom; n: its size. */
        SHIELD_JUMPS,
        /** A stone shield grows as its bearer's turn starts. on; n: its size now. */
        SHIELD_GROWS,
        /** A blow is split over the band. on: whom it was at; n: the blow; m: into how many parts. */
        SPLIT,
        /** What a blow would take waits, over the member. on; n: this wound. */
        WOUND_WAITS,
        /** The wounds that waited land together. on; n: what they do; m: health left. */
        WOUNDS_LAND,
        /** ... or are gone: none was left standing. on. */
        WOUNDS_GONE,
        /** She pays with health what mana she misses. on; n: health paid; m: health left. */
        PAID_BLOOD,

        // ---- what a body has on it
        /** A status laid by a card, a form's row or a borrowed light. on; word: burn, chill, buffet, stagger, dazzle; n: its turns. */
        STATUS,
        /** Ills end. on; word: their names, a comma between. */
        ILLS_END,
        /** A Burn has gained a flame (no line). on; n: how many it has. */
        FLAMES,
        /** A Burn jumps to another body. on: to whom; other: from whom. */
        BURN_JUMPS,
        /** An ill breaks as a blow of its own; the roll follows. on; word: the ill. */
        ILL_BREAKS,
        /** A mark is put on a body ({@link Mark}). on; word: its name; n: its turns, 99: until it is used. */
        WEARS,
        /** An enemy is a Ranger's quarry by a card's doing (the spell's own is told as today). on; word: what that does, as its form has it (low, pack, trail, bounty), or null; n: its turns. */
        MARKED,
        /** A mark goes. on; word: its name; n: 1 it was used up (the ice breaks, the weak blow was struck), 0 its time was over. */
        SHEDS,
        /** An enemy loses its next action. on; n: 1 when it is a big one, which keeps it: its next move does less; word: why, when the card says (null: none). */
        LOSES_TURN,
        /** An enemy holds back: it does nothing at its next turn, unless it is hurt first. on. */
        HOLDS_BACK,
        /** An enemy slips on ice: its attack is lost. on; n: its die. */
        SLIPS,
        /** An enemy is swallowed: it is gone. on. */
        SWALLOWED,
        /** An enemy rolls whether it runs; one that runs is out of the fight, nobody's kill. on; n: its die; word: "runs" or "stays". */
        DARES,
        /** Pips come off a told blow. on; n: how many; word: the told blow. */
        PIPS,
        /** A plate comes off an enemy and is his. on; n: its Armour now; m: his. */
        PLATE,
        /** He takes the move an enemy shows. on; word: the move. */
        STOLEN,
        /** An enemy's shown blow turns to another member. on; other: to whom. */
        TURNS_TO,

        // ---- dice that lie, wait, or do nothing
        /** An enemy's or a member's next die is known: it hangs over it. on; n: the face. */
        DIE_HELD,
        /** A member takes a die that lies open for its roll. on: who takes it; other: the enemy it hung over, null: the band's own; n: the face. */
        DIE_TAKEN,
        /** A hero turns an enemy's die. on: the enemy; n: the face it was; m: the face it is. */
        DIE_TURNED,
        /** Faces of the enemies' dice are shut. n: 1 to this do nothing, 0: each die must beat the one before; word: "band" or "him"; thing: the wall. */
        FACES_SHUT,
        /** An enemy's die beats the wall, which is over. on; n: its die. */
        WALL_BEATEN,
        /** Faces of a hero's die turn gold. on; faces: all that are gold now. */
        GOLD,
        /** A hero's lucky number is set. on; n. */
        NUMBER,
        /** Somebody rolled it: a free bolt follows. on: the hero; other: at whom. */
        LUCKY,
        /** A mend is rolled for. n: the die; m: what it counts for. */
        MEND_ROLL,
        /** A face that hit him is cut into his shield. on; n: the face. */
        SCAR,

        // ---- what a member gains
        /** Mana back. on; n. */
        MANA,
        /** A die added to its next roll. on; n: the die's sides. */
        OWED,
        /** Its next roll keeps the higher of two dice. on. */
        KEEN,
        /** A flip back; a sidestep more. on. */
        FLIP_BACK, SIDESTEP_BACK,
        /** A loose stone circles him. on; n: how many. */
        STONE,
        /** A stone breaks in place of the blow. on; n: how many are left. */
        STONE_BREAKS,
        /** His stones fly; their rolls follow. on: at whom the first goes; n: how many. */
        STONES_FLY,
        /** Its Signature fills. on; n: to this. */
        CHARGE,
        /** Its next move costs nothing. on. */
        FREE_MOVE,
        /** He acts at once, out of his turn. on; n: how often (0: as his card has it). */
        ACTS_NOW,
        /** One more action this turn. on. */
        ONE_MORE,
        /** The class power is not used up. on; word: Onrush or Steady. */
        POWER_KEPT,
        /** He wears a creature's trick from the next fight on. on; word: the trophy's name; other: the creature. */
        TROPHY,
        /**
         * (THINGS) A thing did what no other kind here tells; {@code by} whose it is, {@code src} which (a weapon, a charm, a relic, a bottle). on: on whom;
         * word: what. "first": it acts before everyone in round 1. "taunt": every blow at one goes at it; n: its turns. "empty": its mana is gone.
         * "stores": n waits for her next mend. "rests": no turn in this round. "loaded": its shot is ready again. "sparks": n of them wait for its next
         * Strike. "out": the turn it was left is over, and it falls. "crit": what a hit alone would not be; on: who is hit. "crown": a blow of n at on
         * does nothing. "opens": a bottle of the belt is opened; rank: the enemies' it is thrown at, on: one of the fallen it is for.
         * (Everything else a thing does comes as the kind that tells it, with the thing's name as {@code src}.)
         */
        THING,

        // ---- what lies, stands or waits
        /** Something is laid ({@link Thing}: its kind, whose it is, where, how long). thing; on, other, rank: as it has them; n: its count. */
        LAID,
        /** Its count has changed: a wall lost a row, a banner's die grew, a fuse swelled, an open die climbed, the great shield took a blow. thing; n: the count now; m: what was taken; on: who did it. */
        COUNTS,
        /** It is over. thing; n: 1 used up or broken, 0 its turns are out. */
        OVER,
        /** A beast beside the band strikes; its roll follows. thing; word: the beast's name; on: at whom. */
        STRIKES,
        /** An enemy moves under a watch and is shot first; the roll follows. on; thing: the watch. */
        WATCHED,
        /** Lightning on a rank; its roll follows. rank. */
        LIGHTNING,
        /** An ally's blow drives a waiting shaft in: it does more. on. */
        DEEPER,

        // ---- what an enemy's move meets on its way
        /** Its move comes to nothing. on; word: the move. */
        NOTHING,
        /** Its blow at one whom a veil hides strikes at nothing: no roll, and its action is spent. on; other: whom it was at. */
        STRIKES_NOTHING,
        /** It strikes with bare hands. on. */
        BARE_HANDS,
        /** Its blow lands on its own side. on; bodies: on whom. */
        TURNS_ON,
        /** It cannot see its prey and turns to another. on; other: to whom. */
        LOSES_SIGHT,
        /** It falls into the pit; HARM follows. on. */
        FALLS_IN,
        /** One hero takes a blow meant for several, or for another. on: the hero; other: the enemy. */
        TAKES_ALONE,
        /** A held body stands in the way of the blow. on: that body; other: who holds it. */
        IN_THE_WAY,
        /** An enemy that was called out strikes at once at the hero; its roll follows. on; other: the hero. */
        COMES_AT,

        // ---- the log's own
        /** A line for the log alone; there is nothing to show. */
        NOTE
    }

    /** An event being written: its fields, then {@link #say}, {@link #line} or {@link #quiet} sends it. */
    static final class Note {
        private final Field f;
        private final What what;
        private final Unit by;
        private final String src;
        private Unit on, other;
        private Thing thing;
        private UnitDef.Rank rank;
        private int n, m;
        private String word;
        private int[] faces;
        private List<Unit> bodies;

        Note(Field f, What what, Unit by, String src) {
            this.f = f;
            this.what = what;
            this.by = by;
            this.src = src;
        }

        Note on(Unit x) {
            on = x;
            return this;
        }

        Note other(Unit x) {
            other = x;
            return this;
        }

        Note thing(Thing x) {
            thing = x;
            return this;
        }

        Note rank(UnitDef.Rank x) {
            rank = x;
            return this;
        }

        Note n(int x) {
            n = x;
            return this;
        }

        Note m(int x) {
            m = x;
            return this;
        }

        Note word(String x) {
            word = x;
            return this;
        }

        Note faces(int... x) {
            faces = x;
            return this;
        }

        Note bodies(List<Unit> x) {
            bodies = List.copyOf(x);
            return this;
        }

        /** Sends it with the card's own line: whose, which, what happened. */
        void say(String text) {
            line("    " + by.name + "'s " + src + ": " + text);
        }

        /** Sends it with a line of its own. */
        void line(String text) {
            f.log.grew(new Grew(what, by, src, on, other, thing, rank, n, m, word, faces, bodies, text));
        }

        /** Sends it; the fight log says nothing. */
        void quiet() {
            line(null);
        }
    }
}
