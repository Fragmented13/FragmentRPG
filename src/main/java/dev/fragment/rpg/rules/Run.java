package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.growth.Hoard;
import dev.fragment.rpg.rules.growth.Picks;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;

/**
 * One run: the stages in their acts, the party growing a level at a time, a door before each normal stage, a rest with
 * a price after each win, the Dungeon's dice, a checkpoint after each mini-boss and boss, and the end at the last boss
 * or the last allowed loss.
 *
 * <p>Use, stage by stage: {@link #doors()} (two doors, or null where the stage has none), {@link #enter} with the door
 * taken, which gives the stage's fight; play it; hand it back to {@link #done}. After a win that does not end the run,
 * {@link #resting()} is true: {@link #rest}, any {@link #drink}, then {@link #walk()}. A level-up (as the doors are
 * drawn, or at a camp) may bring a hero a skill past the bar's Rules.CARRY: while {@link #learning()} names one, the
 * party neither goes in nor walks on until {@link #leave} has the skill it lets go. {@link #play} does all of it with a
 * player who answers at once.
 *
 * <p>After a stage the party goes on (nothing mends and the fallen stay down), takes a breather (once between two
 * camps: part of its health back, the fallen up) or camps (one food: the fallen up, health, flips, class powers and
 * sidesteps back, the trader, and the Dungeon gains a die). An act's boss leaves a feast: a camp that costs no food.
 */
public final class Run {
    /** What stands behind a door. Its tell shows before the party picks. */
    public enum Door {
        PLAIN, ELITE, TREASURE, TRAP, SHRINE;

        public final String word = name().toLowerCase(java.util.Locale.ROOT);
    }

    public enum Rest { CAMP, BREATHER, ON }

    /**
     * A hero has learned a skill past the bar's Rules.CARRY: one of {@link #options()} is let go (Angel, Dec 12: "if
     * learning new spell you can get rid of one for that one").
     */
    /**
     * The event that asks: a hero with no style yet whose class's style had its deed done, and the styles it may change
     * into now (its class's whose deed was done, in the class's order). {@link #become} answers it.
     */
    public record Offer(Unit member, List<UnitDef.Style> styles) { }

    public record Learn(Unit member, Skill learned) {
        /** What it may let go: what it carries beside its Strike, in the bar's order, then the skill just learned. */
        public List<Skill> options() {
            List<Skill> out = new ArrayList<>();
            for (Skill s : member.kit) if (!s.strike) out.add(s);
            out.add(learned);
            return out;
        }
    }

    /** What a run adds up, for the simulator's tables. */
    public static final class Tally {
        public int camps, breathers, wentOn, food, diceGained, diceSpent, ambushes, affixes;
        /** Doors taken, in Door's order (a mini-boss and a boss count as plain). */
        public final int[] doors = new int[Door.values().length];
        /** Class powers used, in UnitDef.Power's order. */
        public final int[] powers = new int[UnitDef.Power.values().length];
        /** Styles taken, in UnitDef.Style's order. */
        public final int[] styles = new int[UnitDef.Style.values().length];
        /**
         * (B1) Omens shown, broken by pips, broken by a Stagger, landed; their blows on a guarding member and on one that was
         * not; Bloat's Bursts; Chants that held and that were cancelled; and the party's actions and Guards.
         */
        public int omens, omenPips, omenStaggers, omenLanded, omenGuarded, omenEaten, bloats, chants, chantsCut, partyActions, guards;
        /**
         * (S3) The Skald's, summed over the run's fights (Fight.Result's): Verses spent, those that made a hit, those her hits
         * added; what each turned [before][after]; War Chants, Tempos, Anthems, Encores.
         */
        public int verses, verseHits, versesFed, warChants, tempos, anthems, encores;
        public final int[][] verseTurned = new int[4][4];
    }

    public final Rules k;
    public final RulesData data;
    public final Rng rng;
    public final List<UnitDef> heroes, allies;
    public final List<Stage> stages;
    /** The loss with this number ends the run. */
    public final int failsAllowed;
    public final Supplies supplies;
    public final Tally tally = new Tally();
    /** Heroes first, then allies. A level-up replaces the list. */
    public List<Unit> party;

    /** The Dungeon's dice, and whether the party has had its breather since the last camp. */
    private int dice;
    private boolean breathed;
    private int level = 1;
    private int index, fails;
    private double minutes;
    private final List<Integer> lostAt = new ArrayList<>();
    private boolean over;
    // the stage in hand
    private boolean begun, resting;
    private Door[] offered;
    private Door door = Door.PLAIN;
    private int spent;
    private Fight fight;
    /** Skills learned past the bar, waiting for what each lets go, in the party's order. */
    private final ArrayDeque<Learn> asks = new ArrayDeque<>();
    private final ArrayDeque<Offer> offers = new ArrayDeque<>();
    /** Camps made from Rules.STYLE_FROM on: the third is the Seer's deed. */
    private int camps;
    /** From a camp until the party walks on: a Healer who becomes a Seer now rolls her two dice at once. */
    private boolean camped;
    /** (FOES) The rooms met, by id, for the whole run, and a journey's: a loss does not give one back. */
    final List<String> rooms = new ArrayList<>();
    // the checkpoint: the next stage, the level, each member's share of health and what it carries, the supplies
    private int savedIndex, savedLevel = 1;
    private double[] savedHealth;
    private int[][] savedCarry;
    private List<List<Skill>> savedKits;
    private int savedPotions, savedFood, savedDice;
    /** (THINGS) */
    private List<String> savedBelt = List.of(), savedRelics = List.of();
    private boolean savedBreathed;
    private UnitDef.Style[] savedStyles;
    private int savedCamps;
    private java.util.Map<Integer, List<Integer>> savedKept;

    public Run(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed) {
        this.k = k;
        this.data = data;
        this.heroes = List.copyOf(heroes);
        this.allies = List.copyOf(allies);
        this.rng = rng;
        this.failsAllowed = failsAllowed;
        stages = plan(k);
        started = new UnitDef.Style[this.heroes.size()];
        growth = k.grows() ? new Picks(k, data.growth(), rng, () -> party) : null;
        party = build(1);
        supplies = new Supplies(k.POTIONS_START);
        supplies.food = k.FOOD_START;
        save();
    }

    /** The stages of a run: acts of ACT_STAGES, a mini-boss at MINI_AT and a boss at BOSS_AT of each. */
    public static List<Stage> plan(Rules k) {
        List<Stage> out = new ArrayList<>();
        for (int s = 1; s <= k.ACTS * k.ACT_STAGES; s++) {
            int pos = (s - 1) % k.ACT_STAGES + 1;
            int act = (s - 1) / k.ACT_STAGES + 1;
            int level = k.ACT_LEVELS * (act - 1) + 1 + (pos - 1) / k.LEVEL_EVERY;
            Stage.Kind kind = pos == k.BOSS_AT ? Stage.Kind.BOSS : pos == k.MINI_AT ? Stage.Kind.MINI : Stage.Kind.NORMAL;
            out.add(new Stage(s, act, pos, kind, level));
        }
        return out;
    }

    /** A fresh party at a level: full health, no Signature charge, every flip, power use and sidestep. */
    public static List<Unit> party(Rules k, List<UnitDef> heroes, List<UnitDef> allies, int level) {
        List<Unit> out = new ArrayList<>();
        for (UnitDef d : heroes) out.add(Unit.hero(k, d, level));
        for (UnitDef d : allies) out.add(Unit.ally(k, d, level));
        return out;
    }

    /**
     * What the enemies grow by (the model's party_scale): the heroes, or with Rules.SEATS the sum of the seats' weights
     * (SEAT_W by class; an ally of a kind the table names weighs that, any other "ally").
     */
    public static double scale(Rules k, List<UnitDef> heroes, List<UnitDef> allies) {
        if (k.SEATS == 0) return heroes.size();
        if (heroes.size() == 1) {           // a hero alone: the table's own number for this company, if it has one
            List<String> names = new ArrayList<>();
            for (UnitDef d : allies) names.add(d.name);
            java.util.Collections.sort(names);
            double lone = k.SEAT_LONE.get(heroes.get(0).name + "/" + String.join("+", names), Double.NaN);
            if (!Double.isNaN(lone)) return lone;
            if (!k.SEAT_LONE.isEmpty()) return 1.0;     // the table is in use and does not name this company: a plain 1
        }
        double any = k.SEAT_W.get("ally", 0.5);         // added up as the model adds them (Stats.sum), to the last digit
        double[] w = heroes.stream().mapToDouble(d -> k.SEAT_W.get(d.name, 1.0)).toArray(), a = allies.stream().mapToDouble(d -> k.SEAT_W.get(d.name, any)).toArray();
        return Stats.sum(w, w.length) + Stats.sum(a, a.length);
    }

    /**
     * A party with no front-rank member puts its sturdiest in front, with FRONT_ARMOUR more Armour (Rules.FRONT_STAND;
     * the model's make_party). The most health, the earlier seat on a tie.
     */
    public static void stand(Rules k, List<Unit> party) {
        if (k.FRONT_STAND == 0) return;
        for (Unit p : party) if (p.rank == UnitDef.Rank.FRONT) return;
        Unit s = party.get(0);
        for (Unit p : party) if (p.maxHp > s.maxHp) s = p;
        s.rank = UnitDef.Rank.FRONT;
        s.stood = k.FRONT_ARMOUR;
        s.armour += k.FRONT_ARMOUR;
    }

    /**
     * The enemies of a stage for a party with this many heroes. A normal fight draws its enemies from the pool, one draw
     * each; a mini-boss or a boss comes first with drawn enemies beside it.
     */
    public static List<Unit> encounter(Rules k, RulesData data, Stage st, Rng rng, double heroes) {
        return encounter(k, data, st, rng, heroes, null);
    }

    /** ... met: (FOES) the rooms this run has met, by id; the one drawn is added (null: nobody keeps count of them). */
    public static List<Unit> encounter(Rules k, RulesData data, Stage st, Rng rng, double heroes, List<String> met) {
        if (k.FOES != 0) return k.foes().encounter(k, data, st, rng, heroes, met);
        List<UnitDef> pool = data.pool(st.stage);
        List<Unit> foes = new ArrayList<>();
        int n;
        if (st.kind == Stage.Kind.NORMAL) {
            n = k.NORMAL_COUNT[Math.min(st.act, k.NORMAL_COUNT.length) - 1];
        } else {
            boolean boss = st.kind == Stage.Kind.BOSS;
            foes.add(Unit.enemy(k, data.lead(boss ? UnitDef.Role.BOSS : UnitDef.Role.MINI), st, boss ? k.BOSS : k.MINIBOSS, true, heroes));
            n = k.ESCORTS;
        }
        for (int i = 0; i < n; i++) foes.add(Unit.enemy(k, pool.get(rng.pick(pool.size())), st, k.NORMAL, false, heroes));
        return foes;
    }

    /**
     * One elite affix on an enemy of the room that has none: a normal enemy first, then the big one, which never splits.
     * Draws the affix (unless a die's face gives it), then the enemy. Null if every enemy has one already.
     */
    public static Unit.Affix affix(Rules k, List<Unit> foes, Rng rng, int face) {
        Unit.Affix a = Unit.Affix.values()[(face > 0 ? face : rng.die(5)) - 1];
        List<Unit> free = new ArrayList<>();
        for (Unit f : foes) if (f.affix == null && !f.big) free.add(f);
        if (free.isEmpty()) for (Unit f : foes) if (f.affix == null) free.add(f);
        if (free.isEmpty()) return null;
        Unit f = free.get(rng.pick(free.size()));
        if (f.big && a == Unit.Affix.SPLITTING) a = Unit.Affix.ARMOURED;
        f.affix = a;
        if (a == Unit.Affix.ARMOURED) f.maxHp = f.hp = Stats.round(f.maxHp * k.ARMOURED);
        return a;
    }

    /** The party's health as one share: all health left over all health. */
    public static double share(List<Unit> party) {
        int hp = 0, max = 0;
        for (Unit p : party) {
            hp += p.hp;
            max += p.maxHp;
        }
        return hp / (double) max;
    }

    public boolean over() {
        return over;
    }

    /** The stage about to be fought; null once the run is over. */
    public Stage stage() {
        return over ? null : stages.get(index);
    }

    /** The stage after a win, while the party rests; null otherwise. */
    public Stage ahead() {
        return resting ? stages.get(index) : null;
    }

    /** Stages cleared, counted from the last checkpoint after a loss. */
    public int cleared() {
        return index;
    }

    public boolean won() {
        return index >= stages.size();
    }

    public int fails() {
        return fails;
    }

    /** The stage of each loss, in order. */
    public List<Integer> lostAt() {
        return List.copyOf(lostAt);
    }

    /** The model's estimate of the time played so far: fights, doors, rests and level-ups. */
    public double minutes() {
        return minutes;
    }

    public int level() {
        return level;
    }

    /** The dice the Dungeon holds. */
    public int dice() {
        return dice;
    }

    public boolean breathed() {
        return breathed;
    }

    /** The door taken into the stage in hand, and the dice the Dungeon spent there. */
    public Door door() {
        return door;
    }

    public int spent() {
        return spent;
    }

    /** A stage starts: a party a level short of it levels up first, keeping its shares of health and what it carries. */
    private void begin() {
        if (begun) return;
        begun = true;
        Stage st = stages.get(index);
        if (level != st.level) grow(st.level);
        offered = null;
        door = Door.PLAIN;
        spent = 0;
    }

    /** ... said by itself, for a loop that answers what a level asks before it looks at the doors ({@link #settle}). */
    public void arrive() {
        if (!over && !resting && fight == null) begin();
    }

    /**
     * The party a level up: each member as it was (its share of health and what it carries) and each hero with the
     * skills it carried, less any an upgrade replaced, and what it learns: onto the bar while there is room, else asked.
     */
    private void grow(int to) {
        if (growth != null) {           // (GROWTH) its cards first; the party is a level up once the last of them is taken
            growth.levels(level, to);
            if (growth.cardsWait()) rising = to;
            else rise(to);
            return;
        }
        if (k.CARDS != 0) offerCards(level, to);     // before the party grows, as the model's pick_ups
        rise(to);
    }

    private void rise(int to) {
        int from = level;
        level = to;
        List<Unit> grown = build(level);
        for (int i = 0; i < grown.size(); i++) {
            Unit u = grown.get(i), old = party.get(i);
            u.carry(old);
            if (flipsStay) u.flips = old.flips;
            if (!u.hero) continue;
            if (growth != null) {
                for (Skill s : growth.learns(u, i, from)) asks.add(new Learn(u, s));
                continue;
            }
            List<Skill> now = u.def.kitAt(to), bar = new ArrayList<>();
            for (Skill s : old.kit) if (now.contains(s.plain())) bar.add(s.plain());
            for (Skill s : u.def.learned(from, to)) {
                int beside = 0;
                for (Skill b : bar) if (!b.strike) beside++;
                if (k.CARRY <= 0 || beside < k.CARRY) bar.add(s);
                else asks.add(new Learn(u, s));
            }
            u.kit = List.copyOf(bar);
            if (k.CARDS != 0) evolveKit(u);
        }
        party = grown;
        minutes += k.MIN_LEVELUP;
        if (campWaits) camp();
    }

    /** A hero that has learned a skill past the bar and must let one go before the party goes on; null for none. */
    public Learn learning() {
        return asks.peek();
    }

    /** What the hero of {@link #learning()} lets go: one of its options; the skill learned takes its place on the bar. */
    public void leave(Skill gone) {
        Learn l = asks.peek();
        if (l == null) throw new IllegalStateException("no hero has a skill to let go");
        if (!l.options().contains(gone)) throw new IllegalArgumentException(l.member().name + " cannot let " + (gone == null ? "nothing" : gone.name) + " go");
        asks.poll();
        if (growth != null) {
            growth.letsGo(l.member(), party.indexOf(l.member()), l.learned().name, gone.name);
            return;
        }
        List<Skill> bar = new ArrayList<>(l.member().kit);
        UnitDef.carry(bar, l.learned(), gone, k.CARRY);
        l.member().kit = List.copyOf(bar);
    }

    /** The two doors before a normal stage, drawn once (two draws); null where the stage has none. */
    public Door[] doors() {
        if (over) throw new IllegalStateException("the run is over");
        if (resting || fight != null) throw new IllegalStateException("the last stage is not finished");
        begin();
        if (rising != 0) return null;       // (GROWTH) not drawn before the level's cards are taken
        if (k.DOORS == 0 || stages.get(index).kind != Stage.Kind.NORMAL) return null;
        if (offered == null) {
            double[] w = new double[k.DOOR_W.length];
            for (int i = 0; i < w.length; i++) w[i] = k.DOOR_W[i];
            Door a = Door.values()[rng.pick(w, w.length)];
            offered = new Door[]{a, Door.values()[rng.pick(w, w.length)]};
        }
        return offered.clone();
    }

    /**
     * Through a door into the stage: the enemies are drawn, the door does what it does (an elite's affix, a trap's
     * check, a shrine's gift), the Dungeon spends its dice, and the fight is made. Where the stage has doors the door
     * must be one of the two offered; elsewhere it is PLAIN.
     */
    public Fight enter(Door taken, FightLog log) {
        Door[] two = doors();
        answered();
        if (!asks.isEmpty()) throw new IllegalStateException(asks.peek().member().name + " has a skill to let go first");
        if (!offers.isEmpty()) throw new IllegalStateException(offers.peek().member().name + " has a style to take or leave first");
        if (!cardOffers.isEmpty()) throw new IllegalStateException("a card offer waits for its answer first");
        if (!evolved.isEmpty()) throw new IllegalStateException("an evolution waits for its answer first");
        if (two == null ? taken != Door.PLAIN : taken != two[0] && taken != two[1]) throw new IllegalArgumentException("that door is not here");
        Stage st = stages.get(index);
        if (two != null) minutes += k.MIN_DOOR;
        door = taken;
        tally.doors[door.ordinal()]++;
        List<Unit> foes = encounter(k, data, st, rng, scale(k, heroes, allies), rooms);
        if (door == Door.ELITE) {
            affix(k, foes, rng, 0);
            tally.affixes++;
        } else if (door == Door.TRAP) {         // a check on a d20: the trap catches one side or the other
            List<Unit> caught = rng.d20() + k.BONUS < k.TRAP_DC ? party : foes;
            for (Unit u : caught) if (u.hp > 0) u.hp = Math.max(1, u.hp - Stats.round(k.TRAP_HURT * u.maxHp));
        } else if (door == Door.SHRINE) {
            for (Unit p : party) if (p.hp > 0) p.hp = Math.min(p.maxHp, p.hp + Stats.round(k.SHRINE_HEAL * p.maxHp));
        }
        boolean ambush = dungeon(st, foes);
        fight = new Fight(k, data, party, foes, rng, supplies, log, ambush);
        return fight;
    }

    /**
     * The Dungeon spends its dice: one in a room now and then, all it has left at an act's boss. A die is a d6: five
     * faces are the elite affixes, the sixth an ambush. True for an ambush.
     */
    boolean dungeon(Stage st, List<Unit> foes) {
        int n;
        if (st.kind == Stage.Kind.BOSS) n = dice;
        else n = dice > 0 && rng.unit() < k.DICE_SPEND ? 1 : 0;
        dice -= n;
        boolean ambush = false;
        for (int i = 0; i < n; i++) {
            int face = rng.die(6);
            if (face == 6) ambush = true;
            else if (affix(k, foes, rng, face) != null) tally.affixes++;
        }
        spent = n;
        tally.diceSpent += n;
        if (ambush) tally.ambushes++;
        return ambush;
    }

    /**
     * Takes back a finished fight. A loss: back to the checkpoint, or the end of the run. A win: what the room leaves
     * (food, a treasure's potion); then the run is over, or the party rests ({@link #resting()}).
     */
    public void done(Fight f) {
        if (f != fight || !f.over()) throw new IllegalStateException("not this run's fight, or the fight is not over");
        fight = null;
        begun = false;
        Stage st = stages.get(index);
        minutes += f.result.minutes(k);
        for (int i = 0; i < tally.powers.length; i++) tally.powers[i] += f.result.powers[i];
        Fight.Result r = f.result;
        tally.omens += r.omens;
        tally.omenPips += r.omenPips;
        tally.omenStaggers += r.omenStaggers;
        tally.omenLanded += r.omenLanded;
        tally.omenGuarded += r.omenGuarded;
        tally.omenEaten += r.omenEaten;
        tally.bloats += r.bloats;
        tally.chants += r.chants;
        tally.chantsCut += r.chantsCut;
        tally.partyActions += r.partyActions;
        tally.guards += r.guards;
        tally.verses += r.verses;
        tally.verseHits += r.verseHits;
        tally.versesFed += r.versesFed;
        tally.warChants += r.warChants;
        tally.tempos += r.tempos;
        tally.anthems += r.anthems;
        tally.encores += r.encores;
        for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) tally.verseTurned[a][b] += r.verseTurned[a][b];
        if (!f.result.win) {
            fails++;
            lostAt.add(st.stage);
            if (fails >= failsAllowed) {
                over = true;
                return;
            }
            restore();
            return;
        }
        teach(f, st.kind != Stage.Kind.NORMAL);
        if (st.stage >= k.STYLE_FROM) offer(f.result.deeds);
        int found = st.kind != Stage.Kind.NORMAL ? k.FOOD_BIG : rng.unit() < k.FOOD_DROP ? 1 : 0;
        if (door == Door.ELITE) found += k.FOOD_ELITE;
        int got = Math.min(k.FOOD_MAX, supplies.food + found) - supplies.food;
        supplies.food += got;
        tally.food += got;
        if (door == Door.TREASURE) supplies.potions = Math.min(k.POTIONS_MAX, supplies.potions + 1);
        index++;
        if (index >= stages.size()) {
            over = true;
            return;
        }
        resting = true;
    }

    /** After a win, until the party walks on. */
    public boolean resting() {
        return resting;
    }

    /** The stage just won was an act's boss: it leaves a feast, a camp that costs no food, and the rest is that camp. */
    public boolean feast() {
        return resting && stages.get(index - 1).kind == Stage.Kind.BOSS;
    }

    /** May the party rest this way now? A camp costs a food (a feast none); a breather comes once between two camps. */
    public boolean may(Rest rest) {
        if (!resting) return false;
        if (feast()) return rest == Rest.CAMP;
        return switch (rest) {
            case CAMP -> supplies.food > 0;
            case BREATHER -> k.BREATHER != 0 && !breathed;
            case ON -> true;
        };
    }

    /** The party's rest after a win. A camp is also where a level-up for the next stage comes. */
    public void rest(Rest rest) {
        answered();
        if (!evolved.isEmpty()) throw new IllegalStateException("an evolution waits for its answer first");
        if (!offers.isEmpty()) throw new IllegalStateException(offers.peek().member().name + " has a style to take or leave first");
        if (!may(rest)) throw new IllegalArgumentException("the party cannot " + rest.name().toLowerCase(java.util.Locale.ROOT) + " here");
        Stage nxt = stages.get(index);
        switch (rest) {
            case CAMP -> {
                if (feast()) {
                    dice = 0;
                } else {
                    supplies.food--;
                    dice += k.DICE_PER_CAMP;
                    tally.diceGained += k.DICE_PER_CAMP;
                }
                tally.camps++;
                breathed = false;
                if (growth != null && feast()) growth.land();       // the next act's look again
                if (level != nxt.level) grow(nxt.level);
                if (rising != 0) campWaits = true;      // (GROWTH) the camp goes on once the level's cards are taken
                else camp();
            }
            case BREATHER -> {
                tally.breathers++;
                breathed = true;
                for (Unit p : party) {
                    if (p.hp <= 0 && k.BREATHER_RAISES != 0) p.hp = Stats.round(k.GETUP * p.maxHp);
                    if (p.hp > 0) p.hp = Math.min(p.maxHp, p.hp + Stats.round(k.BREATHER_HEAL * p.maxHp));
                }
                minutes += k.MIN_BREATHER;
            }
            case ON -> tally.wentOn++;
        }
        rested = true;
    }

    /** What a camp gives, after its level. */
    private void camp() {
        campWaits = false;
        camped = true;
        if (stages.get(index - 1).stage >= k.STYLE_FROM && ++camps >= 3) offer(java.util.EnumSet.of(UnitDef.Style.SEER));      // the Seer's deed
        for (int seat = 0; seat < party.size(); seat++) {         // each Seer's two kept dice, in seat order
            if (party.get(seat).style == UnitDef.Style.SEER) rollKept(seat);
        }
        for (Unit p : party) p.rest();
        int now = Math.min(k.POTIONS_MAX, supplies.potions + k.POTION_BUY);
        supplies.bought += now - supplies.potions;
        supplies.potions = now;
        minutes += k.MIN_CAMP;
    }

    private boolean rested;

    /** One potion between fights, for a member who stands: POTION of its health back. False if there is none. */
    public boolean drink(Unit member) {
        if (supplies.potions <= 0 || member.hp <= 0) return false;
        supplies.potions--;
        member.hp = Math.min(member.maxHp, member.hp + Stats.round(k.POTION * member.maxHp));
        return true;
    }

    /** The rest is over: the party walks on. After a mini-boss or a boss this is the checkpoint. */
    public void walk() {
        if (!resting || !rested) throw new IllegalStateException("the party has not rested");
        answered();
        if (!asks.isEmpty()) throw new IllegalStateException(asks.peek().member().name + " has a skill to let go first");
        if (!offers.isEmpty()) throw new IllegalStateException(offers.peek().member().name + " has a style to take or leave first");
        if (!cardOffers.isEmpty()) throw new IllegalStateException("a card offer waits for its answer first");
        if (!evolved.isEmpty()) throw new IllegalStateException("an evolution waits for its answer first");
        resting = false;
        rested = false;
        camped = false;
        if (stages.get(index - 1).kind != Stage.Kind.NORMAL) save();
    }

    /** Plays the run to its end with a player who answers at once. */
    public void play(Player player) {
        while (!over) {
            arrive();
            settle(player);
            Door[] two = doors();
            Fight f = enter(two == null ? Door.PLAIN : player.door(this, two[0], two[1]), null);
            f.play(player);
            done(f);
            settle(player);
            if (resting) {
                rest(feast() ? Rest.CAMP : player.rest(this));
                settle(player);
                player.drinks(this);
                walk();
            }
        }
    }

    /**
     * Every skill learned past the bar, let go of by the player's pick ({@link Player#leave}): what a loop of its own
     * over a run's steps calls after {@link #doors()} and after {@link #rest}, as {@link #play} does.
     */
    public void settle(Player player) {
        if (growth != null) {
            while (evolving() != null) {
                Player.Form f = player.form(this, evolving());
                takeForm(f.spell(), f.form());
            }
            while (growthOffer() != null) {
                int slot = player.card(this, growthOffer());
                if (slot < 0) lookAgain();
                else takeCard(slot);
            }
        }
        for (Learn l = learning(); l != null; l = learning()) leave(player.leave(this, l));
        for (Offer o = offer(); o != null; o = offer()) become(player.style(this, o));
        for (CardRun.Offer o = cardOffer(); o != null; o = cardOffer()) pickCard(player.card(this, o));
        for (CardRun.Evolved e = evolution(); e != null; e = evolution()) evolve(player.evolve(this, e));
    }

    /**
     * After a won fight from Rules.STYLE_FROM, or a camp that is the Seer's deed: each hero with no style yet whose
     * class has a style among these deeds is offered it ({@link #offer()}), once a run.
     */
    private void offer(java.util.Set<UnitDef.Style> deeds) {
        for (UnitDef.Style st : UnitDef.Style.values()) if (deeds.contains(st)) deedsDone.add(st);
        if (k.STYLES == 0 || k.CARDS != 0 || deeds.isEmpty()) return;     // CARDS: no style mid-run (the deeds still count)
        for (Unit p : party) {
            if (!p.hero || p.style != null || p.def.styles.isEmpty()) continue;
            List<UnitDef.Style> may = new ArrayList<>(2);
            for (UnitDef.Style st : p.def.styles) if (deeds.contains(st)) may.add(st);
            if (may.isEmpty()) continue;
            offers.removeIf(o -> o.member() == p);
            offers.add(new Offer(p, List.copyOf(may)));
        }
    }

    /** Deeds done since the last {@link #takeDeeds()}, in order; not saved with the run (a profile records them). */
    private final List<UnitDef.Style> deedsDone = new ArrayList<>();

    /**
     * The style deeds done since the last call (after a won fight from Rules.STYLE_FROM, and the Seer's camp), each
     * once a time it was done, and forgets them: what the world writes to the player's profile at once (unlocks last
     * between runs: Angel, Dec 10 and Dec 13). Plays no part in the rules.
     */
    public List<UnitDef.Style> takeDeeds() {
        List<UnitDef.Style> out = List.copyOf(deedsDone);
        deedsDone.clear();
        return out;
    }

    /** A hero whose style's deed was done and who has no style yet: the event that asks. Null for none. */
    public Offer offer() {
        return offers.peek();
    }

    /**
     * The answer to {@link #offer()}: one of its styles, which the hero keeps for the rest of the run, or null for "Not
     * now", which waits for the next deed of either of its class's styles (Angel, Dec 13).
     */
    public void become(UnitDef.Style style) {
        Offer o = offers.peek();
        if (o == null) throw new IllegalStateException("no hero is offered a style");
        if (style != null && !o.styles().contains(style)) throw new IllegalArgumentException(o.member().name + " is not offered the " + style.label);
        offers.poll();
        if (style == null) return;
        o.member().style = style;
        tally.styles[style.ordinal()]++;
        if (style == UnitDef.Style.SEER && camped) rollKept(party.indexOf(o.member()));     // a Seer made at a camp rolls hers at once
    }

    /**
     * Before the run's first stage: a hero starts it in a style its player has unlocked (Angel, Dec 10: "once you
     * unlock it you can start with it forever"). It is not offered another.
     */
    public void startIn(Unit member, UnitDef.Style style) {
        if (begun || index > 0 || fails > 0) throw new IllegalStateException("a hero starts in a style before the first stage only");
        int seat = party.indexOf(member);
        if (seat < 0 || seat >= started.length || !member.mayBe(style)) throw new IllegalArgumentException(member.name + " has no style " + style);
        started[seat] = style;
        member.style = style;
        if (k.trades()) party.set(seat, build(level).get(seat));     // the subclass with its price, from the start
        save();
    }

    /** The style each hero seat started the run in (null for none), as {@link #startIn} set it. */
    public UnitDef.Style started(int seat) {
        return seat < started.length ? started[seat] : null;
    }

    /**
     * The party at a level, fresh ({@link #party}), each hero that started the run in a style wearing it: under
     * Rules.TRADES as its subclass with the price (the model's hero() with START: the kit given up and learned early,
     * no reaction or power where it is taken, its own modifiers, then its stats again and its flips and sidesteps full).
     */
    private List<Unit> build(int level) {
        List<Unit> out = party(k, heroes, allies, level);
        for (int i = 0; i < started.length; i++) {
            UnitDef.Style st = started[i];
            if (st == null) continue;
            if (k.trades()) {
                Unit u = Unit.hero(k, heroes.get(i).priced(st), level);
                u.style = st;
                u.mods.addAll(heroes.get(i).trade(st).mods());
                u.restat();
                u.flips = u.flipsMax;
                u.sides = u.sidesMax;
                out.set(i, u);
            } else {
                out.get(i).style = st;
            }
        }
        if (growth != null) for (int i = 0; i < heroes.size(); i++) growth.dress(out.get(i), i);
        else if (k.CARDS != 0) for (int i = 0; i < heroes.size(); i++) wear(out.get(i), i);
        stand(k, out);
        return out;
    }

    /**
     * A hero wears the run's cards for its seat (the model's wear() with CARDS): its cards and evolutions, its modifiers
     * (its subclass's price, kept across a level-up, then its cards'), its own stats again, its power's uses, and each
     * evolution on the bar in its base skill's place.
     */
    private void wear(Unit u, int seat) {
        u.cards.clear();
        u.cards.putAll(cards.held(seat));
        u.evos.clear();
        u.evos.addAll(cards.evos.getOrDefault(seat, List.of()));
        u.mods.clear();
        UnitDef.Style st = started[seat];
        if (st != null && k.trades()) u.mods.addAll(heroes.get(seat).trade(st).mods());
        u.mods.addAll(pool().mods(u.cards));
        u.restat();
        u.usesMax = u.classPower != null ? (int) Param.param(k, u, "POWER_USES") : 0;
        evolveKit(u);
    }

    /** Each evolution the hero holds takes its base skill's place on the bar, with the base's name and its own fields. */
    private void evolveKit(Unit u) {
        if (u.evos.isEmpty()) return;
        List<Skill> bar = new ArrayList<>(u.kit);
        for (String e : u.evos) {
            Cards.Evo evo = pool().evo(e);
            for (int i = 0; i < bar.size(); i++) {
                if (bar.get(i).name.equals(evo.base()) && bar.get(i).evo == null) bar.set(i, bar.get(i).evolved(e, evo.fields()));
            }
        }
        u.kit = List.copyOf(bar);
    }

    private static Cards pool() {
        return Cards.defaults();
    }

    /** The run's cards by seat (Rules.CARDS): what each hero took, the knots' waits, its evolutions and deed counters. */
    private CardRun cards = new CardRun();
    private CardRun savedCards = new CardRun();
    /** The offers made at the last level-up, each with the simulated player's pick taken, waiting for the player's word. */
    private final ArrayDeque<CardRun.Offer> cardOffers = new ArrayDeque<>();
    /** Evolutions taken after the last mini-boss or boss, waiting for the player's word ("Not now" gives one back). */
    private final ArrayDeque<CardRun.Evolved> evolved = new ArrayDeque<>();
    /** What the cards did that a run's log says: each offer, a potion for none, each evolution. Taken by {@link #notes()}. */
    private final List<String> notes = new ArrayList<>();

    /** The lines the cards left since the last call (offers, evolutions), for a run's log; then gone. */
    public List<String> notes() {
        List<String> out = new ArrayList<>(notes);
        if (growth != null) out.addAll(growth.notes());
        notes.clear();
        return out;
    }

    // ---- (GROWTH) growth's second version: its forms, cards and knots in the place of the cards above

    /** (GROWTH) What the heroes have taken and what is asked of them between the fights; null while Rules.GROWTH is 0. */
    private Picks growth, savedGrowth;
    /** The level the party is on its way to while the cards of it are not all taken; 0: none. */
    private int rising;
    /** A camp waits for that level; and the flips a member holds over its most stay across it ({@link #levelTo}). */
    private boolean campWaits, flipsStay;

    /** (GROWTH) What the heroes have taken so far ({@link Picks#cards}, {@link Picks#forms}); null while Rules.GROWTH is 0. */
    public Picks growth() {
        return growth;
    }

    /** (GROWTH) A card is due: the hero whose turn it is and the cards on the table; null for none. */
    public Picks.Offer growthOffer() {
        return growth == null ? null : growth.offer();
    }

    /** (GROWTH) The card in this slot of {@link #growthOffer} is taken. With the last of a level's the party is a level up. */
    public void takeCard(int slot) {
        Picks.Offer o = growth.offer();
        growth.take(slot, o != null && (rising == 0 || o.level() <= level));        // (worn at once where no level-up makes the hero anew)
        risen();
    }

    /** (GROWTH) A journey whose first night evolves a spell, and whose first mini-boss leaves that level's card (RD.FIRST_FORM). */
    void firstForm(boolean on) {
        if (growth != null) growth.firstForm(on);
        if (savedGrowth != null) savedGrowth.firstForm(on);
    }

    /** (GROWTH) The cards on the table are turned over for others, while the band has a look left ({@link Picks#looks}). */
    public void lookAgain() {
        growth.lookAgain();
        risen();
    }

    private void risen() {
        if (rising == 0 || growth.cardsWait()) return;
        int to = rising;
        rising = 0;
        rise(to);
    }

    /** (GROWTH) A form is due after a mini-boss or a boss: the hero, its spells that may take one, their forms; null for none. */
    public Picks.Evolving evolving() {
        return growth == null ? null : growth.evolving();
    }

    /** (GROWTH) The hero of {@link #evolving} takes this form for this spell, for the run. */
    public void takeForm(String spell, String form) {
        growth.become(spell, form);
    }

    /**
     * (GROWTH) A run that came this far without growth and was read back with it: its heroes are asked for what the road behind them
     * would have given, so many mini-bosses and bosses of it; and the band a lost fight comes back to, for what lay behind that.
     */
    void owed(int bigs, int marked) {
        growth.owes(level, bigs);
        savedGrowth.owes(savedLevel, marked);
        growth.resume();
    }

    /** (GROWTH) What was just chosen for the road behind ({@link #owed}) is the band's too that a lost fight brings back, if it had come as far. */
    void settled() {
        if (growth != null && savedLevel == level) savedGrowth = growth.copy();
    }

    // ---- (GROWTH) hero by hero: the band on foot (Journey.first)

    /** This hero's questions come before the others' from now on ({@link Picks#first}): its forms, its cards, then the skill it must let go. */
    void first(int seat) {
        growth.first(seat);
        List<Learn> its = asks.stream().filter(l -> party.indexOf(l.member()) == seat).toList();
        asks.removeAll(its);
        for (int i = its.size() - 1; i >= 0; i--) asks.addFirst(its.get(i));
    }

    /** All is answered: what comes next is asked in seat order again. */
    void inOrder() {
        if (growth != null) growth.inOrder();
    }

    /** The hero put first has no form and no card left to take, but a skill to let go: that comes before the next hero's questions. */
    boolean lettingGo() {
        Learn l = asks.peek();
        return l != null && growth != null && growth.whose() >= 0 && growth.whose() == party.indexOf(l.member()) && growth.asked() != growth.whose();
    }

    /** What the hero in this seat still has to be asked. */
    Journey.Due due(int seat) {
        return new Journey.Due(growth == null ? 0 : growth.formsLeft(seat), growth == null ? 0 : growth.cardsLeft(seat), (int) asks.stream().filter(l -> party.indexOf(l.member()) == seat).count());
    }

    /** Has the hero in this seat something to be asked, now or when its turn comes? */
    boolean waits(int seat) {
        return growth != null && growth.waits(seat) || asks.stream().anyMatch(l -> party.indexOf(l.member()) == seat);
    }

    /** (GROWTH) Nothing goes on while one of the two questions is open. */
    private void answered() {
        if (evolving() != null) throw new IllegalStateException(party.get(evolving().seat()).name + " has a form to take first");
        if (growthOffer() != null) throw new IllegalStateException(party.get(growthOffer().seat()).name + " has a card to take first");
    }

    /** The cards a hero in this seat holds, id to rank, in the order taken. */
    public java.util.Map<String, Integer> cards(int seat) {
        if (growth != null) return growth.cards(seat);
        return java.util.Collections.unmodifiableMap(cards.held(seat));
    }

    /** The evolutions the hero in this seat holds. */
    public List<String> evolutions(int seat) {
        return List.copyOf(cards.evos.getOrDefault(seat, List.of()));
    }

    /** The evolutions' deed counters of the hero in this seat. */
    public java.util.Map<String, Integer> deedCounts(int seat) {
        return java.util.Collections.unmodifiableMap(cards.deeds.getOrDefault(seat, java.util.Map.of()));
    }

    /** The offers since a knot first could be taken that showed none, for the hero in this seat. */
    public int knotWait(int seat) {
        if (growth != null) return growth.knotWait(seat);
        return cards.knotWait.getOrDefault(seat, 0);
    }

    /** The next card offer waiting for the player's word (the simulated player's pick already taken); null for none. */
    public CardRun.Offer cardOffer() {
        return cardOffers.peek();
    }

    /**
     * The player's word on {@link #cardOffer()}: the slot it takes. Another slot than the simulated player's takes that
     * card in its place (a rank given back, a rank more of this one); nothing is drawn.
     */
    public void pickCard(int slot) {
        CardRun.Offer o = cardOffers.peek();
        if (o == null) throw new IllegalStateException("no card is offered");
        if (slot < 0 || slot >= o.slots().size()) throw new IllegalArgumentException("no card in slot " + slot);
        cardOffers.poll();
        String take = o.slots().get(slot);
        if (!take.equals(o.taken())) {
            java.util.LinkedHashMap<String, Integer> got = cards.held(o.seat());
            int r = got.getOrDefault(o.taken(), 0) - 1;
            if (r <= 0) got.remove(o.taken());
            else got.put(o.taken(), r);
            got.merge(take, 1, Integer::sum);
            Unit u = party.get(o.seat());
            wear(u, o.seat());
            u.hp = Math.min(u.hp, u.maxHp);
        }
    }

    /** The next evolution taken after a mini-boss or a boss, waiting for the player's word; null for none. */
    public CardRun.Evolved evolution() {
        return evolved.peek();
    }

    /** The player's word on {@link #evolution()}: false ("Not now") gives it back, to be offered again after the next. */
    public void evolve(boolean take) {
        CardRun.Evolved e = evolved.poll();
        if (e == null) throw new IllegalStateException("no evolution is offered");
        if (take) return;
        cards.evos.getOrDefault(e.seat(), new ArrayList<>()).remove(e.evo());
        Unit u = party.get(e.seat());
        u.evos.remove(e.evo());
        List<Skill> bar = new ArrayList<>(u.kit);
        for (int i = 0; i < bar.size(); i++) if (e.evo().equals(bar.get(i).evo)) bar.set(i, bar.get(i).plain());
        u.kit = List.copyOf(bar);
    }

    /** At each even level past from up to to, each hero in seat order is offered cards (the model's pick_ups with CARDS). */
    private void offerCards(int from, int to) {
        for (int lv = from + 1; lv <= to; lv++) {
            if (lv % 2 != 0) continue;
            for (int seat = 0; seat < heroes.size(); seat++) {
                Unit p = party.get(seat);
                UnitDef def = (started[seat] != null && k.trades() ? heroes.get(seat).priced(started[seat]) : heroes.get(seat)).played(k);
                CardRun.Offer o = deal(p, def, seat, lv);
                if (o != null) cardOffers.add(o);
            }
        }
    }

    /** One hero's offer at a level, dealt and noted; a potion where there is nothing to offer (null). */
    private CardRun.Offer deal(Unit p, UnitDef def, int seat, int lv) {
        CardRun.Offer o = cards.offer(k, pool(), p, seat, lv, def.carriedAt(lv, k.CARRY), rng);
        if (o == null) {
            supplies.potions = Math.min(k.POTIONS_MAX, supplies.potions + 1);
            notes.add("  " + p.name + " at level " + lv + ": nothing to offer, takes a potion");
            return null;
        }
        notes.add("  " + p.name + " at level " + lv + ": " + String.join(" | ", o.slots()) + ", takes " + o.taken() + " "
                + List.of("I", "II", "III").get(cards.held(seat).get(o.taken()) - 1));
        return o;
    }

    // ================================================================================= what a journey asks of its band

    /** What a won fight teaches: the evolutions' deeds, by seat; then, after a mini-boss or a boss, the evolutions. */
    void teach(Fight f, boolean evolve) {
        if (growth != null) {
            growth.won();
            if (evolve) growth.big();
            return;
        }
        if (k.CARDS == 0) return;
        cards.count(f.result.cdeeds);
        if (!evolve || k.EVOLVE == 0) return;
        for (CardRun.Evolved e : cards.evolve(k, pool(), party)) {
            Unit u = party.get(e.seat());
            u.evos.add(e.evo());
            evolveKit(u);
            evolved.add(e);
            notes.add("  " + u.name + ": " + pool().evo(e.evo()).base() + " becomes " + e.evo());
        }
    }

    /** Does a question of the band's growth wait: an evolution, a style, a card, a skill to let go? */
    boolean picking() {
        return growth != null && growth.asks() || !evolved.isEmpty() || !offers.isEmpty() || !cardOffers.isEmpty() || !asks.isEmpty();
    }

    /** The band at a level ({@link Journey}'s table says when): the offers, then the party a level up. */
    void levelTo(int to) {
        flipsStay = true;
        if (to != level) grow(to);
    }

    /** The band as it stands is what a lost fight brings back ({@link #back}). */
    void mark() {
        save();
    }

    void back() {
        restore();
    }

    /** (THINGS) What the band has of the treasure, and what may be laid out for it. */
    Hoard hoard() {
        return hoard(supplies, growth);
    }

    private Hoard hoard(Supplies s, Picks p) {
        return new Hoard(data.treasure(), heroes.stream().map(h -> h.name).toList(), s, p);
    }

    /** (THINGS) What is done with a thing is done to what a lost fight brings back as well ({@link #back}). */
    void alsoMarked(java.util.function.Consumer<Hoard> what) {
        Supplies s = new Supplies(savedPotions);
        s.holds = supplies.holds;
        carry(s, savedBelt, savedRelics);
        what.accept(hoard(s, savedGrowth));
        savedPotions = s.potions;
        savedBelt = List.copyOf(s.belt);
        savedRelics = List.copyOf(s.relics);
    }

    private static void carry(Supplies s, List<String> belt, List<String> relics) {
        s.belt.clear();
        s.belt.addAll(belt);
        s.relics.clear();
        s.relics.addAll(relics);
    }

    /** (THINGS) Every hero puts on what it has from now on. */
    void dressed() {
        for (int i = 0; i < heroes.size(); i++) growth.dress(party.get(i), i);
    }

    void dice(int n) {
        dice = n;
    }

    /** The cards this hero holds that have a next step, in the order it took them. */
    List<String> learnable(int seat) {
        if (growth != null) return growth.learnable(seat);
        List<String> out = new ArrayList<>();
        for (java.util.Map.Entry<String, Integer> e : cards.held(seat).entrySet()) {
            if (e.getValue() > 0 && e.getValue() < pool().card(e.getKey()).cap()) out.add(e.getKey());
        }
        return out;
    }

    /** The next step of a card this hero holds. */
    void step(int seat, String card) {
        if (growth != null) {
            growth.step(seat, card);
            return;
        }
        cards.held(seat).merge(card, 1, Integer::sum);
        worn(seat);
    }

    /** The offer in hand dealt again: the card taken with it is given back, and a new deal and its pick stand in its place. */
    void redraw() {
        CardRun.Offer o = cardOffers.poll();
        if (o == null) throw new IllegalStateException("no card is offered");
        java.util.LinkedHashMap<String, Integer> got = cards.held(o.seat());
        if (got.merge(o.taken(), -1, Integer::sum) <= 0) got.remove(o.taken());
        UnitDef def = (started[o.seat()] != null && k.trades() ? heroes.get(o.seat()).priced(started[o.seat()]) : heroes.get(o.seat())).played(k);
        CardRun.Offer again = deal(party.get(o.seat()), def, o.seat(), o.level());
        if (again != null) cardOffers.addFirst(again);
        worn(o.seat());
    }

    private void worn(int seat) {
        Unit u = party.get(seat);
        wear(u, seat);
        u.hp = Math.min(u.hp, u.maxHp);
    }

    /** A Seer's two kept dice, rolled at a camp: they take the place of any she still kept. */
    void rollKept(int seat) {
        List<Integer> kept = supplies.kept(seat);
        kept.clear();
        kept.add(rng.d20());
        kept.add(rng.d20());
    }

    /** The styles the heroes started the run in, by seat: each hero's, or null. */
    private final UnitDef.Style[] started;

    /** Camps made since styles opened (Rules.STYLE_FROM); the third is the Seer's deed. */
    public int campsForStyles() {
        return camps;
    }

    private void save() {
        savedIndex = index;
        savedLevel = level;
        savedHealth = new double[party.size()];
        savedCarry = new int[party.size()][];
        savedKits = new ArrayList<>();
        for (int i = 0; i < party.size(); i++) {
            Unit p = party.get(i);
            savedHealth[i] = p.hp / (double) p.maxHp;
            savedCarry[i] = new int[]{p.sigc, p.flips, p.uses, p.sides};
            savedKits.add(p.kit);
        }
        savedPotions = supplies.potions;
        savedBelt = List.copyOf(supplies.belt);
        savedRelics = List.copyOf(supplies.relics);
        savedFood = supplies.food;
        savedDice = dice;
        savedBreathed = breathed;
        savedStyles = new UnitDef.Style[party.size()];
        for (int i = 0; i < party.size(); i++) savedStyles[i] = party.get(i).style;
        savedCamps = camps;
        savedKept = supplies.keptCopy();
        savedCards = cards.copy();
        if (growth != null) savedGrowth = growth.copy();
    }

    /**
     * Back to the checkpoint: a fresh party at its level with what each member had there, the skills on its bar too (a
     * skill let go since is back, and is asked again). Potions bought stay counted.
     */
    private void restore() {
        index = savedIndex;
        level = savedLevel;
        cards = savedCards.copy();
        if (growth != null) growth = savedGrowth.copy();
        rising = 0;
        campWaits = false;
        cardOffers.clear();
        evolved.clear();
        party = build(level);
        asks.clear();
        offers.clear();
        for (int i = 0; i < party.size(); i++) {
            Unit p = party.get(i);
            p.style = savedStyles[i];
            if (growth == null || i >= heroes.size()) p.kit = savedKits.get(i);      // (GROWTH) build made a hero's, of the bar growth keeps
            if (k.CARDS != 0 && growth == null && i < heroes.size()) evolveKit(p);     // a kit read from a save names its skills plain
            p.hp = savedHealth[i] > 0 ? Math.max(1, Stats.round(p.maxHp * savedHealth[i])) : 0;
            p.sigc = savedCarry[i][0];
            p.flips = savedCarry[i][1];
            p.uses = savedCarry[i][2];
            p.sides = savedCarry[i][3];
        }
        supplies.potions = savedPotions;
        carry(supplies, savedBelt, savedRelics);
        supplies.food = savedFood;
        dice = savedDice;
        breathed = savedBreathed;
        camps = savedCamps;
        supplies.kept.clear();
        for (java.util.Map.Entry<Integer, List<Integer>> e : savedKept.entrySet()) supplies.kept(e.getKey()).addAll(e.getValue());
    }

    // ================================================================================= a saved run

    /**
     * The shape of {@link #toJson()}. Every older shape is read through {@link SaveMigrations} (1: before styles, Dec 13;
     * 2: tallies by the enums' positions, until Dec 16; 3: the Seer's kept dice as one list, until 0.1.51; 4: no record
     * of the style each hero started in, until 0.1.52; 5: no cards, until C2 of Dec 16; 6: no growth of the second kind,
     * until Dec 22); a newer one is refused.
     */
    public static final int SAVE_VERSION = 7;

    /**
     * The run as it stands between two fights, for a file (milestone 2: a run that saves after every stage).
     * {@link #fromJson} makes a run that goes on from here as this one would, draw for draw. Refused while a fight is in
     * hand: a fight is not saved, and a run left in one goes on from the question before it.
     */
    public JsonObject toJson() {
        if (fight != null) throw new IllegalStateException("a fight is in hand: a run is saved between fights");
        JsonObject o = new JsonObject();
        o.addProperty("v", SAVE_VERSION);
        o.add("heroes", defNames(heroes));
        o.add("allies", defNames(allies));
        o.addProperty("failsAllowed", failsAllowed);
        o.addProperty("rng", Long.toString(rng.state()));
        o.addProperty("level", level);
        o.addProperty("index", index);
        o.addProperty("fails", fails);
        o.addProperty("minutes", minutes);
        JsonArray lost = new JsonArray();
        for (int st : lostAt) lost.add(st);
        o.add("lostAt", lost);
        o.addProperty("over", over);
        o.addProperty("begun", begun);
        o.addProperty("resting", resting);
        o.addProperty("rested", rested);
        if (offered != null) {
            JsonArray d = new JsonArray();
            for (Door x : offered) d.add(x.word);
            o.add("offered", d);
        }
        o.addProperty("door", door.word);
        o.addProperty("spent", spent);
        o.addProperty("dice", dice);
        o.addProperty("breathed", breathed);
        JsonObject sup = new JsonObject();
        sup.addProperty("potions", supplies.potions);
        sup.addProperty("food", supplies.food);
        sup.addProperty("bought", supplies.bought);
        sup.add("kept", keptJson(supplies.kept));
        carried(sup, supplies.belt, supplies.relics);
        o.add("supplies", sup);
        if (!rooms.isEmpty()) {             // (FOES)
            JsonArray met = new JsonArray();
            rooms.forEach(met::add);
            o.add("rooms", met);
        }
        o.addProperty("camps", camps);
        o.addProperty("camped", camped);
        // the tallies by id, never by an enum's position (v3)
        JsonObject t = new JsonObject();
        int[] counts = {tally.camps, tally.breathers, tally.wentOn, tally.food, tally.diceGained, tally.diceSpent, tally.ambushes, tally.affixes};
        JsonObject named = new JsonObject();
        for (int i = 0; i < counts.length; i++) named.addProperty(COUNTS.get(i), counts[i]);
        t.add("counts", named);
        JsonObject d = new JsonObject();
        for (Door x : Door.values()) d.addProperty(x.word, tally.doors[x.ordinal()]);
        t.add("doors", d);
        JsonObject pw = new JsonObject();
        for (UnitDef.Power x : UnitDef.Power.COUNTED) pw.addProperty(x.label, tally.powers[x.ordinal()]);
        t.add("powers", pw);
        JsonObject sty = new JsonObject();
        for (UnitDef.Style x : UnitDef.Style.values()) sty.addProperty(x.word, tally.styles[x.ordinal()]);
        t.add("styles", sty);
        o.add("tally", t);
        JsonArray members = new JsonArray();
        for (Unit p : party) {
            JsonObject m = new JsonObject();
            m.addProperty("class", p.def.name);
            m.addProperty("hp", p.hp);
            m.add("carry", wholes(new int[]{p.sigc, p.flips, p.uses, p.sides}));
            m.add("kit", skillNames(p.kit));
            if (p.style != null) m.addProperty("style", p.style.word);
            if (!p.gold.isEmpty()) m.add("gold", wholes(p.gold.stream().mapToInt(x -> x).toArray()));      // (GROWTH) v7
            members.add(m);
        }
        o.add("party", members);
        JsonArray startedIn = new JsonArray();         // v5: the style each hero started the run in ("" for none)
        for (UnitDef.Style x : started) startedIn.add(x == null ? "" : x.word);
        o.add("started", startedIn);
        JsonArray learning = new JsonArray();
        for (Learn l : asks) {
            JsonObject a = new JsonObject();
            a.addProperty("member", party.indexOf(l.member()));
            a.addProperty("learned", l.learned().name);
            learning.add(a);
        }
        o.add("asks", learning);
        JsonArray offered = new JsonArray();
        for (Offer of : offers) {
            JsonObject a = new JsonObject();
            a.addProperty("member", party.indexOf(of.member()));
            JsonArray st = new JsonArray();
            for (UnitDef.Style x : of.styles()) st.add(x.word);
            a.add("styles", st);
            offered.add(a);
        }
        o.add("offers", offered);
        JsonObject cp = new JsonObject();
        cp.addProperty("index", savedIndex);
        cp.addProperty("level", savedLevel);
        JsonArray health = new JsonArray();
        for (double h : savedHealth) health.add(h);
        cp.add("health", health);
        JsonArray carry = new JsonArray();
        for (int[] c : savedCarry) carry.add(wholes(c));
        cp.add("carry", carry);
        JsonArray kits = new JsonArray();
        for (List<Skill> kit : savedKits) kits.add(skillNames(kit));
        cp.add("kits", kits);
        cp.addProperty("potions", savedPotions);
        carried(cp, savedBelt, savedRelics);
        cp.addProperty("food", savedFood);
        cp.addProperty("dice", savedDice);
        cp.addProperty("breathed", savedBreathed);
        JsonArray styles = new JsonArray();
        for (UnitDef.Style x : savedStyles) styles.add(x == null ? "" : x.word);
        cp.add("styles", styles);
        cp.addProperty("camps", savedCamps);
        cp.add("kept", keptJson(savedKept));
        cp.add("cards", savedCards.toJson());
        if (growth != null) {           // v7 (GROWTH): what the heroes took, the questions open, and the level that waits for them
            cp.add("growth", savedGrowth.toJson());
            o.add("growth", growth.toJson());
            o.addProperty("rising", rising);
            o.addProperty("campWaits", campWaits);
            o.addProperty("flipsStay", flipsStay);
        }
        o.add("checkpoint", cp);
        // v6: the cards by seat (Rules.CARDS), the offers and evolutions waiting for the player's word
        o.add("cards", cards.toJson());
        JsonArray waiting = new JsonArray();
        for (CardRun.Offer of : cardOffers) {
            JsonObject a = new JsonObject();
            a.addProperty("seat", of.seat());
            a.addProperty("level", of.level());
            JsonArray sl = new JsonArray();
            for (String id : of.slots()) sl.add(id);
            a.add("slots", sl);
            a.addProperty("taken", of.taken());
            waiting.add(a);
        }
        o.add("cardOffers", waiting);
        JsonArray evolving = new JsonArray();
        for (CardRun.Evolved e : evolved) {
            JsonObject a = new JsonObject();
            a.addProperty("seat", e.seat());
            a.addProperty("evo", e.evo());
            evolving.add(a);
        }
        o.add("evolving", evolving);
        return o;
    }

    /** (THINGS) The belt's other bottles and the relics, where there are any. */
    private static void carried(JsonObject o, List<String> belt, List<String> relics) {
        if (!belt.isEmpty()) o.add("belt", names(belt));
        if (!relics.isEmpty()) o.add("relics", names(relics));
    }

    private static JsonArray names(List<String> list) {
        JsonArray a = new JsonArray();
        list.forEach(a::add);
        return a;
    }

    /** ... read back; what the game no longer has is dropped and said. */
    private static List<String> carriedFrom(JsonObject o, String key, RulesData data, List<String> notes) {
        List<String> out = new ArrayList<>();
        if (Json.has(o, key)) for (JsonElement e : o.getAsJsonArray(key)) {
            if (data.treasure().item(e.getAsString()) != null) out.add(e.getAsString());
            else notes.add("the thing \"" + e.getAsString() + "\" is no longer in the game: dropped");
        }
        return out;
    }

    /** The names of the tally's plain counts in a save, in Tally's order of them. */
    private static final List<String> COUNTS = SaveMigrations.V2_COUNTS;

    /** A run saved by {@link #toJson()}, going on from where it was saved. */
    public static Run fromJson(Rules k, RulesData data, JsonObject o) {
        return fromJson(k, data, o, new ArrayList<>());
    }

    /**
     * A run saved by {@link #toJson()} in this or any older shape, going on from where it was saved. What the game no
     * longer knows (a skill, a style, a door, a power) is dropped and said in {@code notes}; a field the save lacks
     * takes none. Only a class or an ally the game no longer has, or a shape newer than this game's, is refused.
     */
    public static Run fromJson(Rules k, RulesData data, JsonObject saved, List<String> notes) {
        JsonObject o = SaveMigrations.toCurrent(saved);
        List<UnitDef> heroes = new ArrayList<>(), allies = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("heroes")) heroes.add(data.hero(e.getAsString()));
        for (JsonElement e : o.getAsJsonArray("allies")) allies.add(data.ally(e.getAsString()));
        Run r = new Run(k, data, heroes, allies, new Rng(Long.parseLong(o.get("rng").getAsString())), Json.whole(o, "failsAllowed", 2));
        r.level = Json.whole(o, "level", 1);
        r.index = Json.whole(o, "index", 0);
        r.fails = Json.whole(o, "fails", 0);
        r.minutes = o.get("minutes").getAsDouble();
        if (Json.has(o, "lostAt")) for (JsonElement e : o.getAsJsonArray("lostAt")) r.lostAt.add(e.getAsInt());
        r.over = Json.flag(o, "over", false);
        r.begun = Json.flag(o, "begun", false);
        r.resting = Json.flag(o, "resting", false);
        r.rested = Json.flag(o, "rested", false);
        if (Json.has(o, "offered")) {
            JsonArray d = o.getAsJsonArray("offered");
            r.offered = new Door[d.size()];
            for (int i = 0; i < d.size(); i++) r.offered[i] = door(d.get(i).getAsString(), notes);
        }
        r.door = door(Json.str(o, "door", "plain"), notes);
        r.spent = Json.whole(o, "spent", 0);
        r.dice = Json.whole(o, "dice", 0);
        r.breathed = Json.flag(o, "breathed", false);
        JsonObject sup = Json.has(o, "supplies") ? o.getAsJsonObject("supplies") : new JsonObject();
        r.supplies.potions = Json.whole(sup, "potions", 0);
        r.supplies.food = Json.whole(sup, "food", 0);
        r.supplies.bought = Json.whole(sup, "bought", 0);
        if (k.things()) carry(r.supplies, carriedFrom(sup, "belt", data, notes), carriedFrom(sup, "relics", data, notes));
        if (Json.has(sup, "kept")) r.supplies.kept.putAll(keptFrom(sup.getAsJsonObject("kept"), r.party.size()));
        r.camps = Json.whole(o, "camps", 0);
        if (Json.has(o, "rooms")) for (JsonElement e : o.getAsJsonArray("rooms")) r.rooms.add(e.getAsString());        // (FOES)
        r.camped = Json.flag(o, "camped", false);
        JsonObject t = Json.has(o, "tally") ? o.getAsJsonObject("tally") : new JsonObject();
        int[] counts = new int[COUNTS.size()];
        JsonObject named = obj(t, "counts");
        for (int i = 0; i < counts.length; i++) counts[i] = Json.whole(named, COUNTS.get(i), 0);
        r.tally.camps = counts[0];
        r.tally.breathers = counts[1];
        r.tally.wentOn = counts[2];
        r.tally.food = counts[3];
        r.tally.diceGained = counts[4];
        r.tally.diceSpent = counts[5];
        r.tally.ambushes = counts[6];
        r.tally.affixes = counts[7];
        // by id: an id this game added since counts 0; an id it no longer has is dropped with a note
        String[] doorIds = new String[Door.values().length], powerIds = new String[UnitDef.Power.values().length],
                styleIds = new String[UnitDef.Style.values().length];
        for (Door x : Door.values()) doorIds[x.ordinal()] = x.word;
        for (UnitDef.Power x : UnitDef.Power.values()) powerIds[x.ordinal()] = x.label;
        for (UnitDef.Style x : UnitDef.Style.values()) styleIds[x.ordinal()] = x.word;
        counts(obj(t, "doors"), doorIds, r.tally.doors, "door", notes);
        counts(obj(t, "powers"), powerIds, r.tally.powers, "power", notes);
        counts(obj(t, "styles"), styleIds, r.tally.styles, "style", notes);
        if (Json.has(o, "started")) {             // the styles its heroes started the run in, by seat ("" for none)
            JsonArray st = o.getAsJsonArray("started");
            for (int i = 0; i < st.size() && i < r.started.length; i++) {
                String w = st.get(i).getAsString();
                UnitDef.Style s = w.isEmpty() ? null : known(UnitDef.Style.class, w);
                if (!w.isEmpty() && (s == null || !heroes.get(i).styles.contains(s))) {
                    notes.add(heroes.get(i).name + " no longer starts as \"" + w + "\": the game no longer has it for that class");
                    s = null;
                }
                r.started[i] = s;
            }
        }
        Cards pool = pool();
        r.cards = CardRun.fromJson(Json.has(o, "cards") ? o.getAsJsonObject("cards") : null, pool, notes);
        if (r.growth != null) r.growthFrom(o, notes);
        else if (Json.has(o, "growth")) notes.add("this game plays without the evolutions: what the heroes took is not worn");
        r.party = r.build(r.level);
        JsonArray members = o.getAsJsonArray("party");
        if (members.size() != r.party.size()) throw new IllegalArgumentException("a saved run of " + members.size() + " members for a party of " + r.party.size());
        for (int i = 0; i < members.size(); i++) {
            JsonObject m = members.get(i).getAsJsonObject();
            Unit p = r.party.get(i);
            String cls = Json.str(m, "class", p.def.name);
            if (!cls.equals(p.def.name)) throw new IllegalArgumentException("a saved run's member " + i + " is a " + cls + " in a party that has a " + p.def.name + " there");
            p.hp = Json.whole(m, "hp", p.maxHp);
            int[] c = Json.wholes(m.get("carry"), "carry");
            p.sigc = c[0];
            p.flips = c[1];
            p.uses = c[2];
            p.sides = c[3];
            p.kit = skills(data, m.getAsJsonArray("kit"), p.name, notes);
            if (Json.has(m, "style")) p.style = style(p, Json.str(m, "style", null), notes);
            if (Json.has(m, "gold")) for (int face : Json.wholes(m.get("gold"), "gold")) p.gold.add(face);
            if (r.growth != null && i < heroes.size()) {      // (GROWTH) the bar growth keeps
                if (!Json.has(o, "growth")) r.growth.brings(i, p.kit);
                r.growth.dress(p, i);
            }
            else if (k.CARDS != 0 && i < heroes.size()) r.evolveKit(p);      // a saved bar names an evolved skill by its base's name
        }
        if (r.growth != null) {
            r.growth.resume();
        } else if (k.CARDS != 0) {
            if (Json.has(o, "cardOffers")) for (JsonElement e : o.getAsJsonArray("cardOffers")) {
                JsonObject a = e.getAsJsonObject();
                List<String> slots = new ArrayList<>();
                for (JsonElement x : a.getAsJsonArray("slots")) if (pool.cards.containsKey(x.getAsString())) slots.add(x.getAsString());
                String taken = Json.str(a, "taken", null);
                int seat = Json.whole(a, "seat", 0);
                if (!slots.contains(taken) || seat >= heroes.size()) {
                    notes.add("a card offer the game can no longer show is dropped (the card taken stays)");
                    continue;
                }
                r.cardOffers.add(new CardRun.Offer(seat, Json.whole(a, "level", 1), List.copyOf(slots), taken));
            }
            if (Json.has(o, "evolving")) for (JsonElement e : o.getAsJsonArray("evolving")) {
                JsonObject a = e.getAsJsonObject();
                String evo = Json.str(a, "evo", null);
                int seat = Json.whole(a, "seat", 0);
                if (!r.cards.evos.getOrDefault(seat, List.of()).contains(evo)) continue;     // dropped above, with its note
                r.evolved.add(new CardRun.Evolved(seat, evo));
            }
        } else if (Json.has(o, "cardOffers") && o.getAsJsonArray("cardOffers").size() + o.getAsJsonArray("evolving").size() > 0) {
            notes.add("this game plays without the cards: the cards offered are not asked");
        }
        if (Json.has(o, "asks")) for (JsonElement e : o.getAsJsonArray("asks")) {
            JsonObject a = e.getAsJsonObject();
            Unit p = r.party.get(Json.whole(a, "member", 0));
            Skill learned = skill(data, Json.str(a, "learned", null), p.name, notes);
            if (learned != null) r.asks.add(new Learn(p, r.growth != null ? r.growth.move(Json.whole(a, "member", 0), p, learned.name) : learned));
        }
        if (Json.has(o, "offers")) for (JsonElement e : o.getAsJsonArray("offers")) {
            JsonObject a = e.getAsJsonObject();
            Unit p = r.party.get(Json.whole(a, "member", 0));
            List<UnitDef.Style> may = new ArrayList<>();
            for (JsonElement x : a.getAsJsonArray("styles")) {
                UnitDef.Style st = style(p, x.getAsString(), notes);
                if (st != null) may.add(st);
            }
            if (!may.isEmpty()) r.offers.add(new Offer(p, List.copyOf(may)));
        }
        JsonObject cp = o.getAsJsonObject("checkpoint");
        r.savedIndex = Json.whole(cp, "index", 0);
        r.savedLevel = Json.whole(cp, "level", 1);
        JsonArray health = cp.getAsJsonArray("health");
        r.savedHealth = new double[health.size()];
        for (int i = 0; i < health.size(); i++) r.savedHealth[i] = health.get(i).getAsDouble();
        JsonArray carry = cp.getAsJsonArray("carry");
        r.savedCarry = new int[carry.size()][];
        for (int i = 0; i < carry.size(); i++) r.savedCarry[i] = Json.wholes(carry.get(i), "checkpoint carry");
        r.savedKits = new ArrayList<>();
        for (JsonElement e : cp.getAsJsonArray("kits")) r.savedKits.add(skills(data, e.getAsJsonArray(), "the checkpoint", notes));
        if (r.growth != null && !Json.has(cp, "growth")) for (int i = 0; i < heroes.size(); i++) r.savedGrowth.brings(i, r.savedKits.get(i));
        r.savedPotions = Json.whole(cp, "potions", 0);
        if (k.things()) {
            r.savedBelt = carriedFrom(cp, "belt", data, new ArrayList<>());
            r.savedRelics = carriedFrom(cp, "relics", data, new ArrayList<>());
        }
        r.savedFood = Json.whole(cp, "food", 0);
        r.savedDice = Json.whole(cp, "dice", 0);
        r.savedBreathed = Json.flag(cp, "breathed", false);
        r.savedStyles = new UnitDef.Style[r.party.size()];
        if (Json.has(cp, "styles")) {
            JsonArray st = cp.getAsJsonArray("styles");
            for (int i = 0; i < st.size() && i < r.savedStyles.length; i++) {
                String w = st.get(i).getAsString();
                r.savedStyles[i] = w.isEmpty() ? null : style(r.party.get(i), w, notes);
            }
        }
        r.savedCamps = Json.whole(cp, "camps", 0);
        r.savedKept = Json.has(cp, "kept") ? keptFrom(cp.getAsJsonObject("kept"), r.party.size()) : new java.util.TreeMap<>();
        r.savedCards = CardRun.fromJson(Json.has(cp, "cards") ? cp.getAsJsonObject("cards") : null, pool, new ArrayList<>());
        if (r.growth == null && Json.has(o, "growth") && Json.whole(o, "rising", 0) != 0) {     // (GROWTH) turned off between two cards of a level: it is reached now
            r.campWaits = Json.flag(o, "campWaits", false);
            r.flipsStay = Json.flag(o, "flipsStay", false);
            r.grow(Json.whole(o, "rising", 0));
        }
        return r;
    }

    /** (GROWTH) What a save holds of growth; one written before it holds none, and its heroes begin it at their next level. */
    private void growthFrom(JsonObject o, List<String> notes) {
        JsonObject cp = o.getAsJsonObject("checkpoint");
        if (Json.has(o, "growth")) growth.read(o.getAsJsonObject("growth"), notes);
        else notes.add("this run began before the cards and evolutions of today: its heroes take them from their next level on, those it had are not worn");
        savedGrowth = new Picks(k, data.growth(), rng, () -> party);
        if (Json.has(cp, "growth")) savedGrowth.read(cp.getAsJsonObject("growth"), new ArrayList<>());
        rising = Json.whole(o, "rising", 0);
        campWaits = Json.flag(o, "campWaits", false);
        flipsStay = Json.flag(o, "flipsStay", false);
    }

    /** A saved style by its word, one of the member's class's; none, with a note, for one the game or the class no longer has. */
    private static UnitDef.Style style(Unit member, String word, List<String> notes) {
        UnitDef.Style st = known(UnitDef.Style.class, word);
        if (st == null || !member.mayBe(st)) {
            notes.add(member.name + " loses the style \"" + word + "\": the game no longer has it for that class");
            return null;
        }
        return st;
    }

    /** A saved door by its word; a plain door, with a note, for one the game no longer has. */
    public static Door door(String word, List<String> notes) {
        Door d = known(Door.class, word);
        if (d == null) {
            notes.add("the door \"" + word + "\" is no longer in the game: a plain door stands for it");
            return Door.PLAIN;
        }
        return d;
    }

    private static <E extends Enum<E>> E known(Class<E> type, String word) {
        if (word == null) return null;
        for (E e : type.getEnumConstants()) if (e.name().equalsIgnoreCase(word)) return e;
        return null;
    }

    private static JsonObject obj(JsonObject o, String key) {
        return Json.has(o, key) && o.get(key).isJsonObject() ? o.getAsJsonObject(key) : new JsonObject();
    }

    /** Counts by id into a tally's list, by today's ids; an id the game no longer has is noted and dropped. */
    static void counts(JsonObject saved, String[] ids, int[] into, String what, List<String> notes) {
        List<String> all = List.of(ids);
        for (String key : saved.keySet()) {
            int at = all.indexOf(key);
            int n = Json.whole(saved.get(key), "tally " + what);
            if (at >= 0) into[at] = n;
            else if (n != 0) notes.add("the tally of the " + what + " \"" + key + "\" is dropped: the game no longer has it");
        }
    }

    private static JsonArray defNames(List<UnitDef> defs) {
        JsonArray a = new JsonArray();
        for (UnitDef d : defs) a.add(d.name);
        return a;
    }

    private static JsonArray skillNames(List<Skill> kit) {
        JsonArray a = new JsonArray();
        for (Skill s : kit) a.add(s.name);
        return a;
    }

    /** A saved bar of skills; a skill the game no longer has is dropped from it, with a note. */
    private static List<Skill> skills(RulesData data, JsonArray names, String whose, List<String> notes) {
        List<Skill> out = new ArrayList<>();
        for (JsonElement e : names) {
            Skill s = skill(data, e.getAsString(), whose, notes);
            if (s != null) out.add(s);
        }
        return List.copyOf(out);
    }

    private static Skill skill(RulesData data, String name, String whose, List<String> notes) {
        try {
            return data.skill(name);
        } catch (IllegalArgumentException e) {
            notes.add(whose + " loses the skill \"" + name + "\": the game no longer has it");
            return null;
        }
    }

    /** Kept dice by seat, as a save holds them (v4): {"3": [17, 4]}; a seat with none is left out. */
    private static JsonObject keptJson(java.util.Map<Integer, List<Integer>> kept) {
        JsonObject o = new JsonObject();
        for (java.util.Map.Entry<Integer, List<Integer>> e : kept.entrySet()) {
            if (!e.getValue().isEmpty()) o.add(Integer.toString(e.getKey()), wholes(e.getValue().stream().mapToInt(Integer::intValue).toArray()));
        }
        return o;
    }

    private static java.util.Map<Integer, List<Integer>> keptFrom(JsonObject o, int seats) {
        java.util.Map<Integer, List<Integer>> out = new java.util.TreeMap<>();
        for (String key : o.keySet()) {
            int seat = Integer.parseInt(key);
            if (seat < 0 || seat >= seats) throw new IllegalArgumentException("kept dice for seat " + seat + " of a party of " + seats);
            List<Integer> dice = new ArrayList<>();
            for (int x : Json.wholes(o.get(key), "kept")) dice.add(x);
            out.put(seat, dice);
        }
        return out;
    }

    private static JsonArray wholes(int[] xs) {
        JsonArray a = new JsonArray();
        for (int x : xs) a.add(x);
        return a;
    }
}
