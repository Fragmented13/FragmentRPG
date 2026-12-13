package dev.fragment.rpg.rules;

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
    // the checkpoint: the next stage, the level, each member's share of health and what it carries, the supplies
    private int savedIndex, savedLevel = 1;
    private double[] savedHealth;
    private int[][] savedCarry;
    private List<List<Skill>> savedKits;
    private int savedPotions, savedFood, savedDice;
    private boolean savedBreathed;

    public Run(Rules k, RulesData data, List<UnitDef> heroes, List<UnitDef> allies, Rng rng, int failsAllowed) {
        this.k = k;
        this.data = data;
        this.heroes = List.copyOf(heroes);
        this.allies = List.copyOf(allies);
        this.rng = rng;
        this.failsAllowed = failsAllowed;
        stages = plan(k);
        party = party(k, this.heroes, this.allies, 1);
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
     * The enemies of a stage for a party with this many heroes. A normal fight draws its enemies from the pool, one draw
     * each; a mini-boss or a boss comes first with drawn enemies beside it.
     */
    public static List<Unit> encounter(Rules k, RulesData data, Stage st, Rng rng, int heroes) {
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

    /**
     * The party a level up: each member as it was (its share of health and what it carries) and each hero with the
     * skills it carried, less any an upgrade replaced, and what it learns: onto the bar while there is room, else asked.
     */
    private void grow(int to) {
        int from = level;
        level = to;
        List<Unit> grown = party(k, heroes, allies, level);
        for (int i = 0; i < grown.size(); i++) {
            Unit u = grown.get(i), old = party.get(i);
            u.carry(old);
            if (!u.hero) continue;
            List<Skill> now = u.def.kitAt(to), bar = new ArrayList<>();
            for (Skill s : old.kit) if (now.contains(s)) bar.add(s);
            for (Skill s : u.def.learned(from, to)) {
                int beside = 0;
                for (Skill b : bar) if (!b.strike) beside++;
                if (k.CARRY <= 0 || beside < k.CARRY) bar.add(s);
                else asks.add(new Learn(u, s));
            }
            u.kit = List.copyOf(bar);
        }
        party = grown;
        minutes += k.MIN_LEVELUP;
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
        List<Skill> bar = new ArrayList<>(l.member().kit);
        UnitDef.carry(bar, l.learned(), gone, k.CARRY);
        l.member().kit = List.copyOf(bar);
    }

    /** The two doors before a normal stage, drawn once (two draws); null where the stage has none. */
    public Door[] doors() {
        if (over) throw new IllegalStateException("the run is over");
        if (resting || fight != null) throw new IllegalStateException("the last stage is not finished");
        begin();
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
        if (!asks.isEmpty()) throw new IllegalStateException(asks.peek().member().name + " has a skill to let go first");
        if (two == null ? taken != Door.PLAIN : taken != two[0] && taken != two[1]) throw new IllegalArgumentException("that door is not here");
        Stage st = stages.get(index);
        if (two != null) minutes += k.MIN_DOOR;
        door = taken;
        tally.doors[door.ordinal()]++;
        List<Unit> foes = encounter(k, data, st, rng, heroes.size());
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
    private boolean dungeon(Stage st, List<Unit> foes) {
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
                if (level != nxt.level) grow(nxt.level);
                for (Unit p : party) p.rest();
                int now = Math.min(k.POTIONS_MAX, supplies.potions + k.POTION_BUY);
                supplies.bought += now - supplies.potions;
                supplies.potions = now;
                minutes += k.MIN_CAMP;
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
        if (!asks.isEmpty()) throw new IllegalStateException(asks.peek().member().name + " has a skill to let go first");
        resting = false;
        rested = false;
        if (stages.get(index - 1).kind != Stage.Kind.NORMAL) save();
    }

    /** Plays the run to its end with a player who answers at once. */
    public void play(Player player) {
        while (!over) {
            Door[] two = doors();
            settle(player);
            Fight f = enter(two == null ? Door.PLAIN : player.door(this, two[0], two[1]), null);
            f.play(player);
            done(f);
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
        for (Learn l = learning(); l != null; l = learning()) leave(player.leave(this, l));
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
        savedFood = supplies.food;
        savedDice = dice;
        savedBreathed = breathed;
    }

    /**
     * Back to the checkpoint: a fresh party at its level with what each member had there, the skills on its bar too (a
     * skill let go since is back, and is asked again). Potions bought stay counted.
     */
    private void restore() {
        index = savedIndex;
        level = savedLevel;
        party = party(k, heroes, allies, level);
        asks.clear();
        for (int i = 0; i < party.size(); i++) {
            Unit p = party.get(i);
            p.kit = savedKits.get(i);
            p.hp = savedHealth[i] > 0 ? Math.max(1, Stats.round(p.maxHp * savedHealth[i])) : 0;
            p.sigc = savedCarry[i][0];
            p.flips = savedCarry[i][1];
            p.uses = savedCarry[i][2];
            p.sides = savedCarry[i][3];
        }
        supplies.potions = savedPotions;
        supplies.food = savedFood;
        dice = savedDice;
        breathed = savedBreathed;
    }
}
