package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Blow;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.DiceShow;
import dev.fragment.rpg.stage.Segment;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Every sound of one segment of a fight, in time, written down before any of it plays: read off the segment's cues, given its
 * event and loudness by the {@link SoundBook}, and then thinned, so that of what begins together only the loudest is loud.
 * {@link SoundDesk} plays it, the tests count in it, and the fight one can listen to outside the game is mixed from it, so all
 * three hear the same. It knows nothing of the game.
 *
 * <p>Because all of a segment is known at once, a swing is started so that it is loudest just before its contact, a blow that
 * misses goes past at the moment it misses, a spell is fullest as it is let go, and the die has been shaken when it lands.
 */
final class SoundSheet {
    /** Who somebody is to the ear. */
    interface Ask {
        SoundBook.Make make(Unit u, String move);

        /** A creature's own cry on a beat of its body (clips.json sounds); null for none. */
        String voice(Unit u, String beat);

        /** The seat of one of the band, from 0; -1 for anybody else. */
        int seat(Unit u);

        /** The sound look.json gives a role, by element or keyword; null for none. */
        String sound(String role, String key);
    }

    /** One sound: when it begins (ms from the segment's start), what plays, what it is for, and whether it goes with a scene that is cut short. */
    record Note(int at, SoundBook.Part part, String why, boolean scene) {
        Note as(float volume) {
            return new Note(at, new SoundBook.Part(part.event(), volume, part.pitch()), why, scene);
        }
    }

    /** How long after a body begins to fall it is on the ground, ms: most of the game's deaths are down by then. */
    static final int FALLS = 450;
    /** Two swings are heard apart from here on, ms; closer blows are one swing. */
    static final int APART = 120;
    /** A sound that should have begun longer ago than this is left out: it would come after what it belongs to. */
    static final int LATE = 90;
    /** How long after it lands a 20 or a 1 says so, ms: once it has stopped bouncing. */
    static final int SAYS = 260;
    /** Dice thrown together land this far apart, ms. */
    static final int DICE = 55;
    /** At most so many loud sounds begin within so long, ms (how loud is loud: look.json, sounds.mix.loud), and at most so many cries. */
    static final int LOUD = 3, WINDOW = 100, CRIES = 2;

    private final SoundBook book;
    private final Ask ask;
    /** Who is down: what was on them goes with them, unsaid. */
    private final Set<Unit> gone = new HashSet<>();
    /** The die on offer was heard as the flip was asked: it is not heard again when the move goes on. */
    private boolean lay;

    private Segment seg;
    private List<Note> out;
    private final Set<String> said = new HashSet<>();

    SoundSheet(SoundBook book, Ask ask) {
        this.book = book;
        this.ask = ask;
    }

    /** The die lies on the table already: a flip was asked for. */
    void lies() {
        lay = true;
    }

    /** The sounds of the next segment of the fight, in time order. */
    List<Note> write(Segment s) {
        seg = s;
        out = new ArrayList<>();
        said.clear();
        int swung = -1000;
        for (Cue c : s.cues) {
            switch (c.kind) {
                case PANEL -> {
                    if (c.what.equals("roll")) rolled(c);
                    else if (c.what.equals("dice")) dice(c);
                }
                case NUMBER -> {
                    if (c.what.equals("heal")) once(c, mended(c) ? "mendAll" : "mend");
                }
                case CLIP -> clip(c);
                case PLATE -> plate(c);
                case SOUND -> {
                    if (c.what.equals("hit") || c.what.equals("miss")) swung = lands(c, swung);
                    else sounds(c);
                }
                default -> { }
            }
        }
        lay = false;
        return thin(book, out);
    }

    // ---- the cues

    private void clip(Cue c) {
        if (c.unit == null) return;
        String beat = c.what.equals("hurt-burn") ? "hurt" : c.what;
        if (!gone.contains(c.unit)) add(c, c.at, book.voice(ask.voice(c.unit, beat), beat), "voice " + beat + " " + c.unit.name);
        switch (c.what) {
            case "down" -> gone.add(c.unit);
            case "up", "stand" -> {
                gone.remove(c.unit);
                if (c.what.equals("up")) once(c, "mendAll");         // one of ours stands up again
            }
            default -> { }
        }
    }

    private void plate(Cue c) {
        switch (c.what) {
            case "shield" -> {
                if (c.to > c.from) once(c, "shieldUp");
                else if (c.to <= 0 && c.from > 0 && Blow.at(seg, c.at) != null) once(c, "shieldBroken");
            }
            case "keyword-on", "keyword-off" -> {
                if (gone.contains(c.unit)) return;
                SoundBook.Part p = book.word(c.text, c.what.equals("keyword-on") ? "on" : "off");
                if (p != null && said.add(c.at + " " + p.event())) add(c, c.at, p, c.text + (c.what.endsWith("on") ? " comes" : " goes"));
            }
            default -> { }
        }
    }

    /** A blow lands or goes past: its swing before it, then what it is made of. Returns when the last swing was. */
    private int lands(Cue c, int swung) {
        Blow x = Blow.at(seg, c.at);
        Beat act = seg.action(c.at);
        if (x == null) {                                                       // no blow: a mend, a ward, a cry
            if (c.what.equals("hit") && c.asset != null) own(c);
            else if (c.what.equals("hit") && !told(c.at)) role(c, "aid", c.text, 1f);
            return swung;
        }
        SoundBook.Make by = ask.make(x.by, x.move);
        SoundBook.Part swing = act == null ? null : book.swing(x, by);
        if (swing != null && x.at - swung >= APART) {
            add(c, Math.max(act.start, x.at - book.lead(swing.event())), swing, "swing " + name(x));
            swung = x.at;
        }
        if (x.result == Blow.Result.MISS) {
            SoundBook.Part p = book.past(x);
            if (c.what.equals("miss") && p != null) add(c, Math.max(act == null ? 0 : act.start, x.at - book.lead(p.event())), p, "miss " + name(x));
        } else if (c.what.equals("hit")) {
            for (SoundBook.Part p : book.hit(x, by, ask.make(x.first(), null), bent(c))) add(c, c.at, p, "hit " + name(x) + " " + x.result);
        }
        return swung;
    }

    private static String name(Blow x) {
        return (x.by == null ? "nobody" : x.by.name) + " " + x.move;
    }

    /** Every SOUND cue but a landing. */
    private void sounds(Cue c) {
        if (c.asset != null) {
            own(c);
            return;
        }
        Beat act = seg.action(c.at);
        switch (c.what) {
            case "windup" -> {
                if (c.text == null) role(c, "power", null, 1f);                 // a class power: no element, no blow
                else if (!c.text.equals("plain")) gathers(act, c);
            }
            case "travel" -> travels(act, c);
            case "hit-heavy", "hit-crit", "hit-kill" -> {                       // each is a part of the hit it lies under
                if (Blow.at(seg, c.at) == null) role(c, c.what, null, 1f);
            }
            case "announce" -> {
                boolean heavy = false;
                if (act != null) for (Blow x : Blow.of(seg, act)) heavy |= x.heavy;
                role(c, heavy ? "announceHeavy" : "announce", null, 1f);
            }
            case "turn" -> role(c, "turn", null, book.seat(whose(c.at)));
            case "fall" -> add(c, c.at + FALLS, book.role(ask.sound("fall", null), "fall", 1f), "a body on the ground");
            default -> {
                SoundBook.Part form = book.alone(book.event("forms", c.what, null));      // a word of a form's own (tools/forms_rpg.py)
                if (form != null) add(c, c.at, form, "form " + c.what);
                else role(c, c.what, c.text, bent(c));
            }
        }
    }

    /** A cue that names its event itself: a boss's moment, a creature's trick. */
    private void own(Cue c) {
        SoundBook.Part p = book.scene(c.asset, c.what, Double.isNaN(c.from) ? 1 : c.from, bent(c));
        add(c, c.at, p, (c.scene ? "scene " : "") + c.what);
    }

    /** The seat of the one whose turn begins at a moment. */
    private int whose(int at) {
        for (Cue c : seg.cues) {
            if (c.at > at) break;
            if (c.at == at && c.kind == Cue.Kind.MARK && c.what.equals("ring") && c.unit != null) return ask.seat(c.unit);
        }
        return 0;
    }

    /** What leaves for the target: feet, an arrow, or the element's own flight. */
    private void travels(Beat act, Cue c) {
        List<Blow> all = act == null ? List.of() : Blow.of(seg, act);
        if (!all.isEmpty()) {
            Blow x = all.get(0);
            SoundBook.Make by = ask.make(x.by, x.move);
            SoundBook.Part p = x.dash ? book.runs(by) : book.flies(x, by);
            if (p != null || x.dash) {
                add(c, c.at, p, (x.dash ? "runs " : "flies ") + name(x));
                return;
            }
        }
        if (c.text != null && !c.text.equals("plain") && act != null) add(c, c.at, book.alone(book.event("elements", c.text, "fly")), "flies " + c.text);
    }

    /** A spell gathers so that it is fullest as it is let go: at its flight, or where nothing flies, as it lands. */
    private void gathers(Beat act, Cue c) {
        int go = -1;
        for (Cue o : seg.cues) {
            if (o.at <= c.at || o.kind != Cue.Kind.SOUND || !o.what.equals("travel") && !o.what.equals("hit") && !o.what.equals("miss")) continue;
            if (act == null || o.at < act.end()) go = o.at;
            break;
        }
        if (go < 0) go = c.at + 400;
        SoundBook.Part p = book.gathers(c.text, go - c.at);
        if (p != null) add(c, Math.max(c.at, go - book.known(p.event()).top()), p, "gathers " + c.text);
    }

    // ---- the die

    /** The die is on the table: "17 · needs 6", "8/20 keeps 20 · needs 11", "8/18 keeps 18 flipped · needs 6", "Refrain 14 · needs 11". */
    private void rolled(Cue c) {
        if (!said.add(c.at + " die")) return;
        int kept = kept(c.word);
        if (!lay) thrown(c, 1);
        lay = false;
        if (kept != 20 && kept != 1) return;
        boolean foe = c.unit != null && c.unit.side == Unit.ENEMIES;
        String role = kept == 1 ? "one" : foe ? "twentyFoe" : "twenty";
        add(c, c.at + SAYS, book.die(role), "die " + role);
    }

    /** What growth does with dice (stage/DiceShow): two and more at once, doubles, one turned over, one against another. */
    private void dice(Cue c) {
        DiceShow show = DiceShow.read(c.word);
        if (show == null || show.dice().isEmpty() || !said.add(c.at + " die")) return;
        int n = Math.min(LOUD, show.dice().size()), over = c.at + (n - 1) * DICE + SAYS;
        DiceShow.How last = show.dice().get(show.dice().size() - 1).how(), first = show.dice().get(0).how();
        boolean pair = show.dice().stream().anyMatch(d -> d.how() == DiceShow.How.PAIR), gold = show.dice().stream().anyMatch(d -> d.how() == DiceShow.How.GOLD);
        switch (show.what()) {
            case THROWN -> {
                thrown(c, n);
                if (pair || gold) add(c, over, book.die(gold ? "twenty" : "pair"), gold ? "die twenty" : "die pair");
            }
            case AGAINST -> {
                thrown(c, 1);
                if (last == DiceShow.How.WINS || last == DiceShow.How.FAILS) add(c, c.at + SAYS, book.die(last == DiceShow.How.WINS ? "wins" : "fails"), "die against the last");
            }
            case CONTEST -> {
                thrown(c, 2);
                if (first == DiceShow.How.WINS || first == DiceShow.How.FAILS) add(c, c.at + DICE + SAYS, book.die(first == DiceShow.How.WINS ? "wins" : "fails"), "die contest");
            }
            case TURNED -> add(c, c.at, book.die("flip"), "die turned");
            case WAITS -> add(c, c.at, book.die("waits"), "die waits");
            case TAKEN -> add(c, c.at, book.die("taken"), "die taken");
            case FACES -> add(c, c.at, book.die("faces"), "die faces");
        }
    }

    /** So many dice are shaken and land, the first at the cue's own moment. */
    private void thrown(Cue c, int n) {
        SoundBook.Part shake = book.die("roll");
        SoundBook.Known k = shake == null ? null : book.known(shake.event());
        if (k != null) add(c, c.at - k.ms() * 2 / 3, shake, "die shaken");
        for (int i = 0; i < n; i++) add(c, c.at + i * DICE, book.die("land"), "die lands");
    }

    /** The number the roll kept, or 0 where the words have none. */
    static int kept(String word) {
        if (word == null) return 0;
        String w = word;
        int k = w.indexOf("keeps ");
        if (k >= 0) w = w.substring(k + 6);
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("^\\D*(\\d+)").matcher(w);
        return m.find() ? Integer.parseInt(m.group(1)) : 0;
    }

    // ---- small things

    /** Whether three or more are mended at this moment. */
    private boolean mended(Cue c) {
        int n = 0;
        for (Cue o : seg.cues) if (o.at == c.at && o.kind == Cue.Kind.NUMBER && o.what.equals("heal")) n++;
        return n >= 3;
    }

    /** Whether something else already says what a move on its own side did at this moment: health, a shield, one who stands up. */
    private boolean told(int at) {
        for (Cue c : seg.cues) {
            if (c.at != at) continue;
            if (c.kind == Cue.Kind.NUMBER && c.what.equals("heal") || c.kind == Cue.Kind.CLIP && c.what.equals("up")
                    || c.kind == Cue.Kind.PLATE && c.what.equals("shield") && c.to > c.from) return true;
        }
        return false;
    }

    /** A run of hits rises a little with each. */
    static float bent(Cue c) {
        return Double.isNaN(c.to) ? 1f : (float) Math.min(1.25, 1 + 0.05 * c.to);
    }

    /** A role's sound, once for all it happens to at one moment: three units healed at once are one sound. */
    private void once(Cue c, String role) {
        if (said.add(c.at + " " + role)) role(c, role, null, 1f);
    }

    private void role(Cue c, String role, String key, float pitch) {
        add(c, c.at, book.role(ask.sound(role, key), role, pitch), key == null ? role : role + " " + key);
    }

    private void add(Cue c, int at, SoundBook.Part p, String why) {
        if (p == null || at < -LATE) return;
        out.add(new Note(Math.max(0, at), p, why, c.scene));
    }

    // ---- what is too much at once

    /**
     * In time order, and never more than {@link #LOUD} loud ones begun within {@link #WINDOW} ms: the loudest stay as they are,
     * the rest are turned down under them. Of the creatures' cries within that time two are heard, and no cry twice.
     */
    static List<Note> thin(SoundBook book, List<Note> notes) {
        List<Note> in = new ArrayList<>(notes);
        in.sort(Comparator.comparingInt(Note::at));
        List<Note> cries = new ArrayList<>();
        for (int i = 0; i < in.size(); i++) {
            Note n = in.get(i);
            if (!n.why().startsWith("voice ")) continue;
            int near = 0;
            boolean same = false;
            for (Note o : cries) {
                if (n.at() - o.at() >= WINDOW) continue;
                near++;
                same |= o.part().event().equals(n.part().event());
            }
            if (same || near >= CRIES) in.remove(i--);
            else cries.add(n);
        }
        double loud = book.level("loud"), under = book.level("under");
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < in.size(); i++) if (book.heard(in.get(i).part()) >= loud) order.add(i);
        order.sort(Comparator.comparingDouble((Integer i) -> -book.heard(in.get(i).part())).thenComparingInt(i -> i));
        List<Integer> kept = new ArrayList<>();
        for (int i : order) {
            kept.add(i);
            if (most(in, kept, in.get(i).at()) <= LOUD) continue;
            kept.remove(kept.size() - 1);
            Note n = in.get(i);
            in.set(i, n.as(n.part().volume() * (float) Math.pow(10, (under - book.heard(n.part())) / 20)));
        }
        return in;
    }

    /** The most of these that begin within any {@link #WINDOW} ms that hold a moment. */
    private static int most(List<Note> all, List<Integer> which, int at) {
        int most = 0;
        for (int i : which) {
            int from = all.get(i).at(), n = 0;
            if (from > at || from <= at - WINDOW) continue;
            for (int j : which) if (all.get(j).at() >= from && all.get(j).at() < from + WINDOW) n++;
            most = Math.max(most, n);
        }
        return most;
    }
}
