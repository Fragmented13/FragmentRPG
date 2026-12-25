package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;

/**
 * A mark a body wears ({@link Unit#worn}, by {@link #name}): who laid it, which card or form, how many of its bearer's own
 * turns it lasts ({@link #UNTIL_USED}: until it is used), and what it carries. Read it; only the rules change it.
 */
public final class Mark {
    /** {@link #turns} of a mark that lasts until it is used. */
    public static final int UNTIL_USED = 99;

    // on an enemy
    /** Its next roll keeps the lower of two dice, however long it waits for it. (A member may be made clumsy too.) */
    public static final String CLUMSY = "clumsy";
    /** Shut in ice: its next action is lost, or the next hit on it is a crit and frees it. */
    public static final String FROZEN = "frozen";
    /** It floats till its next action is over: if that is a blade's, it is lost. */
    public static final String FLOAT = "float";
    /** No spell, arrow, mend or told blow at its next action. */
    public static final String HUSH = "hush";
    /** The move it shows is gone. */
    public static final String VOID = "void";
    /** Its die is cracked: 11 to 20 do nothing, for {@link #x} rolls more. */
    public static final String CRACKED = "cracked";
    /** Its next blow lands on its own side, for {@link #x} of it. */
    public static final String TURNCOAT = "turncoat";
    /** Its next attack is struck with bare hands: {@link #x} of a plain blow. */
    public static final String BARE = "bare";
    /** A barb in it: {@link #n} of them; each time it begins an attack it loses x of her Power for each, {@link #left} times more. */
    public static final String BARB = "barb";
    /** A Burn on it that warms the band while it lasts. */
    public static final String HEARTH = "hearth";
    /** Its next blow at one goes at {@link #by}. */
    public static final String GOADED = "goaded";
    /** Shot as it moved: this move can only graze. */
    public static final String PINNED = "pinned";
    /** It acts last for the rest of the fight. */
    public static final String NAILED = "nailed";
    /** It has walked back to its rank: it is not moved again while this lasts. */
    public static final String BRACED = "braced";
    /** It stands in the front rank in the place of {@link #place}. */
    public static final String STANDS_IN = "stands in";
    /** Its Stagger was kept: it is not toppled again until it has acted. */
    public static final String TOPPLED = "toppled";

    // on a member
    /** A die of {@link #x} sides on every attack roll of its own. */
    public static final String LENT = "lent";
    /** Whoever strikes next at it is Clumsy. */
    public static final String WARY = "wary";
    /** Whoever strikes at him alone is Clumsy. */
    public static final String JEER = "jeer";
    /** Nobody aims at her. (THINGS) One that lasts until it is used counts her attacks: {@link #n} are left. */
    public static final String UNSEEN = "unseen";
    /** Its rolls keep the higher of two dice, and so do blows at it. */
    public static final String WILD = "wild";
    /** What blows would take from its health waits ({@link #wounds}). */
    public static final String WAITS = "waits";

    public final String name;
    public final Unit by;
    public final String src;
    /** Turns of its bearer's left; {@link #UNTIL_USED}. */
    public int turns;
    public double x;
    public int n, left;
    /** STANDS_IN: whose place it holds. */
    public Unit place;
    /** WAITS: the wounds written down, in order. */
    public final List<Wound> wounds = new ArrayList<>(0);
    /** WAITS: the cards' layers: a mend if none was written down; a ward for another if some landed; no status meanwhile. */
    boolean leftover;
    double wander;
    int stead;
    /** UNSEEN: the use of a move it has counted last. */
    Cast cast;

    /** A wound that waits: whose blow, how much. */
    public record Wound(Unit from, double amount) { }

    Mark(String name, int turns, Unit by, String src) {
        this.name = name;
        this.turns = turns;
        this.by = by;
        this.src = src;
    }

    Mark x(double x) {
        this.x = x;
        return this;
    }

    @Override
    public String toString() {
        return name + (turns < UNTIL_USED ? " " + turns : "");
    }
}
