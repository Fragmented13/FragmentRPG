package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.List;

/**
 * What lands at one moment of a segment, read back from its cues: who struck, with which move, whom it reached and how it
 * came out. A sound cue says only "hit" and an element; what a hit sounds like depends on all of this. Nothing is decided
 * here: the numbers, the sounds and the plates of that moment say it already.
 */
public final class Blow {
    /** How it came out, the dullest first: a result further down the list is always meant to be heard louder. */
    public enum Result { MISS, GRAZE, LIGHT, HEAVY, CRIT, KILL }

    /** Who made the move; null where no action is playing (a trap, a Burn's tick). */
    public final Unit by;
    /** The move's name in the rules; null as above. */
    public final String move;
    /** The element the stage gives it (plain, fire, ice, ...). */
    public final String element;
    /** Milliseconds from the start of the segment. */
    public final int at;
    /** Everyone it reached at this moment, whoever took the most first; those it missed come last. */
    public final List<Unit> whom;
    /** How many of them it missed. */
    public final int missed;
    /** The strongest of the results. */
    public final Result result;
    /** The move is a heavy one by its weight (actions.json weights), however it came out. */
    public final boolean heavy;
    /** The one who struck ran to it, so it was struck with what they hold or are; else it flew. */
    public final boolean dash;
    /** A shield took some of it, and a shield was used up by it. */
    public final boolean soaked, broke;

    private Blow(Unit by, String move, String element, int at, List<Unit> whom, int missed, Result result, boolean heavy, boolean dash, boolean soaked, boolean broke) {
        this.by = by;
        this.move = move;
        this.element = element;
        this.at = at;
        this.whom = List.copyOf(whom);
        this.missed = missed;
        this.result = result;
        this.heavy = heavy;
        this.dash = dash;
        this.soaked = soaked;
        this.broke = broke;
    }

    /** A blow by itself, of no fight: for a check that plays how each sounds. dash: struck by hand; else it flew. */
    public static Blow sample(String element, Result result, boolean heavy, boolean dash) {
        return new Blow(null, null, element, 0, List.of(), result == Result.MISS ? 1 : 0, result, heavy, dash, false, false);
    }

    /** The one it lands on the hardest; null if it reached nobody. */
    public Unit first() {
        return whom.isEmpty() ? null : whom.get(0);
    }

    /** What lands at a moment; null if no blow does (a mend, a ward, nothing). */
    public static Blow at(Segment seg, int at) {
        Unit by = null;
        String move = null, element = null;
        List<Unit> hit = new ArrayList<>(), missed = new ArrayList<>();
        double most = -1;
        Result result = null;
        boolean heavy = false, crit = false, kill = false, soaked = false, broke = false, any = false;
        for (Cue c : seg.cues) {
            if (c.at < at) continue;
            if (c.at > at) break;
            switch (c.kind) {
                case NUMBER -> {
                    switch (c.what) {
                        case "miss" -> {
                            any = true;
                            missed.add(c.unit);
                        }
                        case "damage", "graze", "crit", "struck" -> {
                            any = true;
                            if (c.what.equals("graze") && result == null) result = Result.GRAZE;
                            else if (!c.what.equals("graze")) result = Result.LIGHT;
                            double n = Double.isNaN(c.to) ? 0 : c.to;
                            if (n > most) hit.add(0, c.unit);
                            else hit.add(c.unit);
                            most = Math.max(most, n);
                            if (c.text != null) element = c.text;
                        }
                        default -> { }
                    }
                }
                case SOUND -> {
                    switch (c.what) {
                        case "hit", "miss" -> element = element == null ? c.text : element;
                        case "hit-heavy" -> heavy = true;
                        case "hit-crit" -> crit = true;
                        case "hit-kill" -> kill = true;
                        default -> { }
                    }
                }
                case PLATE -> {
                    if (c.what.equals("shield") && c.from > c.to) {
                        soaked = true;
                        broke |= c.to <= 0;
                    }
                }
                default -> { }
            }
        }
        if (!any) return null;
        Beat b = seg.action(at);
        boolean dash = false;
        if (b != null) {
            by = b.unit;
            move = b.move;
            for (Cue c : seg.cues) {
                if (c.at >= b.end()) break;
                if (c.at >= b.start && c.kind == Cue.Kind.MOVE && c.what.equals("dash") && c.unit == by) dash = true;
            }
        }
        if (hit.isEmpty()) result = Result.MISS;
        else if (kill) result = Result.KILL;
        else if (crit) result = Result.CRIT;
        else if (result != Result.GRAZE && heavy) result = Result.HEAVY;
        List<Unit> whom = new ArrayList<>(hit);
        whom.addAll(missed);
        return new Blow(by, move, element == null ? "plain" : element, at, whom, missed.size(), result, heavy, dash, soaked, broke);
    }

    /** Every blow that lands within an action, in order. */
    public static List<Blow> of(Segment seg, Beat action) {
        List<Blow> out = new ArrayList<>();
        int last = -1;
        for (Cue c : seg.cues) {
            if (c.at < action.start || c.at == last) continue;
            if (c.at >= action.end()) break;
            boolean lands = c.kind == Cue.Kind.SOUND && (c.what.equals("hit") || c.what.equals("miss"));
            if (!lands) continue;
            last = c.at;
            Blow b = at(seg, c.at);
            if (b != null) out.add(b);
        }
        return out;
    }

    @Override
    public String toString() {
        StringBuilder b = new StringBuilder().append(at).append(' ').append(by == null ? "-" : by.name).append(' ').append(move).append(' ').append(element).append(' ').append(result);
        for (Unit u : whom) b.append(' ').append(u.name);
        return b.append(heavy ? " heavy" : "").append(dash ? " dash" : "").append(soaked ? " soaked" : "").append(broke ? " broke" : "").toString();
    }
}
