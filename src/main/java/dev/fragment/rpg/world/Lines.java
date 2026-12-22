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

    /** A space's width at a size: what parts two runs. */
    static int gap(int px) {
        return Math.max(3, (int) Math.round(0.26 * px));
    }

    /**
     * A marked text (Words.marked) broken into lines that fit w. ink: the colour of its words; tint: of each kind of number. A last
     * line that would hold a word or two is shared out with the ones before it: "Hits one enemy with ice / for 24 damage."
     */
    static List<List<Run>> of(Places p, String marked, int px, int w, String ink, Function<Words.Amount, String> tint) {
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
    private static int wide(Places p, List<Run> line, int px) {
        int w = (line.size() - 1) * gap(px);
        for (Run r : line) w += p.width(r.text(), px);
        return w;
    }

    private static List<List<Run>> broken(Places p, String marked, int px, int w, String ink, Function<Words.Amount, String> tint) {
        List<List<Run>> out = new ArrayList<>();
        List<Run> line = new ArrayList<>();
        int wide = 0, gap = gap(px);
        for (String word : marked.trim().split("\\s+")) {
            String read = Words.plain(word);
            if (read.isEmpty()) continue;
            Words.Amount a = Words.amount(word);
            String hex = a == null ? ink : tint.apply(a);
            int ww = p.width(read, px);
            if (!line.isEmpty() && wide + gap + ww > w) {
                out.add(line);
                line = new ArrayList<>();
                wide = 0;
            }
            wide += (line.isEmpty() ? 0 : gap) + ww;
            Run last = line.isEmpty() ? null : line.get(line.size() - 1);
            if (last != null && last.hex().equals(hex)) line.set(line.size() - 1, new Run(last.text() + " " + read, hex));
            else if (last != null && line.size() == RUNS) line.set(RUNS - 1, new Run(last.text() + " " + read, ink));     // no label left: in the words' colour
            else line.add(new Run(read, hex));
        }
        if (!line.isEmpty()) out.add(line);
        return out;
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
