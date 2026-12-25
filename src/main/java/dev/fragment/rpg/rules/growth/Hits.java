package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.React;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;

/** What growth does around one blow of a roll (the model's section 9): called by {@link Attack}, in its order. */
final class Hits {
    private Hits() { }

    /** The reading of a roll on one body, as the rows read it. */
    static Blow blow(Field f, Roll r, Roll.Reading o, Cast c) {
        Rules k = f.k;
        Unit att = r.actor, t = o.target;
        Blow b = new Blow(att, t, r.skill, c).read(o.degree, o.kept, o.damage);
        b.main = c == null || c.mains.contains(t);
        b.share = o.share;
        b.full = t.hp >= t.maxHp;
        if (att.side == Unit.PARTY) {
            b.rider = b.deg == Dice.CRIT || b.deg == Dice.HIT && o.face >= t.ward + k.RIDER - k.BONUS || b.deg > Dice.MISS && Dice.weakTo(k, att, t, r.skill) > 0;
            if (c != null) {
                c.touched.add(t);
                if (b.deg > Dice.MISS) {
                    c.hit.add(t);
                    if (!c.landed.contains(t)) c.landed.add(t);
                    if (b.deg == Dice.GRAZE) c.grazes++;
                }
            }
        } else if (t.side == Unit.PARTY && b.deg == Dice.MISS) {
            b.shut = Faces.shutBy(t, b.kept);
        }
        return b;
    }

    /** What is read before a hero's damage: a share more, and whether a hit is a crit. */
    record Before(double more, boolean crit) {
        static final Before NOTHING = new Before(0.0, false);
    }

    /**
     * Read before a hero's damage. The rows of its move; the fourth beat (BEATS); ice: the next hit on who is shut in it is a
     * crit and frees it; a lone shaft: the next ally's blow on its bearer does its share more.
     */
    static Before before(Unit att, Blow b, Field f) {
        if (att.side != Unit.PARTY) return Before.NOTHING;
        double more = 0.0;
        Unit t = b.tgt;
        boolean crit = Rows.read(att, b, Rows.Phase.PRE, f);
        if (b.deg >= Dice.HIT && b.main && att.notes.beat == 4 && !b.cast.free) {
            crit = true;
            f.count("fourth beat");
            att.notes.beat = 0;
        }
        if (b.deg >= Dice.HIT && t.worn.containsKey(Mark.FROZEN)) {
            Mark w = t.worn.remove(Mark.FROZEN);
            crit = true;
            f.count("ice broken");
            f.tell(What.SHEDS, w.by, w.src).on(t).word(Mark.FROZEN).n(1).say("the ice on " + t.name + " breaks");
        }
        for (Thing th : Field.things(att.team, Thing.Kind.LINK)) {
            if (th.other == null && th.body == t && th.by != att) {
                f.ends(th, 1);
                more = th.x;
                f.count("shaft driven in");
                f.tell(What.DEEPER, th.by, th.src).on(t).say("the shaft goes deeper into " + t.name);
            }
        }
        return new Before(more, crit);
    }

    /**
     * A blow's damage meets what stands before t. An enemy's at a member: the band's one great shield takes it first; a blow the
     * band shares is split into a part for each who stands and "x" the light takes; one whose wounds wait has what would reach
     * its health written down instead.
     */
    static void land(Unit t, int dmg, Unit att, Blow b, Field f) {
        int had = t.hp;
        if (t.side == Unit.ENEMIES || att.side == Unit.PARTY) {
            b.took = Harm.lower(t, dmg, att, f);
            b.lost = had - t.hp;
            if (att.side == Unit.PARTY && b.deg >= Dice.HIT) {
                for (Thing th : Field.things(att.team, Thing.Kind.CAST)) {          // what waits on this body and is fed by hits
                    Move.Swell w = th.body == t ? th.s.swell : null;
                    if (w == null || w.by() != Words.Swells.HITS || th.amt >= w.max()) continue;
                    th.amt++;
                    f.tell(What.COUNTS, th.by, th.src).thing(th).on(t).n((int) th.amt).say("it grows (" + (int) th.amt + ")");
                }
            }
            return;
        }
        double n = dmg;
        for (Thing th : Field.things(t.team, Thing.Kind.POOL)) {
            double k = Math.min(th.amt, n);
            th.amt -= k;
            n -= k;
            if (k > 0) {
                b.ally = th.by;
                b.took += k;
                f.count("wide shield");
                f.tell(What.COUNTS, th.by, th.src).thing(th).on(t).n((int) th.amt).m((int) k).say("takes " + (int) k + " (" + (int) th.amt + " left)");
            }
            if (th.amt <= 0) f.ends(th, 1);
        }
        if (n <= 0) return;
        Thing th = Field.stance(t.team, Words.Stance.SHARED);
        if (th != null) {
            List<Unit> band = Dice.living(t.team);
            double ways = band.size() + th.x, part = n / ways;
            f.count("shared");
            f.tell(What.SPLIT, th.by, th.src).on(t).n((int) n).m((int) ways).say((int) n + " is split " + (int) ways + " ways");
            for (Unit p : band) if (p != t) into(p, part, att, b, f);
            n = part;
        }
        into(t, n, att, b, f);
        b.lost = had - t.hp;
    }

    /** A blow's damage reaches one member: its shield, then its health, or the wounds that wait. */
    private static void into(Unit p, double n, Unit att, Blow b, Field f) {
        Mark w = p.worn.get(Mark.WAITS);
        if (w == null) {
            b.took += Harm.lower(p, n, att, f);
            Harm.fallen(p, att, f, b);
            return;
        }
        double soak = Math.min(p.shield, n);
        if (soak > 0) b.took += Harm.lower(p, soak, att, f);
        if (n - soak >= 0.5) {
            w.wounds.add(new Mark.Wound(att, n - soak));
            f.count("wound waits");
            f.tell(What.WOUND_WAITS, w.by, w.src).on(p).n(Stats.round(n - soak)).say(Stats.round(n - soak) + " waits for " + p.name);
        }
    }

    /**
     * May the move's own status be laid on this body: its target, or a splash that brings it (a splash with a status of its own
     * lays that in {@link #after}); on their front rank alone, if it says so; no second Burn on who has just burst; and nothing
     * a member's shield keeps off, nor anything on the striker's own side.
     */
    static boolean brings(Blow b) {
        Unit t = b.tgt;
        if (b.u.side == t.side) return false;
        if (t.side == Unit.PARTY) {
            Aegis a = Harm.aegis(t);
            Mark m = t.worn.get(Mark.WAITS);
            int w = Math.max(a != null ? a.stead : 0, m != null ? m.stead : 0);
            return !(w >= 2 || w != 0 && (b.skl.kw == Skill.Keyword.STAGGER || b.skl.kw == Skill.Keyword.BUFFET));
        }
        Move s = b.move();
        if (!b.main && !s.splashKw) return false;
        if (s.kwOn != null && t.stands() != s.kwOn) return false;
        return !(b.cast != null && s.kw == Skill.Keyword.BURN && b.cast.unlit.contains(t));
    }

    /** A roll that missed a body: the hero's rows of a miss; an enemy's: what the one it was at makes of it (a blank face is no miss: nothing answers it). */
    static void missed(Unit att, Blow b, Field f) {
        if (att.side == Unit.PARTY) Rows.read(att, b, Rows.Phase.POST, f);
        else if (b.tgt.side == Unit.PARTY && !att.notes.blank) toldOf(att, b, f);
    }

    /**
     * The body fell to this blow: the rows of a kill, then the fall itself. What sits on its prey dives on; an Onrush counts who
     * fell to his own actions (HOT_BLOOD).
     */
    static void killed(Unit att, Blow b, Field f) {
        b.kill = true;
        if (att.side == Unit.PARTY) {
            b.cast.kills++;
            if (!b.cast.free) att.notes.felled++;
            if (f.k.things() && (b.deg == Dice.CRIT || b.cast.kills > 1)) f.count("great hit");        // (THINGS) for a star on the chest: a crit that kills, or two with one move
            Rows.read(att, b, Rows.Phase.KILL, f);
            Move s = b.move();
            if (s.perch && b.main) f.todo.add(() -> Throws.dive(att, perched(s, b.share), b.tgt, f, s.label()));
        }
        Harm.fallen(b.tgt, att, f, b);
    }

    /** What sits on its prey, as big as the blow that brought it there. */
    private static Move perched(Move s, double share) {
        return share == 1.0 ? s : s.again(share);
    }

    /**
     * What follows a blow that landed, its damage done and the move's own status laid. An enemy's: what the one it struck makes
     * of it. A hero's, in this order: a splash's own status; stone fists: a hit Staggers; the last straw mends him; the rows; an
     * arrow stays in the body; what sits on its prey settles; then what the body wears: a lantern mends the striker (once a
     * cast), the other end of a link suffers, a quarry calls or pays, a shaft calls lightning.
     */
    static void after(Unit att, Blow b, Field f) {
        Unit t = b.tgt;
        if (att.side == Unit.ENEMIES) {
            if (t.side == Unit.PARTY) toldOf(att, b, f);
            return;
        }
        Rules k = f.k;
        Cast c = b.cast;
        Move s = b.move();
        boolean first = !c.paidFor.contains(t);
        c.paidFor.add(t);
        if (!b.main && s.splashStatus != null && b.deg >= Dice.HIT && t.hp > 0 && (b.rider || Dice.reach(k, att, s) == Dice.Reach.SPELL)) {
            Harm.give(att, t, s.splashStatus.word, s.turns, f, s.by("splash_kw", s.name));
        }
        Aegis a = Harm.aegis(att);
        if (b.deg >= Dice.HIT && a != null && a.brand != null && t.hp > 0) Harm.give(att, t, "stagger", 1, f, a.src);
        if (strawHeals(att) && b.lost > 0) Harm.restore(att, att, Stats.round(b.lost * 0.5), f, Grown.cardOf(att, Own.LAST_STRAW));
        Rows.read(att, b, Rows.Phase.POST, f);
        if (Dice.shoots(att) && Dice.reach(k, att, s) == Dice.Reach.ARROW) t.notes.arrows += s.read == Move.Reads.COUNT ? b.kept : 1;
        if (b.deg >= Dice.HIT) {
            c.hits++;
            c.struck.add(t);
        }
        if (s.perch && b.main && t.hp > 0) {
            Thing th = new Thing(Thing.Kind.PERCH, att, 1, s.label());
            th.body = t;
            th.s = perched(s, b.share);
            f.lay(att, th);
            f.tell(What.LAID, att, th.src).thing(th).on(t).n(1).quiet();
        }
        if (first && att.hp > 0) for (Thing th : Field.things(att.team, Thing.Kind.LANTERN)) {
            if (th.body != t || th.lit == c) continue;
            f.count("lantern");
            Harm.restore(th.by, att, Stats.round(th.x * th.by.magic * Harm.mendMore(th.by)), f, th.src);
        }
        for (Thing th : Field.things(att.team, Thing.Kind.LINK)) {
            Unit o = th.body == t ? th.other : th.other == t ? th.body : null;
            if (o == null || o.hp <= 0 || b.lost <= 0) continue;
            f.count("link");
            Harm.harm(th.by, o, b.lost * th.x, f, th.src, "link", b);
        }
        if (first) onQuarry(att, t, b, f);
        if (b.deg >= Dice.HIT) for (Thing th : Field.things(att.team, Thing.Kind.SHAFT)) {
            if (th.body != t || th.by == att) continue;
            f.ends(th, 1);
            f.todo.add(() -> lightning(th, f));
        }
    }

    private static boolean strawHeals(Unit u) {
        return u.hero && u.notes.strawNow && Grown.step(u, Own.LAST_STRAW) >= 2;
    }

    /** Lightning on the rank a shaft stands in: x of her Power, storm, one roll read against Ward as a spell. */
    static void lightning(Thing th, Field f) {
        Unit u = th.by;
        List<Unit> live = Bodies.above(u);
        if (u.hp <= 0 || live.isEmpty()) return;
        UnitDef.Rank r = th.body.hp > 0 ? th.body.stands() : th.rank, row = th.body.hp > 0 ? Bodies.row(th.body) : th.rank;
        f.count("lightning");
        f.tell(What.LIGHTNING, u, th.src).rank(row).say("lightning on the " + row.word + " rank");
        Move s = Move.plain(f.data.strike(), th.src, d -> {
            d.mult = th.x * u.power / u.magic;
            d.magic = true;
            d.element = Skill.Element.STORM;
            d.target = Skill.Target.ALL;
            d.area = Skill.Area.RANK;
        });
        List<Unit> in = new ArrayList<>(live);
        in.removeIf(e -> e.stands() != r);
        Throws.roll(u, s, in.isEmpty() ? live : in, 1.0, new Cast(u, s, true), f, 0);
    }

    // ---- a quarry

    private static final String QUARRY = "Quarry";

    private static String markSrc(Unit t) {
        return t.notes.markSrc != null ? t.notes.markSrc : QUARRY;
    }

    /**
     * A blow of a member's on a quarry, once a move. The pack's: another hero's hit calls her arrow when the move is whole. The
     * trail's: whoever lands on it has a turn's Flow back. A crit of anyone's calls a Follow Shot, if she has that
     * (FOLLOW_CRIT); a big one's bounty is paid each time its health falls past three quarters, half and a quarter.
     */
    private static void onQuarry(Unit att, Unit t, Blow b, Field f) {
        if (t.quarry <= 0 || t.quarryBy < 0) return;
        Unit r = t.opp.get(t.quarryBy);
        Words.Quarry kind = t.notes.mark;
        String src = markSrc(t);
        if (kind == Words.Quarry.PACK && b.deg >= Dice.HIT && att != r && !b.cast.free && r.hp > 0) {
            f.count("pack hunt");
            f.todo.add(() -> {
                if (t.hp > 0) Throws.freeBlow(f, r, src, 1.0, t);
            });
        } else if (kind == Words.Quarry.TRAIL) {
            f.count("trail");
            att.mana = Math.min(att.maxMana, att.mana + att.flow);
            f.tell(What.MANA, r, src).on(att).n((int) att.flow).say(att.name + ": " + (int) att.flow + " mana back");
        } else if (kind == Words.Quarry.BOUNTY && t.big && att.hero) {
            for (double x : new double[]{0.75, 0.5, 0.25}) if (t.hp + b.lost >= x * t.maxHp && x * t.maxHp > t.hp) payBounty(r, att, f, src);
        }
        if (b.deg == Dice.CRIT && Grown.own(r, Own.FOLLOW_CRIT) != 0 && r.hp > 0 && !(att == r && b.cast.free)) {
            f.todo.add(() -> follow(r, t, f, Grown.cardOf(r, Own.FOLLOW_CRIT)));
        }
    }

    private static void payBounty(Unit r, Unit p, Field f, String src) {
        if (p.flips >= p.flipsMax) return;
        p.flips++;
        f.count("bounty");
        f.tell(What.FLIP_BACK, r, src).on(p).say(p.name + " has a flip back");
    }

    /** A quarry fell: its bounty is paid to the hero who felled it; with MARK_JUMPS its mark goes to the healthiest enemy that has none, for the turns it had left, one at the least. */
    static void markFalls(Unit t, Unit by, Field f) {
        if (t.quarry <= 0 || t.quarryBy < 0) return;
        Unit r = t.opp.get(t.quarryBy);
        if (t.notes.mark == Words.Quarry.BOUNTY && by != null && by.side == Unit.PARTY && by.hero) payBounty(r, by, f, markSrc(t));
        if (Grown.own(r, Own.MARK_JUMPS) == 0 || r.hp <= 0) return;
        Unit e = null;
        for (Unit x : t.team) if (x.hp > 0 && x.quarry <= 0 && (e == null || x.hp > e.hp || (x.hp == e.hp && x.slot < e.slot))) e = x;
        if (e == null) return;
        setMark(r, e, Math.max(1, t.quarry), t.notes.mark, markSrc(t), f);
        f.count("mark jumps");
    }

    static void setMark(Unit r, Unit e, int turns, Words.Quarry kind, String src, Field f) {
        e.quarry = turns;
        e.quarryBy = r.slot;
        e.notes.mark = kind;
        e.notes.markSrc = src;
        f.tell(What.MARKED, r, src).on(e).word(kind == null ? null : kind.word).n(turns).say(e.name + " is marked");
    }

    /**
     * A Follow Shot called by a card, beside the round's own: a Strike of hers at that enemy, or, if it fell, at the one with the
     * least health. With FOLLOW_CHAIN one that kills calls another.
     */
    static void follow(Unit r, Unit t, Field f, String src) {
        List<Unit> live = Dice.living(Dice.cands(f.k, r, Grown.strikeOf(f, r, true), r.opp));
        if (r.hp <= 0 || live.isEmpty()) return;
        Unit e = t != null && live.contains(t) ? t : null;
        if (e == null) for (Unit x : live) if (e == null || x.hp < e.hp || (x.hp == e.hp && x.slot < e.slot)) e = x;
        f.count("follow");
        f.log.followShot(r);
        Throws.freeBlow(f, r, src, 1.0, e);
        if (e.hp <= 0 && Grown.own(r, Own.FOLLOW_CHAIN) != 0) f.todo.add(() -> follow(r, null, f, src));
    }

    /** An enemy fell to another hero: a Ranger with FOLLOW_KILLS answers with a Follow Shot, one of the round's. */
    static void followKill(Unit t, Unit by, Field f) {
        if (by == null || by.side != Unit.PARTY || !by.hero) return;
        for (Unit r : t.opp) {
            if (r.hp <= 0 || r == by || r.reaction != UnitDef.Reaction.FOLLOW_SHOT || Grown.own(r, Own.FOLLOW_KILLS) == 0
                    || r.notes.follows >= Grown.own(r, Own.FOLLOW_COUNT)) continue;
            r.followed = follows(r);
            f.todo.add(() -> follow(r, null, f, Grown.cardOf(r, Own.FOLLOW_KILLS)));
            return;
        }
    }

    /** A Follow Shot of the round's is taken: has she had them all (FOLLOW_COUNT)? */
    static boolean follows(Unit r) {
        return ++r.notes.follows >= Grown.own(r, Own.FOLLOW_COUNT);
    }

    // ---- an enemy's blow, as the band feels it

    /**
     * An enemy's blow at a member of the band, as it makes itself felt there, in this order: the last blow is kept (undo, Red
     * Harvest's wound); who was wary dazzles a striker that failed; whoever a shut face saved may answer (the stance), once a
     * round; his rows of struck (a hit or a crit) or spared (a graze or a miss), the great shield's owner's too; of one that did
     * not hit, the others' rows of ally_spared, in seat order. The enemy the rows are about is the one who struck.
     */
    private static void toldOf(Unit att, Blow b, Field f) {
        Unit t = b.tgt;
        if (b.deg >= Dice.GRAZE) {
            t.notes.struck++;
            t.notes.last = new Notes.Last(f.turn, b.lost, t.hp + b.lost);
            Notes.Wound was = att.notes.wound;
            if (b.lost > 0 && (was == null || was.when() != f.turn || b.lost > was.lost())) att.notes.wound = new Notes.Wound(t, b.lost, f.turn);
        }
        Unit warner = b.deg < Dice.HIT ? f.wary.get(t) : null;
        if (warner != null && Grown.step(warner, Own.WARY) >= 2) Harm.give(warner, att, "dazzle", 2, f, Grown.cardOf(warner, Own.WARY));
        if (b.shut != null && b.shut != Faces.SCAR) {
            Thing th = Field.stance(t.team, Words.Stance.ANSWER);
            if (th != null && t.hero && t.hp > 0 && att.hp > 0 && th.used.add(t.slot)) {
                f.count("answered");
                f.todo.add(() -> Throws.freeBlow(f, t, th.src, 1.0, att));
            }
        }
        if (t.hero && t.hp > 0) {
            Rows.event(t, b.deg >= Dice.HIT ? Words.When.STRUCK : Words.When.SPARED, seen(t, att, b), f);
            if (b.deg == Dice.GRAZE) Rows.event(t, Words.When.STRUCK, seen(t, att, b), f, true);
        }
        if (b.ally != null && b.ally != t && b.ally.hp > 0) Rows.event(b.ally, Words.When.STRUCK, seen(b.ally, att, b), f, true);
        if (b.deg < Dice.HIT) for (Unit h : t.team) {
            if (h != t && h != b.ally && h.hero && h.hp > 0 && h.grown != null && !h.grown.quiet()) Rows.event(h, Words.When.ALLY_SPARED, seen(h, att, b), f);
        }
    }

    /** The blow of an enemy's as h's rows see it. */
    private static Blow seen(Unit h, Unit att, Blow b) {
        Blow x = new Blow(h, att, b.skl, null).read(b.deg, b.kept, b.dmg).ally(b.tgt);
        x.took = b.took;
        x.shut = b.shut;
        x.lost = b.lost;
        return x;
    }

    // ---- Afterglow

    /** An Afterglow's blow on a body: with ECHO_KW it lays the spell's status; then a fall is told. */
    static void echoed(Unit att, Unit t, Skill skl, int deg, int kept, int more, Cast c, Field f) {
        Blow b = new Blow(att, t, skl, c).read(deg, kept, more);
        if (t.hp > 0 && skl.kw != null && Grown.own(att, Own.ECHO_KW) != 0) Harm.give(att, t, skl.kw.word, skl.turns, f, Grown.cardOf(att, Own.ECHO_KW));
        if (t.hp == 0) killed(att, b, f);
    }

    /** Afterglow on one enemy more, the next in ring order that the spell did not strike (ECHO_MORE): the share of what the spell did to the first it struck. */
    static void echoMore(Roll r, IdentityHashMap<Unit, Integer> did, Cast c, Field f) {
        Unit att = r.actor;
        if (Grown.own(att, Own.ECHO_MORE) == 0) return;
        Roll.Reading o = null;
        for (Roll.Reading x : r.readings) if (o == null && x.degree > Dice.MISS) o = x;
        if (o == null) return;
        Unit e = null;
        for (Unit x : Bodies.ring(o.target, Bodies.above(att))) if (e == null && !c.landed.contains(x)) e = x;
        if (e == null) return;
        int n = Math.max(1, Stats.round(did.getOrDefault(o.target, o.damage) * echoShare(f.k, att)));
        Harm.lower(e, n, att, f);
        f.count("echo more");
        f.tell(What.ECHO, att, Grown.cardOf(att, Own.ECHO_MORE)).on(e).n(n).m(e.hp).say(n + " on " + e.name + " (" + e.hp + " left)");
        echoed(att, e, r.skill, o.degree, o.kept, n, c, f);
    }

    private static boolean ablaze(Unit att) {
        for (Thing th : att.things) if (th.kind == Thing.Kind.STANCE && th.stance == Words.Stance.ABLAZE) return true;
        return false;
    }

    /** What an Afterglow does of the spell: ECHO; in full while she is ablaze. */
    static double echoShare(Rules k, Unit att) {
        return ablaze(att) ? 1.0 : Param.param(k, att, "ECHO");
    }

    /**
     * Does this roll light Afterglow: its face AFTERGLOW or more; ECHO_LOW or less; any face while she is ablaze? (The first
     * body's reading; of a die read on both its sides, either.)
     */
    static boolean glows(Rules k, Roll r) {
        Unit att = r.actor;
        for (Roll.Reading o : r.readings) {
            if (o.kept >= Param.param(k, att, "AFTERGLOW") || o.kept <= Grown.own(att, Own.ECHO_LOW)) return true;
            if (!r.skill.readsBothSides()) break;
        }
        return ablaze(att);
    }

    // ---- reactions

    /** Does this reaction of his leave the ill it answers (KEEP_ILL)? A Stagger that stays cannot be toppled again until that enemy has acted. */
    static boolean keepsIll(Unit att, Unit t, React rx, Field f) {
        if (!att.hero || Grown.own(att, Own.KEEP_ILL) == 0) return false;
        if (rx == React.TOPPLE) f.wears(t, Mark.TOPPLED, Mark.UNTIL_USED, att, "");
        return true;
    }

    /** In the haven: the first blow at each member each turn that would hit or crit only grazes. */
    static boolean havened(Unit t, Field f) {
        Thing th = Field.stance(t.team, Words.Stance.HAVEN);
        if (th == null || !th.used.add(t.slot)) return false;
        f.count("haven");
        return true;
    }

    /** A reaction between seats was set off by att on t with layer's mark: his rows of combo. */
    static void combo(Unit att, Unit t, int layer, Skill skl, Cast c, Field f) {
        if (!att.hero || att.hp <= 0) return;
        Unit by = null;
        for (Unit p : att.team) if (by == null && p.slot == layer) by = p;
        Rows.event(att, Words.When.COMBO, new Blow(att, t, skl, c).ally(by), f);
    }

    /** Whose Payback answers this attack on t: his own, or that of one whose seat is beside his (PAYBACK_BESIDE). */
    static Unit payer(Unit t, int kept, Field f) {
        if (pays(t, t, kept, f)) return t;
        for (Unit h : t.team) if (h != t && Math.abs(h.slot - t.slot) == 1 && pays(h, t, kept, f)) return h;
        return null;
    }

    private static boolean pays(Unit h, Unit t, int kept, Field f) {
        return h.reaction == UnitDef.Reaction.PAYBACK && h.hp > 0 && h.notes.paid < Grown.own(h, Own.PAYBACK_COUNT) && kept <= Param.param(f.k, h, "PAYBACK")
                && (h == t || Grown.own(h, Own.PAYBACK_BESIDE) != 0);
    }

    /** A Payback, when the attack is done: his Strike at the attacker, or his Heavy Blow in the form it has (PAYBACK_HEAVY), thrown into either rank with PAYBACK_REACH. */
    static void payback(Unit h, Unit att, Field f) {
        if (h.hp <= 0 || att.hp <= 0) return;
        Move s = Grown.strikeOf(f, h, true);
        boolean thrown = Grown.own(h, Own.PAYBACK_REACH) != 0;
        if (thrown) s = s.with(d -> {
            d.thrown = true;
            d.arrow = false;
        });
        if (!Dice.cands(f.k, h, s, h.opp).contains(att)) return;
        h.notes.paid++;
        f.fight.result.paybacks++;
        f.log.payback(h, att);
        String what = Param.param(f.k, h, "PAYBACK_HEAVY") != 0 ? "Heavy Blow" : Skill.STRIKE;
        f.todo.add(() -> Throws.freeBlow(f, new Cast.Free(h, "Payback", 1.0, att, what, thrown, null)));
    }

    /** A Vigil has answered: so many a round (VIGIL_COUNT); with WARY 3 who it mended is wary; its rows of react. */
    static void vigil(Unit h, Unit t, Unit att, Field f) {
        h.vigiled = ++h.notes.vigils >= Grown.own(h, Own.VIGIL_COUNT);
        if (Grown.step(h, Own.WARY) >= 3) warn(h, t, f);
        Rows.event(h, Words.When.REACT, Blow.of(h, att).ally(t), f);
    }

    /** Whoever strikes next at this ally, till its own next turn, is Clumsy. */
    static void warn(Unit u, Unit p, Field f) {
        if (p.hp <= 0) return;
        String src = Grown.cardOf(u, Own.WARY);
        f.wear(p, Mark.WARY, 1, u, src);
        f.tell(What.WEARS, u, src).on(p).word(Mark.WARY).n(1).say(p.name + " is warned");
    }

    /** A reaction of u's has fired (a Step In that covers a roll): its rows of react. */
    static void reacted(Unit u, Blow b, Field f) {
        if (u.hp > 0) Rows.event(u, Words.When.REACT, b, f);
    }

    // ---- what saves a member from a heavy blow

    /** Who gives the sidestep a heavy blow at t may use, and whether it is a loose stone. */
    record Saver(Unit by, boolean stone) { }

    /** A loose stone of its own, its own sidestep, or that of one with LIGHT_FEET 3 whose seat is beside it; null: nobody's. */
    static Saver saver(Unit t) {
        if (t.notes.stones > 0) return new Saver(t, true);
        if (t.sides > 0) return new Saver(t, false);
        for (Unit h : t.team) if (h != t && h.hero && h.hp > 0 && h.sides > 0 && Math.abs(h.slot - t.slot) == 1 && Grown.step(h, Own.LIGHT_FEET) >= 3) return new Saver(h, false);
        return null;
    }

    /** A heavy blow at t grazes instead: what gave it is used up. */
    static void saves(Unit t, Unit att, Field f) {
        Saver s = saver(t);
        if (s.stone) {
            t.notes.stones--;
            f.count("stone broken");
            f.say(What.STONE_BREAKS).on(t).n(t.notes.stones).line("    a stone breaks before " + t.name + " (" + t.notes.stones + " left)");
            f.todo.add(() -> Rows.event(t, Words.When.STONE, Blow.of(t, att), f));
        } else {
            s.by.sides--;
            f.todo.add(() -> stepped(s.by, att, f));
        }
    }

    /** A member stepped out of a heavy blow: its rows of sidestep; hers with LIGHT_FEET 2: nobody aims at her till her next turn, and shown blows at her go elsewhere. */
    static void stepped(Unit t, Unit att, Field f) {
        if (!t.hero) return;
        Rows.event(t, Words.When.SIDESTEP, Blow.of(t, att), f);
        Mark had = t.worn.get(Mark.UNSEEN);
        if (Grown.step(t, Own.LIGHT_FEET) < 2 || had != null && had.turns >= Mark.UNTIL_USED) return;       // (THINGS: a cloak hides her longer)
        String src = Grown.cardOf(t, Own.LIGHT_FEET);
        f.wear(t, Mark.UNSEEN, 1, t, src);
        f.tell(What.WEARS, t, src).on(t).word(Mark.UNSEEN).n(1).say("nobody aims at " + t.name);
    }

    // ---- what weighs on a roll

    /** What weighs on one roll is spent by it: Clumsy, being goaded clumsily; who was wary is so no more (and may answer). */
    static void spent(Unit att, List<Unit> group, Field f) {
        f.wary = java.util.Map.of();
        if (att.side != Unit.ENEMIES) return;
        f.shed(att, Mark.CLUMSY, 1);
        for (Unit t : group) {
            Mark w = f.shed(t, Mark.WARY, 1);
            if (w == null) continue;
            if (f.wary.isEmpty()) f.wary = new IdentityHashMap<>();
            f.wary.put(t, w.by);
        }
    }

    /** Ice under an enemy's rank: when the die of its attack shows the ice's face or less it slips, and the attack is lost. */
    static boolean slips(Unit att, int kept, Field f) {
        Thing th = att.side == Unit.ENEMIES ? f.groundUnder(att, Words.Ground.ICE) : null;
        if (th == null || kept > th.x) return false;
        f.count("slipped");
        f.tell(What.SLIPS, th.by, th.src).on(att).n(kept).say(att.name + " slips on a " + kept + ": its attack is lost");
        return true;
    }
}
