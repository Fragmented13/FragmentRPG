package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Telling;

import java.util.function.IntFunction;

/**
 * Shows what a call of the journey did (foot.Telling) for as long as it takes to read: a die tumbles into its dish ({@link Throws}, the same stone as a
 * fight's), and how it went and what came of it stand beside it. The rules have rolled already: the tumbling is only for the eye.
 */
final class Tablet {
    /** How long a die is in the air, ms. */
    static final long ROLL = 900;
    /** How long it is read at least, at most, and for each letter, ms. */
    static final long LEAST = 2200, MOST = 8000, LETTER = 42;

    private final OnFoot o;
    /** The one that shows now: a newer one takes its place. Until when it stands, and from when a click says it is read: never before a die has lain a moment. */
    private long shown, until, readable;
    /** How long it stands at least before a click sends it off, ms. */
    static final long SEEN = 450;

    Tablet(OnFoot o) {
        this.o = o;
    }

    private long later;

    /** What is shown next begins so much later: a crest that stands in its place has to go first. */
    void after(long ms) {
        later = System.currentTimeMillis() + ms;
    }

    /** When what stands there has been read; past where nothing does. */
    long until() {
        return until;
    }

    /** The player has read it (a click, a number key). */
    void read() {
        if (System.currentTimeMillis() >= readable) away();
    }

    /** It goes at once: a fight begins. */
    void away() {
        if (System.currentTimeMillis() >= until) return;
        shown++;
        until = 0;
        UICommandBuilder cmd = new UICommandBuilder();
        PageView.untell(cmd);
        o.hud.send(cmd);
    }

    /** How long a telling stands, its die's turning in it. */
    static long time(Telling t) {
        int letters = length(t.who()) + length(t.word()) + length(t.sum()) + t.chips().size() * 6;
        for (String l : t.lines()) letters += l.length();
        return (t.faces().isEmpty() ? 0 : ROLL) + Math.max(LEAST, Math.min(MOST, 900 + LETTER * letters));
    }

    private static int length(String s) {
        return s == null ? 0 : s.length();
    }

    /** Shows it from now on; how long that takes, ms. */
    long show(Telling t, IntFunction<PageView.Seat> seats) {
        long id = ++shown, from = Math.max(System.currentTimeMillis(), later), ms = time(t);
        dev.fragment.rpg.stage.Throw die = PageView.thrown(t);
        until = from + ms;
        readable = from + (die != null ? ROLL : 0) + SEEN;
        o.runners.add(new Runner() {
            /** What is drawn: -1 nothing yet, 0 the die in the air, then a step after another as it lies. */
            int drawn = -1;

            @Override
            public boolean run(long now) {
                if (shown != id) return false;
                long at = now - from;
                if (at < 0) return true;
                UICommandBuilder cmd = new UICommandBuilder();
                if (at >= ms) {
                    PageView.untell(cmd);
                    o.hud.send(cmd);
                    return false;
                }
                if (die != null && at < ROLL) {
                    if (drawn < 0) {
                        PageView.tell(cmd, o.kit, t, true, seats);
                        Throws.air(cmd, o.kit, Throws.TABLET, die);
                    }
                    if (drawn < 0 || at > ROLL - Throws.AIR) {                  // it turns over the dish, then comes down
                        Throws.fall(cmd, o.kit, Throws.TABLET, die, (at - ROLL + Throws.AIR) / (double) Throws.AIR);
                        o.hud.send(cmd);
                    }
                    drawn = 0;
                    return true;
                }
                int step = die == null ? 0 : (int) Math.min(Throws.LAST, (at - ROLL) / 45);
                if (step + 1 <= drawn) return true;
                if (drawn < 1) {
                    PageView.tell(cmd, o.kit, t, false, seats);
                    if (die != null) Throws.lie(cmd, o.kit, Throws.TABLET, die);
                }
                if (die != null) Throws.settle(cmd, o.kit, Throws.TABLET, die, step, false);
                o.hud.send(cmd);
                drawn = step + 1;
                return true;
            }
        });
        return until - System.currentTimeMillis();
    }
}
