package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Turns what a fight reports into what the stage plays: for every action a list of timed cues, with the timings of
 * {@code rpg/actions.json}. It listens to the fight ({@link FightLog}) and decides nothing: who acts, on whom and for
 * how much is already settled when a cue is written. No Hytale in here; the world side maps each cue to a camera
 * update, a clip, a particle system, a sound or a panel change.
 *
 * <p>Use: give it to the {@code Fight} as its listener, call {@link #watch} once, and after each {@code advance()}
 * that returns (a member waits, or the fight is over) call {@link #take()} for the segment to play.
 *
 * <p>It keeps its own picture of what is on screen (each unit's health, shield, keywords; the party's mana and
 * Signature), so a bar always moves from the number the player last saw to the new one.
 */
public final class StagePlayer implements FightLog {
    /** How the player wants it played. */
    public static final class Options {
        /** 1, 1.5 or 2: shortens wind-ups and settles, never a hit. */
        public double speed = 1.0;
        /** Reduced motion: no camera jolt and no tint. The holds stay. */
        public boolean reduced;
    }

    private static final double NONE = Double.NaN;

    /** What the screen shows for one unit. */
    private static final class Shown {
        int hp, mana, sig;
        double shield;
        boolean burn, chill, buffet, stag, guard, cover, taunt, rally;
        boolean plate = true, down;
    }

    private static final class Hit {
        Unit target;
        boolean miss, crit, fell, applied;
        int damage, hpAfter;
        double soaked, shieldAfter;
        Skill.Keyword kw;
    }

    /** One action while the fight is still telling it. */
    private static final class Act {
        Unit actor, target;
        Skill skill;            // null: a Guard
        final List<Hit> hits = new ArrayList<>();
        final List<Unit> stood = new ArrayList<>();
        final List<Unit> showsWho = new ArrayList<>();
        final List<String> showsWhat = new ArrayList<>();
    }

    private final Rules k;
    private final Actions actions;
    private final Options opt;
    private final List<Cue> cues = new ArrayList<>();
    private final List<Beat> beats = new ArrayList<>();
    private final Map<Unit, Shown> shown = new IdentityHashMap<>();
    private final Set<Unit> signed = Collections.newSetFromMap(new IdentityHashMap<>());
    private List<Unit> party = List.of(), foes = List.of();
    private int cursor;
    private int settleAt = -1;
    private Act act;
    private Unit turnUnit;          // a turn whose opening cues are not written yet
    private int turnAt;
    private int roundAt = -1, roundShown;
    private Unit lastTick;          // the unit of the last Burn tick or lost action, for what follows it
    private int lastTickAt;

    public StagePlayer(Rules k, Actions actions, Options options) {
        this.k = k;
        this.actions = actions;
        this.opt = options != null ? options : new Options();
    }

    /** The units of the fight, once it is built, so that the first bars start from the right numbers. */
    public void watch(List<Unit> party, List<Unit> foes) {
        this.party = List.copyOf(party);
        this.foes = List.copyOf(foes);
        shown.clear();
        signed.clear();
        for (Unit u : this.party) see(u);
        for (Unit u : this.foes) see(u);
    }

    /** Everything to play since the last call, from time 0. Empty if nothing happened. */
    public Segment take() {
        close();
        List<Cue> sorted = new ArrayList<>(cues);
        sorted.sort(Comparator.comparingInt(c -> c.at));        // stable: cues of one moment keep the order they were written in
        int length = cursor;
        for (Cue c : sorted) length = Math.max(length, c.at);       // a plate that hides after a fall may come last
        Segment seg = new Segment(sorted, beats, length);
        cues.clear();
        beats.clear();
        cursor = 0;
        settleAt = -1;
        return seg;
    }

    // ---- what the fight reports

    @Override
    public void round(int number) {
        close();
        roundAt = begin(0);
        roundShown = 0;
        put(roundAt, Cue.Kind.PANEL, "strip", null, null, 0, NONE, number, "round " + number);
        sound(roundAt, "round", 0, null);
    }

    @Override
    public void shows(Unit enemy, Intent intent) {
        String text = intent.skill.name + (intent.target == null ? "" : " > " + intent.target.name);
        if (act != null) {                      // its next move after acting, or a move a Taunt has turned
            act.showsWho.add(enemy);
            act.showsWhat.add(text);
        } else if (roundAt >= 0) {              // the round opens: one after another
            put(roundAt + roundShown++ * actions.small("intent", 1), Cue.Kind.PLATE, "intent", enemy, null, 0, NONE, NONE, text);
        } else {                                // after a lost action: it shows a new move
            put(lastTick == enemy ? lastTickAt + 300 : cursor, Cue.Kind.PLATE, "intent", enemy, null, 0, NONE, NONE, text);
        }
    }

    @Override
    public void turn(Unit unit, boolean first) {
        close();
        turnUnit = unit;
        turnAt = begin(actions.turnLead);
    }

    @Override
    public void burn(Unit unit, int damage) {
        Shown sh = see(unit);
        int from = sh.hp;
        sh.hp = unit.hp;
        closeTurn();
        int at = begin(0);
        put(at, Cue.Kind.NUMBER, "burn", unit, null, 0, NONE, damage, null);
        if (!opt.reduced) put(at, Cue.Kind.TINT, "fire", unit, null, actions.tint > 0 ? actions.tint : 100, NONE, NONE, null);
        if (unit.hp > 0) put(at, Cue.Kind.CLIP, "hurt-burn", unit, null, 0, NONE, NONE, null);
        sound(at, "burn", 0, null);
        put(at, Cue.Kind.PLATE, "hp", unit, null, 0, from, unit.hp, null);
        put(at, Cue.Kind.PLATE, "drain", unit, null, actions.steps * actions.stepMs, NONE, NONE, null);
        lastTick = unit;
        lastTickAt = at;
        end("burn " + unit.name, unit, null, at, actions.small("burn", opt.speed), -1);
    }

    @Override
    public void staggered(Unit unit) {
        closeTurn();
        int at = begin(0);
        put(at, Cue.Kind.CLIP, "dazed", unit, null, 0, NONE, NONE, null);
        sound(at, "stagger", 0, null);
        sync(unit, at);
        int length = actions.small("stagger", opt.speed);
        put(at + length / 2, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        lastTick = unit;
        lastTickAt = at;
        end("staggered " + unit.name, unit, null, at, length, -1);
    }

    @Override
    public void potion(Unit member) {
        closeTurn();
        Shown sh = see(member);
        int at = begin(0);
        put(at, Cue.Kind.CLIP, "drink", member, null, 0, NONE, NONE, null);
        sound(at, "sip", 0, null);
        put(at + 300, Cue.Kind.NUMBER, "heal", member, null, 0, NONE, member.hp - sh.hp, null);
        put(at + 300, Cue.Kind.PLATE, "hp", member, null, 0, sh.hp, member.hp, null);
        put(at + 300, Cue.Kind.PANEL, "potions", null, null, 0, NONE, NONE, null);
        sh.hp = member.hp;
        end("sip " + member.name, member, null, at, actions.small("sip", opt.speed), -1);
    }

    @Override
    public void guard(Unit member) {
        closeTurn();
        act = new Act();
        act.actor = member;
    }

    @Override
    public void action(Unit actor, Skill skill, Unit target) {
        closeTurn();
        act = new Act();
        act.actor = actor;
        act.skill = skill;
        act.target = target;
    }

    @Override
    public void miss(Unit attacker, Skill skill, Unit target) {
        if (act == null) return;
        Hit h = new Hit();
        h.target = target;
        h.miss = true;
        act.hits.add(h);
    }

    @Override
    public void hit(Unit attacker, Skill skill, Unit target, int damage, double soaked, boolean crit) {
        if (act == null) return;
        Hit h = new Hit();
        h.target = target;
        h.damage = damage;
        h.soaked = soaked;
        h.crit = crit;
        h.hpAfter = target.hp;
        h.shieldAfter = target.shield;
        act.hits.add(h);
    }

    @Override
    public void keyword(Unit target, Skill.Keyword keyword, boolean applied) {
        Hit h = lastHit(target);
        if (h == null) return;
        h.kw = keyword;
        h.applied = applied;
    }

    @Override
    public void fell(Unit unit) {
        Hit h = lastHit(unit);
        if (h != null) {
            h.fell = true;
            return;
        }
        int at = lastTick == unit ? lastTickAt : cursor;        // the Burn took it
        down(unit, at);
    }

    @Override
    public void stoodUp(Unit member) {
        if (act != null) act.stood.add(member);
    }

    @Override
    public void ended(boolean win) {
        close();
        int at = begin(0);
        put(at, Cue.Kind.MARK, "clear", null, null, 0, NONE, NONE, null);
        put(at, Cue.Kind.CAMERA, "overview", null, null, actions.cameraReturn, NONE, NONE, null);
        put(at, Cue.Kind.PANEL, "skillbar-away", null, null, 0, NONE, NONE, null);
        put(at, Cue.Kind.PANEL, "result", null, null, 0, NONE, NONE, win ? "won" : "lost");
        sound(at, win ? "won" : "lost", 0, null);
        end("end", null, null, at, actions.small("end", opt.speed), -1);
    }

    // ---- building

    private void close() {
        closeTurn();
        if (act != null) {
            Act x = act;
            act = null;
            if (x.skill == null) buildGuard(x);
            else build(x);
        }
        if (roundAt >= 0) {
            int length = Math.max(actions.small("round", opt.speed), roundShown * actions.small("intent", 1) + 200);
            end("round", null, null, roundAt, length, -1);
            roundAt = -1;
        }
    }

    /** The opening of a turn, written once its upkeep is done: the ring, the mana that flowed in, keywords that ran out. */
    private void closeTurn() {
        if (turnUnit == null) return;
        Unit u = turnUnit;
        int at = turnAt;
        turnUnit = null;
        if (roundAt >= 0) {             // the round's banner and shown moves come first
            int length = Math.max(actions.small("round", opt.speed), roundShown * actions.small("intent", 1) + 200);
            end("round", null, null, roundAt, length, -1);
            roundAt = -1;
            at = Math.max(at, cursor);
        }
        put(at, Cue.Kind.MARK, "ring", u, null, 0, NONE, NONE, null);
        put(at, Cue.Kind.PANEL, "corner", u, null, 0, NONE, NONE, u.name);
        if (u.side == Unit.PARTY) {
            sound(at, "turn", 0, null);
            put(at, Cue.Kind.PANEL, "skillbar-up", u, null, actions.steps * actions.stepMs, NONE, NONE, null);
        }
        sync(u, at);
        end("turn " + u.name, u, null, at, actions.small("turn", opt.speed), -1);
    }

    private void buildGuard(Act x) {
        Unit u = x.actor;
        int at = begin(0);
        int length = actions.small("guard", opt.speed);
        put(at, Cue.Kind.PANEL, "skillbar-away", u, null, actions.steps * actions.stepMs, NONE, NONE, null);
        put(at, Cue.Kind.PANEL, "skill-name", u, null, length, NONE, NONE, "Guard");
        put(at, Cue.Kind.CLIP, "guard", u, null, 0, NONE, NONE, null);
        sound(at, "guard", 0, null);
        sync(u, at + length / 3);
        put(at + length / 2, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        sound(at + length / 2, "settle", 0, null);
        end("Guard: " + u.name, u, "Guard", at, length, at + length / 2);
    }

    private void build(Act x) {
        Unit u = x.actor;
        Skill s = x.skill;
        boolean party = u.side == Unit.PARTY;
        boolean signature = u.sig == s;
        boolean again = signature && !signed.add(u);
        Actions.Plan p = actions.plan(k, u, s, again, opt.speed);
        boolean attack = s.kind == Skill.Kind.ATTACK;
        boolean stays = !attack;        // an attack lingers only if it leaves something behind
        for (Hit h : x.hits) stays |= h.kw != null && h.applied;
        int t = begin(0);
        int tWind = t + p.announce;
        int tTravel = tWind + p.windup;
        int tHit = tTravel + p.travel;
        int tRecoil = tHit + p.hits;
        int tStay = tRecoil + p.recoil;
        int tSettle = tStay + (stays ? p.linger : 0);
        int length = tSettle + p.settle - t;

        // who is part of it: the unit acting and whomever it reaches
        List<Unit> involved = new ArrayList<>();
        involved.add(u);
        if (attack) {
            for (Hit h : x.hits) if (!involved.contains(h.target)) involved.add(h.target);
        } else if (s.target == Skill.Target.ALLY && x.target != null) {
            if (x.target != u) involved.add(x.target);
        } else if (s.target == Skill.Target.ALLIES) {
            for (Unit o : party ? this.party : foes) if (!involved.contains(o) && (o.hp > 0 || x.stood.contains(o))) involved.add(o);
        }
        if (!attack) {                  // a Taunt: the enemies whose shown move it turns are part of it
            for (Unit e : x.showsWho) if (!involved.contains(e)) involved.add(e);
        }
        Unit only = null;               // the one unit it reaches, if there is exactly one
        if (attack && involved.size() == 2) only = involved.get(1);
        if (!attack && s.target == Skill.Target.ALLY && x.target != u) only = x.target;
        List<Unit> hidden = new ArrayList<>();

        put(t, Cue.Kind.PANEL, p.title ? "title" : "skill-name", u, null, length, NONE, NONE, s.name);
        if (party) {                    // nothing over the unit acting or its targets while it plays
            put(t, Cue.Kind.PANEL, "skillbar-away", u, null, actions.steps * actions.stepMs, NONE, NONE, null);
            for (Unit o : all()) {
                if (involved.contains(o) || !see(o).plate) continue;
                put(t, Cue.Kind.PLATE, "hide", o, null, 0, NONE, NONE, null);
                hidden.add(o);
            }
        } else if (p.announce > 0) {    // the move shown a turn ago fires
            put(t, Cue.Kind.PLATE, "intent-fire", u, null, p.announce, NONE, NONE, s.name);
            if (attack) {
                for (int i = 1; i < involved.size(); i++) put(t, Cue.Kind.MARK, "target", involved.get(i), null, 0, NONE, NONE, null);
                put(t, Cue.Kind.CAMERA, "follow", u, only, p.announce, NONE, NONE, only == null ? "all" : null);
            } else {
                put(t, Cue.Kind.CAMERA, "push", u, null, p.announce, NONE, NONE, null);
            }
            sound(t, "announce", 0, p);
        }

        // gather
        boolean casts = s.magic || !attack || s.strike && p.reach.equals("shot");
        put(tWind, Cue.Kind.CLIP, casts ? "cast" : "windup", u, null, p.windup, NONE, NONE, null);
        effect(tWind, "gather", u, null, p.windup, p, null);
        if (p.announce == 0) put(tWind, Cue.Kind.CAMERA, p.title ? "pull" : "push", u, null, p.windup, NONE, NONE, null);
        sound(tWind, "windup", 0, p);
        Shown me = see(u);
        int mana = (int) Math.floor(u.mana);
        if (party && mana < me.mana) {  // the cost drains while it gathers; a gain counts up as it settles
            put(tWind, Cue.Kind.PANEL, "mana", u, null, p.windup, me.mana, mana, null);
            me.mana = mana;
        }
        if (party && signature && me.sig > 0) {     // the charge is spent as the Signature starts
            put(tWind, Cue.Kind.PANEL, "signature", u, null, p.windup, me.sig, 0, null);
            me.sig = 0;
        }

        // travel
        if (attack && p.reach.equals("dash")) {
            put(tTravel, Cue.Kind.MOVE, "dash", u, involved.size() > 1 ? involved.get(1) : null, p.travel, NONE, NONE, null);
            put(tTravel, Cue.Kind.CLIP, "attack", u, null, 0, NONE, NONE, null);
        } else {
            put(tTravel, Cue.Kind.CLIP, "release", u, null, 0, NONE, NONE, null);
            if (!p.reach.equals("none")) {
                boolean area = p.reach.equals("ground") || p.reach.equals("drop");
                effect(tTravel, "travel", u, area ? null : only, area ? p.travel + p.hits : p.travel, p, null);
            }
        }
        if (p.announce == 0 && involved.size() > 1 && p.travel > 0) {
            put(tTravel, Cue.Kind.CAMERA, "follow", u, only, p.travel, NONE, NONE, only == null ? "all" : null);
        }
        if (p.travel > 0) sound(tTravel, "travel", 0, p);

        // land
        if (attack) {
            int n = x.hits.size(), firstLanded = -1, lastLanded = -1;
            for (int i = 0; i < n; i++) {
                if (x.hits.get(i).miss) continue;
                if (firstLanded < 0) firstLanded = i;
                lastLanded = i;
            }
            for (int i = 0; i < n; ) {              // hits of one instant share one hold
                int at = tHit + p.spread(i);
                int j = i, hold = 0;
                for (; j < n && tHit + p.spread(j) == at; j++) {
                    if (j == firstLanded) hold = Math.max(hold, p.holdFirst());
                    else if (j == lastLanded) hold = Math.max(hold, p.holdLast());
                }
                int room = Integer.MAX_VALUE;       // what is left before the next hit lands
                for (int m = j; m < n; m++) {       // a hold ends before the next hit lands
                    if (x.hits.get(m).miss) continue;
                    room = tHit + p.spread(m) - at;
                    hold = Math.min(hold, room);
                    break;
                }
                int stop = 0;                       // time stops for the heaviest hit of the instant
                for (int m = i; m < j; m++) {
                    Hit h = x.hits.get(m);
                    if (!h.miss) stop = Math.max(stop, actions.stop(actions.weight(s.mult, h.crit, h.fell), room));
                }
                if (hold > 0 || stop > 0) put(at, Cue.Kind.HOLD, "hit", u, j - i == 1 ? x.hits.get(i).target : null, hold, NONE, stop > 0 ? stop : NONE, null);
                for (int m = i; m < j; m++) land(x.hits.get(m), p, s.mult, at, hold, room, stop, m, stays ? tStay : 0);
                i = j;
            }
            if (p.reach.equals("dash")) put(tRecoil, Cue.Kind.MOVE, "home", u, null, Math.max(p.recoil, actions.knockback), NONE, NONE, null);
            if (p.recoil > 0) sound(tRecoil, "recoil", 0, p);
        } else {
            for (Unit m : x.stood) {
                put(tHit, Cue.Kind.CLIP, "up", m, null, 0, NONE, NONE, null);
                put(tHit, Cue.Kind.PLATE, "show", m, null, 0, NONE, NONE, null);
                Shown sh = see(m);
                sh.down = false;
                sh.plate = true;
            }
            boolean alone = true;
            for (Unit o : involved) {
                if (o == u || o.side != u.side) continue;
                effect(tHit, "land", o, null, 0, p, null);
                alone = false;
            }
            if (alone) effect(tHit, "land", u, null, 0, p, null);
            sound(tHit, "hit", 0, p);
            for (Unit o : all()) state(o, tHit);                    // what it did shows as it lands: health, shields, cover
        }
        if (stays && p.linger > 0) sound(tStay, "linger", 0, p);
        for (int i = 0; i < x.showsWho.size(); i++) {               // a Taunt turns the shown moves as it lands; a new move waits for the settle
            Unit e = x.showsWho.get(i);
            put(e == u ? tSettle : tHit, Cue.Kind.PLATE, "intent", e, null, 0, NONE, NONE, x.showsWhat.get(i));
        }

        // settle
        put(tSettle, Cue.Kind.CAMERA, "return", null, null, Math.min(p.settle, actions.cameraReturn), NONE, NONE, null);
        for (Unit o : hidden) if (see(o).plate) put(tSettle, Cue.Kind.PLATE, "show", o, null, 0, NONE, NONE, null);
        state(u, tSettle);
        mana(u, tSettle);
        charge(u, tSettle);
        put(tSettle, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        sound(tSettle, "settle", 0, p);
        end(s.name + ": " + u.name, u, s.name, t, length, tSettle);
    }

    /**
     * One target of an attack: the hit in one instant, then what it leaves. The hold's own cue is the caller's.
     * A hit has a weight (light or heavy by the move's multiplier, a critical, a kill): the weight sets how hard and
     * how long the camera shakes, which sounds lie under the hit's own, how far the unit is shoved and how long it
     * takes to answer. stop: for how long time stops on this instant's heaviest hit (the hold's cue carries it).
     */
    private void land(Hit h, Actions.Plan p, double mult, int at, int hold, int room, int stop, int nth, int tStay) {
        Unit tgt = h.target;
        Shown sh = see(tgt);
        if (h.miss) {
            put(at, Cue.Kind.NUMBER, "miss", tgt, null, 0, NONE, NONE, null);
            put(at, Cue.Kind.MOVE, "sidestep", tgt, null, actions.sidestep, NONE, NONE, null);
            sound(at, "miss", 0, p);
            return;
        }
        // the hold, the tint, the knock-back, the number, the sound and the camera's jolt together
        Actions.Weight w = actions.weight(mult, h.crit, h.fell);
        if (!opt.reduced) {
            // the server times the flash and the colour, and time stops on the player's machine: each lasts as much
            // longer as the stop, so the creature is white through it
            int tint = actions.tint > 0 ? actions.tint : Math.max(hold, 66);
            put(at, Cue.Kind.TINT, p.element, tgt, null, tint + stop, NONE, actions.flash > 0 ? Math.min(actions.flash, tint) + stop : NONE, null);
            put(at, Cue.Kind.CAMERA, "jolt", tgt, null, w.shake(), NONE, w.jolt(), null);
        }
        effect(at, "land", tgt, null, 0, p, null);
        put(at, Cue.Kind.NUMBER, h.crit ? "crit" : "damage", tgt, null, 0, NONE, h.damage, p.element);
        sound(at, "hit", nth, p);
        if (w != actions.light) sound(at, "hit-heavy", 0, p);       // the layers under a hit's own sound: a thud from heavy up,
        if (h.crit) sound(at, "hit-crit", 0, p);                   // a crack on a critical,
        if (h.fell) sound(at, "hit-kill", 0, p);                   // a boom on a kill
        if (h.soaked > 0 || sh.shield != h.shieldAfter) {
            effect(at, "shield", tgt, null, 0, p, null);
            put(at, Cue.Kind.PLATE, "shield", tgt, null, 0, Math.rint(sh.shield), Math.rint(h.shieldAfter), null);
            sh.shield = h.shieldAfter;
        }
        put(at, Cue.Kind.PLATE, "hp", tgt, null, 0, sh.hp, h.hpAfter, null);
        sh.hp = h.hpAfter;
        charge(tgt, at);                // a hit charges the Signature of whoever takes it
        int after = at + hold;
        put(after, Cue.Kind.PLATE, "drain", tgt, null, actions.steps * actions.stepMs, NONE, NONE, null);
        int answer = at + actions.answer(hold, w, room);            // a critical and a kill hang a moment longer
        if (h.fell) {
            down(tgt, answer);
            return;
        }
        put(answer, Cue.Kind.CLIP, "hurt", tgt, null, 0, NONE, NONE, null);
        put(answer, Cue.Kind.MOVE, "knockback", tgt, null, Math.max(p.recoil, actions.knockback), NONE, w.shove(), null);
        if (h.kw == null) return;
        int stay = Math.max(tStay, answer);
        if (!h.applied) {               // a Stagger on a steady target
            put(stay, Cue.Kind.NUMBER, "steady", tgt, null, 0, NONE, NONE, null);
            return;
        }
        // something left behind: on the unit and on the ground, not only on a plate
        boolean had = switch (h.kw) {
            case BURN -> sh.burn;
            case CHILL -> sh.chill;
            case BUFFET -> sh.buffet;
            case STAGGER -> sh.stag;
        };
        effect(stay, "stay-unit", tgt, null, 0, p, h.kw.word);
        effect(stay, "stay-ground", tgt, null, 0, p, h.kw.word);
        put(stay, Cue.Kind.PLATE, had ? "keyword-again" : "keyword-on", tgt, null, 0, NONE, NONE, h.kw.word);     // applied again, it never stacks
        sound(stay, "keyword", 0, p, h.kw.word);
        switch (h.kw) {
            case BURN -> sh.burn = true;
            case CHILL -> sh.chill = true;
            case BUFFET -> sh.buffet = true;
            case STAGGER -> sh.stag = true;
        }
    }

    private void down(Unit unit, int at) {
        Shown sh = see(unit);
        put(at, Cue.Kind.CLIP, "down", unit, null, 0, NONE, NONE, null);
        sound(at, "fall", 0, null);
        put(at, Cue.Kind.MARK, "clear", unit, null, 0, NONE, NONE, null);
        put(at + actions.small("fall", 1), Cue.Kind.PLATE, "hide", unit, null, 0, NONE, NONE, null);
        sh.plate = false;
        sh.down = true;
        sh.hp = 0;
        sh.burn = sh.chill = sh.buffet = sh.stag = sh.guard = sh.cover = sh.taunt = sh.rally = false;
        sh.shield = unit.shield;
    }

    /** Brings the picture of one unit up to what the rules now say, with a cue for each thing that changed. */
    private void sync(Unit u, int at) {
        state(u, at);
        mana(u, at);
        charge(u, at);
    }

    /** Health, shield and what is on the unit. */
    private void state(Unit u, int at) {
        Shown sh = see(u);
        if (sh.down && u.hp <= 0) return;
        if (u.hp != sh.hp) {            // a heal; damage always comes with its own cue
            if (u.hp > sh.hp) put(at, Cue.Kind.NUMBER, "heal", u, null, 0, NONE, u.hp - sh.hp, null);
            put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, u.hp, null);
            sh.hp = u.hp;
        }
        if (u.shield != sh.shield) {
            if (u.shield > sh.shield) put(at, Cue.Kind.EFFECT, "shield", u, null, 0, NONE, NONE, null);
            put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(u.shield), null);
            sh.shield = u.shield;
        }
        sh.burn = flag(u, at, "burn", sh.burn, u.burnT > 0);
        sh.chill = flag(u, at, "chill", sh.chill, u.chill > 0);
        sh.buffet = flag(u, at, "buffet", sh.buffet, u.buffet > 0);
        sh.stag = flag(u, at, "stagger", sh.stag, u.stag);
        sh.guard = flag(u, at, "guard", sh.guard, u.guard);
        sh.cover = flag(u, at, "cover", sh.cover, u.coverT > 0);
        sh.taunt = flag(u, at, "taunt", sh.taunt, u.taunt > 0);
        sh.rally = flag(u, at, "rally", sh.rally, u.rally > 0);
    }

    /** A party member's mana, counted in steps. */
    private void mana(Unit u, int at) {
        if (u.side != Unit.PARTY) return;
        Shown sh = see(u);
        int mana = (int) Math.floor(u.mana);
        if (mana == sh.mana) return;
        put(at, Cue.Kind.PANEL, "mana", u, null, actions.steps * actions.stepMs, sh.mana, mana, null);
        sh.mana = mana;
    }

    /** A party member's Signature charge, counted in steps. */
    private void charge(Unit u, int at) {
        if (u.side != Unit.PARTY) return;
        Shown sh = see(u);
        int sig = Math.max(0, u.sigc);
        if (sig == sh.sig) return;
        put(at, Cue.Kind.PANEL, "signature", u, null, actions.steps * actions.stepMs, sh.sig, sig, null);
        sh.sig = sig;
    }

    private boolean flag(Unit u, int at, String word, boolean was, boolean now) {
        if (was != now) put(at, Cue.Kind.PLATE, now ? "keyword-on" : "keyword-off", u, null, 0, NONE, NONE, word);
        return now;
    }

    private Shown see(Unit u) {
        Shown sh = shown.get(u);
        if (sh == null) {
            sh = new Shown();
            sh.hp = u.hp;
            sh.shield = u.shield;
            sh.mana = (int) Math.floor(u.mana);
            sh.sig = Math.max(0, u.sigc);
            sh.down = u.hp <= 0;
            sh.plate = u.hp > 0;
            shown.put(u, sh);
        }
        return sh;
    }

    private List<Unit> all() {
        List<Unit> out = new ArrayList<>(party);
        out.addAll(foes);
        return out;
    }

    private Hit lastHit(Unit target) {
        if (act == null) return null;
        for (int i = act.hits.size() - 1; i >= 0; i--) if (act.hits.get(i).target == target) return act.hits.get(i);
        return null;
    }

    /** Where the next beat starts. With a lead it may start inside the settle of the action before it. */
    private int begin(int lead) {
        return lead > 0 && settleAt >= 0 ? Math.max(settleAt, cursor - lead) : cursor;
    }

    /** Closes a beat. move: the action's name in the rules, or null for a beat that is no action. */
    private void end(String name, Unit unit, String move, int start, int length, int settle) {
        beats.add(new Beat(name, unit, move, start, length, settle));
        cursor = Math.max(cursor, start + length);
        settleAt = settle;
    }

    private void put(int at, Cue.Kind kind, String what, Unit unit, Unit other, int lasts, double from, double to, String text) {
        cues.add(new Cue(at, kind, what, unit, other, lasts, from, to, text, null));
    }

    private void effect(int at, String role, Unit unit, Unit other, int lasts, Actions.Plan p, String keyword) {
        cues.add(new Cue(at, Cue.Kind.EFFECT, role, unit, other, lasts, NONE, NONE, keyword != null ? keyword : p.element, p.effect(role)));
    }

    /**
     * A sound for a beat of the action, with the action's element in its text so the world side can pick the sound
     * that fits (a fire hit, a plain blow). The step raises the pitch on a run of hits.
     */
    private void sound(int at, String role, int step, Actions.Plan p) {
        sound(at, role, step, p, p == null ? null : p.element);
    }

    private void sound(int at, String role, int step, Actions.Plan p, String text) {
        for (int i = cues.size() - 1; i >= 0 && i >= cues.size() - 40; i--) {      // one of a kind at one moment
            Cue c = cues.get(i);
            if (c.kind == Cue.Kind.SOUND && c.at == at && c.what.equals(role)) return;
        }
        cues.add(new Cue(at, Cue.Kind.SOUND, role, null, null, 0, NONE, step > 0 ? step : NONE, text, p == null ? null : p.sound(role)));
    }
}
