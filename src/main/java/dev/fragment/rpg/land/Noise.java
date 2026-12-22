package dev.fragment.rpg.land;

/** Chance by place: the same seed and place always give the same number, whatever was asked before. */
public final class Noise {
    private Noise() { }

    /** A number from 0 to 1 (never 1) for one cell. */
    public static double cell(long seed, int x, int z) {
        long h = seed * 0x9E3779B97F4A7C15L + x * 0xC2B2AE3D27D4EB4FL + z * 0x165667B19E3779F9L;
        h = (h ^ (h >>> 32)) * 0xD6E8FEB86659FD93L;
        h = (h ^ (h >>> 29)) * 0xBF58476D1CE4E5B9L;
        h ^= h >>> 32;
        return (h >>> 11) * 0x1.0p-53;
    }

    /** Rolling chance from 0 to 1: hills about size blocks across. */
    public static double hills(long seed, double x, double z, double size) {
        double u = x / size, v = z / size;
        int i = (int) Math.floor(u), k = (int) Math.floor(v);
        double a = ease(u - i), b = ease(v - k);
        return (cell(seed, i, k) * (1 - a) + cell(seed, i + 1, k) * a) * (1 - b)
                + (cell(seed, i, k + 1) * (1 - a) + cell(seed, i + 1, k + 1) * a) * b;
    }

    private static double ease(double t) {
        return t * t * (3 - 2 * t);
    }
}
