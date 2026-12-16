package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The cards that paint and the evolutions (the review of Dec 16; docs/prompts.md "Growth as data"), as rpg/cards.json
 * has them: the exporter's copy of rules/content/cards.json, the one file the model (rules_d20.py) reads too. A card is
 * an upgrade with ranks or a knot that needs two others; an evolution changes one skill. Their numbers go through
 * {@link Param} ({@link #mods(Map)}), their rows through {@link Paint}.
 */
public final class Cards {
    public static final List<String> VERBS = List.of("more", "crit", "status", "tick", "end", "goad", "skip", "lose_action", "mend", "d4", "mana", "strike",
            "afterglow", "spread", "mark", "unmark", "turn_on_holder",     // C3, the rest of the pools
            "edge");                                                        // C6: Second Shaft
    /** A row's conditions (the model's IFS). */
    public static final List<String> IFS = List.of("skill", "reach", "element", "target", "tgt_status", "att_status", "tgt_kind", "afterglow", "once",
            "at", "tgt_marked", "covered", "tgt_aims", "follow", "tgt_quarry");     // the last three: the Ranger's (C6)
    public static final List<String> STATUSES = List.of("burn", "chill", "buffet", "stagger");
    public static final List<String> WHENS = List.of("any", "lands", "hit", "crit", "graze", "miss", "kill");
    /** The deeds an evolution may count; and "kills:<skill name>": enemies that skill killed in the hero's hand. */
    public static final List<String> DEEDS = List.of("chill_kills", "buffets", "undead_smites");

    /** One modifier of a card: its key, its op (add, mul, set) and one value a rank. */
    public record CardMod(String key, Mod.Op op, double[] values) { }

    /** One verb of a row: its name, x (one value, or one a rank), statuses, turns, who, of. */
    public record Verb(String verb, double[] x, List<String> s, int turns, String who, String of) {
        /** x at a rank: one value a rank, or the one value. */
        public double x(int rank) {
            return x.length == 1 ? x[0] : x[rank - 1];
        }
    }

    /**
     * A paint row: who rolls (own, foe_any), from which rank, the faces (one pair, or one a rank), when, the conditions,
     * the verbs.
     */
    public record Row(String on, int from, int[][] faces, String when, List<String> skill, String reach, String element,
                      String target, List<String> tgtStatus, List<String> attStatus, String tgtKind, Boolean afterglow,
                      String once, List<Verb> verbs, String at, boolean tgtMarked, boolean covered, String tgtAims, boolean follow,
                      boolean tgtQuarry) {
        public int lo(int rank) {
            return faces.length == 1 ? faces[0][0] : faces[rank - 1][0];
        }

        public int hi(int rank) {
            return faces.length == 1 ? faces[0][1] : faces[rank - 1][1];
        }

        public boolean has(String verb) {
            for (Verb v : verbs) if (v.verb.equals(verb)) return true;
            return false;
        }

        /** A row whose verbs include more or crit: read before a blow's damage. */
        public boolean pre() {
            return has("more") || has("crit");
        }
    }

    /** A card: an upgrade with ranks (up) or a knot that needs others (one rank). */
    public record Card(String id, String cls, String kind, String tag, int cap, double w, List<String> needs, List<String> text,
                       List<CardMod> mods, List<Row> paints) {
        public boolean knot() {
            return kind.equals("knot");
        }
    }

    /** An evolution: a class's skill that becomes another once the needed cards and its deed are there. */
    public record Evo(String id, String cls, String base, Map<String, Integer> needs, String deedCount, int deedAt, String deedText,
                      JsonObject fields, List<Row> paints, List<String> text) { }

    public final Map<String, Card> cards;
    public final Map<String, Evo> evos;

    private Cards(Map<String, Card> cards, Map<String, Evo> evos) {
        this.cards = Collections.unmodifiableMap(cards);
        this.evos = Collections.unmodifiableMap(evos);
    }

    private static Cards defaults;

    /** The jar's rpg/cards.json, read once. */
    public static synchronized Cards defaults() {
        if (defaults == null) {
            InputStream in = Cards.class.getClassLoader().getResourceAsStream("rpg/cards.json");
            if (in == null) throw new IllegalStateException("rpg/cards.json is not in the jar");
            try (Reader r = new InputStreamReader(in, StandardCharsets.UTF_8)) {
                defaults = read(JsonParser.parseReader(r).getAsJsonObject(), RulesData.defaults());
            } catch (java.io.IOException e) {
                throw new IllegalStateException(e);
            }
        }
        return defaults;
    }

    public Card card(String id) {
        Card c = cards.get(id);
        if (c == null) throw new IllegalArgumentException("no card is named \"" + id + "\"");
        return c;
    }

    public Evo evo(String id) {
        Evo e = evos.get(id);
        if (e == null) throw new IllegalArgumentException("no evolution is named \"" + id + "\"");
        return e;
    }

    /**
     * The modifiers a hero's cards put on it, card by card in the order taken, one value a rank: the model's card_mods.
     */
    public List<Mod> mods(Map<String, Integer> held) {
        List<Mod> out = new ArrayList<>();
        for (Map.Entry<String, Integer> e : held.entrySet()) {
            for (CardMod m : card(e.getKey()).mods) out.add(new Mod(m.key, m.op, m.values[e.getValue() - 1]));
        }
        return out;
    }

    // ================================================================================= reading the file

    /** The file read and checked as the model's card_errors checks it: a name it does not know refuses the file. */
    public static Cards read(JsonObject o, RulesData data) {
        Map<String, Card> cards = new LinkedHashMap<>();
        Map<String, Evo> evos = new LinkedHashMap<>();
        for (JsonElement e : o.getAsJsonArray("cards")) {
            JsonObject c = e.getAsJsonObject();
            String id = Json.str(c, "id", null), what = "card " + id;
            int cap = Json.whole(c, "cap", 1);
            List<CardMod> mods = new ArrayList<>();
            for (JsonElement me : c.getAsJsonArray("mods")) {
                JsonObject m = me.getAsJsonObject();
                String key = Json.str(m, "key", null);
                if (!keyOk(key, data)) throw new IllegalArgumentException(what + ": key " + key);
                Mod.Op op = null;
                double[] values = null;
                for (Mod.Op x : Mod.Op.values()) {
                    String word = x.name().toLowerCase(java.util.Locale.ROOT);
                    if (Json.has(m, word)) {
                        if (op != null) throw new IllegalArgumentException(what + ": " + key + " has two ops");
                        op = x;
                        JsonArray a = m.getAsJsonArray(word);
                        values = new double[a.size()];
                        for (int i = 0; i < values.length; i++) values[i] = a.get(i).getAsDouble();
                    }
                }
                if (op == null || values.length != cap) throw new IllegalArgumentException(what + ": " + key + " needs one of add, mul, set with one value a rank");
                mods.add(new CardMod(key, op, values));
            }
            String cls = Json.str(c, "cls", null), kind = Json.str(c, "kind", null);
            if (!List.of("up", "knot").contains(kind)) throw new IllegalArgumentException(what + ": kind " + kind);
            data.hero(cls);
            cards.put(id, new Card(id, cls, kind, Json.str(c, "tag", null), cap, Json.num(c, "w", 1.0), strings(c, "needs"),
                    strings(c, "text"), List.copyOf(mods), rows(c.getAsJsonArray("paints"), what, data)));
        }
        for (Card c : cards.values()) for (String n : c.needs) if (!cards.containsKey(n)) throw new IllegalArgumentException(c.id + ": needs " + n);
        for (JsonElement e : o.getAsJsonArray("evolutions")) {
            JsonObject v = e.getAsJsonObject();
            String id = Json.str(v, "id", null), what = "evolution " + id;
            Map<String, Integer> needs = new LinkedHashMap<>();
            if (Json.has(v, "needs")) for (Map.Entry<String, JsonElement> n : v.getAsJsonObject("needs").entrySet()) {
                if (!cards.containsKey(n.getKey())) throw new IllegalArgumentException(what + ": needs " + n.getKey());
                needs.put(n.getKey(), n.getValue().getAsInt());
            }
            String count = null, text = null;
            int at = 0;
            if (Json.has(v, "deed")) {
                JsonObject d = v.getAsJsonObject("deed");
                count = Json.str(d, "count", null);
                if (!DEEDS.contains(count) && !(count != null && count.startsWith("kills:") && data.has(count.substring("kills:".length())))) {
                    throw new IllegalArgumentException(what + ": deed " + count);
                }
                at = Json.whole(d, "at", 0);
                text = Json.str(d, "text", null);
            }
            String base = Json.str(v, "base", null);
            Skill b = data.skill(base);
            JsonObject fields = Json.has(v, "fields") ? v.getAsJsonObject("fields") : new JsonObject();
            b.evolved(id, fields);                  // refuses a field Java does not read
            evos.put(id, new Evo(id, Json.str(v, "cls", null), base, Collections.unmodifiableMap(needs), count, at, text, fields,
                    rows(v.getAsJsonArray("paints"), what, data), strings(v, "text")));
        }
        return new Cards(cards, evos);
    }

    private static List<String> strings(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        if (!Json.has(o, key)) return out;
        JsonElement e = o.get(key);
        if (e.isJsonPrimitive()) out.add(e.getAsString());
        else for (JsonElement x : e.getAsJsonArray()) out.add(x.getAsString());
        return List.copyOf(out);
    }

    private static boolean keyOk(String key, RulesData data) {
        if (key == null) return false;
        if (Param.KEYS.contains(key) || Param.STATS.contains(key)) return true;
        int at = key.indexOf('@');
        if (at < 0 || !Param.SKILL_FIELDS.contains(key.substring(0, at))) return false;
        String sel = key.substring(at + 1);
        if (sel.equals("all")) return true;
        if (sel.startsWith("element:")) return Set.of("fire", "light").contains(sel.substring(8));
        if (sel.startsWith("kw:")) return STATUSES.contains(sel.substring(3));
        if (sel.startsWith("target:")) return Set.of("one", "all").contains(sel.substring(7));
        if (sel.startsWith("kind:")) {
            for (Skill.Kind k : Skill.Kind.values()) if (k.name().toLowerCase(java.util.Locale.ROOT).equals(sel.substring(5))) return true;
            return false;
        }
        data.skill(sel);                            // throws for a skill that is not there
        return true;
    }

    private static List<Row> rows(JsonArray a, String what, RulesData data) {
        List<Row> out = new ArrayList<>();
        if (a == null) return out;
        for (int i = 0; i < a.size(); i++) {
            JsonObject r = a.get(i).getAsJsonObject();
            String at = what + " row " + i, on = Json.str(r, "on", null), when = Json.str(r, "when", null);
            if (!List.of("own", "foe_any").contains(on)) throw new IllegalArgumentException(at + ": on " + on);
            if (!WHENS.contains(when)) throw new IllegalArgumentException(at + ": when " + when);
            JsonArray f = r.getAsJsonArray("faces");
            int[][] faces;
            if (f.get(0).isJsonArray()) {
                faces = new int[f.size()][];
                for (int j = 0; j < faces.length; j++) faces[j] = new int[]{f.get(j).getAsJsonArray().get(0).getAsInt(), f.get(j).getAsJsonArray().get(1).getAsInt()};
            } else {
                faces = new int[][]{{f.get(0).getAsInt(), f.get(1).getAsInt()}};
            }
            JsonObject c = Json.has(r, "if") ? r.getAsJsonObject("if") : new JsonObject();
            for (String k : c.keySet()) {
                if (!IFS.contains(k)) {
                    throw new IllegalArgumentException(at + ": if " + k);
                }
            }
            List<String> skill = Json.has(c, "skill") ? strings(c, "skill") : null;
            if (skill != null) for (String s : skill) data.skill(s);
            List<String> tgt = Json.has(c, "tgt_status") ? strings(c, "tgt_status") : null, att = Json.has(c, "att_status") ? strings(c, "att_status") : null;
            for (List<String> l : java.util.Arrays.asList(tgt, att)) if (l != null) for (String s : l) if (!STATUSES.contains(s)) throw new IllegalArgumentException(at + ": status " + s);
            String once = Json.str(c, "once", null);
            String aims = Json.str(c, "tgt_aims", null);
            if (aims != null && !aims.equals("back")) throw new IllegalArgumentException(at + ": tgt_aims " + aims);
            if (once != null && !List.of("turn", "round", "fight").contains(once)) throw new IllegalArgumentException(at + ": once " + once);
            List<Verb> verbs = new ArrayList<>();
            for (JsonElement de : r.getAsJsonArray("do")) {
                JsonObject d = de.getAsJsonObject();
                String verb = Json.str(d, "verb", null);
                if (!VERBS.contains(verb)) throw new IllegalArgumentException(at + ": verb " + verb);
                double[] x;
                if (!Json.has(d, "x")) x = new double[]{0};
                else if (d.get("x").isJsonArray()) {
                    JsonArray xa = d.getAsJsonArray("x");
                    x = new double[xa.size()];
                    for (int j = 0; j < x.length; j++) x[j] = xa.get(j).getAsDouble();
                } else x = new double[]{d.get("x").getAsDouble()};
                List<String> s = Json.has(d, "s") ? strings(d, "s") : null;
                if (s != null) for (String st : s) if (!STATUSES.contains(st)) throw new IllegalArgumentException(at + ": status " + st);
                verbs.add(new Verb(verb, x, s, Json.whole(d, "turns", 1), Json.str(d, "who", null), Json.str(d, "of", null)));
            }
            out.add(new Row(on, Json.whole(r, "from", 1), faces, when, skill, Json.str(c, "reach", null), Json.str(c, "element", null),
                    Json.str(c, "target", null), tgt, att, Json.str(c, "tgt_kind", null), Json.has(c, "afterglow") ? Json.flag(c, "afterglow", false) : null,
                    once, List.copyOf(verbs), Json.str(c, "at", null), Json.flag(c, "tgt_marked", false), Json.flag(c, "covered", false),
                    aims, Json.flag(c, "follow", false), Json.flag(c, "tgt_quarry", false)));
        }
        return List.copyOf(out);
    }
}
