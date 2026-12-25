package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Intent;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Tricks;
import dev.fragment.rpg.rules.growth.Grew.What;

import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;
import java.util.stream.Collectors;

/** A move's shape (the model's section 7): its places, its rolls, what lands later, what comes again, the ground it leaves. */
final class Throws {
    private Throws() { }

    /** How many times its size a move is now: x more for each of a count, max at the most. */
    static double swelled(Unit att, Skill s) {
        if (!(s instanceof Move m) || m.swell == null) return 1.0;
        int n = 0;
        if (m.swell.by() == Words.Swells.STRUCK) {
            for (Unit p : att.team) if (p.notes != null) n += p.notes.struck - p.notes.struckBy.getOrDefault(att.slot, 0);
        } else if (att.cast != null) {
            n = att.cast.waited;
        }
        return 1.0 + m.swell.x() * Math.min(m.swell.max(), n);
    }

    /**
     * The move as it stands at this moment: a giant's blows at one are half as large again and strike the target's whole rank,
     * with their status; a borrowed element and its status are the last another hero's move carried (none yet: plain arrows).
     * (THINGS) A Strike that throws sparks throws those its bearer has. quiet: for the simulated player's sums, nothing is told.
     */
    static Move asCast(Unit u, Move s, Field f, boolean quiet) {
        if (s.strike && !s.bare && Grown.step(u, Own.SPARKS) != 0) s = Gear.sparks(u, s, quiet);
        if (s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE) {
            boolean giant = false;
            for (Thing th : u.things) giant |= th.kind == Thing.Kind.STANCE && th.stance == Words.Stance.GIANT;
            if (giant) {
                double mult = s.mult * 1.5;
                s = s.with(d -> {
                    d.mult = mult;
                    d.splash = 1.0;
                    d.splashTo = Words.Splash.RANK;
                    d.splashKw = true;
                    d.splashStatus = null;
                });
            }
        }
        if (s.borrowed) {
            Field.Lent l = null;
            for (Field.Lent x : f.lent) if (l == null && x.by() != u) l = x;
            Skill.Element el = l != null ? l.element() : null;
            Unit who = l != null ? l.by() : null;
            s = s.with(d -> {
                d.borrowed = false;
                d.element = el;
                d.kw = el == null ? null : switch (el) {
                    case FIRE -> Skill.Keyword.BURN;
                    case ICE -> Skill.Keyword.CHILL;
                    case STORM -> Skill.Keyword.BUFFET;
                    case LIGHT -> Skill.Keyword.DAZZLE;
                    case EARTH -> Skill.Keyword.STAGGER;
                    case VOID -> null;
                };
                d.chance = 0.35;
                d.turns = 2;
                d.lender = who;
                d.riderOff = el == Skill.Element.EARTH ? 0 : -40;      // its status lands with any hit; a Stagger where the die alone meets the Ward
            });
            if (el != null && !quiet) f.tell(What.BORROWS, u, s.label()).other(who).word(el.word()).say("the arrows carry " + who.name + "'s " + el.word());
        }
        return s;
    }

    /** The place a choice names: a body, the rank a set of bodies stands in, or everyone. */
    static Place placeOf(Field f, Unit u, Move s, List<Unit> group, Unit one) {
        if (group == null) return Place.body(one);
        if (s.area == Skill.Area.FRONT || s.area == Skill.Area.BACK || s.area == Skill.Area.RANK || (s.area == null && Dice.reach(f.k, u, s) == Dice.Reach.MELEE)) {
            return Place.rank(group.get(0).stands());
        }
        return Place.ALL;
    }

    /**
     * Whom a roll of this move reaches at a place now. A body that has fallen, or that the move cannot reach any more, gives
     * its place to the next in ring order that it can; a rank that has emptied, to whoever is left. Empty if nobody.
     */
    static List<Unit> targetsAt(Field f, Unit u, Move s, Place place) {
        List<Unit> live = Bodies.above(u);
        if (live.isEmpty()) return live;
        if (!place.isBody()) {
            List<Unit> in = new ArrayList<>();
            if (place.kind() == Place.Kind.RANK) for (Unit e : live) if (e.stands() == place.rank()) in.add(e);
            List<Unit> out = in.isEmpty() ? live : in;
            return f.k.FOES != 0 ? Tricks.covered(u, List.of(out), Dice.reach(f.k, u, s) == Dice.Reach.MELEE).get(0) : out;      // (FOES) whom a trick lets a member's move cover
        }
        List<Unit> pool = Dice.cands(f.k, u, s, u.opp);
        Unit t = place.body();
        if (!pool.contains(t)) {
            List<Unit> ring = Bodies.ring(t, pool);
            if (ring.isEmpty()) return List.of();
            t = ring.get(0);
        }
        List<Unit> out = new ArrayList<>(2);
        out.add(t);
        if (s.area == Skill.Area.LINE) out.addAll(past(f, u, s, Dice.behind(t)));
        return out;
    }

    /** Of the bodies a blow goes on to by itself, those it can reach: (FOES) a blade nobody behind a Tentacle in the way. */
    private static List<Unit> past(Field f, Unit u, Move s, List<Unit> pool) {
        return f.k.FOES != 0 && !pool.isEmpty() && Dice.reach(f.k, u, s) == Dice.Reach.MELEE ? Tricks.past(u, pool) : pool;
    }

    /** The bodies a splash reaches beside these targets, in ring order from the first. j: the roll's number in its cast, for a move that swings to one side and then the other. */
    static List<Unit> splashed(Field f, Unit u, Move s, List<Unit> tg, int j) {
        if (s.splash == 0) return List.of();
        Unit t = tg.get(0);
        List<Unit> others = Bodies.above(u);
        others.removeAll(tg);
        List<Unit> rest = Bodies.ring(t, past(f, u, s, others));
        switch (s.splashTo) {
            case BESIDE, RANK -> rest.removeIf(e -> e.stands() != t.stands());
            case OTHER -> rest.removeIf(e -> e.stands() == t.stands());
            case BEHIND -> {
                if (t.stands() == UnitDef.Rank.FRONT) rest.removeIf(e -> e.stands() != UnitDef.Rank.BACK);
                else rest.clear();
            }
            case ILL -> rest.removeIf(e -> Harm.ills(e) == 0);
            case AIMING -> rest.removeIf(e -> !Gear.aimsAt(e, u));             // (THINGS) whose shown blow is at him alone
            case ALL -> { }
        }
        if (s.spread == Words.Spread.SIDES && s.splashTo == Words.Splash.BESIDE) return j < rest.size() ? List.of(rest.get(j)) : List.of();
        int n = s.splashN != 0 ? s.splashN : s.splashTo == Words.Splash.BESIDE || s.splashTo == Words.Splash.BEHIND ? 1 : 0;
        return n != 0 && n < rest.size() ? new ArrayList<>(rest.subList(0, n)) : rest;
    }

    /**
     * Where the i-th cast more of an extra goes: another body in ring order from the first (round again when there are fewer),
     * the other rank (the same one when nobody stands there), or everyone again. Null: nobody is left.
     */
    static Place nextPlace(Field f, Unit u, Move s, Place place, int i) {
        List<Unit> live = Bodies.above(u);
        if (live.isEmpty()) return null;
        if (place.isBody()) {
            Unit x = place.body();
            if (s.splash != 0 && s.splashTo == Words.Splash.RANK) {        // it strikes whole ranks: the other one
                Unit rest = null;
                for (Unit e : live) if (rest == null && e.stands() != x.stands()) rest = e;
                if (rest != null && i % 2 != 0) return Place.body(rest);
                if (rest != null || x.hp > 0) return place;
            }
            List<Unit> pool = Dice.cands(f.k, u, s, u.opp);
            List<Unit> ring = around(x, pool);
            if (ring.isEmpty()) return null;
            return Place.body(ring.get((i - 1 + (ring.get(0) == x ? 1 : 0)) % ring.size()));
        }
        if (place.kind() == Place.Kind.RANK && i % 2 != 0) {
            for (Unit e : live) {
                if (e.stands() != place.rank()) return Place.rank(place.rank() == UnitDef.Rank.FRONT ? UnitDef.Rank.BACK : UnitDef.Rank.FRONT);
            }
        }
        return place;
    }

    /** The pool in ring order from a body, which may not be in it. */
    private static List<Unit> around(Unit x, List<Unit> pool) {
        List<Unit> with = new ArrayList<>(pool);
        if (!with.contains(x)) with.add(x);
        List<Unit> ring = Bodies.ring(x, with);
        ring.removeIf(e -> !pool.contains(e));
        return ring;
    }

    private static final String[] NTH = {"", "second", "third", "fourth", "fifth", "sixth"};

    /** The rows of a whole move: before its first roll (CAST), or when it is whole (they read its first die). */
    static void moment(Unit u, Move s, Words.When when, Cast c, Field f) {
        Blow b = new Blow(u, c.place != null && c.place.isBody() ? c.place.body() : null, s, c);
        b.kept = c.first != 0 ? c.first : 20;
        b.kill = c.kills > 0;
        for (Row r : s.rows) {
            if (r.when == when && (when == Words.When.CAST || Rows.faces(r, b.kept, c, u)) && Rows.holds(r, u, b, f)) Rows.act(u, r, b, f);
        }
    }

    /**
     * Every roll of one use of a move, in this order: the rows of its casting; a contest; its own dice at the place; for each
     * share of extra the same at the next place (a move of many dice throws that share more dice instead); after each of these
     * the casts its rows asked for; the way back; the spins; the rows of the whole move and the casts those asked for; the
     * ground it leaves; a second move cast with it; what stays; its stance; its aftershock.
     */
    static void cast(Unit u, Move s, Place place, Cast c, Field f) {
        c.place = place;
        List<Unit> first = targetsAt(f, u, s, place);
        UnitDef.Rank rank = !first.isEmpty() && place.kind() != Place.Kind.ALL ? Bodies.row(first.get(0)) : null;
        moment(u, s, Words.When.CAST, c, f);
        if (s.againstDie) {
            List<Unit> tg = targetsAt(f, u, s, place);
            if (tg.isEmpty() || !contest(u, s, tg.get(0), c, f)) {
                moment(u, s, Words.When.WHOLE, c, f);
                return;
            }
        }
        int extra = s.dice <= 1 ? s.extra.length : 0;
        for (int i = 0; i <= extra; i++) {
            Place pl = i == 0 ? place : nextPlace(f, u, s, place, i);
            if (pl == null || u.hp <= 0) break;
            if (i > 0) {
                f.count("extra");
                f.tell(What.EXTRA, u, s.by("extra", s.name)).n(i + 1).word(s.name).say("a " + NTH[Math.min(i, 5)] + " " + s.name);
            }
            volley(u, s, pl, i == 0 ? 1.0 : s.extra[i - 1], c, f);
            repeats(u, s, c, f);
        }
        if (s.passes > 1) {
            List<Unit> tg = new ArrayList<>();
            for (Unit t : c.landedOn.isEmpty() ? targetsAt(f, u, s, place) : c.landedOn) if (t.hp > 0) tg.add(t);
            Collections.reverse(tg);
            if (!tg.isEmpty() && u.hp > 0) {
                c.die = 21 - (c.other != 0 ? c.other : c.last);
                f.tell(What.BACK, u, s.label()).n(c.die).say("back again, the die turned to " + c.die);
                roll(u, s, tg, 1.0, c, f, 0);
            }
        }
        spins(u, s, c, f);
        moment(u, s, Words.When.WHOLE, c, f);
        repeats(u, s, c, f);
        if (u.hp <= 0) return;
        if (s.ground != null) leaveGround(u, s, rank, f);
        if (s.then != null) f.todo.add(() -> then(u, s, f));
        if (s.leaves != null) Band.leave(u, s, f);
        if (s.stance != null) takeStance(u, s, null, f);
        if (s.shock != 0 && Bodies.any(u.opp)) aftershock(u, s, place, f);
    }

    /** The ground strikes again as his next turn starts: this share of the move, a new die, on the same place. */
    private static void aftershock(Unit u, Move s, Place place, Field f) {
        for (Thing th : new ArrayList<>(u.things)) if (th.kind == Thing.Kind.CAST && th.shock) f.ends(th, 0);
        Move again = s.again(s.shock);
        if (s.shockSide != 0) again = again.with(d -> {
            d.splash = 1.0;
            d.splashTo = Words.Splash.BESIDE;
        });
        Thing th = new Thing(Thing.Kind.CAST, u, 1, s.by("shock", s.name));
        th.s = again;
        th.place = place;
        th.body = place.body();
        th.shock = true;
        th.n = 1;
        th.x = s.shockSide >= 2 ? 1 : 0;
        waits(f, f.lay(u, th));
    }

    /** A cast that waits is told of, where the log has no line for it. */
    private static void waits(Field f, Thing th) {
        f.tell(What.LAID, th.by, th.src).thing(th).on(th.body).rank(th.place == null ? null : th.place.rank()).n(th.turns).quiet();
    }

    /** The casts more that rows asked for, one after another: a new die, at the full size or the share the row names. */
    private static void repeats(Unit u, Move s, Cast c, Field f) {
        while (!c.again.isEmpty() && u.hp > 0 && Bodies.any(u.opp)) {
            Cast.Again a = c.again.remove(0);
            if (a.solo() && a.place().body().hp <= 0) continue;
            f.count("again:" + a.src());
            f.tell(What.AGAIN, u, a.src()).word(s.label()).on(a.place().body()).say(s.label() + " again");
            volley(u, a.solo() ? s.with(d -> d.splash = 0.0) : s, a.place(), a.share(), c, f);
        }
    }

    /**
     * It spins again for as long as each new die (one d20, whatever the reasons for two) beats the last, at its share: from the
     * second spin on it reaches both ranks. A die that would stop it may be turned with a flip (the simulated player: if that
     * beats the last and two enemies stand).
     */
    private static void spins(Unit u, Move s, Cast c, Field f) {
        String src = s.label();
        for (int i = 1; i < s.spin; i++) {
            List<Unit> live = targetsAt(f, u, s, Place.ALL);
            if (live.isEmpty() || u.hp <= 0) return;
            int n = f.rng.d20();
            if (n <= c.last && 21 - n > c.last && Faces.turns(f, u, src, null, n, live.size() > 1)) {
                f.tell(What.FLIPPED, u, src).n(n).m(21 - n).say("the next die, " + n + ", is flipped");
                n = 21 - n;
            }
            if (n <= c.last) {
                f.tell(What.SPIN_STOPS, u, src).n(n).m(c.last).say("the next die, " + n + ", does not beat " + c.last + ": he stops");
                return;
            }
            f.count("spin");
            f.tell(What.SPINS, u, src).n(n).m(c.last).say(n + " beats " + c.last + ": he spins again");
            c.die = n;
            roll(u, s, live, s.spinX, c, f, 0);
        }
    }

    /**
     * The dice of a move at one place: one roll, or n, each a blow of its own at the share each names. Dice thrown together
     * (pairs) are all drawn first, one each.
     */
    static void volley(Unit u, Move s, Place place, double share, Cast c, Field f) {
        int n = Math.max(1, s.dice);
        List<Unit> ring = null;
        if (n > 1) {
            share *= s.each;
            for (double x : s.extra) n += (int) (s.dice * x);
            if (place.isBody() && s.spread == Words.Spread.ROUND) ring = around(place.body(), Dice.cands(f.k, u, s, u.opp));
        }
        int[] faces = null;
        if (s.pairs) {
            faces = new int[n];
            for (int i = 0; i < n; i++) faces[i] = f.rng.d20();
            if (u.flips > 0) {                  // a flip turns one of them, where that makes a pair more
                int best = -1, most = 0;
                for (int i = 0; i < n; i++) {
                    int[] alt = faces.clone();
                    alt[i] = 21 - alt[i];
                    int p = paired(alt);
                    if (best < 0 || p > most) {
                        best = i;
                        most = p;
                    }
                }
                if (most >= paired(faces) + 2 && Faces.turns(f, u, s.label(), null, faces[best], true)) {
                    f.tell(What.FLIPPED, u, s.label()).n(faces[best]).m(21 - faces[best]).say("flips a " + faces[best]);
                    faces[best] = 21 - faces[best];
                }
            }
            TreeSet<Integer> pairs = new TreeSet<>();
            for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (i != j && faces[i] == faces[j]) pairs.add(faces[i]);
            c.pairs = pairs;
            f.tell(What.DICE, u, s.label()).faces(faces.clone())
                    .say(join(faces) + (pairs.isEmpty() ? "" : "; pairs of " + pairs.stream().map(String::valueOf).collect(Collectors.joining(", "))));
        }
        for (int j = 0; j < n; j++) {
            if (u.hp <= 0) return;
            Place pl = place;
            if (ring != null && !ring.isEmpty()) {
                for (int i = 0; i < ring.size(); i++) {
                    Unit e = ring.get((j + i) % ring.size());
                    if (e.hp > 0) {
                        pl = Place.body(e);
                        break;
                    }
                }
            }
            List<Unit> tg = targetsAt(f, u, s, pl);
            if (tg.isEmpty()) return;
            if (faces != null) c.die = faces[j];
            roll(u, s, tg, share, c, f, j);
        }
    }

    private static int paired(int[] ds) {
        int n = 0;
        for (int i = 0; i < ds.length; i++) {
            for (int j = 0; j < ds.length; j++) {
                if (i != j && ds[i] == ds[j]) {
                    n++;
                    break;
                }
            }
        }
        return n;
    }

    private static String join(int[] faces) {
        StringBuilder b = new StringBuilder();
        for (int x : faces) b.append(b.isEmpty() ? "" : ", ").append(x);
        return b.toString();
    }

    /**
     * One roll: its targets, and the bodies its splash reaches, read the same die, each against its own number. A move whose
     * share differs behind reaches their back rank at "back".
     */
    static void roll(Unit u, Move s, List<Unit> tg, double share, Cast c, Field f, int j) {
        List<Unit> sp = splashed(f, u, s, tg, j);
        Map<Unit, Double> shares = new IdentityHashMap<>();
        for (Unit t : tg) shares.put(t, share * (t.stands() == UnitDef.Rank.BACK ? s.back : 1.0));
        for (Unit t : sp) shares.put(t, share * s.splash);
        c.shares = shares;
        c.mains = Collections.newSetFromMap(new IdentityHashMap<>());
        c.mains.addAll(tg);
        c.hit = new ArrayList<>();
        c.landedOn = List.copyOf(tg);
        c.rolls++;
        List<Unit> all = new ArrayList<>(tg);
        all.addAll(sp);
        Attack.attack(f, u, all, s, c.free, c);
        for (Cast.Free x : c.strikers) f.todo.add(() -> freeBlow(f, x));       // the free Strikes its rows asked for wait until the move is whole
        c.strikers = new ArrayList<>(0);
    }

    /**
     * A blow that costs nothing and calls no other: p's Strike, or its spell of this name in the form it has. At the enemy
     * named if it can reach it (one it cannot reach: nothing), else at the one worth most to it.
     */
    static void freeBlow(Field f, Cast.Free x) {
        Unit p = x.p();
        if (p.hp <= 0) return;
        Move s = null;
        if (x.skill().equals(Skill.STRIKE)) {
            s = Grown.strikeOf(f, p, true);
        } else {
            for (Skill k : p.kit) if (s == null && k.name.equals(x.skill())) s = Move.full(k);
            if (s == null) s = f.growth.move(x.skill(), p.grown.taken.forms, p.grown.taken.cards, p.name);
        }
        if (x.thrown() || x.element() != null) s = s.with(d -> {
            if (x.thrown()) {
                d.thrown = true;
                d.arrow = false;
            }
            if (x.element() != null) d.element = x.element();
        });
        List<Unit> pool = Dice.living(Dice.cands(f.k, p, s, p.opp));
        Unit t = x.at();
        if (pool.isEmpty() || (t != null && !pool.contains(t))) return;
        if (t == null) t = f.asks.freeBlow(p, s, pool);
        f.count("free:" + x.src());
        f.tell(What.FREE, p, x.src()).word(s.name).on(t).say("a free " + s.name);
        Cast c = new Cast(p, s, true);
        if (x.skill().equals(Skill.STRIKE)) {
            roll(p, asCast(p, s, f, false), List.of(t), x.share(), c, f, 0);
        } else {
            Move bare = s.with(d -> {
                d.coil = 0;
                d.shock = 0.0;
            });
            cast(p, asCast(p, bare, f, false), Place.body(t), c, f);
        }
    }

    static void freeBlow(Field f, Unit p, String src, double share, Unit t) {
        freeBlow(f, new Cast.Free(p, src, share, t, Skill.STRIKE, false, null));
    }

    /**
     * A hero's attack, for so much mana. coil: it is rolled now and struck later. later: it is laid, and lands as the caster's
     * turn starts. lasts: it is thrown now and laid to come again.
     */
    static Cast use(Unit u, Move as, List<Unit> group, Unit one, Field f, double paid) {
        Move s = asCast(u, as, f, false);
        Cast c = new Cast(u, s, false);
        c.paid = paid;
        Place place = placeOf(f, u, s, group, one);
        String src = s.label();
        if (s.coil != 0) {
            wind(u, s, place.body(), f, paid);
            return c;
        }
        if (s.later != 0) {
            Thing th = new Thing(Thing.Kind.CAST, u, s.later, src);
            th.s = s.with(d -> d.later = 0);
            th.place = place;
            th.n = 1;
            th.paid = paid;
            th.body = place.body();
            f.lay(u, th);
            f.tell(What.LAID, u, src).thing(th).on(th.body).rank(place.rank()).n(th.turns).say("it lands next turn");
            return c;
        }
        cast(u, s, place, c, f);
        if (s.lasts != 0 && u.hp > 0) {
            for (Thing th : new ArrayList<>(u.things)) if (th.kind == Thing.Kind.CAST && th.src.equals(src) && place.equals(th.place)) f.ends(th, 0);
            Thing th = new Thing(Thing.Kind.CAST, u, s.lasts, src);
            th.s = s.with(d -> {
                d.lasts = 0;
                d.mult = s.mult * s.lastsX;
            });
            th.place = place;
            waits(f, f.lay(u, th));
        }
        if (s.element != null) {
            f.lent.removeIf(x -> x.by() == u);
            f.lent.add(0, new Field.Lent(s.element, u));
        }
        return c;
    }

    /**
     * A cast that waited lands: what its body suffered while it waited goes into it. One that goes off because its body has
     * fallen reaches the others as it would have beside that body, at its splash.
     */
    static void lands(Unit u, Thing th, Field f) {
        f.count("lands:" + th.src);
        f.tell(th.n != 0 ? What.LANDS : What.COMES_AGAIN, u, th.src).thing(th).on(th.body).say(th.n != 0 ? "it lands" : "again");
        Move s = th.s;
        if (s.early && th.body != null && th.body.hp <= 0 && s.splash != 0) {
            double mult = s.mult * s.splash;
            s = s.with(d -> {
                d.mult = mult;
                d.splash = 1.0;
            });
        }
        Cast c = new Cast(u, s, true);
        c.waited = (int) th.amt;
        c.paid = th.paid;
        cast(u, s, th.place, c, f);
        if (th.shock && th.x != 0 && c.hits > 0 && u.hp > 0 && Bodies.any(u.opp)) {
            Thing next = new Thing(Thing.Kind.CAST, u, 1, th.src);
            next.s = th.s;
            next.place = th.place;
            next.body = th.body;
            next.shock = true;
            next.n = 1;
            next.x = 1;
            waits(f, f.lay(u, next));
        }
    }

    /** What sat on a body that fell dives on the next in ring order: the same blow in full, a new die, free. */
    static void dive(Unit u, Move s, Unit t, Field f, String src) {
        List<Unit> ring = Bodies.ring(t, Bodies.above(u));
        if (u.hp <= 0 || ring.isEmpty()) return;
        f.count("dive");
        f.tell(What.DIVES, u, src).on(ring.get(0)).other(t).say("it dives on " + ring.get(0).name);
        Move again = s.again(1.0);
        roll(u, again, List.of(ring.get(0)), 1.0, new Cast(u, again, true), f, 0);
    }

    /** The second move cast with this one: on every enemy, one roll. */
    static void then(Unit u, Move s, Field f) {
        if (u.hp <= 0 || !Bodies.any(u.opp)) return;
        Move x = Move.plain(f.data.strike(), s.label(), d -> {
            d.magic = true;
            d.target = Skill.Target.ALL;
            d.area = Skill.Area.BOTH;
            d.mult = s.then.mult();
            d.element = s.then.element();
        });
        roll(u, x, targetsAt(f, u, x, Place.ALL), 1.0, new Cast(u, x, true), f, 0);
    }

    static int kept(int[] ds, int mode) {
        return ds.length < 2 ? ds[0] : mode > 0 ? Math.max(ds[0], ds[1]) : Math.min(ds[0], ds[1]);
    }

    /**
     * His die against its die: his d20 (two if his blow has a reason, the one it keeps), then the enemy's (as for the attack it
     * shows); then a d4 off for a Chill on him, one for a Chill on it; a Stagger takes 5 off and is spent. A tie is his; he may
     * turn his die over once he has seen both. An enemy that shows no attack has no die. Won: his blow is a crit.
     */
    private static boolean contest(Unit u, Move s, Unit t, Cast c, Field f) {
        int mode = Dice.rolled(f.k, u, t, s, false).mode();
        int[] mine = mode != 0 ? new int[]{f.rng.d20(), f.rng.d20()} : new int[]{f.rng.d20()};
        int kept = kept(mine, mode), theirs = 0;
        Intent it = t.intents.isEmpty() || t.intents.get(0).skill.kind != Skill.Kind.ATTACK ? null : t.intents.get(0);
        if (it != null) {
            Unit at = it.target != null && it.target.hp > 0 ? it.target : u;
            int m2 = t.fate == 0 ? Dice.rolled(f.k, t, at, it.skill, false).mode() : 0;
            int d = Harm.itsDie(t, f);
            theirs = kept(m2 != 0 ? new int[]{d, f.rng.d20()} : new int[]{d}, m2);
        }
        int off = (u.chill > 0 ? f.rng.d4() : 0) + (u.stag ? f.k.STAGGER_OFF : 0);
        theirs -= (t.chill > 0 && it != null ? f.rng.d4() : 0) + (t.stag ? f.k.STAGGER_OFF : 0);
        Attack.spent(f, u);
        Attack.spent(f, t);
        String turned = "";
        if (it != null && kept - off < theirs && theirs <= 21 - kept - off && Faces.turns(f, u, s.label(), t, kept, true)) {
            f.tell(What.FLIPPED, u, s.label()).on(t).n(kept).m(21 - kept).quiet();
            turned = ", flips a " + kept;
            kept = 21 - kept;
        }
        boolean won = it == null || kept - off >= theirs;
        f.count(won ? "contest won" : "contest lost");
        f.tell(What.CONTEST, u, s.label()).on(t).n(kept - off).m(it == null ? -1 : theirs).word(won ? "won" : "lost")
                .say((kept - off) + turned + " against " + (it == null ? "no die" : theirs) + ": " + (won ? "won" : "lost"));
        if (won) {
            c.die = kept;
            c.forced = true;
        }
        return won;
    }

    /** A blow rolled now and struck later: his d20 (two for a reason, the one it keeps) lies open. One waits at a time. */
    private static void wind(Unit u, Move s, Unit t, Field f, double paid) {
        int mode = Dice.rolled(f.k, u, t, s, false).mode();
        int n = kept(mode != 0 ? new int[]{f.rng.d20(), f.rng.d20()} : new int[]{f.rng.d20()}, mode);
        if (n <= 10 && Faces.turns(f, u, s.label(), t, n, n <= 9)) {
            f.tell(What.FLIPPED, u, s.label()).n(n).m(21 - n).quiet();
            n = 21 - n;
        }
        Thing th = new Thing(Thing.Kind.COIL, u, 99, s.label());
        th.s = s.with(d -> d.coil = 0);
        th.n = n;
        th.x = s.coil;
        th.amt = paid;
        f.lay(u, th);
        f.tell(What.LAID, u, s.label()).thing(th).n(n).say("a " + n + " lies open");
    }

    /**
     * As his turn starts the open die climbs; he lets the blow fall, on whom he will, or waits. The simulated player lets it
     * fall as soon as it would hit somebody, but waits once more for a crit within reach while the one it is for has health to
     * outlast it.
     */
    static void uncoil(Unit u, Thing th, Field f) {
        th.n = Math.min(20, th.n + (int) th.x);
        Move s = th.s;
        List<Unit> pool = Dice.cands(f.k, u, s, u.opp);
        if (pool.isEmpty()) return;
        Unit t = null;
        int deg = 0;
        double most = 0;
        for (Unit e : pool) {
            int d = degree(f, u, e, s, th.n);
            double v = Worth.attack(f.k, u, e, s, true);
            if (t == null || d > deg || (d == deg && (v > most || (v == most && e.slot < t.slot)))) {
                t = e;
                deg = d;
                most = v;
            }
        }
        boolean waits = deg < Dice.HIT || (deg == Dice.HIT && degree(f, u, t, s, Math.min(20, th.n + (int) th.x)) == Dice.CRIT
                && t.hp > 2 * Dice.damage(f.k, u, t, s));
        int pick = f.asks.choose(new Choice(Choice.Kind.FALL, u, th.src, null, th.n, 21 - th.n, List.copyOf(pool), waits ? -1 : pool.indexOf(t)));
        if (pick < 0) {
            f.tell(What.COUNTS, u, th.src).thing(th).n(th.n).say("the die climbs to " + th.n);
            return;
        }
        t = pool.get(pick);
        f.ends(th, 1);
        f.count("uncoiled");
        f.tell(What.BLOW_FALLS, u, th.src).thing(th).on(t).n(th.n).say("the blow falls on a " + th.n);
        Cast c = new Cast(u, s, true);
        c.die = th.n;
        c.paid = th.amt;
        cast(u, s, Place.body(t), c, f);
    }

    private static int degree(Field f, Unit u, Unit t, Move s, int n) {
        Dice.Terms x = Dice.rolled(f.k, u, t, s, false);
        return Dice.degree(f.k, n, n - x.off(), x.need(), x.spell(), Dice.critFrom(f.k, u, t, s));
    }

    /**
     * Ground under the rank a move struck (under both with ground_both, or when it struck both): a second of its kind there
     * starts its turns over. Broken ground fells at once whoever stands on it staggered.
     */
    private static void leaveGround(Unit u, Move s, UnitDef.Rank rank, Field f) {
        for (UnitDef.Rank r : rank != null && !s.groundBoth ? new UnitDef.Rank[]{rank} : new UnitDef.Rank[]{UnitDef.Rank.FRONT, UnitDef.Rank.BACK}) {
            for (Thing th : new ArrayList<>(u.things)) {
                if (th.kind == Thing.Kind.GROUND && th.ground == s.ground && th.rank == r && th.side == Unit.ENEMIES) f.ends(th, 0);
            }
            Thing th = ground(u, s, r, Unit.ENEMIES);
            f.lay(u, th);
            f.tell(What.LAID, u, s.label()).thing(th).rank(r).n(th.turns)
                    .say((s.ground == Words.Ground.BROKEN ? "broken ground" : s.ground.word) + " under their " + r.word + " rank");
        }
        if (s.ground == Words.Ground.BROKEN) for (Unit e : new ArrayList<>(u.opp)) if (e.hp > 0 && e.stag) Harm.staggered(e, u, f);
    }

    static Thing ground(Unit u, Move s, UnitDef.Rank r, int side) {
        Thing th = new Thing(Thing.Kind.GROUND, u, s.groundT, s.label());
        th.ground = s.ground;
        th.rank = r;
        th.x = s.groundX;
        th.side = side;
        return th;
    }

    /**
     * A stance of the band, or of the caster, begins; the same one laid again starts over. With haven, the haven after it, as
     * long: a form of Sanctuary keeps what the plain one does. rank: the rank it is about (a veil's), or null.
     */
    static void takeStance(Unit u, Move s, UnitDef.Rank rank, Field f) {
        stands(u, s, s.stance, s.stanceX, rank, f);
        if (s.haven) stands(u, s, Words.Stance.HAVEN, 0.0, null, f);
    }

    private static void stands(Unit u, Move s, Words.Stance st, double x, UnitDef.Rank rank, Field f) {
        for (Thing th : Field.things(u.team, Thing.Kind.STANCE)) if (th.stance == st) f.ends(th, 0);
        Thing th = new Thing(Thing.Kind.STANCE, u, s.stanceT != 0 ? s.stanceT : s.turns, s.label());
        th.stance = st;
        th.x = x;
        th.rank = rank;
        f.lay(u, th);
        f.tell(What.LAID, u, th.src).thing(th).rank(rank).n(th.turns).quiet();
    }
}
