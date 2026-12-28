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
 * What everything does ({@code rpg/words.json}, written by hand): each move, evolution, card, pair, trophy and made-up word, with the
 * real numbers of whoever acts. Each has two texts: a short one that is read at a glance (60 letters at most, the number first; Angel,
 * Dec 25) and a long one in plain sentences that a second look opens. A text holds places for numbers in braces, and the rules fill them:
 * {dmg}, {heal} and {shield} are the move's own (an evolution's text is filled with the evolved move, never the plain one);
 * {powerhit} and {magichit} a hit of the hero's that is not the move's own, with what a level adds to every hit; {power} and
 * {magic} the same without it, as mends and shields are counted; {burn} one bite of this hero's Burn; {flow} the mana the move
 * brings back (for a text that belongs to no move, a turn's); {hp} and {mana} the hero's full health and mana. Any may be times
 * a number ({magichit*1.2}). They are filled with whole numbers. A sentence whose number cannot be worked out is left out
 * whole: a player never reads a brace. rules/tools/check_words.py works the same places out in the model; WordsNumbersTest holds
 * this class to it, text by text.
 */
public final class Words {
    /** A text: what is read at a glance, and what a second look opens: the whole of it, in sentences. */
    public record Text(String say, List<String> more) {
        static final Text NONE = new Text("", List.of());
    }

    /** How many letters a short text has at most, its numbers in; a big move's (WordsNumbersTest). */
    public static final int SHORT = 60, SHORT_BIG = 66;

    /** What a filled number is, so that the screen can give it its colour: a move's damage, a Burn's, health, a shield, mana. */
    public enum Amount {
        DAMAGE('d'), BURN('b'), HEAL('h'), SHIELD('s'), MANA('m');

        final char letter;

        Amount(char letter) {
            this.letter = letter;
        }

        static Amount of(char letter) {
            for (Amount a : values()) if (a.letter == letter) return a;
            return DAMAGE;
        }
    }

    /** In a marked text (marked), what stands before a number: this and its amount's letter. Never sent to a client. */
    public static final char MARK = '\u0001';

    /** The names a place may have. */
    static final Set<String> NUMBERS = Set.of("dmg", "heal", "shield", "burn", "flow", "power", "magic", "powerhit", "magichit", "hp", "mana");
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

    /** The same step in whole sentences, for a second look; "" where it has none. */
    public String stepMore(String card, int step) {
        List<String> all = stepsMore.getOrDefault(card, List.of());
        return step >= 1 && step <= all.size() ? all.get(step - 1) : "";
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
            case "powerhit" -> u.power * hit(k, u);
            case "magichit" -> u.magic * hit(k, u);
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
        return stat * times(u, s) * hit(k, u);
    }

    /** What every hit of this unit's is times now, whatever it is made with: what its level adds, and a Rally on it. */
    private static double hit(Rules k, Unit u) {
        return (u.rally > 0 ? k.RALLY : 1) * u.out * (u.topcut >= 0 ? u.topcut : 1);
    }

    /** What a heal gives back, for the mark over an enemy that has shown one. */
    public double mends(Rules k, Unit u, Skill s) {
        double v = number(k, u, s, "heal");
        return Double.isNaN(v) ? 0 : v;
    }

    /** The shield it gives, 0 for a move that gives none. */
    public double shields(Rules k, Unit u, Skill s) {
        double v = number(k, u, s, "shield");
        return Double.isNaN(v) ? 0 : v;
    }

    /** The mana this move brings back: a Strike's, a Guard's, or a turn's where the text belongs to neither. */
    private static double flow(Rules k, Unit u, Skill s) {
        if (s != null && s.strike) return k.STRIKE_FLOW * u.flow * Param.ustat(u, "flow", 1.0) * k.STRIKE_FLOW_BY.get(u.name, 1.0);
        return u.flow;
    }

    /** The mana a Guard brings back: it is no move of the rules' list, so its text's {flow} is told apart here. A marked text. */
    public String guard(Rules k, Unit u) {
        return guard(k, u, moves.getOrDefault("Guard", Text.NONE).say());
    }

    /** The same for what a second look opens. */
    public List<String> guardMore(Rules k, Unit u) {
        return moves.getOrDefault("Guard", Text.NONE).more().stream().map(l -> plain(guard(k, u, l))).toList();
    }

    private static String guard(Rules k, Unit u, String text) {
        return fill(text, n -> n.equals("flow") ? k.GUARD_FLOW * u.flow : number(k, u, null, n), true);
    }

    /** A text with this unit's numbers in it. A sentence with a place nothing fills is left out. */
    public String fill(Rules k, Unit u, Skill s, String text) {
        return fill(text, n -> number(k, u, s, n));
    }

    /** The same text with every number marked by what it is (plain takes the marks out again). */
    public String marked(Rules k, Unit u, Skill s, String text) {
        return fill(text, n -> number(k, u, s, n), true);
    }

    /** The same with a move's damage so many times what it is to somebody with nothing on them: what it does to one enemy. */
    public String marked(Rules k, Unit u, Skill s, String text, double times) {
        return fill(text, n -> number(k, u, s, n) * (n.equals("dmg") ? times : 1), true);
    }

    /** How much more or less than that a full hit of this move takes of this enemy: what it is weak to, what covers it; 1 for a move that is no attack. */
    public static double against(Rules k, Unit u, Skill s, Unit t) {
        double plain = s == null || s.kind != Skill.Kind.ATTACK ? 0 : damage(k, u, s);
        return plain <= 0 || t == null ? 1 : dev.fragment.rpg.rules.Dice.damage(k, u, t, s) / plain;
    }

    /** A marked text as it is read. */
    public static String plain(String marked) {
        if (marked.indexOf(MARK) < 0) return marked;
        StringBuilder out = new StringBuilder();
        for (int i = 0; i < marked.length(); i++) {
            if (marked.charAt(i) == MARK) i++;
            else out.append(marked.charAt(i));
        }
        return out.toString();
    }

    /** What the number in a marked word is; null for a word that has none. */
    public static Amount amount(String word) {
        int at = word.indexOf(MARK);
        return at < 0 || at + 1 >= word.length() ? null : Amount.of(word.charAt(at + 1));
    }

    /** A text in two: its first sentence, which says what happens, and what explains it ("" for nothing more). */
    public static String[] halves(String text) {
        String[] h = text.strip().split("(?<=[.!?])\\s+", 2);
        return new String[]{h[0], h.length > 1 ? h[1] : ""};
    }

    /**
     * What a card has added to whom a move reaches, in a few words; "" for nothing. A move's own words know nothing of it: "Hits one enemy" stood over "Two enemies"
     * (his game, Dec 24, Frost Bolt with Blast).
     */
    public static String also(Skill s) {
        if (!(s instanceof dev.fragment.rpg.rules.growth.Move m) || m.splash <= 0) return "";
        String to = m.by.get("splash_to"), by = to != null ? to : m.by.get("splash");
        if (by == null || by.equals(m.form) || by.equals(m.name)) return "";                     // (its own: its words say so)
        String half = m.splash >= 0.99 ? "The same" : "Half";
        if (m.kind == Skill.Kind.HEAL) return half + (m.splashN > 1 ? " for the friends on both sides." : " for the friend beside them.");
        if (m.splashTo == null) return "";
        boolean one = m.target == Skill.Target.ONE;
        return half + switch (m.splashTo) {
            case BESIDE -> " to the one beside it.";
            case RANK -> " to its whole row.";
            case BEHIND -> one ? " to the one behind it." : " to one behind them.";
            case OTHER -> " to the other row.";
            case ALL -> " to everyone else.";
            case ILL -> " to all with a bad effect.";
        };
    }

    /** A text with one sentence more, behind its first. */
    public static String with(String said, String also) {
        if (also.isEmpty() || said.isEmpty()) return said;
        String[] h = halves(said);
        return h[0] + " " + also + (h[1].isEmpty() ? "" : " " + h[1]);
    }

    private static final Pattern SHIELDS = Pattern.compile("shield|soak"), HEALS = Pattern.compile("heal|health back");

    /**
     * What a place stands for, by its name and, where the name is a hero's own number, by the words round it: those of its sentence, or of the sentence before ("Shield
     * of 47 until it breaks. +18 a turn").
     */
    static Amount amount(String name, String before, String after, String earlier) {
        String b = before.toLowerCase(java.util.Locale.ROOT), a = after.trim().toLowerCase(java.util.Locale.ROOT);
        switch (name) {
            case "dmg", "powerhit", "magichit": return Amount.DAMAGE;
            case "burn": return Amount.BURN;
            case "heal": return Amount.HEAL;
            case "shield": return a.startsWith("damage") && !b.contains("soak") || a.startsWith("to their") ? Amount.DAMAGE : Amount.SHIELD;
            case "flow", "mana": return Amount.MANA;
            default: break;
        }
        if (a.startsWith("damage") && !b.contains("soak") || a.startsWith("to their")) return Amount.DAMAGE;
        if (a.startsWith("health")) return Amount.HEAL;
        if (a.startsWith("mana")) return Amount.MANA;
        for (String said : new String[]{b, earlier.toLowerCase(java.util.Locale.ROOT)}) {
            if (SHIELDS.matcher(said).find()) return Amount.SHIELD;
            if (HEALS.matcher(said).find()) return Amount.HEAL;
            if (said.contains("damage")) break;
        }
        return Amount.DAMAGE;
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
        return fill(text, numbers, false);
    }

    static String fill(String text, Numbers numbers, boolean marks) {
        StringBuilder all = new StringBuilder();
        for (String sentence : text.split("(?<=[.!?])\\s+")) {
            String f = one(sentence, numbers, marks, all.toString());
            if (f == null) continue;
            if (!all.isEmpty()) all.append(' ');
            all.append(f);
        }
        return all.toString();
    }

    private static String one(String sentence, Numbers numbers, boolean marks, String earlier) {
        Matcher m = PLACE.matcher(sentence);
        StringBuilder out = new StringBuilder();
        while (m.find()) {
            double v = numbers.of(m.group(1)) * (m.group(2) == null ? 1 : Double.parseDouble(m.group(2)));
            if (!Double.isFinite(v)) return null;
            String n = Long.toString(v > 0 ? Math.max(1, Math.round(v)) : 0);
            m.appendReplacement(out, marks ? "" + MARK + amount(m.group(1), sentence.substring(0, m.start()), sentence.substring(m.end()), earlier).letter + n : n);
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

    /** Every short text there is, by where it stands ("forms/Meteor"; a card's are its steps), for a test that reads them all. */
    public Map<String, List<String>> all() {
        return all(false);
    }

    /** The same, or (more) those a second look opens. */
    public Map<String, List<String>> all(boolean more) {
        Map<String, List<String>> out = new LinkedHashMap<>();
        Map<String, Map<String, Text>> parts = new LinkedHashMap<>();
        parts.put("moves", moves);
        parts.put("bases", bases);
        parts.put("forms", forms);
        parts.put("knots", knots);
        parts.put("trophies", trophies);
        parts.forEach((part, texts) -> texts.forEach((name, t) -> out.put(part + "/" + name, more ? t.more() : List.of(t.say()))));
        (more ? stepsMore : steps).forEach((name, l) -> out.put("cards/" + name, l));
        if (!more) words.forEach((name, s) -> out.put("words/" + name, List.of(s)));
        return out;
    }
}
