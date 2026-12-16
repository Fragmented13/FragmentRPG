package dev.fragment.rpg.world;

import java.util.concurrent.atomic.AtomicBoolean;

/**
 * At most one tick of a fight waits on the world's thread (the review of Dec 16, F7): the ticker queues one only when
 * the last has started, so a slow world does not pile ticks up behind a slow one. Plain, for the test.
 */
final class TickGate {
    private final AtomicBoolean queued = new AtomicBoolean();

    /** True if a tick may be queued now (none is waiting); the caller then queues exactly one. */
    boolean claim() {
        return queued.compareAndSet(false, true);
    }

    /** The queued tick has started (or could not be queued): the next may be queued. */
    void release() {
        queued.set(false);
    }
}
