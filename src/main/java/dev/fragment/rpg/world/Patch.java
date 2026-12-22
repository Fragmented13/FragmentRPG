package dev.fragment.rpg.world;

import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;

/** Cells to be written into a land, by their place in it; of two words on one cell the last counts. */
final class Patch {
    /** What is done with each cell that was asked for. */
    interface Each {
        void cell(int x, int y, int z, int id, int turn);
    }

    /** An id that is no block: the cell is filled with still water. */
    static final int WATER = -2;

    private final Map<Long, int[]> cells = new LinkedHashMap<>();
    /** Cells that growth is not cleared from any more: they were cleared, or what stands there now is ours. */
    private final Set<Long> held = new HashSet<>();

    static long key(int x, int y, int z) {
        return ((long) x & 0x3ffffff) << 38 | ((long) z & 0x3ffffff) << 12 | y & 0xfff;
    }

    static int x(long k) {
        return (int) (k >> 38);
    }

    static int z(long k) {
        return (int) (k << 26 >> 38);
    }

    static int y(long k) {
        return (int) (k & 0xfff);
    }

    /** Sets a cell; ids below 0 (a name this version does not know) are left out. */
    void set(int x, int y, int z, int id, int turn) {
        if (id >= 0) cells.put(key(x, y, z), new int[]{id, turn});
    }

    /** Ground that is laid here: no tree that is taken later takes it along. */
    void lay(int x, int y, int z, int id) {
        set(x, y, z, id, 0);
        hold(x, y, z);
    }

    void water(int x, int y, int z) {
        cells.put(key(x, y, z), new int[]{WATER, 0});
    }

    /** Empties a cell, unless it is held. */
    void clear(int x, int y, int z) {
        if (hold(x, y, z)) cells.put(key(x, y, z), new int[]{0, 0});
    }

    /** Nothing is cleared from this cell from now on. False if that was so already. */
    boolean hold(int x, int y, int z) {
        return held.add(key(x, y, z));
    }

    boolean holds(int x, int y, int z) {
        return held.contains(key(x, y, z));
    }

    /** What a cell is asked to be: an id, WATER, or null where nothing is asked. */
    Integer at(int x, int y, int z) {
        int[] c = cells.get(key(x, y, z));
        return c == null ? null : c[0];
    }

    int size() {
        return cells.size();
    }

    boolean isEmpty() {
        return cells.isEmpty();
    }

    void each(Each e) {
        for (Map.Entry<Long, int[]> c : cells.entrySet()) e.cell(x(c.getKey()), y(c.getKey()), z(c.getKey()), c.getValue()[0], c.getValue()[1]);
    }
}
