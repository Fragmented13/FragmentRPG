package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The model's four test parties: heroes, then allies. The -nh ones are the same without a healer. Those four are
 * what the fixtures play ({@link #names()}).
 *
 * <p>For studies any party can be written out: heroes, a slash, allies, with a plus between names
 * ("Tank+Healer/Wolf+Wolf", "Warrior/Bear+Wolf+Owl", "Tank+Tank+Mage+Healer/"). {@link #study()} is the review's
 * list of Dec 16: every party a player would try with today's four classes, which the simulator's word
 * {@code study} stands for ({@code tune 1000 study}). The target is that each clears between 55 and 75%.
 */
public final class Parties {
    private Parties() { }

    private static final Map<String, String[][]> ALL = new LinkedHashMap<>();

    static {
        ALL.put("coop", new String[][]{{"Tank", "Warrior", "Mage", "Healer"}, {}});
        ALL.put("solo", new String[][]{{"Mage"}, {"Bear", "Wolf", "Owl"}});
        ALL.put("coop-nh", new String[][]{{"Tank", "Warrior", "Mage", "Warrior"}, {}});
        ALL.put("solo-nh", new String[][]{{"Mage"}, {"Bear", "Wolf", "Wolf"}});
    }

    private static final List<String> STUDY = List.of(
            "Tank/Bear+Wolf+Owl", "Warrior/Bear+Wolf+Owl", "Mage/Bear+Wolf+Owl", "Healer/Bear+Wolf+Owl",
            "Tank+Warrior/Bear+Owl", "Tank+Mage/Bear+Owl", "Tank+Healer/Bear+Owl", "Warrior+Mage/Bear+Owl",
            "Warrior+Healer/Bear+Owl", "Mage+Healer/Bear+Owl",
            "Warrior+Mage+Healer/Bear", "Tank+Mage+Healer/Bear", "Tank+Warrior+Healer/Bear", "Tank+Warrior+Mage/Bear",
            "Tank+Tank+Mage+Healer/", "Tank+Warrior+Tank+Healer/", "Tank+Warrior+Mage+Tank/",
            "Warrior+Warrior+Mage+Healer/", "Tank+Warrior+Warrior+Healer/", "Tank+Warrior+Mage+Warrior/",
            "Mage+Warrior+Mage+Healer/", "Tank+Mage+Mage+Healer/", "Tank+Warrior+Mage+Mage/",
            "Healer+Warrior+Mage+Healer/", "Tank+Healer+Mage+Healer/", "Tank+Warrior+Healer+Healer/");

    private static RulesData data;

    /** The review's parties of Dec 16, written out. */
    public static List<String> study() {
        return STUDY;
    }

    private static String[][] parse(String kind) {
        String[][] named = ALL.get(kind);
        if (named != null) return named;
        int slash = kind.indexOf('/');
        String h = slash < 0 ? kind : kind.substring(0, slash), a = slash < 0 ? "" : kind.substring(slash + 1);
        return new String[][]{h.isEmpty() ? new String[0] : h.split("\\+"), a.isEmpty() ? new String[0] : a.split("\\+")};
    }

    public static boolean has(String kind) {
        if (ALL.containsKey(kind)) return true;
        if (kind.indexOf('/') < 0 && kind.indexOf('+') < 0) return false;     // written out: heroes/allies, or heroes alone (Tank+Warrior+Ranger+Healer)
        String[][] p = parse(kind);
        if (p[0].length == 0 || p[0].length + p[1].length != 4) return false;
        try {
            if (data == null) data = RulesData.defaults();
            for (String n : p[0]) data.hero(n);
            for (String n : p[1]) data.ally(n);
            return true;
        } catch (RuntimeException e) {
            return false;
        }
    }

    public static List<String> names() {
        return new ArrayList<>(ALL.keySet());
    }

    public static List<UnitDef> heroes(RulesData d, String kind) {
        List<UnitDef> out = new ArrayList<>();
        for (String n : parse(kind)[0]) out.add(d.hero(n));
        return out;
    }

    public static List<UnitDef> allies(RulesData d, String kind) {
        List<UnitDef> out = new ArrayList<>();
        for (String n : parse(kind)[1]) out.add(d.ally(n));
        return out;
    }
}
