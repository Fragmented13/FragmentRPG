package dev.fragment.rpg.foot;

import dev.fragment.rpg.rules.Journey;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntFunction;
import java.util.function.UnaryOperator;

/**
 * What a call of the journey did, as it is shown: the die that fell and how it went in a few words, how its number was made, what came
 * of it, and a chip for each thing won or lost. Plain; world.PageView draws it.
 *
 * @param seat  whose die it was, or -1 where none fell
 * @param faces the die as it fell, the one that counts first (two for a hero who rolls two)
 * @param word  how it went ("It works."), or what was found; null for nothing to say in a word
 * @param needs the number the die has to show, as the road's texts give it ("Roll 10 or more"); 0 where it is read by itself
 * @param sum   what it showed against that, a helper's die in it; null where it is read by itself
 */
public record Telling(int seat, List<Integer> faces, Mood mood, String who, String word, int needs, String sum, List<String> lines, List<Chip> chips) {
    /** What the die's colour says: as good as it can be, as bad as it can be, or neither. */
    public enum Mood { PLAIN, BEST, WORST }

    /** A thing won or lost. what: gold, food, potions, redraws, dice, level, health or flips; seat: whose, or -1 for the band's; by how much. */
    public record Chip(String what, int seat, int by) {
        /** "+30", "-6 health"; a level by its number. */
        public String text() {
            if (what.equals("level")) return "Level " + by;
            return (by > 0 ? "+" : "") + by + (seat < 0 ? "" : what.equals("flips") && Math.abs(by) == 1 ? " flip" : " " + what);
        }

        public boolean gain() {
            return by > 0;
        }
    }

    /** The number that counts; 0 where no die fell. */
    public int kept() {
        return faces.isEmpty() ? 0 : faces.getFirst();
    }

    /** A line is a word where it is this short. */
    private static final int WORD = 28;

    /** What a call told, or null where it told nothing to show. name: what a hero of the band is called; say: a line as it is read ({@link Questions#named}). */
    public static Telling of(Journey.Told t, IntFunction<String> name, UnaryOperator<String> say) {
        List<String> lines = new ArrayList<>(t.lines().stream().map(say).toList());
        List<Chip> chips = chips(t.changes());
        Journey.Die d = t.die();
        if (d == null && lines.isEmpty() && chips.isEmpty()) return null;
        String word = d == null ? null : said(d.degree()), sum = null, who = null;
        List<Integer> faces = List.of();
        int needs = 0;
        if (d != null) {
            if (word != null && !lines.isEmpty() && lines.getFirst().startsWith(word)) {        // (the first line says how it went: once is enough)
                String rest = lines.removeFirst().substring(word.length()).strip();
                if (!rest.isEmpty()) lines.addFirst(rest);
            }
            List<Integer> f = new ArrayList<>(d.faces());
            f.sort((a, b) -> Boolean.compare(b == d.kept(), a == d.kept()));
            faces = List.copyOf(f.subList(0, Math.min(2, f.size())));
            who = name.apply(d.seat()) + (faces.size() > 1 ? " rolls two dice" : " rolls") + (d.help() > 0 ? ", with help" : "");
            needs = Math.max(0, d.needs() - d.bonus());
            if (d.needs() > 0) sum = (d.help() > 0 ? d.kept() + " + " + d.help() + " = " + (d.kept() + d.help()) : "Rolled " + d.kept()) + ", needed " + needs;
        } else if (!lines.isEmpty() && lines.getFirst().length() <= WORD) {
            word = lines.removeFirst();
        }
        Mood mood = d == null ? Mood.PLAIN : switch (d.degree()) {
            case "crit", "rich" -> Mood.BEST;
            case "miss", "heard", "roof" -> Mood.WORST;
            default -> Mood.PLAIN;
        };
        return new Telling(d == null ? -1 : d.seat(), faces, mood, who, word, needs, sum, List.copyOf(lines), chips);
    }

    /** How a die went, in a few words, where the journey's own lines do not say it. */
    static String said(String degree) {
        return switch (degree) {
            case "crit" -> "It could not go better.";
            case "hit" -> "It works.";
            case "graze" -> "It only just works.";
            case "miss" -> "It goes badly.";
            case "quiet" -> "Not a sound.";
            case "heard" -> "Something heard that.";
            case "rich" -> "A rich vein!";
            case "good" -> "It comes loose.";
            case "roof" -> "The roof shakes.";
            default -> null;
        };
    }

    /** The numbers that changed, what the band shares first; what only a place counts is left out. */
    private static List<Chip> chips(List<Journey.Change> changes) {
        List<Chip> band = new ArrayList<>(), own = new ArrayList<>();
        for (Journey.Change c : changes) {
            int by = c.to() - c.from();
            if (by == 0) continue;
            switch (c.what()) {
                case GOLD, FOOD, POTIONS, REDRAWS, DICE -> band.add(new Chip(c.what().name().toLowerCase(java.util.Locale.ROOT), -1, by));
                case LEVEL -> band.add(new Chip("level", -1, c.to()));
                case HEALTH, FLIPS -> own.add(new Chip(c.what().name().toLowerCase(java.util.Locale.ROOT), c.seat(), by));
                default -> { }
            }
        }
        band.addAll(own);
        return List.copyOf(band);
    }
}
