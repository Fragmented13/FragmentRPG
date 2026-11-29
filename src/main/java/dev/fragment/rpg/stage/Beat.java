package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

/** A named stretch of a segment: one action, a turn's start, a Burn's tick. Its cues lie between start and start + length. */
public final class Beat {
    public final String name;
    /** Whose action, turn or tick it is; null for a round's opening and the end. */
    public final Unit unit;
    /** True for an action: a skill, a move or a Guard. */
    public final boolean action;
    /** Milliseconds from the start of the segment. */
    public final int start;
    public final int length;
    /** When its settle begins: the next turn's ring may come from here on. -1 for a beat with no settle. */
    public final int settleAt;

    Beat(String name, Unit unit, boolean action, int start, int length, int settleAt) {
        this.name = name;
        this.unit = unit;
        this.action = action;
        this.start = start;
        this.length = length;
        this.settleAt = settleAt;
    }

    public int end() {
        return start + length;
    }

    @Override
    public String toString() {
        return name + " " + start + ".." + end();
    }
}
