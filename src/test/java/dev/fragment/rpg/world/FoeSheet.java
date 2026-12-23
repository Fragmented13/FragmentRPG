package dev.fragment.rpg.world;

import com.google.gson.Gson;

import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Takes;

import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The moments the sheets of the lands' creatures are drawn from (design/render/forms_sheet.py), out of the takes of /rpg check 21 foes: how each
 * take begins, and what is there just after each thing of a trick's own comes.
 *
 *   java ... dev.fragment.rpg.world.FoeSheet /tmp/foes.jsonl [name ...]     then   python3 design/render/forms_sheet.py /tmp/foes.jsonl <folder>/
 */
final class FoeSheet {
    private static final Set<String> COMMON = Set.of("dash", "home", "knockback", "sidestep");

    private FoeSheet() { }

    /** How telling a cue is of a trick, and how long after it it is seen best, ms: {weight, after}. */
    private static int[] tells(Cue c) {
        return switch (c.kind) {
            case LINK -> c.what.equals("on") ? new int[]{6, 260} : new int[]{1, 200};
            case BODY -> c.what.equals("off") ? null : new int[]{5, 420};
            case WORN -> c.what.equals("off") ? new int[]{2, 420} : new int[]{4, 560};
            case GROUND -> c.what.equals("lay") ? new int[]{2, 500} : null;
            case MOTE -> new int[]{2, 260};
            case MOVE -> COMMON.contains(c.what) ? null : new int[]{7, Math.max(120, c.lasts * (Set.of("tossed", "thrown", "leave").contains(c.what) ? 5 : 10) / 10)};
            default -> null;
        };
    }

    public static void main(String[] args) throws Exception {
        Look look = Look.load();
        Rules k = Rules.play();
        k.lay("foes");
        RulesData data = RulesData.defaults();
        List<String> asked = List.of(args).subList(1, args.length);
        try (PrintWriter w = new PrintWriter(args[0], "UTF-8")) {
            for (Takes.Take t : Takes.load(Takes.FOES).all()) {
                if (!asked.isEmpty() && !asked.contains(t.form()) && !asked.contains(t.of())) continue;
                List<Unit> party = Battle.castOf(k, data, t, false), foes = Battle.castOf(k, data, t, true);
                Board b = new Board(look, party, foes.subList(0, foes.size() - t.later()), false);
                List<Map<String, Object>> frames = new ArrayList<>();
                List<Segment> steps = t.segments(party, foes, false);
                // every step's most telling moments: at the most four, a fifth of a second apart
                List<long[]> all = new ArrayList<>(), blows = new ArrayList<>();
                for (int i = 0; i < steps.size(); i++) {
                    for (Cue c : steps.get(i).cues) {
                        int[] m = tells(c);
                        if (m != null && !(i == 0 && c.at < 50)) all.add(new long[]{i, Math.min(c.at + m[1], steps.get(i).length + 180), m[0]});
                    }
                }
                for (int i = 0; all.isEmpty() && i < steps.size(); i++) {           // a trick that shows in nothing of its own (a blow on its own friends too, a crash): as its blows land
                    for (Cue c : steps.get(i).cues) if (c.kind == Cue.Kind.NUMBER && c.at > 50) blows.add(new long[]{i, Math.min(c.at + 130, steps.get(i).length + 180), c.unit != null && c.unit.side == Unit.ENEMIES ? 2 : 1});
                }
                all.addAll(blows);
                all.sort((x, y) -> Long.compare(y[2], x[2]));
                List<long[]> picked = new ArrayList<>();
                for (long[] m : all) if (picked.size() < 4 && picked.stream().noneMatch(x -> x[0] == m[0] && Math.abs(x[1] - m[1]) < 420)) picked.add(m);
                picked.sort((x, y) -> x[0] != y[0] ? Long.compare(x[0], y[0]) : Long.compare(x[1], y[1]));
                for (int i = 0; i < steps.size(); i++) {
                    b.begin(steps.get(i));
                    if (i == 0) {
                        b.to(Math.max(700, Math.min(1000, steps.get(0).length)), null);
                        frames.add(FormSheetTest.frame(b, "as it begins"));
                    }
                    for (long[] m : picked) if (m[0] == i) {
                        b.to(m[1], null);
                        frames.add(FormSheetTest.frame(b, m[1] + " ms into step " + (i + 1)));
                    }
                    b.to(Math.max(steps.get(i).length, 1), null);
                }
                Map<String, Object> row = new LinkedHashMap<>();
                row.put("cls", "Land " + t.cls());
                row.put("form", t.form());
                row.put("of", "the takes");
                row.put("tells", t.tells());
                row.put("frames", frames);
                w.println(new Gson().toJson(row));
            }
        }
    }
}
