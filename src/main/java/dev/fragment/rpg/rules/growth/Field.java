package dev.fragment.rpg.rules.growth;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;

/**
 * The fight in hand, as growth plays it: both sides, the dice, the log, what waits until the move in hand is whole. Outside
 * the rules it is read: what lies on the ground, what is laid and by whom, which faces do nothing ({@link Fight#field}).
 */
public final class Field {
    public final Fight fight;
    public final Rules k;
    public final RulesData data;
    public final Growth growth;
    /** The party; the enemies, which grow when a splitting elite falls. */
    public final List<Unit> party, foes;
    final Rng rng;
    final FightLog log;
    /** Whoever decides for the party. */
    Asks asks;
    /** The fight's loop, which gives a member an action out of its turn. */
    Rounds rounds;
    /** Growth's tallies by name, for the measuring tools and the tests (the model's res.g). */
    public final Map<String, Integer> tally = new java.util.TreeMap<>();

    /** What waits until the move in hand is whole, first in first out. */
    final ArrayDeque<Runnable> todo = new ArrayDeque<>();
    /** The last element each hero's moves carried in this fight, newest first. */
    final List<Lent> lent = new ArrayList<>();
    /** The enemies that fell, in order. */
    final List<Unit> gone = new ArrayList<>();
    /** Who was wary of the roll in hand, and who warned them. */
    Map<Unit, Unit> wary = Map.of();
    /** How many have been nailed to the end of the order. */
    int nailed;
    /** The round and the turn, counted, for what happens once in one. */
    int round, turn;
    /** (THINGS) The fight's first big blow has come to nothing (Own.CROWN). */
    boolean crowned;

    record Lent(Skill.Element element, Unit by) { }

    Field(Fight fight, List<Unit> party, List<Unit> foes, Rng rng, FightLog log) {
        this.fight = fight;
        k = fight.k;
        data = fight.data;
        growth = data.growth();
        this.party = party;
        this.foes = foes;
        this.rng = rng;
        this.log = log;
    }

    // ---- writing

    void count(String what) {
        count(what, 1);
    }

    void count(String what, int n) {
        tally.merge(what, n, Integer::sum);
    }

    /** A card's or a form's own doing: whose, which, what. */
    Grew.Note tell(Grew.What what, Unit by, String src) {
        return new Grew.Note(this, what, by, src);
    }

    /** What is nobody's card's. */
    Grew.Note say(Grew.What what) {
        return new Grew.Note(this, what, null, null);
    }

    /** A line of a card's or a form's for the log alone. */
    void note(Unit by, String src, String text) {
        tell(Grew.What.NOTE, by, src).say(text);
    }

    /** ... a line that is nobody's, as it stands. */
    void note(String line) {
        say(Grew.What.NOTE).line(line);
    }

    /** The move in hand is whole: what waited for that happens now, in the order it was asked for; what that asks for comes after. */
    void whole() {
        while (!todo.isEmpty()) todo.poll().run();
    }

    /** u has laid something. The caller tells of it (LAID). */
    Thing lay(Unit u, Thing th) {
        u.things.add(th);
        count("laid:" + th.src);
        return th;
    }

    /** Something laid is over. used: 1 it was used up, 0 its turns are out, or its owner fell. */
    void ends(Thing th, int used) {
        if (th.by.things.remove(th)) tell(Grew.What.OVER, th.by, th.src).thing(th).n(used).quiet();
    }

    /** A mark is put on a body; one of the same name is begun again. The caller tells of it (WEARS). */
    Mark wear(Unit t, String name, int turns, Unit by, String src) {
        Mark m = new Mark(name, turns, by, src);
        t.worn.put(name, m);
        return m;
    }

    /** ... with nothing for the log to say. */
    Mark wears(Unit t, String name, int turns, Unit by, String src) {
        Mark m = wear(t, name, turns, by, src);
        tell(Grew.What.WEARS, by, src).on(t).word(name).n(turns).quiet();
        return m;
    }

    /** A mark goes: used (1), or its time is over (0). The mark, or null if it wore none. */
    Mark shed(Unit t, String name, int used) {
        Mark m = t.worn.remove(name);
        if (m != null) tell(Grew.What.SHEDS, m.by, m.src).on(t).word(name).n(used).quiet();
        return m;
    }

    // ---- reading

    /** What this side's living members have laid of a kind, in seat order, each one's in the order laid. */
    static List<Thing> things(List<Unit> team, Thing.Kind kind) {
        List<Thing> out = null;
        for (Unit u : team) {
            if (u.things.isEmpty() || u.hp <= 0) continue;
            for (Thing th : u.things) {
                if (th.kind != kind) continue;
                if (out == null) out = new ArrayList<>(2);
                out.add(th);
            }
        }
        return out == null ? List.of() : out;
    }

    /** The first stance of this kind that holds for this side, or null. */
    static Thing stance(List<Unit> team, Words.Stance st) {
        for (Unit u : team) if (u.hp > 0) for (Thing th : u.things) if (th.kind == Thing.Kind.STANCE && th.stance == st) return th;
        return null;
    }

    /** The stance that holds for the band, or null. */
    public Thing stance(Words.Stance st) {
        return stance(party, st);
    }

    /** Everything the heroes have laid that still holds, hero by hero, in the order laid. */
    public List<Thing> laid() {
        List<Thing> out = new ArrayList<>();
        for (Unit u : party) if (u.hp > 0) out.addAll(u.things);
        return out;
    }

    /** ... of one kind. */
    public List<Thing> laid(Thing.Kind kind) {
        return List.copyOf(things(party, kind));
    }

    /** What lies under a rank of a side (Unit.PARTY, Unit.ENEMIES) now, one of each kind of ground at the most. */
    public List<Thing> ground(int side, UnitDef.Rank rank) {
        List<Thing> out = new ArrayList<>();
        for (Words.Ground g : Words.Ground.values()) {
            Thing th = ground(side, rank, g);
            if (th != null) out.add(th);
        }
        return out;
    }

    private Thing ground(int side, UnitDef.Rank rank, Words.Ground g) {
        for (Unit h : party) {
            if (h.hp > 0) for (Thing th : h.things) if (th.kind == Thing.Kind.GROUND && th.ground == g && th.side == side && th.rank == rank) return th;
        }
        return null;
    }

    /** The ground of this kind under a body now (the first hero's in seat order), or null. */
    Thing groundUnder(Unit t, Words.Ground g) {
        return ground(t.side, t.stands(), g);
    }

    /** The faces of an enemy's die that do nothing to this member now: shut by a wall, or cut into a shield (a 20 always strikes, but for a scar). */
    public TreeSet<Integer> shut(Unit member) {
        TreeSet<Integer> out = new TreeSet<>();
        for (int face = 1; face <= 20; face++) if (Faces.shutBy(member, face) != null) out.add(face);
        return out;
    }

    /** The faces that are gold on a member's die now: his own, and those another shares with the band. */
    public TreeSet<Integer> gold(Unit member) {
        return new TreeSet<>(Faces.goldOf(member));
    }

    /** The sides of the die a Rally or a banner lends a member's every attack roll; 0 for none. */
    public int lent(Unit member) {
        return Faces.standingDie(member);
    }

    /** Will this enemy's next action do nothing: lost, shut in ice, its blow broken, walking back? */
    public boolean idle(Unit enemy) {
        return Turns.idle(enemy);
    }

    /** The enemies in the order a move goes round them from its target ("ring order"): whom a second bolt would find. */
    public List<Unit> ring(Unit target) {
        return Bodies.ring(target, dev.fragment.rpg.rules.Dice.living(target.team));
    }

    /** Dice, flips and other counts, keyed by name (for the checks). */
    Map<String, Integer> counts() {
        return new HashMap<>(tally);
    }
}
