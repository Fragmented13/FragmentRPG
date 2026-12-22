package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Blow;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * What one fight sounds like as it plays: it hears every cue (CuePlayer) and every tick (Battle), and asks the
 * {@link SoundBook} what to play. As an action begins it looks ahead in the segment to the blows it holds, so that a swing
 * is loudest just before its contact, a miss goes past at the moment it misses, and the die has rolled when it lands.
 * A player's own choices are heard by what they change (the raised cell, the road's step), so the interface's code does not
 * have to say them.
 */
final class SoundDesk {
    private final Battle b;
    private final SoundBook book;

    /** What was started ahead of its cue, by the moment it is for (ms of this segment): the cue itself then plays nothing. */
    private final Set<Integer> ahead = new HashSet<>();
    private Segment of;
    /** The die on offer was heard as the flip was asked: it is not heard again when the move goes on. */
    private boolean lay;

    private Battle.State state;
    private int slot = -1, raised = -1;
    private Object step;
    private boolean asked;

    SoundDesk(Battle b) {
        this.b = b;
        this.book = b.look.book();
    }

    // ---- the cues

    /** Every cue but a sound's, as it plays: what shows is also heard. */
    void hear(Cue c, long now) {
        turned();
        switch (c.kind) {
            case PANEL -> {
                if (c.what.equals("roll")) rolled(c, now);
            }
            case NUMBER -> {
                if (c.what.equals("heal")) once(c, mended(c) ? "mendAll" : "mend");
            }
            case CLIP -> {
                if (c.what.equals("up")) once(c, "mendAll");                    // one of ours stands up again
            }
            case PLATE -> {
                switch (c.what) {
                    case "shield" -> {
                        if (c.to > c.from) once(c, "shieldUp");
                        else if (c.to <= 0 && c.from > 0 && Blow.at(b.segment(), c.at) != null) once(c, "shieldBroken");
                    }
                    case "keyword-on", "keyword-off" -> {
                        BattleUnit u = b.of(c.unit);
                        if (u == null || u.down || u.fallen) return;               // what was on it goes with it, unsaid
                        SoundBook.Part p = book.word(c.text, c.what.equals("keyword-on") ? "on" : "off");
                        if (p != null && said.add(c.at + " " + p.event())) one(p);
                    }
                    default -> { }
                }
            }
            default -> { }
        }
    }

    /** The segment that plays; what was noted of the one before it is forgotten. */
    private Segment turned() {
        Segment seg = b.segment();
        if (seg != of) {
            of = seg;
            ahead.clear();
            said.clear();
        }
        return seg;
    }

    /** What was said at a moment of this segment, so that three units healed at once are one sound. */
    private final Set<String> said = new HashSet<>();

    private void once(Cue c, String role) {
        if (said.add(c.at + " " + role)) role(role, null, 1f);
    }

    /** Whether three or more are mended at this moment. */
    private boolean mended(Cue c) {
        int n = 0;
        for (Cue o : b.segment().cues) if (o.at == c.at && o.kind == Cue.Kind.NUMBER && o.what.equals("heal")) n++;
        return n >= 3;
    }

    /** Whether something else already says what a move on its own side did at this moment: health, a shield, one who stands up. */
    private static boolean told(Segment seg, int at) {
        for (Cue c : seg.cues) {
            if (c.at != at) continue;
            if (c.kind == Cue.Kind.NUMBER && c.what.equals("heal") || c.kind == Cue.Kind.CLIP && c.what.equals("up")
                    || c.kind == Cue.Kind.PLATE && c.what.equals("shield") && c.to > c.from) return true;
        }
        return false;
    }

    /** A SOUND cue. */
    void play(Cue c, long now) {
        Segment seg = turned();
        Beat act = b.action(c);
        if (c.asset != null) {
            one(c.asset, 1f, bent(c));
            return;
        }
        switch (c.what) {
            case "windup" -> {
                if (act != null) begin(seg, act, now);
                if (c.text == null) role("power", null, 1f);                    // a class power: no element, no blow
                else if (!c.text.equals("plain")) gathers(seg, act, c, now);
            }
            case "travel" -> travels(seg, act, c, now);
            case "hit" -> {
                Blow x = Blow.at(seg, c.at);
                if (x == null) {                                               // no blow: a mend, a ward, a cry
                    if (!told(seg, c.at)) role("aid", c.text, 1f);
                }
                else for (SoundBook.Part p : book.hit(x, make(x.by, x.move), make(x.first(), null), bent(c))) one(p);
            }
            case "hit-heavy", "hit-crit", "hit-kill" -> {                      // each is a part of the hit it lies under
                if (Blow.at(seg, c.at) == null) role(c.what, null, 1f);
            }
            case "miss" -> {
                Blow x = Blow.at(seg, c.at);
                if (x != null && x.result == Blow.Result.MISS && !ahead.contains(c.at)) one(book.past(x));
            }
            case "announce" -> {
                boolean heavy = false;
                if (act != null) for (Blow x : Blow.of(seg, act)) heavy |= x.heavy;
                role(heavy ? "announceHeavy" : "announce", null, 1f);
            }
            case "turn" -> role("turn", null, book.seat(b.acting == null ? 0 : b.partyIndex(b.of(b.acting))));
            case "fall" -> later(book.alone(b.look.sound("fall", null)), now + FALLS, now);
            default -> role(c.what, c.text, bent(c));
        }
    }

    /** How long after a body begins to fall it is on the ground, ms: most of the game's deaths are down by then. */
    static final int FALLS = 450;
    /** Two swings are heard apart from here on, ms; closer blows are one swing. */
    static final int APART = 120;
    /** A sound that should have begun longer ago than this is left out: it would come after what it belongs to. */
    static final int LATE = 90;

    /** An action begins: its swings, its misses and the roll of its die are started so that each is where it belongs. */
    private void begin(Segment seg, Beat act, long now) {
        int last = -1000;
        for (Blow x : Blow.of(seg, act)) {
            SoundBook.Make by = make(x.by, x.move);
            SoundBook.Part s = book.swing(x, by);
            if (s != null && x.at - last >= APART) {
                later(s, b.when(x.at - book.lead(s.event())), now);
                last = x.at;
            }
            if (x.result == Blow.Result.MISS) {
                SoundBook.Part p = book.past(x);
                if (p != null && later(p, b.when(x.at - book.lead(p.event())), now)) ahead.add(x.at);
            }
        }
        if (lay) return;                        // it lies on the table already
        for (Cue c : seg.cues) {
            if (c.at < act.start) continue;
            if (c.at >= act.end()) break;
            if (c.kind != Cue.Kind.PANEL || !c.what.equals("roll")) continue;
            SoundBook.Part r = book.die("roll");
            SoundBook.Known k = r == null ? null : book.known(r.event());
            if (k != null) later(r, b.when(c.at) - k.ms() * 2L / 3, now);
            break;
        }
    }

    /** What leaves for the target: feet, an arrow, or the element's own flight. */
    private void travels(Segment seg, Beat act, Cue c, long now) {
        List<Blow> all = act == null ? List.of() : Blow.of(seg, act);
        if (!all.isEmpty()) {
            Blow x = all.get(0);
            SoundBook.Make by = make(x.by, x.move);
            if (x.dash) {
                one(book.runs(by));
                return;
            }
            SoundBook.Part p = book.flies(x, by);
            if (p != null) {
                one(p);
                return;
            }
        }
        if (c.text != null && !c.text.equals("plain") && act != null) one(book.alone(book.event("elements", c.text, "fly")));
    }

    /** A spell gathers so that it is fullest as it is let go: at its flight, or where nothing flies, as it lands. */
    private void gathers(Segment seg, Beat act, Cue c, long now) {
        int go = -1;
        for (Cue o : seg.cues) {
            if (o.at <= c.at || o.kind != Cue.Kind.SOUND || !o.what.equals("travel") && !o.what.equals("hit") && !o.what.equals("miss")) continue;
            if (act == null || o.at < act.end()) go = o.at;
            break;
        }
        if (go < 0) go = c.at + 400;
        SoundBook.Part p = book.gathers(c.text, go - c.at);
        if (p == null) return;
        long when = b.when(go - book.known(p.event()).top());
        later(p, Math.max(when, now), now);
    }

    // ---- the die

    /** The die is on the table: "17 · needs 6", "8/20 keeps 20 · needs 11", "8/18 keeps 18 flipped · needs 6", "Refrain 14 · needs 11". */
    private void rolled(Cue c, long now) {
        int kept = kept(c.word);
        if (!lay) one(book.die("land"));
        lay = false;
        if (kept != 20 && kept != 1) return;
        boolean foe = c.unit != null && c.unit.side == Unit.ENEMIES;
        later(book.die(kept == 1 ? "one" : foe ? "twentyFoe" : "twenty"), now + SAYS, now);
    }

    /** How long after it lands a 20 or a 1 says so, ms: once it has stopped bouncing. */
    static final int SAYS = 260;

    /** The number the roll kept, or 0 where the words have none. */
    static int kept(String word) {
        if (word == null) return 0;
        String w = word;
        int k = w.indexOf("keeps ");
        if (k >= 0) w = w.substring(k + 6);
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("^\\D*(\\d+)").matcher(w);
        return m.find() ? Integer.parseInt(m.group(1)) : 0;
    }

    /** A flip is on offer: the die has been thrown and lies there. */
    private void offered(long now) {
        SoundBook.Part r = book.die("roll");
        SoundBook.Known k = r == null ? null : book.known(r.event());
        long lands = now + (k == null ? 0 : k.ms() * 2L / 3);
        one(r);
        later(book.die("land"), lands, now);
        lay = true;
    }

    /** The die was turned over. */
    void flipped() {
        one(book.die("flip"));
    }

    // ---- the player's own choices

    /** Every tick: what the player changed since the last one is heard. */
    void tick(long now) {
        Battle.State was = state;
        state = b.state;
        int s = b.slot, r = b.roadRaised;
        boolean flip = b.flipDie >= 0;
        if (flip && !asked) offered(now);
        asked = flip;
        if (state == Battle.State.CHOOSING && was == Battle.State.CHOOSING && s != slot && slot >= 0 && s >= 0 && b.keyed) role("raise", null, 1f);
        if (state == Battle.State.PLAYING && was == Battle.State.CHOOSING && !flip) role("choose", null, 1f);
        if (state == Battle.State.ROAD) {
            Object here = b.road == null ? null : b.road.step();
            if (was == Battle.State.ROAD && here != step) role("choose", null, 1f);
            else if (was == Battle.State.ROAD && r != raised && r >= 0) role("raise", null, 1f);
            step = here;
        }
        slot = s;
        raised = r;
    }

    /** The interface says no: an order that cannot be given. */
    void refused() {
        role("no", null, 1f);
    }

    // ---- playing

    private SoundBook.Make make(Unit u, String move) {
        BattleUnit bu = b.of(u);
        return book.make(bu == null || bu.person == null ? null : bu.person.name(), u == null ? null : u.name, move);
    }

    /** A run of hits rises a little with each. */
    private static float bent(Cue c) {
        return Double.isNaN(c.to) ? 1f : (float) Math.min(1.25, 1 + 0.05 * c.to);
    }

    /** A role's sound by itself (look.json sounds), for an element or a keyword. */
    void role(String role, String key, float pitch) {
        one(book.role(b.look.sound(role, key), role, pitch));
    }

    /** A creature cries out on a beat of its body. */
    void voice(String event, String beat) {
        one(book.voice(event, beat));
    }

    private void one(SoundBook.Part p) {
        if (p != null) one(p.event(), p.volume(), p.pitch());
    }

    private void one(String id, float volume, float pitch) {
        SoundCue.sound(b.player, id, volume, pitch);
    }

    /** Plays it at a time to come, or now if that is just past; false if it is too late for it to make sense. */
    private boolean later(SoundBook.Part p, long when, long now) {
        if (p == null || now - when > LATE) return false;
        if (when <= now) {
            one(p);
            return true;
        }
        b.runners.add(t -> {
            if (t < when) return true;
            one(p);
            return false;
        });
        return true;
    }
}
