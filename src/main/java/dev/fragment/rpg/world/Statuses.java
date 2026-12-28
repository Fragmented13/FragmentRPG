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

    /** What stands on a unit's mark already, or in a boss's pips: not said again among what is on it. */
    private static final List<String> SAID = List.of("winds up", "broken"), PIPS = List.of("bloat");

    /** What a word for something on an enemy is to the player, where the look at it says so (Marks.Look). */
    static final java.util.Map<String, String> CALLED = java.util.Map.ofEntries(java.util.Map.entry("burn", "Burning"), java.util.Map.entry("chill", "Chilled"), java.util.Map.entry("buffet", "Exposed"),
            java.util.Map.entry("stagger", "Staggered"), java.util.Map.entry("dazzled", "Dazzled"), java.util.Map.entry("numb", "Numb"), java.util.Map.entry("guard", "On guard"),
            java.util.Map.entry("cover", "Covered"), java.util.Map.entry("taunt", "Taunting"), java.util.Map.entry("goaded", "Taunted"), java.util.Map.entry("marked", "Marked"), java.util.Map.entry("quarry", "Hunted"),
            java.util.Map.entry("rally", "Fired up"), java.util.Map.entry("bloat", "Swollen"), java.util.Map.entry("bloodrage", "Enraged"), java.util.Map.entry("chanting", "Chanting"), java.util.Map.entry("cowers", "Cowering"),
            java.util.Map.entry("shield", "Shield"), java.util.Map.entry("wound", "Wounded"), java.util.Map.entry("armoured", "Armoured"), java.util.Map.entry("swift", "Swift"), java.util.Map.entry("regenerating", "Heals itself"),
            java.util.Map.entry("vengeful", "Vengeful"), java.util.Map.entry("splitting", "Splits in two"));

    /** What is on a boss, as icons of his plate: without the blow he winds up and what his pips count. */
    static List<BattleHud.Status> plate(Kit kit, BattleUnit u) {
        return all(u).stream().filter(p -> !SAID.contains(p[0]) && !PIPS.contains(p[0]) && kit.status(p[0]) != null).map(p -> new BattleHud.Status(kit.status(p[0]), p[1])).toList();
    }

    /** What is on an enemy, each with its word: "Burning", "Shield 12". */
    static List<Marks.Ill> ills(Kit kit, BattleUnit u) {
        return all(u).stream().filter(p -> !SAID.contains(p[0]) && kit.status(p[0]) != null && CALLED.containsKey(p[0])).map(p -> new Marks.Ill(kit.status(p[0]), CALLED.get(p[0]) + (p[1] == null ? "" : " " + p[1]))).toList();
    }

    /** What a trick of the enemies' has done to a member, which stood on that enemy's plate until Dec 25: tied up, stared at, in the spores. */
    private static List<String> tricked(BattleUnit u) {
        List<String> out = new ArrayList<>();
        if (u.unit.side != dev.fragment.rpg.rules.Unit.PARTY || u.unit.hp <= 0 || u.unit.opp == null) return out;
        if (dev.fragment.rpg.rules.foes.Tricks.tied(u.unit) != null) out.add("tied");
        if (dev.fragment.rpg.rules.foes.Tricks.stared(u.unit)) out.add("stared");
        if (dev.fragment.rpg.rules.foes.Tricks.inSpores(u.unit)) out.add("spores");
        return out;
    }

    /** Everything on a unit, the most telling first. */
    static List<BattleHud.Status> of(Kit kit, BattleUnit u) {
        List<BattleHud.Status> out = new ArrayList<>();
        for (String[] p : all(u)) {
            String piece = kit.status(p[0]);
            if (piece != null) out.add(new BattleHud.Status(piece, p[1]));
        }
        return out;
    }

    /** The words of everything on a unit, each with its count or null, the most telling first. */
    private static List<String[]> all(BattleUnit u) {
        List<String[]> all = new ArrayList<>();
        if (u.unit.affix != null) all.add(new String[]{u.unit.affix.name().toLowerCase(Locale.ROOT), null});
        List<String[]> rest = new ArrayList<>();
        for (String m : u.marks) {
            String[] p = parts(m);
            (FIRST.contains(p[0]) ? all : rest).add(p);
        }
        if (u.shownShield >= 1) all.add(new String[]{"shield", Long.toString(Math.min(999, Math.round(u.shownShield)))});
        all.addAll(rest);
        for (String t : tricked(u)) all.add(0, new String[]{t, null});
        return all;
    }
}
