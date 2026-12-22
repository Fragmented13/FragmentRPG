package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.foot.Telling;

import java.util.function.IntFunction;

/**
 * Shows what a call of the journey did (foot.Telling) for as long as it takes to read: a die turns, lands on its number, and how it
 * went and what came of it stand beside it. The numbers it turns through are only for the eye: the rules have rolled already.
 */
final class Tablet {
    /** How long a die turns, and how long each number of it stands, ms. */
    static final long ROLL = 900, FACE = 75;
    /** How long it is read at least, at most, and for each letter, ms. */
    static final long LEAST = 2200, MOST = 8000, LETTER = 42;

    private final OnFoot o;
    /** The one that shows now: a newer one takes its place. */
    private long shown;

    Tablet(OnFoot o) {
        this.o = o;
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

    /** Which number a turning die shows at its i-th face: never the same twice running, and the last is not the one it lands on. */
    static int face(int i, int kept) {
        int n = 1 + Math.floorMod(kept * 7 + i * 13, 20);
        return n == kept ? 1 + n % 20 : n;
    }

    /** Shows it from now on; how long that takes, ms. */
    long show(Telling t, IntFunction<PageView.Seat> seats) {
        long id = ++shown, from = System.currentTimeMillis(), ms = time(t);
        boolean die = !t.faces().isEmpty();
        o.runners.add(new Runner() {
            int drawn = -1;

            @Override
            public boolean run(long now) {
                if (shown != id) return false;
                long at = now - from;
                boolean over = at >= ms;
                int want = over ? Integer.MAX_VALUE : die && at < ROLL ? (int) (at / FACE) : 1000;
                if (want == drawn) return true;
                drawn = want;
                UICommandBuilder cmd = new UICommandBuilder();
                if (over) PageView.untell(cmd);
                else PageView.tell(cmd, o.kit, t, want < 1000 ? face(want, t.kept()) : 0, seats);
                o.hud.send(cmd);
                return !over;
            }
        });
        return ms;
    }
}
