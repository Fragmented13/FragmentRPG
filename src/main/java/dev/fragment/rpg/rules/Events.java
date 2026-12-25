package dev.fragment.rpg.rules;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

/**
 * The events a journey meets (rpg/events.json: the "road" list of rules/content/events.json, which the model reads too). An
 * event is a speaker, two short lines and two or three answers, one with no roll. A check is a d20 + BONUS against its DC, or
 * against the other side's roll; who fits (a class, a style, an ally by name, or any) rolls two and keeps the higher. Its
 * outcomes are {@link Word}s. {@link #errors} says everything in a file the journey cannot play.
 */
public final class Events {
    public static final String FILE = "rpg/events.json";
    /** The outcomes by degree, in {@link Dice}'s order. */
    public static final List<String> DEGREES = List.of("miss", "graze", "hit", "crit");
    /** The longest line of an event's text. And in all (Angel, Dec 25: too many words): what an event or a place says, an answer, what a place asks next. */
    public static final int LINE = 48, SAID = 70, ANSWER = 22, ASK = 28;
    private static final List<String> CLASSES = List.of("Tank", "Warrior", "Mage", "Healer", "Ranger", "Skald");

    public record Event(String id, String name, String speaker, List<String> text, List<Answer> answers) { }

    /** pay: paid when it is taken; hold: must be held; does: what a sure answer does; outcomes: a check's, by degree. */
    public record Answer(String id, String text, Map<String, Integer> pay, Map<String, Integer> hold, List<Word> does, Check check, List<List<Word>> outcomes) { }

    public record Check(boolean opposed, int dc, List<String> fits) { }

    public final Map<String, Event> all = new LinkedHashMap<>();

    private static Events book;

    public static synchronized Events defaults() {
        if (book == null) book = new Events(RoadBook.json(FILE));
        return book;
    }

    public Events(JsonObject o) {
        for (JsonObject e : RoadBook.objects(o, "events")) {
            List<Answer> answers = new ArrayList<>();
            for (JsonObject a : RoadBook.objects(e, "answers")) {
                Check c = null;
                List<List<Word>> outcomes = new ArrayList<>();
                if (Json.has(a, "check")) {
                    JsonObject x = a.getAsJsonObject("check");
                    c = new Check(Json.flag(x, "opposed", false), Json.whole(x, "dc", 0), RoadBook.strings(x, "fits"));
                    for (String g : DEGREES) outcomes.add(Word.list(a.getAsJsonArray(g)));
                }
                answers.add(new Answer(Json.str(a, "id", null), Json.str(a, "text", ""), costs(a, "pay"), costs(a, "hold"),
                        c == null ? Word.list(a.getAsJsonArray("do")) : List.of(), c, List.copyOf(outcomes)));
            }
            Event ev = new Event(Json.str(e, "id", null), Json.str(e, "name", ""), Json.str(e, "speaker", ""), RoadBook.strings(e, "text"), List.copyOf(answers));
            all.put(ev.id(), ev);
        }
    }

    private static Map<String, Integer> costs(JsonObject a, String key) {
        Map<String, Integer> out = new LinkedHashMap<>();
        if (Json.has(a, key)) for (Map.Entry<String, JsonElement> x : a.getAsJsonObject(key).entrySet()) out.put(x.getKey(), Json.whole(x.getValue(), key));
        return out;
    }

    public Event event(String id) {
        Event e = all.get(id);
        if (e == null) throw new IllegalArgumentException("no event is named " + id);
        return e;
    }

    /** Does this member fit a check: by its class, its style or its ally kind, never a stat; "any" fits everyone. */
    public static boolean fits(Unit u, List<String> fits) {
        return fits.contains("any") || fits.contains(u.name) || u.style != null && fits.contains(u.style.word);
    }

    /**
     * Everything in an events file the journey cannot play (the model's event_errors): an unknown word or field, a creature, a
     * status, a fit; an event without two or three answers, or without one that has no roll; a check without its four outcomes
     * or whose miss costs nothing; a line too long for a phone; a class that fits fewer than three events.
     */
    public static List<String> errors(JsonObject o, RulesData data) {
        List<String> err = new ArrayList<>();
        Set<String> known = new HashSet<>(CLASSES), creatures = new HashSet<>(), ids = new HashSet<>();
        known.add("any");
        for (UnitDef d : data.allies()) known.add(d.name);
        for (UnitDef.Style s : UnitDef.Style.values()) known.add(s.word);
        for (UnitDef d : data.enemies()) creatures.add(d.name);
        Map<String, Integer> fit = new TreeMap<>();
        for (JsonObject e : RoadBook.objects(o, "events")) {
            String at = Json.str(e, "id", null);
            if (at == null || !ids.add(at)) err.add("event '" + at + "': id");
            for (String x : List.of("name", "speaker")) if (Json.str(e, x, "").isEmpty()) err.add(at + ": " + x);
            List<String> text = RoadBook.strings(e, "text");
            boolean fine = text.size() == 1 || text.size() == 2;
            for (String t : text) fine &= !t.isEmpty() && t.length() <= LINE;
            if (!fine) err.add(at + ": text is one or two lines of at most " + LINE + " characters");
            else if (String.join(" ", text).length() > SAID) err.add(at + ": text is longer than " + SAID);
            List<JsonObject> ans = RoadBook.objects(e, "answers");
            if (ans.size() < 2 || ans.size() > 3) err.add(at + ": two or three answers");
            Set<String> aids = new HashSet<>(), mine = new HashSet<>();
            boolean sure = false;
            for (JsonObject a : ans) {
                sure |= !Json.has(a, "check");
                if (!aids.add(Json.str(a, "id", null))) err.add(at + ": answer ids");
                err.addAll(answer(at + "/" + Json.str(a, "id", null), a, known, creatures));
                if (Json.has(a, "check")) mine.addAll(RoadBook.strings(a.getAsJsonObject("check"), "fits"));
            }
            if (!sure) err.add(at + ": no answer without a roll");
            for (String f : mine) fit.merge(f, 1, Integer::sum);
        }
        if (!ids.isEmpty()) for (String c : CLASSES) if (fit.getOrDefault(c, 0) < 3) err.add(c + " fits " + fit.getOrDefault(c, 0) + " events (three at least)");
        return err;
    }

    private static List<String> answer(String at, JsonObject a, Set<String> known, Set<String> creatures) {
        List<String> err = new ArrayList<>();
        if (Json.str(a, "text", "").isEmpty() || Json.str(a, "text", "").length() > ANSWER) err.add(at + ": text is at most " + ANSWER + " characters");
        for (String x : List.of("pay", "hold")) {
            for (Map.Entry<String, Integer> c : costs(a, x).entrySet()) {
                if (!Set.of("gold", "food").contains(c.getKey()) || c.getValue() <= 0) err.add(at + ": " + x + " " + c.getKey());
            }
        }
        for (String x : a.keySet()) if (!Set.of("id", "text", "pay", "hold", "do", "check").contains(x) && !DEGREES.contains(x)) err.add(at + ": field " + x);
        if (!Json.has(a, "check")) {
            boolean outcome = false;
            for (String g : DEGREES) outcome |= a.has(g);
            if (outcome || !a.has("do")) err.add(at + ": an answer with no roll has do and no outcomes");
            else err.addAll(Word.errors(at, a.get("do"), creatures));
            return err;
        }
        JsonObject c = a.getAsJsonObject("check");
        if (Json.flag(c, "opposed", false) ? c.has("dc") : !c.has("dc") || Json.num(c, "dc", 0) < 5 || Json.num(c, "dc", 0) > 30) err.add(at + ": dc");
        for (String x : c.keySet()) if (!Set.of("dc", "opposed", "fits").contains(x)) err.add(at + ": check's field " + x);
        for (String f : RoadBook.strings(c, "fits")) if (!known.contains(f)) err.add(at + ": fits '" + f + "'");
        if (a.has("do")) err.add(at + ": a check has outcomes, not do");
        for (String g : DEGREES) {
            if (!a.has(g)) err.add(at + ": no " + g);
            else err.addAll(Word.errors(at + " " + g, a.get(g), creatures));
        }
        if (!a.has("miss") || a.getAsJsonArray("miss").isEmpty()) err.add(at + ": a miss must cost something");
        return err;
    }
}
