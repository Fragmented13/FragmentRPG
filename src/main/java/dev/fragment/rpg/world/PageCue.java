package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Page;

import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/**
 * A page's two motions, in steps the caller's own runners send, as the bar slides: its parts come in as it opens, and a card that is
 * taken goes to the middle and stands there a moment before what follows happens. Nothing of the rules waits on the first; the second
 * asks them only once it is over, so that a player who leaves meanwhile has taken nothing.
 */
final class PageCue {
    private PageCue() { }

    static final int STEPS = 6;
    /** How long a page takes to come in, a taken card to the middle, and how long it stands there, ms. */
    static final long IN = 260, GO = 220, STAND = 900;

    /** Which step of so many ms it is, 0 to STEPS. */
    static int step(long since, long ms) {
        return (int) Math.max(0, Math.min(STEPS, 1 + since * STEPS / ms));
    }

    /** The page comes in. still: nothing newer has been drawn over it (a card raised, another page). */
    static Runner enter(Kit kit, Page page, long from, Consumer<UICommandBuilder> send, BooleanSupplier still) {
        return new Runner() {
            int done;

            @Override
            public boolean run(long now) {
                if (!still.getAsBoolean()) return false;
                int want = step(now - from, IN);
                if (want <= done) return true;
                done = want;
                UICommandBuilder cmd = new UICommandBuilder();
                PageView.enter(cmd, kit, page, done / (double) STEPS);
                send.accept(cmd);
                return done < STEPS;
            }
        };
    }

    /** The card taken goes to the middle; then is done, once. still: the question still stands (nobody left, no newer page). */
    static Runner take(Kit kit, Page.Cards page, int card, long from, Consumer<UICommandBuilder> send, BooleanSupplier still, Runnable then) {
        return new Runner() {
            int done;

            @Override
            public boolean run(long now) {
                if (!still.getAsBoolean()) return false;
                int want = step(now - from, GO);
                if (want > done) {
                    done = want;
                    UICommandBuilder cmd = new UICommandBuilder();
                    PageView.taken(cmd, kit, page, card, done / (double) STEPS);
                    send.accept(cmd);
                }
                if (now - from < GO + STAND) return true;
                then.run();
                return false;
            }
        };
    }
}
