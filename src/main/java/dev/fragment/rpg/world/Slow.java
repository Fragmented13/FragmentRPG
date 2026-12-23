package dev.fragment.rpg.world;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * What of ours takes longer than a tick, in a boot with no client: -Dfragment.rpg.slow=1 (boot_here.py trial ... --slow). A thread of its own looks at what the worlds'
 * threads do every few milliseconds; a stretch of looks that all find the same call of ours is one piece of work, and the longest ones are
 * told at the end by the method they began in and the one most of their time went to. Without the property nothing of this runs.
 */
final class Slow {
    private Slow() { }

    static final String ASK = "fragment.rpg.slow";
    private static final long EVERY = 4, TICK = 33;
    private static final String OURS = "dev.fragment.rpg.";

    private static final class Stretch {
        long from, last, began, spent;
        String root;
        final Map<String, Integer> in = new HashMap<>();
    }

    /** ms: by the clock; own: what the processor gave it, the same on a busy machine. */
    private record Work(String root, String most, long ms, long own) { }

    private static final java.lang.management.ThreadMXBean CLOCK = java.lang.management.ManagementFactory.getThreadMXBean();

    private static final List<Work> LONG = new ArrayList<>();

    static void start() {
        Thread t = new Thread(() -> {
            Map<Thread, Stretch> now = new HashMap<>();
            List<Thread> worlds = List.of();
            long next = 0;
            while (true) {
                long at = System.nanoTime() / 1_000_000;
                if (at >= next) {
                    next = at + 1000;
                    worlds = Thread.getAllStackTraces().keySet().stream().filter(x -> x.getName().startsWith("WorldThread")).toList();
                }
                for (Thread w : worlds) look(w, now, at);
                try {
                    Thread.sleep(EVERY);
                } catch (InterruptedException e) {
                    return;
                }
            }
        }, "FragmentRPG slow");
        t.setDaemon(true);
        t.setPriority(Thread.MAX_PRIORITY);
        t.start();
    }

    private static void look(Thread w, Map<Thread, Stretch> now, long at) {
        StackTraceElement[] s = w.getStackTrace();
        String root = null, most = null;
        for (StackTraceElement e : s) if (e.getClassName().startsWith(OURS)) {
            if (most == null) most = name(e);
            root = name(e);
        }
        Stretch k = now.get(w);
        if (k != null && (root == null || !root.equals(k.root))) {
            if (k.last - k.from >= TICK || k.spent - k.began >= TICK / 3 * 1_000_000) {
                String top = k.in.entrySet().stream().max(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse("?");
                synchronized (LONG) {
                    LONG.add(new Work(k.root, top, k.last - k.from, (k.spent - k.began) / 1_000_000));
                }
            }
            now.remove(w);
            k = null;
        }
        if (root == null) return;
        if (k == null) {
            k = new Stretch();
            k.from = at;
            k.began = CLOCK.getThreadCpuTime(w.threadId());
            k.root = root;
            now.put(w, k);
        }
        k.last = at;
        k.spent = CLOCK.getThreadCpuTime(w.threadId());
        k.in.merge(most, 1, Integer::sum);
    }

    private static String name(StackTraceElement e) {
        return e.getClassName().substring(OURS.length()).replaceAll("\\$\\$Lambda.*", "") + "." + e.getMethodName().replaceAll("lambda\\$(\\w+)\\$\\d+", "$1");
    }

    /** The worst of it, a line each: how long the longest took, how often it was longer than a tick, where it began, where its time went. */
    static List<String> told(int n) {
        Map<String, List<Work>> by = new TreeMap<>();
        synchronized (LONG) {
            for (Work w : LONG) by.computeIfAbsent(w.root, k -> new ArrayList<>()).add(w);
        }
        List<List<Work>> all = new ArrayList<>(by.values());
        for (List<Work> l : all) l.sort((a, b) -> Long.compare(b.own, a.own));
        all.sort((a, b) -> Long.compare(b.getFirst().own, a.getFirst().own));
        List<String> out = new ArrayList<>();
        for (List<Work> l : all.subList(0, Math.min(n, all.size()))) {
            out.add(String.format("%d ms of work at most (%d by the clock), %d in the middle, seen %d times: %s, most of it in %s", l.getFirst().own, l.getFirst().ms, l.get(l.size() / 2).own, l.size(), l.getFirst().root, l.getFirst().most));
        }
        return out;
    }
}
