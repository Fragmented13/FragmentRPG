package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.Unit;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * The evolutions on film (Dec 22; /rpg check 26): a short scene for each, cast at bodies that stand there for it and followed
 * for as long as something comes of it, in the cues it was told in. A fight would show the same, but by chance and after minutes;
 * these are the scenes of the rules' own checks that show most of a form, so all 92 are over in about ten minutes. rpg/takes.json
 * is written by TakesTest, which also holds it to what the forms show now.
 *
 * <p>The hero whose form it is stands first in its band and is the player's own character.
 */
public final class Takes {
    private static final String FILE = "rpg/takes.json";
    /** The tricks of the lands' creatures on film (/rpg check 21 foes): the same, from scenes of our own (FoeTakesTest writes it). */
    public static final String FOES = "rpg/foe_takes.json";

    /** How long what is left of a form is looked at before the next one, ms. */
    static final int REST = 1000;

    /** One step of a scene: a cast, a blow of an enemy, the start of a turn. */
    private record Step(int ms, JsonArray beats, JsonArray cues) { }

    /**
     * One form's scene.
     *
     * @param of    the spell it grew from
     * @param tells what it looks like, in a sentence (rpg/forms.json)
     * @param party the classes of the band, the caster first
     * @param foes  a letter for each enemy: f stands in front, b behind
     * @param hp    health as it begins, and the most, of each: the band, then the enemies
     * @param names who the enemies are, by the rules' names; null: Trork Warriors all
     * @param later how many of them, the last ones, are not there as it begins: they come in with it
     */
    public record Take(String form, String cls, String of, String tells, String scene, List<String> party, String foes, int[][] hp, List<Step> steps, List<String> names, int later) {
        /** What plays, one step after another, for these bodies, and a moment at the end to look at what is left. calm: without the shaking and the dark. */
        public List<Segment> segments(List<Unit> party, List<Unit> foes, boolean calm) {
            if (party.size() != this.party.size() || foes.size() != this.foes.length()) throw new IllegalArgumentException(form + " is for " + this.party + " against " + this.foes);
            List<Unit> all = new ArrayList<>(party);
            all.addAll(foes);
            List<Segment> out = new ArrayList<>();
            for (Step s : steps) {
                List<Cue> cues = new ArrayList<>();
                List<Beat> beats = new ArrayList<>();
                for (JsonElement x : s.cues) {
                    Cue c = cue(x.getAsJsonArray(), all);
                    if (!calm || !(c.kind == Cue.Kind.CAMERA && c.what.equals("jolt") || c.kind == Cue.Kind.SKY && c.what.equals("beat"))) cues.add(c);
                }
                for (JsonElement b : s.beats) beats.add(beat(b.getAsJsonArray(), all));
                out.add(new Segment(cues, beats, s.ms));
            }
            out.add(new Segment(List.of(), List.of(), REST));
            return out;
        }

        /** How long all of it is, ms. */
        public int ms() {
            int n = 0;
            for (Step s : steps) n += s.ms;
            return n;
        }
    }

    private final List<Take> all;

    private Takes(List<Take> all) {
        this.all = List.copyOf(all);
    }

    public static Takes load() {
        return load(FILE);
    }

    public static Takes load(String file) {
        try (InputStream in = Takes.class.getClassLoader().getResourceAsStream(file)) {
            if (in == null) throw new IllegalStateException(file + " is not in the jar");
            return parse(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (IOException e) {
            throw new IllegalStateException("cannot read " + file, e);
        }
    }

    static Takes parse(JsonObject root) {
        List<Take> out = new ArrayList<>();
        for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("takes").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            List<String> party = new ArrayList<>();
            for (JsonElement p : o.getAsJsonArray("party")) party.add(p.getAsString());
            JsonArray h = o.getAsJsonArray("hp");
            int[][] hp = new int[h.size()][];
            for (int i = 0; i < hp.length; i++) hp[i] = new int[]{h.get(i).getAsJsonArray().get(0).getAsInt(), h.get(i).getAsJsonArray().get(1).getAsInt()};
            List<Step> steps = new ArrayList<>();
            for (JsonElement s : o.getAsJsonArray("steps")) {
                JsonObject x = s.getAsJsonObject();
                steps.add(new Step(x.get("ms").getAsInt(), x.getAsJsonArray("beats"), x.getAsJsonArray("cues")));
            }
            List<String> names = o.has("names") ? new ArrayList<>() : null;
            if (names != null) for (JsonElement n : o.getAsJsonArray("names")) names.add(n.getAsString());
            out.add(new Take(e.getKey(), o.get("cls").getAsString(), o.get("of").getAsString(), o.get("tells").getAsString(), o.get("scene").getAsString(), party, o.get("foes").getAsString(), hp, steps, names, o.has("later") ? o.get("later").getAsInt() : 0));
        }
        return new Takes(out);
    }

    /** Every take, class by class, a spell's three together. */
    public List<Take> all() {
        return all;
    }

    /** What these words ask for: a form, a spell (its three), a class (its spells) or "all"; nothing if they name none of these. */
    public List<Take> find(String words) {
        String w = words.trim().toLowerCase(Locale.ROOT);
        if (w.equals("all")) return all;
        List<Take> out = new ArrayList<>();
        for (Take t : all) if (t.form.equalsIgnoreCase(w)) out.add(t);
        if (out.isEmpty()) for (Take t : all) if (t.of.equalsIgnoreCase(w) || t.cls.equalsIgnoreCase(w)) out.add(t);
        return out;
    }

    // ---- how a cue and a beat stand in the file

    /** at, "KIND what", whose, the second body, how long, from, to, text, asset, word: a body by its place among all (the band first), what is not there null, nothing written after the last that is. */
    static JsonArray write(Cue c, List<Unit> all) {
        JsonArray a = new JsonArray();
        a.add(c.at);
        a.add(c.kind + " " + c.what);
        a.add(c.unit == null ? null : all.indexOf(c.unit));
        a.add(c.other == null ? null : all.indexOf(c.other));
        a.add(c.lasts == 0 ? null : c.lasts);
        number(a, c.from);
        number(a, c.to);
        a.add(c.text);
        a.add(c.asset);
        a.add(c.word);
        return trimmed(a);
    }

    private static Cue cue(JsonArray a, List<Unit> all) {
        String[] what = text(a, 1).split(" ", 2);
        return new Cue(a.get(0).getAsInt(), Cue.Kind.valueOf(what[0]), what[1], unit(a, 2, all), unit(a, 3, all), at(a, 4) == null ? 0 : at(a, 4).getAsInt(), number(a, 5), number(a, 6), text(a, 7), text(a, 8), text(a, 9));
    }

    /** name, whose, the move, when it starts, how long it is, when it settles. */
    static JsonArray write(Beat b, List<Unit> all) {
        JsonArray a = new JsonArray();
        a.add(b.name);
        a.add(b.unit == null ? null : all.indexOf(b.unit));
        a.add(b.move);
        a.add(b.start);
        a.add(b.length);
        a.add(b.settleAt);
        return a;
    }

    private static Beat beat(JsonArray a, List<Unit> all) {
        return new Beat(text(a, 0), unit(a, 1, all), text(a, 2), a.get(3).getAsInt(), a.get(4).getAsInt(), a.get(5).getAsInt());
    }

    private static JsonArray trimmed(JsonArray a) {
        while (a.size() > 0 && a.get(a.size() - 1).isJsonNull()) a.remove(a.size() - 1);
        return a;
    }

    /** Whole numbers without a point: the file is long. */
    private static void number(JsonArray a, double n) {
        if (Double.isNaN(n)) a.add(JsonNull.INSTANCE);
        else if (n == Math.rint(n) && Math.abs(n) < 1e9) a.add((long) n);
        else a.add(Math.round(n * 1000) / 1000.0);
    }

    private static JsonElement at(JsonArray a, int i) {
        return i < a.size() && !a.get(i).isJsonNull() ? a.get(i) : null;
    }

    private static double number(JsonArray a, int i) {
        return at(a, i) == null ? Double.NaN : at(a, i).getAsDouble();
    }

    private static String text(JsonArray a, int i) {
        return at(a, i) == null ? null : at(a, i).getAsString();
    }

    private static Unit unit(JsonArray a, int i, List<Unit> all) {
        return at(a, i) == null ? null : all.get(at(a, i).getAsInt());
    }
}
