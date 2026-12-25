package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Grew;
import dev.fragment.rpg.rules.growth.Grew.What;
import dev.fragment.rpg.rules.growth.Move;
import dev.fragment.rpg.rules.growth.Thing;
import dev.fragment.rpg.stage.StagePlayer.Act;
import dev.fragment.rpg.stage.StagePlayer.Hit;
import dev.fragment.rpg.stage.StagePlayer.Shown;
import dev.fragment.rpg.stage.StagePlayer.Snap;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.EnumSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * What cards, evolutions and trophies do, as the stage plays it (Dec 22): the part of the {@link StagePlayer} that is there only
 * with Rules.GROWTH on. It keeps what growth tells ({@link Grew}) in the order it is told, with the blow it came with, and
 * writes the cues for it when the move is built.
 *
 * <p>Three things growth can do that a move of old never did:
 * <ul>
 * <li><b>One move, many throws.</b> Five embers, a second swing, every hero's free Strike: each further roll is a leg of the same
 * move, a short beat after the one before it, with its own way there and its own hit. All of it is fitted to the length a
 * move may have ({@link #CAP}): the legs close up before the move grows.
 * <li><b>Things that happen by themselves.</b> A rock lands as her turn starts, fire bites who stands in it, a wall takes a blow:
 * a loose move, nobody's, made of what was told until the next thing begins.
 * <li><b>Things that stand.</b> They are read off the rules' state each time ({@link Holds}).
 * </ul>
 *
 * <p>Every kind of event has something to show: numbers, plates, dice and words are written here; which picture goes with them is
 * data ({@link Forms}). A kind that wrote nothing is noted ({@link #silent}), and a test holds that none ever does.
 */
final class Evolved {
    private static final double NONE = Double.NaN;

    /** The longest a member's move may play from the click to the next turn, ms; a Signature's; an enemy's; what happens by itself. */
    static final int CAP = 2200, SIGNATURE = 3500, ENEMY = 2600, ALONE = 1800;
    /** The least two throws of one move are apart, ms: two of the server's ticks. */
    static final int CLOSE = 66;

    /** One thing growth told, and how everything stood then. */
    static final class Note {
        final Grew e;
        final Snap s;
        /** What was laid, as it was then: the thing itself goes on changing. */
        final int turns, n;
        /** The fall of the one it is about was told after it: this took it. */
        boolean fell;
        /** Whom else it took: a blow that was split over the band. */
        final List<Unit> took = new ArrayList<>(0);
        /** The two a splitting elite left as this put it down. */
        List<Unit> split;

        Note(Grew e, Snap s) {
            this.e = e;
            this.s = s;
            turns = e.thing() == null ? 0 : e.thing().turns;
            n = e.thing() == null ? 0 : e.thing().n;
        }

        int hp(Unit u) {
            Integer x = s.hp.get(u);
            return x == null ? u.hp : x;
        }

        double shield(Unit u) {
            Double x = s.shield.get(u);
            return x == null ? u.shield : x;
        }

        @Override
        public String toString() {
            return e.what() + (e.src() == null ? "" : " " + e.src());
        }
    }

    /** What growth told of one move, or of one throw of it. */
    static final class Told {
        /** Nobody's move: what a turn's start or an enemy's spent action tells. */
        boolean loose;
        /** All of it is told, whether it rolled or not. */
        boolean whole;
        /** Before its first roll; between the roll and its first blow; for a move with no roll, as it lands. */
        final List<Note> early = new ArrayList<>(0), read = new ArrayList<>(0), late = new ArrayList<>(0);
        /** The throws after the first; all of them, for a loose one. */
        final List<Act> legs = new ArrayList<>(0);
        /** What called this throw, or null: another die of the same cast. */
        Note call;
        /** The rest of a throw that others came in between of: its die is known already. */
        boolean goesOn;
        /** A throw is called and its roll not told yet, and what was told since. */
        Note calling;
        final List<Note> lead = new ArrayList<>(0);
        /** The rules as a move with no roll left them, before anything growth told after. */
        Snap landed;
        /** How long after the throw before it each leg's first blow lands, ms, and all of them together. */
        int[] gaps = {};
        int extra;

        boolean whole() {
            return whole;
        }

        boolean has(Hit h) {
            for (Act l : legs) if (l.hits.contains(h)) return true;
            return false;
        }
    }

    /** Told before the roll it announces. */
    private static final Set<What> CALLS = EnumSet.of(What.EXTRA, What.BACK, What.AGAIN, What.SPINS, What.FREE, What.LANDS, What.COMES_AGAIN, What.DIVES, What.BLOW_FALLS,
            What.BOTH_DICE, What.SWINGS_AGAIN, What.ILL_BREAKS, What.LUCKY, What.STONES_FLY, What.STRIKES, What.WATCHED, What.LIGHTNING, What.COMES_AT);
    /** Told before a move does anything: what it costs, whose light it takes, the dice it is thrown with. */
    private static final Set<What> FIRST = EnumSet.of(What.PAID_BLOOD, What.BORROWS, What.DICE, What.FLIPPED, What.MEND_ROLL, What.CONTEST, What.DIE_TAKEN, What.DIE_TURNED);
    /** Told as a blow is read, before it lands: they are that blow's. */
    private static final Set<What> READ = EnumSet.of(What.SPLIT, What.WOUND_WAITS, What.CAUGHT, What.COUNTS, What.STONE_BREAKS, What.DEEPER, What.WALL_BEATEN);
    /** What takes health or gives it, so that a number moves on a plate. */
    private static final Set<What> HEALTH = EnumSet.of(What.HARM, What.BURNS, What.ECHO, What.MENDED, What.STANDS_UP, What.WOUNDS_LAND, What.PAID_BLOOD, What.SWALLOWED);
    /** An enemy's whole action, spent without a roll. */
    private static final Set<What> SPENT = EnumSet.of(What.WALKS_BACK, What.NOTHING, What.STRIKES_NOTHING, What.FALLS_IN);
    /** What is seen as it happens and waited for by nobody. */
    private static final Set<What> QUIET = EnumSet.of(What.SHEDS, What.OVER, What.COUNTS, What.LAID, What.WEARS, What.FLAMES, What.GOLD, What.FACES_SHUT, What.NOTE);

    private final StagePlayer p;
    final Forms forms;
    final Holds holds;
    /** The kinds of events that wrote no cue, for the tests: there should be none. */
    final Set<String> silent = new TreeSet<>();
    /** How often what stands had to be put right at the end, unseen (as {@link StagePlayer#nets}): never, when all was told. */
    int nets;
    /** What was put right last, for whoever has to mend the gap. */
    String netted;
    private int round;
    private Unit turn;
    /** Whoever is out of everyone's reach, behind the enemies. */
    private final Set<Unit> out = java.util.Collections.newSetFromMap(new IdentityHashMap<>());
    /** What a throw was called by when the fight stopped to ask, for the throw that is told after the answer. */
    private Note carried;
    private final List<Note> carriedLead = new ArrayList<>(0);
    /** The last moment a plate's word or anything that stands was changed: what is told later never shows sooner. */
    private int clock;
    /** When the health on each plate last moved in this segment: what is told later never moves it sooner. */
    private final Map<Unit, Integer> moved = new IdentityHashMap<>();
    /** When a word was last said over each, and the latest one may be said. */
    private final Map<Unit, Integer> said = new IdentityHashMap<>();
    private int bound = Integer.MAX_VALUE;
    /** When the last white flashes were, so that no second has more than three. */
    private final List<Integer> flashes = new ArrayList<>();
    /** The beats of the throws after the first: written once the move's own is. */
    private final List<Beat> inner = new ArrayList<>();

    Evolved(StagePlayer p, Forms forms) {
        this.p = p;
        this.forms = forms;
        this.holds = new Holds(forms);
    }

    // ---- hearing

    void begin() {
        down.clear();
        holds.clear();
        silent.clear();
        carried = null;
        carriedLead.clear();
        said.clear();
        flashes.clear();
        round = 0;
        turn = null;
        nets = 0;
        clock = 0;
    }

    Map<String, Holds.Hold> want() {
        return holds.want(p.party, p.foes);
    }

    private static Told of(Act a) {
        if (a.grown == null) a.grown = new Told();
        return a.grown;
    }

    /** The move that is being told: the last answer whose roll is known, or the move itself; null when nothing is open. */
    private Act open() {
        for (int i = p.queued.size() - 1; i >= 0; i--) if (p.queued.get(i).roll != null) return p.queued.get(i);
        return p.act;
    }

    private Act loose() {
        p.closeTurn();
        Act a = new Act();
        of(a).loose = true;
        p.act = a;
        return a;
    }

    /** The last throw of a move whose roll is told; null if none is. */
    private static Act thrown(Act a) {
        List<Act> legs = of(a).legs;
        for (int i = legs.size() - 1; i >= 0; i--) if (legs.get(i).roll != null) return legs.get(i);
        return a.roll != null ? a : null;
    }

    void told(Grew e) {
        if (e.what() == What.NOTE) return;
        p.settled();                                        // what the blow before it changed is known; the rest is this event's
        Note n = new Note(e, p.snapAll());
        Act a = open();
        if (a == null) a = loose();
        Told g = of(a);
        if (CALLS.contains(e.what())) {
            uncalled(a);
            g.calling = n;
            return;
        }
        if (g.calling != null) {
            g.lead.add(n);
            return;
        }
        Act next = g.legs.isEmpty() ? null : g.legs.get(g.legs.size() - 1);
        if (next != null && next.roll == null) {            // an enemy called out, about to throw
            of(next).early.add(n);
            return;
        }
        Act t = thrown(a);
        if (t != null) {
            if (t.hits.isEmpty()) of(t).read.add(n);
            else t.hits.get(t.hits.size() - 1).after.add(n);
        } else if (g.loose || a.skill == null && a.power == null || a.skill != null && a.skill.kind != Skill.Kind.ATTACK && (g.landed != null || !FIRST.contains(e.what()) && e.what() != What.SHIELDED)) {
            g.late.add(n);
        } else if (e.what() == What.LAID) {                 // it is laid and lands later: no roll of its own will come
            g.late.add(n);
            g.whole = true;
        } else {
            g.early.add(n);
            if (e.what() == What.CONTEST && "lost".equals(e.word())) g.whole = true;
        }
    }

    /** A landing after a blow's own (an Afterglow, a Sunburst): told in its place among what growth told. word: its name; element: "burn" for a Burn's bite, else the blow's. */
    void again(String word, int damage, Unit target, String element) {
        Act a = open();
        Act t = a == null ? null : thrown(a);
        String of = element != null ? "fire" : t == null ? "arcane" : p.actions.plan(p.k, t.actor, t.skill, true, 1).element;
        told(new Grew(What.ECHO, t == null ? null : t.actor, word, target, null, null, null, damage, target.hp, of, null, null, null));
    }

    /** A vengeful elite's last blow at who felled it, in its place among what growth told. */
    void venges(Unit dying, Unit killer, int damage) {
        told(new Grew(What.HARM, null, "Vengeance", killer, dying, null, null, damage, killer.hp, "hit", null, null, null));
    }

    /** What was called and never rolled (nobody was left to hit) is told all the same. */
    void uncalled(Act a) {
        Told g = of(a);
        if (g.calling == null) return;
        List<Note> to = g.late;
        Act t = thrown(a);
        if (t != null) to = t.hits.isEmpty() ? of(t).read : t.hits.get(t.hits.size() - 1).after;
        to.add(g.calling);
        to.addAll(g.lead);
        g.calling = null;
        g.lead.clear();
    }

    /** The move whose roll this is: found is the one a fight without growth would give it to. */
    Act forRoll(Roll r, Act found) {
        if (found != null && found != p.act) {              // a Payback, a Follow Shot: an answer that waited for its roll
            of(found);
            return found;
        }
        Act a = open();
        if (a == null) a = loose();
        Told g = of(a);
        for (Act l : g.legs) if (l.roll == null && l.actor == r.actor) return l;         // an enemy called out, its blow known already
        boolean its = found == a && !g.loose && g.calling == null && (a.payback || a.free || a.power != null || a.skill != null && (a.skill.kind == Skill.Kind.ATTACK || a.skill.kind == Skill.Kind.HOLD));
        if (its) return a;
        Act l = new Act();
        l.actor = r.actor;
        l.skill = r.skill;
        Told lg = of(l);
        if (g.calling == null && carried != null) {
            lg.call = carried;
            lg.early.addAll(carriedLead);
        } else {
            lg.call = g.calling;
            lg.early.addAll(g.lead);
        }
        g.calling = null;
        g.lead.clear();
        carried = null;
        carriedLead.clear();
        g.legs.add(l);
        return l;
    }

    /**
     * The throw a told roll belongs to. A blow turned onto another carries the same dice: it is the roll now. A throw that others
     * have come in between of (each body it hits may call one), or that was begun before the fight stopped to ask, goes on as a
     * throw of its own, so that all is seen in the order it happened.
     */
    Act ofRoll(Roll r) {
        Act last = null, same = null;
        for (Act a : every()) {
            if (a.roll == null) continue;
            last = a;
            if (a.roll == r || a.actor == r.actor && a.roll.dice == r.dice) same = a;
        }
        if (same != null && same == last) {
            same.roll = r;
            return same;
        }
        Act to = open();
        if (to == null) to = loose();
        Act l = new Act();
        l.actor = r.actor;
        l.skill = r.skill;
        l.roll = r;
        of(l).goesOn = true;
        of(to).legs.add(l);
        return l;
    }

    /** Every open throw, in the order told. */
    private List<Act> every() {
        List<Act> out = new ArrayList<>();
        if (p.act != null) {
            out.add(p.act);
            if (p.act.grown != null) out.addAll(p.act.grown.legs);
        }
        for (Act q : p.queued) {
            out.add(q);
            if (q.grown != null) out.addAll(q.grown.legs);
        }
        return out;
    }

    Hit lastHit(Unit target) {
        Hit last = null;
        for (Act a : every()) for (Hit h : a.hits) if (h.target == target) last = h;
        return last;
    }

    /** The last blow this one struck in what is open, or null. */
    Hit lastBy(Unit actor) {
        Hit last = null;
        for (Act a : every()) if (a.actor == actor && !a.hits.isEmpty()) last = a.hits.get(a.hits.size() - 1);
        return last;
    }

    List<Hit> openHits() {
        List<Hit> out = new ArrayList<>();
        for (Act a : every()) out.addAll(a.hits);
        return out;
    }

    /** An enemy called out acts inside the move that called it: its blow is a leg of that move. */
    boolean within(Unit actor, Skill skill, Unit target) {
        Act a = p.act;
        if (a == null || a.grown == null || a.grown.calling == null || a.grown.calling.e.what() != What.COMES_AT || a.grown.calling.e.on() != actor) return false;
        Act l = new Act();
        l.actor = actor;
        l.skill = skill;
        l.target = target;
        of(l).call = a.grown.calling;
        of(l).early.addAll(a.grown.lead);
        a.grown.calling = null;
        a.grown.lead.clear();
        a.grown.legs.add(l);
        return true;
    }

    /** What an enemy's turn told before its move: its marks at work, whom it turns on. It is seen as the move is announced. */
    List<Note> foreword(Unit actor) {
        Act a = p.act;
        if (a == null || a.grown == null || !a.grown.loose || actor.side != Unit.ENEMIES || actor != turn || !a.grown.legs.isEmpty()) return null;
        uncalled(a);
        for (Note n : a.grown.late) if (n.fell || SPENT.contains(n.e.what())) return null;
        p.act = null;
        return a.grown.late;
    }

    void opens(Act a, List<Note> foreword) {
        Told g = of(a);
        if (foreword != null) g.early.addAll(foreword);
    }

    /** A move without a roll has done what it does; what is told from here on came of it. */
    void landed() {
        Act a = p.act;
        if (a != null && a.grown != null && !a.grown.loose && a.grown.landed == null) {
            p.settled();
            a.grown.landed = p.snapAll();
        }
    }

    /** The fight goes on to something else: whatever is open is all told. */
    void whole() {
        for (Act a : every()) {
            uncalled(a);
            of(a).whole = true;
        }
    }

    /** The fight stops, to ask or because a member's action is over: a throw that is called and not rolled waits for the answer. */
    void asked() {
        Act a = p.act;
        if (a == null || a.grown == null) return;
        Told g = a.grown;
        if (g.calling != null && g.calling.e.what() != What.COMES_AGAIN) {
            carried = g.calling;
            carriedLead.addAll(g.lead);
            g.calling = null;
            g.lead.clear();
        } else {
            uncalled(a);
        }
        // its die is thrown and the fight asks before it is read: what it does is told after the answer
        if (!g.legs.isEmpty()) {
            Act l = g.legs.get(g.legs.size() - 1);
            if (l.roll != null && l.hits.isEmpty() && of(l).read.isEmpty()) g.legs.remove(l);
        }
        if (g.loose && g.legs.isEmpty() && g.late.isEmpty() && g.early.isEmpty()) p.act = null;
    }

    /** What was told is a segment now, and the next one's clock starts at 0. */
    void taken() {
        down.clear();
        clock = 0;
        flashes.clear();
        said.clear();
        moved.clear();
    }

    /** Is this move still to be told: nothing of it is known yet but what it cost? */
    boolean waits(Act a) {
        Told g = of(a);
        if (g.whole || g.loose || !g.legs.isEmpty()) return false;
        if (a.roll != null) return a.hits.isEmpty() && g.read.isEmpty();       // thrown, and not read yet: may a die be turned?
        if (a.payback || a.free || a.power != null) return true;
        if (a.skill == null) return false;                  // a Guard
        if (a.skill.kind == Skill.Kind.ATTACK || a.skill.kind == Skill.Kind.HOLD) return true;
        return g.landed == null && g.late.isEmpty() && a.stood.isEmpty();
    }

    /** The last thing told of a unit's health in these throws: a blow, or a note; null if none is. */
    private static Object last(Unit u, List<Act> in) {
        Object last = null;
        for (Act a : in) {
            Told g = of(a);
            List<Note> before = new ArrayList<>(g.early);
            if (g.call != null) before.add(0, g.call);
            before.addAll(g.read);
            if (a.hits.isEmpty()) before.addAll(g.late);
            for (Note n : before) if (took(n, u)) last = n;
            for (Hit h : a.hits) {
                for (Note n : h.before) if (took(n, u)) last = n;
                if (h.target == u) last = h;
                for (Note n : h.after) if (took(n, u)) last = n;
            }
        }
        return last;
    }

    /** Who took this unit's last health: a blow, or something growth told of. False if neither is open. */
    boolean fell(Unit u) {
        Object last = last(u, every());
        if (last instanceof Hit h) {
            h.fell = true;
            return true;
        }
        if (last instanceof Note n) {
            n.fell = true;
            return true;
        }
        for (Act a : every()) {
            for (Hit h : a.hits) {
                for (Note n : h.before) {
                    if (n.e.what() != What.SPLIT || h.snap == null || h.snap.hp.getOrDefault(u, 1) > 0) continue;
                    n.took.add(u);
                    return true;
                }
            }
        }
        return false;
    }

    /** The note that put this unit down, if one did. */
    Note took(Unit u) {
        Object last = last(u, every());
        return last instanceof Note n && n.fell ? n : null;
    }

    private static boolean took(Note n, Unit u) {
        return n.e.on() == u && (HEALTH.contains(n.e.what()) || n.e.what() == What.DARES && "runs".equals(n.e.word()));
    }

    void round(int number, int at) {
        round = number;
        holds.passes(round, null, later(at), p.cues);
    }

    /** A body burns: it is its own turn, whatever told of it. */
    void burns(Unit u) {
        turn = u;
    }

    void turn(Unit u, int at) {
        turn = u;
        holds.passes(round, u, later(at), p.cues);
        holds.turn(p.party);
        stand(want(), at);
    }

    void over(int at, int bare) {
        holds.over(later(at), bare, p.cues);
        for (Unit u : out) if (!p.see(u).down) move(at, "back", u, null, null, 600);       // whoever is still behind them comes home
        out.clear();
    }

    /** Does a form show a shield or a status of this body by a look of its own? */
    boolean own(Unit u, String key) {
        return key != null && holds.own(u, key);
    }

    /** What stands as the fight begins. */
    void stands() {
        holds.sync(want(), 0, p.cues);
    }

    /** Nothing is open: what stands is what the rules say. */
    void net(int at) {
        if (p.act != null || !p.queued.isEmpty() || midway() || p.over()) return;
        int before = p.cues.size();
        if (holds.sync(want(), later(at), p.cues) == 0) return;
        nets++;
        netted = p.cues.get(before).toString();
    }

    /** Has the fight stopped in the middle of a throw that is told only after the answer? Then the rules are ahead of the stage. */
    boolean midway() {
        return carried != null;
    }

    /** What stood at a moment comes up, never before what was told before it. */
    void stand(Map<String, Holds.Hold> then, int at) {
        holds.sync(then, later(at), p.cues);
    }

    /** The marks of growth on a body, as words of its plate. */
    void words(Unit u, Set<String> w) {
        for (dev.fragment.rpg.rules.growth.Mark m : u.worn.values()) {
            String word = forms.sign(m.name).word();
            if (word != null) w.add(m.n > 1 ? word + " " + m.n : word);
        }
        if (u.skip > 0 && u.side == Unit.ENEMIES) w.add("no turn");
        if (u.fate > 0) w.add("next die " + u.fate);
    }

    int later(int at) {
        clock = Math.max(clock, at);
        return clock;
    }

    // ---- the plan of a move: what its form changes, how much longer its throws make it, how short it has to be

    Forms.Row row(Skill s) {
        return s instanceof Move m && m.form != null ? forms.of(m.form) : null;
    }

    private int cap(Act x) {
        return x.actor.side == Unit.ENEMIES ? ENEMY : x.skill != null && x.skill == x.actor.sig ? SIGNATURE : CAP;
    }

    /** How long after the throw before it a throw lands, by what called it, ms: before the move is fitted. */
    private int gap(Act x, Act l) {
        Forms.Row row = row(l.skill);
        if (of(l).goesOn) return 200;
        What call = of(l).call == null ? null : of(l).call.e.what();
        if (call == null) return row != null && row.gap() > 0 ? row.gap() : l.skill instanceof Move m && m.dice > 2 ? 130 : 320;
        return switch (call) {
            case EXTRA, STONES_FLY -> 280;
            case BACK, DIVES -> 440;
            case SPINS -> 330;
            case ILL_BREAKS -> 190;
            case BOTH_DICE -> 240;
            case COMES_AT -> 280;
            case AGAIN, LUCKY, LIGHTNING -> 380;
            default -> 350;
        };
    }

    private int[] measure(Act x) {
        Told g = of(x);
        int[] gaps = new int[g.legs.size()];
        for (int i = 0; i < gaps.length; i++) gaps[i] = gap(x, g.legs.get(i));
        return gaps;
    }

    private static int sum(int[] of) {
        int n = 0;
        for (int i : of) n += i;
        return n;
    }

    /** The throws close up until they take no more than room, ms; never closer than CLOSE: where that is still too long, several land together. */
    private static void close(Told g, int[] wish, int room) {
        int all = sum(wish), n = wish.length;
        g.gaps = wish.clone();
        room = Math.max(CLOSE, room);
        if (all > room) for (int i = 0; i < n; i++) g.gaps[i] = Math.max(CLOSE, (int) (wish[i] * (double) room / all));
        if (n * CLOSE > room) {
            int together = (n * CLOSE + room - 1) / room;
            for (int i = 0; i < n; i++) g.gaps[i] = i % together == 0 ? CLOSE : 0;
        }
        g.extra = sum(g.gaps);
        for (int i = n - 1; i >= 0 && g.extra > room; i--) {        // the least a throw keeps may still sum to more
            int less = Math.min(g.extra - room, g.gaps[i] - Math.min(g.gaps[i], CLOSE));
            g.gaps[i] -= less;
            g.extra -= less;
        }
    }

    Actions.Plan plan(Act x, Skill s, boolean again) {
        return fits(x, own(x.actor, s, again, x.roll == null && s.kind == Skill.Kind.ATTACK), 0);
    }

    /** The timings of a move with what its form changes of them. laid: it is a cast that waits, and is only laid now. */
    private Actions.Plan own(Unit u, Skill s, boolean again, boolean laid) {
        Forms.Row row = row(s);
        com.google.gson.JsonObject own = row == null ? null : row.plan();
        if (laid && own != null && dev.fragment.rpg.rules.Json.has(own, "lay")) own = own.getAsJsonObject("lay");
        return p.actions.plan(p.k, u, s, again, p.opt.speed, own);
    }

    /** Does this one run, or leap, to whom it strikes? */
    static boolean runs(Actions.Plan own) {
        return own.reach.equals("dash") || Paths.leaps(own.reach);
    }

    /** The plan short enough for what it holds. more: what the body's own clip added to the wind-up. */
    Actions.Plan fits(Act x, Actions.Plan own, int more) {
        Told g = of(x);
        int cap = cap(x), least = own.announce + own.windup + more + own.travel + own.hits + Math.min(own.recoil, Actions.Plan.MIN_RECOIL);
        close(g, measure(x), cap - least);
        return own.fitted(cap, g.extra + more, p.actions.turnLead, true, more > 0 ? own.windup : p.actions.minWindup);
    }

    // ---- building a move: called by the stage player where a move of old has no word for it

    /** Whoever growth's part of the move is about is part of the move: their plates stay up. */
    void involve(Act x, List<Unit> involved) {
        Told g = of(x);
        if (x.target != null && x.target.hp >= 0 && x.hits.isEmpty() && !involved.contains(x.target)) involved.add(x.target);
        List<Act> all = new ArrayList<>(g.legs);
        all.add(x);
        for (Act a : all) {
            if (a.actor != null && !involved.contains(a.actor)) involved.add(a.actor);
            for (Hit h : a.hits) if (!involved.contains(h.target)) involved.add(h.target);
            for (Note n : notes(a)) {
                if (n.e.on() != null && !involved.contains(n.e.on())) involved.add(n.e.on());
                if (n.e.what() == What.EVENED) for (Unit m : p.party) if (!involved.contains(m)) involved.add(m);
            }
        }
    }

    private static List<Note> notes(Act a) {
        Told g = of(a);
        List<Note> out = new ArrayList<>();
        if (g.call != null) out.add(g.call);
        out.addAll(g.early);
        out.addAll(g.read);
        for (Hit h : a.hits) {
            out.addAll(h.before);
            out.addAll(h.after);
        }
        out.addAll(g.late);
        return out;
    }

    /** The move is over: whatever it changed besides that nobody told is so from here on (the count of a barb, a die she is owed). */
    void closing(Act x, int at) {
        pays(at);
        for (Unit u : p.all()) {
            Shown sh = p.see(u);
            if (sh.down || u.hp <= 0 || Math.rint(sh.shield) == Math.rint(u.shield)) continue;
            if (u.shield > sh.shield) p.put(at, Cue.Kind.EFFECT, "shield", u, null, 0, NONE, NONE, null);
            p.put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(u.shield), null);
            sh.shield = u.shield;
        }
        p.told(p.snapAll(), at, x.actor, true);
    }

    /** What the band has gained by the end of a move, whoever's it was: mana and Signatures. */
    void pays(int at) {
        for (Unit m : p.party) {
            p.mana(m, at);
            p.charge(m, at);
        }
    }

    /**
     * Before the build: a note told after one blow that is about the next one's target goes with that; whoever is at no health and
     * has nothing left falls to the blow that did it, though the rules say so only once the whole move is over (the fight may
     * stop in it to ask). end: the end of the move, for its words.
     */
    void opening(Act x, int end) {
        bound = end - 60;
        inner.clear();
        List<Act> all = new ArrayList<>();
        all.add(x);
        all.addAll(of(x).legs);
        for (Unit u : p.all()) {
            if (u.hp > 0 || p.see(u).down) continue;
            Object last = last(u, all);
            if (last instanceof Hit h && h.hpAfter <= 0) h.fell = true;
            else if (last instanceof Note n && n.hp(u) <= 0) n.fell = true;
        }
        Hit was = null;
        for (Act a : all) {
            if (!a.hits.isEmpty()) {
                a.hits.get(0).before.addAll(0, of(a).read);
                of(a).read.clear();
            }
            for (Hit h : a.hits) {
                if (was != null) {
                    for (Note n : List.copyOf(was.after)) {
                        if (n.e.on() != h.target || h.target == was.target || !READ.contains(n.e.what()) && !(n.e.what() == What.MENDED && "soak".equals(n.e.word()))) continue;
                        was.after.remove(n);
                        h.before.add(n);
                    }
                }
                was = h;
            }
            was = null;
        }
    }

    /** What came before the first throw: seen as he gathers, over by the time it lands. */
    void early(Act x, int wind, int die, int hit) {
        List<Note> now = new ArrayList<>(of(x).early);
        int blows = 0;
        for (Note n : now) if (HEALTH.contains(n.e.what()) && n.e.what() != What.PAID_BLOOD) blows++;
        int i = 0, from = Math.max(wind + 150, hit - 90 - 90 * blows);
        for (Note n : now) {
            int at = switch (n.e.what()) {
                case PAID_BLOOD, BORROWS, SHIELDED -> wind;
                case DICE, FLIPPED, MEND_ROLL, CONTEST, DIE_TAKEN, DIE_TURNED -> die;
                default -> HEALTH.contains(n.e.what()) ? Math.min(hit, from + 90 * i++) : wind + 60;
            };
            moment(n, at, x);
        }
    }

    /** When the move being built first let go of anything: a throw's bolt may leave before the blow ahead of it has landed, not before this. */
    private int released;

    /**
     * What flies in place of the spell's own bolt, to everyone this throw is at, there as it hits; for a cast that waits, what is
     * seen as it is laid. True if nothing of the spell's own flies: the row says what does, if anything.
     */
    boolean flies(Act t, Actions.Plan own, int at, int hit) {
        return flies(t, row(t.skill), own, at, hit);
    }

    private boolean flies(Act t, Forms.Row row, Actions.Plan own, int at, int hit) {
        boolean laid = t.roll == null && t.hits.isEmpty();
        if (row == null) return laid && t.skill.kind == Skill.Kind.ATTACK;
        String slot = laid ? "lay" : "fly";
        if (!laid && of(t).call != null) {                  // the way a call has of its own (an arrow that comes back)
            for (Forms.Line l : row.told(of(t).call.e.what().name())) if (l.does().equals("shot")) return true;
        }
        List<Unit> to = new ArrayList<>();
        for (Hit h : t.hits) if (!to.contains(h.target) && !splash(t, h)) to.add(h.target);
        if (to.isEmpty() && t.target != null) to.add(t.target);
        for (Forms.Line l : row.slot(slot)) {
            if (l.kin() != null && !l.kin().equals(kin(t))) continue;
            int from = l.ms() > 0 ? Math.max(Math.min(at, released), hit - l.ms()) : at;
            if (l.on() != null || to.isEmpty()) {
                line(l, row.id() + "." + slot, new Whom(t.actor, to.isEmpty() ? t.target : to.get(0), null, 0, null), from + l.at(), hit - from - l.at());
                continue;
            }
            int i = 0;
            for (Unit u : to) line(l, row.id() + "." + slot, new Whom(t.actor, u, null, 0, null), from + l.at() + l.each() * i, hit - from - l.at() - l.each() * i++);
        }
        return laid && t.skill.kind == Skill.Kind.ATTACK || row.slots().containsKey(slot);
    }

    /** A move begins to be built, and this is when it lets go; opened: when it began. */
    void release(int opened, int at) {
        this.opened = opened;
        released = at;
        struck = null;
        first = null;
        thrown = 1;
    }

    /** Which throw of its move is landing, from 1. */
    private int thrown = 1;

    private int opened;
    /** The first body of the throw that is landing: where a bolt leaps on from. */
    private Unit first;

    private static boolean splash(Act t, Hit h) {
        if (t.roll == null) return false;
        for (Roll.Reading r : t.roll.readings) if (r.target == h.target) return r.splash;
        return false;
    }

    /** What a throw is made of, for the lines that are only for one of these: what it has borrowed (Borrowed Fire's arrows), else its move's element; plain for none. */
    private static String kin(Act t) {
        Told g = of(t);
        for (List<Note> all : List.of(g.early, g.lead, g.read)) for (Note n : all) if (n.e.what() == What.BORROWS && n.e.word() != null) return n.e.word();
        return t.skill == null || t.skill.element == null ? "plain" : t.skill.element.word();
    }

    /** The row's lines for one moment of a throw. */
    void slot(Act t, String slot, Unit target, int at) {
        Forms.Row row = row(t.skill);
        if (row == null) return;
        for (Forms.Line l : row.slot(slot)) if (l.kin() == null || l.kin().equals(kin(t))) line(l, row.id() + "." + slot, new Whom(t.actor, target, null, 0, null), at + l.at(), l.ms());
    }

    /** As a blow is read: what came before it, and how long after it the next one on the same body lands. */
    void before(Act x, Act t, Hit h, int at, int next) {
        h.next = next;
        struck = h.target;
        for (Note n : h.before) {
            moment(n, at, x);
            if (n.e.what() == What.SPLIT) parts(n, h, at);
        }
    }

    /** A blow split over the band: everybody else's part of it, as it stood once the blow had landed. */
    private void parts(Note n, Hit h, int at) {
        for (Unit m : p.party) {
            Shown sh = p.see(m);
            Integer hp = h.snap == null ? null : h.snap.hp.get(m);
            if (m == h.target || sh.down || hp == null || hp >= sh.hp && h.snap.shield.get(m) >= sh.shield) continue;
            int part = Math.max(0, sh.hp - hp);
            double shield = h.snap.shield.get(m);
            p.cues.add(new Cue(at, Cue.Kind.NUMBER, "struck", m, null, 0, NONE, part, null, null, "Shared"));
            if (shield != sh.shield) p.put(at, Cue.Kind.PLATE, "shield", m, null, 0, Math.rint(sh.shield), Math.rint(shield), null);
            p.put(at, Cue.Kind.PLATE, "hp", m, null, 0, sh.hp, hp, null);
            p.put(at + 60, Cue.Kind.PLATE, "drain", m, null, p.actions.steps * p.actions.stepMs, NONE, NONE, null);
            sh.shield = shield;
            sh.hp = hp;
            if (n.took.contains(m) || hp <= 0 && m.hp <= 0) p.down(m, at + 80);
            else p.hurt(at + 60, "hurt", p.hurtRole(m, "hurt"), m);
        }
    }

    /** What a blow left: its row's own, then what growth told after it. until: the next blow of the move; with: those that land in the same instant after it. */
    void after(Act x, Act t, Hit h, int at, int answer, int until, List<Hit> with) {
        struck = h.target;
        String slot = h.miss ? "miss" : splash(t, h) && !rows(t, "beside").isEmpty() ? "beside" : "hit";
        slot(t, slot, h.target, at);
        if (!h.miss && h.crit) slot(t, "crit", h.target, at);
        if (h.kills()) slot(t, "kill", h.target, at);
        if (!with.isEmpty()) {                              // what it did to one who is struck in the same instant shows before that
            for (Note n : List.copyOf(h.after)) {
                boolean struck = false;
                for (Hit o : with) struck |= o.target == n.e.on();
                if (!struck || !HEALTH.contains(n.e.what())) continue;
                h.after.remove(n);
                moment(n, at, x);
            }
        }
        after(x, h.after, answer, until);
        if (first == null) first = h.target;
    }

    private List<Forms.Line> rows(Act t, String slot) {
        Forms.Row row = row(t.skill);
        return row == null ? List.of() : row.slot(slot);
    }

    private void after(Act x, List<Note> notes, int from, int until) {
        if (notes.isEmpty()) return;
        int end = Math.max(from, Math.min(until, bound) - 1), step = Math.min(90, (end - from) / (notes.size() + 1));
        for (int i = 0; i < notes.size(); i++) moment(notes.get(i), from + step * (i + 1), x);
    }

    /** A move with no roll lands: the plates as it left them, then what came of it, one after another within room. */
    void lands(Act x, int at, int room) {
        Told g = of(x);
        if (g.landed != null) {
            for (Unit o : p.all()) p.state(o, at, g.landed);
            p.told(g.landed, at, x.actor, false);
        }
        if (x.skill == null || x.skill.kind != Skill.Kind.ATTACK) slot(x, "hit", x.target != null ? x.target : x.actor, at);      // an attack that rolls nothing now waits: nothing of it lands
        int n = g.late.size();
        int step = n == 0 ? 0 : Math.min(90, Math.max(0, room) / n);
        for (int i = 0; i < n; i++) moment(g.late.get(i), at + step * i, x);
    }

    /** A Guard, and what growth has come of it. */
    void guards(Act x, int at, int room, int end) {
        Told g = of(x);
        close(g, measure(x), CAP - end + at);
        release(at, at);
        opening(x, end + g.extra);
        lands(x, at, room);
        legs(x, at);
    }

    /** The throws after the first, each a beat after the one before; from: when the last blow of the first landed. When the last blow of all lands. */
    int legs(Act x, int from) {
        Told g = of(x);
        int at = from;
        for (int i = 0; i < g.legs.size(); i++) {
            int gap = i < g.gaps.length ? g.gaps[i] : CLOSE, hit = at + gap;
            thrown = i + 2;
            leg(x, g.legs.get(i), hit, i + 1 < g.legs.size() ? hit + g.gaps[i + 1] : Integer.MAX_VALUE, gap, false);
            at = hit;
        }
        return at;
    }

    /** The move is whole: its row's last word. */
    void whole(Act x, int at) {
        Unit t = null;
        for (Hit h : x.hits) if (t == null && !h.miss) t = h.target;
        if (x.hits.isEmpty()) t = x.target != null ? x.target : x.actor;
        if (t != null) slot(x, "whole", t, at);
    }

    /** Whom the last blow of the move being built was at, or whom its last burst came from: where what follows from it starts. */
    private Unit struck;

    /** The beats of the throws, once the move's own is written: whose blow each hit is, for whoever shows it. */
    void beats() {
        p.beats.addAll(inner);
        inner.clear();
        bound = Integer.MAX_VALUE;
    }

    /** The way the pieces of a swarm fly: they are all in the air at once, each let go of before the one ahead of it has struck. */
    private static final String SWARMS = "weaves";

    private static boolean swarms(Forms.Row row) {
        if (row != null) for (Forms.Line l : row.slot("fly")) if (l.does().equals("shot") && SWARMS.equals(l.where())) return true;
        return false;
    }

    /** One throw after the first of a move, or one of a loose one. gap: how long there is for its way; alone: it opens a loose move, and is waited for. */
    private void leg(Act x, Act l, int hit, int next, int gap, boolean alone) {
        Unit u = l.actor;
        Skill s = l.skill;
        Told lg = of(l);
        What call = lg.call == null ? null : lg.call.e.what();
        boolean made = row(s) == null && lg.call == null && u == x.actor;        // a throw the rules make up for the move itself (the light that comes back down at noon): it flies as the move does
        Actions.Plan own = call == What.LIGHTNING ? p.actions.plan(p.k, u, s, true, p.opt.speed, STORM) : made && comesDown(row(x.skill)) ? p.actions.plan(p.k, u, s, true, p.opt.speed, SILENT) : own(u, s, true, false);
        boolean guest = call == What.STRIKES, sky = call == What.LIGHTNING || call == What.ILL_BREAKS;
        boolean dash = runs(own) && !guest && !sky;
        int way = swarms(row(s)) ? own.travel : Math.max(CLOSE, Math.min(gap - (alone ? 80 : 20), dash ? Math.min(own.travel, 420) : Math.max(140, own.travel))), launch = hit - way;
        Unit first = l.hits.isEmpty() ? l.target != null ? l.target : lg.call == null ? null : lg.call.e.on() : l.hits.get(0).target;
        if (guest) strikes(lg.call, launch, hit, first);
        if (lg.call != null) moment(lg.call, launch - (alone ? Math.min(200, Math.max(0, gap - way)) : 0), x);
        for (Note n : lg.early) moment(n, launch, x);
        Note dice = thrownTogether(x);
        if (dice == null && l.roll != null && !lg.goesOn) roll(l, launch, 500);
        Clips.Clip c = guest || sky ? null : p.pick(u, dash ? "attack" : "release", s.name);
        if (!guest && !sky) p.put(Math.max(launch - (dash ? 0 : 60), hit - Math.max(way, c == null ? 0 : c.contact() + (dash ? 0 : way))), Cue.Kind.CLIP, dash ? "attack" : "release", u, null, 0, NONE, NONE, c == null ? null : c.name());
        boolean own1 = flies(l, made ? row(x.skill) : row(s), own, launch, hit);
        if (dash && first != null) {
            p.put(launch, Cue.Kind.MOVE, own.reach, u, first, way, NONE, NONE, null);
        } else if (!own1 && !guest && !sky && first != null && !own.reach.equals("none")) {
            boolean area = own.reach.equals("ground") || own.reach.equals("drop");
            Unit one = area || l.hits.size() > 1 && s.area != Skill.Area.LINE ? null : first;
            p.effect(launch, "travel", u, one, way, own, null);
        }
        if (own.travel > 0) p.sound(launch, "travel", 0, own);
        for (Note n : lg.read) moment(n, hit, x);
        first = null;
        int firstLanded = -1;
        for (int i = 0; i < l.hits.size(); i++) if (firstLanded < 0 && !l.hits.get(i).miss) firstLanded = i;
        int each = next == Integer.MAX_VALUE ? 60 : 0, room = next == Integer.MAX_VALUE ? next : next - hit;
        int stop = 0;
        for (Hit h : l.hits) if (!h.miss) stop = Math.max(stop, p.actions.stop(p.actions.weight(1, h.crit, h.kills()), each > 0 && l.hits.size() > 1 ? 66 : room));
        int hold = Math.min(own.holdFirst(), room);
        if (firstLanded >= 0 && (hold > 0 || stop > 0)) p.put(hit, Cue.Kind.HOLD, "hit", u, l.hits.size() == 1 ? first : null, hold, NONE, stop > 0 ? stop : NONE, null);
        for (int i = 0; i < l.hits.size(); i++) {
            Hit h = l.hits.get(i);
            before(x, l, h, hit, nextOn(x, l, i, hit));
            p.land(h, own, 1, hit, i == firstLanded ? hold : 0, room, i == firstLanded ? stop : 0, i, 0, u);
            if (lg.call != null && !h.miss) falls(lg.call, h.target, u, hit, i);
            after(x, l, h, hit, hit + p.actions.answer(hold, p.actions.weight(1, h.crit, h.kills()), room), next, l.hits.subList(i + 1, l.hits.size()));
        }
        if (dash && u != x.actor || dash && alone) p.put(hit + 120, Cue.Kind.MOVE, "home", u, null, p.actions.knockback, NONE, NONE, null);
        slot(l, "whole", first, hit);
        inner.add(new Beat(s.label() + ": " + u.name, u, s.name, launch, Math.max(200, Math.min(500, room)) + way, -1));
    }

    /** What a throw that an event called strikes with is lightning, whoever sent for it. */
    private static final com.google.gson.JsonObject STORM = new com.google.gson.JsonObject();

    /** ... and what a throw is that shows by itself what lands (its row's fly has a hit: a column of sun): no landing of its element's over it. */
    private static final com.google.gson.JsonObject SILENT = new com.google.gson.JsonObject();

    static {
        STORM.addProperty("element", "storm");
        com.google.gson.JsonObject none = new com.google.gson.JsonObject();
        none.addProperty("land", Casts.NONE);
        SILENT.add("effects", none);
    }

    private static boolean comesDown(Forms.Row row) {
        if (row != null) for (Forms.Line l : row.slot("fly")) if (l.does().equals("hit")) return true;
        return false;
    }

    /** The body a throw that an event called strikes just now: whom that event's lines on "hits" are about. */
    private Unit falls;

    /** What is seen of an event at each body that the throw it called strikes: its lines on "hits". */
    private void falls(Note call, Unit on, Unit by, int hit, int nth) {
        Forms.Row r = forms.of(call.e.src());
        if (r == null) return;
        falls = on;
        for (Forms.Line l : r.told(call.e.what().name())) {
            if ("hits".equals(l.on())) line(l, r.id() + ".hits", new Whom(by, on, null, call.e.n(), call.e), Math.max(opened, hit + l.at() + nth * l.each()), l.ms());
        }
        falls = null;
    }

    /** Whoever stands beside the band strikes: it sets out in time for its blow to fall on the hit. */
    private void strikes(Note n, int launch, int hit, Unit whom) {
        Holds.Hold h = holds.of(n.e.thing());
        if (h == null || !h.line().does().equals("guest")) return;
        Forms.Guest g = forms.guest(h.line().look());
        int at = Math.max(Math.min(opened, launch), Math.min(launch, hit - (g == null ? 300 : g.contact()) - 160));
        p.cues.add(Cue.strikes(at, h.key(), h.line().look() != null ? h.line().look() : "=" + h.name(), h.place(), h.on(), whom, hit - at));
    }

    /** The dice this move threw all at once, if it did: each throw then reads one of them. */
    private static Note thrownTogether(Act x) {
        for (Note n : notes(x)) if (n.e.what() == What.DICE && n.e.faces() != null && n.e.faces().length > 1) return n;
        return null;
    }

    /** How long after this blow the next one lands on the same body in this move, or MAX: what comes after a blow is told before that. */
    private int nextOn(Act x, Act l, int i, int at) {
        Told g = of(x);
        Unit u = l.hits.get(i).target;
        int from = g.legs.indexOf(l), c = 0;
        for (int j = from + 1; j < g.legs.size(); j++) {
            c += g.gaps[j];
            for (Hit h : g.legs.get(j).hits) if (h.target == u) return c;
        }
        return Integer.MAX_VALUE;
    }

    /** ... for a blow of the first throw, which landed so long before the last of it. */
    int nextOn(Act x, Unit u, int before) {
        Told g = of(x);
        int c = before;
        for (int j = 0; j < g.legs.size(); j++) {
            c += g.gaps[j];
            for (Hit h : g.legs.get(j).hits) if (h.target == u) return c;
        }
        return Integer.MAX_VALUE;
    }

    /** The first blow after the first throw's last, ms after it; MAX if there is none. */
    int nextLeg(Act x) {
        Told g = of(x);
        return g.gaps.length > 0 ? g.gaps[0] : Integer.MAX_VALUE;
    }

    /** A roll on the ribbon: as ever, or the way its form throws it. */
    void roll(Act t, int at, int ms) {
        Forms.Row row = row(t.skill);
        String die = row == null ? null : row.die();
        Roll r = t.roll;
        String name = t.skill.label();
        if ("split".equals(die)) {                          // the face for one rank, its back for the other
            p.cues.add(Cue.dice(at, t.actor, name, DiceShow.of(DiceShow.What.THROWN, DiceShow.Die.of(r.dice[0], DiceShow.How.PLAIN), DiceShow.Die.of(21 - r.dice[0], DiceShow.How.PLAIN)), ms));
            return;
        }
        if ("half".equals(die)) {                           // the high half gold, the low half nothing
            p.cues.add(Cue.dice(at, t.actor, name, DiceShow.of(DiceShow.What.THROWN, DiceShow.Die.of(r.dice[0], r.dice[0] > 10 ? DiceShow.How.GOLD : DiceShow.How.SHUT)), ms));
            return;
        }
        p.cues.add(Cue.roll(at, t.actor, name, StagePlayer.dice(r), ms, p.thrown(t)));
    }

    // ---- what is nobody's move

    /** How long before one of these something of its row sets out (a wall that begins to tip, a boulder that rolls), ms: it is waited for. */
    private int ahead(List<Note> notes) {
        int most = 0;
        for (Note n : notes) {
            Forms.Row row = forms.of(n.e.src());
            if (row != null) for (Forms.Line l : row.told(n.e.what().name())) if (l.kin() == null || l.kin().equals(n.e.word())) most = Math.max(most, -l.at());
        }
        return most;
    }

    /** Everything told since the last move was over: at a turn's start, or an enemy's whole action if it spent it so. */
    void build(Act x) {
        Told g = of(x);
        int at = p.begin(0);
        release(at, at);
        opening(x, at + ALONE);
        boolean spent = false;
        for (Note n : g.late) spent |= SPENT.contains(n.e.what()) || n.e.what() == What.SHEDS && "frozen".equals(n.e.word()) && n.e.n() == 0 || walled(n);
        if (spent && g.legs.isEmpty()) {
            spent(x, at);
            return;
        }
        int loud = 0;
        for (Note n : g.late) if (!QUIET.contains(n.e.what())) loud++;
        int[] wish = measure(x);
        int first = 0;
        if (wish.length > 0) {                              // the first throw is waited for: whoever makes it gathers for it
            Act l = g.legs.get(0);
            What call = of(l).call == null ? null : of(l).call.e.what();
            first = call == What.LANDS || call == What.BLOW_FALLS ? 800 : call == What.COMES_AGAIN || call == What.LIGHTNING ? 550 : 650;
            wish[0] = first;
        }
        int each = loud == 0 ? 0 : Math.min(160, 700 / loud), notes = loud * each;
        int ahead = ahead(g.late);
        close(g, wish, ALONE - notes - ahead - 350);
        if (g.gaps.length > 0) g.gaps[0] = Math.max(g.gaps[0], 450);
        int t = at + ahead;
        for (Note n : g.late) {                             // what sets out is there no more: the wall that stood before him is the wall that comes down
            if (ahead == 0 || n.s == null || n.s.holds == null || ahead(List.of(n)) == 0) continue;
            stand(n.s.holds, at);
            break;
        }
        for (Note n : g.late) {
            moment(n, t, x);
            if (!QUIET.contains(n.e.what())) t += each;
        }
        String name = "growth";
        Unit whose = turn;
        int last = t;
        if (!g.legs.isEmpty()) {
            Act l = g.legs.get(0);
            whose = l.actor;
            name = of(l).call != null && of(l).call.e.src() != null ? of(l).call.e.src() : l.skill.label();
            p.put(t, Cue.Kind.PANEL, "skill-name", whose, null, sum(g.gaps) + 500, NONE, NONE, name);
            Unit only = l.hits.size() == 1 ? l.hits.get(0).target : null;
            p.put(t, Cue.Kind.CAMERA, "follow", whose, only, g.gaps[0], NONE, NONE, only == null ? "all" : null);
            p.sound(t, "windup", 0, null);
            release(at, t);
            int c = t;
            for (int i = 0; i < g.legs.size(); i++) {
                int hit = c + g.gaps[i];
                thrown = i + 1;
                leg(x, g.legs.get(i), hit, i + 1 < g.legs.size() ? hit + g.gaps[i + 1] : Integer.MAX_VALUE, g.gaps[i], true);
                c = hit;
            }
            last = c + 450;
            p.put(last, Cue.Kind.CAMERA, "return", null, null, p.actions.cameraReturn, NONE, NONE, null);
        } else if (loud > 0) {
            last = t + 260;
            name = "growth " + g.late.get(0).e.what().name().toLowerCase(Locale.ROOT).replace('_', ' ');
        }
        last = Math.max(last, p.arrived());                 // what a splitting elite left stands before anything else begins
        closing(x, last);
        p.end(name + (whose == null ? "" : ": " + whose.name), whose, null, at, last - at, -1);
        beats();
    }

    /** Did a wall take the whole blow? */
    private static boolean walled(Note n) {
        return n.e.what() == What.COUNTS && n.e.thing() != null && n.e.thing().kind == Thing.Kind.WALL && n.e.on() != null && !n.e.on().big;
    }

    /** An enemy's action that comes to nothing: the move it showed fires, it sets out, and this is what it meets. */
    private void spent(Act x, int at) {
        Told g = of(x);
        Unit e = turn;
        for (Note n : g.late) if (n.e.on() != null && n.e.on().side == Unit.ENEMIES) e = n.e.on();
        Note main = null;
        for (Note n : g.late) if (main == null && (SPENT.contains(n.e.what()) || n.e.what() == What.SHEDS && "frozen".equals(n.e.word()) || walled(n))) main = n;
        boolean runs = main != null && (walled(main) || main.e.what() == What.FALLS_IN || main.e.what() == What.STRIKES_NOTHING);
        int fire = 300, wind = runs ? 300 : 150, meets = at + fire + wind + (runs ? 260 : 0), length = meets - at + (runs ? 900 : 650);
        if (e != null) {
            String shown = p.see(e).intent;
            p.put(at, Cue.Kind.PLATE, "intent-fire", e, null, fire, NONE, NONE, shown == null ? "" : shown.contains(" > ") ? shown.substring(0, shown.indexOf(" > ")) : shown);
            p.put(at, Cue.Kind.CAMERA, "push", e, null, fire, NONE, NONE, null);
            if (runs) p.clip(at + fire, "windup", e, null, wind);
            if (runs && main.e.what() != What.FALLS_IN) p.put(meets - 260, Cue.Kind.MOVE, "charges", e, null, 1000, NONE, NONE, null);      // it runs at them, and there is a wall, or nobody
        }
        int i = 0;
        for (Note n : g.late) {
            boolean ahead = n != main && i == 0 && !HEALTH.contains(n.e.what()) && n.e.what() != What.OVER;
            moment(n, ahead ? at + 120 : meets + 110 * i++, x);
        }
        p.put(at + length - 300, Cue.Kind.PANEL, "strip", null, null, 0, NONE, NONE, "next");
        p.put(at + length - 300, Cue.Kind.CAMERA, "return", null, null, p.actions.cameraReturn, NONE, NONE, null);
        closing(x, at + length - 300);
        p.end("comes to nothing: " + (e == null ? "nobody" : e.name), e, null, at, length, at + length - 300);
        beats();
    }

    /** No second has more than three white flashes, however many blows land in it. */
    boolean flash(int at) {
        if (flashes.contains(at)) return true;
        int n = 0;
        for (int f : flashes) if (Math.abs(f - at) < 1000) n++;
        if (n >= 3) return false;
        flashes.add(at);
        return true;
    }

    // ---- one thing growth told, shown

    /** Whom a moment is about: whose card or form it is, the body, the other body; how many; the word of the event. */
    private record Whom(Unit by, Unit target, Unit other, int n, Grew e) { }

    /** (THINGS) A weapon, a charm, a relic or a bottle did what no other event tells: its name over whose it is, and what it did in a word or two. */
    private void thing(Grew e, int at, boolean card) {
        if (card) say(at, e.by(), e.src());
        say(at, e.on(), switch (String.valueOf(e.word())) {
            case "first" -> "Goes first";
            case "taunt" -> "All aim here";
            case "empty" -> "No mana";
            case "stores" -> "+" + e.n() + " next heal";
            case "rests" -> "No turn";
            case "loaded" -> "Loaded";
            case "sparks" -> e.n() == 1 ? "1 spark" : e.n() + " sparks";
            case "out" -> "It goes out";
            case "crown" -> "Nothing";
            default -> null;                    // a crit is seen; a bottle's name says it
        });
        String sound = switch (String.valueOf(e.word())) {
            case "opens", "first" -> "announce";
            case "crown" -> "guard";
            case "crit" -> null;
            default -> "turn";
        };
        if (sound != null) p.sound(at, sound, 0, null);
    }

    private void say(int at, Unit u, String word) {
        if (u == null || word == null) return;
        Integer last = said.get(u);
        int t = last != null && at < last + 220 ? last + 220 : at;
        t = Math.max(at, Math.min(t, Math.max(at, bound)));
        said.put(u, t);
        p.say(t, u, word);
    }

    /** A number over a body as its bar goes to where it stood then, and what its body does; down if that took it. */
    private void harm(Note n, int at, String kind, String element, int amount, String word) {
        Unit u = n.e.on();
        Shown sh = p.see(u);
        if (sh.down) return;
        int hp = n.hp(u);
        at = moves(u, at);
        p.cues.add(new Cue(at, Cue.Kind.NUMBER, kind, u, null, 0, NONE, amount, element, null, word));
        if (!p.opt.reduced && element != null) p.put(at, Cue.Kind.TINT, element, u, null, p.actions.tint > 0 ? p.actions.tint : 100, NONE, NONE, null);
        if (n.shield(u) != sh.shield) {
            p.put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(n.shield(u)), null);
            sh.shield = n.shield(u);
        }
        p.put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, hp, null);
        sh.hp = hp;
        p.put(at + 60, Cue.Kind.PLATE, "drain", u, null, p.actions.steps * p.actions.stepMs, NONE, NONE, null);
        p.sound(at, kind.equals("burn") ? "burn" : "hit", 0, null, element);
        if (n.fell) {
            p.down(u, at + 80);
            p.arrive(u, n.split, at + 80);
        } else if (hp <= 0 && u.hp > 0) {                   // it did not stay down: it stands back up at 1, as a Zombie the die left does
            int up = moves(u, Math.max(at + 60, Math.min(at + 350, bound)));
            say(up, u, "Stands back up");
            p.clip(up, "stand", u, null, 0);
            p.put(up, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, 1, null);
            sh.hp = 1;
        } else p.hurt(at + 60, "hurt", p.hurtRole(u, kind.equals("burn") ? "hurt-burn" : "hurt"), u);
    }

    /** The health on this plate moves now, or as soon as what was told before it has. */
    int moves(Unit u, int at) {
        return moved.merge(u, at, Math::max);
    }

    private void mend(Note n, Unit u, int at, int amount) {
        Shown sh = p.see(u);
        int hp = n.hp(u);
        if (sh.down) return;
        at = moves(u, at);
        if (amount > 0) p.put(at, Cue.Kind.NUMBER, "heal", u, null, 0, NONE, amount, null);
        if (hp != sh.hp) p.put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, hp, null);
        sh.hp = hp;
    }

    private void shield(Note n, Unit u, int at) {
        Shown sh = p.see(u);
        double to = n.shield(u);
        if (sh.down || to == sh.shield) return;
        if (to > sh.shield) p.put(at, Cue.Kind.EFFECT, "shield", u, null, 0, NONE, NONE, null);
        p.put(at, Cue.Kind.PLATE, "shield", u, null, 0, Math.rint(sh.shield), Math.rint(to), null);
        sh.shield = to;
    }

    private void dice(int at, Grew e, DiceShow show) {
        p.cues.add(Cue.dice(at, e.by() != null ? e.by() : e.on(), e.src(), show, 900));
        p.sound(at, "turn", 0, null);
    }

    /** Writes what is seen, heard and changed as one thing happens. */
    void moment(Note n, int at, Act x) {
        Grew e = n.e;
        Unit on = e.on(), by = e.by();
        int before = p.cues.size();
        String src = e.src();
        boolean card = src != null && (x == null || x.skill == null || !src.equals(x.skill.label()) && !src.equals(x.skill.called()));       // the move's own name stands on the ribbon already
        switch (e.what()) {
            // a move's shape
            case EXTRA, AGAIN, FREE, SWINGS_AGAIN, LUCKY, DIVES -> {
                if (card) say(at, by, src);
                p.sound(at, "windup", 0, null);
            }
            case BACK -> dice(at, e, DiceShow.of(DiceShow.What.TURNED, new DiceShow.Die(20, e.n(), DiceShow.How.PLAIN, 21 - e.n())));
            case SPINS -> dice(at, e, DiceShow.of(DiceShow.What.AGAINST, DiceShow.Die.of(e.m(), DiceShow.How.PLAIN), DiceShow.Die.of(e.n(), DiceShow.How.WINS)));
            case SPIN_STOPS -> {
                dice(at, e, DiceShow.of(DiceShow.What.AGAINST, DiceShow.Die.of(e.m(), DiceShow.How.PLAIN), DiceShow.Die.of(e.n(), DiceShow.How.FAILS)));
                say(at, by, "He stops");
            }
            case DICE -> dice(at, e, DiceShow.thrown(e.faces()));
            case FLIPPED -> {
                dice(at, e, DiceShow.of(DiceShow.What.TURNED, new DiceShow.Die(20, e.m(), DiceShow.How.PLAIN, e.n())));
                say(at, by, "Flip");
            }
            case LANDS, COMES_AGAIN, LIGHTNING, STONES_FLY, STRIKES -> {
                if (card) say(at, by, src);
                p.sound(at, "announce", 0, null);
            }
            case CONTEST -> {
                boolean won = "won".equals(e.word());
                dice(at, e, DiceShow.of(DiceShow.What.CONTEST, DiceShow.Die.of(e.n(), won ? DiceShow.How.WINS : DiceShow.How.FAILS), DiceShow.Die.of(e.m(), won ? DiceShow.How.FAILS : DiceShow.How.WINS)));
                say(at + 120, by, won ? "Won" : "Lost");
            }
            case BLOW_FALLS -> dice(at, e, DiceShow.of(DiceShow.What.WAITS, DiceShow.Die.of(e.n(), DiceShow.How.GOLD)));
            case BORROWS -> say(at, by, e.other() == null ? src : e.other().name + "'s " + e.word());
            case BOTH_DICE -> {
                dice(at, e, DiceShow.of(DiceShow.What.TAKEN, DiceShow.Die.of(e.n(), DiceShow.How.PLAIN)));
                say(at, by, src);
            }
            case WATCHED -> say(at, on, "Seen");
            case ILL_BREAKS -> say(at, on, cap(e.word()) + " breaks");
            case COMES_AT -> p.put(at, Cue.Kind.MARK, "target", e.other(), null, 0, NONE, NONE, null);

            // where bodies stand
            case MOVED, STANDS_IN, STEPS_BACK -> { }        // the way each goes is its row's, or its kind's
            case RUNS_OUT -> out.add(on);
            case RUNS_HOME -> out.remove(on);
            case WALKS_BACK -> say(at, on, "Walks back");

            // damage and health
            case HARM -> harm(n, at, "struck", element(e), e.n(), switch (String.valueOf(e.word())) {
                case "bleeds" -> "Bleeds";
                case "link" -> "Linked";
                case "carried" -> "Carried on";
                case "fire" -> "Stands in fire";
                case "light" -> "Stands in light";
                default -> card || x == null ? src : null;
            });
            case BURNS -> harm(n, at, "burn", "fire", e.n(), null);
            case ECHO -> {
                String of = e.word() == null ? "arcane" : e.word();
                p.effect(at, "land", on, null, 0, plain(of), null);
                harm(n, at, "struck", of, e.n(), src);
            }
            case WOUNDS_LAND -> harm(n, at, "struck", null, e.n(), "Its wounds");
            case PAID_BLOOD -> harm(n, at, "struck", null, e.n(), "Paid in health");
            case CAUGHT -> {
                say(at, on, "undying".equals(e.word()) ? "Cannot fall" : !"candle".equals(e.word()) ? "Clings on" : e.n() == 1 ? "One more turn" : e.n() + " more turns");
                p.effect(at, "land", on, null, 0, plain("light"), null);
            }
            case MENDED -> {
                mend(n, on, at, e.n());
                shield(n, on, at);
                if (card) say(at, by, src);
            }
            case EVENED -> {
                for (Unit m : p.party) mend(n, m, at, 0);
                if (card) say(at, by, src);
            }
            case STANDS_UP -> {
                p.clip(at, "up", on, null, 0);
                p.put(at, Cue.Kind.PLATE, "show", on, null, 0, NONE, NONE, null);
                Shown sh = p.see(on);
                sh.down = false;
                sh.plate = true;
                mend(n, on, at, e.n());
                say(at, on, "Stands up");
            }
            case SHIELDED, SHIELD_GROWS -> {
                shield(n, on, at);
                if (card && e.what() == What.SHIELDED) say(at, by, src);
                p.sound(at, "guard", 0, null);
            }
            case SHIELD_BURSTS -> {
                struck = on;
                shield(n, on, at);
                say(at, on, "Bursts");
                p.sound(at, "hit-heavy", 0, null);
            }
            case SHIELD_JUMPS -> {
                if (e.other() != null) shield(n, e.other(), at);
                shield(n, on, at);
                say(at, by, src);
            }
            case SPLIT -> say(at, on, "Shared by " + e.m());
            case WOUND_WAITS -> p.cues.add(new Cue(at, Cue.Kind.NUMBER, "struck", on, null, 0, NONE, e.n(), null, null, "Waits"));
            case WOUNDS_GONE -> say(at, on, "Wounds gone");

            // what a body has on it
            case STATUS -> {
                String word = e.word().equals("dazzle") ? "dazzled" : e.word();
                if (p.see(on).words.contains(word)) p.put(at, Cue.Kind.PLATE, "keyword-again", on, null, 0, NONE, NONE, word);
                p.sound(at, "keyword", 0, null, e.word());
            }
            case ILLS_END -> say(at, on, on.side == Unit.PARTY ? "Healed of " + e.word() : cap(e.word()) + " spent");
            case FLAMES -> say(at, on, e.n() > 1 ? e.n() + " flames" : "Burns on");
            case BURN_JUMPS -> p.sound(at, "keyword", 0, null, "burn");
            case WEARS -> {
                Forms.Sign sign = forms.sign(e.word());
                if (sign.on() != null) say(at, on, sign.on());
            }
            case MARKED -> say(at, by, card ? src : null);
            case SHEDS -> {
                Forms.Sign sign = forms.sign(e.word());
                if (sign.used() != null && (e.n() == 1 || "frozen".equals(e.word()))) say(at, on, sign.used());
            }
            case LOSES_TURN -> {
                say(at, on, e.n() == 1 ? "Its blow is weaker" : "Loses its turn");
                p.clip(at, "dazed", on, null, 0);
            }
            case HOLDS_BACK -> say(at, on, "Holds back");
            case SLIPS -> {
                say(at, on, "Slips");
                p.sound(at, "fall", 0, null);
            }
            case SWALLOWED -> {
                gone(n, at, "swallowed", 420);
                say(at, on, "Swallowed");
            }
            case DARES -> {
                boolean runs = "runs".equals(e.word());
                dice(at, e, DiceShow.of(DiceShow.What.CONTEST, DiceShow.Die.of(e.n(), runs ? DiceShow.How.FAILS : DiceShow.How.WINS)));
                say(at, on, (runs ? "Runs " : "Stays ") + e.n());
                if (runs) gone(n, at + 120, "flees", 700);
            }
            case PIPS -> {
                say(at, on, e.n() == 1 ? "One pip off" : e.n() + " pips off");
                p.sound(at, "stagger", 0, null);
            }
            case PLATE -> say(at, on, "Armour " + e.n());
            case STOLEN -> say(at, by, "Takes " + e.word());
            case TURNS_TO -> say(at, on, "Turns to " + e.other().name);

            // dice that lie, wait, or do nothing
            case DIE_HELD -> {
                dice(at, e, DiceShow.of(DiceShow.What.WAITS, DiceShow.Die.of(e.n(), DiceShow.How.PLAIN)));
                say(at, on, "Next die: " + e.n());
            }
            case DIE_TAKEN -> {
                dice(at, e, DiceShow.of(DiceShow.What.TAKEN, DiceShow.Die.of(e.n(), DiceShow.How.PLAIN)));
                say(at, on, "Takes the " + e.n());
            }
            case DIE_TURNED -> {
                dice(at, e, DiceShow.of(DiceShow.What.TURNED, new DiceShow.Die(20, e.m(), DiceShow.How.PLAIN, e.n())));
                say(at, on, "Turned to " + e.m());
            }
            case FACES_SHUT -> dice(at, e, DiceShow.of(DiceShow.What.FACES, new DiceShow.Die(20, 1, DiceShow.How.SHUT, Math.max(1, e.n()))));
            case WALL_BEATEN -> say(at, on, e.n() + " breaks through");
            case GOLD -> {
                List<DiceShow.Die> gold = new ArrayList<>();
                for (int f : e.faces()) gold.add(DiceShow.Die.of(f, DiceShow.How.GOLD));
                dice(at, e, new DiceShow(DiceShow.What.WAITS, gold));
            }
            case NUMBER -> {
                dice(at, e, DiceShow.of(DiceShow.What.WAITS, DiceShow.Die.of(e.n(), DiceShow.How.GOLD)));
                say(at, on, "Lucky number " + e.n());
            }
            case MEND_ROLL -> dice(at, e, DiceShow.of(DiceShow.What.THROWN, DiceShow.Die.of(e.n(), e.m() >= 20 ? DiceShow.How.GOLD : e.m() <= 0 ? DiceShow.How.SHUT : DiceShow.How.PLAIN)));
            case SCAR -> say(at, on, "Scar " + e.n());

            // what a member gains
            case MANA -> {
                p.mana(on, at);
                say(at, on, "+" + e.n() + " mana");
            }
            case OWED -> say(at, on, "+d" + e.n());
            case KEEN -> say(at, on, "Two dice next");
            case FLIP_BACK -> say(at, on, "+1 flip");
            case SIDESTEP_BACK -> say(at, on, "+1 sidestep");
            case STONE -> p.sound(at, "guard", 0, null);
            case STONE_BREAKS -> {
                say(at, on, "A stone breaks");
                p.sound(at, "stagger", 0, null);
            }
            case CHARGE -> {
                p.charge(on, at);
                say(at, on, "Signature " + e.n());
            }
            case FREE_MOVE -> say(at, on, "Next move is free");
            case ACTS_NOW -> {
                say(at, on, "Acts at once");
                p.put(at, Cue.Kind.MARK, "ring", on, null, 0, NONE, NONE, null);
            }
            case ONE_MORE -> say(at, on, "One more action");
            case THING -> thing(e, at, card);
            case POWER_KEPT -> say(at, on, e.word() + " is kept");
            case TROPHY -> say(at, on, e.word());

            // what lies, stands or waits
            case LAID -> {
                if (card) say(at, by, src);
                if (e.thing() != null && e.thing().kind == Thing.Kind.COIL) dice(at, e, DiceShow.of(DiceShow.What.WAITS, DiceShow.Die.of(n.n, DiceShow.How.PLAIN)));
                p.sound(at, "linger", 0, null);
            }
            case COUNTS -> counts(n, at, card);
            case OVER -> { }
            case DEEPER -> say(at, on, "Driven deeper");

            // what an enemy's move meets on its way
            case NOTHING -> {
                say(at, on, e.word() + " comes to nothing");
                p.clip(at, "dazed", on, null, 0);
            }
            case STRIKES_NOTHING -> {
                if (e.other() != null) p.effect(at, "miss", e.other(), null, 0, plain("plain"), null);
                say(at, on, "Strikes at nothing");
                p.sound(at, "miss", 0, null);
            }
            case BARE_HANDS -> say(at, on, "Bare hands");
            case TURNS_ON -> say(at, on, "Turns on its own");
            case LOSES_SIGHT -> say(at, on, "Loses sight of its prey");
            case FALLS_IN -> say(at, on, "Falls in");
            case TAKES_ALONE -> say(at, on, "Takes it alone");
            case IN_THE_WAY -> say(at, on, "In the way");
            case NOTE -> { }
        }
        lines(n, at, x);
        p.told(n.s, at, x == null ? null : x.actor, true);
        if (p.cues.size() == before && !unseen(n)) silent.add(e.what() + (e.what() == What.SHEDS || e.what() == What.WEARS ? " " + e.word() : e.thing() != null ? " " + e.thing() : ""));
    }

    /**
     * May an event write nothing? A mark the rules keep for themselves (nobody was told when it came), and one or a thing that did
     * stand to be seen and went a moment ago with something else: with the hero who laid it, with the body that wore it.
     */
    private boolean unseen(Note n) {
        Grew e = n.e;
        if (e.what() == What.SHEDS || e.what() == What.WEARS) {
            Forms.Sign sign = forms.signs().get(e.word());
            return sign != null && (sign.word() == null && sign.on() == null || e.what() == What.SHEDS && sign.word() != null);
        }
        return e.what() == What.OVER && holds.shows(e.thing());
    }

    private void counts(Note n, int at, boolean card) {
        Grew e = n.e;
        Thing th = e.thing();
        switch (th.kind) {
            case COIL -> dice(at, e, DiceShow.of(DiceShow.What.WAITS, DiceShow.Die.of(e.n(), DiceShow.How.PLAIN)));
            case WALL -> {
                if (e.on() != null) {
                    say(at, e.on(), "Blocked");
                    p.sound(at, "hit-heavy", 0, null);
                    if (!p.opt.reduced) p.put(at, Cue.Kind.CAMERA, "jolt", e.on(), null, p.actions.heavy.shake(), NONE, p.actions.heavy.jolt(), null);
                }
            }
            case POOL -> say(at, e.on(), "Shield takes " + e.m());
            case SHUT -> {
                if (e.on() != null) dice(at, e, DiceShow.of(DiceShow.What.WAITS, DiceShow.Die.of(e.n(), DiceShow.How.PLAIN)));
                else p.sound(at, "stagger", 0, null);
            }
            case BANNER -> say(at, e.by(), "The band rolls +d" + e.n());
            default -> p.sound(at, "keyword", 0, null, "burn");
        }
    }

    private static String cap(String w) {
        return w == null || w.isEmpty() ? w : Character.toUpperCase(w.charAt(0)) + w.substring(1);
    }

    private static String element(Grew e) {
        if ("fire".equals(e.word())) return "fire";
        if ("light".equals(e.word())) return "light";
        return null;
    }

    /** A plan to hand an effect whose element is all it needs. */
    private Actions.Plan plain(String element) {
        return p.actions.bare(element);
    }

    private void move(int at, String what, Unit u, Unit other, String rank, int ms) {
        p.put(at, Cue.Kind.MOVE, what, u, other, ms, NONE, NONE, rank);
    }

    /** One that leaves the fight without a fall: it goes its way, and its plate with it. */
    private void gone(Note n, int at, String way, int ms) {
        Unit u = n.e.on();
        Shown sh = p.see(u);
        if (sh.down) return;
        move(at, way, u, null, null, ms);
        p.safe(u, at);
        p.put(at, Cue.Kind.MARK, "clear", u, null, 0, NONE, NONE, null);
        p.put(at, Cue.Kind.PLATE, "hp", u, null, 0, sh.hp, 0, null);
        p.put(at + ms, Cue.Kind.PLATE, "hide", u, null, 0, NONE, NONE, null);
        sh.hp = 0;
        sh.plate = false;
        sh.down = true;
        sh.words.clear();
    }

    // ---- the lines of a row

    /** The pictures of an event: its form's or card's own, else those of its kind. */
    private void lines(Note n, int at, Act x) {
        Grew e = n.e;
        Forms.Row row = forms.of(e.src());
        List<Forms.Line> own = row == null ? List.of() : row.told(e.what().name());
        String key = (own.isEmpty() ? "kind" : row.id()) + "." + e.what();
        if (own.isEmpty()) own = forms.kind(e.what().name());
        for (Forms.Line l : own) {
            if (l.kin() != null && !l.kin().equals(e.word())) continue;
            line(l, key, new Whom(e.by(), e.on() != null ? e.on() : e.by(), e.other(), e.n(), e), Math.max(Math.min(opened, at), at + l.at()), l.ms());
        }
    }

    /**
     * Whom a line is about: target (whom its moment is about), by (whose move or card), other (the event's second body), band,
     * allies (the band but for him), guard (its foremost), foes, rank (the target's), rest (of it), ranks (one of each of theirs), front (one of their
     * front rank), behind (one of their back rank), bodies (the event's), hits (each the throw it called strikes), struck (the last one struck), first (the first of this throw), turn (whose turn it is).
     */
    private List<Unit> whom(String word, Whom w) {
        List<Unit> out = new ArrayList<>();
        switch (word == null ? "target" : word) {
            case "target" -> {
                if (w.target != null) out.add(w.target);
            }
            case "by" -> {
                if (w.by != null) out.add(w.by);
            }
            case "other" -> {
                if (w.other != null) out.add(w.other);
            }
            case "band" -> out.addAll(up(p.party));
            case "allies" -> {
                out.addAll(up(p.party));
                out.remove(w.by);
            }
            case "guard" -> {                               // whoever of the band stands foremost, for what is laid before it once
                for (Unit u : up(p.party)) if (out.isEmpty() && u.stands() == dev.fragment.rpg.rules.UnitDef.Rank.FRONT) out.add(u);
                if (out.isEmpty()) out.addAll(up(p.party).stream().limit(1).toList());
            }
            case "foes" -> out.addAll(up(p.foes));
            case "rank", "rest" -> {
                if (w.target != null) for (Unit u : w.target.side == Unit.ENEMIES ? p.foes : p.party) if (!p.see(u).down && u.rank == w.target.rank) out.add(u);
                if ("rest".equals(word)) out.remove(w.target);
            }
            case "ranks" -> {                               // one body of each rank of theirs, for what flies at a rank
                Unit front = null, back = null;
                for (Unit u : up(p.foes)) {
                    if (u.stands() == dev.fragment.rpg.rules.UnitDef.Rank.BACK) back = back == null ? u : back;
                    else front = front == null ? u : front;
                }
                if (front != null) out.add(front);
                if (back != null) out.add(back);
            }
            case "front" -> {                               // one of their front rank, for what lies under it
                for (Unit u : up(p.foes)) if (out.isEmpty() && u.stands() != dev.fragment.rpg.rules.UnitDef.Rank.BACK) out.add(u);
                if (out.isEmpty()) out.addAll(up(p.foes).stream().limit(1).toList());
            }
            case "behind" -> {                              // one of their back rank; nobody where they have none
                for (Unit u : up(p.foes)) if (out.isEmpty() && u.stands() == dev.fragment.rpg.rules.UnitDef.Rank.BACK) out.add(u);
            }
            case "struck" -> {                              // the last one struck; before anybody was, whoever strikes
                if (struck != null) out.add(struck);
                else if (w.by != null) out.add(w.by);
            }
            case "first" -> {
                if (first != null) out.add(first);
            }
            case "turn" -> {
                if (turn != null) out.add(turn);
            }
            case "hits" -> {                                // each body that the throw this event called strikes, as it does
                if (falls != null) out.add(falls);
            }
            case "bodies" -> {
                if (w.e != null && w.e.bodies() != null) out.addAll(w.e.bodies());
            }
            default -> throw new IllegalArgumentException("forms.json: nobody is called " + word);
        }
        return out;
    }

    private List<Unit> up(List<Unit> side) {
        List<Unit> out = new ArrayList<>();
        for (Unit u : side) if (!p.see(u).down) out.add(u);
        return out;
    }

    /** One line, done. ms: how long there is for it (a flight's own time), 0 for its look's. */
    private void line(Forms.Line l, String key, Whom w, int at, int ms) {
        List<Unit> on = whom(l.on(), w);
        int count = "n".equals(l.count()) ? Math.max(1, w.n) : "m".equals(l.count()) ? w.e == null ? 1 : w.e.m() : l.n(), time = l.ms() > 0 ? l.ms() : ms;
        if (count < 0) return;                              // (a contest with a body that has no die)
        for (int i = 0; i < on.size(); i++) {
            Unit u = on.get(i);
            int t = at + l.each() * i;
            switch (l.does()) {
                case "ground", "worn", "link", "guest" -> {
                    Unit to = l.from() == null ? w.other : "next".equals(l.from()) ? on.get((i + 1) % on.size()) : one(whom(l.from(), w));
                    if (l.does().equals("link") && (to == null || to == u)) continue;
                    boolean wider = "throws".equals(l.count());         // wider for each throw of the move, up to twice
                    holds.leave(key + "." + l.look() + "/" + (u.side == Unit.ENEMIES ? "e" : "p") + u.slot, l, u, to, wider ? 0 : count,
                            wider ? l.size() * Math.min(2, 1 + 0.25 * (thrown - 1)) : l.size(), round, t, p.cues);
                }
                case "mote" -> {
                    List<Unit> from = l.from() == null ? w.by == null ? List.of() : List.of(w.by) : "next".equals(l.from()) ? List.of(on.get((i + 1) % on.size())) : whom(l.from(), w);
                    for (Unit f : from) if (f != u) p.cues.add(Cue.fly(t, l.look(), f, u, count, time));
                }
                case "shot" -> {
                    Unit from = l.from() == null ? w.by : one(whom(l.from(), w));
                    int swarm = SWARMS.equals(l.where()) ? Math.max(0, thrown - 1) : 0;            // each of a swarm goes its own way
                    for (int k = 0; k < count; k++) p.cues.add(Cue.shot(t + k * 40, l.look(), l.where() == null ? "straight" : l.where(), from == null ? u : from, u, l.size(), Math.max(60, time - k * 40), k + swarm));
                }
                case "move" -> p.cues.add(new Cue(t, Cue.Kind.MOVE, l.where(), u, l.from() == null ? w.other : one(whom(l.from(), w)), time > 0 ? time : 400, NONE, l.size(),
                        w.e != null && w.e.rank() != null ? w.e.rank().word : null, null));
                case "body" -> holds.leave(key + "." + l.where() + "/" + u.slot, l, u, null, 0, l.size(), round, t, p.cues);
                case "hit" -> {
                    if (l.on() != null && again(l.look() + "/" + (u.side == Unit.ENEMIES ? "e" : "p") + u.slot, t)) continue;
                    p.cues.add(new Cue(t, Cue.Kind.EFFECT, "land", u, null, 0, NONE, NONE, "plain", l.look()));
                }
                case "clip" -> p.clip(t, l.look(), u, null, time);
                case "sound" -> p.sound(t, l.look(), l.n() - 1, null, l.where());
                case "jolt" -> {
                    if (!p.opt.reduced) p.put(t, Cue.Kind.CAMERA, "jolt", u, null, time > 0 ? time : 133, NONE, l.size(), null);
                }
                case "say" -> say(t, u, l.look());
                case "sky" -> {                             // a beat of dark, or an hour for so long
                    if (i > 0 || p.opt.reduced && "beat".equals(l.look())) continue;
                    p.cues.add(Cue.sky(t, l.look(), l.size(), "beat".equals(l.look()) ? time > 0 ? time : 400 : 250));
                    if (!"beat".equals(l.look())) p.cues.add(Cue.sky(t + Math.max(300, time), "back", NONE, 400));
                }
                default -> throw new IllegalArgumentException("forms.json: " + l.does());
            }
        }
    }

    /** What a line puts under a body it names (a wall that comes down on a rank) and when: once, however many bodies its moment has. */
    private final Map<String, Integer> down = new java.util.HashMap<>();
    private static final int ONCE = 400;

    private boolean again(String what, int at) {
        Integer was = down.get(what);
        if (was != null && Math.abs(at - was) < ONCE) return true;
        down.put(what, at);
        return false;
    }

    private static Unit one(List<Unit> of) {
        return of.isEmpty() ? null : of.get(0);
    }
}
