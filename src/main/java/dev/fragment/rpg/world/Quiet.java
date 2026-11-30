package dev.fragment.rpg.world;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.LongAdder;
import java.util.function.Consumer;

/**
 * Failures the plugin carries on through (a clip a model does not have, a particle system that is not loaded): the
 * first of each kind at each place goes to the log, the rest are only counted. /rpg quiet lists them. Copied in spirit
 * from the fishing plugin's Quiet.
 */
final class Quiet {
    private Quiet() { }

    private static final Map<String, LongAdder> SEEN = new ConcurrentHashMap<>();
    private static volatile Consumer<String> warn = s -> { };

    static void init(Consumer<String> sink) {
        warn = sink;
    }

    static void once(String where, Throwable t) {
        String key = where + " | " + (t == null ? "?" : t.getClass().getSimpleName() + ": " + t.getMessage());
        LongAdder n = SEEN.computeIfAbsent(key, k -> new LongAdder());
        n.increment();
        if (n.sum() == 1) warn.accept(key);
    }

    /** A note with no exception: a name that is missing, say. Logged once. */
    static void note(String what) {
        LongAdder n = SEEN.computeIfAbsent(what, k -> new LongAdder());
        n.increment();
        if (n.sum() == 1) warn.accept(what);
    }

    static String report() {
        if (SEEN.isEmpty()) return "Nothing has failed.";
        StringBuilder b = new StringBuilder();
        SEEN.entrySet().stream().sorted(Map.Entry.comparingByKey())
                .forEach(e -> b.append(e.getValue().sum()).append("x  ").append(e.getKey()).append('\n'));
        return b.toString().trim();
    }
}
