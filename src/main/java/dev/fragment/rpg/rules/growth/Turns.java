package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/** What growth does as fights, rounds and turns begin and end, and what an enemy's move meets on its way (the model's section 10). */
final class Turns {
    private Turns() { }

    // ---- the fight and its rounds

    /** Before the order is rolled: what heroes bring into a fight. Loose stones; flips for this fight; gold faces fade unless they last till a camp. */
    static void fightStarts(Field f) {
        for (Unit u : f.party) {
            if (!u.hero || u.grown == null) continue;
            u.notes.stones = Math.min(3, Grown.step(u, Own.STONES));
            u.flips = Math.min(u.flips, u.flipsMax) + Grown.step(u, Own.FLIP_FREE);
            if (Grown.own(u, Own.GOLD) < 3) u.gold.clear();
        }
    }

    /**
     * The first round is about to be played, the enemies' moves shown: the healthiest enemy is marked for whoever starts a
     * fight with a quarry (MARK_OPENS); a free Strike at the healthiest for whoever opens with one (OPENING).
     */
    static void opens(Field f) {
        for (Unit u : f.party) {
            if (!u.hero || u.hp <= 0 || u.grown == null) continue;
            Unit e = null;
            for (Unit x : f.foes) if (x.hp > 0 && (e == null || x.hp > e.hp || (x.hp == e.hp && x.slot < e.slot))) e = x;
            if (e == null) return;
            if (Grown.own(u, Own.MARK_OPENS) != 0) {
                Move s = null;
                for (Skill x : u.kit) if (s == null && x.kind == Skill.Kind.MARK) s = Move.full(x);
                if (s != null) Hits.setMark(u, e, s.turns, s.mark, s.label(), f);
            }
            if (Grown.own(u, Own.OPENING) != 0) {
                Throws.freeBlow(f, u, Grown.cardOf(u, Own.OPENING), 1.0, e);
                f.whole();
            }
        }
    }

    /** What counts once a round starts again. */
    static void roundStarts(Field f) {
        for (Unit p : f.party) {
            p.notes.paid = p.notes.vigils = p.notes.follows = 0;
            for (Thing th : p.things) if (th.kind == Thing.Kind.STANCE) th.used.clear();
        }
    }

    /** Has this body been nailed to the end of the order in this round, its turn still to come? Asked once. */
    static boolean late(Unit u, Field f) {
        int was = u.notes.late;
        u.notes.late = -1;
        return was == f.round;
    }

    // ---- a unit's turn

    /**
     * Before a unit's upkeep. Its Burn and its shield are kept in mind, so that who burns to death can pass its Burn on and
     * what is left of a shield can mend. Then the ground: fire burns an enemy that stands in it, light sears it, or mends an
     * ally that stands in it, by ground_x of the caster's Magic, with no roll.
     */
    static void upkeepBefore(Unit u, Field f) {
        u.notes.burn0 = u.burnT;
        u.notes.shield0 = u.shield;
        for (Words.Ground kind : new Words.Ground[]{Words.Ground.FIRE, Words.Ground.LIGHT}) {
            Thing th = f.groundUnder(u, kind);
            if (th == null || u.hp <= 0) continue;
            f.count("ground:" + kind.word);
            boolean enemy = u.side == Unit.ENEMIES;
            double amt = th.x * th.by.magic * (enemy ? th.by.out : Harm.mendMore(th.by));
            if (enemy) Harm.harm(th.by, u, Harm.natured(f, u, amt, kind == Words.Ground.FIRE ? Skill.Element.FIRE : Skill.Element.LIGHT), f, th.src, kind.word, null);
            else Harm.restore(th.by, u, Stats.round(amt), f, th.src);
        }
    }

    /**
     * A unit's turn starts, its upkeep done. In this order: its fall by a Burn is told; who laid a Burn that bit has its rows of
     * bite; a shield that has run out ends; its marks count down; a shield that grows, grows; then, a hero's: what it has laid,
     * each thing in the order laid; its rows of turn; what waited for these happens.
     */
    static void turnStarts(Unit u, Field f) {
        boolean burnt = u.notes.burn0 > 0 && u.side == Unit.ENEMIES && u.burnBy >= 0;
        Unit by = burnt && u.burnBy < u.opp.size() ? u.opp.get(u.burnBy) : null;
        if (f.k.things() && u.hp <= 0 && u.hero) Gear.catches(u, f, true);          // (THINGS) a Burn that would fell him: this turn is the one more he has
        if (by != null && by.hero && by.hp > 0) {
            Rows.event(by, Words.When.BITE, new Blow(by, u, null, null).read(Dice.HIT, 20, Math.max(1, Stats.round(u.burnD))), f);
        }
        if (u.hp <= 0) {
            Harm.fallen(u, u.killer != null ? u.killer : by, f, null);
            f.whole();
            return;
        }
        u.notes.burn0 = 0;
        if (u.aegis != null && u.shield <= 0.0) Harm.shieldEnds(u, false, u.notes.shield0, f);
        for (Mark m : new ArrayList<>(u.worn.values())) {
            if (m.turns < Mark.UNTIL_USED && --m.turns <= 0) f.shed(u, m.name, 0);
        }
        Aegis a = Harm.aegis(u);
        if (a != null && a.grow != 0) {
            double most = a.growMax * u.maxHp;
            if (u.shield < most) {
                u.shield = Math.min(most, u.shield + a.grow * u.maxHp);
                f.tell(What.SHIELD_GROWS, a.by, a.src).on(u).n((int) u.shield).say(u.name + "'s stone grows (" + (int) u.shield + ")");
            }
        }
        if (u.hero) {
            u.notes.seenLast = u.notes.seenNow;             // their health at the start of his last turn, and of this one
            Map<Integer, Integer> now = new java.util.HashMap<>();
            for (Unit e : u.opp) now.put(e.slot, e.hp);
            u.notes.seenNow = now;
            if (Grown.step(u, Own.SPARKS) != 0) Gear.spark(u, f);
            runThings(u, f);
            if (u.hp > 0) Rows.event(u, Words.When.TURN, new Blow(u, null, null, null), f);
        }
        f.whole();
    }

    /**
     * What a hero has laid, as its turn starts, each in the order laid, a turn less for each: a cast that is due lands (a lasting
     * one lands every turn; a mend finds the most hurt again); an open die climbs; a beast strikes; what sits on its prey goes; a
     * shaft nobody struck calls its lightning; a wall that loses rows, loses them; a banner's die grows. What has no turns left
     * ends.
     */
    private static void runThings(Unit u, Field f) {
        for (Thing th : new ArrayList<>(u.things)) {
            if (!u.things.contains(th) || u.hp <= 0 || !Bodies.any(u.opp)) continue;
            th.turns--;
            switch (th.kind) {
                case CAST -> {
                    if (th.n == 0 || th.turns <= 0) {           // n 0: every turn; 1: once, when its turns are over
                        if (th.turns <= 0) f.ends(th, 0);
                        if (th.s.kind == Skill.Kind.HEAL) visit(u, th, f);
                        else Throws.lands(u, th, f);
                    }
                }
                case COIL -> Throws.uncoil(u, th, f);
                case BEAST -> strikes(th, f);
                case PERCH -> f.ends(th, 0);
                case SHAFT -> {
                    f.ends(th, 1);
                    Hits.lightning(th, f);
                }
                case SHUT -> {
                    if (!th.next.isEmpty()) {
                        int was = th.n;
                        th.n = th.next.remove(0);
                        f.tell(What.COUNTS, u, th.src).thing(th).n(th.n).m(was - th.n).quiet();
                    }
                }
                case BANNER -> {
                    if (th.turns > 0) {
                        th.n += 2;
                        f.tell(What.COUNTS, u, th.src).thing(th).n(th.n).say("the banner lends a d" + th.n);
                    }
                }
                default -> { }
            }
            if (th.turns > 0 || !u.things.contains(th)) continue;
            f.ends(th, 0);
            if (th.kind == Thing.Kind.SHUT && th.x != 0) {      // the wall falls on their front rank
                f.count("crash");
                for (Unit e : Dice.front(u.opp)) Harm.harm(u, e, th.x * u.maxHp, f, th.src);
            }
            if (th.kind == Thing.Kind.STANCE && th.stance == Words.Stance.AWAY) {
                u.at = null;
                f.tell(What.RUNS_HOME, u, th.src).on(u).say("he runs home");
            }
            f.note(u, th.src, th.kind.word + " over");
        }
    }

    /** A mend that comes again: on whoever is most hurt now. */
    private static void visit(Unit u, Thing th, Field f) {
        Unit p = Bodies.mostHurt(u.team);
        f.count("visit");
        f.tell(What.COMES_AGAIN, u, th.src).thing(th).on(p).quiet();
        Band.mendOn(u, th.s, p, u.magic * th.s.mult * Harm.mendMore(u), f, th.src);
    }

    /** A beast beside the band strikes the enemy with the least health it reaches: a roll of its owner's. */
    private static void strikes(Thing th, Field f) {
        Unit u = th.by;
        if (th.s == null) Band.befriend(th, f);
        Move s = th.s;
        if (s == null) return;
        Unit e = null;
        for (Unit x : Dice.cands(f.k, u, s, u.opp)) if (x.hp > 0 && (e == null || x.hp < e.hp || (x.hp == e.hp && x.slot < e.slot))) e = x;
        if (e == null) return;
        f.count("beast");
        f.tell(What.STRIKES, u, th.src).thing(th).word(th.name).on(e).say("the " + th.name + " strikes");
        Throws.roll(u, s, List.of(e), 1.0, new Cast(u, s, true), f, 0);
    }

    /** A hero's turn is over: blows the band took are counted afresh for it; wounds that wait on an ally of its choosing come due. */
    static void turnEnds(Unit u, Field f) {
        for (Unit p : u.team) {
            Mark w = p.worn.get(Mark.WAITS);
            if (w != null && w.by == u && --w.left <= 0) settle(u, p, f);
            p.notes.struckBy.put(u.slot, p.notes.struck);
        }
        u.notes.ended = f.turn;
        f.whole();
        if (f.k.things()) Gear.burnsDown(u, f, true);
    }

    /**
     * The wounds that waited on an ally land together at their share, with no roll; those whose maker has fallen are struck off.
     * With a card's layers: if none was written down it is mended by 0.8 of her Magic (leftover); if some landed, the most hurt
     * other gets a plain ward of 0.8 (wander).
     */
    private static void settle(Unit u, Unit p, Field f) {
        Mark w = f.shed(p, Mark.WAITS, 1);
        double[] due = new double[w.wounds.size()];
        int n = 0;
        for (Mark.Wound x : w.wounds) if (x.from().hp > 0) due[n++] = x.amount();
        double sum = Stats.sum(due, n);
        f.count("wounds struck off", w.wounds.size() - n);
        if (sum > 0 && p.hp > 0) {
            int lands = Math.max(1, Stats.round(sum * w.x));
            f.count("wounds landed");
            Harm.lower(p, lands, null, f);
            f.tell(What.WOUNDS_LAND, u, w.src).on(p).n(lands).m(p.hp).say(lands + " lands on " + p.name + " (" + p.hp + " left)");
            Harm.fallen(p, null, f, null);
            Unit o = null;
            if (w.wander != 0) for (Unit x : u.team) if (x != p && x.hp > 0 && (o == null || Bodies.needs(x, o) < 0)) o = x;
            if (o != null) {
                double amt = 0.8 * u.magic * Harm.shieldMore(u);
                Harm.shield(u, o, amt, 2, w.src, null);
                f.tell(What.SHIELDED, u, w.src).on(o).n(Stats.round(amt)).say(o.name + " is shielded");
            }
        } else if (w.wounds.isEmpty() && w.leftover) {
            Harm.restore(u, p, Stats.round(0.8 * u.magic * Harm.mendMore(u)), f, w.src);
        } else {
            f.tell(What.WOUNDS_GONE, u, w.src).on(p).say(p.name + "'s wounds are gone");
        }
    }

    // ---- an enemy's action

    /**
     * An enemy's action before its move. (It acts: one toppled may be toppled again.) Who keeps watch shoots it first (a hit or
     * a crit: this move can only graze). Shut in ice, it loses the action and is free. Out of its rank, it walks back, and is not
     * moved again for two of its turns. Its shown move waits. True if the action is spent.
     */
    static boolean holdsBack(Unit e, Field f) {
        f.shed(e, Mark.TOPPLED, 1);
        for (Thing th : Field.things(e.opp, Thing.Kind.WATCH)) {
            if (e.hp <= 0 || !th.used.add(e.slot)) continue;
            Cast c = new Cast(th.by, th.s, true);
            f.count("watch");
            f.tell(What.WATCHED, th.by, th.src).thing(th).on(e).say(e.name + " moves");
            Throws.roll(th.by, th.s, List.of(e), 1.0, c, f, 0);
            if (c.hits > 0 && e.hp > 0) f.wears(e, Mark.PINNED, Mark.UNTIL_USED, th.by, th.src);
            f.whole();
        }
        if (e.hp <= 0) return true;
        if (e.worn.containsKey(Mark.FROZEN) && !e.big) {
            Mark w = e.worn.remove(Mark.FROZEN);
            f.count("frozen");
            f.fight.result.cowering++;
            f.tell(What.SHEDS, w.by, w.src).on(e).word(Mark.FROZEN).n(0).say(e.name + " is shut in ice: its turn is lost");
            return true;
        }
        if (Bodies.walks(e)) {
            f.wears(e, Mark.BRACED, f.k.STEADY_TURNS + 1, e, "");
            f.count("walked");
            f.fight.result.cowering++;
            f.say(What.WALKS_BACK).on(e).rank(e.rank).line("  " + e.name + " walks back to the " + e.rank.word + " rank");
            Bodies.home(e, f);
            return true;
        }
        return false;
    }

    /**
     * Is the move an enemy is about to make lost: broken in a contest, hushed (a spell, an arrow, a mend, a told blow), or a
     * blade's while it floats? The marks that last one action are spent by it, whether it still had a move to lose or not (gone:
     * a told blow that was broken, or that it winds up a turn more).
     */
    static boolean comesToNothing(Unit e, Skill s, boolean gone, Field f) {
        if (e.worn.isEmpty()) return false;
        Mark broken = f.shed(e, Mark.VOID, 1), hush = f.shed(e, Mark.HUSH, 1), floats = f.shed(e, Mark.FLOAT, 1);
        if (gone) return false;
        boolean blade = Dice.reach(f.k, e, s) == Dice.Reach.MELEE;
        Mark w = broken != null ? broken
                : hush != null && (s.omen || s.kind == Skill.Kind.HEAL || s.kind == Skill.Kind.CHANT || !blade) ? hush
                : floats != null && s.kind == Skill.Kind.ATTACK && blade ? floats : null;
        if (w == null) return false;
        f.count("move lost");
        f.tell(What.NOTHING, w.by, w.src).on(e).word(s.name).say(e.name + "'s " + s.name + " comes to nothing");
        return true;
    }

    /** An enemy's action is over: what weighed on this one goes. */
    static void acted(Unit e, Field f) {
        if (!e.worn.isEmpty()) f.shed(e, Mark.PINNED, 1);
    }

    // ---- who can be seen

    /** Is this member out of the enemies' sight: in a veiled rank, while somebody else can be seen? */
    static boolean hidden(Unit p) {
        Thing th = Field.stance(p.team, Words.Stance.VEIL);
        if (th == null || p.stands() != th.rank) return false;
        for (Unit x : p.team) if (x.hp > 0 && x.stands() != th.rank) return true;
        return false;
    }

    /** May an enemy aim at this member: not hidden, and not unseen while another stands? */
    static boolean inSight(List<Unit> party, Unit p) {
        if (hidden(p)) return false;
        if (!p.worn.containsKey(Mark.UNSEEN)) return true;
        for (Unit x : party) if (x != p && x.hp > 0 && !hidden(x) && !x.worn.containsKey(Mark.UNSEEN)) return false;
        return true;
    }

    /** Those an enemy may aim at: the band without who is hidden or unseen, or all of it if that leaves nobody. */
    static List<Unit> seenOnly(List<Unit> party) {
        boolean any = false;
        for (Unit u : party) any |= !u.things.isEmpty() || !u.worn.isEmpty();
        if (!any) return party;
        List<Unit> out = new ArrayList<>(party.size());
        for (Unit p : party) if (p.hp <= 0 || inSight(party, p)) out.add(p);
        return out.isEmpty() ? party : out;
    }

    // ---- what an enemy's attack meets

    /** An enemy's attack as it goes on: the move, the bodies it is rolled against, their shares (null: all 1). */
    private record Way(Skill s, List<Unit> tg, Map<Unit, Double> shares) { }

    /**
     * What an enemy's attack meets before it is rolled, or null if it comes to nothing. In this order: bare hands (a plain blow
     * at its share); turned on its own side; a veil (a blow aimed at one it hides strikes at nothing; a big one's, and any at one
     * nobody may aim at, turns to who else can be seen and draws most, and is Clumsy); a pit before the band, for the first blade
     * that charges; one who takes every blow; a held body; a wall of stone before the front rank.
     */
    private static Way onItsWay(Unit e, Skill as, List<Unit> at, Field f) {
        Skill s = as;
        List<Unit> tg = at;
        if (e.worn.containsKey(Mark.BARE)) {
            Mark w = f.shed(e, Mark.BARE, 1);
            Skill was = s;
            boolean far = Dice.reach(f.k, e, s) != Dice.Reach.MELEE;
            s = Move.plain(f.data.strike(), was.name, d -> {
                d.mult = w.x;
                d.magic = was.magic;
                d.thrown = far;
            });
            tg = tg.subList(0, 1);
            f.count("bare hands");
            f.tell(What.BARE_HANDS, w.by, w.src).on(e).say(e.name + " strikes with bare hands");
        }
        if (e.worn.containsKey(Mark.TURNCOAT)) {
            Mark w = f.shed(e, Mark.TURNCOAT, 1);
            List<Unit> others = Dice.living(e.team), near = new ArrayList<>();
            others.remove(e);
            others.removeIf(x -> x.at == UnitDef.Rank.UNDER);            // (FOES)
            for (Unit x : others) if (x.stands() == e.stands()) near.add(x);
            if (near.isEmpty()) near = others.isEmpty() ? List.of(e) : others;
            f.count("turned");
            if (s.target != Skill.Target.ALL) near = List.of(Collections.min(near, Bodies::hurt));
            List<String> names = new ArrayList<>();
            Map<Unit, Double> shares = new IdentityHashMap<>();
            for (Unit x : near) {
                names.add(x.name);
                shares.put(x, w.x);
            }
            f.tell(What.TURNS_ON, w.by, w.src).on(e).bodies(near).say(e.name + " turns on " + String.join(" and ", names));
            Skill plain = s.omen ? Move.full(s).with(d -> d.omen = false) : s;
            return new Way(plain, near, shares);
        }
        List<Unit> band = e.opp;
        boolean melee = Dice.reach(f.k, e, s) == Dice.Reach.MELEE;
        if (s.target == Skill.Target.ONE && hidden(tg.get(0)) && tg.get(0).taunt <= 0 && !e.big) {
            Thing veil = Field.stance(band, Words.Stance.VEIL);
            f.count("lost in the mist");
            f.tell(What.STRIKES_NOTHING, veil.by, veil.src).on(e).other(tg.get(0)).say(e.name + " strikes at nothing");
            return null;
        }
        if (s.target == Skill.Target.ONE && !inSight(band, tg.get(0)) && tg.get(0).taunt <= 0) {
            List<Unit> pool = Dice.living(band), front = new ArrayList<>();
            pool.removeIf(p -> !inSight(band, p));
            if (melee) for (Unit p : pool) if (Dice.inFront(p)) front.add(p);
            if (!front.isEmpty()) pool = front;
            Unit t = null;
            double most = 0;
            for (Unit p : pool) {
                double draws = p.threat * (p.guard ? 2.0 : 1.0);
                if (t == null || draws > most || (draws == most && p.slot < t.slot)) {
                    t = p;
                    most = draws;
                }
            }
            tg = List.of(t);
            f.count("led astray");
            f.say(What.LOSES_SIGHT).on(e).other(t).line("    " + e.name + " cannot see its prey and turns to " + t.name);
            f.wears(e, Mark.CLUMSY, Mark.UNTIL_USED, t, "");
        } else if (s.target == Skill.Target.ALL) {
            List<Unit> seen = new ArrayList<>(tg);
            seen.removeIf(Turns::hidden);
            if (seen.isEmpty()) for (Unit p : band) if (p.hp > 0 && !hidden(p)) seen.add(p);
            tg = seen;
        }
        if (melee && !s.leap) {
            for (Thing th : Field.things(band, Thing.Kind.SNARE)) {
                f.ends(th, 1);
                f.count("sprung");
                f.tell(What.FALLS_IN, th.by, th.src).on(e).thing(th).say(e.name + " falls in");
                Harm.harm(th.by, e, th.x * th.by.power * th.by.out, f, th.src);
                Rows.event(th.by, Words.When.SPRUNG, Blow.of(th.by, e), f);
                if (!e.big || e.hp <= 0) return null;
                e.topcut = f.k.TOPPLE_BOSS;
            }
        }
        Thing behind = Field.stance(band, Words.Stance.BEHIND_ME);
        Unit one = behind != null ? behind.by : null;
        if (one == null && s.target == Skill.Target.ALL && !s.omen && (s.area != null || melee)) {
            for (Unit p : band) if (one == null && p.hp > 0 && p.taunt > 0 && p.hero && Grown.own(p, Own.TAUNT_RANKS) != 0) one = p;
        }
        if (one != null && one.hp > 0 && !(tg.size() == 1 && tg.get(0) == one)) {
            f.count("behind him");
            f.say(What.TAKES_ALONE).on(one).other(e).line("    " + one.name + " takes " + e.name + "'s blow alone");
            tg = List.of(one);
        }
        Map<Unit, Double> shares = null;
        for (Thing th : Field.things(band, Thing.Kind.HELD)) {
            if (!tg.contains(th.by) || th.body == e) continue;
            f.ends(th, 1);
            f.count("held body");
            f.tell(What.IN_THE_WAY, th.by, th.src).on(th.body).other(th.by).say(th.body.name + " stands in the way");
            tg = new ArrayList<>(tg);
            Collections.replaceAll(tg, th.by, th.body);
            shares = new IdentityHashMap<>();
            shares.put(th.body, th.x);
        }
        boolean front = false;
        for (Unit p : tg) front |= p.stands() == UnitDef.Rank.FRONT;
        if (melee && !s.leap && front) {
            for (Thing th : Field.things(band, Thing.Kind.WALL)) {
                int took = e.big ? th.n : 1;
                th.n -= took;
                f.count("walled");
                f.tell(What.COUNTS, th.by, th.src).thing(th).on(e).n(th.n).m(took).say("takes " + e.name + "'s " + s.name + " (" + th.n + " left)");
                if (th.n <= 0) f.ends(th, 1);
                if (!e.big) return null;
                shares = new IdentityHashMap<>();
                for (Unit p : tg) shares.put(p, 0.5);
            }
        }
        return new Way(s, tg, shares);
    }

    /**
     * An enemy's attack: its barbs bite as it begins; what it meets on its way; its roll; then what was called by it, the marks
     * that last one attack go, and who was brought low may act at once (LAST_STRAW).
     */
    static void enemyBlow(Unit e, List<Unit> tg, Skill s, Field f) {
        Mark barb = e.worn.get(Mark.BARB);
        if (barb != null) {
            for (int i = 0; i < barb.n; i++) {
                if (e.hp <= 0) continue;
                f.count("barb");
                Harm.harm(barb.by, e, barb.x * barb.by.power * barb.by.out, f, barb.src, "bleeds", null);
            }
            if (--barb.left <= 0) f.shed(e, Mark.BARB, 0);
            f.whole();
            if (e.hp <= 0) return;
        }
        double[] was = new double[e.opp.size()];
        for (int i = 0; i < was.length; i++) was[i] = e.opp.get(i).hp / (double) e.opp.get(i).maxHp;
        Way way = onItsWay(e, s, tg, f);
        if (way != null && e.hp > 0) {
            Cast c = null;
            if (way.shares != null) {
                c = new Cast(e, null, false);
                c.shares = way.shares;
                c.mains = Collections.newSetFromMap(new IdentityHashMap<>());
                c.mains.addAll(way.tg);
            }
            f.log.action(e, way.s, way.s.target == Skill.Target.ALL ? null : way.tg.get(0));
            Attack.attack(f, e, way.tg, way.s, false, c);
        }
        f.whole();
        if (s.target == Skill.Target.ONE) f.shed(e, Mark.GOADED, 1);
        for (int i = 0; i < was.length; i++) {
            Unit p = e.opp.get(i);
            if (p.hero && p.hp > 0 && p.grown != null) lastStraw(p, was[i], f);
        }
        f.whole();
    }

    /**
     * Once a fight, an attack that brings him under half his health and leaves him standing: he acts at once, no mana flowing in
     * (LAST_RUSH: twice); from step 3 once more, under a fifth.
     */
    private static void lastStraw(Unit p, double was, Field f) {
        int w = Grown.step(p, Own.LAST_STRAW);
        double now = p.hp / (double) p.maxHp;
        boolean first = w >= 1 && !p.notes.straw && now < 0.5 && 0.5 <= was, second = w >= 3 && !p.notes.straw2 && now < 0.2 && 0.2 <= was;
        if (!first && !second) return;
        if (first) p.notes.straw = true;
        else p.notes.straw2 = true;
        f.count("last straw");
        f.tell(What.ACTS_NOW, p, Grown.cardOf(p, Own.LAST_STRAW)).on(p).say("he acts at once");
        f.todo.add(() -> f.rounds.actNow(p, Grown.own(p, Own.LAST_RUSH) != 0 ? 2 : 1, true));
    }

    /**
     * Hot Blood, in the turn of an Onrush: an enemy felled by his own action since the count before gives the use back (once a
     * turn), from step 2 a third action (once), from step 3 one for each such action.
     */
    static int moreActions(Unit u, int felled, Field f) {
        int w = Grown.step(u, Own.HOT_BLOOD);
        if (w == 0 || u.notes.felled <= felled) return 0;
        boolean first = u.notes.hot != f.turn;
        u.notes.hot = f.turn;
        String src = Grown.cardOf(u, Own.HOT_BLOOD);
        if (first && u.classPower != null && u.uses < u.usesMax) {
            u.uses++;
            f.count("hot blood");
            f.tell(What.POWER_KEPT, u, src).on(u).word("Onrush").say("the Onrush is not used up");
        }
        if (w >= 3 || w == 2 && first) {
            f.tell(What.ONE_MORE, u, src).on(u).say("one more action");
            return 1;
        }
        return 0;
    }

    /**
     * Called out: it strikes at once at the one who called it, a hasty blow of x of its Power (a caster's of its Magic, against
     * Ward), Clumsy, no status; that was its next action, and the move it showed waits.
     */
    static void hasty(Unit e, Unit u, double x, Field f, String src) {
        if (e.hp <= 0 || u.hp <= 0 || e.skip > 0 || e.cower > 0 || e.worn.containsKey(Mark.FROZEN) || Intent.omenOf(e) != null) return;
        boolean magic = e.magic > e.power;
        Move s = Move.plain(f.data.strike(), "Hasty Blow", d -> {
            d.mult = x;
            d.magic = magic;
            d.thrown = !magic;
        });
        f.count("provoked");
        f.tell(What.COMES_AT, u, src).on(e).other(u).say(e.name + " comes at him");
        f.wears(e, Mark.CLUMSY, Mark.UNTIL_USED, u, src);
        enemyBlow(e, List.of(u), s, f);
        if (e.hp > 0) e.skip = Math.max(e.skip, 1);
    }

    // ---- what is to come

    /** Will this enemy's next action do nothing (lost, shut in ice, its blow broken, walking back)? */
    static boolean idle(Unit e) {
        return e.skip > 0 || e.worn.containsKey(Mark.FROZEN) && !e.big || e.worn.containsKey(Mark.VOID) || Bodies.walks(e);
    }

    /** The moves an enemy shows as they will come: none from its next action if that is lost. */
    static List<Intent> will(Unit e) {
        List<Intent> its = e.intents;
        for (Intent it : its) {
            if (!it.told || !it.broken) continue;
            its = new ArrayList<>(its);
            its.removeIf(x -> x.told && x.broken);
            break;
        }
        if (its.isEmpty() || e.worn.isEmpty() && e.skip <= 0 && e.at == null) return its;
        Skill s = its.get(0).skill;
        boolean lost = idle(e) || e.worn.containsKey(Mark.TURNCOAT) && s.kind == Skill.Kind.ATTACK;
        if (!lost && (e.worn.containsKey(Mark.HUSH) || e.worn.containsKey(Mark.FLOAT))) {
            boolean blade = Dice.reach(e.field.k, e, s) == Dice.Reach.MELEE;
            lost = e.worn.containsKey(Mark.HUSH) && (s.omen || !blade) || e.worn.containsKey(Mark.FLOAT) && s.kind == Skill.Kind.ATTACK && blade;
        }
        return lost ? its.subList(1, its.size()) : its;
    }
}
