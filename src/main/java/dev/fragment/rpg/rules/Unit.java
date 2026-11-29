package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;

/**
 * One fighter on either side: a hero, an ally (a creature in a party seat) or an enemy. All three are built the same way,
 * from attribute points shared out by the definition's six weights. Health and Signature charge carry from fight to
 * fight; everything under "within a fight" starts fresh ({@link #reset}).
 */
public final class Unit {
    public static final int PARTY = 0, ENEMIES = 1;

    public final String name;
    public final UnitDef def;
    public final int level;
    /** PARTY or ENEMIES. */
    public final int side;
    /** Might, Mind, Agility, Vitality, Spirit, Luck (the indexes are in Stats). */
    public final int[] attrs;
    /** The place in this fight: the party first, then the enemies. */
    public int slot;

    public final int maxHp;
    public final double power, magic, speed, evasion, guardStat, ward, maxMana, flow, crit, critPow;
    public final int potency, resolve;
    public final double threat;
    /** Accuracy is the same for everyone in v0; Pierce and Initiative are 0 until gear and traits raise them. */
    public double accuracy, pierce, init;
    /** At or under this share of health the unit acts twice a round. 0: never. */
    public final double enrage;
    /** Traits: the multiplier on damage dealt, and on damage taken. */
    public final double out, inn;
    /** The bar: Strike and the skills known at this level. */
    public final List<Skill> kit;
    public final Skill sig;

    public int hp;
    /** Signature charge, 100 when ready. It goes under 0 as the Signature is used, so that action charges nothing. */
    public int sigc;

    // within a fight
    public double mana;
    public int burnT;
    public double burnD;
    public int chill, buffet, steady;
    /** Staggered: the next action is lost. */
    public boolean stag;
    public boolean guard;
    public double shield;
    public int shieldT, rally;
    /** The share of damage the party's cover takes off, while coverT lasts. */
    public double cover;
    public int coverT, taunt;
    /** An enemy's shown moves, the next one first. */
    public final List<Intent> intents = new ArrayList<>();
    /** An enemy has used its once-a-fight move. */
    public boolean once;

    private Unit(Rules k, UnitDef def, int level, int side, int points, double hpMult, double dmgMult, int resolveAdd, double enrage, int traits) {
        this.name = def.name;
        this.def = def;
        this.level = level;
        this.side = side;
        int[] a = Stats.alloc(points, def.w);
        attrs = a;
        maxHp = Stats.round((k.HP_BASE + k.HP_PER_VIT * a[Stats.VITALITY]) * hpMult);
        power = (k.STAT_BASE + a[Stats.MIGHT]) * dmgMult;
        magic = (k.STAT_BASE + a[Stats.MIND]) * dmgMult;
        speed = k.SPEED_BASE + a[Stats.AGILITY];
        evasion = k.EVA_PER_AGI * a[Stats.AGILITY];
        guardStat = k.GUARD_PER_VIT * a[Stats.VITALITY];
        ward = k.WARD_PER_SPI * a[Stats.SPIRIT];
        maxMana = k.MANA_PER_SPI * a[Stats.SPIRIT];
        flow = k.FLOW_BASE + k.FLOW_PER_SPI * a[Stats.SPIRIT];
        crit = k.CRIT_BASE + k.CRIT_PER_LUCK * a[Stats.LUCK];
        critPow = k.CRITPOW_BASE + k.CRITPOW_PER_MIGHT * a[Stats.MIGHT];
        potency = a[Stats.MIND];
        resolve = def.resolve + resolveAdd;
        threat = def.threat;
        accuracy = k.ACCURACY;
        pierce = 0.0;
        init = 0.0;
        this.enrage = enrage;
        out = 1.0 + k.TRAIT_OUT * traits;
        inn = 1.0 - k.TRAIT_IN * traits;
        kit = List.copyOf(def.kitAt(level));
        sig = def.sig;
        hp = maxHp;
        sigc = 0;
        reset(k);
    }

    /** Gear, until real items exist: plain attribute points, none at level 1. */
    public static int gear(Rules k, int level) {
        return Math.max(0, level - k.GEAR_LAG);
    }

    public static Unit hero(Rules k, UnitDef def, int level) {
        return new Unit(k, def, level, PARTY, k.HERO_BASE + k.PER_LEVEL * (level - 1) + gear(k, level), 1.0, 1.0, 0, 0.0,
                level / k.HERO_TRAIT_EVERY);
    }

    /** A creature in a party seat. */
    public static Unit ally(Rules k, UnitDef def, int level) {
        return new Unit(k, def, level, PARTY, k.ALLY_BASE + k.PER_LEVEL * (level - 1) + gear(k, level), 1.0, 1.0, 0, 0.0,
                level / k.ALLY_TRAIT_EVERY);
    }

    /** An enemy: its kind's multipliers, steeper each act, for each hero after the first and for each difficulty tier. */
    public static Unit enemy(Rules k, UnitDef def, int level, Rules.EnemyKind kind, int act, int heroes) {
        double step = 1.0 + k.ACT_STEP * (act - 1);
        double hp = kind.hp * step * (1.0 + k.COOP_HP * (heroes - 1));
        double dmg = kind.dmg * step * (1.0 + k.COOP_DMG * (heroes - 1)) * (1.0 + k.TIER_STEP * k.TIER);
        return new Unit(k, def, level, ENEMIES, k.ENEMY_BASE + k.ENEMY_PER_LEVEL * (level - 1), hp, dmg, kind.resolve, kind.enrage, 0);
    }

    /** A fight starts: a quarter of the mana pool, and nothing left over from the last fight. */
    public void reset(Rules k) {
        mana = maxMana * k.START_MANA;
        burnT = 0;
        burnD = 0.0;
        chill = 0;
        buffet = 0;
        stag = false;
        steady = 0;
        guard = false;
        shield = 0.0;
        shieldT = 0;
        rally = 0;
        cover = 0.0;
        coverT = 0;
        taunt = 0;
        intents.clear();
        once = false;
    }

    /** After a level-up: the same share of health as before, and the same Signature charge. */
    public void carry(Unit old) {
        hp = old.hp > 0 ? Math.max(1, Stats.round((double) (maxHp * old.hp) / old.maxHp)) : 0;
        sigc = old.sigc;
    }

    /** Actions a round: a boss acts twice once its health is at or under its enrage share. */
    public int acts() {
        return enrage != 0.0 && hp <= enrage * maxHp ? 2 : 1;
    }

    public boolean has(Skill.Keyword kw) {
        return switch (kw) {
            case BURN -> burnT > 0;
            case CHILL -> chill > 0;
            case BUFFET -> buffet > 0;
            case STAGGER -> stag;
        };
    }

    public boolean alive() {
        return hp > 0;
    }

    @Override
    public String toString() {
        return name;
    }
}
