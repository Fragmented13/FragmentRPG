package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.List;

/** Damage without a roll, mends, shields and their traits, statuses, falls (the model's section 5). */
final class Harm {
    private Harm() { }

    // ---- ills, as a set of bits: the statuses, then what only growth lays

    static final int BURN = 1, CHILL = 2, BUFFET = 4, STAGGER = 8, DAZZLE = 16, CLUMSY = 32, BARB = 64, CRACKED = 128;
    /** Their names, in the order they are told. */
    static final List<String> ILLS = List.of("burn", "chill", "buffet", "stagger", "dazzle", Mark.CLUMSY, Mark.BARB, Mark.CRACKED);

    /** The ills a body has. */
    static int ills(Unit t) {
        int out = (t.burnT > 0 ? BURN : 0) | (t.chill > 0 ? CHILL : 0) | (t.buffet > 0 ? BUFFET : 0) | (t.stag ? STAGGER : 0) | (t.dazzle > 0 ? DAZZLE : 0);
        if (!t.worn.isEmpty()) {
            if (t.worn.containsKey(Mark.CLUMSY)) out |= CLUMSY;
            if (t.worn.containsKey(Mark.BARB)) out |= BARB;
            if (t.worn.containsKey(Mark.CRACKED)) out |= CRACKED;
        }
        return out;
    }

    static int mask(List<String> names) {
        int out = 0;
        for (String s : names) {
            int i = ILLS.indexOf(s);
            if (i < 0) throw new IllegalArgumentException("no ill is named " + s);
            out |= 1 << i;
        }
        return out;
    }

    // ---- damage

    /** One bite of a Burn of u's. */
    static int bite(Field f, Unit u) {
        return Math.max(1, Stats.round(f.k.BURN_MULT * u.magic * u.out));
    }

    /** Damage reaches a unit: its shield soaks before its health; who cowers is freed when it is hurt. */
    static void deal(Unit t, double dmg, Unit by) {
        double soak = Math.min(t.shield, dmg);
        t.shield -= soak;
        int was = t.hp;
        t.hp = Math.max(0, t.hp - Stats.round(dmg - soak));
        t.lowest = Math.min(t.lowest, t.hp / (double) t.maxHp);
        t.unhurt = false;
        if (t.hp < was) t.cower = 0;
        if (was > 0 && t.hp == 0) t.killer = by;
    }

    /**
     * n damage reaches t: its shield soaks first, then its health falls; then what catches a fall: a stance in which nobody
     * can fall, or a clinging hero's own (CLING); then a shield that mends by what it soaked, and a shield that is spent
     * ends. What the shield took.
     */
    static double lower(Unit t, double n, Unit by, Field f) {
        double had = t.shield;
        Aegis ag = t.aegis;
        deal(t, n, by);
        double took = had - t.shield;
        if (t.hp == 0 && t.side == Unit.PARTY) {
            Thing th = Field.stance(t.team, Words.Stance.UNDYING);
            if (th != null) {
                t.hp = 1;
                t.killer = null;
                f.count("caught");
                f.tell(What.CAUGHT, th.by, th.src).on(t).word("undying").say(t.name + " cannot fall (1 left)");
            } else if (t.hero && t.notes.clung < Grown.step(t, Own.CLING)) {
                t.hp = 1;
                t.killer = null;
                t.notes.clung++;
                f.count("caught");
                f.say(What.CAUGHT).on(t).word("cling").line("    " + t.name + " clings on (1 left)");
            } else if (f.k.things()) {
                Gear.catches(t, f, false);              // (THINGS) one more turn first
            }
        }
        if (ag != null && took > 0) {
            ag.took += took;
            if (ag.soak != 0 && t.hp > 0) {
                int was = t.hp;
                mend(f, ag.by, t, Stats.round(took * ag.soak), 0);
                f.count("soaked", t.hp - was);
                f.tell(What.MENDED, ag.by, ag.src).on(t).n(t.hp - was).m(t.hp).word("soak").say(t.name + " mended by what it stopped (" + t.hp + ")");
            }
            if (t.shield <= 0.0) shieldEnds(t, true, 0.0, f);
        }
        return took;
    }

    /**
     * Damage with no roll of its own (never under 1): off a shield first, then the health. It puts a Zombie down for good: only
     * a roll leaves one standing. word: how it is told ({@link What#HARM}); b: the blow it came with, for a fall's own rows.
     */
    static int harm(Unit u, Unit t, double amt, Field f, String src, String word, Blow b) {
        if (t.hp <= 0 || amt <= 0) return 0;
        int n = Math.max(1, Stats.round(amt));
        lower(t, n, u, f);
        f.count("harm:" + src, n);
        String what = switch (word) {
            case "bleeds" -> "bleeds for " + n;
            case "link" -> "suffers " + n + " with it";
            case "carried" -> "takes the " + n + " left over";
            case "fire", "light" -> "stands in the " + word + ": takes " + n;
            default -> "takes " + n;
        };
        f.tell(What.HARM, u, src).on(t).n(n).m(t.hp).word(word).say(t.name + " " + what + " (" + t.hp + " left)");
        fallen(t, u, f, b);
        return n;
    }

    static int harm(Unit u, Unit t, double amt, Field f, String src) {
        return harm(u, t, amt, f, src, "hit", null);
    }

    /** Damage with no roll but an element: less on a body that resists it, more on one that is weak to it. */
    static double natured(Field f, Unit t, double amt, Skill.Element el) {
        return f.k.ELEMENTS == 0 ? amt : amt * ((t.resist.contains(el) ? f.k.RESIST_DMG : 1.0) * (t.weak.contains(el) ? f.k.WEAK_DMG : 1.0));
    }

    /** So many bites at the most are left of a Burn that is spent at once (one may have no end). */
    static final int BURN_LEFT = 4;

    static int burnLeft(Unit t) {
        return Math.min(BURN_LEFT, t.burnT);
    }

    /** Burn that lands now: off the health, past a shield, as a Burn's own bite is; it frees one that cowers. */
    static void burns(Unit u, Unit t, int n, Field f, String src, Blow b) {
        t.hp = Math.max(0, t.hp - n);
        t.cower = 0;
        if (t.hp == 0) t.killer = u;
        f.count("harm:" + src, n);
        f.tell(What.BURNS, u, src).on(t).n(n).m(t.hp).say(t.name + " burns for " + n + " now (" + t.hp + " left)");
        fallen(t, u, f, b);
    }

    /**
     * A body that stands no more is told of once, whatever felled it. An enemy's, in this order: whoever held its place steps
     * back; what waited on it goes off or dives on (when the move in hand is whole); its quarry's mark pays and jumps; the
     * rows of falls, hero by hero in seat order; the Follow Shots an ally's kill calls. A member's: what it laid ends.
     */
    static void fallen(Unit t, Unit by, Field f, Blow b) {
        if (t.hp > 0 || t.notes.fell) return;
        t.notes.fell = true;
        Thing lit = f.groundUnder(t, Words.Ground.FIRE);
        int had = ills(t) | (t.notes.burn0 > 0 || lit != null ? BURN : 0);
        if (t.side == Unit.PARTY) {
            for (Thing th : new ArrayList<>(t.things)) f.ends(th, 0);
            if (t.at == UnitDef.Rank.AWAY) t.at = null;
            if (f.k.things()) Gear.friendFalls(t, by, f);
            return;
        }
        f.gone.add(t);
        t.notes.litBy = lit != null ? lit.by : null;
        Bodies.home(t, f);
        for (Unit h : t.opp) {
            if (h.hp <= 0) continue;
            for (Thing th : new ArrayList<>(h.things)) {
                if (th.body != t) continue;
                if (th.kind == Thing.Kind.PERCH) {
                    f.ends(th, 1);
                    f.todo.add(() -> Throws.dive(h, th.s, t, f, th.src));
                } else if (th.kind == Thing.Kind.CAST && th.s.early) {
                    f.ends(th, 1);
                    f.todo.add(() -> Throws.lands(h, th, f));
                }
            }
        }
        Hits.markFalls(t, by, f);
        for (Unit h : t.opp) {
            if (h.hp <= 0 || h.grown == null || h.grown.quiet()) continue;
            Blow x = new Blow(h, t, null, null, had);
            x.by = by;
            Rows.event(h, Words.When.FALLS, x, f);
        }
        Hits.followKill(t, by, f);
    }

    /** An ally stands again: its fall is over. */
    static void up(Unit p) {
        p.notes.fell = false;
    }

    // ---- mends and shields

    /** A share more on the heals u makes (a card's "heal"): 1.0 with none. */
    static double mendMore(Unit u) {
        double h = Param.ustat(u, "heal", 0);
        return h != 0 ? 1.0 + h : 1.0;
    }

    static double shieldMore(Unit u) {
        double h = Param.ustat(u, "shield", 0);
        return h != 0 ? 1.0 + h : 1.0;
    }

    /** h mends p. With OVERHEAL_SHIELD (or the move's own, the larger holds) what heals past full is a shield, up to that share of p's health. */
    static void mend(Field f, Unit h, Unit p, int amt, double overheal) {
        int over = p.hp + amt - p.top();
        p.hp = Math.min(p.top(), p.hp + amt);
        double o = Param.param(f.k, h, "OVERHEAL_SHIELD");
        if (overheal != 0) o = Math.max(o, overheal);
        if (o != 0 && over > 0) {
            p.shield = Math.max(p.shield, Math.min((double) over, o * p.maxHp));
            p.shieldT = Math.max(p.shieldT, 2);
        }
    }

    /** A mend that is told: u's, on p. */
    static void restore(Unit u, Unit p, int amt, Field f, String src) {
        if (amt <= 0 || p.hp <= 0) return;
        int was = p.hp;
        mend(f, u, p, amt, 0);
        f.count("mend:" + src, p.hp - was);
        f.tell(What.MENDED, u, src).on(p).n(p.hp - was).m(p.hp).say(p.name + " mended (" + p.hp + ")");
    }

    /** A shield on an ally: the larger holds and the longer time; its traits are the newer one's. s: the move that gives it, or null. */
    static void shield(Unit u, Unit t, double amt, int turns, String src, Move s) {
        t.shield = Math.max(t.shield, amt);
        t.shieldT = Math.max(t.shieldT, s != null && s.grow != 0 ? 99 : turns);
        if (s != null) t.aegis = Aegis.any(s) ? new Aegis(s, u, src, t.shield, turns) : null;
    }

    /** The traits of the shield a member bears now, or null: none, or it is spent. */
    static Aegis aegis(Unit t) {
        return t.aegis != null && t.shield > 0 ? t.aegis : null;
    }

    /**
     * A shield with traits ends, broken or out of turns. It bursts over their front rank for its share of what it took; run
     * out, what was left of it mends its bearer; broken, it goes on to the most hurt other ally at its share of what it was,
     * for as long as it was given, and goes on no further.
     */
    static void shieldEnds(Unit t, boolean broken, double left, Field f) {
        Aegis ag = t.aegis;
        t.aegis = null;
        if (ag == null) return;
        t.shield = 0.0;
        t.shieldT = 0;
        Unit u = ag.by;
        if (ag.burst != 0 && ag.took > 0) {
            f.count("burst");
            f.tell(What.SHIELD_BURSTS, u, ag.src).on(t).word(broken ? "broken" : "over")
                    .say(t.name + "'s shield " + (broken ? "breaks over" : "falls on") + " their front rank");
            for (Unit e : Dice.front(u.opp)) harm(u, e, ag.took * ag.burst, f, ag.src);
        }
        if (ag.leftover != 0 && !broken && left >= 1.0 && t.hp > 0) {
            int was = t.hp;
            mend(f, u, t, Stats.round(left), 0);
            f.count("leftover");
            f.tell(What.MENDED, u, ag.src).on(t).n(t.hp - was).m(t.hp).word("leftover").say("what is left mends " + t.name + " (" + t.hp + ")");
        }
        if (ag.wander != 0 && broken) {
            Unit p = null;
            for (Unit x : t.team) if (x != t && x.hp > 0 && (p == null || Bodies.needs(x, p) < 0)) p = x;
            double amt = ag.full * ag.wander;
            if (p != null && amt >= 1.0) {
                p.shield = Math.max(p.shield, amt);
                p.shieldT = Math.max(p.shieldT, ag.turns);
                p.aegis = new Aegis(ag, p.shield);
                f.count("wander");
                f.tell(What.SHIELD_JUMPS, u, ag.src).on(p).other(t).n((int) amt).say("half of it jumps to " + p.name);
            }
        }
    }

    // ---- statuses

    /** A status of u's on a body, told as the card's or form's own line. A Stagger waits for one that is steady. A Burn counts its flames. */
    static void give(Unit u, Unit t, String s, int turns, Field f, String src) {
        if (t.hp <= 0) return;
        if (s.equals(Mark.CLUMSY)) {
            clumsy(u, t, f, src);
            return;
        }
        boolean lit = t.burnT > 0;
        int now = turns;
        switch (s) {
            case "stagger" -> {
                if (t.steady > 0) return;
                t.stag = true;
                t.stagBy = u.slot;
            }
            case "dazzle" -> {
                t.dazzle = Math.max(t.dazzle, turns);
                t.dazzleBy = u.slot;
            }
            default -> {
                if (s.equals("burn")) now += Grown.step(u, Own.BURN_MORE);
                lay(f, u, t, s, now);
            }
        }
        f.tell(What.STATUS, u, src).on(t).word(s).n(now).say(t.name + ": " + s);
        if (!s.equals("dazzle")) laid(u, t, s, s.equals("burn") && lit, f);
    }

    /** A Burn, a Chill or a Buffet laid by u: a Burn burns as u's own does. */
    static void lay(Field f, Unit u, Unit t, String s, int turns) {
        switch (s) {
            case "burn" -> {
                t.burnT = Math.max(t.burnT, turns);
                t.burnD = Math.max(t.burnD, f.k.BURN_MULT * u.magic * u.out);
                t.burnBy = u.slot;
            }
            case "chill" -> {
                t.chill = Math.max(t.chill, turns);
                t.chillBy = u.slot;
            }
            case "buffet" -> {
                t.buffet = Math.max(t.buffet, turns);
                t.buffetBy = u.slot;
            }
            default -> throw new IllegalArgumentException("no status is named " + s);
        }
    }

    /**
     * A status of u's has landed on an enemy: a Burn counts its flames (lit: it burned before), a Chill holds a die over it
     * (HELD_DIE), a Stagger does what it does there. (A move's own Dazzle, which only a borrowed light has, is laid here.)
     */
    static void laid(Unit u, Unit t, String s, boolean lit, Field f) {
        switch (s) {
            case "dazzle" -> {
                t.dazzle = Math.max(t.dazzle, 2);
                t.dazzleBy = u.slot;
            }
            case "burn" -> burned(u, t, lit, f);
            case "chill" -> {
                if (u.hero && Grown.step(u, Own.HELD_DIE) != 0) hold(u, t, f, Grown.cardOf(u, Own.HELD_DIE));
            }
            case "stagger" -> staggered(t, u, f);
            default -> { }
        }
    }

    /** The enemy's next d20 is rolled now and hangs over it: its next roll is that die, one die, no second. */
    static void hold(Unit u, Unit t, Field f, String src) {
        if (t.hp <= 0 || t.fate != 0 || t.side != Unit.ENEMIES) return;
        t.fate = f.rng.d20();
        t.notes.held = src;
        f.count("die held");
        f.tell(What.DIE_HELD, u, src).on(t).n(t.fate).say(t.name + "'s next die is a " + t.fate);
    }

    /** An enemy's d20 outside an attack: the die that is held over it, else a new one. */
    static int itsDie(Unit t, Field f) {
        if (t.fate == 0) return f.rng.d20();
        int n = t.fate;
        t.fate = 0;
        return n;
    }

    /** A Burn of u's has been laid on a body: with BURN_FLAMES a burning one gets a flame more, each a full bite, all on one clock. */
    static void burned(Unit u, Unit t, boolean was, Field f) {
        Unit by = u.cast != null ? u.cast.s.lender : null;         // borrowed fire burns as its lender's would
        if (by != null) t.burnD = Math.max(t.burnD, f.k.BURN_MULT * by.magic * by.out);
        int most = u.hero ? Grown.step(u, Own.BURN_FLAMES) : 1;
        if (most > 1) {
            int n = Math.min(most, (was ? t.notes.flames : 0) + 1);
            t.notes.flames = n;
            t.burnD = Math.max(t.burnD, n * f.k.BURN_MULT * u.magic * u.out);
            f.tell(What.FLAMES, u, Grown.cardOf(u, Own.BURN_FLAMES)).on(t).n(n).quiet();
        }
    }

    /**
     * A Stagger has landed: it breaks a told blow; on broken ground its bearer falls: the Stagger is spent, its next action
     * lost, and it is steady (a big one keeps both, and its next move is weaker).
     */
    static void staggered(Unit t, Unit u, Field f) {
        if (!t.stag) return;
        Intent o = f.k.omens() ? Intent.omenOf(t) : null;
        if (o != null) breakTold(t, o, u, f, false);
        Thing th = f.groundUnder(t, Words.Ground.BROKEN);
        if (th != null) {
            f.count("fell on broken ground");
            if (!t.big) {
                t.stag = false;
                t.steady = f.k.STEADY_TURNS;
            }
            loseTurn(th.by, t, f, th.src, "falls on the broken ground");
        }
    }

    /** A told blow is broken: by its pips, or by a Stagger or a card. */
    static void breakTold(Unit t, Intent o, Unit u, Field f, boolean pips) {
        o.broken = true;
        t.buffet = Math.max(t.buffet, 2);
        t.buffetBy = u.slot;
        if (pips) f.fight.result.omenPips++;
        else f.fight.result.omenStaggers++;
        f.log.omenBroken(t, o);
    }

    /** A body's next action is lost and the move it showed waits; a big one keeps it and its next move does TOPPLE_BOSS of its damage. */
    static void loseTurn(Unit u, Unit t, Field f, String src, String how) {
        if (t.hp <= 0) return;
        f.tell(What.LOSES_TURN, u, src).on(t).n(t.big ? 1 : 0).word(how)
                .say((how == null ? t.name + " loses its next action" : how.startsWith("'s") ? t.name + how : t.name + " " + how) + (t.big ? ": its next move is weaker" : ""));
        if (t.big) t.topcut = f.k.TOPPLE_BOSS;
        else t.skip = Math.max(t.skip, 1);
    }

    /** Ills taken off a body: "all", some by name, or "one" (the one with the most turns left); the names of those it had. */
    static List<String> clear(Unit t, List<String> which) {
        int mine = ills(t);
        List<String> have = new ArrayList<>();
        for (int i = 0; i < ILLS.size(); i++) if ((mine & 1 << i) != 0) have.add(ILLS.get(i));
        if (which.equals(List.of("one"))) {
            String most = null;
            int left = 0;
            for (String s : have) {
                int n = switch (s) {
                    case "burn" -> t.burnT;
                    case "chill" -> t.chill;
                    case "buffet" -> t.buffet;
                    case "dazzle" -> t.dazzle;
                    default -> 1;
                };
                if (most == null || n > left) {
                    most = s;
                    left = n;
                }
            }
            have = most == null ? List.of() : List.of(most);
        } else if (!which.equals(List.of("all"))) {
            have.removeIf(s -> !which.contains(s));
        }
        for (String s : have) {
            switch (s) {
                case "burn" -> t.burnT = 0;
                case "chill" -> t.chill = 0;
                case "buffet" -> t.buffet = 0;
                case "stagger" -> t.stag = false;
                case "dazzle" -> t.dazzle = 0;
                default -> t.worn.remove(s);
            }
        }
        return have;
    }

    /** Ills taken off a body, and told. */
    static void cleanse(Unit u, Unit p, List<String> which, Field f, String src) {
        List<String> gone = clear(p, which);
        if (!gone.isEmpty()) {
            f.tell(What.ILLS_END, u, src).on(p).word(String.join(",", gone)).say(p.name + ": " + String.join(" and ", gone) + " end" + (gone.size() == 1 ? "s" : ""));
        }
    }

    /** Clumsy: a body's next roll keeps the lower of two dice, however long it waits for it. */
    static void clumsy(Unit u, Unit t, Field f, String src) {
        if (t.hp <= 0 || t.worn.containsKey(Mark.CLUMSY)) return;
        f.wear(t, Mark.CLUMSY, Mark.UNTIL_USED, u, src);
        f.count("clumsy");
        f.tell(What.WEARS, u, src).on(t).word(Mark.CLUMSY).n(Mark.UNTIL_USED).say(t.name + " is clumsy");
    }
}
