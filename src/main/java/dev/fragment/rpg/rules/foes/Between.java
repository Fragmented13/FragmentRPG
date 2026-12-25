package dev.fragment.rpg.rules.foes;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricked.What;
import dev.fragment.rpg.rules.growth.Hooks;

import java.util.ArrayList;
import java.util.List;

/** What happens between actions: who joins and who leaves, what being brought low changes, what a fall does, how a turn starts and ends. */
final class Between {
    private Between() { }

    // ---- who joins and who leaves

    static boolean roomLeft(Ring ring) {
        int n = 0;
        for (Unit f : ring.side) if (f.hp > 0) n++;
        return n < Foes.MOST;
    }

    /**
     * A creature joins like's side, made as that stage makes it, at a share of its health; it acts from the next round on. Null if the side
     * is full. by: like is told to have brought it.
     */
    static Unit join(Ring ring, String name, Unit like, double share, boolean big, boolean by) {
        if (!roomLeft(ring)) return null;
        Rules k = ring.k;
        Unit c = Unit.enemy(k, ring.data.enemy(name), like.madeAt, big ? k.BOSS : k.NORMAL, big, like.madeFor);
        double harder = like.power0 > 0 ? like.power / like.power0 : 1.0;       // the journey's own factor on its enemies' blows
        c.power *= harder;
        c.magic *= harder;
        if (like.hpx != 1.0) c.sturdier(like.hpx);                              // ... and on their health
        if (share != 1.0) c.hp = Math.max(1, Stats.round(share * c.maxHp));
        c.team = ring.side;
        c.opp = ring.party;
        c.ring = ring;
        c.order = like.order;
        c.slot = ring.party.size() + ring.side.size();
        if (like.field != null) Hooks.joins(c, like.field);
        ring.side.add(c);
        Next.look(c, true);
        if (by) ring.tell(What.JOINS, c, like);
        return c;
    }

    /** So many more come, of those the fight began with that are no big ones, in turn; nobody comes into a fight that is won. */
    static void reinforce(Ring ring, int n) {
        Unit like = null;
        List<String> names = new java.util.ArrayList<>();
        for (Unit f : ring.side) {
            if (like == null && f.hp > 0) like = f;
            if (!f.big && f.slot < ring.party.size() + ring.began) names.add(f.name);
        }
        if (names.isEmpty()) names.add(ring.side.get(0).name);
        for (int i = 0; like != null && i < n; i++) join(ring, names.get(i % names.size()), like, 1.0, false, true);
    }

    /** It is gone without having fallen: nobody felled it, and nothing that waits for a fall happens. */
    static void leave(Unit e) {
        e.hp = 0;
        e.gone = e.leftUs = true;
        e.killer = null;
        e.intents.clear();
        if (e.field != null) Hooks.leaves(e);
    }

    /** A share of a creature's full health, lost to its own side: no roll. */
    static void ownHarm(Unit e, double share, Unit by) {
        lose(e, Math.max(1, Stats.round(share * e.maxHp)), by, What.OWN_HURT);
    }

    private static void lose(Unit e, int n, Unit by, What what) {
        e.hp = Math.max(0, e.hp - n);
        e.cower = 0;
        e.unhurt = false;
        if (e.hp == 0) e.killer = by;
        e.ring.tell(what, e, null, n, e.hp, null);
        if (e.hp == 0 && e.field != null) Hooks.falls(e, by);
    }

    // ---- between actions

    /** A member's action is whole. The ground carries every step but a guard's: whoever is under it feels the last one. */
    static void moved(Unit u, boolean guard) {
        Ring ring = u.ring;
        if (!guard) ring.mover = u;
        else if (ring.mover == u) ring.mover = null;
        for (Unit e : ring.side) {
            State t = e.tk;
            if (e.trk == Trick.KNEEL && t.n == 1 && !t.had.contains(u.slot)) t.had.add(u.slot);      // one more of the band has had a turn while he kneels
            if (e.hp <= 0 || e.at != UnitDef.Rank.UNDER || (t.who == u) != guard) continue;
            t.who = guard ? null : u;
            ring.tell(t.who != null ? What.FEELS : What.FEELS_NOBODY, e, t.who);
            for (Intent it : e.intents) if (it.skill.name.equals("From Below")) aims(e, it, t.who);
        }
    }

    private static void aims(Unit e, Intent it, Unit at) {
        it.target = at;
        e.ring.shows(e, it);
    }

    /** After every action, before the falls are told: a creature brought low changes, a dropped bomb goes off, a mark moves on. */
    static void settle(Ring ring) {
        for (Unit e : new ArrayList<>(ring.side)) {
            State t = e.tk;
            boolean drawn = e.trk == Trick.STONE && t.left <= 0;
            if (e.trk == null || e.gone || e.hp <= 0 && e.trk != Trick.FUSE && !drawn) continue;        // felled: but a lit bomb is dropped all the same, and a blade that is out sets it free
            switch (e.trk) {
                case KNEEL -> kneels(e);
                case FEAST -> {
                    if (t.on || e.hp > (e.enrage != 0 ? e.enrage : 0.5) * e.maxHp) break;
                    t.on = true;
                    t.n = 0;
                    ring.tell(What.ENOUGH, e);
                }
                case FUSE -> bomb(e);
                case STONE -> {
                    if (!drawn) break;
                    leave(e);
                    ring.giant = t.who;
                    ring.tell(What.FREED, e, t.who);
                    outOfTheWound(e);
                }
                case WEAKEST -> {
                    for (Intent it : e.intents) {
                        if (!it.skill.name.equals("Headsman")) continue;
                        Unit at = Next.taunter(ring.party);
                        if (at == null) at = Next.weakest(e, ring.party);
                        if (it.target == at) continue;
                        if (at != null) ring.tell(What.HANGS_OVER, e, at);
                        aims(e, it, at);
                    }
                }
                case STARE -> Next.look(e, true);
                case WITHIN -> {
                    Next.look(e, true);
                    if (t.on || e.hp > e.enrage * e.maxHp) break;
                    t.on = true;                    // from here on nothing stands before it: whoever is left with a sword alone can end it (Dec 23)
                    for (Unit x : new ArrayList<>(ring.side)) if (x.trk == Trick.WAY && x.hp > 0) lose(x, x.hp, null, What.OWN_HURT);
                }
                case THREAD -> {
                    if (t.who != null && t.who.hp <= 0) Blows.cut(e);
                }
                default -> { }
            }
        }
        if (ring.k.LAST != 1.0) alone(ring);
    }

    /** (LAST) Who is left alone hits harder and is hit harder: from the next action on, never within the blow that felled the other. */
    private static void alone(Ring ring) {
        Unit one = null;
        int up = 0;
        for (Unit p : ring.party) if (p.hp > 0) {
            one = p;
            up++;
        }
        boolean fight = false;
        for (Unit e : ring.side) fight |= e.hp > 0;
        if (up != 1 || ring.party.size() < 2 || !fight) one = null;
        if (one == ring.last) return;
        ring.last = one;
        if (one != null) ring.tell(What.LAST, one);
    }

    private static void kneels(Unit e) {
        State t = e.tk;
        if (t.n == 0 && e.enrage > 0 && e.hp <= e.enrage * e.maxHp) {
            t.n = 1;
            t.had.clear();
            e.ring.tell(What.FALLS_TO_HIS_KNEES, e);
            e.ring.shows(e, Next.down(e));
        } else if (t.n == 1 && !e.intents.isEmpty()) {
            String now = Next.down(e);
            if (e.intents.size() != 1 || !e.intents.get(0).skill.name.equals(now)) e.ring.shows(e, now);
        }
    }

    /** One hit on who holds a lit bomb, or its fall: it is dropped, and goes off in its own rank. */
    private static void bomb(Unit e) {
        Ring ring = e.ring;
        Intent lit = null;
        for (Intent it : e.intents) if (lit == null && it.skill.name.equals("Lit Bomb")) lit = it;
        boolean broken = lit != null && (e.hp <= 0 || lit.told && lit.broken);
        if (broken && !e.tk.on) {
            Unit by = e.buffetBy >= 0 && e.buffetBy < ring.party.size() ? ring.party.get(e.buffetBy) : null;
            ring.tell(What.DROPS_IT, e);
            for (Unit x : new ArrayList<>(ring.side)) if (x.hp > 0 && x.stands() == e.stands()) ownHarm(x, e.tk.kind.num("own"), by);
        }
        e.tk.on = broken;
    }

    /** The second half of the last fight: what sat in the giant's chest climbs out, with two Tentacles in the way. */
    private static void outOfTheWound(Unit e) {
        Unit eye = join(e.ring, "Great Void Eye", e, 1.0, true, true);
        for (int i = 0; i < 2; i++) join(e.ring, "Void Tentacle", eye != null ? eye : e, 1.0, false, true);
    }

    /** One creature has fallen: what its fall does. */
    static void fell(Unit f) {
        Ring ring = f.ring;
        State t = f.tk;
        ring.fallen.add(f);
        if (f.trk != null) switch (f.trk) {
            case THREAD -> {
                if (t.who != null) Blows.cut(f);
            }
            case SPORES -> {
                if (t.left <= 0) break;
                t.left = 0;
                ring.tell(What.SETTLED, f);
            }
            case PULLS -> {
                if (t.who != null && t.who.pulled) letGo(t.who);
            }
            case LOOT -> givesBack(f);
            case DISH -> {
                double share = 0.0;
                for (Unit x : ring.side) if (x.trk == Trick.FEAST) {
                    share = x.tk.kind.num("share");
                    break;
                }
                for (Unit p : ring.party) if (p.hp > 0) p.hp = Math.min(p.top(), p.hp + Stats.round(share * p.maxHp));
                ring.tell(What.THE_BAND_EATS, f);
            }
            case INSIDE -> {
                if (!t.on) join(ring, "Void Larva", f, 1.0, false, true);
            }
            case STONE -> {
                ring.tell(What.RUBBLE, f);
                outOfTheWound(f);
            }
            default -> { }
        }
        for (Unit x : new ArrayList<>(ring.side)) {
            if (x.trk != Trick.NERVE || x.hp <= 0 || x.tk.on) continue;
            x.tk.on = true;
            x.cower = Math.max(x.cower, 1);
            ring.tell(What.SCARED, x);
        }
    }

    /** A thief felled in time: what it took, and more. */
    private static void givesBack(Unit f) {
        State t = f.tk;
        if (t.what == null) return;
        boolean potion = t.what.equals("potion");
        int n = t.n;
        if (potion) {
            int had = f.ring.supplies.potions;
            n = Math.min(f.ring.k.POTIONS_MAX, had + 1 + t.kind.count("bonus")) - had;
            f.ring.supplies.potions = had + n;
        } else if (t.who.hp > 0) {
            t.who.mana = Math.min(t.who.maxMana, t.who.mana + n);
        }
        f.ring.tell(What.LOOT_BACK, f, potion ? Plates.many(n, "potion") : n + " mana");
    }

    private static void letGo(Unit p) {
        if (p.at == UnitDef.Rank.FRONT) p.at = null;       // one who ran out of reach meanwhile stays out
        p.pulled = false;
        p.ring.tell(What.STEPS_BACK, p);
    }

    // ---- turns

    /** Before a unit's upkeep. A member in spores gets no mana this turn. A creature's: spores settle, its spirits feed Hedera, the giant straightens up, the Spectre is mist again. */
    static void turnStarts(Unit u) {
        if (u.side == Unit.PARTY) {
            flowsAgain(u);
            if (Reach.inSpores(u)) {
                u.flowWas = u.flow;
                u.flow = 0.0;
            }
            return;
        }
        State t = u.tk;
        if (u.trk != null) switch (u.trk) {
            case SPORES -> {
                if (t.left > 0 && --t.left == 0) u.ring.tell(What.SETTLED, u);
            }
            case FED -> feeds(u);
            case STONE -> {
                if (!t.on) break;
                t.on = false;
                u.ring.tell(What.STRAIGHTENS, u);
            }
            case MIST -> {
                if (!t.on) break;
                t.on = false;
                u.ring.tell(What.FADES, u);
            }
            default -> { }
        }
    }

    private static void feeds(Unit u) {
        if (u.burnT != 0) return;
        int n = Stats.round(u.tk.kind.num("feed") * u.maxHp), times = u.tk.kind.count("times");
        for (Unit x : u.team) {
            if (x.hp <= 0 || x.trk != Trick.SPORES || u.hp >= u.maxHp || x.tk.fed >= times) continue;
            u.hp = Math.min(u.maxHp, u.hp + n);
            x.tk.fed++;
            u.ring.tell(What.FED, u, x, n, u.hp, null);
            if (x.tk.fed >= times) u.ring.tell(What.DRY, x);
        }
    }

    static void flowsAgain(Unit u) {
        if (Double.isNaN(u.flowWas)) return;
        u.flow = u.flowWas;
        u.flowWas = Double.NaN;
    }

    /**
     * A member's turn is over: mana flows again; one the Toad pulled steps back; the Burner's fire on him goes out if he guarded, and else
     * jumps to one beside him who does not burn.
     */
    static void turnEnds(Unit u) {
        flowsAgain(u);
        if (u.hp <= 0) return;
        if (u.pulled) {
            for (Unit e : u.opp) if (e.trk == Trick.PULLS && e.tk.who == u) e.tk.who = null;
            letGo(u);
        }
        if (!u.lit) return;
        if (u.burnT <= 0) {
            u.lit = false;
        } else if (u.guard) {
            u.lit = false;
            u.burnT = 0;
            u.ring.tell(What.OUT, u);
        } else {
            int i = u.team.indexOf(u);
            Unit near = null, mate = null;
            for (int j = i - 1; j <= i + 1; j += 2) {
                Unit p = j >= 0 && j < u.team.size() ? u.team.get(j) : null;
                if (p == null || p.hp <= 0 || p.burnT > 0) continue;
                if (near == null) near = p;
                if (mate == null && Dice.inFront(p) == Dice.inFront(u)) mate = p;
            }
            Unit p = mate != null ? mate : near;
            if (p == null) return;
            p.burnT = 2;
            p.burnD = u.burnD;
            p.burnBy = u.burnBy;
            p.lit = true;
            u.ring.tell(What.JUMPS, u, p);
        }
    }

    /** The giant that stands with the band tears at whoever stands in their front rank. */
    static void roundStarts(Ring ring) {
        if (ring.giant == null) return;
        double help = ring.foes.creature("Void Guardian").num("help");
        List<Unit> front = Dice.front(ring.side);
        for (Unit e : front) if (e.hp > 0) lose(e, Math.max(1, Stats.round(help * e.maxHp)), ring.giant, What.HELPS);
    }
}
