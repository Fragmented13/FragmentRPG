package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * One fighter on either side: a hero, an ally (a creature in a party seat) or an enemy. All three are built the same
 * way, from attribute points shared out by the definition's six weights; Armour, Ward, rank and Speed come from the
 * class or the creature and no level changes them. Health, Signature charge, flips, class power uses and sidesteps
 * carry from fight to fight; everything under "within a fight" starts fresh ({@link #reset}).
 */
public final class Unit {
    public static final int PARTY = 0, ENEMIES = 1;

    /** What the Dungeon's dice, or an elite's door, put on an enemy. */
    public enum Affix {
        ARMOURED, SWIFT, REGENERATING, VENGEFUL, SPLITTING;

        public final String word = name().toLowerCase(java.util.Locale.ROOT);
    }

    public final String name;
    public final UnitDef def;
    public final int level;
    /** PARTY or ENEMIES. */
    public final int side;
    /** Might, Mind, Agility, Vitality, Spirit, Luck (the indexes are in Stats). */
    public final int[] attrs;
    /** The place in this fight: the party first, then the enemies; what an elite leaves as it splits comes last. */
    public int slot;

    /** An armoured elite has more; what a splitting one leaves has less. */
    public int maxHp;
    public double power, magic;
    public double maxMana;
    /** ... the spores under a member hold its flow back for a turn (FOES). */
    public double flow;
    public final double critPow;
    public final double threat;
    /** At or under this share of health the unit acts twice a round. 0: never. */
    public final double enrage;
    /** Traits: the multiplier on damage dealt, and on damage taken. */
    public final double out, inn;
    /** The number a blade, a claw or an arrow must reach, and the number a spell must reach. */
    public int armour, ward;
    public UnitDef.Rank rank;
    /** The Armour it has for standing in front of a party with no front rank (Rules.FRONT_STAND): kept by restat. */
    public int stood;
    /** Added to the order roll. */
    public final int speed;
    public final boolean hero, undead;
    /** What it is weak to and resists (E2): its kind's. */
    public final java.util.Set<Skill.Element> weak, resist;
    /**
     * The bar's skills, the Strike first: an ally's and an enemy's, every one known at its level; a hero's, those it
     * carries (Rules.CARRY beside the Strike at most). A run sets it when a hero lets a skill go ({@link Run#leave}).
     */
    public List<Skill> kit;
    public Skill sig;
    /** A hero's class power, with its uses until the next camp; null for none. */
    public final UnitDef.Power classPower;
    /** A hero's reaction; null for none. */
    public final UnitDef.Reaction reaction;
    public int flipsMax, sidesMax;
    public int usesMax;
    /** Its cards (id to rank, in the order taken) and evolutions (ids), with Rules.CARDS: the run's, by seat. */
    public final Map<String, Integer> cards = new LinkedHashMap<>();
    public final List<String> evos = new ArrayList<>();
    // what the cards' rows leave within a fight (Paint)
    /** Rows fired with a "once": (card, row) to the mark of the span it fired in. */
    public final Map<String, Integer> painted = new java.util.HashMap<>();
    /** Actions a "skip" took from it; a d4 owed to its next attack roll; whose goad its next attacks go at, and how many. */
    public int skip;
    public boolean d4Owed, gritFree;
    public Unit goadBy;
    public int goadN;
    /**
     * Its own modifiers, read by {@link Param} (the model's u.mods, Dec 16): upgrades, a subclass's price, traits. None
     * yet. After a change, {@link #restat()} works its own stats out again.
     */
    public final List<Mod> mods = new ArrayList<>();
    /** Rules.TRADES was on when it was made: a style it wears brings that style's "worn" modifiers (the model's mods_of). */
    public final boolean trades;
    /** Its own stats before any modifier: what {@link #restat()} starts from. */
    public final int baseArmour, baseWard;
    /** ... these two grow with the points a hero places ({@link dev.fragment.rpg.rules.points.Points}). */
    public int baseFlips, baseSides;
    /** ... these two grow as a hero levels with GROWTH ({@link dev.fragment.rpg.rules.growth.Grown}). */
    public int baseHp;
    public double baseMana;
    /** (POINTS) Its power, magic, health, mana, flow, flips and sidesteps before any point was placed; null: none ever was. */
    public double[] raw;
    /** (POINTS) So much more on the Strike of a hero who fights with spells; so much less from a spell for one who has none. */
    public double arm, mail;

    // a creature's trick (UnitDef.Trick), once it has it
    public boolean wild, pack, pounces, stands, brittle, numbs;
    /** (AURA 1) A witch who chants for the others of her side while she stands. */
    public boolean aura;
    /** Null for none. */
    public Affix affix;
    /** A mini-boss or a boss. */
    public boolean big;
    /** The stage of the run an enemy is met at. */
    public int stage = 1;
    /** Its side in this fight, the living and the fallen; and the other side. */
    public List<Unit> team, opp;
    /** A hero's style, kept for the run ({@link Run#become}); null for none. */
    public UnitDef.Style style;
    /** The Seer's kept dice, the run's own list (Supplies.kept), while she is a Seer in this fight; null otherwise. */
    public List<Integer> kept;

    // kept from fight to fight
    public int hp;
    /** Signature charge, 100 when ready. It goes under 0 as the Signature is used, so that action charges nothing. */
    public int sigc;
    /** Dice a hero may still turn over, class power uses and sidesteps left: a camp gives them back. */
    public int flips, uses, sides;

    // within a fight
    public double mana;
    public int burnT;
    public double burnD;
    public int chill, buffet, steady;
    /** Staggered: its next roll is the lower of two dice with Rules.STAGGER_OFF taken off. */
    public boolean stag;
    /** The slot of the unit that laid each status (E1: a party member's index, or an enemy's slot); -1 for nobody yet. */
    public int burnBy = -1, chillBy = -1, buffetBy = -1, stagBy = -1, dazzleBy = -1;
    /** Dazzle's turns (E4); a Topple's share on a big enemy's next move (E3), -1 for none. */
    public int dazzle;
    public double topcut = -1;
    /** GUARD_SIDE's free sidestep used this Guard. */
    public boolean guardSided;
    /** (C3) The seats whose Grudge marks it; attacks its Step In covered this round; Second Sight's uses this fight; the round its Thread Turner was used (-1: none). */
    public final java.util.Set<Integer> marks = new java.util.HashSet<>();
    public int stepsRound, allyFlipsUsed, foeFlipRound = -1;
    /** (R2, the Ranger) Kill Draw waiting for her next shot; Steady on this turn's shot; her Follow Shot used this round; the turns of a Quarry on this enemy. */
    public boolean killdraw, steadied, followed;
    public int quarry;
    /** (C6) The seat of the Ranger who laid this enemy's Quarry (-1: none); her waiting die came from a Kill Draw (not a card's edge). */
    public int quarryBy = -1;
    public boolean killfree;
    /** (S2, the Skald) Her Verses this fight; Anthem's higher of two on this unit's next roll; a Tempo on its next skill. */
    public int verses;
    public boolean anthem, tempo;
    /** (B1) The Aberrant Brute's Bloat pips (Rules.BLOAT); the witch's told Chant: its rounds left (AURA 2). */
    public int bloat, chantLeft;
    /** (B4) Bloat filled: the Brute's next showing is Burst, with no draw. */
    public boolean burstDue;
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
    /** The order roll: d20 + Speed, rolled once a fight. */
    public int order;
    /** Nothing has hurt it since its last turn began (a regenerating elite heals only then). */
    public boolean unhurt;
    /** Who brought it to 0, for a vengeful elite; null if nobody's blow did. */
    public Unit killer;
    /** A fallen enemy whose dying has been played. */
    public boolean gone;
    /** Turns it still cowers from a Daybreak: it does not act, and is freed the moment it is hurt. */
    public int cower;
    /** Numbed by a Ghoul: its next turn is a Strike or a Guard. */
    public int numb;
    /** Has used its Onrush, or its Daybreak, in this fight. */
    public boolean surged, dawned;
    /** A reaction used this round: Step In, Payback, Vigil. */
    public boolean stepped, paid, vigiled;
    /** The party members whose Step In, and whose Vigil, stand by this one, in seat order (each its own): set for a fight. */
    public List<Unit> steppers = List.of(), keepers = List.of();
    // what styles keep within a fight
    /** The Crusader has smitten in this fight; the Dawn Priest is owed two dice on her next Smite. */
    public boolean smote, dawn;
    /** A die the Seer placed on this unit's next roll: that roll is this face and nothing is drawn for it; 0 for none. */
    public int fate;
    /** Step Ins this unit fired, and hits that landed on it, in this fight (two deeds); hits that hardened the Juggernaut. */
    public int steps, blows, jugh;
    /** The lowest share of health it has had in this fight (the Berserker's deed). */
    public double lowest;

    // ---- (GROWTH) growth's second version (rules.growth): null, empty or nothing while Rules.GROWTH is 0
    /** A hero's forms, cards and trophy, and what they make of it; null for anyone growth gives nothing. */
    public dev.fragment.rpg.rules.growth.Grown grown;
    /** The gold faces of its die (Never Twice), oldest first: kept from fight to fight, till a camp at the most. */
    public final List<Integer> gold = new ArrayList<>(0);
    /** Where it is when it does not stand in its own rank: the rank it was moved into, or away, among the band, under the ground; null: in its own. */
    public UnitDef.Rank at;
    /** The marks it wears, by name, in the order they came. */
    public final Map<String, dev.fragment.rpg.rules.growth.Mark> worn = new LinkedHashMap<>(4);
    /** The traits of the shield it bears; null for a plain one. */
    public dev.fragment.rpg.rules.growth.Aegis aegis;
    /** What it has laid, in the order laid. */
    public final List<dev.fragment.rpg.rules.growth.Thing> things = new ArrayList<>(2);
    /** What growth counts on it in this fight. */
    public dev.fragment.rpg.rules.growth.Notes notes;
    /** The fight it is in, and the use of a move it has in hand. */
    public dev.fragment.rpg.rules.growth.Field field;
    public dev.fragment.rpg.rules.growth.Cast cast;

    // ---- (FOES) the lands' creatures (rules.foes): null, false or nothing while Rules.FOES is 0
    /** A creature's trick, how it stands, and what its fight has in common with every other's. */
    public dev.fragment.rpg.rules.foes.Trick trk;
    public dev.fragment.rpg.rules.foes.State tk;
    public dev.fragment.rpg.rules.foes.Ring ring;
    /** A member: the Spider whose thread may hold it; pulled into the front rank till its turn ends; the Burner's fire is on it. */
    public Unit tied;
    public boolean pulled, lit;
    /** A member's flow while spores hold it back, else NaN. */
    public double flowWas = Double.NaN;
    /** An enemy: whom its last move on one member went at (Rules.AIM_SPREAD). */
    public Unit aimed;
    /** (WOUNDS) Health that nothing mends before the fight is over: what a told blow took of it. */
    public int wound;
    /** An enemy: the journey's factor on its health, for whoever joins it ({@link #sturdier}). */
    public double hpx = 1.0;
    /** An enemy: called back from the dead once; gone without having fallen. */
    public boolean called, leftUs;
    /** The stage and the heroes it was made for, and its Power then: what joins it is made the same way. */
    public Stage madeAt;
    public double madeFor, power0 = 1.0;

    /** The rank it stands in now: the one it was moved into (GROWTH, FOES), else its own; or where it is instead of in one. */
    public UnitDef.Rank stands() {
        return at != null ? at : rank;
    }

    private Unit(Rules k, UnitDef def, int level, int side, int points, double hpMult, double dmgMult, double enrage, int traits, boolean hero) {
        this.name = def.name;
        this.def = def;
        this.trades = k.trades();
        this.level = level;
        this.side = side;
        int[] a = Stats.alloc(points, def.w);
        attrs = a;
        maxHp = Stats.round((k.HP_BASE + k.HP_PER_VIT * a[Stats.VITALITY]) * hpMult);
        power = (k.STAT_BASE + a[Stats.MIGHT]) * dmgMult;
        magic = (k.STAT_BASE + a[Stats.MIND]) * dmgMult;
        maxMana = k.MANA_PER_SPI * a[Stats.SPIRIT];
        flow = k.FLOW_BASE + k.FLOW_PER_SPI * a[Stats.SPIRIT];
        critPow = k.CRITPOW_BASE + k.CRITPOW_PER_MIGHT * a[Stats.MIGHT];
        threat = def.threat;
        this.enrage = enrage;
        out = 1.0 + k.TRAIT_OUT * traits;
        inn = 1.0 - k.TRAIT_IN * traits;
        armour = def.armour;
        ward = def.ward;
        rank = def.rank;
        speed = def.speed;
        this.hero = hero;
        undead = def.undead;
        weak = def.weak;
        resist = def.resist;
        kit = List.copyOf(hero ? def.carriedAt(level, k.CARRY) : def.kitAt(level));
        sig = def.sig;
        flipsMax = hero ? (int) (k.FLIP_PER_LUCK * a[Stats.LUCK]) : 0;
        classPower = hero && k.POWERS != 0 ? def.power : null;
        usesMax = classPower != null ? (int) Param.param(k, this, "POWER_USES") : 0;
        boolean dodges = side == PARTY && (hero || k.ALLY_SIDES != 0) && k.AGI_PER_SIDE > 0;
        sidesMax = dodges ? a[Stats.AGILITY] / k.AGI_PER_SIDE : 0;
        UnitDef.Reaction r = hero && k.REACTIONS != 0 ? def.reaction : null;
        if (r != null) {
            boolean on = switch (r) {
                case STEP_IN -> Param.param(k, this, "STEP_IN") != 0;
                case PAYBACK -> Param.param(k, this, "PAYBACK") != 0;
                case AFTERGLOW -> Param.param(k, this, "AFTERGLOW") != 0;
                case VIGIL -> Param.param(k, this, "VIGIL") != 0;
                case FOLLOW_SHOT -> Param.param(k, this, "FOLLOW_AT") != 0;
                case REFRAIN -> Param.param(k, this, "VERSE_MAX") != 0;
            };
            if (!on) r = null;
        }
        reaction = r;
        baseArmour = armour;
        baseWard = ward;
        baseHp = maxHp;
        baseMana = maxMana;
        baseFlips = flipsMax;
        baseSides = sidesMax;
        hp = maxHp;
        sigc = 0;
        flips = flipsMax;
        uses = usesMax;
        sides = sidesMax;
        reset(k);
    }

    /**
     * Its own stats from their bases and its modifiers, after {@link #mods} changed (the model's restat): Armour, Ward,
     * health (a unit at full stays full), mana, flips and sidesteps the most a rest. A stat Java keeps whole refuses a
     * modifier that would leave it in parts. Health, flips and sidesteps in hand are the caller's to set.
     */
    public void restat() {
        armour = whole(Param.ustat(this, "armour", baseArmour), "armour") + stood;
        ward = whole(Param.ustat(this, "ward", baseWard), "ward");
        boolean full = hp == maxHp;
        maxHp = whole(Param.ustat(this, "max_hp", baseHp), "max_hp");
        if (full) hp = maxHp;
        maxMana = Param.ustat(this, "max_mana", baseMana);
        flipsMax = whole(Param.ustat(this, "flips", baseFlips), "flips");
        sidesMax = whole(Param.ustat(this, "sides", baseSides), "sides");
    }

    private int whole(double x, String what) {
        if (x != Math.rint(x)) throw new IllegalArgumentException(name + "'s " + what + " would be " + x + ": Java keeps it whole");
        return (int) x;
    }

    /** Gear, until real items exist: plain attribute points, none at level 1. */
    public static int gear(Rules k, int level) {
        return Math.max(0, level - k.GEAR_LAG);
    }

    public static Unit hero(Rules k, UnitDef def, int level) {
        return hero(k, def, level, 1);
    }

    /** ... in a run that has had attribute points since this level (Rules.POINTS): the hidden ones a level from there are fewer. */
    public static Unit hero(Rules k, UnitDef def, int level, int since) {
        if ("RANGER".equals(def.needs) && k.RANGER == 0) throw new IllegalArgumentException("the " + def.name + " needs RANGER=1");     // the model's class_t
        if ("SKALD".equals(def.needs) && k.SKALD == 0) throw new IllegalArgumentException("the " + def.name + " needs SKALD=1");
        def = def.played(k);            // (S4) the Skald's kit with JEER_FIRST 0 is S1's
        int points = k.points() ? dev.fragment.rpg.rules.points.Points.hidden(k, level, since) : k.HERO_BASE + k.PER_LEVEL * (level - 1) + gear(k, level);
        return new Unit(k, def, level, PARTY, points, 1.0, 1.0, 0.0, level / k.HERO_TRAIT_EVERY, true);
    }

    /** A creature in a party seat. A Wolf has the pack as its passive. */
    public static Unit ally(Rules k, UnitDef def, int level) {
        Unit u = new Unit(k, def, level, PARTY, k.ALLY_BASE + k.PER_LEVEL * (level - 1) + gear(k, level), 1.0, 1.0, 0.0,
                level / k.ALLY_TRAIT_EVERY, false);
        u.pack = k.TRICKS != 0 && k.PACK != 0 && k.ALLY_PACK != 0 && def.trick == UnitDef.Trick.PACK;
        return u;
    }

    /**
     * An enemy met at a stage: its kind's multipliers, more health each act, more of both for each hero after the first
     * and more damage for each difficulty tier; and its creature's trick.
     */
    public static Unit enemy(Rules k, UnitDef def, Stage st, Rules.EnemyKind kind, boolean big, double heroes) {
        double act = 1.0 + k.ACT_STEP * (st.act - 1);
        double hpStep = k.SEATS != 0 && heroes < 1 ? k.SEAT_HP_LOW : k.COOP_HP;
        double hp = kind.hp * act * (1.0 + k.ACT_HP * (st.act - 1)) * Math.max(0.25, 1.0 + hpStep * (heroes - 1));
        double dmg = kind.dmg * (1.0 + k.ACT_DMG * (st.act - 1)) * (1.0 + (k.SEATS != 0 ? k.SEAT_STEP : k.COOP_DMG) * (heroes - 1))
                * (1.0 + k.TIER_STEP * k.TIER);
        if (k.BOSS1 != 1.0 && kind == k.BOSS && st.act == 1) dmg *= k.BOSS1;      // a gentler first boss
        double enrage = kind.enrage;
        dev.fragment.rpg.rules.foes.Foes.Creature own = k.FOES != 0 ? k.foes().creature(def.name) : null;
        if (own != null) {                  // (FOES) a creature's own size beside a plain enemy's
            hp *= own.hp();
            dmg *= own.dmg();
            if (!Double.isNaN(own.enrage())) enrage = own.enrage();
        }
        Unit u = new Unit(k, def, st.level, ENEMIES, k.ENEMY_BASE + k.ENEMY_PER_LEVEL * (st.level - 1), hp, dmg, enrage, 0, false);
        u.stage = st.stage;
        u.big = big;
        if (k.FOES != 0) {
            u.madeAt = st;
            u.madeFor = heroes;
            u.power0 = u.power;
        }
        u.tricks(k);
        return u;
    }

    /** This enemy with x times the health it was made with (the journey's FOEHP). */
    public void sturdier(double x) {
        maxHp = Math.max(1, Stats.round(maxHp * x));
        hp = Math.max(1, Stats.round(hp * x));
        hpx *= x;
    }

    /** One of the two a splitting elite leaves: its creature at its level, with its Power and Magic and a share of its health. */
    public static Unit split(Rules k, Unit f) {
        Unit c = new Unit(k, f.def, f.level, ENEMIES, k.ENEMY_BASE + k.ENEMY_PER_LEVEL * (f.level - 1), 1.0, 1.0, 0.0, 0, false);
        c.power = f.power;
        c.magic = f.magic;
        c.stage = f.stage;
        c.ring = f.ring;                    // (FOES)
        c.madeAt = f.madeAt;
        c.madeFor = f.madeFor;
        c.power0 = f.power0;
        c.tricks(k);
        c.maxHp = c.hp = Math.max(1, Stats.round(k.SPLIT * f.maxHp));
        c.order = f.order;
        return c;
    }

    /** Gives an enemy its creature's trick, from the stage the tricks arrive at. */
    private void tricks(Rules k) {
        boolean on = k.TRICKS != 0 && stage >= k.TRICKS_FROM;
        UnitDef.Trick t = def.trick;
        wild = on && k.WILD != 0 && t == UnitDef.Trick.WILD;
        pack = on && k.PACK != 0 && t == UnitDef.Trick.PACK;
        pounces = on && k.POUNCE > 0 && t == UnitDef.Trick.PACK;
        stands = on && k.STAND > 0 && t == UnitDef.Trick.STANDS;
        brittle = on && k.BLUNT != 1.0 && t == UnitDef.Trick.BRITTLE;
        numbs = on && k.NUMB != 0 && t == UnitDef.Trick.NUMBS;
        if (on && k.WILD != 0 && k.CHIEF_WILD == 1 && name.equals(CHIEFTAIN)) wild = true;      // wild the whole fight (left out)
        aura = on && k.AURA == 1 && name.equals(WITCH) && stage >= k.AURA_FROM;                // the first draft: always on
        if (k.FOES != 0) dev.fragment.rpg.rules.foes.Tricks.give(this, k);
    }

    /** The creatures B1 names (the model reads them by name). */
    public static final String CHIEFTAIN = "Trork Chieftain", WITCH = "Trork Doctor Witch", BRUTE = "Aberrant Brute", GHOUL = "Ghoul";

    /** How far it can be mended now: its health, less its deep wounds. */
    public int top() {
        return maxHp - wound;
    }

    /** On its feet again: whoever fell and stands up has no wound. */
    public void stand(int hp) {
        wound = 0;
        this.hp = hp;
    }

    /** A fight starts: a quarter of the mana pool, and nothing left over from the last fight. */
    public void reset(Rules k) {
        mana = maxMana * k.START_MANA;
        burnT = 0;
        burnD = 0.0;
        chill = 0;
        buffet = 0;
        stag = false;
        burnBy = chillBy = buffetBy = stagBy = dazzleBy = -1;
        guardSided = false;
        marks.clear();
        stepsRound = 0;
        killdraw = steadied = followed = killfree = false;
        quarry = 0;
        quarryBy = -1;
        verses = Dice.sings(this) ? (int) Param.param(k, this, "VERSE_START") : 0;
        anthem = tempo = false;
        bloat = chantLeft = 0;
        burstDue = false;
        allyFlipsUsed = 0;
        foeFlipRound = -1;
        dazzle = 0;
        topcut = -1;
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
        order = 0;
        unhurt = true;
        killer = null;
        gone = false;
        cower = 0;
        numb = 0;
        surged = false;
        dawned = false;
        stepped = false;
        paid = false;
        vigiled = false;
        smote = false;
        dawn = false;
        fate = 0;
        gritFree = false;
        painted.clear();
        skip = 0;
        d4Owed = false;
        goadBy = null;
        goadN = 0;
        steps = 0;
        blows = 0;
        jugh = 0;
        lowest = 1.0;
        at = null;                      // (GROWTH, FOES)
        worn.clear();
        aegis = null;
        things.clear();
        notes = null;
        field = null;
        cast = null;
        aimed = null;
        wound = 0;
        tied = null;                    // (FOES)
        pulled = lit = false;
        ring = null;
    }

    /** After a level-up: the same share of health as before, what was left of everything a camp gives back, its style. */
    public void carry(Unit old) {
        style = old.style;
        hp = old.hp > 0 ? Math.max(1, Stats.round((double) (maxHp * old.hp) / old.maxHp)) : 0;
        sigc = old.sigc;
        flips = Math.min(flipsMax, old.flips);
        uses = Math.min(usesMax, old.uses);
        sides = Math.min(sidesMax, old.sides);
        gold.clear();                   // (GROWTH)
        gold.addAll(old.gold);
    }

    /** What a camp gives back: full health (the fallen stand), flips, class power uses, sidesteps. */
    public void rest() {
        hp = maxHp;
        flips = flipsMax;
        uses = usesMax;
        sides = sidesMax;
        gold.clear();                   // (GROWTH) gold faces last from camp to camp at the most
    }

    /** Actions a round: a boss acts twice once its health is at or under its enrage share. */
    public int acts() {
        if (trk == dev.fragment.rpg.rules.foes.Trick.KNEEL && tk.n == 1) return 1;       // (FOES) on his knees: one, to rise
        return enrage != 0.0 && hp <= enrage * maxHp ? 2 : 1;
    }

    /** Has this hero's class this style? */
    public boolean mayBe(UnitDef.Style st) {
        return hero && def.styles.contains(st);
    }

    public boolean has(Skill.Keyword kw) {
        return switch (kw) {
            case BURN -> burnT > 0;
            case CHILL -> chill > 0;
            case BUFFET -> buffet > 0;
            case STAGGER -> stag;
            case DAZZLE -> dazzle > 0;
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
