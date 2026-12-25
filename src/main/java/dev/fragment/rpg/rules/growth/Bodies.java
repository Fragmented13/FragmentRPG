package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Where bodies stand and how they are moved (the model's section 4). */
final class Bodies {
    private Bodies() { }

    /** The rank a body belongs to, for what is laid under it or named after it: (FOES) one loose among the band or under the ground has its own still. */
    static UnitDef.Rank row(Unit u) {
        return u.at == UnitDef.Rank.AMONG || u.at == UnitDef.Rank.UNDER ? u.rank : u.stands();
    }

    /** The living bodies of the other side that something of u's can land on: (FOES) nobody under the ground while another stands. */
    static List<Unit> above(Unit u) {
        List<Unit> live = living(u.opp);
        if (Gear.fog(u)) live.removeIf(e -> !dev.fragment.rpg.rules.Dice.inFront(e));       // (THINGS) nor anybody behind a front in the fog
        if (u.side == Unit.PARTY) live.removeIf(e -> e.at == UnitDef.Rank.UNDER && !dev.fragment.rpg.rules.foes.Tricks.stands(e));
        return live;
    }

    /** Does another living body of u's side stand in the front rank? */
    static boolean frontHolds(Unit u) {
        for (Unit x : u.team) if (x != u && x.hp > 0 && x.stands() == UnitDef.Rank.FRONT) return true;
        return false;
    }

    /**
     * A body moved out of its own rank spends its next action walking back, while another of its side stands in front (with
     * nobody else there, back and front are one, and it fights from where it is). One that only holds a thrown body's place
     * does not: it steps back for free when that one is home.
     */
    static boolean walks(Unit e) {
        return e.at != null && e.at != UnitDef.Rank.AMONG && e.at != UnitDef.Rank.UNDER && !e.worn.containsKey(Mark.STANDS_IN) && frontHolds(e);      // (FOES) those two: by its own will
    }

    static boolean mayMove(Unit t) {
        return t.hp > 0 && !t.big && !t.worn.containsKey(Mark.BRACED) && !dev.fragment.rpg.rules.foes.Tricks.fast(t);     // (FOES) nor one under the ground, or rooted
    }

    /**
     * Moves a body into a rank: not a big one, not one that has just walked back (braced). The move it showed waits for its
     * walk back. True if it moved.
     */
    static boolean put(Unit u, Unit t, UnitDef.Rank rank, Field f, String src) {
        if (!mayMove(t) || t.stands() == rank) return false;
        t.at = rank == t.rank ? null : rank;
        f.count("moved");
        f.tell(Grew.What.MOVED, u, src).on(t).rank(rank).say(t.name + (rank == UnitDef.Rank.BACK ? " is thrown into the back rank" : " is dragged into the front rank"));
        return true;
    }

    /** A body stands in its own rank again (or has fallen): whoever held its place steps back too. */
    static void home(Unit t, Field f) {
        t.at = null;
        for (Unit x : t.team) {
            Mark m = x.worn.get(Mark.STANDS_IN);
            if (m == null || m.place != t) continue;
            f.shed(x, Mark.STANDS_IN, 0);
            x.at = null;
            f.say(Grew.What.STEPS_BACK).on(x).rank(x.rank).line("    " + x.name + " steps back to the " + x.rank.word + " rank");
        }
    }

    /**
     * The bodies in the order a move goes round them, from its target: the target's rank by seat from the target on and
     * round, then the other rank by seat.
     */
    static List<Unit> ring(Unit t, List<Unit> pool) {
        List<Unit> here = new ArrayList<>(), rest = new ArrayList<>();
        for (Unit x : pool) (x.stands() == t.stands() ? here : rest).add(x);
        here.sort(Comparator.<Unit>comparingInt(x -> x.slot < t.slot ? 1 : 0).thenComparingInt(x -> x.slot));
        rest.sort(Comparator.comparingInt(x -> x.slot));
        here.addAll(rest);
        return here;
    }

    static boolean loneInRank(Unit t) {
        for (Unit x : t.team) if (x != t && x.hp > 0 && x.stands() == t.stands()) return false;
        return true;
    }

    static List<Unit> living(List<Unit> team) {
        return dev.fragment.rpg.rules.Dice.living(team);
    }

    static boolean any(List<Unit> team) {
        for (Unit x : team) if (x.hp > 0) return true;
        return false;
    }

    static int count(List<Unit> team) {
        int n = 0;
        for (Unit x : team) if (x.hp > 0) n++;
        return n;
    }

    /** The member with the smallest share of the health it can have now, the lower seat on a tie; null if nobody stands. */
    static Unit mostHurt(List<Unit> team) {
        Unit best = null;
        for (Unit p : team) if (p.hp > 0 && (best == null || needs(p, best) < 0)) best = p;
        return best;
    }

    /** Orders by who needs a mend most: the share left of what each can be mended to ({@link Unit#top}), then by seat. */
    static int needs(Unit a, Unit b) {
        double x = a.hp / (double) a.top(), y = b.hp / (double) b.top();
        return x != y ? Double.compare(x, y) : Integer.compare(a.slot, b.slot);
    }

    /** Orders by the share of health left, then by seat. */
    static int hurt(Unit a, Unit b) {
        double x = a.hp / (double) a.maxHp, y = b.hp / (double) b.maxHp;
        return x != y ? Double.compare(x, y) : Integer.compare(a.slot, b.slot);
    }
}
