package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Mod;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.UnitDef;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Growth, the second version (Rules.GROWTH 2; Claude's call of Dec 21, 2026, on Angel's words of that day: no small
 * percentages, "+1 fireball or bigger fireball, or fire spreads", "2-3 evolutions per spell"): the Java twin of the reference
 * model's {@code rules/growth.py}, which is right wherever the two differ.
 *
 * <p>Growth is data: {@code rpg/growth.json} ({@code rules/content/growth.json}, copied by {@code export_d20.py}) holds every
 * form, card, knot and trophy; the classes here know parts, never names. A form is its spell with fields changed, plus rows.
 * A card is changes of fields on named spells or of a hero's own numbers, plus rows, with a value for each of its steps. A
 * row is a moment (when), what must hold (if) and what it does (do).
 *
 * <p>This class is the content: it refuses a file with a word it does not know ({@link #errors}), and makes a hero's moves of
 * it ({@link #move}).
 */
public final class Growth {
    public static final String FILE = "rpg/growth.json";

    /** One change a card makes: a number of the hero's, or a field of its moves ("splash@Fireball", "turns@kw:burn"). */
    static final class Change {
        final String key, field, selector;
        final Mod.Op op;
        private final List<JsonElement> values;

        Change(JsonObject o) {
            key = Json.str(o, "key", null);
            int at = key.indexOf('@');
            field = at < 0 ? key : key.substring(0, at);
            selector = at < 0 ? null : key.substring(at + 1);
            op = o.has("add") ? Mod.Op.ADD : o.has("mul") ? Mod.Op.MUL : Mod.Op.SET;
            values = o.getAsJsonArray(op.name().toLowerCase(java.util.Locale.ROOT)).asList();
        }

        /** Its value at a step; null where it leaves that step alone. */
        JsonElement at(int step) {
            JsonElement v = values.get(step - 1);
            return v.isJsonNull() ? null : v;
        }

        /** Does it change this move, as its form left it? */
        boolean picks(Move.Draft d) {
            if (selector.equals(d.name)) return true;
            int c = selector.indexOf(':');
            if (c < 0) return false;
            String val = selector.substring(c + 1);
            return switch (selector.substring(0, c)) {
                case "kw" -> d.kw != null && d.kw.word.equals(val);
                case "ground" -> d.ground != null && d.ground.word.equals(val);
                default -> false;
            };
        }
    }

    /** What changes of a plain spell, whatever its form. */
    public static final class Base {
        public final String spell, change, line;
        final JsonObject fields;
        final List<JsonObject> rows;

        Base(JsonObject o) {
            spell = Json.str(o, "spell", null);
            change = Json.str(o, "change", "");
            line = Json.str(o, "line", null);
            fields = object(o, "fields");
            rows = objects(o, "rows");
        }
    }

    /** A form a spell may take, one a run. */
    public static final class Form {
        public final String id, cls, base;
        /** Its line for a phone. (The words a player reads are {@code words.json}'s.) */
        public final String line;
        /** How likely the simulated player takes it, beside the spell's others. */
        public final double weight;
        final JsonObject fields;
        final List<JsonObject> rows;

        Form(JsonObject o) {
            id = Json.str(o, "id", null);
            cls = Json.str(o, "cls", null);
            base = Json.str(o, "base", null);
            line = Json.str(o, "line", null);
            weight = Json.num(o, "w", 1);
            fields = object(o, "fields");
            rows = objects(o, "rows");
        }
    }

    /** What a card says for one form in place of its own changes or rows; null: its own. */
    record Alt(List<Change> mods, List<JsonObject> rows) { }

    /** A card of up to {@link #cap} steps, or a knot: a card of one step that needs two others. */
    public static final class Card {
        public final String id, cls, tag;
        public final int cap;
        /** A line for each step. */
        public final List<String> steps;
        /** A knot's two cards; empty for a card. */
        public final List<String> needs;
        /** The spells it is on: it is offered while one is on the bar or is the Signature; empty: any. */
        public final List<String> on;
        /** The reaction, the class power or the status it needs; null for none. */
        public final String react, power, lays;
        public final double weight;
        final List<Change> mods;
        final List<JsonObject> rows;
        final Map<String, Alt> as;

        Card(JsonObject o) {
            id = Json.str(o, "id", null);
            cls = Json.str(o, "cls", null);
            tag = Json.str(o, "tag", null);
            needs = Json.has(o, "needs") ? Move.words(o.get("needs")) : List.of();
            cap = needs.isEmpty() ? Json.whole(o, "cap", 3) : 1;
            steps = Move.words(o.get("steps"));
            on = Json.has(o, "on") ? Move.words(o.get("on")) : List.of();
            JsonObject of = object(o, "of");
            react = Json.str(of, "react", null);
            power = Json.str(of, "power", null);
            lays = Json.str(of, "lays", null);
            weight = Json.num(o, "w", 1);
            mods = changes(o);
            rows = objects(o, "rows");
            Map<String, Alt> a = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> e : object(o, "as").entrySet()) {
                JsonObject x = e.getValue().getAsJsonObject();
                a.put(e.getKey(), new Alt(x.has("mods") ? changes(x) : null, x.has("rows") ? objects(x, "rows") : null));
            }
            as = Collections.unmodifiableMap(a);
        }

        public boolean knot() {
            return !needs.isEmpty();
        }
    }

    /** What the Trophy's finisher may wear of a creature it felled: {@link #id} is the creature. */
    public static final class Trophy {
        public final String id, name, line;
        final List<Change> mods;
        final List<JsonObject> rows;
        /** As it was written. */
        final JsonObject said;

        Trophy(JsonObject o) {
            said = o;
            id = Json.str(o, "id", null);
            name = Json.str(o, "name", null);
            line = Json.str(o, "line", "");
            mods = changes(o);
            rows = objects(o, "rows");
        }
    }

    /** Whole points of a hero's own number as it levels: points, every so many levels, counted from level 2. */
    record Points(int points, int every) {
        int at(int level) {
            return points * ((level - 1) / every);
        }
    }

    private final RulesData data;
    private final Map<String, Base> base = new LinkedHashMap<>();
    private final Map<String, Form> forms = new LinkedHashMap<>();
    private final Map<String, Card> cards = new LinkedHashMap<>();
    private final Map<String, Trophy> trophies = new LinkedHashMap<>();
    private final Map<String, List<Form>> ofSpell = new LinkedHashMap<>();
    private final Map<String, List<Card>> ofClass = new LinkedHashMap<>();
    private final Map<String, Map<String, Points>> plain = new LinkedHashMap<>();
    /** The moves made so far: (spell, form, cards, class) to the move, the same object each time. */
    private final Map<String, Move> moves = new ConcurrentHashMap<>();

    /** The growth file of this jar, for these skills and classes. Fails on a file that names what the rules do not know. */
    public static Growth defaults(RulesData data) {
        try (InputStream in = Growth.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            return new Growth(data, new InputStreamReader(in, StandardCharsets.UTF_8));
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
    }

    /** Takes a growth file: refuses it whole, naming every word it does not know. */
    public Growth(RulesData data, Reader reader) {
        this(data, JsonParser.parseReader(reader).getAsJsonObject());
    }

    Growth(RulesData data, JsonObject file) {
        this.data = data;
        List<String> err = errors(data, file);
        if (!err.isEmpty()) {
            throw new IllegalArgumentException(FILE + " names what the rules do not know: " + String.join("; ", err.subList(0, Math.min(40, err.size()))));
        }
        for (JsonObject o : objects(file, "base")) base.put(Json.str(o, "spell", null), new Base(o));
        for (JsonObject o : objects(file, "forms")) {
            Form f = new Form(o);
            forms.put(f.id, f);
            ofSpell.computeIfAbsent(f.base, x -> new ArrayList<>()).add(f);
        }
        List<JsonObject> all = new ArrayList<>(objects(file, "cards"));
        all.addAll(objects(file, "knots"));
        for (JsonObject o : all) {
            Card c = new Card(o);
            cards.put(c.id, c);
            ofClass.computeIfAbsent(c.cls, x -> new ArrayList<>()).add(c);
        }
        for (JsonObject o : objects(file, "trophies")) {
            Trophy t = new Trophy(o);
            trophies.put(t.id, t);
        }
        for (Map.Entry<String, JsonElement> e : object(file, "plain").entrySet()) {
            Map<String, Points> p = new LinkedHashMap<>();
            for (Map.Entry<String, JsonElement> x : e.getValue().getAsJsonObject().entrySet()) {
                int[] v = Json.wholes(x.getValue(), x.getKey());
                p.put(x.getKey(), new Points(v[0], v[1]));
            }
            plain.put(e.getKey(), p);
        }
    }

    /** The form of this name, or null. */
    public Form form(String id) {
        return id == null ? null : forms.get(id);
    }

    /** The card or knot of this name, or null. */
    public Card card(String id) {
        return id == null ? null : cards.get(id);
    }

    /** What may be worn of this creature, or null. */
    public Trophy trophy(String creature) {
        return creature == null ? null : trophies.get(creature);
    }

    /** What changes of this plain spell, or null. */
    public Base base(String spell) {
        return base.get(spell);
    }

    public Collection<Form> forms() {
        return Collections.unmodifiableCollection(forms.values());
    }

    public Collection<Card> cards() {
        return Collections.unmodifiableCollection(cards.values());
    }

    public Collection<Trophy> trophies() {
        return Collections.unmodifiableCollection(trophies.values());
    }

    /** The forms a spell may take, in the file's order. */
    public List<Form> formsOf(String spell) {
        return Collections.unmodifiableList(ofSpell.getOrDefault(spell, List.of()));
    }

    /** A class's cards, then its knots, in the file's order. */
    public List<Card> cardsOf(String cls) {
        return Collections.unmodifiableList(ofClass.getOrDefault(cls, List.of()));
    }

    /** What Rules.FORCE gives the simulated player: a form by spell ("plain": none ever), cards by step. */
    record Forced(Map<String, String> forms, Map<String, Integer> cards) { }

    private final Map<String, Forced> force = new ConcurrentHashMap<>();

    /** FORCE read: "Fireball:Meteor,Twin Flame:3,Cleave:plain". */
    Forced forced(String words) {
        return force.computeIfAbsent(words == null ? "" : words, w -> {
            Map<String, String> f = new LinkedHashMap<>();
            Map<String, Integer> c = new LinkedHashMap<>();
            for (String x : w.split(",")) {
                if (x.isEmpty()) continue;
                int i = x.indexOf(':');
                String a = i < 0 ? x : x.substring(0, i), b = i < 0 ? "" : x.substring(i + 1);
                if (cards.containsKey(a)) c.put(a, b.isEmpty() ? cards.get(a).steps.size() : Integer.parseInt(b));
                else if (b.equals("plain") || forms.containsKey(b)) f.put(a, b);
                else throw new IllegalArgumentException("FORCE: no form or card " + x);
            }
            return new Forced(f, c);
        });
    }

    /** Points a class gains on a number (health, power, magic, mana) by a level, unasked. */
    int points(String cls, String number, int level) {
        Points p = plain.getOrDefault(cls, Map.of()).get(number);
        return p == null ? 0 : p.at(level);
    }

    /** The spells a class may learn beside its Strike, and its Signature. */
    static List<String> spellsOf(UnitDef d) {
        List<String> out = new ArrayList<>();
        for (UnitDef.Learn l : d.kit) if (!l.skill.strike) out.add(l.skill.name);
        if (d.sig != null) out.add(d.sig.name);
        return out;
    }

    // ---- a hero's growth turned into the moves it fights with

    /**
     * The spell as this hero casts it: today's spell, what growth changes of the plain one (base), its form's fields, then
     * the changes of the hero's cards in the order taken (a card may say something else for a form: "as"); and the rows a
     * roll of it reads: the cards', in the order taken, then the form's (or the plain spell's). The same hero gets the same
     * object.
     */
    public Move move(String name, Map<String, String> formOf, Map<String, Integer> held, String who) {
        StringBuilder key = new StringBuilder(name).append('|').append(formOf.get(name)).append('|').append(who);
        for (Map.Entry<String, Integer> e : held.entrySet()) key.append('|').append(e.getKey()).append(':').append(e.getValue());
        return moves.computeIfAbsent(key.toString(), x -> make(name, form(formOf.get(name)), held, who));
    }

    private Move make(String name, Form form, Map<String, Integer> held, String who) {
        Move.Draft d = new Move.Draft(data.skill(name));
        Map<String, String> by = new LinkedHashMap<>();
        Base b = base.get(name);
        if (b != null) {
            for (Map.Entry<String, JsonElement> e : b.fields.entrySet()) {
                d.set(e.getKey(), e.getValue());
                by.put(e.getKey(), name);
            }
        }
        List<Row> own = b != null ? Row.at(name, b.rows, 1) : List.of();
        if (form != null) {
            for (Map.Entry<String, JsonElement> e : form.fields.entrySet()) {
                d.set(e.getKey(), e.getValue());
                by.put(e.getKey(), form.id);
            }
            d.form = form.id;
            own = Row.at(form.id, form.rows, 1);        // a form's rows stand in place of the plain spell's
        }
        List<Row> rows = new ArrayList<>();
        Map<String, List<Change>> ops = new LinkedHashMap<>();
        Map<Change, Integer> steps = new java.util.IdentityHashMap<>();
        for (Map.Entry<String, Integer> e : held.entrySet()) {
            Card c = cards.get(e.getKey());
            Alt alt = form == null ? null : c.as.get(form.id);
            for (Change m : alt != null && alt.mods != null ? alt.mods : c.mods) {
                if (m.selector == null || m.at(e.getValue()) == null || !m.picks(d)) continue;
                ops.computeIfAbsent(m.field, x -> new ArrayList<>()).add(m);
                steps.put(m, e.getValue());
                by.put(m.field, c.id);
            }
            rows.addAll(Row.at(c.id, alt != null && alt.rows != null ? alt.rows : c.rows, e.getValue()));
        }
        ops.forEach((field, list) -> fold(d, field, list, steps));
        List<Row> read = new ArrayList<>(), ev = new ArrayList<>();
        Skill shape = new Move(d);
        rows.addAll(own);
        for (Row r : rows) if (r.when.ofMove() && could(r, shape, who)) read.add(r);
        for (Row r : own) if (!r.when.ofMove()) ev.add(r);
        d.rows = List.copyOf(read);
        d.ev = List.copyOf(ev);
        d.by = Collections.unmodifiableMap(by);
        return new Move(d);
    }

    /** A field with its changes: the last set, else what it is and the adds, times each mul. */
    private static void fold(Move.Draft d, String field, List<Change> list, Map<Change, Integer> steps) {
        Change set = null;
        for (Change m : list) if (m.op == Mod.Op.SET) set = m;
        if (set != null) {
            d.set(field, set.at(steps.get(set)));
            return;
        }
        double x = d.number(field);
        for (Change m : list) if (m.op == Mod.Op.ADD) x += m.at(steps.get(m)).getAsDouble();
        for (Change m : list) if (m.op == Mod.Op.MUL) x *= m.at(steps.get(m)).getAsDouble();
        d.number(field, x);
    }

    /** A move with a trophy's changes made last and its rows of blows read by it. */
    Move worn(Move s, Trophy t, String who) {
        return laid(s, t.name, t.mods, t.rows, who, 0);
    }

    /** (THINGS) ... with a thing's at its step; the same move where the thing says nothing of it. */
    Move worn(Move s, Treasure.Worn x, String who) {
        return laid(s, x.item().id, x.item().mods, x.item().rows, who, x.step());
    }

    /** thing: the step of a thing, which says by whom a field was changed; 0: a trophy, which does not. */
    private Move laid(Move s, String src, List<Change> mods, List<JsonObject> its, String who, int thing) {
        boolean named = thing > 0;
        int step = Math.max(1, thing);
        Move.Draft d = new Move.Draft(s);
        List<Row> rows = new ArrayList<>(s.rows);
        for (Row r : Row.at(src, its, step)) if (r.when.ofMove() && could(r, s, who)) rows.add(r);
        boolean same = rows.size() == s.rows.size();
        d.rows = List.copyOf(rows);
        Map<String, String> by = new LinkedHashMap<>(s.by);
        for (Change m : mods) {
            if (m.selector == null || m.at(step) == null || !m.picks(d)) continue;
            Map<Change, Integer> one = new java.util.IdentityHashMap<>();
            one.put(m, step);
            fold(d, m.field, List.of(m), one);
            by.put(m.field, src);
            same = false;
        }
        if (named) d.by = Collections.unmodifiableMap(by);
        return named && same ? s : new Move(d);
    }

    /** (THINGS) What a won fight leaves, for these skills and classes. */
    Treasure treasure() {
        return data.treasure();
    }

    /** The word a row's "reach" reads: "spell", "arrow" or "blade" (a thrown blade is a blade). */
    private String reachWord(String who, Skill s) {
        if (s.magic || (s.strike && (who.equals("Mage") || who.equals("Healer")))) return "spell";
        return s.arrow || (s.strike && data.hero(who).strikeReach != null) ? "arrow" : "blade";
    }

    /** The conditions of a row that a move settles for good. */
    private boolean could(Row r, Skill s, String who) {
        return (r.cond.skill == null || r.cond.skill.contains(s.name)) && (r.cond.reach == null || r.cond.reach.equals(reachWord(who, s)));
    }

    /** What the simulated player lets go as a fifth spell comes, first to last (an evolved one never goes). */
    private static final Map<String, List<String>> LET_GO = Map.of(
            "Tank", List.of("Taunt", "Slam", "Hold the Line", "Bulwark", "Shield Bash"),
            "Warrior", List.of("Rally", "Sunder", "Shatter", "Cleave", "Heavy Blow"),
            "Mage", List.of("Explosion", "Earth Armor", "Frost Bolt", "Lava Wave", "Black Hole", "Fireball"),
            "Healer", List.of("Circle", "Sanctuary", "Ward", "Smite", "Mend"),
            "Ranger", List.of("Quarry", "Pinning Shot", "Arrow Rain", "Piercing Shot", "Aimed Shot"));

    /** Which of these five goes, by the simulated player's order: the first that has no form; the new one if none. */
    public static String letGo(String cls, Collection<String> five, String learned, Map<String, String> formOf) {
        for (String x : LET_GO.getOrDefault(cls, List.of())) if (five.contains(x) && !formOf.containsKey(x)) return x;
        return learned;
    }

    /**
     * The spells a hero carries at a level, its Strike first: learned a level at a time; past {@code carry} one goes, the
     * first of its class's order that has no form, the new one too. No spell takes another's place by itself (the Mage's
     * Explosion stands beside her Fireball). d: the class as it is played (a subclass's price is in its kit).
     */
    public static List<String> carried(UnitDef d, int level, Map<String, String> formOf, int carry) {
        return carried(d, level, formOf, carry, null);
    }

    /** ... with another first spell than its class's (null: its class's). */
    static List<String> carried(UnitDef d, int level, Map<String, String> formOf, int carry, String first) {
        return learn(d, new ArrayList<>(), 0, level, formOf, carry, first);
    }

    /**
     * The spells a class learns, each with its level; first: the one its player has it begin with (null: as the class does), and what it takes
     * the place of comes when that one would have. The level each has is {@link #at}.
     */
    static int at(UnitDef d, UnitDef.Learn l, String first) {
        if (first == null || l.skill.strike) return l.level;
        UnitDef.Learn was = null, one = null;
        for (UnitDef.Learn x : d.kit) {
            if (was == null && x.level == 1 && !x.skill.strike) was = x;
            if (x.skill.name.equals(first)) one = x;
        }
        return one == null || was == null ? l.level : l == one ? 1 : l == was ? one.level : l.level;
    }

    /** ... from the bar it had at level {@code from}, which is changed and returned. */
    static List<String> learn(UnitDef d, List<String> bar, int from, int level, Map<String, String> formOf, int carry, String first) {
        for (int lv = from + 1; lv <= level; lv++) {
            for (UnitDef.Learn l : d.kit) {
                String n = l.skill.name;
                if (at(d, l, first) != lv || bar.contains(n)) continue;
                if (bar.size() < 1 + carry) {
                    bar.add(n);
                    continue;
                }
                List<String> five = new ArrayList<>(bar);
                five.remove(Skill.STRIKE);
                five.add(n);
                String let = letGo(d.name, five, n, formOf);
                if (!let.equals(n)) bar.set(bar.indexOf(let), n);
            }
        }
        return bar;
    }

    // ---- the validator

    static JsonObject object(JsonObject o, String key) {
        return Json.has(o, key) ? o.getAsJsonObject(key) : new JsonObject();
    }

    static List<JsonObject> objects(JsonObject o, String key) {
        List<JsonObject> out = new ArrayList<>();
        if (Json.has(o, key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(e.getAsJsonObject());
        return Collections.unmodifiableList(out);
    }

    static List<Change> changes(JsonObject o) {
        List<Change> out = new ArrayList<>();
        for (JsonObject m : objects(o, "mods")) out.add(new Change(m));
        return Collections.unmodifiableList(out);
    }

    /**
     * Everything in a growth file the rules cannot play: an unknown field, moment, condition, verb, argument, selector,
     * status, spell, class, card or number; a value by step without one entry a step; a line too long for a phone.
     */
    public static List<String> errors(RulesData data, JsonObject file) {
        return new Check(data, file).errors;
    }

    private static final class Check {
        final List<String> errors = new ArrayList<>();
        private final RulesData data;
        private final Set<String> seen = new HashSet<>(), formIds = new HashSet<>();

        Check(RulesData data, JsonObject file) {
            this.data = data;
            for (JsonObject x : objects(file, "forms")) formIds.add(Json.str(x, "id", null));
            for (JsonObject x : objects(file, "base")) {
                String spell = Json.str(x, "spell", null), at = "base " + spell;
                if (!data.has(spell)) bad("base: spell '%s'", spell);
                fields(at, object(x, "fields"));
                rows(at, objects(x, "rows"), 1);
            }
            for (JsonObject x : objects(file, "forms")) {
                named(x);
                String id = Json.str(x, "id", null);
                UnitDef d = cls(x);
                if (d != null && !spellsOf(d).contains(Json.str(x, "base", null))) bad("%s: base '%s'", id, Json.str(x, "base", null));
                String line = Json.str(x, "line", "");
                if (line.isEmpty() || line.length() > Words.LINE) bad("%s: a line of %d letters, %d at most", id, line.length(), Words.LINE);
                fields(id, object(x, "fields"));
                rows(id, objects(x, "rows"), 1);
            }
            Set<String> names = new HashSet<>();
            for (JsonObject x : objects(file, "cards")) names.add(Json.str(x, "id", null));
            List<JsonObject> all = new ArrayList<>(objects(file, "cards"));
            all.addAll(objects(file, "knots"));
            for (JsonObject x : all) card(x, names);
            for (JsonObject x : objects(file, "trophies")) {
                String id = Json.str(x, "id", null);
                boolean met = false;
                for (UnitDef d : data.enemies()) met |= d.name.equals(id);
                if (!met) bad("trophy '%s'", id);
                mods("trophy " + id, objects(x, "mods"), 1);
                rows("trophy " + id, objects(x, "rows"), 1);
            }
            for (JsonObject x : objects(file, "things")) {             // (THINGS) Treasure asks for its own: they are said in the same words, of so many steps
                String at = "thing " + Json.str(x, "id", null);
                int steps = Treasure.steps(Json.str(x, "kind", null));
                mods(at, objects(x, "mods"), steps);
                rows(at, objects(x, "rows"), steps);
                verbs(at, objects(x, "do"), 1);
            }
            for (Map.Entry<String, JsonElement> e : object(file, "plain").entrySet()) {
                boolean good = has(e.getKey());
                for (Map.Entry<String, JsonElement> v : e.getValue().getAsJsonObject().entrySet()) {
                    JsonArray a = v.getValue().isJsonArray() ? v.getValue().getAsJsonArray() : new JsonArray();
                    good &= List.of("health", "power", "magic", "mana").contains(v.getKey()) && a.size() == 2;
                    for (JsonElement n : a) good &= n.getAsDouble() == Math.rint(n.getAsDouble()) && n.getAsDouble() >= 1;
                }
                if (!good) bad("plain: %s %s", e.getKey(), e.getValue());
            }
        }

        private void bad(String what, Object... args) {
            errors.add(String.format(what, args));
        }

        private boolean has(String cls) {
            return find(cls) != null;
        }

        private UnitDef find(String cls) {
            try {
                return data.hero(cls);
            } catch (IllegalArgumentException e) {
                return null;
            }
        }

        private UnitDef cls(JsonObject x) {
            return find(Json.str(x, "cls", null));
        }

        private void named(JsonObject x) {
            String id = Json.str(x, "id", null);
            if (id == null || !seen.add(id) || data.has(id)) bad("'%s': an id of its own", id);
            if (cls(x) == null) bad("%s: class '%s'", id, Json.str(x, "cls", null));
        }

        private void card(JsonObject x, Set<String> names) {
            named(x);
            String id = Json.str(x, "id", null);
            int cap = x.has("needs") ? 1 : Json.whole(x, "cap", 3);
            List<String> steps = Json.has(x, "steps") ? Move.words(x.get("steps")) : List.of();
            boolean good = steps.size() == cap;
            for (String s : steps) good &= !s.isEmpty() && s.length() <= Words.STEP_LINE;
            if (!good) bad("%s: %d steps of %d letters at most: %s", id, cap, Words.STEP_LINE, steps);
            if (Json.has(x, "needs")) for (String n : Move.words(x.get("needs"))) if (!names.contains(n)) bad("%s: needs '%s'", id, n);
            if (Json.has(x, "on")) for (String n : Move.words(x.get("on"))) if (!data.has(n)) bad("%s: on '%s'", id, n);
            for (String k : object(x, "of").keySet()) if (!List.of("react", "power", "lays").contains(k)) bad("%s: of '%s'", id, k);
            mods(id, objects(x, "mods"), cap);
            rows(id, objects(x, "rows"), cap);
            for (Map.Entry<String, JsonElement> e : object(x, "as").entrySet()) {
                JsonObject alt = e.getValue().getAsJsonObject();
                boolean known = formIds.contains(e.getKey());
                for (String k : alt.keySet()) known &= k.equals("mods") || k.equals("rows");
                if (!known) bad("%s: as '%s'", id, e.getKey());
                mods(id + " as " + e.getKey(), objects(alt, "mods"), cap);
                rows(id + " as " + e.getKey(), objects(alt, "rows"), cap);
            }
        }

        private void fields(String at, JsonObject fields) {
            Move.Draft d = new Move.Draft(data.strike());
            for (Map.Entry<String, JsonElement> e : fields.entrySet()) {
                if (!Move.knows(e.getKey())) {
                    bad("%s: field '%s'", at, e.getKey());
                    continue;
                }
                try {
                    d.set(e.getKey(), e.getValue());        // a word, a number or a table it cannot read says so here
                } catch (RuntimeException x) {
                    bad("%s: %s %s", at, e.getKey(), e.getValue());
                }
                if (List.of("swell", "leaves").contains(e.getKey()) && !e.getValue().isJsonNull()) {
                    Set<String> has = new TreeSet<>(e.getValue().getAsJsonObject().keySet());
                    has.removeAll(e.getKey().equals("swell") ? List.of("by", "x", "max") : List.of("what", "turns", "n", "x"));
                    if (!has.isEmpty() || e.getKey().equals("swell") && e.getValue().getAsJsonObject().size() != 3) bad("%s: %s %s", at, e.getKey(), e.getValue());
                }
            }
        }

        private void rows(String where, List<JsonObject> rows, int cap) {
            for (int i = 0; i < rows.size(); i++) {
                JsonObject r = rows.get(i);
                String at = where + " row " + i;
                Set<String> odd = new TreeSet<>(r.keySet());
                odd.removeAll(List.of("when", "faces", "if", "do", "from", "to"));
                if (!odd.isEmpty()) bad("%s: %s", at, odd);
                if (Words.find(Words.When.class, Json.str(r, "when", null)) == null) bad("%s: when '%s'", at, Json.str(r, "when", null));
                if (Json.has(r, "faces") && !faces(r.get("faces"))) bad("%s: faces %s", at, r.get("faces"));
                for (Map.Entry<String, JsonElement> e : object(r, "if").entrySet()) if (!condition(e.getKey(), e.getValue())) bad("%s: if %s %s", at, e.getKey(), e.getValue());
                verbs(at, objects(r, "do"), cap);
            }
        }

        private static boolean faces(JsonElement f) {
            if (f.isJsonPrimitive()) return Words.find(Words.Faces.class, f.getAsString()) != null;
            int[] v = Json.wholes(f, "faces");
            return v.length == 2 && 1 <= v[0] && v[0] <= v[1] && v[1] <= 20;
        }

        private boolean condition(String k, JsonElement v) {
            if (!Words.IFS.contains(k)) return false;
            return switch (k) {
                case "skill" -> Move.words(v).stream().allMatch(data::has);
                case "once" -> Words.find(Words.Once.class, v.getAsString()) != null;
                case "tgt_status" -> Move.words(v).equals(List.of("any")) || Move.words(v).stream().allMatch(s -> Words.find(Words.Status.class, s) != null);
                default -> true;
            };
        }

        private void verbs(String at, List<JsonObject> verbs, int cap) {
            for (JsonObject d : verbs) {
                String name = Json.str(d, "verb", null);
                Words.Verb v = Words.find(Words.Verb.class, name);
                if (v == null) {
                    bad("%s: verb '%s'", at, name);
                    continue;
                }
                for (String a : new TreeSet<>(d.keySet())) {
                    if (!List.of("verb", "who", "big", "alone").contains(a) && !v.args.contains(a)) bad("%s: %s takes no '%s'", at, name, a);
                }
                if (Json.has(d, "who") && Words.find(Words.Who.class, Json.str(d, "who", null)) == null) bad("%s: who '%s'", at, Json.str(d, "who", null));
                for (String a : List.of("x", "turns", "n", "max")) {
                    if (Json.has(d, a) && d.get(a).isJsonArray() && d.getAsJsonArray(a).size() != cap) bad("%s: %s's %s needs one value a step", at, name, a);
                }
                if (Json.has(d, "s")) {
                    for (String s : Move.words(d.get("s"))) {
                        if (Words.find(Words.Status.class, s) == null && !List.of("all", "one", "other").contains(s)) bad("%s: status '%s'", at, s);
                    }
                }
                for (String alt : List.of("big", "alone")) verbs(at + " " + alt, objects(d, alt), cap);
            }
        }

        private void mods(String at, List<JsonObject> mods, int cap) {
            for (JsonObject m : mods) {
                String key = Json.str(m, "key", ""), sel = null;
                int i = key.indexOf('@');
                boolean good;
                if (i < 0) {
                    good = Param.KEYS.contains(key) || Param.STATS.contains(key) || Own.find(key) != null;
                } else {
                    sel = key.substring(i + 1);
                    int c = sel.indexOf(':');
                    String kind = c < 0 ? sel : sel.substring(0, c), val = c < 0 ? "" : sel.substring(c + 1);
                    good = Move.knows(key.substring(0, i)) && (data.has(sel) || (kind.equals("kw") || kind.equals("ground"))
                            && (Words.find(Words.Status.class, val) != null || Words.find(Words.Ground.class, val) != null));
                }
                if (!good) bad("%s: key '%s'", at, key);
                Set<String> ops = new TreeSet<>(m.keySet());
                ops.remove("key");
                String op = ops.size() == 1 ? ops.iterator().next() : null;
                if (op == null || !List.of("add", "mul", "set").contains(op) || !m.get(op).isJsonArray() || m.getAsJsonArray(op).size() != cap) {
                    bad("%s: '%s' needs one of add, mul, set with one value a step", at, key);
                } else if (good && sel != null && op.equals("set")) {
                    for (JsonElement v : m.getAsJsonArray(op)) {
                        try {
                            new Move.Draft(data.strike()).set(key.substring(0, i), v);
                        } catch (RuntimeException x) {
                            bad("%s: %s cannot be %s", at, key, v);
                        }
                    }
                }
            }
        }
    }
}
