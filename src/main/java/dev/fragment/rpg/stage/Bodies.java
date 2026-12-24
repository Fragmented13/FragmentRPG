package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Unit;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/**
 * What a body does between its blows: it holds what its plate says. A creature whose plate says "winds up" stands wound up
 * from the round its blow is shown until the blow lands; one whose blow was broken stays on its knees until its turn; a
 * member that guards keeps its guard up until its next turn. The plate's words are the rules' (StagePlayer.words), so the
 * body can never say something else than the rules do.
 *
 * <p>A clip played once gives the body back to its idle when it ends (even one that holds its last key: the film of Dec
 * 21), so a pose is a clip that loops, and after every hurt, every answer and every fall it is played again, when that
 * clip is over. This class writes those cues: it reads a segment's cues in order, unit by unit, keeps what each body is
 * doing from one segment to the next, and adds CLIP told, broken, guard, chant or cower where a pose begins or comes back,
 * rise or ease where it ends. A unit with no looping clip for a pose has none, and nothing is written for it.
 *
 * <p>One that would stand as its neighbour does is given a stance of its own ({@link #stand}): the weakest of its poses, held
 * whenever its words mean none, but for the time its legs carry it somewhere.
 */
final class Bodies {
    /**
     * A word on a plate and the pose it means (the clip role that holds it), the strongest first. A word may go on ("winds up 3").
     * Those with a capital are the lands' creatures' (rules/foes.py word): their tricks' own words.
     */
    static final String[][] POSES = {{"broken", "broken"}, {"On his knees", "broken"}, {"Pick stuck", "stuck"}, {"winds up", "told"}, {"chanting", "chant"},
            {"Chants", "chant"}, {"cowers", "cower"}, {"Door: ", "guard"}, {"guard", "guard"}};

    /** A pose does not come back for less than this before the next clip, ms: it would only flicker. */
    static final int FLICKER = 150;

    /** A pose is taken up this long before the clip it follows is over, ms: two ticks, so that no frame between shows the idle. */
    static final int LAP = 66;

    /** The roles a unit's own action plays: the wound-up blow is on its way once one of them starts. */
    private static final Set<String> OWN = Set.of("windup", "cast", "attack", "release");

    private static final class Body {
        final Set<String> words = new LinkedHashSet<>();
        /** The poses a form holds it in while something of its waits (a BODY cue, pose: the clip role; Dec 24, the Coiled Blow), by the key of what is held. */
        final Map<String, String> kept = new java.util.LinkedHashMap<>();
        /** The pose its words mean, or null; whether the blow it was wound up for has begun. */
        String pose;
        boolean spent, down;
        /** Its blow is made and its plate shows its next move: if that one is wound up too, the pose begins again. */
        boolean next;
        /** The looping clip it is in, or null: its idle, or a clip that ends by itself at busy. */
        String loop;
        int busy = Integer.MIN_VALUE / 2;
        /** When the pose is to be played (again), or -1. */
        int due = -1;
        /** When the looping clip it is in, no pose of its own, is to be let go, or -1: a gathering that nothing followed. */
        int leave = -1;
        /** When its words changed last, or -1: they are read once that moment is over, as "winds up 3" goes before "winds up 2" comes. */
        int changed = -1;
        /** When it came in, for the first second in which a body shows no clip. */
        int born = Integer.MIN_VALUE / 2;
    }

    /** The pose of one that has a stance of its own and nothing on its plate. */
    static final String STAND = "stand";

    private final Clips clips;
    private final int fresh;
    private final Map<Unit, Body> bodies = new IdentityHashMap<>();
    private final Map<Unit, String> stands = new IdentityHashMap<>();

    /** fresh: how long after a unit came in its first clip may play, ms. */
    Bodies(Clips clips, int fresh) {
        this.clips = clips;
        this.fresh = fresh;
    }

    /** The units of a fight that is just stood up. */
    void begin(List<Unit> units) {
        bodies.clear();
        stands.clear();
        for (Unit u : units) of(u).born = 0;
    }

    /** This one stands in a loop of its own from now on, and not as what it holds has it stand; before the fight's first segment. */
    void stand(Unit u, String loop) {
        Clips.Clip c = clips.named(u, loop);
        if (!c.loops()) return;                                     // it would fall out of it: better it stands as it did
        stands.put(u, loop);
        Body b = of(u);
        b.pose = STAND;
        b.due = b.born + fresh;
    }

    /** The loop this one stands in when nothing is on its plate and it does nothing; null where it stands as what it holds has it stand, or holds a pose now. */
    String stance(Unit u) {
        return STAND.equals(of(u).pose) ? stands.get(u) : null;
    }

    /**
     * Does this one stand and do nothing, so many ms after the last segment was over: no clip still plays, nothing on its plate
     * is held? It may look about it then (Idles).
     */
    boolean rests(Unit u, long since) {
        Body b = of(u);
        return !b.down && (b.pose == null || b.pose.equals(STAND)) && (b.loop == null || b.loop.equals(stands.get(u))) && since >= b.busy;
    }

    /**
     * The loop this one is to take its stance in now, so many ms after the last segment was over; null if it stands in it, or has
     * none, or still does something else. Asked while the player thinks: told once, it counts as taken up.
     */
    String takesUp(Unit u, long since) {
        Body b = of(u);
        if (b.down || b.due < 0 || since < b.due || !STAND.equals(b.pose)) return null;
        b.due = -1;
        b.loop = stands.get(u);
        return b.loop;
    }

    private Body of(Unit u) {
        return bodies.computeIfAbsent(u, x -> new Body());
    }

    /** The clip that holds a pose. */
    private Clips.Clip holds(Unit u, String pose) {
        return pose.equals(STAND) ? clips.named(u, stands.get(u)) : clips.of(u, pose, null, 0);
    }

    /** The role of the pose these words mean for this unit; null if they mean none or it has no looping clip for it. */
    String pose(Unit u, Set<String> words) {
        for (String[] p : POSES) {
            for (String w : words) {
                if (!w.startsWith(p[0])) continue;
                Clips.Clip c = clips.of(u, p[1], null, 0);
                if (c != null && c.loops()) return p[1];
            }
        }
        return null;
    }

    /** The pose it is in with these words: the one they mean, else its own stance, else null. */
    private String now(Unit u, Set<String> words) {
        String p = pose(u, words);
        if (p != null) return p;
        for (String role : of(u).kept.values()) {
            Clips.Clip c = clips.of(u, role, null, 0);
            if (c != null && c.loops()) p = role;                   // the last one told
        }
        return p != null ? p : stands.containsKey(u) ? STAND : null;
    }

    /** A segment's cues, in order, with the poses' own cues among them. length: how long the segment is without them. */
    List<Cue> pass(List<Cue> cues, int length) {
        List<Cue> more = new ArrayList<>();
        for (Cue c : cues) {
            if (c.unit == null || c.kind != Cue.Kind.CLIP && c.kind != Cue.Kind.PLATE && c.kind != Cue.Kind.MOVE && c.kind != Cue.Kind.BODY) continue;
            Body b = of(c.unit);
            if (b.changed >= 0 && c.at > b.changed) words(c.unit, b, b.changed, more);
            switch (c.kind) {
                case MOVE -> {
                    if (c.what.equals("arrive")) b.born = c.at;
                    if (STAND.equals(b.pose) && (c.what.equals("dash") || c.what.equals("home"))) walks(c, b, more);
                }
                case CLIP -> clip(c, b, more);
                case BODY -> {
                    if (c.what.equals("pose")) b.kept.put(c.asset, c.text);
                    else if (!c.what.equals("off") || b.kept.remove(c.asset) == null) break;
                    b.changed = c.at;
                }
                case PLATE -> {
                    if (c.what.equals("intent") && b.spent) {
                        b.next = true;
                        b.changed = c.at;
                    }
                    if (c.text != null && (c.what.equals("keyword-on") || c.what.equals("keyword-again"))) b.words.add(c.text);
                    else if (c.text != null && c.what.equals("keyword-off")) b.words.remove(c.text);
                    else break;
                    b.changed = c.at;
                }
                default -> { }
            }
        }
        int end = length;
        for (Map.Entry<Unit, Body> e : bodies.entrySet()) {        // what is still due plays out
            Body b = e.getValue();
            if (b.changed >= 0) words(e.getKey(), b, b.changed, more);
            if (b.due > length && STAND.equals(b.pose)) {           // nobody waits for a stance: it is taken up while the player thinks
                b.leave = -1;
                continue;
            }
            if (b.due >= 0) {
                end = Math.max(end, b.due);
                play(e.getKey(), b, b.due, more);
            } else if (b.leave >= 0) {
                end = Math.max(end, b.leave);
                more.add(cue(b.leave, "ease", e.getKey(), ""));
                b.loop = null;
            }
            b.leave = -1;
        }
        for (Body b : bodies.values()) {                            // the next segment starts at its own 0
            if (b.due >= 0) b.due = Math.max(0, b.due - end);
            b.busy = Math.max(b.busy - end, Integer.MIN_VALUE / 2);
            b.born = Math.max(b.born - end, Integer.MIN_VALUE / 2);
        }
        if (more.isEmpty()) return cues;
        List<Cue> out = new ArrayList<>(cues);
        out.addAll(more);
        out.sort(Comparator.comparingInt(c -> c.at));               // stable: a pose's cue comes after what was there at that moment
        return out;
    }

    private void clip(Cue c, Body b, List<Cue> more) {
        if (b.leave >= 0 && b.leave < c.at) more.add(cue(b.leave, "ease", c.unit, ""));
        b.leave = -1;
        if (b.due >= 0 && b.due <= c.at - FLICKER) play(c.unit, b, b.due, more);
        if (c.what.equals("down")) {
            b.down = true;
            b.due = -1;
            b.loop = null;
            b.busy = c.at;
            return;
        }
        if (c.what.equals("up")) b.down = false;
        if (c.text == null || c.text.isEmpty()) {                   // no clip of its own: the body goes on as it was
            if (c.what.equals("run") || c.what.equals("ease")) b.loop = null;
            return;
        }
        Clips.Clip k = clips.named(c.unit, c.text);
        if ("told".equals(b.pose) && OWN.contains(c.what)) b.spent = true;      // the blow it was wound up for
        b.loop = k.loops() ? k.name() : null;
        b.busy = c.at + (!k.loops() ? Math.max(0, k.ms() - LAP) : c.lasts > 0 ? c.lasts : k.ms());
        boolean held = b.pose != null && held(c.unit, b);
        b.due = b.pose == null || b.spent || held ? -1 : b.busy;
        if (k.loops() && !held && b.due < 0) b.leave = b.busy;
    }

    /** One in its own stance is carried somewhere by its legs: it lets go of the stance and takes it up again where it arrives. */
    private void walks(Cue c, Body b, List<Cue> more) {
        if (b.due >= 0 && b.due <= c.at - FLICKER) play(c.unit, b, b.due, more);
        if (stands.get(c.unit).equals(b.loop)) {
            more.add(cue(c.at, "run", c.unit, ""));
            b.loop = null;
        }
        b.busy = Math.max(b.busy, c.at + c.lasts);
        b.due = b.busy;
    }

    /** The words on its plate changed: a pose begins, another takes its place, or it ends. */
    private void words(Unit u, Body b, int at, List<Cue> more) {
        b.changed = -1;
        String now = now(u, b.words), was = b.pose;
        boolean again = b.next;
        b.next = false;
        if (Objects.equals(now, was) && !again) return;
        b.pose = now;
        boolean spent = b.spent;
        b.spent = false;
        b.due = -1;
        if (b.down) return;
        if (now != null) {
            if (again || !held(u, b)) b.due = Math.max(Math.max(at, b.busy), b.born + fresh);
            else b.leave = -1;                                      // it is in it already (a guard goes up, then its plate says so)
        } else if (!spent && b.loop != null && b.busy <= at) {      // it ends: up from its knees, or back to its idle
            Clips.Clip rise = was.equals("broken") ? clips.of(u, "rise", null, 0) : null;
            more.add(cue(at, rise != null ? "rise" : "ease", u, rise != null ? rise.name() : ""));
            b.loop = null;
            b.busy = at + (rise != null ? rise.ms() : 0);
        }
    }

    /** Is the pose its words mean the clip it is already in? */
    private boolean held(Unit u, Body b) {
        Clips.Clip c = holds(u, b.pose);
        return c != null && c.name().equals(b.loop);
    }

    private void play(Unit u, Body b, int at, List<Cue> more) {
        Clips.Clip c = holds(u, b.pose);
        b.due = -1;
        more.add(cue(at, b.pose, u, c.name()));
        b.loop = c.name();
        b.busy = at;
    }

    private static Cue cue(int at, String role, Unit u, String clip) {
        return new Cue(at, Cue.Kind.CLIP, role, u, null, 0, Double.NaN, Double.NaN, clip, null);
    }
}
