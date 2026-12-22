package dev.fragment.rpg.stage;

import java.util.IdentityHashMap;
import java.util.Map;

/**
 * How fast time runs for one player while several things ask for it: a hit's stop, and the slow fall of a boss that begins as
 * that stop ends (a tick early or late, as the server's ticks fall). Each asks for its own speed and says when it is done;
 * the slowest ask holds, and with none left time runs. So nobody sets time going over somebody else's ask, and whatever
 * ends the fight ends them all ({@link #clear}).
 */
public final class Pace {
    private final Map<Object, Double> asks = new IdentityHashMap<>();

    /** who wants time to run at this speed (0 to 1) from now on, whoever else asks; returns the speed it runs at. */
    public double ask(Object who, double speed) {
        asks.put(who, Math.max(0, Math.min(1, speed)));
        return speed();
    }

    /** who is done with it; returns the speed it runs at. */
    public double done(Object who) {
        asks.remove(who);
        return speed();
    }

    /** Nobody asks any more: time runs. */
    public void clear() {
        asks.clear();
    }

    public double speed() {
        double slowest = 1;
        for (double s : asks.values()) slowest = Math.min(slowest, s);
        return slowest;
    }
}
