package dev.fragment.rpg.stage;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * What everything does, in plain sentences ({@code rpg/words.json}, written by hand): each move, evolution, card, pair, trophy and
 * made-up word, with the real numbers of whoever acts. A text holds places for numbers in braces, and the rules fill them:
 * {dmg}, {heal} and {shield} are this move's own; {burn} one bite of this hero's Burn; {flow} the mana the move brings back
 * (for a text that belongs to no move, a turn's); {power}, {magic}, {hp} and {mana} the hero's own; any of them may be times a
 * number ({magic*1.2}). They are filled with whole numbers. A sentence whose number cannot be worked out is left out whole:
 * a player never reads a brace.
 */
public final class Words {
    /** A text: what is read first, and the small print a second look opens. */
    public record Text(String say, List<String> more) {
        static final Text NONE = new Text("", List.of());
    }

    /** The names a place may have. */
    static final Set<String> NUMBERS = Set.of("dmg", "heal", "shield", "burn", "flow", "power", "magic", "hp", "mana");
    private static final Pattern PLACE = Pattern.compile("\\{([a-z]+)(?:\\*([0-9]+(?:\\.[0-9]+)?))?}");

    private final Map<String, Text> moves = new LinkedHashMap<>(), bases = new LinkedHashMap<>(), forms = new LinkedHashMap<>(), knots = new LinkedHashMap<>();
    private final Map<String, List<String>> steps = new LinkedHashMap<>(), stepsMore = new LinkedHashMap<>();
    private final Map<String, String> words = new LinkedHashMap<>(), trophyNames = new LinkedHashMap<>();
    private final Map<String, Text> trophies = new LinkedHashMap<>();

    private Words(JsonObject o) {
        read(o, "moves", moves);
        read(o, "bases", bases);
        read(o, "forms", forms);
        read(o, "knots", knots);
        read(o, "trophies", trophies);
        if (o.has("trophies")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("trophies").entrySet()) {
            JsonObject t = e.getValue().getAsJsonObject();
            if (t.has("name")) trophyNames.put(e.getKey(), t.get("name").getAsString());
        }
        if (o.has("cards")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("cards").entrySet()) {
            JsonObject c = e.getValue().getAsJsonObject();
            steps.put(e.getKey(), strings(c, "steps"));
            stepsMore.put(e.getKey(), strings(c, "more"));
        }
        if (o.has("words")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("words").entrySet()) words.put(e.getKey(), e.getValue().getAsString());
    }

    private static void read(JsonObject o, String part, Map<String, Text> into) {
        if (!o.has(part)) return;
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject(part).entrySet()) {
            JsonObject t = e.getValue().getAsJsonObject();
            into.put(e.getKey(), new Text(t.has("say") ? t.get("say").getAsString() : "", strings(t, "more")));
        }
    }

    private static List<String> strings(JsonObject o, String key) {
        List<String> out = new ArrayList<>();
        if (o.has(key)) for (JsonElement e : o.getAsJsonArray(key)) out.add(e.getAsString());
        return List.copyOf(out);
    }

    private static final class Held {
        static final Words WORDS = load();
    }

    public static Words defaults() {
        return Held.WORDS;
    }

    private static Words load() {
        try (InputStream in = Words.class.getClassLoader().getResourceAsStream("rpg/words.json")) {
            if (in == null) throw new IllegalStateException("rpg/words.json is not in the jar");
            return new Words(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read rpg/words.json", e);
        }
    }

    // ------------------------------------------------------------------------------------------ the texts as written

    /** A move's own words, by its name in the rules; growth: with growth 2 on, a move whose plain form changed has other words. */
    public Text move(String name, boolean growth) {
        Text t = growth ? bases.get(name) : null;
        return t != null ? t : moves.getOrDefault(name, Text.NONE);
    }

    /** An evolved spell's words, by the form's name. */
    public Text form(String name) {
        return forms.getOrDefault(name, Text.NONE);
    }

    /** What a card does at a step (1 to 3): the words of that step alone; "" where it has none. */
    public String step(String card, int step) {
        List<String> all = steps.getOrDefault(card, List.of());
        return step >= 1 && step <= all.size() ? all.get(step - 1) : "";
    }

    /** How many steps a card has. */
    public int steps(String card) {
        return steps.getOrDefault(card, List.of()).size();
    }

    /** A card's small print. */
    public List<String> cardMore(String card) {
        return stepsMore.getOrDefault(card, List.of());
    }

    /** Two cards that belong together, by the pair's name. */
    public Text knot(String name) {
        return knots.getOrDefault(name, Text.NONE);
    }

    /** What a creature's trophy does, and what it is called; null for a creature that leaves none. */
    public Text trophy(String creature) {
        return trophies.get(creature);
    }

    public String trophyName(String creature) {
        return trophyNames.get(creature);
    }

    /** What a made-up word means ("Burn"); null for a word that needs no telling. */
    public String word(String word) {
        return words.get(word);
    }

    public Set<String> moveNames() {
        return moves.keySet();
    }

    public Set<String> formNames() {
        return forms.keySet();
    }

    public Set<String> cardNames() {
        return steps.keySet();
    }

    public Set<String> knotNames() {
        return knots.keySet();
    }

    // ---------------------------------------------------------------------------------------------- the numbers in them

    /** The rules' key for the cards' second version; null while this Java has no such key. */
    private static final java.lang.reflect.Field GROWTH = key("GROWTH");

    private static java.lang.reflect.Field key(String name) {
        try {
            return Rules.class.getField(name);
        } catch (NoSuchFieldException e) {
            return null;
        }
    }

    /** Is growth 2 on in these rules? A few moves are plain in another way then (words.json bases). */
    public static boolean growth(Rules k) {
        try {
            return GROWTH != null && ((Number) GROWTH.get(k)).doubleValue() == 2;
        } catch (IllegalAccessException e) {
            return false;
        }
    }

    /** What a place stands for, for this unit and this move (null: a text that belongs to no move); NaN: nothing here says. */
    static double number(Rules k, Unit u, Skill s, String name) {
        if (u == null) return Double.NaN;
        return switch (name) {
            case "power" -> u.power;
            case "magic" -> u.magic;
            case "hp" -> u.maxHp;
            case "mana" -> u.maxMana;
            case "burn" -> Math.max(1, Stats.round(k.BURN_MULT * u.magic * u.out));
            case "flow" -> flow(k, u, s);
            case "dmg" -> s == null || s.kind != Skill.Kind.ATTACK ? Double.NaN : damage(k, u, s);
            case "heal" -> s == null || s.kind != Skill.Kind.HEAL && s.kind != Skill.Kind.REVIVE ? Double.NaN : times(u, s) * u.magic * (1 + Param.ustat(u, "heal", 0));
            case "shield" -> {
                if (s == null) yield Double.NaN;
                double more = 1 + Param.ustat(u, "shield", 0);
                yield s.kind == Skill.Kind.SHIELD ? times(u, s) * u.magic * more : s.kind == Skill.Kind.BULWARK ? times(u, s) * u.maxHp * more : Double.NaN;
            }
            default -> Double.NaN;
        };
    }

    private static double times(Unit u, Skill s) {
        double[] m = Param.sparts(u, s, "mult");
        return m[0] * m[1];
    }

    /** What a full hit of this move does to someone with nothing on them (Dice.damage without its target). */
    static double damage(Rules k, Unit u, Skill s) {
        double stat = s.strike && dev.fragment.rpg.rules.Dice.bolt(k, u) ? k.STRIKE_MAGIC * u.magic : s.magic ? u.magic : u.power;
        return stat * times(u, s) * (u.rally > 0 ? k.RALLY : 1) * u.out * (u.topcut >= 0 ? u.topcut : 1);
    }

    /** What a heal gives back, for the mark over an enemy that has shown one. */
    public double mends(Rules k, Unit u, Skill s) {
        double v = number(k, u, s, "heal");
        return Double.isNaN(v) ? 0 : v;
    }

    /** The mana this move brings back: a Strike's, a Guard's, or a turn's where the text belongs to neither. */
    private static double flow(Rules k, Unit u, Skill s) {
        if (s != null && s.strike) return k.STRIKE_FLOW * u.flow * Param.ustat(u, "flow", 1.0) * k.STRIKE_FLOW_BY.get(u.name, 1.0);
        return u.flow;
    }

    /** The mana a Guard brings back: it is no move of the rules' list, so its text's {flow} is told apart here. */
    public String guard(Rules k, Unit u) {
        return fill(moves.getOrDefault("Guard", Text.NONE).say(), n -> n.equals("flow") ? k.GUARD_FLOW * u.flow : number(k, u, null, n));
    }

    /** A text with this unit's numbers in it. A sentence with a place nothing fills is left out. */
    public String fill(Rules k, Unit u, Skill s, String text) {
        return fill(text, n -> number(k, u, s, n));
    }

    /** Every line of small print with this unit's numbers in it; a line that lost all its sentences is left out. */
    public List<String> fill(Rules k, Unit u, Skill s, List<String> lines) {
        List<String> out = new ArrayList<>();
        for (String l : lines) {
            String f = fill(k, u, s, l);
            if (!f.isEmpty()) out.add(f);
        }
        return out;
    }

    /** Where a place's number is looked up. */
    interface Numbers {
        double of(String name);
    }

    static String fill(String text, Numbers numbers) {
        StringBuilder all = new StringBuilder();
        for (String sentence : text.split("(?<=[.!?])\\s+")) {
            String f = one(sentence, numbers);
            if (f == null) continue;
            if (!all.isEmpty()) all.append(' ');
            all.append(f);
        }
        return all.toString();
    }

    private static String one(String sentence, Numbers numbers) {
        Matcher m = PLACE.matcher(sentence);
        StringBuilder out = new StringBuilder();
        while (m.find()) {
            double v = numbers.of(m.group(1)) * (m.group(2) == null ? 1 : Double.parseDouble(m.group(2)));
            if (!Double.isFinite(v)) return null;
            m.appendReplacement(out, Long.toString(v > 0 ? Math.max(1, Math.round(v)) : 0));
        }
        m.appendTail(out);
        return out.indexOf("{") >= 0 || out.indexOf("}") >= 0 ? null : out.toString();
    }

    /** The places a text names, as {name, factor or null}: what the test holds to NUMBERS and to a form's own numbers. */
    public static List<String[]> places(String text) {
        List<String[]> out = new ArrayList<>();
        Matcher m = PLACE.matcher(text);
        while (m.find()) out.add(new String[]{m.group(1), m.group(2)});
        return out;
    }

    /** Every brace of a text is a place of these names, whole and closed. */
    public static boolean sound(String text) {
        for (String[] p : places(text)) if (!NUMBERS.contains(p[0])) return false;
        String rest = PLACE.matcher(text).replaceAll("");
        return rest.indexOf('{') < 0 && rest.indexOf('}') < 0;
    }

    /** Every text there is, by where it stands ("forms/Meteor"), for a test that reads them all. */
    public Map<String, List<String>> all() {
        Map<String, List<String>> out = new LinkedHashMap<>();
        Map<String, Map<String, Text>> parts = new LinkedHashMap<>();
        parts.put("moves", moves);
        parts.put("bases", bases);
        parts.put("forms", forms);
        parts.put("knots", knots);
        parts.put("trophies", trophies);
        parts.forEach((part, texts) -> texts.forEach((name, t) -> {
            List<String> l = new ArrayList<>(List.of(t.say()));
            l.addAll(t.more());
            out.put(part + "/" + name, l);
        }));
        steps.forEach((name, l) -> {
            List<String> s = new ArrayList<>(l);
            s.addAll(stepsMore.get(name));
            out.put("cards/" + name, s);
        });
        words.forEach((name, s) -> out.put("words/" + name, List.of(s)));
        return out;
    }
}
