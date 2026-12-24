package dev.fragment.rpg.stage;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Unit;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;

/**
 * What the tricks of the lands' creatures look like (Dec 22): {@code rpg/tricks.json} turned into the stage's cues. Two ways:
 *
 * <p>{@link #holds}: what stands while a trick's state holds: a door's planks, the mark on whom an Eye stares at, spores on a
 * row. It is read off the state each time and set against what stands already, so a thread that passes to another hero, a
 * creature that falls and a fight taken up in its middle all come out right; a state that is as it was gives no cue.
 *
 * <p>{@link #moment}: what is seen and heard once, as the rules tell of it: the thread snaps, the door breaks.
 *
 * <p>Plain: units and words in, cues out. {@link StagePlayer#tricked} calls it: with the blow an event answers, or in a beat of its own.
 * The page made from the same file is docs/design/enemies-stage.md.
 */
public final class Tricks {
    public static final String FILE = "rpg/tricks.json";

    /** A creature's state as the rules have it now: its trick and its slots, the move it shows and whom that is aimed at. What there is none of is null. */
    public record State(String trick, boolean on, int n, int left, String what, Unit who, String shows, Unit aim) { }

    /** Something the rules tell. word: the event's own; says: what stands over a body for a moment (foes.json over, filled in), or null. */
    public record Told(String event, Unit it, Unit other, int n, String word, String says) { }

    /** One line of the file: it does one thing (does), with one look, clip, sound or word (what). */
    record Line(String does, String what, String when, String only, String key, String on, String orElse, String from, String to, String where, String count,
                double hard, int at, int ms) { }

    /** One event's lines, those that come besides for one creature, and over whom its word stands. */
    record Moment(String over, List<Line> lines, Map<String, List<Line>> by) { }

    /** Something that stands: its line, whom it is on, how many there are, the far end of a line, the step of a colour or a size it is at. */
    private record Held(Line line, Unit on, int count, Unit to, String step) { }

    /** What a move's line looks like from the one who makes it to whom it hits, and how long it stays after the blow, ms. */
    record Shoot(String line, int ms) { }

    /**
     * A piece of a great move besides its blows: a prop of ours that lies on the ground, where (it: at the feet of whoever makes the move; rank,
     * side: in the middle of the rank, or of all, that it strikes), and when, ms from its first blow (less than nothing: before it).
     */
    public record Piece(String prop, String where, int at) { }

    private static final List<String> DOES = List.of("worn", "ground", "body", "line", "tint", "grow", "fly", "show", "stay", "sound", "clip", "move", "jolt", "number");
    private static final double NONE = Double.NaN;

    final Map<String, List<Line>> holds;
    final Map<String, Moment> moments;
    /** How a creature that joins comes in, by its name: seat, it is there in its own seat; runs, it runs in from behind its side. */
    final Map<String, String> comes;
    /** The steps of a colour or a size, by name: what each value of the state means ("heat": 1 is heat1). */
    final Map<String, Map<String, String>> steps = new LinkedHashMap<>();
    /** The moves that come out of the ground beneath whom they strike. */
    final List<String> erupts = new ArrayList<>();
    /** The moves that are a line between two bodies as they land. */
    final Map<String, Shoot> shoots = new LinkedHashMap<>();
    /** The great moves of the big ones, and what each brings besides its blows. */
    final Map<String, List<Piece>> great = new LinkedHashMap<>();
    private final Clips clips;
    private final Map<Unit, Map<String, Held>> standing = new IdentityHashMap<>();
    /** A number for each creature, for the keys of what it lays. */
    private final Map<Unit, Integer> numbers = new IdentityHashMap<>();

    private Tricks(Map<String, List<Line>> holds, Map<String, Moment> moments, Map<String, String> comes, Clips clips) {
        this.holds = holds;
        this.moments = moments;
        this.comes = comes;
        this.clips = clips;
    }

    // ---- the file

    /** The file, with nothing standing: one for each fight. */
    public static Tricks load() {
        try (InputStream in = Tricks.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            Map<String, List<Line>> holds = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("holds").entrySet()) holds.put(e.getKey(), lines(e.getValue(), e.getKey()));
            Map<String, Moment> moments = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("moments").entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject();
                Map<String, List<Line>> by = new LinkedHashMap<>();
                if (o.has("by")) for (Map.Entry<String, JsonElement> b : o.getAsJsonObject("by").entrySet()) by.put(b.getKey(), lines(b.getValue(), e.getKey()));
                moments.put(e.getKey(), new Moment(str(o, "over", "it"), lines(o.get("do"), e.getKey()), by));
            }
            Map<String, String> comes = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("comes").entrySet()) comes.put(e.getKey(), e.getValue().getAsString());
            Tricks t = new Tricks(holds, moments, comes, Clips.defaults());
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("steps").entrySet()) {
                Map<String, String> of = new LinkedHashMap<>();
                for (Map.Entry<String, JsonElement> x : e.getValue().getAsJsonObject().entrySet()) of.put(x.getKey(), x.getValue().getAsString());
                t.steps.put(e.getKey(), of);
            }
            for (JsonElement e : root.getAsJsonArray("erupts")) t.erupts.add(e.getAsString());
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("shoots").entrySet()) {
                JsonObject x = e.getValue().getAsJsonObject();
                t.shoots.put(e.getKey(), new Shoot(x.get("line").getAsString(), x.get("ms").getAsInt()));
            }
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("great").entrySet()) {
                List<Piece> of = new ArrayList<>();
                for (JsonElement x : e.getValue().getAsJsonArray()) {
                    JsonObject o = x.getAsJsonObject();
                    of.add(new Piece(o.get("prop").getAsString(), str(o, "where", "it"), Json.whole(o, "at", 0)));
                }
                t.great.put(e.getKey(), List.copyOf(of));
            }
            return t;
        } catch (IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
    }

    private static List<Line> lines(JsonElement all, String of) {
        List<Line> out = new ArrayList<>();
        for (JsonElement x : all.getAsJsonArray()) {
            JsonObject o = x.getAsJsonObject();
            String does = DOES.stream().filter(o::has).findFirst().orElseThrow(() -> new IllegalStateException(FILE + ", " + of + ": a line that does nothing: " + o));
            boolean jolt = does.equals("jolt");
            out.add(new Line(does, jolt ? null : o.get(does).getAsString(), str(o, "when", null), str(o, "if", null), str(o, "key", null), str(o, "on", "it"),
                    str(o, "else", null), str(o, "from", "it"), str(o, "to", null), str(o, "where", null), str(o, does.equals("fly") ? "n" : "count", "1"),
                    jolt ? o.get(does).getAsDouble() : NONE, Json.whole(o, "at", 0), Json.whole(o, "ms", 0)));
        }
        return List.copyOf(out);
    }

    private static String str(JsonObject o, String key, String def) {
        return o.has(key) ? o.get(key).getAsString() : def;
    }

    /** Whether whoever makes this move goes under the ground to whom it strikes, and breaks out there. */
    public boolean erupts(String move) {
        return erupts.contains(move);
    }

    /** How this one comes in: seat, runs; null: from the place of whoever brought it. */
    public String comes(Unit u) {
        return comes.get(u.name);
    }

    // ---- what stands

    /** The cues that bring what stands of a creature's trick to its state now (null: it has none, or has left the fight). */
    public List<Cue> holds(Unit it, State s, List<Unit> party, List<Unit> foes, int at) {
        Map<String, Held> now = new LinkedHashMap<>();
        if (s != null && s.trick != null && it.hp > 0) {
            for (Line l : holds.getOrDefault(s.trick, List.of())) {
                if (!when(l.when, s)) continue;
                List<Unit> on = whom(l.on, it, null, s, s.what, party, foes);
                if (on.isEmpty() && l.orElse != null) on = whom(l.orElse, it, null, s, s.what, party, foes);
                Unit to = l.to == null ? null : one(whom(l.to, it, null, s, s.what, party, foes));
                if (l.to != null && to == null) continue;
                int count = l.count.equals("n") ? s.n : l.count.equals("left") ? s.left : l.count.equals("what") ? 0 : Integer.parseInt(l.count);
                String step = l.does.equals("tint") || l.does.equals("grow") ? steps.get(l.what).get(l.count.equals("what") ? s.what : String.valueOf(count)) : null;
                if (step == null && (l.does.equals("tint") || l.does.equals("grow"))) continue;         // its own colour, its own size
                for (Unit u : l.does.equals("worn") ? on : on.subList(0, Math.min(1, on.size()))) now.put(l.does.equals("worn") ? l.key + "@" + number(u) : l.does + l.key, new Held(l, u, count, to, step));
            }
        }
        Map<String, Held> was = standing.getOrDefault(it, Map.of());
        List<Cue> out = new ArrayList<>();
        for (Map.Entry<String, Held> e : was.entrySet()) if (!now.containsKey(e.getKey())) gone(out, it, e.getValue(), at);
        for (Map.Entry<String, Held> e : now.entrySet()) {
            Held h = e.getValue(), old = was.get(e.getKey());
            if (old == null || h.line.does.equals("ground") && moved(old, h) || h.line.does.equals("line") && old.to != h.to || !Objects.equals(old.step, h.step)) come(out, it, h, at);
            else if (h.line.does.equals("worn") && old.count != h.count) out.add(Cue.count(at, h.on, key(it, h.line), h.count));
        }
        if (now.isEmpty()) standing.remove(it);
        else standing.put(it, now);
        return out;
    }

    /** Whether what lies on the ground is to lie somewhere else now: under a row it stays where it is, whoever of the row still stands. */
    private static boolean moved(Held old, Held now) {
        return old.to != now.to || (now.line.on.equals("row") ? old.on.rank != now.on.rank : old.on != now.on);
    }

    private void come(List<Cue> out, Unit it, Held h, int at) {
        switch (h.line.does) {
            case "worn" -> out.add(Cue.worn(at, h.on, key(it, h.line), h.line.what, h.count));
            case "ground" -> out.add(Cue.lay(at, key(it, h.line), h.line.what, h.line.where, h.on, h.to, 0));
            case "body" -> out.add(move(at, h.line.what, h.on, null, UNDER_MS));
            case "line" -> out.add(Cue.link(at, key(it, h.line), h.line.what, h.on, h.to));
            case "tint" -> out.add(Cue.body(at, "tint", h.on, key(it, h.line), h.step, NONE, 0));
            case "grow" -> out.add(Cue.body(at, "grow", h.on, key(it, h.line), null, Double.parseDouble(h.step), 400));
            default -> throw new IllegalStateException(FILE + ": " + h.line.does + " does not stand");
        }
    }

    private void gone(List<Cue> out, Unit it, Held h, int at) {
        switch (h.line.does) {
            case "worn" -> out.add(Cue.worn(at, h.on, key(it, h.line), null, 0));          // off a fallen body too: it may be stood up again
            case "ground" -> out.add(Cue.rows(at, key(it, h.line), 0));
            case "line" -> out.add(Cue.link(at, key(it, h.line), null, h.on, h.to));
            case "tint", "grow" -> out.add(Cue.body(at, "off", h.on, key(it, h.line), null, NONE, 300));
            default -> {
                if (h.on.hp > 0) out.add(move(at, "up", h.on, null, UNDER_MS));
            }
        }
    }

    /** How long a body takes to go into the ground, or to come out of it, ms. */
    static final int UNDER_MS = 260;

    private static boolean when(String when, State s) {
        if (when == null) return true;
        return switch (when) {
            case "on" -> s.on;
            case "off" -> !s.on;
            case "who" -> s.who != null && s.who.hp > 0;
            case "left" -> s.left > 0;
            case "n" -> s.n > 0;
            case "what" -> s.what != null;
            default -> when.startsWith("shows ") && when.substring(6).equals(s.shows) || when.startsWith("what ") && when.substring(5).equals(s.what);
        };
    }

    // ---- what happens once

    /** The cues of something the rules told, from a moment on; none for an event the file does not have. */
    public List<Cue> moment(Told t, List<Unit> party, List<Unit> foes, int at) {
        Moment m = moments.get(t.event.toLowerCase(Locale.ROOT).replace('_', ' '));
        if (m == null) return List.of();
        List<Cue> out = new ArrayList<>();
        boolean number = false;
        List<Line> lines = new ArrayList<>(m.lines);
        lines.addAll(m.by.getOrDefault(t.it.name, List.of()));
        for (Line l : lines) {
            if (l.only != null && (t.word == null || !t.word.contains(l.only))) continue;
            number |= l.does.equals("number");
            play(out, l, t, party, foes, at + l.at);
        }
        Unit over = one(whom(m.over, t.it, t.other, null, row(t), party, foes));
        if (!number && over != null && t.says != null && !t.says.isEmpty()) {       // a number says itself
            out.add(new Cue(at, Cue.Kind.NUMBER, "word", over, null, 0, NONE, NONE, null, null, t.says));
        }
        return out;
    }

    private void play(List<Cue> out, Line l, Told t, List<Unit> party, List<Unit> foes, int at) {
        List<Unit> on = whom(l.on, t.it, t.other, null, row(t), party, foes);
        Unit u = one(on);
        switch (l.does) {
            case "sound" -> out.add(new Cue(at, Cue.Kind.SOUND, "trick", null, null, 0, NONE, NONE, null, l.what));
            case "jolt" -> out.add(new Cue(at, Cue.Kind.CAMERA, "jolt", u, null, l.ms > 0 ? l.ms : JOLT_MS, NONE, l.hard, null, null));
            case "fly" -> {
                int count = l.count.equals("n") ? Math.max(1, t.n) : Integer.parseInt(l.count);
                for (Unit a : whom(l.from, t.it, t.other, null, row(t), party, foes)) {
                    for (Unit b : whom(l.to, t.it, t.other, null, row(t), party, foes)) if (a != b) out.add(Cue.fly(at, l.what, a, b, count, l.ms));
                }
            }
            case "ground" -> {
                if (u != null) out.add(Cue.lay(at, key(t.it, l), l.what, l.where, u, null, 0));
            }
            case "line" -> {                                    // it is there for a moment, and gone
                Unit a = one(whom(l.from, t.it, t.other, null, row(t), party, foes)), b = one(whom(l.to, t.it, t.other, null, row(t), party, foes));
                if (a != null && b != null && a != b) line(out, at, at + l.ms, l.what, a, b);
            }
            case "stay" -> {
                for (Unit x : on) out.add(new Cue(at, Cue.Kind.EFFECT, "stay-unit", x, null, 0, NONE, NONE, l.what, null));
            }
            case "show" -> {
                for (Unit x : on) out.add(new Cue(at, Cue.Kind.EFFECT, "land", x, null, 0, NONE, NONE, null, l.what));
            }
            case "clip" -> {
                Clips.Clip c = u == null ? null : clips.of(u, l.what, null, 0);
                if (c != null) out.add(new Cue(at, Cue.Kind.CLIP, l.what, u, null, 0, NONE, NONE, c.name(), null));
            }
            case "number" -> {
                if (u != null) out.add(new Cue(at, Cue.Kind.NUMBER, l.what, u, null, 0, NONE, t.n, null, null));
            }
            case "move" -> {
                if (u == null) return;
                if (l.what.equals("leave")) out.add(new Cue(at, Cue.Kind.PLATE, "hide", u, null, 0, NONE, NONE, null, null));
                out.add(move(at, l.what, u, l.to == null ? null : one(whom(l.to, t.it, t.other, null, row(t), party, foes)), l.ms));
            }
            default -> throw new IllegalStateException(FILE + ": " + l.does + " is no moment");
        }
    }

    private void line(List<Cue> out, int from, int to, String look, Unit a, Unit b) {
        String key = look + " " + number(a) + ">" + number(b);
        out.add(Cue.link(from, key, look, a, b));
        out.add(Cue.link(to, key, null, a, b));
    }

    /** A move that is a line between two bodies as it lands (a tongue, a ray): from as it sets out till a little after the blow; nothing for any other. */
    public List<Cue> shoots(String move, Unit from, List<Unit> to, int sets, int lands) {
        Shoot s = shoots.get(move);
        if (s == null) return List.of();
        List<Cue> out = new ArrayList<>();
        for (Unit u : to) if (u != from) line(out, sets, lands + s.ms, s.line, from, u);
        return out;
    }

    /** The great moves, and what each brings besides its blows. */
    public Map<String, List<Piece>> great() {
        return Collections.unmodifiableMap(great);
    }

    /**
     * What a great move brings besides its blows: it gathers at whoever makes it, and something is left among those it struck. winds: when it
     * begins to wind up, before which nothing of it is seen; lands: its first blow. Nothing for any other move.
     */
    public List<Cue> great(String move, Unit from, List<Unit> to, int winds, int lands) {
        List<Cue> out = new ArrayList<>();
        for (Piece p : great.getOrDefault(move, List.of())) {
            Unit at = p.where.equals("it") ? from : to.isEmpty() ? null : to.get(0);
            if (at != null) out.add(new Cue(Math.max(winds, lands + p.at), Cue.Kind.EFFECT, "scene", at, null, 0, NONE, NONE, null, p.prop, p.where));
        }
        return out;
    }

    /** The row an event means: the one it names, else the one its creature has something on. */
    private String row(Told t) {
        if (t.word != null) return t.word;
        for (Held h : standing.getOrDefault(t.it, Map.of()).values()) if (h.line.on.equals("row")) return h.on.rank.word;
        return null;
    }

    /** How long a jolt swings when its line does not say, ms: four ticks. */
    static final int JOLT_MS = 133;

    private static Cue move(int at, String what, Unit u, Unit other, int ms) {
        return new Cue(at, Cue.Kind.MOVE, what, u, other, ms, NONE, NONE, null, null);
    }

    // ---- whom, and under which key

    /** Whom a word of the file means: only those who stand, but for the event's own two. row: the heroes of that row. */
    private static List<Unit> whom(String word, Unit it, Unit other, State s, String row, List<Unit> party, List<Unit> foes) {
        return switch (word) {
            case "it" -> List.of(it);
            case "other" -> other == null ? List.of() : List.of(other);
            case "who" -> s == null || s.who == null || s.who.hp <= 0 ? List.of() : List.of(s.who);
            case "aim" -> s == null || s.aim == null || s.aim.hp <= 0 ? List.of() : List.of(s.aim);
            case "mates" -> (it.side == Unit.PARTY ? party : foes).stream().filter(u -> u != it && u.hp > 0).toList();
            case "party" -> party.stream().filter(u -> u.hp > 0).toList();
            case "row" -> party.stream().filter(u -> u.hp > 0 && u.rank.word.equals(row)).toList();
            default -> throw new IllegalStateException(FILE + ": whom is " + word);
        };
    }

    private static Unit one(List<Unit> units) {
        return units.isEmpty() ? null : units.get(0);
    }

    private int number(Unit u) {
        return numbers.computeIfAbsent(u, x -> numbers.size());
    }

    /** Two creatures of a kind lay the same look: each under a key of its own. */
    private String key(Unit it, Line l) {
        return Objects.requireNonNull(l.key, l.what) + "/" + number(it);
    }
}
