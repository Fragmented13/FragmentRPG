package dev.fragment.rpg.home;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The base as whoever builds it in blocks asks about it: which level a place stands at, over what the gold arrow hangs, and what stands
 * about because it was won or found. A player's own is their book's; {@link Shown} is a tester's, its levels set by hand.
 */
public interface Base {
    /** The eight places one raises, by their keys, in the order of the builder's board. home.json's "places" and base.json's have the same keys. */
    List<String> PLACES = List.of("yard", "forge", "library", "kitchen", "still", "hall", "ship", "light");

    /** What else has a page and may have an arrow: Barnaby's board, the table by the gate, Amos's list, the mirror by the fire, Pockets' stall. */
    List<String> STATIONS = List.of("board", "table", "list", "mirror", "stall");

    /** The highest level of a place. */
    int TOP = 3;

    /** 0: a marked-out plot; 1 to {@link #TOP}: what stands there. */
    int level(String place);

    /** Does the gold arrow stand over it: over a place, a station, or one of the band by class ("Tank") who has a point to place? */
    boolean news(String what);

    /** What was found or won so far, by name or id, the first first: "weapon", "charm", "bottle", "relic", "boss" (whose trophy stands in the hall), "foe" (everyone beaten once). */
    List<String> found(String kind);

    /** How much of a kind of stuff lies in the stores now ("timber", "stone", "crystal"): the heaps beside the builder's board grow with it. */
    default int stuff(String kind) {
        return 0;
    }

    /** A base as a tester wants to see it: levels set by hand over another's; whatever is not set is the other's. */
    final class Shown implements Base {
        private final Base own;
        private final Map<String, Integer> levels = new HashMap<>(), stuff = new HashMap<>();
        private final Map<String, Boolean> arrows = new HashMap<>();

        /** own: the book behind it; null: nothing is built, there is no news and nothing was found. */
        public Shown(Base own) {
            this.own = own;
        }

        public Shown set(String place, int level) {
            if (!PLACES.contains(place)) throw new IllegalArgumentException("no place is called " + place);
            levels.put(place, Math.max(0, Math.min(TOP, level)));
            return this;
        }

        @Override
        public int level(String place) {
            Integer l = levels.get(place);
            return l != null ? l : own == null ? 0 : own.level(place);
        }

        /** The arrow over something, or over it no more, for a look at it. */
        public Shown point(String what, boolean there) {
            arrows.put(what, there);
            return this;
        }

        @Override
        public boolean news(String what) {
            Boolean b = arrows.get(what);
            return b != null ? b : own != null && own.news(what);
        }

        @Override
        public List<String> found(String kind) {
            return own == null ? List.of() : own.found(kind);
        }

        /** So much lies in the stores, for a look at it. */
        public Shown heap(String kind, int many) {
            stuff.put(kind, many);
            return this;
        }

        @Override
        public int stuff(String kind) {
            Integer n = stuff.get(kind);
            return n != null ? n : own == null ? 0 : own.stuff(kind);
        }
    }
}
