package dev.fragment.rpg.world;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * What is on a unit, as the icons of its plate: the stage's words for it (StagePlayer.words, kept in BattleUnit.marks), its
 * affix and its shield. The kit names each icon by its word (kit.json), so a new status is a row of design/render/pictures.json.
 */
final class Statuses {
    private Statuses() { }

    /** The words that stand first, whatever came before: what an elite is, then a told blow, then a pool that is spent. */
    private static final List<String> FIRST = List.of("winds up", "broken", "verses");

    /** A mark split in its word and its count: "winds up 3" is {"winds up", "3"}, "bloat 2/3" {"bloat", "2"}, "burn" {"burn", null}. */
    static String[] parts(String mark) {
        String m = mark.equals("bloated") ? "bloat" : mark;
        int cut = m.lastIndexOf(' ');
        if (cut < 0 || cut + 1 >= m.length() || !Character.isDigit(m.charAt(cut + 1))) return new String[]{m, null};
        String n = m.substring(cut + 1);
        int of = n.indexOf('/');
        return new String[]{m.substring(0, cut), of < 0 ? n : n.substring(0, of)};
    }

    /** Everything on a unit, the most telling first. */
    static List<BattleHud.Status> of(Kit kit, BattleUnit u) {
        List<String[]> all = new ArrayList<>();
        if (u.unit.affix != null) all.add(new String[]{u.unit.affix.name().toLowerCase(Locale.ROOT), null});
        List<String[]> rest = new ArrayList<>();
        for (String m : u.marks) {
            String[] p = parts(m);
            (FIRST.contains(p[0]) ? all : rest).add(p);
        }
        if (u.shownShield >= 1) all.add(new String[]{"shield", Long.toString(Math.min(999, Math.round(u.shownShield)))});
        all.addAll(rest);
        List<BattleHud.Status> out = new ArrayList<>();
        for (String[] p : all) {
            String piece = kit.status(p[0]);
            if (piece != null) out.add(new BattleHud.Status(piece, p[1]));
        }
        return out;
    }
}
