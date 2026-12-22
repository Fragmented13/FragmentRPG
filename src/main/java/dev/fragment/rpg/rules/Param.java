package dev.fragment.rpg.rules;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * One parameter lookup per unit, the model's {@code param}, {@code ustat} and {@code sparam} (rules_d20.py, commit
 * 90e4eb1 of Dec 16), with exactly its arithmetic: a number is its base changed by the unit's own modifiers
 * ({@link Unit#mods}) whose key is the one read; the result is the last {@code set} if there is one, else the base plus
 * the sum of the adds (summed from 0 in the modifiers' order), times each {@code mul} in turn; with no modifier, or none
 * with a mul, nothing is multiplied, and with no modifier at all the base itself comes back.
 *
 * <p>Keys: {@link #KEYS}, the numbers of Rules that belong to a unit's class, style, power or reaction (the model's
 * PARAM_KEYS less RAISE, RAISE_USES and JUG_DMG, drafts Java does not play); {@link #STATS}, a unit's own stats from
 * their bases; and a skill's {@link #SKILL_FIELDS} as {@code <field>@<skill name>}, {@code <field>@kind:<kind>},
 * {@code <field>@all} and {@code <field>@element:<element>}.
 */
public final class Param {
    private Param() { }

    public static final List<String> KEYS = List.of("POWER_USES", "GRIT", "GRIT_BELOW", "ONRUSH", "DRAW", "DRAW_BELOW",
            "DAYBREAK", "STEP_IN", "PAYBACK", "AFTERGLOW", "ECHO", "VIGIL", "VIGIL_AT", "VIGIL_MANA", "FIRE_FROM", "FIRE_TO",
            "ICE_LOSE", "ICE_FROM", "ICE_TO", "BERSERK", "BERSERK_AT", "BERSERK_BOTH", "SMITE", "CRUSADE_COVER", "JUG_MAX",
            "JUG_ARMOUR", "SEER_LOW", "SEER_HIGH", "PAYBACK_HEAVY", "OVERHEAL_SHIELD", "DAWN_MEND", "GRIT_FREE",
            "ONRUSH_SIDE", "ALLY_FLIPS", "ALLY_FLIP_D4", "FOE_FLIP", "ANCHOR", "STEP_SHIELD",
            "FOLLOW_AT", "KILL_FREE", "VERSE_START", "VERSE_MAX", "CHANT_VERSES", "TEMPO_MAX", "VERSE_ON_HIT");                                                                       // the Ranger's reaction (R2)      // the last six: C3
    /** The model's keys Java has no rule for (held drafts): never read here. */
    public static final List<String> HELD = List.of("RAISE", "RAISE_USES", "JUG_DMG");
    public static final List<String> STATS = List.of("armour", "ward", "max_hp", "max_mana", "flips", "sides", "taken", "flow", "taunt",
            "step_count", "crit_face", "heal", "shield");
    public static final List<String> SKILL_FIELDS = List.of("mult", "cost", "turns", "chance", "graze_kw", "rider_off");

    private static final Map<String, Field> FIELDS = new HashMap<>();

    static {
        for (String key : KEYS) {
            try {
                Field f = Rules.class.getField(key);
                if (Modifier.isStatic(f.getModifiers())) throw new IllegalStateException(key + " is static");
                FIELDS.put(key, f);
            } catch (NoSuchFieldException e) {
                throw new IllegalStateException("Rules has no number " + key, e);
            }
        }
    }

    /** Rules' own number for a key of {@link #KEYS}. */
    public static double base(Rules k, String key) {
        Field f = FIELDS.get(key);
        if (f == null) throw new IllegalArgumentException("not a unit's number: " + key);
        try {
            return f.getDouble(k);
        } catch (IllegalAccessException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Rules' number changed by u's modifiers (u null: Rules' own). */
    public static double param(Rules k, Unit u, String key) {
        return combine(base(k, key), of(u, key));
    }

    /** param's two parts, {base with its adds or the last set, the product of the muls}: for a sum in its own order. */
    public static double[] pparts(Rules k, Unit u, String key) {
        return parts(base(k, key), of(u, key));
    }

    /** One of u's own stats ({@link #STATS}), from its base. */
    public static double ustat(Unit u, String key, double base) {
        return combine(base, of(u, key));
    }

    /** A field of a skill as u uses it: the skill's own value changed by u's modifiers on it. */
    public static double sparam(Unit u, Skill s, String field) {
        if (s.grown()) return field(s, field);          // (GROWTH) its hero's cards are folded into the move already
        return combine(field(s, field), of(u, keys(s, field)));
    }

    public static double[] sparts(Unit u, Skill s, String field) {
        if (s.grown()) return new double[]{field(s, field), 1.0};       // (GROWTH)
        return parts(field(s, field), of(u, keys(s, field)));
    }

    /** The skill's own value of a field. */
    static double field(Skill s, String field) {
        return switch (field) {
            case "mult" -> s.mult;
            case "cost" -> s.cost;
            case "turns" -> s.turns;
            case "chance" -> s.chance;
            case "graze_kw" -> s.grazeKw;
            case "rider_off" -> s.riderOff;
            default -> throw new IllegalArgumentException("not a skill's field: " + field);
        };
    }

    /** The keys a skill's field answers to, in the model's order (it does not matter: a modifier's own order counts). */
    static String[] keys(Skill s, String field) {
        String kind = s.kind.name().toLowerCase(Locale.ROOT);
        List<String> k = new ArrayList<>(6);
        k.add(field + "@" + s.name);            // an evolved skill keeps its base's name
        k.add(field + "@kind:" + kind);
        k.add(field + "@all");
        k.add(field + "@target:" + s.target.name().toLowerCase(Locale.ROOT));
        if (s.element != null) k.add(field + "@element:" + s.element.name().toLowerCase(Locale.ROOT));
        if (s.kw != null) k.add(field + "@kw:" + s.kw.word);
        return k.toArray(new String[0]);
    }

    private static List<Mod> of(Unit u, String... keys) {
        if (u == null) return List.of();
        List<Mod> ms = u.mods;
        if (u.trades && u.style != null && !u.def.trade(u.style).worn().isEmpty()) {     // a style's price, on whoever wears it
            ms = new ArrayList<>(u.mods);
            ms.addAll(u.def.trade(u.style).worn());
        }
        if (ms.isEmpty()) return List.of();
        List<Mod> out = new ArrayList<>();
        for (Mod m : ms) {
            for (String key : keys) {
                if (m.key().equals(key)) {
                    out.add(m);
                    break;
                }
            }
        }
        return out;
    }

    /** {the base with its adds, or the last set; the product of the muls, 1.0 if none}: the model's parts(). */
    static double[] parts(double base, List<Mod> ms) {
        Mod last = null;
        for (Mod m : ms) if (m.op() == Mod.Op.SET) last = m;
        if (last != null) return new double[]{last.value(), 1.0};
        boolean adds = false;
        double sum = 0;                         // Python's sum(): from 0, left to right
        for (Mod m : ms) {
            if (m.op() == Mod.Op.ADD) {
                sum += m.value();
                adds = true;
            }
        }
        double b = adds ? base + sum : base;
        double mul = 1.0;
        for (Mod m : ms) if (m.op() == Mod.Op.MUL) mul = mul * m.value();
        return new double[]{b, mul};
    }

    /** The model's combine(): no modifier gives the base; none with a mul, or a set, gives the first part alone. */
    static double combine(double base, List<Mod> ms) {
        if (ms.isEmpty()) return base;
        double[] p = parts(base, ms);
        boolean mul = false, set = false;
        for (Mod m : ms) {
            mul |= m.op() == Mod.Op.MUL;
            set |= m.op() == Mod.Op.SET;
        }
        return !mul || set ? p[0] : p[0] * p[1];
    }
}
