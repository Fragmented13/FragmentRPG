package dev.fragment.rpg.rules.points;

/** What a hero may put a point into, in the order they are shown (the model's {@code points.ATTRS}). */
public enum Attribute {
    MIGHT, MIND, VITALITY, SPIRIT, AGILITY, LUCK;

    /** The word the data files and a saved journey use. */
    public final String word = name().toLowerCase(java.util.Locale.ROOT);

    /** The attribute of this word; null for none. */
    public static Attribute of(String word) {
        for (Attribute a : values()) if (a.word.equals(word)) return a;
        return null;
    }
}
