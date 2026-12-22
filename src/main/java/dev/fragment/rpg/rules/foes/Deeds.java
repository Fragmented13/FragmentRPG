package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricked.What;

import java.util.ArrayList;
import java.util.List;

/** A creature's action: what its trick makes of the move in hand, and what it does with how the blow was read. */
final class Deeds {
    private Deeds() { }

    /**
     * Is this action lost to the creature's own trick? (Its shown move waits.) One that was called back this round has shown none: it acts
     * from the next round on.
     */
    static boolean held(Unit e) {
        if (e.intents.isEmpty()) return true;
        if (e.trk != Trick.STUCK || !e.tk.on) return false;
        e.tk.on = false;
        e.ring.result.cowering++;
        e.ring.tell(What.PULLS_FREE, e);
        return true;
    }

    /** The move as it goes on, and at whom; null: it is done, or has come to nothing. */
    static Tricks.Turn begins(Unit e, Skill s, Unit at, Rng rng) {
        Ring ring = e.ring;
        State t = e.tk;
        if (s.kind != Skill.Kind.TRICK) {
            return s.kind == Skill.Kind.ATTACK ? attacks(e, s, at, rng) : new Tricks.Turn(s, at);       // Dark Mend, Howl and the like: today's
        }
        switch (((Act) s).doing) {
            case KNEEL -> {
                t.on = e.aura = true;
                ring.tell(What.KNEELS, e);
            }
            case CHANTS -> ring.tell(What.CHANTS, e);
            case REST, DRIFT -> ring.tell(What.RESTS, e, s.name);
            case SPORES -> {
                t.left = t.kind.count("turns");
                ring.tell(What.SPORES, e, t.what);
            }
            case SPROUT -> {
                if (e.stag) {                   // a Stagger stops it, and is spent
                    e.stag = false;
                    e.steady = ring.k.STEADY_TURNS;
                    ring.tell(What.SPROUT_LOST, e);
                } else {
                    t.left--;
                    Between.join(ring, "Root Spirit", e, t.kind.num("small"), false, true);
                }
            }
            case RISE -> {
                t.n = 2;
                ring.tell(What.RISES, e);
            }
            case PACK -> {
                t.left = 1;
                ring.tell(What.PACKS, e);
            }
            case FLEE -> {
                Between.leave(e);
                ring.tell(What.LEAVES, e);
            }
            case BELL -> {
                ring.tell(What.RINGS, e);
                Between.join(ring, "Goblin Food Bearer", e, 1.0, false, true);
            }
            case SERVE -> {
                Unit m = null;
                for (Unit x : ring.side) if (m == null && x.trk == Trick.FEAST && x.hp > 0) m = x;
                if (m != null) {
                    int dish = Stats.round(m.tk.kind.num("dish") * m.maxHp);
                    m.hp = Math.min(m.maxHp, m.hp + dish);
                    ring.tell(What.SERVES, e, m, dish, m.hp, null);
                }
                Between.leave(e);
                ring.tell(What.LEAVES, e);
            }
            case HATCH -> {
                Between.leave(e);
                ring.tell(What.HATCHES, e, Between.join(ring, "Void Crawler", e, 1.0, false, false));
            }
            case BURROW -> {
                e.at = UnitDef.Rank.UNDER;
                t.on = true;
                ring.tell(What.GOES_UNDER, e);
                t.who = ring.mover != null && ring.mover.hp > 0 ? ring.mover : null;
                ring.tell(t.who != null ? What.FEELS : What.FEELS_NOBODY, e, t.who);
            }
            case REACH -> Between.join(ring, "Void Tentacle", e, 1.0, false, true);
            case CALL -> {
                List<Unit> back = Next.callable(ring);
                if (!back.isEmpty() && Between.roomLeft(ring)) {
                    Unit f = back.get(back.size() - 1);
                    revive(ring, f, t.kind.num("back"));
                    ring.tell(What.CALLS_BACK, e, f, f.hp, 0, null);
                } else {
                    ring.tell(What.NOBODY_TO_CALL, e);
                }
            }
            case ATTACK -> throw new IllegalStateException(s.name);
        }
        return null;
    }

    private static Tricks.Turn attacks(Unit e, Skill s, Unit at, Rng rng) {
        Ring ring = e.ring;
        List<Unit> party = ring.party;
        State t = e.tk;
        t.read.clear();
        boolean gone = at == null || at.hp <= 0;
        switch (s.name) {
            case "Headsman" -> {
                return new Tricks.Turn(s, Next.aim(e, s, party, rng, true));
            }
            case "Stampede" -> {
                return new Tricks.Turn(s, gone || !Dice.inFront(at) ? Next.aim(e, s, party, rng, true) : at);
            }
            case "Void Ray" -> {
                return new Tricks.Turn(s, gone ? Next.aim(e, s, party, rng, true) : at);
            }
            case "From Below" -> {
                e.at = null;
                t.on = false;
                if (gone && Next.taunter(party) == null) {
                    ring.tell(What.FINDS_NOBODY, e);
                    return null;
                }
            }
            case "Goblin Toss" -> {
                Unit near = null, any = null;
                for (Unit x : e.team) {
                    if (x == e || x.hp <= 0 || x.big) continue;
                    if (any == null) any = x;
                    if (near == null && Next.inFrontRank(x)) near = x;
                }
                if (any == null) {              // nobody left to throw: he looks round, and the turn is gone
                    e.buffet = Math.max(e.buffet, 2);
                    ring.tell(What.LOOKS_ROUND, e);
                    return null;
                }
                t.who = near != null ? near : any;
                ring.tell(What.TOSSES, e, t.who);
            }
            case "Rake" -> {
                if (e.at != UnitDef.Rank.AMONG) return new Tricks.Turn(ring.move("Claw"), null);         // it was thrown out of there by something else than a hit
            }
            default -> { }
        }
        return new Tricks.Turn(s, at);
    }

    /** A fallen enemy stands again where it stood, at a share of its health, with nothing on it. */
    private static void revive(Ring ring, Unit f, double share) {
        int order = f.order;
        dev.fragment.rpg.rules.growth.Field field = f.field;
        f.reset(ring.k);
        f.order = order;
        if (field != null) dev.fragment.rpg.rules.growth.Hooks.joins(f, field);
        f.ring = ring;
        f.called = true;
        f.hp = Math.max(1, Stats.round(share * f.maxHp));
        if (f.affix == Unit.Affix.SPLITTING) f.affix = null;
        f.tk = State.fresh(f.tk.kind, f.trk);
        Next.look(f, true);
    }

    /** The bodies a move on one member reaches: that one, and down a line the one behind. A Mosshorn that runs into a guard stops there. */
    static List<Unit> along(Unit e, Skill s, Unit at) {
        if (s.area != Skill.Area.LINE) return List.of(at);
        if (e.trk == Trick.LINE && at.guard) {
            e.tk.on = true;
            return List.of(at);
        }
        List<Unit> out = new ArrayList<>(2);
        out.add(at);
        out.addAll(Dice.behind(at));
        return out;
    }

    /** A creature's attack is whole: what its trick does with how it was read ({@link State#read}). */
    static void ends(Unit e, Skill s) {
        if (e.trk == null || e.hp <= 0) return;
        Ring ring = e.ring;
        State t = e.tk;
        Unit p = null, met = null;                  // the first it hit, who still stands; the first it was read on
        boolean hit = false;
        for (int d : t.read.values()) hit |= d >= Dice.HIT;
        for (Unit x : ring.party) {
            Integer d = t.read.get(x.slot);
            if (d != null && met == null) met = x;
            if (d != null && d >= Dice.HIT && x.hp > 0 && p == null) p = x;
        }
        switch (s.name) {
            case "Spear Throw" -> {
                t.on = true;
                step(e, UnitDef.Rank.FRONT);
                ring.tell(What.ARMS, e);
            }
            case "Boot" -> {
                t.on = false;
                step(e, UnitDef.Rank.BACK);
                ring.tell(What.ARMED, e);
            }
            case "Silk Thread" -> {
                if (p == null) return;
                Unit by = Reach.tied(p);
                if (by != null && by != e) Blows.cut(by);           // another Spider's thread gives way
                t.who = p;
                p.tied = e;
                ring.tell(What.TIES, e, p);
            }
            case "Long Leap" -> {
                if (p == null || Dice.inFront(p)) return;
                e.at = UnitDef.Rank.AMONG;
                ring.tell(What.LANDS_AMONG, e);
            }
            case "Stampede" -> {
                if (!t.on) return;
                t.on = false;
                e.skip = Math.max(e.skip, 1);
                ring.tell(What.CRASHES, e, met);
            }
            case "Light Fingers" -> steals(e, p);
            case "Downstrike" -> {
                if (hit) return;
                t.on = true;
                ring.tell(What.STICKS, e);
            }
            case "Great Mace" -> {
                for (Unit x : new ArrayList<>(ring.side)) if (x != e && x.hp > 0 && x.stands() == e.stands()) Between.ownHarm(x, t.kind.num("own"), null);
            }
            case "Long Tongue" -> pulls(e, p);
            case "Goblin Toss" -> {
                Unit x = t.who;
                t.who = null;
                if (x == null || x.hp <= 0) return;
                Between.ownHarm(x, t.kind.num("tossed"), null);
                if (x.hp > 0 && x.steady == 0) x.stag = true;
            }
            case "Cold Hand" -> {
                t.on = true;
                ring.tell(What.SOLID, e);
            }
            case "Mountain Slam" -> {
                t.on = true;
                ring.tell(What.BENDS, e);
            }
            default -> { }
        }
    }

    /** It walks into a rank of its own side by itself: that is its place now. */
    private static void step(Unit e, UnitDef.Rank rank) {
        e.rank = rank;
        e.at = null;
    }

    private static void steals(Unit e, Unit p) {
        State t = e.tk;
        if (p == null) return;
        if (e.ring.supplies.potions > 0) {
            e.ring.supplies.potions--;
            t.what = "potion";
            t.n = 1;
        } else if (p.mana >= 1) {
            t.what = "mana";
            t.n = (int) p.mana;
            p.mana = 0;
        } else {
            return;
        }
        t.left = 2;
        t.who = p;
        e.ring.tell(What.STEALS, e, p, 0, 0, t.what.equals("potion") ? "a potion" : t.n + " mana");
    }

    private static void pulls(Unit e, Unit p) {
        if (p == null || Dice.inFront(p)) return;
        p.at = UnitDef.Rank.FRONT;
        p.pulled = true;
        e.tk.who = p;
        e.ring.tell(What.PULLED, e, p);
        for (Unit x : e.team) {                     // every blade still to come goes for him
            if (x == e || x.hp <= 0 || x.intents.isEmpty()) continue;
            Intent it = x.intents.get(0);
            if (it.skill.kind != Skill.Kind.ATTACK || it.skill.target != Skill.Target.ONE || it.target == null || it.target == p
                    || Dice.reach(e.ring.k, x, it.skill) != Dice.Reach.MELEE) continue;
            it.target = p;
            e.ring.tell(What.TURNS_TO, x, p);
            e.ring.shows(x, it);
        }
    }

    /** A creature's action is over, whatever became of it. */
    static void acted(Unit e, Skill s) {
        if (e.hp <= 0) return;
        State t = e.tk;
        if (e.trk == Trick.HATCHES) {
            t.left = Math.max(0, t.left - 1);
        } else if (e.trk != Trick.IRON) {
            return;
        } else if (s.name.equals("Furnace Spin")) {
            if (t.n > 0) {                          // broken or not, it is cold again (ice may have been before)
                t.n = 0;
                e.ring.tell(What.COOLS, e);
            }
        } else if (t.n < 3) {
            t.n++;
            e.ring.tell(What.HEATS, e, t.n);
        }
    }
}
