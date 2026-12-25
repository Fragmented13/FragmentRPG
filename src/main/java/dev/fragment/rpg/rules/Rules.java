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
 * Every tunable number of the rules, under the name the reference model gives it ({@code rules/rules_d20.py}: its D, and
 * what it still reads of rules_v0's K). None has a value in this file: they are read from {@code rpg/rules.json},
 * which {@code rules/tools/export_d20.py} writes from the model, and a pack's own rules.json can then change any of
 * them ({@link #read}). The design doc's d20 tab says what each is for.
 */
public final class Rules {
    public static final String FILE = "rpg/rules.json";

    /** The multipliers of one kind of enemy: NORMAL, MINIBOSS, BOSS. */
    public static final class EnemyKind {
        public double hp = 1.0;
        public double dmg = 1.0;
        /** At or under this share of health the enemy acts twice a round. 0: never. */
        public double enrage;

        EnemyKind copy() {
            EnemyKind c = new EnemyKind();
            c.hp = hp;
            c.dmg = dmg;
            c.enrage = enrage;
            return c;
        }
    }

    // attribute points: at level 1, and for each level after it
    public int HERO_BASE, ALLY_BASE, ENEMY_BASE, PER_LEVEL, ENEMY_PER_LEVEL;
    // what attributes give: health, Power and Magic, mana and its Flow, what a crit multiplies by
    public double HP_BASE, HP_PER_VIT, STAT_BASE, MANA_PER_SPI, FLOW_BASE, FLOW_PER_SPI, CRITPOW_BASE, CRITPOW_PER_MIGHT;
    // mana: the share a fight starts with, what a Strike or a Guard brings on top of the turn's Flow, a caster's Strike
    public double START_MANA, STRIKE_FLOW, GUARD_FLOW, STRIKE_MAGIC;
    // Signature charge
    public int SIG_PER_ACTION, SIG_PER_HIT;
    // keywords and buffs
    public double BURN_MULT, PAYOFF, RALLY;
    public int STEADY_TURNS;
    /** A revived member stands at this share of health. */
    public double REVIVE_HP;
    // traits: one every so many levels, each this much more damage dealt and less taken
    public double TRAIT_OUT, TRAIT_IN;
    public int HERO_TRAIT_EVERY, ALLY_TRAIT_EVERY;

    // the die
    /** Added to every roll, by everyone, at every level. */
    public int BONUS;
    /** A blade, a claw or an arrow that falls short by this much or less still grazes. */
    public int GRAZE;
    /** A graze does this share of the damage. */
    public double GRAZE_DMG;
    /** More Armour for a back-rank target against arrows, while its front holds. */
    public int COVER;
    /** A blade's rider lands when the roll meets the target's Ward and this much more: at BONUS, the die alone. */
    public int RIDER;
    /** The share of a blow's damage a guarding target takes, beside the lower die. */
    public double GUARD_CUT;
    /** What a Stagger takes off the unit's next roll, beside the lower die. */
    public int STAGGER_OFF;
    /** A hero's flips a rest: this share of its Luck, rounded down. */
    public double FLIP_PER_LUCK;
    /**
     * Angel's ladder (Dec 12): a party member's die that shows this face or more, and hits, is a crit (a natural 20 is
     * one whatever it needed). Lowered by Luck: see LUCK_PER_FACE.
     */
    public int CRIT_FROM;
    /** ... and an enemy's die. */
    public int CRIT_FROM_FOE;
    /** What a natural 20 does, as a multiple of what a crit does: the better crit. */
    public double CRIT_TOP;
    /** A party member's crit starts one face lower for every so many points of its Luck (0: no) ... */
    public int LUCK_PER_FACE;
    /** ... by this many faces at the most. */
    public int CRIT_FACES;

    // class powers
    /** 0: no class powers. Otherwise each hero has one, with POWER_USES uses until the next camp. */
    public int POWERS, POWER_USES;
    /** The Tank's Grit: a quick mend of this share of his health. 0: none. */
    public double GRIT;
    /** The Warrior's Onrush: a second action this turn, declared before its first. 0: none. */
    public int ONRUSH;
    /** The Mage's Draw Deep: this share of her mana back, quick. 0: none. */
    public double DRAW;
    /** The Healer's Daybreak: undead her roll hits cower for this many turns, until hurt. 0: none. */
    public int DAYBREAK;

    // creature tricks
    /** 0: no creature has its trick. Otherwise they have them from stage TRICKS_FROM. */
    public int TRICKS, TRICKS_FROM;
    /** Wild swings (two dice, the higher, on its attacks and on attacks on it); the pack; the pack for a Wolf of the party. */
    public int WILD, PACK, ALLY_PACK;
    /** The weight of a Wolf's Pounce among its moves. 0: none. */
    public double POUNCE;
    /** A Zombie brought to 0 stands at 1 unless the blow was fire, light, a crit, or its die showed this or more. 0: it falls like anyone. */
    public int STAND;
    /** What a blunt blow does to a Skeleton Archer. 1: nothing more. */
    public double BLUNT;
    /** A Ghoul's Rend numbs when its die alone meets the target's Ward. 0: no. */
    public int NUMB;
    /** The stage from which an archer may loose a Volley on the whole back rank. */
    public int VOLLEY_FROM;
    /**
     * The Trork Chieftain's wild swings: 0 none; 1 the whole fight (measured and left out); 2 Bloodrage (B1), only at or
     * under his enrage share of health.
     */
    public int CHIEF_WILD;
    /**
     * The Trork Doctor Witch's chant: 0 none; 1 always on from stage AURA_FROM while she stands (the first draft); 2 a told
     * move, Chant (B1), weight 1 from stage VOLLEY_FROM, that gives her side a d4 on its rolls until her next turn.
     */
    public int AURA, AURA_FROM;
    /**
     * Enemies that ask for an answer (B1, the enemies lane's spec, sections 0 and 1), each off by default. OMEN: the Omen
     * engine (a told wind-up, Brace pips, broken by pips or a Stagger), on by itself or by either of the next two. BLOAT:
     * this many blade-hit pips on the Aberrant Brute (a crit two) make his next shown move Burst (0: off). EARTHSPLIT: the
     * Trork Chieftain may show Earthsplitter. NUMB_ANY: the Ghoul's Rend numbs on any hit, and weighs 2 of 4.
     */
    public int OMEN, BLOAT, EARTHSPLIT, NUMB_ANY;
    /** (B4) 1: an Omen's hit or crit on a guarding party member is a graze (not spending the Guard's sidestep); 0: as any blow. */
    public int OMEN_GUARD;

    /** Is the Omen engine on (the model's omen_on)? */
    public boolean omens() {
        return OMEN != 0 || BLOAT != 0 || EARTHSPLIT != 0 || FOES != 0;
    }

    // the sidestep and the reactions
    /** A party member has one sidestep a rest for every so many points of Agility. 0: none. ALLY_SIDES 0: heroes alone. */
    public int AGI_PER_SIDE, ALLY_SIDES;
    /** A blow that would take this share of one's health or more, past any shield, is sidestepped: it grazes. */
    public double SIDE_AT;
    /** 0: no class has its reaction. */
    public int REACTIONS;
    /** The Tank's Step In: 1, for an ally in his rank; 2, in either rank; 0, none. */
    public int STEP_IN;
    /** The Warrior's Payback: an attack on him whose die shows this or less is answered with a Strike. 0: none. */
    public int PAYBACK;
    /** The Mage's Afterglow: a spell she pays for whose die shows this or more lands again at ECHO of what it did. 0: none. */
    public int AFTERGLOW;
    public double ECHO;
    /** The Healer's Vigil: a mend of this share of her Magic for VIGIL_MANA when a blow leaves an ally under VIGIL_AT of its health. */
    public double VIGIL, VIGIL_AT, VIGIL_MANA;

    // styles (the d20 tab, "What a hero carries: styles"; taken with Angel's four calls of Dec 13)
    /** 0: no hero changes into a style. A deed counts from this stage on. */
    public int STYLES, STYLE_FROM;
    /** The Fire Mage: a spell of hers whose die shows these faces also Burns. */
    public int FIRE_FROM, FIRE_TO;
    /**
     * The Ice Mage: a creature she has chilled keeps the lower of two dice in place of a d4 off, and loses its action
     * on ICE_LOSE or less; a spell of hers whose die shows ICE_FROM to ICE_TO also Chills (ICE_FROM 0: none).
     */
    public int ICE_LOSE, ICE_FROM, ICE_TO;
    /**
     * The Berserker: two dice, the higher, on his attacks; under BERSERK_AT of his health his blows do BERSERK; whoever
     * strikes him rolls two dice too, BERSERK_BOTH 1 always, 0.5 only while he is under BERSERK_AT, 0 never.
     */
    public double BERSERK, BERSERK_AT, BERSERK_BOTH;
    /** The Crusader: once a fight a hit of his does SMITE more, as light; an ally in his rank has CRUSADE_COVER more Armour. */
    public double SMITE;
    public int CRUSADE_COVER;
    /** The Juggernaut: each blow that lands on him is JUG_ARMOUR more Armour for the rest of the fight, JUG_MAX blows at most. */
    public int JUG_ARMOUR, JUG_MAX;
    /**
     * Subclasses with a price (Angel, Dec 13, late; the model's TRADE): 1, a hero that starts a run in a style
     * ({@link Run#startIn}) gives up what classes.json's "trades" names for it, and whoever wears a style carries its
     * "worn" modifiers. 0: a style started is the style alone.
     */
    public int TRADES;

    /** Is a subclass's price paid? TRADES, or CARDS (a hero that starts in a subclass pays it): the model's trades(). */
    public boolean trades() {
        return TRADES != 0 || CARDS != 0;
    }
    /**
     * Cards that paint (the review of Dec 16; rpg/cards.json; docs/prompts.md "Growth as data"): 1, the pool is offered
     * at every even level, no style is taken mid-run and a hero that starts in a subclass pays its price. 0: nothing of
     * the cards draws a die or changes a choice. The offer's numbers: UP_OFFER cards, UP_LEAN the lean to a held card,
     * UP_TAG_W a held tag's weight, KNOT_START and KNOT_STEP a knot's chance, UP_NEW_MIN a new card in an offer of
     * rank-ups; the simulated player's pick, PICK_KNOT and PICK_HELD; EVOLVE and EVO_MAX the evolutions.
     */
    public int CARDS, UP_OFFER, UP_NEW_MIN, EVOLVE, EVO_MAX;
    public double UP_LEAN, UP_TAG_W, KNOT_START, KNOT_STEP, PICK_KNOT, PICK_HELD;
    /** The cards' switches, read through Param where their rules live (a card sets them on its holder). */
    public double PAYBACK_HEAVY, OVERHEAL_SHIELD, DAWN_MEND, GRIT_FREE;
    /**
     * C3's switches, each 0 in the rules and set by a card through Param: Onrush gives a sidestep back (ONRUSH_SIDE);
     * a holder's flip on another member's roll, uses a fight (ALLY_FLIPS), and a d4 with it (ALLY_FLIP_D4); a flip on an
     * enemy's hit, once a round (FOE_FLIP); a guard's weakest neighbour takes this share less (ANCHOR); a shield of this
     * share of the Tank's health on the ally his first Step In of a round covers (STEP_SHIELD).
     */
    public double ONRUSH_SIDE, ALLY_FLIPS, ALLY_FLIP_D4, FOE_FLIP, ANCHOR, STEP_SHIELD;
    /**
     * The Ranger (R2; the model's R1): 1, she may sit in a party; 0, she is not there at all. Kill Draw's share of a
     * killing shot's cost; Follow Shot's share of a foe's health; Quarry's faces off the party's crit.
     */
    public int RANGER;
    /**
     * (S2; the model's S1) The Skald: 1, she may sit in a party; 0, she is not there at all. Her Verses at a fight's
     * start and at most; the Verses War Chant adds; the dearest skill a Tempo frees.
     */
    public int SKALD;
    public double VERSE_START, VERSE_MAX, CHANT_VERSES, TEMPO_MAX;
    /**
     * (S3) The Skald's second rule. REFRAIN 2: a party roll that misses or grazes is rolled again, the better of the die
     * that stands and one more d20 standing; 1: S1's d4 on a roll 1 to 4 short. VERSE_ON_HIT: the Verses an attack of hers
     * that hits or crits adds. SKALD_SPELL 1: her Strike is always a spell.
     */
    public int REFRAIN, SKALD_SPELL;
    public double VERSE_ON_HIT;
    /**
     * (S4) REFRAIN_GRAZE: which failed rolls Refrain answers (REFRAIN 2). 1: a roll that misses any target, and a roll
     * that only grazes while her pool is full; 2: any miss or graze (S3); 0: a miss alone. JEER_FIRST 1: Jeer at level 1,
     * War Chant at 3 and let go at 9; 0: S1's kit (UnitDef.played).
     */
    public int REFRAIN_GRAZE, JEER_FIRST;
    public double KILL_DRAW, FOLLOW_AT, QUARRY_FACES;
    /** (C6, the model's C5) Chain of Kills: 1, while a Kill Draw's die waits, the shot that will spend it costs no mana. */
    public double KILL_FREE;
    /**
     * The elements (E2): weak and resist count, the Healer's Strike is light; a weakness's mana back and its share more
     * damage (WEAK_DMG, the second draft), a resist's share; RESIST_RIDER 1: a resisted element's rider never lands (the
     * first draft), 0: it is read as on any target.
     */
    public int ELEMENTS, RESIST_RIDER;
    public double WEAK_MANA, WEAK_DMG, RESIST_DMG;
    /** Reactions between seats (E3); a toppled big enemy's share of its next move; an ally answers a primer. */
    public int REACT, REACT_STRIKE, ALLY_ANSWER;
    public double TOPPLE_BOSS;
    /** Dazzle (E4, with ELEMENTS): its turns, and the faces lower a blow on a dazzled target crits from. */
    public int DAZZLE_TURNS, DAZZLE_FACE;
    /**
     * Parties, the acts and the chosen defence (the review of Dec 16), each neutral by default: enemies grow by the seats'
     * weights (SEATS, SEAT_W by class and "ally", SEAT_STEP); a party with no front puts its sturdiest there
     * (FRONT_STAND, FRONT_ARMOUR); the first act's boss's damage (BOSS1); a guard's free sidestep (GUARD_SIDE); a class's
     * Strike's Flow (STRIKE_FLOW_BY).
     */
    public int SEATS, FRONT_STAND, FRONT_ARMOUR, GUARD_SIDE;
    public double SEAT_STEP, BOSS1;
    /** With SEATS: enemies of a party that weighs under 1 lose health by this for each weight under 1 (COOP_HP's step: nothing new). */
    public double SEAT_HP_LOW;
    public Table SEAT_W, STRIKE_FLOW_BY, SEAT_LONE;

    /** A rule that is a table of numbers by name (the model's dict; "SEAT_W.Tank" sets one of them). */
    public static final class Table {
        private final Map<String, Double> by = new java.util.LinkedHashMap<>();

        public double get(String name, double otherwise) {
            return by.getOrDefault(name, otherwise);
        }

        public boolean isEmpty() {
            return by.isEmpty();
        }

        Table copy() {
            Table t = new Table();
            t.by.putAll(by);
            return t;
        }
    }
    /**
     * The Seer, as the reference model's player keeps her (the rules place her dice by these two): a kept die of
     * SEER_LOW or less goes on the enemy's shown attack that would hurt most, one of SEER_HIGH or more is her own roll.
     */
    public int SEER_LOW, SEER_HIGH;

    /**
     * Growth, the second version ({@link dev.fragment.rpg.rules.growth.Growth}; Claude's call of Dec 21): 2, forms, cards, knots
     * and trophies in place of CARDS' pool and evolutions; 0, nothing of it is called. GROW_FORMS, GROW_CARDS, GROW_PLAIN 0:
     * none is taken, for measuring. FORCE: the simulated player's forms and cards ("Fireball:Meteor,Twin Flame:3").
     */
    public int GROWTH, GROW_FORMS, GROW_CARDS, GROW_PLAIN;
    public String FORCE;

    /** Is growth's second version played? */
    public boolean grows() {
        return GROWTH != 0;
    }

    /**
     * Attribute points ({@link dev.fragment.rpg.rules.points.Points}; Claude's call of Dec 25, on Angel's "Like giving plus 1 strength to the
     * warrior"): 1, a hero places one point a level in one of six attributes, in place of the three hidden ones a level, and 3, 6 and 10 of one
     * teach it something; it needs GROWTH. 0: as before. PLACE: where the simulated player puts them ("plan", "first", "even", an attribute,
     * "might3,vitality3,luck"). PT: what one point is worth, and the hidden ones a level that are left (AUTO).
     */
    public int POINTS;
    public String PLACE;
    public Table PT;

    /** Are attribute points played? */
    public boolean points() {
        return POINTS != 0 && GROWTH != 0;
    }

    /**
     * The enemies of three lands ({@link dev.fragment.rpg.rules.foes.Tricks}; Claude's call of Dec 21): 2, each new creature with its
     * trick, in rooms chosen by hand; 0, nothing of it is called. Their own numbers are in {@link #foes()}.
     */
    public int FOES;
    private dev.fragment.rpg.rules.foes.Foes foes;

    /**
     * 1: no enemy goes at the same member twice running while another its move can reach stands (Dec 22, after Angel's play: an
     * archer had the Mage down in two shots). A Taunt, a goad and a trick's own aim still win. 0: as drawn.
     */
    public int AIM_SPREAD;

    /**
     * 1: what an enemy's told blow takes of a member's health is a deep wound, which nothing mends before the fight is over (Dec 22). A
     * share: 0.5 is half of it; 0: none.
     */
    public double WOUNDS;
    /** (FOES, Dec 23) The last of the band still standing does this many times the damage, and takes this many times as much. 1: nothing new. */
    public double LAST;

    /** (FOES) The lands' creatures as these rules play them: the jar's own, but for a number that was set ("FO.Goblin_Mace.hp"). */
    public dev.fragment.rpg.rules.foes.Foes foes() {
        return foes != null ? foes : dev.fragment.rpg.rules.foes.Foes.defaults();
    }

    /**
     * The journey (the lead's design of Dec 21; {@link Journey}): 2, a run is walked, land by land, and its nights are spent
     * hero by hero; 0, the 27 stages of {@link Run}. RD: every number of it, by the name the model gives it (road_d20.py says
     * what each does; the W_, C_, M_, R_, S_ and DAY ones are the simulated player's, no rule).
     */
    public int ROAD;
    public Table RD;

    // enemies
    public EnemyKind NORMAL, MINIBOSS, BOSS;
    /** ACT_STEP: more health each act after the first; ACT_HP on top of it; ACT_DMG: more damage each act. */
    public double ACT_STEP, ACT_HP, ACT_DMG;
    /** For each hero after the first. */
    public double COOP_HP, COOP_DMG;
    /** The difficulty tier: each adds TIER_STEP to every enemy's damage. 0 is the base game. */
    public int TIER;
    public double TIER_STEP;
    /** An enemy's healing move is on its list only while an ally is under this share of health. */
    public double HURT_BELOW;
    public int MAX_ROUNDS;
    // the five elite affixes: health, order roll, health back a turn, a dying blow, the health of each of the two it leaves
    public double ARMOURED, REGEN, VENGE, SPLIT;
    public int SWIFT;

    // the bar: a hero carries this many skills beside its Strike; a level that brings one more asks which to let go
    // (Run.learning). 0: every skill of its level
    public int CARRY;
    // the run's shape
    public int ACTS, ACT_STAGES, MINI_AT, BOSS_AT, ACT_LEVELS, LEVEL_EVERY, ESCORTS;
    /** Normal enemies in a normal fight, by act. */
    public int[] NORMAL_COUNT;
    /** Gear is worth (level - GEAR_LAG) attribute points until real items exist. */
    public int GEAR_LAG;
    // food, and what leaves it
    public int FOOD_START, FOOD_MAX, FOOD_BIG, FOOD_ELITE;
    public double FOOD_DROP;
    // rests: one breather between two camps; anyone down gets up at GETUP of its health
    public int BREATHER, BREATHER_RAISES;
    public double BREATHER_HEAL, GETUP;
    // the Dungeon's dice: what a camp gives it, and the chance that it spends one in a room that is not an act's boss
    public int DICE_PER_CAMP;
    public double DICE_SPEND;
    // doors: 0 for none; the weight of each kind in Run.Door's order; a trap's check and what it takes; a shrine's gift
    public int DOORS, TRAP_DC;
    public int[] DOOR_W;
    public double TRAP_HURT, SHRINE_HEAL;
    // potions
    public double POTION;
    public int POTIONS_START, POTIONS_MAX, POTION_BUY;
    // how long things take, for the simulator's minutes. They change no fight
    public double SEC_PARTY_ACTION, SEC_ENEMY_ACTION, SEC_REPEAT, MIN_CAMP, MIN_BREATHER, MIN_LEVELUP, MIN_DOOR;
    public int REPEAT;
    // the simulated player (a test helper): how often it slips, when it drinks, flips, uses a power, camps
    public double SLIP, QUICK_BELOW, DRINK_BELOW, FLIP_GAIN, GRIT_BELOW, DRAW_BELOW, P_CAMP, P_BIG, P_DIRE, P_BREATHE;
    /** ... what a blow on a witch who chants for the others is worth to it (AURA=1). */
    public double P_WITCH;
    public int DRINK_KEEP, P_KEEP;

    /** The odds of a roll, by what it needs: {@link Dice#chances} keeps them here, and any change of a number empties it. */
    final Map<Long, double[]> odds = new java.util.concurrent.ConcurrentHashMap<>();

    /** (GROWTH) ... and of a roll growth reads another way than its number, by what is odd about it. */
    private final Map<Object, double[]> odd = new java.util.concurrent.ConcurrentHashMap<>();

    public Map<Object, double[]> odd() {
        return odd;
    }

    private final Set<String> seen = new HashSet<>();

    private Rules() { }

    /** The numbers in this jar's rules.json. Fails if the file leaves one out. */
    /** The set the game plays (rpg/play.json, the model's SETS[PLAY], written by export_d20.py). */
    public static final String PLAY_FILE = "rpg/play.json";

    /**
     * The rules the installed game plays (Dec 16, since 0.2.0): the defaults with the model's set "play" laid over them,
     * key by key as the model's setting() takes them ("CARDS", or "BOSS.dmg" for an enemy kind's number), and what this
     * server lays over that ({@link #over}). Every test and fixture of a part of the rules still plays {@link #defaults()}.
     */
    public static Rules play() {
        Rules k = defaults();
        numbers("keys").forEach(k::set);
        over.forEach(k::set);
        return k;
    }

    /** What 0.5.0 to 0.7.0 played, before growth (the model's set "play070"): the older fixtures are made on it. */
    public static Rules before() {
        Rules k = defaults();
        numbers("before").forEach(k::set);
        return k;
    }

    /**
     * What a part of the game that goes by a word lays over the set it plays, all of its numbers at once, when it is turned on; or the same
     * keys as that set has them. "foes": the new enemies of the three lands (the model's set of that name).
     */
    public static Map<String, Double> switched(String word, boolean on) {
        Map<String, Double> keys = numbers("switches", word, on ? "on" : "off");
        if (keys.isEmpty()) throw new IllegalArgumentException(PLAY_FILE + " has no switch named " + word);
        return keys;
    }

    /** Lays a part of the game over these rules (the model's SET=foes over SET=play). */
    public void lay(String word) {
        switched(word, true).forEach(this::set);
    }

    /** One of the played file's lists of numbers, in the model's order. */
    private static Map<String, Double> numbers(String... path) {
        try (InputStream in = Rules.class.getClassLoader().getResourceAsStream(PLAY_FILE)) {
            if (in == null) throw new IllegalStateException(PLAY_FILE + " is not in the jar");
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (String at : path) o = o != null && o.has(at) ? o.getAsJsonObject(at) : null;
            Map<String, Double> out = new java.util.LinkedHashMap<>();
            if (o != null) for (Map.Entry<String, JsonElement> e : o.entrySet()) out.put(e.getKey(), e.getValue().getAsDouble());
            return out;
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + PLAY_FILE, e);
        }
    }

    /** What this server lays over that set, by its own file: key to value. Nothing of it is laid but by {@link #over}. */
    private static volatile Map<String, Double> over = Map.of();

    /** Lays these keys over the set the game plays, from the next {@link #play()} on, in the place of what was laid before. */
    public static void over(Map<String, Double> keys) {
        Rules k = defaults();
        keys.forEach(k::set);           // refuses a name that is no rule
        over = Map.copyOf(keys);
    }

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

    /**
     * Changes one number by name, as the model's command line does: "SLIP", "BOSS.dmg" for an enemy kind's field, or
     * "FO.Goblin_Mace.hp" and "FM.Great_Mace.mult" for a number of the lands' creatures and their moves (FOES).
     */
    public void set(String name, double value) {
        if (name.startsWith("FO.") || name.startsWith("FM.")) {
            foes = foes().with(name, value);
            return;
        }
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

    /** ... and a rule that is a word (FORCE). */
    public void set(String name, String word) {
        if (!put(name, new com.google.gson.JsonPrimitive(word))) throw new IllegalArgumentException("no rule is named " + name);
    }

    public Rules copy() {
        Rules c = new Rules();
        try {
            for (Field f : fields()) {
                Object v = f.get(this);
                if (v instanceof EnemyKind kind) v = kind.copy();
                else if (v instanceof Table tb) v = tb.copy();
                else if (v instanceof int[] a) v = a.clone();
                f.set(c, v);
            }
        } catch (IllegalAccessException e) {
            throw new IllegalStateException(e);
        }
        c.seen.addAll(seen);
        c.foes = foes;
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
            else if (t == String.class) f.set(this, v.getAsString());
            else if (t == EnemyKind.class) {
                if (!v.isJsonObject()) throw new IllegalArgumentException(name + " must be an object with hp, dmg, enrage");
                EnemyKind kind = f.get(this) == null ? new EnemyKind() : (EnemyKind) f.get(this);
                for (Map.Entry<String, JsonElement> e : v.getAsJsonObject().entrySet()) {
                    String what = name + "." + e.getKey();
                    switch (e.getKey()) {
                        case "hp" -> kind.hp = e.getValue().getAsDouble();
                        case "dmg" -> kind.dmg = e.getValue().getAsDouble();
                        case "enrage" -> kind.enrage = e.getValue().getAsDouble();
                        default -> throw new IllegalArgumentException("no rule is named " + what);
                    }
                }
                f.set(this, kind);
            } else if (t == Table.class) {
                if (!v.isJsonObject()) throw new IllegalArgumentException(name + " must be an object of name: number");
                Table tb = f.get(this) == null ? new Table() : (Table) f.get(this);
                for (Map.Entry<String, JsonElement> e : v.getAsJsonObject().entrySet()) tb.by.put(e.getKey(), e.getValue().getAsDouble());
                f.set(this, tb);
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
        odds.clear();
        odd.clear();
        return true;
    }

    private static List<Field> fields() {
        List<Field> out = new ArrayList<>();
        for (Field f : Rules.class.getFields()) if (!Modifier.isStatic(f.getModifiers())) out.add(f);       // odds is not public: not a rule
        return out;
    }
}
