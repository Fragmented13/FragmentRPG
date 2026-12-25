package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Blow;
import dev.fragment.rpg.stage.Casts;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.DiceShow;
import dev.fragment.rpg.stage.Forms;
import dev.fragment.rpg.stage.Marked;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Waves;
import dev.fragment.rpg.stage.Wear;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * Every sound of one segment of a fight, in time, written down before any of it plays: read off the segment's cues, given its
 * event and loudness by the {@link SoundBook}, and then thinned, so that of what begins together only the loudest is loud.
 * {@link SoundDesk} plays it, the tests count in it, and the fight one can listen to outside the game is mixed from it, so all
 * three hear the same. It knows nothing of the game.
 *
 * <p>Because all of a segment is known at once, a swing is started so that it is loudest just before its contact, a blow that
 * misses goes past at the moment it misses, a spell is fullest as it is let go, and the die has been thrown when it lands.
 *
 * <p>Since Dec 24 what is heard goes by what is seen (look.json, sounds): what gathers in the hand and flies by the body it is
 * (casts), a blow by the picture it lands as (landings) and by what it does to the ground (ground), a gift and a mend by the picture
 * that stands round whoever has it (pictures), a shield by what it is made of and how much of it is left (shields), a wave row by row
 * (waves), a great move by its scenes (great). What has a picture of its own is told by its EFFECT, PLATE, WORN, MARK, GUEST or SHOT cue,
 * and no longer by the SOUND cue beside it, so that nothing is said twice.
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

        /** What everything looks like. */
        Look look();

        /** How far up or down from the voice he shares with others somebody's own is, in semitones (look.json sounds.tones). */
        default double tone(Unit u) {
            return 0;
        }

        /** When each row of a wave sets out (an EFFECT travel cue aimed at nobody in particular), ms after its cue; null where nobody knows how far it runs: a fight of the rules alone. */
        default List<Integer> rows(Segment seg, Cue wave) {
            return null;
        }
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
    /** How long after dice land they say how they stand to each other, ms: once they have stopped bouncing. */
    static final int SAYS = 260;
    /** How long after it lands a 20 blazes and a 1 cracks, ms (world/Throws: in its first step). */
    static final int BLAZES = 45, CRACKS = 30;
    /** From so long before it lands a die is heard in the air the long way, ms; else the short one. */
    static final int FAR = 380;
    /** A die that has less than this to be in the air only lands, ms. */
    static final int HOP = 130;
    /** Rows of a wave that set out within so long are one, ms; and no wave is more than so many sounds. */
    static final int ROW = 45, ROWS = 11;
    /** Rows of a wave this far apart are as loud as the table has them; closer ones are softer each, so that a quick wave is no louder than a slow one, ms. */
    static final int APIECE = 240;
    /** A blow that goes through a row is one blow: who is struck within so long after another is heard the softer, but where he is struck harder than any before him, ms. */
    static final int THROUGH = 250;
    /** How loud those are, the first of them first; and how loud a blow is under a great move's own strike, which is the contact. */
    static final float[] RUNS = {1f, 0.71f, 0.56f};
    static final float UNDER_GREAT = 0.63f;
    /** What was heard less than so long ago is heard again at half its loudness, ms: fire that catches on three in a row. */
    static final int AGAIN = 300;
    /** What begins within so long is one moment, ms. */
    static final int ONCE = 60;
    static final float ECHO = 0.56f;
    /** What of a scene's own sounds is in those of what it stands there. */
    static final Set<String> IN_PIECES = Set.of("blow", "crack", "step");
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

    // ---- what goes on from one segment to the next
    /** What each body's shield is made of, and what it held when it was laid. */
    private final Map<Unit, String> made = new IdentityHashMap<>();
    private final Map<Unit, Double> held = new IdentityHashMap<>();
    /** What each body wears, by its key: the look's word. */
    private final Map<Unit, Map<String, String>> wears = new IdentityHashMap<>();
    /** Under whom a told blow's rim lies, and how far it has tightened (stage.Marked). */
    private final Map<Unit, Integer> rims = new IdentityHashMap<>();
    /** The greatest of the enemies of this fight, for how it is won. */
    private UnitDef.Role against = UnitDef.Role.NORMAL;

    // ---- within a segment
    /** When each body was given something last: one picture at a time stands round it (Look.APART), and one sound with it. */
    private final Map<Unit, Integer> given = new IdentityHashMap<>();
    /** The action whose giver has been heard. */
    private Beat gave;
    /** When each event was heard last, ms. */
    private final Map<String, Integer> last = new HashMap<>();
    /** The blow that goes through a row: when it struck last, how many it has struck, and how hard the hardest. */
    private int struck = -1000, through;
    /** When the last die was down. */
    private int fallen = -1000;
    private Blow.Result hardest = Blow.Result.MISS;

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
        given.clear();
        gave = null;
        last.clear();
        struck = -1000;
        fallen = -1000;
        int swung = -1000;
        for (Cue c : s.cues) {
            switch (c.kind) {
                case PANEL -> {
                    if (c.what.equals("roll")) rolled(c);
                    else if (c.what.equals("dice")) dice(c);
                }
                case NUMBER -> {
                    if (c.what.equals("heal")) picture(c, c.unit, ask.look().mends(s, c));       // (a mend with a picture of its own is told by that)
                }
                case CLIP -> clip(c);
                case PLATE -> plate(c);
                case EFFECT -> effect(c);
                case WORN -> worn(c);
                case MARK -> mark(c);
                case GUEST -> guest(c);
                case SHOT -> shot(c);
                case SCENE -> piece(c);
                case MOTE -> small(c);
                case GROUND -> lay(c);
                case SOUND -> {
                    if (c.what.equals("hit") || c.what.equals("miss")) swung = lands(c, swung);
                    else sounds(c);
                }
                default -> { }
            }
        }
        lay = false;
        out.removeIf(n -> {
            for (Note o : out) if (o != n && Math.abs(o.at() - n.at()) < WINDOW && book.beside(n.part().event(), o.part().event())) return true;
            return false;
        });
        return thin(book, out);
    }

    // ---- the cues

    private void clip(Cue c) {
        if (c.unit == null) return;
        if (Moments.star(c.unit) && Moments.role(c.unit).ordinal() > against.ordinal()) against = Moments.role(c.unit);
        String beat = c.what.equals("hurt-burn") ? "hurt" : c.what;
        if (!gone.contains(c.unit) && !(beat.equals("down") && ownFall(c))) add(c, c.at, SoundBook.tuned(book.voice(ask.voice(c.unit, beat), beat), ask.tone(c.unit)), "voice " + beat + " " + c.unit.name);
        switch (c.what) {
            case "down" -> {
                gone.add(c.unit);
                made.remove(c.unit);
                held.remove(c.unit);
                wears.remove(c.unit);
                rims.remove(c.unit);
            }
            case "up", "stand" -> gone.remove(c.unit);               // (one of ours who stands up again: his picture says so)
            default -> { }
        }
    }

    /** Whether a great one goes down here in a scene of its own (stage/Moments: it begins with clean): that scene says all of it, its last cry too. */
    private boolean ownFall(Cue c) {
        for (Cue o : seg.cues) {
            if (o.at > c.at) break;
            if (o.kind == Cue.Kind.SCENE && o.what.equals("clean") && o.unit == c.unit) return true;
        }
        return false;
    }

    private void plate(Cue c) {
        switch (c.what) {
            case "shield" -> shield(c);
            case "keyword-on", "keyword-off" -> {
                if (gone.contains(c.unit)) return;
                SoundBook.Part p = book.word(c.text, c.what.equals("keyword-on") ? "on" : "off");
                if (p != null && said.add(c.at + " " + p.event())) add(c, c.at, again(p, c.at), c.text + (c.what.endsWith("on") ? " comes" : " goes"));
            }
            default -> { }
        }
    }

    /** A sound of what comes over several in a row: whole the first time, softer where it was heard a moment ago, and once where it is one moment. */
    private SoundBook.Part again(SoundBook.Part p, int at) {
        if (p == null) return null;
        Integer was = last.get(p.event());
        if (was != null && Math.abs(at - was) < ONCE) return null;
        last.put(p.event(), at);
        return was != null && at - was < AGAIN && at > was ? p.times(ECHO) : p;
    }

    /** Whether a word of an evolution's own is heard at a moment: a picture that everybody has lies under it. */
    private boolean formed(int at) {
        for (Cue o : seg.cues) if (o.kind == Cue.Kind.SOUND && o.asset == null && Math.abs(o.at - at) <= ONCE && book.event("forms", o.what, null) != null) return true;
        return false;
    }

    /** A blow lands or goes past: its swing before it, then what it is made of. Returns when the last swing was. */
    private int lands(Cue c, int swung) {
        Blow x = Blow.at(seg, c.at);
        Beat act = seg.action(c.at);
        if (x == null) {                                                       // no blow: a mend, a ward, a cry
            if (c.what.equals("hit") && c.asset != null) own(c);
            else if (c.what.equals("hit") && !told(c.at) && !shown(c.at)) role(c, "aid", c.text, 1f);
            return swung;
        }
        SoundBook.Make by = ask.make(x.by, x.move);
        boolean great = great(act);
        SoundBook.Part swing = act == null || great ? null : book.swing(x, by);         // (a great move's own strike has it)
        if (swing != null && x.at - swung >= APART) {
            add(c, Math.max(act.start, x.at - book.lead(swing.event())), swing, "swing " + name(x));
            swung = x.at;
        }
        if (x.result == Blow.Result.MISS) {
            SoundBook.Part p = book.past(x);
            if (c.what.equals("miss") && p != null) add(c, Math.max(act == null ? 0 : act.start, x.at - book.lead(p.event())), p, "miss " + name(x));
        } else if (c.what.equals("hit")) {
            String landing = landing(x, act);
            through = x.at - struck < THROUGH ? through + 1 : 0;
            if (through == 0) hardest = Blow.Result.MISS;
            float soft = (great ? UNDER_GREAT : 1f) * (x.result.ordinal() > hardest.ordinal() ? 1f : RUNS[Math.min(through, RUNS.length - 1)]);
            if (x.result.ordinal() > hardest.ordinal()) hardest = x.result;
            struck = x.at;
            for (SoundBook.Part p : book.hit(x, by, ask.make(x.first(), null), landing, made.get(x.first()), bent(c))) add(c, c.at, p.times(soft), "hit " + name(x) + " " + x.result);
            String under = book.event("ground", ask.look().under(landing, x), null);
            if (under != null && !great) {
                Integer was = last.put(under, c.at);
                if (was == null || c.at - was >= AGAIN) add(c, c.at, book.alone(under), "under " + name(x));      // the ground under a row breaks once
            }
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
                if (c.text != null) gathers(act, c);
                else if (power(c.at) != null) role(c, "power", power(c.at), 1f);     // a class power: no element, no blow (what an evolution does by itself is seen, and heard as that)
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
            case "turn" -> {
                for (Cue o : seg.cues) if (o.at == c.at && o.kind == Cue.Kind.PANEL && o.what.equals("dice")) return;       // the dice an evolution throws say themselves what they do
                role(c, "turn", null, book.seat(whose(c.at)));
            }
            case "fall" -> add(c, c.at + FALLS, book.role(ask.sound("fall", null), "fall", 1f), "a body on the ground");
            case "won" -> role(c, "won", c.text != null ? c.text : against == UnitDef.Role.BOSS ? "boss" : against == UnitDef.Role.MINI ? "mini" : by(c.at), 1f);
            default -> {
                SoundBook.Part form = book.alone(book.event("forms", c.what, null));      // a word of a form's own (tools/forms_rpg.py)
                if (form != null) {
                    if (!stands(c.what)) add(c, c.at, form, "form " + c.what);          // (somebody beside the band says himself what he does)
                }
                else role(c, c.what, c.text, bent(c));
            }
        }
    }

    /** What a scene stands in the world, by its own sound (look.json sounds.pieces). */
    private void piece(Cue c) {
        String e = c.what.equals("piece") ? book.event("pieces", c.asset, null) : null;
        if (e != null && !e.startsWith("=") && said.add(c.at + " " + e)) add(c, c.at, book.alone(e), "scene " + c.asset);
    }

    /** The way an ordinary fight is won, by what the scene of it stands there (=die); null: the band's standard. */
    private String by(int at) {
        for (Cue o : seg.cues) {
            String e = o.at >= at && o.kind == Cue.Kind.SCENE && o.what.equals("piece") ? book.event("pieces", o.asset, null) : null;
            if (e != null && e.startsWith("=")) return e.substring(1);
        }
        return null;
    }

    /** Whether a blow, a crack or a step of a scene is in the sound of what stands there, or of the fight that is won. */
    private boolean covered(Cue c) {
        if (!c.scene || !IN_PIECES.contains(c.what)) return false;
        for (Cue o : seg.cues) {
            if (o.at > c.at + ONCE) break;
            if (o.kind == Cue.Kind.SOUND && o.what.equals("won")) return true;
            String e = o.kind == Cue.Kind.SCENE && o.what.equals("piece") ? book.event("pieces", o.asset, null) : null;
            SoundBook.Known k = e == null ? null : book.known(e);
            if (k != null && c.at < o.at + k.top() + LATE) return true;            // (up to its great moment; a body that lands after it is heard)
        }
        return false;
    }

    /** A cue that names its event itself: a boss's moment, a creature's trick. */
    private void own(Cue c) {
        if (covered(c)) return;
        if (!said.add(c.at + " " + c.asset)) return;
        double times = Double.isNaN(c.from) ? 1 : c.from;
        SoundBook.Part p = c.scene ? book.moment(c.asset, c.what, times, bent(c)) : book.scene(c.asset, c.what, times, bent(c));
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

    // ---- what gathers, and what flies

    /** What leaves for the target: feet; or the body that was in the hand, as its EFFECT travel cue has it (a wave and what a form shoots say so themselves). */
    private void travels(Beat act, Cue c) {
        Blow x = null;
        if (act != null) for (Blow b : Blow.of(seg, act)) if (x == null || x.at < c.at) x = b;
        if (x != null && x.dash) {
            add(c, c.at, book.runs(ask.make(x.by, x.move)), "runs " + name(x));
            return;
        }
        Look k = ask.look();
        for (Cue o : seg.cues) {
            if (o.at > c.at + 60) break;
            if (o.kind == Cue.Kind.SHOT && o.at >= c.at - 60) return;
            if (o.kind != Cue.Kind.EFFECT || !o.what.equals("travel") || act == null || o.unit != act.unit || o.at < act.start) continue;
            String body = o.other != null ? k.flies(act, o.text) : k.falls(act, o.text) != null ? k.flies(act, o.text) : null;
            SoundBook.Part p = Casts.NONE.equals(body) ? null : book.flies(body, x != null && x.heavy);
            if (p != null) add(c, c.at, p, "flies " + (x == null ? body : name(x)));
            return;
        }
    }

    /** Something a form sends off whole: heard as the body it is, but where a word of the form's own says it. */
    private void shot(Cue c) {
        Forms.Shot shot = Forms.defaults().shot(c.text);
        SoundBook.Part p = shot == null ? null : book.flies(shot.model(), false);
        if (p == null) p = book.alone(book.event("shots", c.text, null));
        if (p == null || formed(c.at)) return;
        add(c, c.at, again(p, c.at), "flies " + c.text);
    }

    /** What a hand gathers is whole as it is let go of: at its flight, or where nothing flies, as the move lands. */
    private void gathers(Beat act, Cue c) {
        if (great(act)) return;                                                 // a great move gathers by its scene
        int go = -1;
        for (Cue o : seg.cues) {
            if (o.at <= c.at || o.kind != Cue.Kind.SOUND || !o.what.equals("travel") && !o.what.equals("hit") && !o.what.equals("miss")) continue;
            if (act == null || o.at < act.end()) go = o.at;
            break;
        }
        if (go < 0) go = c.at + 400;
        String body = ask.look().effect("gather", c.text);
        for (Cue o : seg.cues) {
            if (o.at > c.at) break;
            if (o.at == c.at && o.kind == Cue.Kind.EFFECT && o.what.equals("gather") && (act == null || o.unit == act.unit)) body = gathered(o);
        }
        SoundBook.Gather g = book.gathers(body, go - c.at);
        if (g != null) add(c, Math.max(c.at, go - g.before()), g.part(), "gathers " + body);
    }

    /** The body that comes together in the hand at a gather cue. */
    private String gathered(Cue c) {
        Look k = ask.look();
        Beat act = seg.action(c.at);
        return Casts.held(seg, c, k.gathers(c.asset, act, c.text), k.flies(act, c.text), k.lobs(act, c.text), Forms.defaults()).model();
    }

    /** The class power a moment belongs to, by its name on the ribbon; null for none. */
    private String power(int at) {
        for (Beat b : seg.beats) {
            if (b.start > at || b.end() <= at || b.scene()) continue;
            for (UnitDef.Power p : UnitDef.Power.values()) if (b.name.startsWith(p.label + ":")) return p.label;
        }
        return null;
    }

    // ---- what is seen, as it is heard

    private void effect(Cue c) {
        switch (c.what) {
            case "land" -> lookAt(c);
            case "travel" -> {
                if (c.other == null && c.unit != null) wave(c);
            }
            case "scene" -> {
                String e = book.event("great", c.asset, null);
                if (e != null && said.add(c.at + " " + e)) add(c, c.at, book.alone(e), "great " + c.asset);
            }
            default -> { }
        }
    }

    /** The picture something lands as on whom: a gift, a mend, one who stands up; and the one who gives, once for his move. A blow's own is heard with the blow. */
    private void lookAt(Cue c) {
        if (c.unit == null) return;
        Look k = ask.look();
        Beat act = seg.action(c.at);
        boolean aid = act != null && act.unit != null && act.unit.side == c.unit.side;
        String prop = k.landing(c.asset, act, c.text, aid, aid && rose(c));
        if (aid && gave != act) {
            gave = act;
            picture(c, act.unit, k.gives(act));
        }
        if (Look.NOTHING.equals(prop) || picture(c, c.unit, prop)) return;
        if (aid || Blow.at(seg, c.at) != null) return;
        // an evolution, a card or a rite lays a blow's picture on somebody with no blow under it: it is heard, softly
        String e = book.event("landings", prop, "light");
        for (Cue o : seg.cues) if (o.at == c.at && o.kind == Cue.Kind.SOUND && o.asset != null && !o.scene) return;           // (a creature's trick that names its own says it)
        if (e != null && said.add(c.at + " echo")) add(c, c.at, book.role(e, "echo", 1f), "look " + prop);
    }

    /** Whether whoever this lands on has just stood up by it. */
    private boolean rose(Cue c) {
        if (c.unit.side == Unit.ENEMIES) return false;
        for (Cue o : seg.cues) {
            if (o.at > c.at) break;
            if (o.unit == c.unit && o.kind == Cue.Kind.CLIP && o.what.equals("up") && c.at - o.at < 120) return true;
        }
        return false;
    }

    /** A picture of the table (look.json sounds.pictures) is heard, once for all who have it at one moment. False: it is not in the table. */
    private boolean picture(Cue c, Unit on, String prop) {
        String e = book.event("pictures", prop, null);
        if (e == null) return false;
        Integer was = given.get(on);
        if (was != null && was != c.at && c.at - was < Look.APART) return true;         // nor is it seen
        given.put(on, c.at);
        if (said.add(c.at + " " + e)) {
            SoundBook.Part p = again(book.alone(e), c.at);
            add(c, c.at, p == null || !formed(c.at) ? p : p.times(ECHO), "look " + prop);
        }
        return true;
    }

    /** Whether something lands as a picture at a moment, or is said to land as nothing at all. */
    private boolean shown(int at) {
        for (Cue c : seg.cues) if (c.at == at && c.kind == Cue.Kind.EFFECT && c.what.equals("land") && c.unit != null) return true;
        return false;
    }

    /** What the blow at a moment lands as. */
    private String landing(Blow x, Beat act) {
        String el = null, asset = null;
        for (Cue c : seg.cues) {
            if (c.at > x.at) break;
            if (c.at == x.at && c.kind == Cue.Kind.EFFECT && c.what.equals("land") && x.whom.contains(c.unit)) {
                el = c.text;
                asset = c.asset;
                break;
            }
        }
        return ask.look().landing(asset, act, el == null ? x.element : el, false);
    }

    /** Whether a move is one of the great ones, which bring a scene of their own. */
    private boolean great(Beat act) {
        if (act == null) return false;
        for (Cue c : seg.cues) if (c.at >= act.start && c.at < act.end() && c.kind == Cue.Kind.EFFECT && c.what.equals("scene") && c.unit == act.unit) return true;
        return false;
    }

    /**
     * What runs along the ground: each row at the moment it sets out, nearer and louder, and what comes down in the middle of them as one. A wave of notes
     * climbs a step with every row (look.json sounds.waves: row, steps, once). Arrows out of the sky are heard as they stand; what is thrown into the middle, as it flies.
     */
    private void wave(Cue c) {
        Beat act = seg.action(c.at);
        if (great(act)) return;
        Look k = ask.look();
        if (k.falls(act, c.text) != null) {
            String e = book.event("waves", "arrows", "row");
            Set<Integer> at = new TreeSet<>(Casts.marks(seg, c).values());
            for (int t : at) if (e != null) add(c, c.at + t - book.known(e).top(), book.alone(e), "arrows fall");
            return;
        }
        String lobs = k.lobs(act, c.text);
        if (lobs != null) {
            add(c, c.at, book.flies(lobs, false), "flies " + lobs);
            return;
        }
        Waves.Look w = ask.look().waves().of(c.asset, act == null ? null : act.move, c.text);
        if (w == null) return;
        int first = Double.isNaN(c.from) ? c.lasts / 3 : (int) c.from, last = Double.isNaN(c.to) ? c.lasts : (int) c.to;
        if (Waves.DROPS.equals(c.word) && w.heart() != null) {
            String heart = book.event("waves", w.heart(), "once");
            Waves.Look h = ask.look().waves().looks().get(w.heart());
            if (heart != null) add(c, c.at + Math.max(0, first - (h == null ? 0 : h.lead())), book.alone(heart), "wave " + w.heart());
            if (book.event("waves", w.word(), "once") != null) return;                  // (a hole, and whirls round it: the hole says it)
        }
        String once = book.event("waves", w.word(), "once"), row = book.event("waves", w.word(), "row");
        if (once != null) add(c, c.at, book.alone(once), "wave " + w.word());
        if (row == null) return;
        List<Integer> cells = ask.rows(seg, c), rows = new ArrayList<>();
        if (cells == null) cells = rows(first, last);
        for (int t : new TreeSet<>(cells)) if (rows.size() < ROWS && (rows.isEmpty() || t - rows.getLast() >= ROW)) rows.add(t);        // (several cells stand side by side in a row)
        double[] steps = book.steps(w.word());
        int n = 0, gap = rows.size() < 2 ? APIECE : (rows.getLast() - rows.getFirst()) / (rows.size() - 1);
        float each = (float) Math.sqrt(Math.min(1.0, gap / (double) APIECE));
        for (int t : rows) {
            double near = Math.min(1, t / (double) Math.max(1, first)), step = steps.length == 0 ? 0 : steps[Math.min(n, steps.length - 1)];
            add(c, c.at + t, book.role(row, null, (float) Math.pow(2, step / 12)).times((float) (0.38 + 0.62 * near * near) * each), "wave " + w.word() + " row " + n);
            n++;
        }
    }

    /** When rows would set out that reach the first body and the last at these moments, where nobody knows the ground between: one every so often. */
    static List<Integer> rows(int first, int last) {
        List<Integer> out = new ArrayList<>();
        int step = Math.max(ROW + 10, first / 6);
        for (int t = 0; t <= Math.max(first, last) + 1; t += step) out.add(t);
        return out;
    }

    /** A shield comes, by what it is made of; holds less, and is cracked down to its last plate; bursts under a blow; or folds up when its time is over. */
    private void shield(Cue c) {
        Unit u = c.unit;
        if (u == null) return;
        boolean blow = false;
        String mine = null;
        for (Cue o : seg.cues) {
            if (o.at > c.at) break;
            if (o.at < c.at || o.unit != u) continue;
            blow |= o.kind == Cue.Kind.EFFECT && o.what.equals("shield") && c.to < c.from;
            if (o.kind == Cue.Kind.WORN && o.what.equals("on") && book.event("shields", o.text, "up") != null) mine = o.text;        // a form's own
        }
        blow |= c.to < c.from && Blow.at(seg, c.at) != null;
        if (c.to > c.from) {
            Beat act = seg.action(c.at);
            made.put(u, mine != null ? mine : Wear.madeOf(act == null || act.unit == null || act.unit.side != u.side ? null : act.move));
            held.merge(u, c.to, Math::max);
            String e = book.shield(made.get(u), "up");
            if (e != null && said.add(c.at + " " + e)) add(c, c.at, book.alone(e), "shield " + made.get(u) + " comes");
            return;
        }
        double most = held.getOrDefault(u, c.from);
        String does = !(c.to > 0) ? blow ? "broken" : held.containsKey(u) ? "off" : null : blow && Wear.left(c.to, most) == 1 && Wear.left(c.from, most) > 1 ? "cracks" : null;
        String e = does == null ? null : book.shield(made.get(u), does);
        if (e != null && !gone.contains(u) && said.add(c.at + " " + e)) add(c, c.at, book.alone(e), "shield " + made.get(u) + " " + does);
        if (!(c.to > 0)) {
            made.remove(u);
            held.remove(u);
        }
    }

    /** Something is put on a body, or comes off it: what a form and a creature's trick bring (a status of the plate's says so by its word). */
    private void worn(Cue c) {
        if (c.unit == null) return;
        String key = c.asset != null ? c.asset : c.text;
        Map<String, String> mine = wears.computeIfAbsent(c.unit, u -> new HashMap<>());
        String word = c.what.equals("on") ? c.text : mine.get(key);
        if (c.what.equals("on")) mine.put(key, c.text);
        else if (c.what.equals("off")) mine.remove(key);
        if (word == null || gone.contains(c.unit)) return;
        SoundBook.Part p = book.alone(book.event("worn", word, c.what));
        if (p != null && said.add(c.at + " " + p.event())) add(c, c.at, again(p, c.at), word + (c.what.equals("on") ? " comes" : " goes"));
    }

    /** Something small flies from one of them to another: a light, a flame, a drop (look.json sounds.motes). */
    private void small(Cue c) {
        String e = c.what.equals("fly") ? book.event("motes", c.text, null) : null;
        if (e != null && said.add(c.at + " " + e)) add(c, c.at, again(book.alone(e), c.at), "a " + c.text + " flies");
    }

    /** The ground becomes something for a while (look.json sounds.lays), where neither the form's own word nor anything else says it at that moment. */
    private void lay(Cue c) {
        if (!c.what.equals("lay") || c.asset != null && (c.asset.startsWith(Moments.OURS) || c.asset.startsWith(Moments.KEPT))) return;
        String e = book.event("lays", c.text, null);
        if (e == null || formed(c.at) || Blow.at(seg, c.at) != null || !said.add(c.at + " " + e)) return;
        add(c, c.at, again(book.alone(e), c.at), "the ground: " + c.text);
    }

    /** The rim under those a told blow will reach: a tooth tighter with a turn that begins, and white in the last half second. */
    private void mark(Cue c) {
        switch (c.what) {
            case "threat" -> {
                if (c.unit != null) rims.putIfAbsent(c.unit, 1);
            }
            case "safe" -> rims.remove(c.unit);
            case "clear" -> {
                if (c.unit == null) rims.clear();
                else rims.remove(c.unit);
            }
            case "ring" -> {
                boolean tighter = false;
                for (Map.Entry<Unit, Integer> e : rims.entrySet()) if (e.getValue() < Marked.TIGHT) {
                    e.setValue(e.getValue() + 1);
                    tighter = true;
                }
                String e = book.event("rim", "tight", null);
                if (tighter && e != null) add(c, c.at, book.alone(e), "the rim tightens");
            }
            case "hot" -> {
                String e = book.event("rim", "white", null);
                if (e != null && !great(seg.action(c.at)) && said.add(c.at + " " + e)) add(c, c.at, book.alone(e), "the rim goes white");
            }
            default -> { }
        }
    }

    /** Somebody who stands beside the band: he comes, strikes (heard so that his blow falls when his cue has it), goes. */
    private void guest(Cue c) {
        String e = book.event("guests", c.text, c.what);
        if (e == null || !said.add(c.at + " " + e)) return;
        int at = c.what.equals("strikes") && Forms.defaults().guest(c.text) != null ? c.at + c.lasts - Forms.defaults().guest(c.text).contact() : c.at;
        add(c, at, book.alone(e), "form " + c.text);
    }

    /** Whether this word is somebody who is beside the band in this segment, and heard himself. */
    private boolean stands(String word) {
        if (book.event("guests", word, "comes") == null) return false;
        for (Cue c : seg.cues) if (c.kind == Cue.Kind.GUEST && word.equals(c.text)) return true;
        return false;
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
        add(c, c.at + (kept == 1 ? CRACKS : BLAZES), book.die(role), "die " + role);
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
                if (pair || gold) add(c, gold ? over - SAYS + BLAZES : over, book.die(gold ? "twenty" : "pair"), gold ? "die twenty" : "die pair");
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
        Beat of = null;                                         // it is in the air from the moment its move is named
        for (Beat b : seg.beats) if (b.start <= c.at && c.at < b.end()) of = b;
        int since = Math.max(of == null ? 0 : of.start, fallen + DICE);                       // and no second one is up before the first is down
        SoundBook.Part air = book.die(of != null && c.at - since >= FAR ? "far" : "roll");
        SoundBook.Known k = air == null ? null : book.known(air.event());
        int from = k == null ? c.at : Math.max(since, c.at - k.go());
        fallen = c.at + (n - 1) * DICE;
        if (c.at - from >= HOP) add(c, from, new SoundBook.Part(air.event(), air.volume(), (float) Math.min(1.35, k.go() / (double) (c.at - from))), "die in the air");      // it is down as it lands, or it was never up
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
