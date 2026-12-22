package dev.fragment.rpg.stage;

import java.util.ArrayList;
import java.util.List;

/**
 * What the ribbon shows of the dice when growth does something with them (Dec 22): two, three or five at once, doubles that light
 * together, a die that turns over, waits, cracks, or does nothing. Plain data between the stage, which knows what happened, and
 * the interface, which draws it: a PANEL dice cue carries one as a line ({@link #write}, {@link #read}), and
 * {@link #plain} is the same in words for a ribbon that draws no dice.
 */
public record DiceShow(What what, List<Die> dice) {
    /** What is going on with them, for the way they come in. */
    public enum What {
        /** Thrown together, all of them open, in the order they are read. */
        THROWN,
        /** One is turned over: {@link Die#was} is the face it showed. */
        TURNED,
        /** The next against the last: it beats it, or it does not. */
        AGAINST,
        /** His against its. */
        CONTEST,
        /** One that lies open and waits: over a body, before the band, on a shield. */
        WAITS,
        /** One is taken up for a roll. */
        TAKEN,
        /** Faces that are painted, or shut: {@link Die#face} to {@link Die#was} of one die. */
        FACES
    }

    /** How a die is shown. */
    public enum How {
        PLAIN,
        /** One of a double: they light up together. */
        PAIR,
        /** Its face is gold: a crit. */
        GOLD,
        /** It won, or beat the one before. */
        WINS,
        /** It lost, or did not beat it. */
        FAILS,
        /** It is read, and does nothing: shut by a wall, cut off by a crack. */
        SHUT
    }

    /** One die. sides: 20, or a small one's; face: what it shows; was: the face it showed before, or the other end of a run of faces; 0 for none. */
    public record Die(int sides, int face, How how, int was) {
        public static Die of(int face, How how) {
            return new Die(20, face, how, 0);
        }
    }

    public DiceShow {
        dice = List.copyOf(dice);
    }

    public static DiceShow of(What what, Die... dice) {
        return new DiceShow(what, List.of(dice));
    }

    /** Dice thrown together: those that show the same face are a double. */
    public static DiceShow thrown(int... faces) {
        List<Die> out = new ArrayList<>();
        for (int i = 0; i < faces.length; i++) {
            boolean pair = false;
            for (int j = 0; j < faces.length; j++) pair |= i != j && faces[i] == faces[j];
            out.add(Die.of(faces[i], pair ? How.PAIR : How.PLAIN));
        }
        return new DiceShow(What.THROWN, out);
    }

    /** "thrown 20:10:pair 20:10:pair 20:3:plain": what it is, then each die's sides, face and how; a fourth number for the face it was. */
    public String write() {
        StringBuilder b = new StringBuilder(what.name().toLowerCase(java.util.Locale.ROOT));
        for (Die d : dice) {
            b.append(' ').append(d.sides).append(':').append(d.face).append(':').append(d.how.name().toLowerCase(java.util.Locale.ROOT));
            if (d.was != 0) b.append(':').append(d.was);
        }
        return b.toString();
    }

    /** What {@link #write} wrote; null for anything else. */
    public static DiceShow read(String line) {
        if (line == null) return null;
        String[] w = line.split(" ");
        try {
            List<Die> dice = new ArrayList<>();
            for (int i = 1; i < w.length; i++) {
                String[] d = w[i].split(":");
                dice.add(new Die(Integer.parseInt(d[0]), Integer.parseInt(d[1]), How.valueOf(d[2].toUpperCase(java.util.Locale.ROOT)), d.length > 3 ? Integer.parseInt(d[3]) : 0));
            }
            return new DiceShow(What.valueOf(w[0].toUpperCase(java.util.Locale.ROOT)), dice);
        } catch (IllegalArgumentException | ArrayIndexOutOfBoundsException e) {
            return null;
        }
    }

    /** The same in words, for a ribbon that has text alone: "10 and 10 · 3 · 7 · 12", "16 turned to 5", "14 beats 9", "12 against 7". */
    public String plain() {
        if (dice.isEmpty()) return "";
        Die a = dice.get(0), b = dice.size() > 1 ? dice.get(1) : null;
        return switch (what) {
            case TURNED -> a.was + " turned to " + a.face;
            case AGAINST -> b == null ? num(a) : b.face + (b.how == How.WINS ? " beats " : " does not beat ") + a.face;
            case CONTEST -> b == null ? num(a) : a.face + " against " + (b.face < 0 ? "no die" : b.face);
            case FACES -> a.was > a.face ? a.face + " to " + a.was + (a.how == How.SHUT ? " do nothing" : " crit") : num(a);
            case TAKEN -> "takes the " + a.face;
            case THROWN, WAITS -> {
                List<String> out = new ArrayList<>();
                List<Integer> pairs = new ArrayList<>();
                for (Die d : dice) {
                    if (d.how != How.PAIR) out.add(num(d));
                    else if (!pairs.contains(d.face)) {
                        pairs.add(d.face);
                        int n = 0;
                        for (Die o : dice) if (o.how == How.PAIR && o.face == d.face) n++;
                        out.add(d.face + " and " + d.face + (n > 2 ? " (" + n + ")" : ""));
                    }
                }
                yield String.join(" · ", out);
            }
        };
    }

    private static String num(Die d) {
        return d.sides == 20 ? String.valueOf(d.face) : "d" + d.sides + (d.face > 0 ? " " + d.face : "");
    }
}
