package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.HytaleServer;
import com.hypixel.hytale.server.core.universe.world.events.AllWorldsLoadedEvent;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.growth.Growth;
import dev.fragment.rpg.stage.Rehearsal;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.TimeUnit;
import java.util.function.Consumer;

/**
 * Every evolution through a whole fight on this very server, with no client ({@link Rehearsal}): a line a form in the log, then what
 * failed. In a boot of the PC's VM: {@code -Dfragment.rpg.forms=1} plays them all once the worlds are loaded and stops the server
 * ({@code =Mage,Tank} those classes alone); in the game an admin's {@code /rpg check forms}. It plays with growth on whatever the
 * server's switch says, and changes nothing.
 */
final class FormsCheck {
    private FormsCheck() { }

    static final String ASK = "fragment.rpg.forms";

    static void start(RpgPlugin plugin) {
        plugin.getEventRegistry().register(AllWorldsLoadedEvent.class, e -> plugin.getTaskRegistry().schedule(() -> {
            try {
                String of = System.getProperty(ASK);
                run(s -> plugin.info("%s", s), of.isBlank() || of.equals("1") ? "" : of);
            } catch (RuntimeException | Error x) {
                plugin.info("FORMSCHECK FAILED: %s", x);
                x.printStackTrace();
            }
            if (System.getProperty(JourneyCheck.ASK) == null) HytaleServer.get().shutdownServer();     // (a robot's journey stops it itself)
        }, 2, TimeUnit.SECONDS));
    }

    /** Plays them on the calling thread, and says a line a form; how many failed. */
    static int run(Consumer<String> say, String classes) {
        Rules k = Rules.play();
        k.set("GROWTH", 2);
        RulesData data = RulesData.defaults();
        List<String> of = List.of(classes.toLowerCase(Locale.ROOT).split("[ ,]+")), bad = new ArrayList<>();
        long began = System.nanoTime();
        int n = 0;
        for (Growth.Form form : Rehearsal.forms(data)) {
            if (!classes.isBlank() && !of.contains(form.cls.toLowerCase(Locale.ROOT))) continue;
            Rehearsal.Line l = Rehearsal.play(k, data, form, 1000 + n++);
            say.accept("FORMSCHECK " + l.line());
            if (!l.ok()) bad.add(form.id);
        }
        if (n == 0) {
            say.accept("FORMSCHECK FAILED: no evolution of \"" + classes + "\"; the classes are Mage, Warrior, Tank, Healer, Ranger");
            return 1;
        }
        say.accept("FORMSCHECK " + (bad.isEmpty() ? "DONE: " : "FAILED: " + String.join(", ", bad) + "; ") + (n - bad.size()) + " of " + n + " evolutions played through a whole fight in "
                + (System.nanoTime() - began) / 1_000_000 + " ms, " + Fight.alive() + " fights left open; the server plays with growth " + (Rules.play().GROWTH != 0 ? "on" : "off"));
        return bad.size();
    }
}
