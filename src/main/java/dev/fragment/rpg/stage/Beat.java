package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

/** A named stretch of a segment: one action, a turn's start, a Burn's tick. Its cues lie between start and start + length. */
public final class Beat {
    public final String name;
    /** Whose action, turn or tick it is; null for a round's opening and the end. */
    public final Unit unit;
    /** True for an action: a skill, a move or a Guard. */
    public final boolean action;
    /**
     * The action's name in the rules (Bite, Frost Bolt, Guard); null for a beat that is no action. With the unit it
     * says whose blow a hit is: the world side shows a wolf's Bite as claws and a Trork's as a chop.
     */
    public final String move;
    /** Milliseconds from the start of the segment. */
    public final int start;
    public final int length;
    /** When its settle begins: the next turn's ring may come from here on. -1 for a beat with no settle. */
    public final int settleAt;
    /** For a scene a run shows once: what the run remembers of it when it is over ({@link Moments#key}); null for any other beat. */
    public final String once;

    Beat(String name, Unit unit, String move, int start, int length, int settleAt) {
        this(name, unit, move, start, length, settleAt, null);
    }

    Beat(String name, Unit unit, String move, int start, int length, int settleAt, String once) {
        this.name = name;
        this.unit = unit;
        this.action = move != null;
        this.move = move;
        this.start = start;
        this.length = length;
        this.settleAt = settleAt;
        this.once = once;
    }

    /** Is this a scene (rpg/moments.json)? It may be cut short, and it is over by the clock whatever becomes of its cues. */
    public boolean scene() {
        return name.startsWith(StagePlayer.SCENE);
    }

    public int end() {
        return start + length;
    }

    @Override
    public String toString() {
        return name + " " + start + ".." + end();
    }
}
