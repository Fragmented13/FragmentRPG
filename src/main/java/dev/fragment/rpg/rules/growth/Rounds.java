package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricks;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * A fight as growth plays it, from its first round to its end: the twin of the model's {@code fight}, {@code act} and
 * {@code enemy_act} with GROWTH on. It is straight code, as the model is: where the party must decide something it calls
 * {@link Asks} and has the answer when the call returns. (Without growth {@link Fight} steps through a fight as it always
 * has, and nothing here is made.)
 */
public final class Rounds {
    /** The fight in hand, as growth keeps it. */
    public final Field field;
    private final Fight fight;
    private final Rules k;
    private final RulesData data;
    private final Rng rng;
    private final FightLog log;
    private final Fight.Result res;
    private final List<Unit> party, foes;
    /** What each member did last, for a Repeat. */
    private final Key[] last;
    private int round;
    private boolean over;

    /** What a member did: the kind (null: only something quick, which ended the fight), the move's name, the first target's slot. */
    private record Key(Order.Kind kind, String skill, int slot) { }

    private record Turn(Unit unit, boolean first) { }

    /** Every unit has its slot, its sides and a fresh start; the order is not rolled yet. */
    public Rounds(Fight fight, List<Unit> foes, Rng rng, FightLog log, Asks asks) {
        this.fight = fight;
        k = fight.k;
        data = fight.data;
        party = fight.party;
        this.foes = foes;
        this.rng = rng;
        this.log = log;
        res = fight.result;
        last = new Key[party.size()];
        field = new Field(fight, party, foes, rng, log);
        field.asks = asks;
        field.rounds = this;
        for (Unit u : party) {
            if (Dice.sings(u)) throw new IllegalArgumentException("the " + u.name + " has no growth: a fight with one is played with GROWTH 0");
            joins(u);
        }
        for (Unit u : foes) joins(u);
        Turns.fightStarts(field);
    }

    private void joins(Unit u) {
        Hooks.joins(u, field);
    }

    public int round() {
        return round;
    }

    public boolean over() {
        return over;
    }

    /** Plays the fight to its end. */
    public void play() {
        while (!over && round < k.MAX_ROUNDS) playRound();
        if (over) return;
        over = true;                            // out of rounds counts as lost
        log.ended(false);
    }

    private void playRound() {
        round++;
        res.rounds = round;
        field.round++;
        log.round(round);
        for (Unit p : party) {
            p.stepped = p.followed = p.paid = p.vigiled = false;
            p.stepsRound = 0;
        }
        if (k.FOES != 0 && Tricks.roundStarts(fight.ring())) {      // (FOES) the giant that was freed stands with the band
            theFallen();
            if (!Bodies.any(foes)) {
                res.win = over = true;
                log.ended(true);
                return;
            }
        }
        if (round == 1 && k.things()) Gear.starts(field);
        for (Unit e : foes) while (e.hp > 0 && e.intents.size() < e.acts()) show(e);
        Turns.roundStarts(field);
        if (k.things()) Gear.rounds(field);
        if (round == 1) {
            Turns.opens(field);
            theFallen();
            if (!Bodies.any(foes)) {
                ends();
                return;
            }
        }
        List<Unit> order = fight.orderOf(round);
        ArrayDeque<Turn> turns = new ArrayDeque<>();
        for (Unit u : order) turns.add(new Turn(u, true));
        for (Unit u : order) if (u.acts() > 1) turns.add(new Turn(u, false));     // a second action, at the end, with no upkeep
        while (!turns.isEmpty() && !over) {
            Turn t = turns.poll();
            Unit u = t.unit();
            if (u.hp <= 0) continue;
            if (t.first() && Turns.late(u, field)) {            // nailed to the end of the order since the round began
                List<Turn> his = new ArrayList<>();
                his.add(t);
                for (Turn x : turns) if (x.unit() == u) his.add(x);
                turns.removeIf(x -> x.unit() == u);
                turns.addAll(his);
                continue;
            }
            log.turn(u, t.first());
            if (t.first() && !begins(u)) continue;
            turn(u);
        }
    }

    /** A unit's turn starts: its upkeep, and what waits for that (ground, casts laid before, beasts). Does it stand, and the fight go on? */
    private boolean begins(Unit u) {
        if (k.FOES != 0) Tricks.turnStarts(u);      // (FOES) spores under a member, food for Hedera, a giant that straightens up
        upkeep(u);
        boolean[] stood = standing(u);
        Turns.turnStarts(u, field);
        theFallen();
        fell(stood, u);
        if (u.hp > 0 && !Bodies.any(foes)) {
            ends();
            return false;
        }
        if (u.hp > 0) return true;
        if (k.FOES != 0) Tricks.flowsAgain(u);
        if (u.side == Unit.PARTY) {             // the Burn took it
            res.downs++;
            log.fell(u);
        }
        theFallen();
        ends();
        return false;
    }

    /** Who of the party stands now; but for this one, whose fall is told apart. */
    private boolean[] standing(Unit but) {
        boolean[] out = new boolean[party.size()];
        for (int i = 0; i < out.length; i++) out[i] = party.get(i).hp > 0 && party.get(i) != but;
        return out;
    }

    /** Those of the party who stood and stand no more. */
    private void fell(boolean[] stood, Unit but) {
        for (int i = 0; i < stood.length; i++) {
            Unit p = party.get(i);
            if (!stood[i] || p.hp > 0 || p == but) continue;
            res.downs++;
            res.fell[p.stands() == UnitDef.Rank.FRONT ? 0 : 1]++;
            log.fell(p);
        }
    }

    private void turn(Unit u) {
        field.turn++;
        if (u.skip > 0) {                       // no action, and a blow does not free it
            u.skip--;
            res.cowering++;
            log.skips(u);
            return;
        }
        if (u.cower > 0) {                      // it cowers: no action, and the move it showed waits
            u.cower--;
            res.cowering++;
            log.cowers(u);
            return;
        }
        if (k.things() && u.side == Unit.PARTY && Gear.rests(u, round, field)) {        // (THINGS) its turn passes, and what counts turns counts it
            Turns.turnEnds(u, field);
            if (k.FOES != 0) Tricks.turnEnds(u);
            return;
        }
        boolean[] stood = standing(null);
        if (u.side == Unit.PARTY) {
            if (u.style == UnitDef.Style.SEER) place(u);
            memberTurn(u);
        } else {
            res.enemyActions++;
            enemyAct(u);
            field.whole();
        }
        theFallen();
        fell(stood, null);
        ends();
        if (u.side == Unit.PARTY && !over) field.asks.pause();
    }

    /** The fight ends the moment one side has nobody standing. */
    private void ends() {
        if (over) return;
        if (!Bodies.any(foes)) {
            res.win = over = true;
            for (Unit p : party) if (p.mayBe(UnitDef.Style.BERSERKER) && p.lowest < 0.5) res.deeds.add(UnitDef.Style.BERSERKER);
        } else if (!Bodies.any(party)) {
            over = true;
        }
        if (over) log.ended(res.win);
    }

    /** What a unit's turn begins with: its mana, its Burn's bite, everything a turn less. */
    void upkeep(Unit u) {
        if (u.affix == Unit.Affix.REGENERATING && u.unhurt && u.hp > 0 && u.hp < u.maxHp) {
            u.hp = Math.min(u.maxHp, u.hp + Stats.round(k.REGEN * u.maxHp));
            log.regenerates(u);
        }
        u.unhurt = true;
        int was = u.hp;
        Turns.upkeepBefore(u, field);
        u.mana = Math.min(u.maxMana, u.mana + u.flow);
        u.guard = false;
        if (u.burnT > 0) {
            int dmg = Math.max(1, Stats.round(u.burnD));
            u.hp = Math.max(0, u.hp - dmg);
            u.burnT--;
            log.burn(u, dmg);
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
        if (u.chantLeft > 0) u.chantLeft--;
        if (u.dazzle > 0) u.dazzle--;
        if (u.quarry > 0) u.quarry--;
        if (u.hp < was) {
            u.unhurt = false;
            u.cower = 0;
        }
    }

    /** The Seer's turn starts with a kept die of SEER_LOW or less: she places it on the next roll of the enemy whose shown attack would hurt most. */
    private void place(Unit u) {
        if (u.kept == null || u.kept.isEmpty() || Collections.min(u.kept) > Param.param(k, u, "SEER_LOW")) return;
        Unit worst = null;
        double most = 0.0;
        for (Unit e : foes) {
            Intent it = e.hp > 0 && e.fate == 0 && !e.intents.isEmpty() ? e.intents.get(0) : null;
            if (it == null || it.skill.kind != Skill.Kind.ATTACK || it.target == null || it.target.hp <= 0) continue;
            double x = Dice.expect(k, e, it.target, it.skill, false);
            if (worst == null || x > most || (x == most && e.slot < worst.slot)) {
                worst = e;
                most = x;
            }
        }
        if (worst == null) return;
        int low = Collections.min(u.kept);
        u.kept.remove(Integer.valueOf(low));
        worst.fate = low;
        res.placed++;
        log.placed(u, low, worst, worst.intents.get(0));
    }

    // ---- a member's turn

    /** May this member declare an Onrush as its turn starts? */
    private boolean canOnrush(Unit u) {
        return u.classPower == UnitDef.Power.ONRUSH && u.uses > 0 && Param.param(k, u, "ONRUSH") != 0 && u.numb == 0 && u.hp > 0 && Bodies.any(foes);
    }

    private void memberTurn(Unit u) {
        int more = 0;                           // the turn's actions still to come after the one in hand
        boolean declared = canOnrush(u) && field.asks.onrush(u), again = false;
        if (declared) {
            u.uses--;
            u.surged = true;
            res.powers[UnitDef.Power.ONRUSH.ordinal()]++;
            if (Param.param(k, u, "ONRUSH_SIDE") != 0) u.sides = Math.min(u.sidesMax, u.sides + 1);
            log.power(u, UnitDef.Power.ONRUSH);
            more = 1;
        }
        if (k.things()) more += Gear.rushes(u, round, field);
        while (true) {
            int felled = u.notes.felled;
            res.partyActions++;
            if (u.sig == null) res.allyActions++;
            Key key = act(u, again);
            if (k.FOES != 0) Tricks.moved(u, key.kind == Order.Kind.GUARD);         // (FOES) whoever is under the ground felt that, unless it was a guard
            if (key.kind == Order.Kind.GUARD) res.guards++;
            else if (key.kind == Order.Kind.POWER) res.powerActions++;
            else if (Skill.STRIKE.equals(key.skill)) res.strikes++;
            else if (u.sig != null && u.sig.name.equals(key.skill)) res.signatures++;
            else res.skills++;
            if (key.equals(last[u.slot])) res.repeats++;
            last[u.slot] = key;
            field.whole();
            if (declared && u.hero && u.grown != null) more += Turns.moreActions(u, felled, field);
            theFallen();
            if (more <= 0 || u.hp <= 0 || !Bodies.any(foes)) break;
            more--;
            again = true;
        }
        if (u.numb > 0) u.numb--;
        if (u.hero && u.grown != null && u.hp > 0) Turns.turnEnds(u, field);
        if (k.FOES != 0) Tricks.turnEnds(u);        // (FOES) mana flows again, one pulled forward steps back, a fire jumps
    }

    /** A member takes its action out of its turn, n times, with a quick action before the first (LAST_STRAW; (THINGS) or, without sip, with none). */
    void actNow(Unit p, int n, boolean sip) {
        p.notes.strawNow = true;
        int felled = p.notes.felled;
        p.notes.rushing = Grown.own(p, Own.LAST_RUSH) != 0;
        for (int i = 0; i < n && p.hp > 0 && Bodies.any(p.opp); ) {
            field.turn++;
            Key key = act(p, i > 0 || !sip);
            if (k.FOES != 0) Tricks.moved(p, key.kind == Order.Kind.GUARD);         // (FOES)
            i++;
            if (!p.notes.rushing) continue;
            n += Turns.moreActions(p, felled, field);
            felled = p.notes.felled;
        }
        p.notes.strawNow = p.notes.rushing = false;
    }

    /** One action of a party member, with something quick before it. again: a second action of the turn, which has nothing quick of its own. */
    private Key act(Unit u, boolean again) {
        boolean quick = !again;
        while (true) {
            Asks.Act a = field.asks.act(u, quick);
            switch (a.kind()) {
                case SIP -> sip(u);
                case BOTTLE -> bottle(u, a.bottle(), a.at());
                case POWER -> power(u);
                case QUICK -> quick(u, a.order());
                case ORDER -> {
                    Key key = carryOut(u, a.order(), quick);
                    u.sigc = Math.min(100, u.sigc + k.SIG_PER_ACTION);
                    return key;
                }
            }
            quick = false;
            if (u.hp <= 0 || !Bodies.any(foes)) return new Key(null, null, -1);
        }
    }

    private void sip(Unit u) {
        fight.supplies.potions--;
        if (k.things() && u.hero && u.grown != null) {
            Gear.sip(u, field);
            return;
        }
        u.hp = Math.min(u.top(), u.hp + Stats.round(k.POTION * u.maxHp));
        log.potion(u);
    }

    /** (THINGS) A bottle of the belt is opened. at: an enemy of the rank it is thrown at; the fallen it is for; else null. */
    private void bottle(Unit u, Treasure.Item x, Unit at) {
        if (x.potion) sip(u);
        else Gear.open(u, x, x.aim == Treasure.Aim.ROW ? at.stands() : null, x.aim == Treasure.Aim.FALLEN ? at : null, field);
    }

    /** The quick class powers: the Tank's Grit, the Mage's Draw Deep. */
    private void power(Unit u) {
        if (u.classPower == UnitDef.Power.GRIT && Param.param(k, u, "GRIT_FREE") != 0 && !u.gritFree && u.hp < u.maxHp / 3.0) u.gritFree = true;
        else u.uses--;
        if (u.classPower == UnitDef.Power.GRIT) u.hp = Math.min(u.top(), u.hp + Stats.round(Param.param(k, u, "GRIT") * u.maxHp));
        else u.mana = Math.min(u.maxMana, u.mana + Param.param(k, u, "DRAW") * u.maxMana);
        res.powers[u.classPower.ordinal()]++;
        log.power(u, u.classPower);
        Band.powered(u, field);
    }

    /** Whom an order is about: the bodies of a move on several (null: a move on one or on nobody), and the one it points at. */
    private record Aim(List<Unit> group, Unit one) {
        int slot() {
            return group != null ? group.get(0).slot : one != null ? one.slot : -1;
        }
    }

    private Aim aim(Unit u, Skill s, Unit pointed) {
        if (s.kind == Skill.Kind.ATTACK) return s.target == Skill.Target.ALL ? new Aim(fight.area(u, s, pointed), null) : new Aim(null, pointed);
        if (s instanceof Move m && pointed != null && (m.ground != null || m.stance == Words.Stance.VEIL)) {       // a rank: of either side, or of the band
            List<Unit> in = Dice.living(pointed.team);
            in.removeIf(x -> x.stands() != pointed.stands());
            return new Aim(in, null);
        }
        return new Aim(null, s.target == Skill.Target.ALLIES || s.target == Skill.Target.SELF ? null : pointed);
    }

    /** Something quick before the action: a stolen move, a quick Daybreak, a thrown potion, a move with a quick use left. */
    void quick(Unit u, Order o) {
        if (o.kind == Order.Kind.POWER) {
            daybreak(u);
            return;
        }
        Aim a = aim(u, o.skill, o.target);
        if (o.skill == u.notes.loot) Band.useLoot(u, u.notes.loot, a.group, a.one, field);
        else if (o.skill.name.equals(Band.POTION)) Band.throwPotion(u, o.target, field);
        else Band.quick(u, (Move) o.skill, a.group, a.one, field);
    }

    /** The Healer's Daybreak: one use of it, read against every enemy that stands. The first of them. */
    private Unit daybreak(Unit u) {
        List<Unit> live = Dice.living(foes);
        u.uses--;
        u.dawned = true;
        res.powers[UnitDef.Power.DAYBREAK.ordinal()]++;
        log.power(u, UnitDef.Power.DAYBREAK);
        Band.daybreak(u, live, field);
        return live.get(0);
    }

    private Key carryOut(Unit u, Order o, boolean quickLeft) {
        if (o.kind == Order.Kind.GUARD) {
            u.guard = true;
            u.guardSided = false;
            u.mana = Math.min(u.maxMana, u.mana + k.GUARD_FLOW * u.flow);
            log.guard(u);
            if (u.hero && u.grown != null) {
                Band.outOfStep(u);
                Rows.event(u, Words.When.GUARD, new Blow(u, null, null, null), field);
            }
            return new Key(o.kind, null, -1);
        }
        if (o.kind == Order.Kind.POWER) {
            return new Key(o.kind, data.daybreak().name, daybreak(u).slot);
        }
        Aim a = aim(u, o.skill, o.target);
        if (u.hero && u.grown != null) {
            Move m = (Move) o.skill;
            boolean steady = o.steady && quickLeft && m.later == 0 && u.classPower == UnitDef.Power.STEADY && u.uses > 0;
            Band.play(u, m, a.group, a.one, steady, field);
        } else {
            ally(u, o.skill, a);
        }
        return new Key(o.kind, o.skill.name, a.slot());
    }

    /** A creature in a party seat acts: today's moves, as they are. */
    private void ally(Unit u, Skill s, Aim a) {
        List<Unit> allies = Dice.living(party);
        if (s == u.sig) u.sigc = -k.SIG_PER_ACTION;
        u.mana -= Dice.costOf(k, u, s);
        if (s.strike) u.mana = Math.min(u.maxMana, u.mana + k.STRIKE_FLOW * u.flow * Param.ustat(u, "flow", 1.0) * k.STRIKE_FLOW_BY.get(u.name, 1.0));
        log.action(u, s, a.one);
        double mult = Param.sparam(u, s, "mult");
        int turns = (int) Param.sparam(u, s, "turns");
        switch (s.kind) {
            case ATTACK -> {
                List<Unit> tg = a.group;
                if (tg == null) {
                    tg = new ArrayList<>(List.of(a.one));
                    if (s.area == Skill.Area.LINE) tg.addAll(Dice.behind(a.one));
                }
                Attack.attack(field, u, tg, s, false, null);
            }
            case HEAL, REVIVE -> {
                int amt = Stats.round(u.magic * mult * Harm.mendMore(u));
                if (s.kind == Skill.Kind.REVIVE) {
                    for (Unit p : party) {
                        if (p.hp > 0) continue;
                        p.stand(Stats.round(k.REVIVE_HP * p.maxHp));
                        Harm.up(p);
                        log.stoodUp(p);
                    }
                    allies = Dice.living(party);
                }
                for (Unit p : s.target == Skill.Target.ALLIES ? allies : List.of(a.one)) {
                    Harm.mend(field, u, p, amt, s.overheal);
                    if (s.cleanse.contains("burn")) p.burnT = 0;
                    if (s.cleanse.contains("chill")) p.chill = 0;
                }
                log.heal(u, s, amt);
            }
            case SHIELD -> {
                a.one.shield = Math.max(a.one.shield, u.magic * mult * Harm.shieldMore(u));
                a.one.shieldT = turns;
                log.shield(u, s, a.one);
            }
            case BULWARK -> {
                u.shield = Math.max(u.shield, mult * u.maxHp * Harm.shieldMore(u));
                u.shieldT = turns;
                log.used(u, s);
            }
            case COVER, BASTION -> {
                for (Unit p : allies) {
                    p.cover = mult;
                    p.coverT = turns;
                }
                log.used(u, s);
            }
            case RALLY -> {
                for (Unit p : allies) p.rally = turns;
                log.used(u, s);
            }
            case TAUNT -> { }
            default -> throw new IllegalArgumentException("no creature has a move like " + s.name);
        }
        if (s.kind != Skill.Kind.TAUNT && s.kind != Skill.Kind.BASTION) return;
        u.taunt = Math.max(u.taunt, (int) (turns + Param.ustat(u, "taunt", 0)));
        for (Unit e : foes) {                   // every shown move at one turns onto the taunter
            if (e.hp > 0) for (Intent it : e.intents) {
                if (it.skill.kind != Skill.Kind.ATTACK || it.skill.target != Skill.Target.ONE || it.target == u) continue;
                it.target = u;
                log.shows(e, it);
            }
        }
        if (s.kind == Skill.Kind.TAUNT) log.used(u, s);
    }

    // ---- the enemies

    /** The enemy chooses its next move and shows it. */
    private void show(Unit e) {
        Intent it = Intent.choose(k, data, e, party, foes, rng);
        if (it.told) res.omens++;
        e.intents.add(it);
        log.shows(e, it);
    }

    void enemyAct(Unit e) {
        if (Turns.holdsBack(e, field)) return;          // shot by who keeps watch, shut in ice, or walking back to its rank
        if (k.FOES != 0 && Tricks.held(e)) return;      // (FOES) its pick is stuck: the action is lost, the shown move waits
        Intent it = e.intents.remove(0);
        Skill s = it.skill;
        boolean gone = false;
        if (it.told && it.broken) {             // a broken told blow does nothing
            gone = true;
            res.omenFizzles++;
            log.omenFizzles(e, it);
        } else if (it.told && it.wind > 1) {    // still winding: it waits a turn more
            gone = true;
            it.wind--;
            e.intents.add(0, it);
            log.windsUp(e, it);
        } else if (it.told) {
            res.omenLanded++;
        }
        gone |= Turns.comesToNothing(e, s, gone, field);
        Unit at = it.target;
        if (!gone && k.FOES != 0) {             // (FOES) what its trick makes of the move; null: done, or come to nothing
            Tricks.Turn t = Tricks.begins(e, s, at, rng);
            gone = t == null;
            if (t != null) {
                s = t.skill();
                at = t.at();
            }
        }
        if (!gone) {
            makes(e, at, s);
            if (k.FOES != 0 && s.kind == Skill.Kind.ATTACK) Tricks.ends(e, s);      // (FOES) what its trick does with how the blow was read
        }
        e.topcut = -1;                          // a Topple's cut lasts one move
        Turns.acted(e, field);
        if (k.FOES != 0) Tricks.acted(e, s);
        if (e.leftUs) return;                   // (FOES) gone, not fallen: it shows nothing more
        if (e.intents.size() < e.acts()) show(e);
    }

    private void makes(Unit e, Unit at, Skill s) {
        switch (s.kind) {
            case CHANT -> {                     // her side adds a d4 until her next turn; a Stagger cancels it
                if (e.stag) {
                    e.stag = false;
                    e.steady = k.STEADY_TURNS;
                    res.chantsCut++;
                    log.chantCut(e, s);
                } else {
                    e.chantLeft = 1;
                    res.chants++;
                    log.chants(e, s);
                }
            }
            case ATTACK -> {
                if (s.target == Skill.Target.ALL) {
                    List<Unit> tg = Dice.areas(k, e, s, party).get(0);
                    if (!tg.isEmpty()) Turns.enemyBlow(e, tg, s, field);
                    return;
                }
                Unit t = at, taunter = null;
                boolean foggy = k.things() && Gear.fog(e);
                for (Unit p : party) if (taunter == null && p.hp > 0 && p.taunt > 0 && (!foggy || Dice.inFront(p))) taunter = p;
                if (taunter != null) {
                    t = taunter;
                } else if (e.goadN > 0 && e.goadBy != null && e.goadBy.hp > 0 && Dice.cands(k, e, s, party).contains(e.goadBy)) {
                    t = e.goadBy;               // a goad: its next attack goes at him
                    e.goadN--;
                } else if (t == null || t.hp <= 0 || !Dice.cands(k, e, s, party).contains(t)) {
                    t = Intent.pickTarget(k, e, s, party, rng, true);         // chosen again
                }
                if (t != null) e.aimed = t;
                if (t != null) Turns.enemyBlow(e, k.FOES != 0 ? Tricks.along(e, s, t) : List.of(t), s, field);        // (FOES) down a line, the one behind too
            }
            case HEAL -> {
                Unit f = Dice.weakest(Dice.living(foes));
                log.action(e, s, f);
                f.hp = Math.min(f.maxHp, f.hp + Stats.round(e.magic * Param.sparam(e, s, "mult")));
                log.enemyHeal(e, s, f);
            }
            case RALLY -> {
                log.action(e, s, null);
                for (Unit f : foes) if (f.hp > 0) f.rally = (int) Param.sparam(e, s, "turns");
                log.used(e, s);
            }
            default -> { }
        }
    }

    /** What an elite leaves as it falls: a vengeful one hits whoever killed it, a splitting one leaves two. */
    void theFallen() {
        if (k.FOES != 0) Tricks.settle(fight.ring());       // (FOES) who is brought low changes first; then what each fall does
        for (Unit dead : new ArrayList<>(foes)) {
            if (dead.hp > 0 || dead.gone) continue;
            dead.gone = true;
            log.fell(dead);
            if (k.FOES != 0) Tricks.fell(dead);
            if (dead.affix == Unit.Affix.VENGEFUL && dead.killer != null && dead.killer.hp > 0) {
                int dmg = Math.max(1, Stats.round(k.VENGE * dead.power));
                Unit by = dead.killer;
                Harm.lower(by, dmg, null, field);
                Harm.fallen(by, null, field, null);
                log.vengeance(dead, by, dmg);
            } else if (dead.affix == Unit.Affix.SPLITTING) {
                List<Unit> left = new ArrayList<>(2);
                for (int i = 0; i < 2 && (k.FOES == 0 || Tricks.roomLeft(fight.ring())); i++) {
                    Unit c = Unit.split(k, dead);
                    left.add(c);
                    c.team = foes;
                    c.opp = party;
                    c.slot = party.size() + foes.size();
                    joins(c);
                    foes.add(c);
                }
                log.split(dead, left);
            }
        }
    }

    // ---- what a member may do

    /** Null if the member may carry this order out as its action, or the reason it may not. */
    public String problem(Unit u, Order o) {
        if (o.kind == Order.Kind.GUARD) return null;
        if (o.kind == Order.Kind.POWER) {
            if (u.numb > 0) return u.name + " is numb: a Strike or a Guard";
            if (u.classPower != UnitDef.Power.DAYBREAK || k.DAYBREAK <= 0 || data.daybreak() == null) return u.name + " has no power that is an action";
            return u.uses <= 0 ? "no use of " + u.classPower.label + " is left until the next camp" : null;
        }
        Skill s = o.skill;
        if (u.numb > 0 && !s.strike) return u.name + " is numb: a Strike or a Guard";
        if (s == u.sig) {
            if (u.sigc < 100) return "the Signature is not charged";
        } else if (!u.kit.contains(s)) {
            return u.name + " does not know " + s.label();
        }
        if (s instanceof Move m) {
            if (m.quick >= 99) return s.label() + " is a quick action";
            if (m.strike && u.notes.empty) return m.called() + " is not loaded: any other move loads it";        // (THINGS)
            if (m.coil != 0) for (Thing th : u.things) if (th.kind == Thing.Kind.COIL) return "the last " + s.label() + " still waits to fall";
        }
        String cost = costs(u, s);
        return cost != null ? cost : aims(u, s, o.target);
    }

    private String costs(Unit u, Skill s) {
        double c = Dice.costOf(k, u, s);
        return c > u.mana && Band.bloodPrice(u, c) < 0 ? "not enough mana for " + s.label() : null;
    }

    /** May this move be aimed so? */
    private String aims(Unit u, Skill s, Unit t) {
        String what = s.label();
        if (s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ALL) {
            if (t == null) return null;
            if (t.hp <= 0 || !foes.contains(t)) return what + " needs an enemy that stands, or no target";
            for (List<Unit> a : Dice.areas(k, u, s, foes)) if (a.contains(t)) return null;
            return what + " does not reach " + t.name;
        }
        if (s instanceof Move m && s.kind != Skill.Kind.ATTACK) {
            if (m.ground != null) return t == null || t.hp <= 0 ? what + " needs somebody who stands in the rank it is for" : null;
            if (m.stance == Words.Stance.VEIL) {
                if (t == null || t.hp <= 0 || !party.contains(t)) return what + " needs a member of the rank to hide";
                for (Unit p : party) if (p.hp > 0 && p.stands() != t.stands()) return null;
                return "somebody must stay in sight";
            }
            if (m.undo && t != null && t.hp <= 0 && party.contains(t)) return Band.fresh(u, t) ? null : "it is too late to undo what felled " + t.name;
        }
        return switch (s.target) {
            case ONE -> t == null || t.hp <= 0 || !foes.contains(t) ? what + " needs an enemy that stands"
                    : !Dice.cands(k, u, s, foes).contains(t) ? what + " does not reach " + t.name + " behind the front rank" : null;
            case ALLY -> t == null || t.hp <= 0 || !party.contains(t) ? what + " needs a party member that stands" : null;
            case ENEMY -> t == null || t.hp <= 0 || !foes.contains(t) ? what + " needs an enemy that stands" : null;
            default -> t != null ? what + " takes no target" : null;
        };
    }

    /** (THINGS) The bottles on the belt this member may open now, each kind once, the red one first. */
    public List<Treasure.Item> bottles(Unit u) {
        if (!k.things() || !u.hero || u.grown == null) return List.of();
        List<Treasure.Item> out = new ArrayList<>();
        if (fight.supplies.potions > 0) out.add(data.treasure().red());
        for (String b : fight.supplies.belt) {
            Treasure.Item x = data.treasure().item(b);
            if (!out.contains(x) && (!aimed(x) || !aims(u, x).isEmpty())) out.add(x);
        }
        return List.copyOf(out);
    }

    static boolean aimed(Treasure.Item x) {
        return x.aim == Treasure.Aim.ROW || x.aim == Treasure.Aim.FALLEN;
    }

    /** At whom a bottle may be opened: any enemy of the rank meant, one of the fallen; empty for one that takes nobody. */
    public List<Unit> aims(Unit u, Treasure.Item x) {
        if (x.aim == Treasure.Aim.ROW) return Bodies.above(u);
        List<Unit> out = new ArrayList<>();
        if (x.aim == Treasure.Aim.FALLEN) for (Unit p : party) if (p.hp <= 0 && p.at != UnitDef.Rank.AWAY) out.add(p);
        return out;
    }

    /** Why a member may not open this bottle so now, or null. */
    public String bottleProblem(Unit u, Treasure.Item x, Unit at) {
        if (!bottles(u).contains(x)) return x.id + " is not on the belt, or of no use now";
        if (!aimed(x)) return at != null ? x.id + " takes no target" : null;
        return at == null || !aims(u, x).contains(at) ? x.id + (x.aim == Treasure.Aim.ROW ? " needs an enemy that stands" : " needs one of the fallen") : null;
    }

    /** What a member may do as the turn's quick action beside a potion and a class power: each an order, still to be aimed. */
    public List<Order> quicks(Unit u) {
        if (!u.hero || u.grown == null || u.numb > 0) return List.of();
        List<Order> out = new ArrayList<>();
        if (u.notes.loot != null) out.add(Order.skill(u.notes.loot, null));
        if (dawnIsQuick(u)) out.add(Order.power());
        if (Band.mayThrow(u, field)) out.add(Order.skill(Band.potion(u, field), null));
        for (Skill s : u.kit) if (Band.mayQuick(u, (Move) s) && costs(u, s) == null) out.add(Order.skill(s, null));
        return List.copyOf(out);
    }

    private boolean dawnIsQuick(Unit u) {
        return Grown.own(u, Own.DAWN_QUICK) != 0 && u.classPower == UnitDef.Power.DAYBREAK && u.uses > 0;
    }

    /** Null if this may be the member's quick action, or the reason it may not. */
    public String quickProblem(Unit u, Order o) {
        if (!u.hero || u.grown == null) return u.name + " has no quick move";
        if (u.numb > 0) return u.name + " is numb: a Strike or a Guard";
        if (o.kind == Order.Kind.POWER) return dawnIsQuick(u) ? null : u.name + " has no such quick power left";
        if (o.kind == Order.Kind.GUARD) return "a Guard is an action";
        Skill s = o.skill;
        Unit t = o.target;
        if (s.name.equals(Band.POTION)) {
            if (!Band.mayThrow(u, field)) return "there is no potion to throw";
            if (t == null || t.hp <= 0 || (party.contains(t) ? t == u : Grown.step(u, Own.THROW_POTION) < 2)) return "a potion is thrown at another who stands";
            return party.contains(t) || Dice.cands(k, u, s, foes).contains(t) ? null : "a potion does not reach " + t.name;         // (FOES) a thread, a door, the ground
        }
        if (s != u.notes.loot) {
            if (!u.kit.contains(s) || !Band.mayQuick(u, (Move) s)) return s.label() + " is no quick action now";
            String cost = costs(u, s);
            if (cost != null) return cost;
        }
        return aims(u, s, t);
    }

    /** At whom a free blow of p's is worth most, as the simulated player counts. */
    public static Unit best(Rules k, Unit p, Move s, List<Unit> pool) {
        return Worth.best(k, p, s, pool);
    }
}
