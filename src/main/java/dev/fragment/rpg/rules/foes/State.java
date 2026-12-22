package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * How a creature's trick stands. What a field holds is its trick's own affair: a count, is it on, about whom, what is left, a word. (The
 * page for the stage lists them; what a player is told of it is {@link Tricks#word}.)
 */
public final class State {
    /** The creature, as the lands' data has it; null for one they do not know. */
    public final Foes.Creature kind;
    public int n, left;
    public boolean on;
    public Unit who;
    public String what;
    /** A Root Spirit: how often its root has fed Hedera. */
    public int fed;
    /** The Chieftain on his knees: the seats that have had a turn since. */
    public final List<Integer> had = new ArrayList<>(0);
    /** What its last roll read, by the slot of whom it was read on: a degree, after every sidestep. */
    final Map<Integer, Integer> read = new TreeMap<>();

    State(Foes.Creature kind) {
        this.kind = kind;
    }

    /** As it is when a fight starts, or the creature is made. */
    static State fresh(Foes.Creature kind, Trick trick) {
        State s = new State(kind);
        if (trick != null) switch (trick) {
            case DOOR -> s.left = kind.count("door");
            case HATCHES -> s.left = kind.count("turns");
            case STONE -> s.left = kind.count("notches");
            case FED -> s.left = kind.count("grows");
            default -> { }
        }
        return s;
    }
}
