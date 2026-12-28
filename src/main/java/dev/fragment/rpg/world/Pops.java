package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;

/**
 * A blow's number and its word where it lands (Pops.ui), in digits cut as pictures: larger than the game's own, and larger still
 * for a crit. Each comes in small, swells past its size and settles, stands, then rises and is gone, in steps the server sends;
 * it follows the body it belongs to while the camera moves. Eight can stand at once; a second one on the same body stands a full line over
 * the first, or beside it where the move's ribbon is. look.json kit.numbers says who draws a number: "hud" this, "game" Hytale's own damage number.
 * They belong to the picture and not to the interface, and are drawn larger than that ({@link Zoom#POPS}): all of it here is counted on a screen of that zoom's own units.
 */
final class Pops {
    static final int SLOTS = 8, DIGITS = 5;
    /** How far two digits' outlines reach into each other (design/render/thin5.py DIGIT_OUT, both sides). */
    static final int LAP = 6;
    static final long STEP_MS = 45, STAY_MS = 900;
    /** The line of its group on which a number stands. */
    static final int FOOT = 92;

    /** The colours a number is cut in (the kit's Num<tone>_ digits). */
    enum Tone {
        HIT("Hit", 1.0), GRAZE("Hit", 0.72), BURN("Hit", 0.72), CRIT("Crit", 1.4), HURT("Hurt", 1.0), HURT_GRAZE("Hurt", 0.72), HURT_CRIT("Hurt", 1.4), HEAL("Heal", 0.9), SHIELD("Shield", 0.85);

        final String cut;
        final double size;

        Tone(String cut, double size) {
            this.cut = cut;
            this.size = size;
        }
    }

    private final Battle b;
    private final long[] until = new long[SLOTS];
    private final BattleUnit[] who = new BattleUnit[SLOTS];
    /** The word each came with, and where it came in. */
    private final String[] said = new String[SLOTS];
    private final double[][] came = new double[SLOTS][];
    /** How far each reaches over the place on its body where they all begin, px: what comes after it stands over that. And in which column beside that place: 0 over it, 1 and more to the right, below 0 to the left. */
    private final int[] reaches = new int[SLOTS], columns = new int[SLOTS];
    private long turn;

    Pops(Battle b) {
        this.b = b;
    }

    /** Two that say the same stand on each other when they are nearer than this, across for each letter and down (a blow that struck all four said "Sidestep" and "Deep wound" four times over, Dec 24). */
    static final int LETTER = 10, NEAR = 130;

    /** Whether a word said here would lie on the same word over a neighbour. */
    static boolean twice(String word, double x, double y, String other, double[] at) {
        return word != null && word.equals(other) && at != null && Math.abs(at[0] - x) < LETTER * word.length() + 8 && Math.abs(at[1] - y) < NEAR;
    }

    /** A number (null: none) and a word (null: none) over a body, for a moment. A word that stands over somebody close beside is not said again: the number is enough. */
    void show(BattleUnit u, Tone tone, String number, String said1, String hex, long now, long ms) {
        if (b.hud == null || now < quiet) return;
        double[] here = where(u, now);
        String w = said1;
        for (int i = 0; i < SLOTS && w != null; i++) if (who[i] != u && until[i] > now && twice(w, here[0], here[1], said[i], came[i])) w = null;
        if (number == null && w == null) return;
        String word = w;
        int slot = 0;
        for (int i = 1; i < SLOTS; i++) if (until[i] < until[slot]) slot = i;           // the one that ends first gives its place up
        long id = ++turn, end = now + ms;
        until[slot] = end;
        who[slot] = u;
        said[slot] = word;
        came[slot] = here;
        int high = high(b.kit, tone, number, word), low = low(b.kit, number, word);
        // a full line over the one before it (Dec 24: "7 Afterglow" lay on "13 Hit"); where that would be under the move's ribbon, beside it, then on the other side (five stings lay three deep on each other, his game, Dec 24)
        int[] over = new int[COLUMNS];
        long[] frees = new long[COLUMNS];
        for (int i = 0; i < SLOTS; i++) {
            if (i == slot || who[i] != u || until[i] <= now) continue;
            over[column(columns[i])] = Math.max(over[column(columns[i])], reaches[i]);
            frees[column(columns[i])] = Math.max(frees[column(columns[i])], until[i]);
        }
        int c = place(over, frees, here[1] - low - GAP - high, here[0] < Zoom.wide(Zoom.POPS) / 2.0 ? 1 : -1), under = over[column(c)];
        boolean fits = under == 0 || here[1] - under - low - GAP - high > TOP;
        int mine = slot, rise = under == 0 || !fits ? 0 : under + low + GAP, aside = c * BESIDE;
        columns[slot] = c;
        reaches[slot] = fits ? rise + high : under;
        b.runners.add(new Runner() {
            int step = -1, lastX = Integer.MIN_VALUE, lastY;

            @Override
            public boolean run(long t) {
                if (who[mine] != u || until[mine] != end || id <= 0) return false;       // a newer one took the place
                if (t >= end) {
                    until[mine] = 0;
                    who[mine] = null;
                    UICommandBuilder off = new UICommandBuilder();
                    BattleHud.show(off, "#RpgO" + mine, false);
                    b.hud.send(off);
                    return false;
                }
                int s = (int) ((t - now) / STEP_MS);
                double[] at = where(u, t);
                int x = (int) Math.round(at[0]) + aside, y = (int) Math.round(at[1]) - rise - lift(t - now, ms);
                boolean moved = Math.abs(x - lastX) > 2 || Math.abs(y - lastY) > 2;
                if (s == step || s > 3 && !moved) return true;
                UICommandBuilder cmd = new UICommandBuilder();
                draw(cmd, b.kit, mine, x, y, tone, number, word, hex, swell(s), step < 0);
                b.hud.send(cmd);
                step = s;
                lastX = x;
                lastY = y;
                return true;
            }
        });
    }

    /** So many columns there are: the one over the body, and two to each side of it. */
    private static final int COLUMNS = 5;

    private static int column(int c) {
        return c + COLUMNS / 2;
    }

    /**
     * In which column the next one stands: the first with room, the one over the body before those beside it, first toward the middle of the picture (side), near before far;
     * with room in none, the one that is free first. over: how far each is filled, px; frees: when each is empty again; top: where the head of the new one would be over an empty one.
     */
    static int place(int[] over, long[] frees, double top, int side) {
        int best = 0;
        for (int c : new int[]{0, side, -side, 2 * side, -2 * side}) {
            if (over[column(c)] == 0 || top - over[column(c)] > TOP) return c;
            if (frees[column(c)] < frees[column(best)]) best = c;
        }
        return best;
    }

    /** Until when nothing is said over a body: a boss falls. */
    private long quiet;

    /** What stands there now goes, and nothing new comes for so long. */
    void quiet(UICommandBuilder cmd, long now, int ms) {
        quiet = now + ms;
        for (int i = 0; i < SLOTS; i++) {
            until[i] = 0;
            who[i] = null;
            BattleHud.show(cmd, "#RpgO" + i, false);
        }
    }

    /** Between two that stand over each other, px; the row over which the ribbon and the rail are; how far beside the first one stands that finds no room over it. */
    static final int GAP = 4, TOP = 250, BESIDE = 150;

    /** How far a pop reaches over the foot of its number (a word alone: over its own place), px. */
    static int high(Kit kit, Tone tone, String number, String word) {
        int h = 0;
        if (number != null) for (char c : number.toCharArray()) h = Math.max(h, (int) Math.round(kit.get(digit(tone, c)).h() * tone.size));
        return h > 0 ? h : word == null ? 0 : kit.places.at("RpgO0Word").h();
    }

    /** ... and under it: its word. */
    static int low(Kit kit, String number, String word) {
        Places.At w = kit.places.at("RpgO0Word");
        return word == null || number == null || number.isEmpty() ? 0 : w.top() + w.h() - FOOT;
    }

    /** Small, past its size, back to it: what makes a number land. */
    static double swell(int step) {
        return step <= 0 ? 0.7 : step == 1 ? 1.22 : step == 2 ? 1.08 : 1.0;
    }

    /** It stands still while it is read, and rises over its last fifth. */
    static int lift(long t, long ms) {
        double p = (t - 0.8 * ms) / (0.2 * ms);
        return p <= 0 ? 0 : (int) Math.round(34 * Math.min(1, p));
    }

    /** Over the upper third of the body; where no picture says where it stands, beside its plate. */
    private double[] where(BattleUnit u, long t) {
        double k = Zoom.ALL / Zoom.POPS;
        double[] box = Sight.box(b, u, Sight.eye(b, t));
        if (box != null) return new double[]{(box[0] + box[2]) / 2 * k, (box[1] + 0.28 * (box[3] - box[1])) * k};
        int row = b.partyIndex(u);
        int[] p = row >= 0 ? BattleHud.partyRect(b.kit, row, b.party.size()) : b.kit.places.screen("RpgBoss");
        return new double[]{(row >= 0 ? p[0] + p[2] + 90 : p[0] - 90) * k, (p[1] + p[3]) * k};
    }

    /** One pop laid with its number's middle at x and the number's foot at y. */
    static void draw(UICommandBuilder cmd, Kit kit, int slot, int x, int y, Tone tone, String number, String word, String hex, double swell, boolean whole) {
        String id = "#RpgO" + slot;
        Places.At size = kit.places.at("RpgO" + slot), w0 = kit.places.at("RpgO" + slot + "Word");
        String n = number == null ? "" : number.length() > DIGITS ? number.substring(0, DIGITS) : number;
        double k = tone.size * swell;
        double w = LAP * k;
        int h = 0;
        for (char c : n.toCharArray()) {
            Kit.Piece p = kit.get(digit(tone, c));
            w += (p.w() - LAP) * k;
            h = Math.max(h, (int) Math.round(p.h() * k));
        }
        int foot = FOOT;                                        // the number stands on this line of its group, its word under it
        BattleHud.place(cmd, id, x - size.w() / 2, y - foot, size.w(), size.h());
        double left = size.w() / 2.0 - w / 2;
        for (int i = 0; i < DIGITS; i++) {
            String d = id + "D" + i;
            if (whole || i < n.length()) BattleHud.show(cmd, d, i < n.length());
            if (i >= n.length()) continue;
            String piece = digit(tone, n.charAt(i));
            Kit.Piece p = kit.get(piece);
            if (whole) BattleHud.tex(cmd, d, piece);
            BattleHud.place(cmd, d, (int) Math.round(left), foot - (int) Math.round(p.h() * k), (int) Math.round(p.w() * k), (int) Math.round(p.h() * k));
            left += (p.w() - LAP) * k;
        }
        if (!whole) return;
        BattleHud.show(cmd, id + "Word", word != null);
        if (word != null) {
            BattleHud.place(cmd, id + "Word", w0.left(), n.isEmpty() ? foot - w0.h() : w0.top(), w0.w(), w0.h());
            BattleHud.text(cmd, id + "Word", word);
            BattleHud.colour(cmd, id + "Word", hex == null ? BattleHud.INK : hex);
        }
        BattleHud.show(cmd, id, true);
    }

    private static String digit(Tone tone, char c) {
        return "Num" + tone.cut + "_" + switch (c) {
            case '-' -> "Minus";
            case '+' -> "Plus";
            case '!' -> "Bang";
            default -> Character.toString(c);
        };
    }
}
