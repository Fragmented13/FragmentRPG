package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.List;

/**
 * Which of the lines handed out shows now: one at a time, by the clock ({@link Voice.Said#at}). A HUSH takes away what shows and
 * whatever would have begun while it lasts. Plain, so that a test plays a whole run through the very class the screen is drawn from.
 */
public final class Saying {
    private final List<Voice.Said> laid = new ArrayList<>();
    /** The player has read it: gone before its time. */
    private Voice.Said read;

    public void lay(List<Voice.Said> all) {
        for (Voice.Said s : all) {
            if (s.kind() == Voice.Kind.HUSH) laid.removeIf(x -> x.kind() != Voice.Kind.HUSH && within(s, x));
            else if (laid.stream().anyMatch(h -> h.kind() == Voice.Kind.HUSH && within(h, s))) continue;
            laid.add(s);
        }
        laid.sort(java.util.Comparator.comparingLong(Voice.Said::at));
    }

    private static boolean within(Voice.Said hush, Voice.Said s) {
        return s.at() >= hush.at() && s.at() < hush.end();
    }

    public void lay(Voice.Said one) {
        if (one != null) lay(List.of(one));
    }

    /** The line that shows at this time, or null; the same one for as long as it does. What is over is forgotten. */
    public Voice.Said at(long now) {
        Voice.Said on = null;
        for (Voice.Said s : laid) {
            if (s.at() > now) break;
            on = s.kind() != Voice.Kind.HUSH && now < s.end() ? s : null;       // one begins as the one before it ends or is cut off
        }
        Voice.Said shows = on;
        laid.removeIf(s -> s.end() <= now || s.kind() != Voice.Kind.HUSH && s.at() <= now && s != shows);
        return on == read ? null : on;
    }

    /** Lines of a talk still to come after the one that shows. */
    public boolean goesOn(long now) {
        for (Voice.Said s : laid) if (s.kind() == Voice.Kind.TALK && s.at() > now) return true;
        return false;
    }

    /** The player has read it: what shows goes, and what follows it comes so much earlier. How much, in ms; 0 if nothing shows. */
    public long next(long now) {
        Voice.Said on = at(now);
        if (on == null) return 0;
        long first = Long.MAX_VALUE;
        for (Voice.Said s : laid) if (s.kind() == Voice.Kind.TALK && s.at() > now) first = Math.min(first, s.at());
        read = on;
        if (first == Long.MAX_VALUE) return Math.max(1, on.end() - now);
        long early = first - now;
        laid.replaceAll(s -> s.kind() == Voice.Kind.TALK && s.at() > now ? new Voice.Said(s.kind(), s.by(), s.unit(), s.text(), s.tag(), s.ms(), s.trigger(), s.at() - early) : s);
        return Math.max(1, early);
    }

    /** What is still to come of a talk comes so much later. */
    public void hold(long now, long ms) {
        laid.replaceAll(s -> s.kind() == Voice.Kind.TALK && s.at() > now - ms ? new Voice.Said(s.kind(), s.by(), s.unit(), s.text(), s.tag(), s.ms(), s.trigger(), s.at() + ms) : s);
    }

    /**
     * Something else has the screen, so long since the last call: what is said in passing meanwhile passes unheard; the keeper's word and a talk wait, and the line that
     * showed is said again from its beginning once the screen is free.
     */
    public void waits(long now, long ms) {
        laid.removeIf(s -> s.kind() != Voice.Kind.HUSH && s == read || s.kind() == Voice.Kind.BARK && s.at() <= now);
        long late = ms;
        for (Voice.Said s : laid) if (s.kind() != Voice.Kind.HUSH && s.at() <= now) {
            late = now + 1 - s.at();
            break;
        }
        long by = late;
        laid.replaceAll(s -> s.kind() == Voice.Kind.HUSH || s.kind() == Voice.Kind.BARK ? s : new Voice.Said(s.kind(), s.by(), s.unit(), s.text(), s.tag(), s.ms(), s.trigger(), s.at() + by));
        laid.sort(java.util.Comparator.comparingLong(Voice.Said::at));
    }

    /** The player passed over a scene so long: what was laid for after it comes so much sooner, and the quiet kept for it is over. */
    public void sooner(long now, long ms) {
        laid.replaceAll(s -> {
            boolean waits = s.at() > now, quiet = s.kind() == Voice.Kind.HUSH && !waits;
            long at = waits ? Math.max(now + 1, s.at() - ms) : s.at();
            int lasts = quiet ? (int) Math.max(0, s.end() - ms - s.at()) : s.ms();
            return waits || quiet ? new Voice.Said(s.kind(), s.by(), s.unit(), s.text(), s.tag(), lasts, s.trigger(), at) : s;
        });
    }

    /** What has not begun by now never comes ({@link Voice#cut}). */
    public void cut(long now) {
        laid.removeIf(s -> s.kind() != Voice.Kind.HUSH && s.at() > now);
    }

    /** Nothing is said any more, and nothing is to come. */
    public void clear() {
        laid.clear();
    }

    /** Neither a line to come nor one that shows. */
    public boolean empty() {
        for (Voice.Said s : laid) if (s.kind() != Voice.Kind.HUSH && s != read) return false;
        return true;
    }
}
