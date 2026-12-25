package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Page;

import java.util.function.BiConsumer;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/**
 * A page's three motions, in steps the caller's own runners send, as the bar slides: its parts come in as it opens, what it asks for
 * shows itself when a press had nothing to do, and a card that is taken goes to the middle, bursts into its light and stands there a moment before what
 * follows happens. Nothing of the rules waits on the first two; the third asks them only once it is over, so that a player who leaves
 * meanwhile has taken nothing.
 */
final class PageCue {
    private PageCue() { }

    static final int STEPS = 6;
    /** How long a page takes to come in, a taken card to the middle, and how long it stands there, ms. */
    static final long IN = 260, GO = 220, STAND = 900;
    /** What a page asks for shows itself: how long the wave through its choices takes, ms, and in how many steps. */
    static final long POINT = 640;
    static final int WAVE = 16;

    /** Which step of so many ms it is, 0 to STEPS. */
    static int step(long since, long ms) {
        return step(since, ms, STEPS);
    }

    private static int step(long since, long ms, int steps) {
        return (int) Math.max(0, Math.min(steps, 1 + since * steps / ms));
    }

    /** The page comes in. still: nothing newer has been drawn over it (a card raised, another page). */
    static Runner enter(Kit kit, Page page, long from, Consumer<UICommandBuilder> send, BooleanSupplier still) {
        return play(from, IN, STEPS, send, still, (cmd, t) -> PageView.enter(cmd, kit, page, t));
    }

    /** What the page asks for shows itself, one choice after the other; it ends as the page lay. still: as above. */
    static Runner point(Kit kit, Page page, long from, Consumer<UICommandBuilder> send, BooleanSupplier still) {
        return play(from, POINT, WAVE, send, still, (cmd, t) -> PageView.point(cmd, kit, page, t));
    }

    private static Runner play(long from, long ms, int steps, Consumer<UICommandBuilder> send, BooleanSupplier still, BiConsumer<UICommandBuilder, Double> draw) {
        return new Runner() {
            int done;

            @Override
            public boolean run(long now) {
                if (!still.getAsBoolean()) return false;
                int want = step(now - from, ms, steps);
                if (want <= done) return true;
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                draw.accept(cmd, done / (double) steps);
                send.accept(cmd);
                return done < steps;
            }
        };
    }

    /** A page with the four on it comes in (PageView.fourth), over what has been laid of it already; with less motion it stands at once. still: it is open yet. */
    static Runner opens(Kit kit, PageView.Four page, long from, Consumer<UICommandBuilder> send, BooleanSupplier still) {
        return new Runner() {
            long was = 0;

            @Override
            public boolean run(long now) {
                if (!still.getAsBoolean()) return false;
                long ms = Math.min(now - from, PageView.FOUR_IN);
                if (ms < PageView.FOUR_IN && ms - was < TICK) return true;
                UICommandBuilder cmd = new UICommandBuilder();
                PageView.fourth(cmd, kit, page, was, ms);
                was = ms;
                send.accept(cmd);
                return ms < PageView.FOUR_IN;
            }
        };
    }

    /** How often what moves about a taken card is drawn, ms. */
    static final int TICK = 45;

    /** The card taken goes to the middle, and its light bursts (PageView.taken); it stands there a moment; then is done, once. still: the question still stands (nobody left, no newer page). */
    static Runner take(Kit kit, Look look, Page.Cards page, int card, long from, boolean calm, Consumer<UICommandBuilder> send, BooleanSupplier still, Runnable then) {
        long moves = PageView.moves(page, calm);
        return new Runner() {
            int done = -1;

            @Override
            public boolean run(long now) {
                if (!still.getAsBoolean()) return false;
                long ms = Math.min(now - from, moves);
                int want = (int) (ms / TICK) + (ms == moves ? 1 : 0);
                if (want > done) {
                    done = want;
                    UICommandBuilder cmd = new UICommandBuilder();
                    PageView.taken(cmd, kit, look, page, card, ms, calm);
                    send.accept(cmd);
                }
                if (now - from < moves + STAND) return true;
                then.run();
                return false;
            }
        };
    }
}
