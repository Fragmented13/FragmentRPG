package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;

/**
 * One run: the stages in their acts, the party growing a level at a time, a camp or an event after each win, a
 * checkpoint after each mini-boss and boss, and the end at the last boss or the last allowed loss.
 *
 * <p>Use: {@link #next} gives the stage's fight; play it; hand it back to {@link #done}. {@link #play} does all of it
 * with a player who answers at once.
 */
public final class Run {
    /** What follows a win. */
    public enum Stop { CAMP, EVENT_SPRING, EVENT_CACHE, EVENT_OTHER }

    public final Rules k;
    public final RulesData data;
    public final Rng rng;
    public final List<UnitDef> heroes, allies;
    public final List<Stage> stages;
    /** The loss with this number ends the run. */
    public final int failsAllowed;
    public final Supplies supplies;
    /** Heroes first, then allies. A level-up replaces the list. */
    public List<Unit> party;

    private int index, fails;
    private double minutes;
    private final List<Integer> lostAt = new ArrayList<>();
    private boolean over;
    private Stop lastStop;
    private Fight fight;
    // the checkpoint: the next stage, each member's share of health and Signature charge, the potions
    private int savedIndex;
    private double[] savedHealth;
    private int[] savedSig;
    private int savedPotions;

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
        savedHealth = new double[party.size()];
        savedSig = new int[party.size()];
        java.util.Arrays.fill(savedHealth, 1.0);
        savedPotions = k.POTIONS_START;
    }

    /** The stages of a run: acts of ACT_STAGES, a mini-boss at MINI_AT and a boss at BOSS_AT of each. */
    public static List<Stage> plan(Rules k) {
        List<Stage> out = new ArrayList<>();
        for (int s = 1; s <= k.ACTS * k.ACT_STAGES; s++) {
            int pos = (s - 1) % k.ACT_STAGES + 1;
            int act = (s - 1) / k.ACT_STAGES + 1;
            int level = k.ACT_LEVELS * (act - 1) + 1 + (pos - 1) / k.LEVEL_EVERY;
            Stage.Kind kind = pos == k.BOSS_AT ? Stage.Kind.BOSS : pos == k.MINI_AT ? Stage.Kind.MINI : Stage.Kind.NORMAL;
            boolean camp = true;
            for (int e : k.EVENT_AFTER) if (e == pos) camp = false;
            out.add(new Stage(s, act, pos, kind, level, camp));
        }
        return out;
    }

    /** A fresh party at a level: full health, no Signature charge. */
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
            foes.add(Unit.enemy(k, data.lead(boss ? UnitDef.Role.BOSS : UnitDef.Role.MINI), st.level, boss ? k.BOSS : k.MINIBOSS, st.act, heroes));
            n = k.ESCORTS;
        }
        for (int i = 0; i < n; i++) foes.add(Unit.enemy(k, pool.get(rng.pick(pool.size())), st.level, k.NORMAL, st.act, heroes));
        return foes;
    }

    public boolean over() {
        return over;
    }

    /** The stage about to be fought; null once the run is over. */
    public Stage stage() {
        return over ? null : stages.get(index);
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

    /** The model's estimate of the time played so far: fights, stops and level-ups. */
    public double minutes() {
        return minutes;
    }

    /** What followed the last win; null before the first. */
    public Stop lastStop() {
        return lastStop;
    }

    /** The current stage's fight. A party a level short of the stage levels up first, keeping its shares of health. */
    public Fight next(FightLog log) {
        if (over) throw new IllegalStateException("the run is over");
        if (fight != null) throw new IllegalStateException("the last fight has not been handed back to done()");
        Stage st = stages.get(index);
        if (party.get(0).level != st.level) {
            List<Unit> grown = party(k, heroes, allies, st.level);
            for (int i = 0; i < grown.size(); i++) grown.get(i).carry(party.get(i));
            party = grown;
            minutes += k.MIN_LEVELUP;
        }
        fight = new Fight(k, party, encounter(k, data, st, rng, heroes.size()), rng, supplies, log);
        return fight;
    }

    /**
     * Takes back a finished fight. A win: the camp or the event, the player's drinking, and after a mini-boss or a boss
     * the checkpoint. A loss: back to the checkpoint, or the end of the run.
     */
    public void done(Fight f, Player player) {
        if (f != fight || !f.over()) throw new IllegalStateException("not this run's fight, or the fight is not over");
        fight = null;
        Stage st = stages.get(index);
        minutes += f.result.minutes(k);
        if (f.result.win) {
            stop(st);
            if (player != null) player.rest(this);
            minutes += st.camp ? k.MIN_CAMP : k.MIN_EVENT;
            index++;
            if (st.kind != Stage.Kind.NORMAL) save();
            if (index >= stages.size()) over = true;
            return;
        }
        fails++;
        lostAt.add(st.stage);
        if (fails >= failsAllowed) {
            over = true;
            return;
        }
        index = savedIndex;
        party = party(k, heroes, allies, stages.get(index).level);
        for (int i = 0; i < party.size(); i++) {
            Unit p = party.get(i);
            p.hp = Math.max(1, Stats.round(p.maxHp * savedHealth[i]));
            p.sigc = savedSig[i];
        }
        supplies.potions = savedPotions;
    }

    /** One potion between fights: POTION of the member's health back. False if there is none. */
    public boolean drink(Unit member) {
        if (supplies.potions <= 0) return false;
        supplies.potions--;
        member.hp = Math.min(member.maxHp, member.hp + Stats.round(k.POTION * member.maxHp));
        return true;
    }

    /** Plays the run to its end with a player who answers at once. */
    public void play(Player player) {
        while (!over) {
            Fight f = next(null);
            f.play(player);
            done(f, player);
        }
    }

    /** A camp (the rest, and potions from the trader) or an event on the road (one draw). Anyone down gets up first. */
    private void stop(Stage st) {
        double heal = 0.0;
        if (st.camp) {
            lastStop = Stop.CAMP;
            heal = k.CAMP_HEAL;
            int now = Math.min(k.POTIONS_MAX, supplies.potions + k.POTION_BUY);
            supplies.bought += now - supplies.potions;
            supplies.potions = now;
        } else {
            double x = rng.unit();
            if (x < k.EVENT_SPRING) {
                lastStop = Stop.EVENT_SPRING;
                heal = k.EVENT_HEAL;
            } else if (x < k.EVENT_SPRING + k.EVENT_CACHE) {
                lastStop = Stop.EVENT_CACHE;
                supplies.potions = Math.min(k.POTIONS_MAX, supplies.potions + 1);
            } else {
                lastStop = Stop.EVENT_OTHER;        // gold or experience, which the model does not count
            }
        }
        for (Unit p : party) {
            if (p.hp <= 0) p.hp = Stats.round(k.GETUP * p.maxHp);
            p.hp = st.kind == Stage.Kind.BOSS ? p.maxHp : Math.min(p.maxHp, p.hp + Stats.round(heal * p.maxHp));
        }
    }

    private void save() {
        savedIndex = index;
        savedHealth = new double[party.size()];
        savedSig = new int[party.size()];
        for (int i = 0; i < party.size(); i++) {
            Unit p = party.get(i);
            savedHealth[i] = (double) p.hp / p.maxHp;
            savedSig[i] = p.sigc;
        }
        savedPotions = supplies.potions;
    }
}
