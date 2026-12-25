package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Skill;

import java.util.ArrayList;
import java.util.List;

/**
 * One row as a hero holds it: its card's or form's name, its moment, its faces, its conditions and what it does, with every
 * value at the step held.
 */
public final class Row {
    /** The card's, the form's or the trophy's name. */
    public final String src;
    /** Its own name among the rows, for what is counted by row ("once", "times", "nth"). */
    final String key;
    public final Words.When when;
    /** The faces it asks for: lo to hi, or a word (then lo and hi say nothing). */
    public final int lo, hi;
    final Words.Faces faces;
    final Cond cond;
    final List<Deed> deeds;

    /** What must hold beside the moment. A condition that is not asked is null, or false. */
    static final class Cond {
        /** The spells it is for; its reach: "spell", "arrow" or "blade". */
        final List<String> skill;
        final String reach;
        /** What the body wore before the blow, every one of them ({@link Harm#mask}); 0: not asked; any: an ill of any kind. */
        final int status;
        final boolean anyStatus;
        final Boolean big, alone, loneRank, noBack;
        /** The body shows a told blow; aims at the back; was at full health; is reached as a splash. */
        final boolean told, aims, full, splash;
        final String worn;
        final Double under;
        final Integer times, nth;
        final Words.Once once;
        final String same;
        /** Already hit by this cast; its Burn is the hero's; a wall of faces, a scar, a shield stood in the way; it missed. */
        final boolean hitBefore, mine, closed, scar, shieldTook, missed;
        final boolean goaded, guards, taunts, rider;
        /** (THINGS) It was the hero who felled it. */
        final boolean felled;
        /** Does it ask anything? */
        final boolean any;

        Cond(JsonObject o) {
            any = !o.isEmpty();
            skill = Json.has(o, "skill") ? Move.words(o.get("skill")) : null;
            reach = Json.str(o, "reach", null);
            List<String> st = Json.has(o, "tgt_status") ? Move.words(o.get("tgt_status")) : null;
            anyStatus = st != null && st.equals(List.of("any"));
            status = anyStatus || st == null ? 0 : Harm.mask(st);
            big = asked(o, "tgt_big");
            alone = asked(o, "alone");
            loneRank = asked(o, "lone_rank");
            noBack = asked(o, "no_back");
            told = Json.has(o, "tgt_told") && truth(o.get("tgt_told"));
            aims = Json.has(o, "tgt_aims");
            full = Json.has(o, "tgt_full");
            splash = Json.has(o, "splash");
            worn = Json.str(o, "worn", null);
            under = Json.has(o, "self_under") ? o.get("self_under").getAsDouble() : null;
            times = Json.has(o, "times") ? Integer.valueOf(Json.whole(o, "times", 0)) : null;
            nth = Json.has(o, "nth") ? Integer.valueOf(Json.whole(o, "nth", 0)) : null;
            once = Json.has(o, "once") ? Json.word(Words.Once.class, Json.str(o, "once", null), "once") : null;
            same = Json.str(o, "same", null);
            hitBefore = Json.has(o, "hit_before");
            mine = Json.has(o, "mine");
            closed = Json.has(o, "closed");
            scar = Json.has(o, "scar");
            shieldTook = Json.has(o, "shield_took");
            missed = Json.has(o, "missed");
            goaded = Json.has(o, "goaded");
            guards = Json.has(o, "guards") && truth(o.get("guards"));
            taunts = Json.has(o, "taunts") && truth(o.get("taunts"));
            rider = Json.has(o, "rider");
            felled = Json.has(o, "felled");
        }

        private static Boolean asked(JsonObject o, String key) {
            return Json.has(o, key) ? truth(o.get(key)) : null;
        }

        private static boolean truth(JsonElement v) {
            return v.getAsJsonPrimitive().isString() || Move.truth(v);
        }

        /** Does it ask about the body's own state, or who else stands ({@link Rows#now})? */
        boolean asksBody() {
            return big != null || told || aims || worn != null || loneRank != null;
        }
    }

    /** One verb with its words, at the step held. A number that is not given is null. */
    static final class Deed {
        final Words.Verb verb;
        final Words.Who who;
        final Double x;
        final Integer turns, n, max;
        /** What x is a share of ({@link Verbs#basis}). */
        final String of;
        /** The statuses; or one of the words "other", "one", "all". */
        final List<String> s;
        final boolean ward, graze, solo;
        /** (THINGS) An action out of turn has a quick one before it. */
        final boolean quick;
        final String at, skill;
        /** For a blow it calls: thrown into either rank; of this element. */
        final boolean thrown;
        final Skill.Element element;
        final List<String> cleanse;
        /** What it does to a mini-boss or a boss in its place (null: the same); and where it could not be done. */
        final List<Deed> big, alone;

        Deed(JsonObject o, int step) {
            verb = Json.word(Words.Verb.class, Json.str(o, "verb", null), "verb");
            who = Json.has(o, "who") ? Json.word(Words.Who.class, Json.str(o, "who", null), "who") : null;
            JsonElement v = at(o, "x", step);
            x = v == null ? null : v.getAsDouble();
            turns = whole(o, "turns", step);
            n = whole(o, "n", step);
            max = whole(o, "max", step);
            of = Json.str(o, "of", "blow");
            s = Json.has(o, "s") ? Move.words(o.get("s")) : null;
            ward = Json.has(o, "ward") && Move.truth(o.get("ward"));
            graze = Json.has(o, "graze") && Move.truth(o.get("graze"));
            solo = Json.has(o, "solo") && Move.truth(o.get("solo"));
            quick = Json.has(o, "quick") && Move.truth(o.get("quick"));
            at = Json.str(o, "at", null);
            skill = Json.str(o, "skill", null);
            thrown = "thrown".equals(Json.str(o, "reach", null));
            element = Json.has(o, "element") ? Json.word(Skill.Element.class, Json.str(o, "element", null), "element") : null;
            cleanse = Json.has(o, "cleanse") ? Move.words(o.get("cleanse")) : null;
            big = Json.has(o, "big") ? list(o, "big", step) : null;
            alone = Json.has(o, "alone") ? list(o, "alone", step) : List.of();
        }

        private static List<Deed> list(JsonObject o, String key, int step) {
            List<Deed> out = new ArrayList<>();
            for (JsonElement e : o.getAsJsonArray(key)) out.add(new Deed(e.getAsJsonObject(), step));
            return List.copyOf(out);
        }

        /** A value by step (a list) read at this one. */
        private static JsonElement at(JsonObject o, String key, int step) {
            if (!Json.has(o, key)) return null;
            JsonElement v = o.get(key);
            return v.isJsonArray() ? v.getAsJsonArray().get(step - 1) : v;
        }

        private static Integer whole(JsonObject o, String key, int step) {
            JsonElement v = at(o, key, step);
            return v == null ? null : Integer.valueOf(Json.whole(v, key));
        }

        int n(int otherwise) {
            return n != null ? n : otherwise;
        }

        int turns(int otherwise) {
            return turns != null ? turns : otherwise;
        }

        double x(double otherwise) {
            return x != null ? x : otherwise;
        }
    }

    private Row(String src, int index, JsonObject o, int step) {
        this.src = src;
        key = src + "#" + index;
        when = Json.word(Words.When.class, Json.str(o, "when", null), "when");
        JsonElement f = o.get("faces");
        faces = f != null && f.isJsonPrimitive() ? Json.word(Words.Faces.class, f.getAsString(), "faces") : null;
        lo = f != null && f.isJsonArray() ? f.getAsJsonArray().get(0).getAsInt() : 1;
        hi = f != null && f.isJsonArray() ? f.getAsJsonArray().get(1).getAsInt() : 20;
        cond = new Cond(Json.has(o, "if") ? o.getAsJsonObject("if") : new JsonObject());
        List<Deed> d = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("do")) d.add(new Deed(e.getAsJsonObject(), step));
        deeds = List.copyOf(d);
    }

    /** The rows a card or a form gives at this step ("from" and "to" say on which it has a row), in the file's order. */
    static List<Row> at(String src, List<JsonObject> rows, int step) {
        List<Row> out = new ArrayList<>();
        for (int i = 0; i < rows.size(); i++) {
            JsonObject r = rows.get(i);
            if (Json.whole(r, "from", 1) <= step && step <= Json.whole(r, "to", 99)) out.add(new Row(src, i, r, step));
        }
        return out;
    }

    /** What a row counts its "once" by: a word it shares with others, or itself. */
    String onceKey() {
        return cond.same != null ? "same:" + cond.same : key;
    }

    @Override
    public String toString() {
        return key;
    }
}
