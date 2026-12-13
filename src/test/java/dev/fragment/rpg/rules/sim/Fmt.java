package dev.fragment.rpg.rules.sim;

import java.math.BigDecimal;
import java.math.RoundingMode;

/**
 * Numbers printed the way the model's Python prints them, so the two outputs can be compared character for character.
 * Python rounds the exact value of the number, a half going to the even digit ("%.1f" of 5.25 is 5.2); Java's own
 * format rounds a half up (5.3).
 */
public final class Fmt {
    private Fmt() { }

    /** Python's "%{width}.{dec}f". */
    public static String f(double x, int width, int dec) {
        return pad(new BigDecimal(x).setScale(dec, RoundingMode.HALF_EVEN).toPlainString(), width);
    }

    /** Python's "%{width}d". */
    public static String d(long v, int width) {
        return pad(Long.toString(v), width);
    }

    /** Right-aligned in width; a negative width is left-aligned, as "%-6s". */
    public static String pad(String s, int width) {
        int w = Math.abs(width);
        if (s.length() >= w) return s;
        String fill = " ".repeat(w - s.length());
        return width < 0 ? s + fill : fill + s;
    }
}
