package dev.fragment.rpg.rules;

/**
 * One modifier of a unit's numbers (the model's u.mods entries, Dec 16): {@code {"key": K, "add": x}}, {@code "mul"} or
 * {@code "set"}. What it changes is read by {@link Param}. An upgrade, a subclass's price or a trait will give them; no
 * unit has one yet.
 */
public record Mod(String key, Op op, double value) {
    public enum Op { ADD, MUL, SET }

    public static Mod add(String key, double x) {
        return new Mod(key, Op.ADD, x);
    }

    public static Mod mul(String key, double x) {
        return new Mod(key, Op.MUL, x);
    }

    public static Mod set(String key, double x) {
        return new Mod(key, Op.SET, x);
    }
}
