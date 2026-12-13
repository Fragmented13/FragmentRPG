package dev.fragment.rpg.rules.sim;

import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** The model's four test parties: heroes, then allies. The -nh ones are the same without a healer. */
public final class Parties {
    private Parties() { }

    private static final Map<String, String[][]> ALL = new LinkedHashMap<>();

    static {
        ALL.put("coop", new String[][]{{"Tank", "Warrior", "Mage", "Healer"}, {}});
        ALL.put("solo", new String[][]{{"Mage"}, {"Bear", "Wolf", "Owl"}});
        ALL.put("coop-nh", new String[][]{{"Tank", "Warrior", "Mage", "Warrior"}, {}});
        ALL.put("solo-nh", new String[][]{{"Mage"}, {"Bear", "Wolf", "Wolf"}});
    }

    public static boolean has(String kind) {
        return ALL.containsKey(kind);
    }

    public static List<String> names() {
        return new ArrayList<>(ALL.keySet());
    }

    public static List<UnitDef> heroes(RulesData d, String kind) {
        List<UnitDef> out = new ArrayList<>();
        for (String n : ALL.get(kind)[0]) out.add(d.hero(n));
        return out;
    }

    public static List<UnitDef> allies(RulesData d, String kind) {
        List<UnitDef> out = new ArrayList<>();
        for (String n : ALL.get(kind)[1]) out.add(d.ally(n));
        return out;
    }
}
