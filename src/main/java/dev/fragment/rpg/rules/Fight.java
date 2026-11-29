package dev.fragment.rpg.rules;

import java.util.ArrayList;
import java.util.List;

/**
 * One fight, played in steps: {@link #advance()} runs the round (order, upkeep, Stagger, the enemies' moves) until a
 * party member has to act or the fight is over; {@link #sip()} is that member's quick potion and {@link #act(Order)} its
 * action. Nothing here waits or draws: a listener ({@link FightLog}) hears what happened, in order. One fight belongs
 * to one thread.
 *
 * <p>Random draws, in the reference model's order: each enemy's shown move and its target as a round starts; for an
 * attack on each target the hit, then the spread and the crit, then the keyword; a new shown move after an enemy acts.
 */
public final class Fight {
    /** How a fight went. The action counts feed the simulator's minutes. */
    public static final class Result {
        public boolean win;
        public int rounds;
        /** Actions the party took, and how many of them were allies' (creatures in a party seat). */
        public int partyActions, allyActions;
        public int enemyActions;
        /** Times a party member fell. */
        public int downs;
        /** Party actions that gave the same order on the same target as that member's last turn. */
        public int repeats;

        /** The model's estimate of how long the fight takes to play. It changes no fight. */
        public double minutes(Rules k) {
            double sec = partyActions * k.SEC_PARTY_ACTION + enemyActions * k.SEC_ENEMY_ACTION;
            if (k.REPEAT != 0) sec -= repeats * (k.SEC_PARTY_ACTION - k.SEC_REPEAT);
            return sec / 60.0;
        }
    }

    private record Turn(Unit unit, boolean first) { }

    public final Rules k;
    public final List<Unit> party, foes;
    public final Rng rng;
    public final Supplies supplies;
    public final Result result = new Result();

    private final FightLog log;
    private final List<Unit> all = new ArrayList<>();
    private final Order[] last;
    private final boolean[] stood;
    private List<Turn> turns = List.of();
    private int next;
    private int round;
    private Unit waiting;
    private boolean sipped;
    private boolean over;

    /** Gives every unit its slot (the party first) and starts each one fresh. Health and Signature charge are kept. */
    public Fight(Rules k, List<Unit> party, List<Unit> foes, Rng rng, Supplies supplies, FightLog log) {
        this.k = k;
        this.party = List.copyOf(party);
        this.foes = List.copyOf(foes);
        this.rng = rng;
        this.supplies = supplies != null ? supplies : new Supplies();
        this.log = log != null ? log : FightLog.NONE;
        all.addAll(this.party);
        all.addAll(this.foes);
        int i = 0;
        for (Unit u : all) {
            u.slot = i++;
            u.reset(k);
        }
        last = new Order[this.party.size()];
        stood = new boolean[this.party.size()];
    }

    public boolean over() {
        return over;
    }

    public int round() {
        return round;
    }

    /** The party member whose order the fight is waiting for, or null. */
    public Unit waiting() {
        return waiting;
    }

    /** The order this member gave on its last turn, for a Repeat; null before its first. */
    public Order lastOrder(Unit member) {
        return member.side == Unit.PARTY && member.slot < last.length ? last[member.slot] : null;
    }

    /**
     * Plays on until a party member must act, and returns that member; or returns null, with the fight over. Calling it
     * again while a member is waiting returns the same member.
     */
    public Unit advance() {
        if (waiting != null) return waiting;
        while (!over) {
            if (next >= turns.size()) {
                if (round >= k.MAX_ROUNDS) {
                    over = true;            // out of rounds counts as lost
                    log.ended(false);
                    break;
                }
                startRound();
                continue;
            }
            Turn t = turns.get(next++);
            Unit u = t.unit();
            if (u.hp <= 0) continue;
            log.turn(u, t.first());
            if (t.first()) {
                upkeep(u);
                if (u.hp <= 0) {            // the Burn took it
                    if (u.side == Unit.PARTY) result.downs++;
                    checkEnd();
                    continue;
                }
            }
            if (u.stag) {
                u.stag = false;
                u.steady = k.STEADY_TURNS;
                log.staggered(u);
                if (u.side == Unit.ENEMIES) {       // its shown move is thrown away and it shows a new one
                    u.intents.remove(0);
                    if (u.intents.size() < u.acts()) show(u);
                }
                continue;
            }
            for (int i = 0; i < stood.length; i++) stood[i] = party.get(i).hp > 0;
            if (u.side == Unit.PARTY) {
                result.partyActions++;
                if (u.sig == null) result.allyActions++;
                waiting = u;
                sipped = false;
                return u;
            }
            result.enemyActions++;
            enemyAct(u);
            afterAction();
        }
        return null;
    }

    /**
     * The quick potion of the waiting member: before its action, at most one a turn, and it does not use the action.
     * False if there is nothing to drink or it has drunk this turn.
     */
    public boolean sip() {
        Unit u = waiting;
        if (u == null || sipped || supplies.potions <= 0) return false;
        sipped = true;
        supplies.potions--;
        u.hp = Math.min(u.maxHp, u.hp + Stats.round(k.POTION * u.maxHp));
        log.potion(u);
        return true;
    }

    /** Null if the waiting member may carry this order out, or the reason it may not. */
    public String problem(Order o) {
        Unit u = waiting;
        if (u == null) return "nobody is waiting for an order";
        if (o == null) return "no order";
        if (o.kind == Order.Kind.GUARD) return null;
        Skill s = o.skill;
        if (s == u.sig) {
            if (u.sigc < 100) return "the Signature is not charged";
        } else if (!u.kit.contains(s)) {
            return u.name + " does not know " + s.name;
        }
        if (s.cost > u.mana) return "not enough mana for " + s.name;
        Unit t = o.target;
        switch (s.target) {
            case ONE -> {
                if (t == null || t.hp <= 0 || !foes.contains(t)) return s.name + " needs an enemy that stands";
            }
            case ALLY -> {
                if (t == null || t.hp <= 0 || !party.contains(t)) return s.name + " needs a party member that stands";
            }
            default -> {
                if (t != null) return s.name + " takes no target";
            }
        }
        return null;
    }

    /** The waiting member's action. Then call {@link #advance()} again. */
    public void act(Order o) {
        String problem = problem(o);
        if (problem != null) throw new IllegalArgumentException(problem);
        Unit u = waiting;
        List<Unit> live = living(foes);
        List<Unit> allies = living(party);
        if (o.kind == Order.Kind.GUARD) {
            u.guard = true;
            u.mana = Math.min(u.maxMana, u.mana + k.GUARD_FLOW * u.flow);
            log.guard(u);
        } else {
            Skill s = o.skill;
            Unit tgt = o.target;
            log.action(u, s, tgt);
            if (s == u.sig) u.sigc = -k.SIG_PER_ACTION;
            u.mana -= s.cost;
            if (s.strike) u.mana = Math.min(u.maxMana, u.mana + k.STRIKE_FLOW * u.flow);
            switch (s.kind) {
                case ATTACK -> {
                    if (s.target == Skill.Target.ALL) {
                        for (Unit f : live) strike(u, f, s);
                    } else {
                        strike(u, tgt, s);
                    }
                }
                case HEAL, REVIVE -> {
                    int amt = Stats.round(u.magic * s.mult);
                    if (s.kind == Skill.Kind.REVIVE) {
                        for (Unit p : party) {
                            if (p.hp <= 0) {
                                p.hp = Stats.round(k.REVIVE_HP * p.maxHp);
                                log.stoodUp(p);
                            }
                        }
                        allies = living(party);
                    }
                    if (s.target == Skill.Target.ALLIES) {
                        for (Unit p : allies) p.hp = Math.min(p.maxHp, p.hp + amt);
                    } else {
                        tgt.hp = Math.min(tgt.maxHp, tgt.hp + amt);
                    }
                    log.heal(u, s, amt);
                }
                case SHIELD -> {
                    tgt.shield = Math.max(tgt.shield, u.magic * s.mult);
                    tgt.shieldT = s.turns;
                    log.shield(u, s, tgt);
                }
                case BULWARK -> {
                    u.shield = Math.max(u.shield, s.mult * u.maxHp);
                    u.shieldT = s.turns;
                    log.used(u, s);
                }
                case COVER, BASTION -> {
                    for (Unit p : allies) {
                        p.cover = s.mult;
                        p.coverT = s.turns;
                    }
                    log.used(u, s);
                }
                case RALLY -> {
                    for (Unit p : allies) p.rally = s.turns;
                    log.used(u, s);
                }
                case TAUNT -> { }
            }
            if (s.kind == Skill.Kind.TAUNT || s.kind == Skill.Kind.BASTION) {
                u.taunt = Math.max(u.taunt, s.turns);
                for (Unit f : live) {               // every shown single-target move turns onto the taunter
                    for (Intent it : f.intents) {
                        if (it.skill.kind == Skill.Kind.ATTACK && it.skill.target == Skill.Target.ONE && it.target != u) {
                            it.target = u;
                            log.shows(f, it);
                        }
                    }
                }
                if (s.kind == Skill.Kind.TAUNT) log.used(u, s);
            }
        }
        u.sigc = Math.min(100, u.sigc + k.SIG_PER_ACTION);
        if (o.same(last[u.slot])) result.repeats++;
        last[u.slot] = o;
        waiting = null;
        afterAction();
    }

    /** Plays the whole fight with a player who answers at once. */
    public Result play(Player player) {
        for (Unit u = advance(); u != null; u = advance()) {
            if (player.sip(this, u)) sip();
            act(player.order(this, u));
        }
        return result;
    }

    /** Who acts in a round that starts now, first to last: by Speed, a Chilled unit counting 70% of its own. */
    public List<Unit> order() {
        List<Unit> order = living(all);
        boolean opening = round <= 1;
        order.sort((a, b) -> {
            double ka = -(a.speed * (a.chill > 0 ? k.CHILL_SPEED : 1.0) + (opening ? a.init : 0.0));
            double kb = -(b.speed * (b.chill > 0 ? k.CHILL_SPEED : 1.0) + (opening ? b.init : 0.0));
            if (ka < kb) return -1;
            if (ka > kb) return 1;
            if (a.side != b.side) return a.side - b.side;       // ties go to the party, then to the earlier seat
            return a.slot - b.slot;
        });
        return order;
    }

    private void startRound() {
        round++;
        result.rounds = round;
        log.round(round);
        for (Unit e : foes) {
            while (e.hp > 0 && e.intents.size() < e.acts()) show(e);
        }
        List<Unit> order = order();
        List<Turn> t = new ArrayList<>(order.size() + 1);
        for (Unit u : order) t.add(new Turn(u, true));
        for (Unit u : order) if (u.acts() > 1) t.add(new Turn(u, false));     // a second action, at the end, with no upkeep
        turns = t;
        next = 0;
    }

    private void upkeep(Unit u) {
        u.mana = Math.min(u.maxMana, u.mana + u.flow);
        u.guard = false;
        if (u.burnT > 0) {
            int dmg = Math.max(1, Stats.round(u.burnD));
            u.hp = Math.max(0, u.hp - dmg);
            u.burnT--;
            log.burn(u, dmg);
            if (u.hp <= 0) log.fell(u);
        }
        if (u.chill > 0) u.chill--;
        if (u.buffet > 0) u.buffet--;
        if (u.rally > 0) u.rally--;
        if (u.coverT > 0) u.coverT--;
        if (u.taunt > 0) u.taunt--;
        if (u.steady > 0) u.steady--;
        if (u.shieldT > 0) {
            u.shieldT--;
            if (u.shieldT == 0) u.shield = 0.0;
        }
    }

    /** One attack on one target. Draws in order: hit; then spread and crit; then the keyword, if any. */
    private void strike(Unit att, Unit tgt, Skill s) {
        if (rng.unit() >= Stats.hitChance(k, att, tgt)) {
            log.miss(att, s, tgt);
            return;
        }
        double raw = Stats.baseDamage(k, att, tgt, s) * (1.0 - k.VARIANCE + 2.0 * k.VARIANCE * rng.unit());
        boolean crit = rng.unit() < att.crit;
        if (crit) raw *= att.critPow;
        int dmg = Math.max(1, Stats.round(raw));
        double soak = Math.min(tgt.shield, dmg);        // a shield soaks damage before health
        tgt.shield -= soak;
        tgt.hp = Math.max(0, tgt.hp - Stats.round(dmg - soak));
        tgt.sigc = Math.min(100, tgt.sigc + k.SIG_PER_HIT);
        log.hit(att, s, tgt, dmg, soak, crit);
        if (tgt.hp <= 0) log.fell(tgt);
        if (s.kw != null && tgt.hp > 0 && rng.unit() < Stats.kwChance(k, att, tgt, s)) {
            boolean applied = true;
            switch (s.kw) {         // applied again, a keyword takes the longer time and the stronger Burn
                case BURN -> {
                    tgt.burnT = Math.max(tgt.burnT, s.turns);
                    tgt.burnD = Math.max(tgt.burnD, k.BURN_MULT * att.magic * att.out);
                }
                case CHILL -> tgt.chill = Math.max(tgt.chill, s.turns);
                case BUFFET -> tgt.buffet = Math.max(tgt.buffet, s.turns);
                case STAGGER -> {
                    if (tgt.steady == 0) tgt.stag = true;
                    else applied = false;
                }
            }
            log.keyword(tgt, s.kw, applied);
        }
    }

    private void enemyAct(Unit e) {
        Intent it = e.intents.remove(0);
        Skill s = it.skill;
        switch (s.kind) {
            case ATTACK -> {
                if (s.target == Skill.Target.ALL) {
                    log.action(e, s, null);
                    for (Unit p : living(party)) strike(e, p, s);
                } else {
                    Unit tgt = it.target;
                    Unit taunter = null;
                    for (Unit p : party) {
                        if (p.hp > 0 && p.taunt > 0) {
                            taunter = p;
                            break;
                        }
                    }
                    if (taunter != null) tgt = taunter;
                    else if (tgt == null || tgt.hp <= 0) tgt = Intent.pickTarget(e, s, party, rng);     // chosen again
                    if (tgt != null) {
                        log.action(e, s, tgt);
                        strike(e, tgt, s);
                    }
                }
            }
            case HEAL -> {
                Unit f = weakest(living(foes));
                log.action(e, s, f);
                f.hp = Math.min(f.maxHp, f.hp + Stats.round(e.magic * s.mult));
                log.enemyHeal(e, s, f);
            }
            case RALLY -> {
                log.action(e, s, null);
                for (Unit f : foes) if (f.hp > 0) f.rally = s.turns;
                log.used(e, s);
            }
            default -> { }
        }
        if (e.intents.size() < e.acts()) show(e);
    }

    /** The enemy chooses its next move and shows it. */
    private void show(Unit e) {
        Intent it = Intent.choose(k, e, party, foes, rng);
        e.intents.add(it);
        log.shows(e, it);
    }

    private void afterAction() {
        for (int i = 0; i < stood.length; i++) if (stood[i] && party.get(i).hp <= 0) result.downs++;
        checkEnd();
    }

    /** The fight ends the moment one side has nobody standing. */
    private void checkEnd() {
        if (!anyAlive(foes)) {
            result.win = true;
            over = true;
        } else if (!anyAlive(party)) {
            over = true;
        }
        if (over) log.ended(result.win);
    }

    private static boolean anyAlive(List<Unit> units) {
        for (Unit u : units) if (u.hp > 0) return true;
        return false;
    }

    /** Those of the list still standing, in the list's order. */
    public static List<Unit> living(List<Unit> units) {
        List<Unit> out = new ArrayList<>(units.size());
        for (Unit u : units) if (u.hp > 0) out.add(u);
        return out;
    }

    /** The one with the lowest share of health; the earlier in the list on a tie. Null for an empty list. */
    public static Unit weakest(List<Unit> units) {
        Unit best = null;
        double low = 0.0;
        for (Unit u : units) {
            double share = (double) u.hp / u.maxHp;
            if (best == null || share < low) {
                best = u;
                low = share;
            }
        }
        return best;
    }
}
