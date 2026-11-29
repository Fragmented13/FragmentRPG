package dev.fragment.rpg.rules;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Every tunable number of the rules, under the name the reference model gives it in K. None has a value in this file:
 * they are read from {@code rpg/rules.json}, which {@code rules/tools/export_data.py} writes from the model, and a pack's
 * own rules.json can then change any of them ({@link #read}). The rules tab of the design doc says what each is for.
 */
public final class Rules {
    public static final String FILE = "rpg/rules.json";

    /** The multipliers of one kind of enemy: NORMAL, MINIBOSS, BOSS. */
    public static final class EnemyKind {
        public double hp = 1.0;
        public double dmg = 1.0;
        /** Added to the creature's own Resolve. */
        public int resolve;
        /** At or under this share of health the enemy acts twice a round. 0: never. */
        public double enrage;

        EnemyKind copy() {
            EnemyKind c = new EnemyKind();
            c.hp = hp;
            c.dmg = dmg;
            c.resolve = resolve;
            c.enrage = enrage;
            return c;
        }
    }

    // attribute points: at level 1, and for each level after it
    public int HERO_BASE, ALLY_BASE, ENEMY_BASE, PER_LEVEL, ENEMY_PER_LEVEL;
    // stats from attributes
    public double HP_BASE, HP_PER_VIT, STAT_BASE, SPEED_BASE, EVA_PER_AGI, GUARD_PER_VIT, WARD_PER_SPI;
    public double MANA_PER_SPI, FLOW_BASE, FLOW_PER_SPI, CRIT_BASE, CRIT_PER_LUCK, CRITPOW_BASE, CRITPOW_PER_MIGHT;
    // an attack
    public double ACCURACY, HIT_MIN, DMG_FLOOR, VARIANCE, GUARD_CUT;
    // mana: the share a fight starts with, what a Strike or a Guard brings on top of the turn's Flow, a caster's Strike
    public double START_MANA, STRIKE_FLOW, GUARD_FLOW, STRIKE_MAGIC;
    // Signature charge
    public int SIG_PER_ACTION, SIG_PER_HIT;
    // keywords and buffs
    public double BURN_MULT, CHILL_SPEED, CHILL_OUT, BUFFET_CUT, PAYOFF, RALLY, KW_PER_POINT, KW_MIN;
    public int STEADY_TURNS;
    /** A revived member stands at this share of health. */
    public double REVIVE_HP;
    // traits: one every so many levels, each this much more damage dealt and less taken
    public double TRAIT_OUT, TRAIT_IN;
    public int HERO_TRAIT_EVERY, ALLY_TRAIT_EVERY;
    // enemies
    public EnemyKind NORMAL, MINIBOSS, BOSS;
    /** Per act after the first, and per hero after the first. */
    public double ACT_STEP, COOP_HP, COOP_DMG;
    /** The difficulty tier: each adds TIER_STEP to every enemy's damage. 0 is the base game. */
    public int TIER;
    public double TIER_STEP;
    /** An enemy's healing move is on its list only while an ally is under this share of health. */
    public double HURT_BELOW;
    public int MAX_ROUNDS;
    // the run's shape
    public int ACTS, ACT_STAGES, MINI_AT, BOSS_AT, ACT_LEVELS, LEVEL_EVERY, ESCORTS;
    /** Normal enemies in a normal fight, by act. */
    public int[] NORMAL_COUNT;
    /** The stages of an act an event follows. A camp follows every other stage. */
    public int[] EVENT_AFTER;
    /** Gear is worth (level - GEAR_LAG) attribute points until real items exist. */
    public int GEAR_LAG;
    // stops
    public double CAMP_HEAL, GETUP, EVENT_SPRING, EVENT_HEAL, EVENT_CACHE;
    // potions
    public double POTION;
    public int POTIONS_START, POTIONS_MAX, POTION_BUY;
    // how long things take, for the simulator's minutes. They change no fight
    public double SEC_PARTY_ACTION, SEC_ENEMY_ACTION, SEC_REPEAT, MIN_CAMP, MIN_EVENT, MIN_LEVELUP;
    public int REPEAT;
    // the simulated player (a test helper): how often it slips, and when it drinks
    public double SLIP, QUICK_BELOW, DRINK_BELOW;
    public int DRINK_KEEP;

    private final Set<String> seen = new HashSet<>();

    private Rules() { }

    /** The numbers in this jar's rules.json. Fails if the file leaves one out. */
    public static Rules defaults() {
        Rules k = new Rules();
        try (InputStream in = Rules.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            List<String> unknown = k.read(new InputStreamReader(in, StandardCharsets.UTF_8));
            if (!unknown.isEmpty()) throw new IllegalStateException(FILE + " names rules that do not exist: " + unknown);
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
        List<String> missing = new ArrayList<>();
        for (Field f : fields()) if (!k.seen.contains(f.getName())) missing.add(f.getName());
        if (!missing.isEmpty()) throw new IllegalStateException(FILE + " leaves out: " + missing);
        return k;
    }

    /**
     * Lays a rules.json over these numbers: a rule the file names changes, every other keeps its value. For an enemy kind
     * only the fields the file gives change. Returns the names in the file that are not rules, for the caller to report.
     */
    public List<String> read(Reader reader) {
        JsonElement root = JsonParser.parseReader(reader);
        if (root == null || !root.isJsonObject()) throw new IllegalArgumentException("rules.json must be one object of NAME: value");
        List<String> unknown = new ArrayList<>();
        for (Map.Entry<String, JsonElement> e : root.getAsJsonObject().entrySet()) {
            if (!put(e.getKey(), e.getValue())) unknown.add(e.getKey());
        }
        return unknown;
    }

    /** Changes one number by name, as the model's command line does: "SLIP", or "BOSS.dmg" for an enemy kind's field. */
    public void set(String name, double value) {
        JsonElement v = new com.google.gson.JsonPrimitive(value);
        int dot = name.indexOf('.');
        if (dot < 0) {
            if (!put(name, v)) throw new IllegalArgumentException("no rule is named " + name);
            return;
        }
        JsonObject o = new JsonObject();
        o.add(name.substring(dot + 1), v);
        if (!put(name.substring(0, dot), o)) throw new IllegalArgumentException("no rule is named " + name);
    }

    public Rules copy() {
        Rules c = new Rules();
        try {
            for (Field f : fields()) {
                Object v = f.get(this);
                if (v instanceof EnemyKind kind) v = kind.copy();
                else if (v instanceof int[] a) v = a.clone();
                f.set(c, v);
            }
        } catch (IllegalAccessException e) {
            throw new IllegalStateException(e);
        }
        c.seen.addAll(seen);
        return c;
    }

    private boolean put(String name, JsonElement v) {
        Field f;
        try {
            f = Rules.class.getField(name);
        } catch (NoSuchFieldException e) {
            return false;
        }
        if (Modifier.isStatic(f.getModifiers())) return false;
        try {
            Class<?> t = f.getType();
            if (t == int.class) f.setInt(this, Json.whole(v, name));
            else if (t == double.class) f.setDouble(this, v.getAsDouble());
            else if (t == int[].class) f.set(this, Json.wholes(v, name));
            else if (t == EnemyKind.class) {
                if (!v.isJsonObject()) throw new IllegalArgumentException(name + " must be an object with hp, dmg, resolve, enrage");
                EnemyKind kind = f.get(this) == null ? new EnemyKind() : (EnemyKind) f.get(this);
                for (Map.Entry<String, JsonElement> e : v.getAsJsonObject().entrySet()) {
                    String what = name + "." + e.getKey();
                    switch (e.getKey()) {
                        case "hp" -> kind.hp = e.getValue().getAsDouble();
                        case "dmg" -> kind.dmg = e.getValue().getAsDouble();
                        case "resolve" -> kind.resolve = Json.whole(e.getValue(), what);
                        case "enrage" -> kind.enrage = e.getValue().getAsDouble();
                        default -> throw new IllegalArgumentException("no rule is named " + what);
                    }
                }
                f.set(this, kind);
            } else {
                return false;
            }
        } catch (IllegalAccessException e) {
            throw new IllegalStateException(e);
        } catch (RuntimeException e) {
            if (e instanceof IllegalArgumentException) throw e;
            throw new IllegalArgumentException("rule " + name + " cannot be " + v, e);
        }
        seen.add(name);
        return true;
    }

    private static List<Field> fields() {
        List<Field> out = new ArrayList<>();
        for (Field f : Rules.class.getFields()) if (!Modifier.isStatic(f.getModifiers())) out.add(f);
        return out;
    }
}
