package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.stage.Words;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/**
 * A text in lines whose numbers have a colour of their own. A label of the client's has one colour, so a line is a row of labels
 * (tools/hud_ui.py runs), each the words of one colour that follow one another; the client lays each after the last by its own
 * measure, as it does a plate's 54/96. Where a line breaks is worked out here, by the letters' widths in rpg/hud.json.
 */
final class Lines {
    private Lines() { }

    /** The labels a line has. */
    static final int RUNS = 5;

    /** Words of one colour that follow one another. */
    record Run(String text, String hex) { }

    /** A space's width at a size: what parts two runs (tools/zoom.py gap). */
    static double gap(int px) {
        return Math.max(2, Zoom.out(0.26 * Zoom.type(px, Zoom.ALL), 1)) / Zoom.ALL;
    }

    /** The client draws a line a little wider than its letters measure, and one that is wider than its place ends in dots ("the first hit on each of y...", his game, Dec 24): so much is kept free. */
    static final double CLIENT = 1.045;

    /** How wide a line is in the client at most. */
    static double drawn(Places p, List<Run> line, int px) {
        return wide(p, line, px) * CLIENT;
    }

    /**
     * A marked text (Words.marked) broken into lines that fit w. ink: the colour of its words; tint: of each kind of number. A last
     * line that would hold a word or two is shared out with the ones before it: "Hits one enemy with ice / for 24 damage."
     */
    static List<List<Run>> of(Places p, String marked, int px, int room, String ink, Function<Words.Amount, String> tint) {
        int w = (int) (room / CLIENT);
        List<List<Run>> best = broken(p, marked, px, w, ink, tint);
        if (best.size() < 2 || wide(p, best.get(best.size() - 1), px) >= 0.42 * w) return best;
        for (int narrower = w - 6; narrower > w / 2; narrower -= 6) {
            List<List<Run>> next = broken(p, marked, px, narrower, ink, tint);
            if (next.size() > best.size() || next.stream().anyMatch(l -> wide(p, l, px) > w)) break;
            best = next;
            if (wide(p, best.get(best.size() - 1), px) >= 0.62 * narrower) break;
        }
        return best;
    }

    /** How wide a line of runs is. */
    private static double wide(Places p, List<Run> line, int px) {
        double w = (line.size() - 1) * gap(px);
        for (Run r : line) w += p.width(r.text(), px);
        return w;
    }

    private static List<List<Run>> broken(Places p, String marked, int px, int w, String ink, Function<Words.Amount, String> tint) {
        List<List<Run>> out = new ArrayList<>();
        List<Run> line = new ArrayList<>();
        for (String word : marked.strip().split("\\s+")) {                  // (strip, never trim: that takes a number's mark from a text that begins with one: "d13 to a whole row", Dec 25)
            String read = Words.plain(word);
            if (read.isEmpty()) continue;
            Words.Amount a = Words.amount(word);
            String hex = a == null ? ink : tint.apply(a);
            List<Run> with = with(line, read, hex, ink);
            if (!line.isEmpty() && wide(p, with, px) > w) {
                out.add(line);
                with = with(List.of(), read, hex, ink);
            }
            line = with;
        }
        if (!line.isEmpty()) out.add(line);
        return out;
    }

    /** A line with one word more, as it will be drawn: words of one colour are one run. */
    private static List<Run> with(List<Run> line, String word, String hex, String ink) {
        List<Run> out = new ArrayList<>(line);
        Run last = out.isEmpty() ? null : out.get(out.size() - 1);
        if (last != null && last.hex().equals(hex)) out.set(out.size() - 1, new Run(last.text() + " " + word, hex));
        else if (last != null && out.size() == RUNS) out.set(RUNS - 1, new Run(last.text() + " " + word, ink));     // no label left: in the words' colour
        else out.add(new Run(word, hex));
        return out;
    }

    /** The same in the middle of that place. */
    static void middle(UICommandBuilder cmd, Places p, String id, List<Run> line, int px, int left, int top, int w, int h) {
        int in = line == null ? 0 : Math.max(0, (int) ((w - drawn(p, line, px)) / 2));
        draw(cmd, id, line, left + in, top, w - in, h);
    }

    /** One line in its row of labels at a place of its parent; null: the row is not shown. */
    static void draw(UICommandBuilder cmd, String id, List<Run> line, int left, int top, int w, int h) {
        BattleHud.show(cmd, id, line != null);
        if (line == null) return;
        BattleHud.place(cmd, id, left, top, w, h);
        for (int i = 0; i < RUNS; i++) {
            String l = id + (char) ('A' + i);
            BattleHud.text(cmd, l, i < line.size() ? line.get(i).text() : "");
            if (i < line.size()) BattleHud.colour(cmd, l, line.get(i).hex());
        }
    }
}
