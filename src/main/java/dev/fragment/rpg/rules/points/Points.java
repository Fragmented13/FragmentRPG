package dev.fragment.rpg.rules.points;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Param;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.Unit;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Attribute points (Rules.POINTS; Claude's call of Dec 25, 2026, on Angel's words of that day: "Like giving plus 1 strength to the warrior/
 * attribute points?"): one point a level for each hero, placed by the player in one of six attributes, in place of the three hidden ones a
 * level; at 3, 6 and 10 points of one the hero learns something that changes how he is played. The twin of the reference model's
 * {@code rules/points.py}, which is right wherever the two differ; what the steps do in a fight is growth's ({@code growth.Learned}).
 *
 * <p>The content is {@code rpg/points.json} ({@code rules/content/points.json}, copied by {@code export_d20.py}); what one point is worth is
 * Rules.PT.
 */
public final class Points {
    public static final String FILE = "rpg/points.json";
    /** The points of an attribute that bring a step. */
    public static final List<Integer> AT = List.of(3, 6, 10);

    /** One change a step makes: a number of the hero's by the model's name of it; each: so much for every point placed in the attribute. */
    record Change(String key, String op, double value, boolean each) { }

    /**
     * What an attribute teaches at so many points. say: what it does, for a phone, {@link #N} where its number goes; more: the second look;
     * shows: which of its numbers that is, null for none.
     */
    public record Step(Attribute of, int at, String id, String say, String more, String shows, List<Change> changes) {
        /** Its number with so many points placed (0: it shows none). */
        public double number(int points) {
            for (Change c : changes) if (c.key.equals(shows)) return c.each ? c.value * points : c.value;
            return 0;
        }

        /** What it changes with so many points placed, as a card of one step writes it. */
        public JsonObject asCard(int points) {
            JsonArray mods = new JsonArray();
            for (Change c : changes) {
                JsonObject m = new JsonObject();
                m.addProperty("key", c.key);
                JsonArray v = new JsonArray();
                v.add(c.each ? c.value * points : c.value);
                m.add(c.op, v);
                mods.add(m);
            }
            JsonObject o = new JsonObject();
            o.add("mods", mods);
            return o;
        }
    }

    /** What a hero keeps between journeys (home.Mastery): the experience of a stop behind it and of a land won, and how much each level takes in all. */
    public record Mastered(int stop, int land, List<Integer> levels) { }

    /** Where a step's number stands in its text. */
    public static final String N = "{n}";

    private record Run(Attribute of, int points) { }

    private final Map<Attribute, String> names = new EnumMap<>(Attribute.class);
    private final Map<Attribute, List<Step>> steps = new EnumMap<>(Attribute.class);
    private final Map<String, Attribute> first = new LinkedHashMap<>();
    private final Map<String, List<Run>> plan = new LinkedHashMap<>();
    private final Map<String, String> titles = new LinkedHashMap<>();
    private final Mastered mastery;

    private static volatile Points jar;

    /** The points file of this jar. */
    public static Points defaults() {
        Points p = jar;
        if (p != null) return p;
        try (InputStream in = Points.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            return jar = new Points(JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
    }

    Points(JsonObject file) {
        for (JsonElement e : file.getAsJsonArray("attributes")) {
            JsonObject o = e.getAsJsonObject();
            Attribute a = attribute(Json.str(o, "id", null));
            names.put(a, Json.str(o, "name", null));
            List<Step> all = new ArrayList<>();
            for (JsonElement x : o.getAsJsonArray("steps")) {
                JsonObject s = x.getAsJsonObject();
                List<Change> changes = new ArrayList<>();
                for (JsonElement m : s.getAsJsonArray("mods")) {
                    JsonObject c = m.getAsJsonObject();
                    boolean each = c.has("each");
                    String op = c.has("add") ? "add" : "set";
                    changes.add(new Change(Json.str(c, "key", null), op, c.get(each ? "each" : op).getAsDouble(), each));
                }
                all.add(new Step(a, Json.whole(s, "at", 0), Json.str(s, "id", null), Json.str(s, "say", ""), Json.str(s, "more", ""), Json.str(s, "shows", null), List.copyOf(changes)));
            }
            if (!all.stream().map(Step::at).toList().equals(AT)) throw new IllegalArgumentException(FILE + ": the steps of " + a.word);
            steps.put(a, List.copyOf(all));
        }
        if (names.size() != Attribute.values().length) throw new IllegalArgumentException(FILE + " leaves out an attribute");
        for (Map.Entry<String, JsonElement> e : file.getAsJsonObject("first").entrySet()) first.put(e.getKey(), attribute(e.getValue().getAsString()));
        for (Map.Entry<String, JsonElement> e : file.getAsJsonObject("plan").entrySet()) {
            List<Run> runs = new ArrayList<>();
            for (JsonElement x : e.getValue().getAsJsonArray()) runs.add(new Run(attribute(x.getAsJsonArray().get(0).getAsString()), x.getAsJsonArray().get(1).getAsInt()));
            plan.put(e.getKey(), List.copyOf(runs));
        }
        for (Map.Entry<String, JsonElement> e : file.getAsJsonObject("titles").entrySet()) titles.put(e.getKey(), e.getValue().getAsString());
        JsonObject m = file.getAsJsonObject("mastery");
        List<Integer> levels = new ArrayList<>();
        for (int x : Json.wholes(m.get("levels"), "levels")) levels.add(x);
        mastery = new Mastered(Json.whole(m, "stop", 0), Json.whole(m, "land", 0), List.copyOf(levels));
    }

    private static Attribute attribute(String word) {
        Attribute a = Attribute.of(word);
        if (a == null) throw new IllegalArgumentException(FILE + ": no attribute is named " + word);
        return a;
    }

    // ================================================================================= what is read

    /** An attribute's name on the screen. */
    public String name(Attribute a) {
        return names.get(a);
    }

    /** What an attribute teaches, at {@link #AT} points of it. */
    public List<Step> steps(Attribute a) {
        return steps.get(a);
    }

    /** The step so many points of an attribute have just brought; null: none. */
    public Step reached(Attribute a, int points) {
        for (Step s : steps.get(a)) if (s.at == points) return s;
        return null;
    }

    /** The next step past so many points of an attribute; null: it has them all. */
    public Step next(Attribute a, int points) {
        for (Step s : steps.get(a)) if (s.at > points) return s;
        return null;
    }

    /** The steps these points have brought, an attribute after the other. */
    public List<Step> learned(Placed p) {
        List<Step> out = new ArrayList<>();
        for (Attribute a : Attribute.values()) for (Step s : steps.get(a)) if (p.of(a) >= s.at) out.add(s);
        return out;
    }

    /**
     * What a hero with these points is called ("the Gambler"), the same for every class: by the two attributes it has the most in, the earlier shown first
     * of equals; by one while all are in that one; null before the first.
     */
    public String title(Placed p) {
        Attribute one = null, two = null;
        for (Attribute a : Attribute.values()) {
            if (p.of(a) == 0) continue;
            if (one == null || p.of(a) > p.of(one)) {
                two = one;
                one = a;
            } else if (two == null || p.of(a) > p.of(two)) {
                two = a;
            }
        }
        if (one == null) return null;
        if (two == null) return titles.get(one.word);
        return titles.get(one.ordinal() < two.ordinal() ? one.word + " " + two.word : two.word + " " + one.word);
    }

    /** The numbers of what a hero keeps between journeys. */
    public Mastered mastery() {
        return mastery;
    }

    /** The attribute of a class: what its raised tile names before the hero has placed any. */
    public Attribute first(String cls) {
        return first.getOrDefault(cls, Attribute.VITALITY);
    }

    /** The tile that stands ready for a hero: the attribute it placed last, at first its class's own. */
    public Attribute ready(String cls, Placed p) {
        return p != null && p.last != null ? p.last : first(cls);
    }

    /** Does this class fight with a weapon (its Strike is a blow of one), or with spells? */
    public static boolean fightsWith(String cls) {
        return !cls.equals("Mage") && !cls.equals("Healer") && !cls.equals("Skald");
    }

    // ================================================================================= who has how many

    /** The points each hero gets on the way from one level to another: one a level, none for a level from before there were any. */
    public static int due(int since, int from, int to) {
        return Math.max(0, to - Math.max(from, since));
    }

    /** The points a hero of this level shares out by its class's weights: as ever up to the level points began at, PT.AUTO a level from there. */
    public static int hidden(Rules k, int level, int since) {
        int old = Math.min(level, since);
        return k.HERO_BASE + k.PER_LEVEL * (old - 1) + Unit.gear(k, old) + (int) (k.PT.get("AUTO", 0) * (level - old));
    }

    /**
     * Where the simulated player puts a hero's next point. Rules.PLACE: nothing or "plan", its class's plan; "first", the tile that stands ready;
     * "even", the one it has least of among those that suit it; an attribute alone, or a list as "might3,vitality3,luck"; "Tank:luck;Mage:even":
     * those two so, everybody else by the plan.
     */
    public Attribute chosen(Rules k, String cls, Placed p) {
        String way = k.PLACE == null || k.PLACE.isEmpty() ? "plan" : k.PLACE;
        if (way.contains(":")) {
            String his = "plan";
            for (String w : way.split(";")) if (w.startsWith(cls + ":")) his = w.substring(cls.length() + 1);
            way = his;
        }
        if (way.equals("first")) return ready(cls, p);
        if (way.equals("even")) {
            Attribute not = fightsWith(cls) ? Attribute.MIND : Attribute.MIGHT, least = null;
            for (Attribute a : Attribute.values()) if (a != not && (least == null || p.of(a) < p.of(least))) least = a;
            return least;
        }
        List<Run> runs = plan.get(cls);
        if (!way.equals("plan")) {
            runs = new ArrayList<>();
            for (String w : way.split(",")) {
                String word = w.replaceAll("\\d+$", "");
                runs.add(new Run(attribute(word), word.length() < w.length() ? Integer.parseInt(w.substring(word.length())) : 99));
            }
        }
        int n = p.total();
        for (Run r : runs) {
            if (n < r.points) return r.of;
            n -= r.points;
        }
        return runs.get(runs.size() - 1).of;
    }

    /** What a hero of this level has placed by its class's plan: one met outside a run. */
    public Placed planned(Rules k, String cls, int level) {
        Placed p = new Placed();
        for (int i = Math.max(0, level - 1) + (int) k.PT.get("START", 0); i > 0; i--) p.add(chosen(k, cls, p));
        return p;
    }

    /** A hero's own numbers with what it has placed; its cards' and its trophy's changes come on top ({@link Unit#restat}). */
    public static void put(Rules k, Unit u, Placed p) {
        if (u.raw == null) u.raw = new double[]{u.power, u.magic, u.baseHp, u.baseMana, u.flow, u.baseFlips, u.baseSides};
        boolean arm = fightsWith(u.name);
        int might = p.of(Attribute.MIGHT), mind = p.of(Attribute.MIND);
        u.power = u.raw[0] + (arm ? k.PT.get("MIGHT", 0) * might : 0);
        u.magic = u.raw[1] + (arm ? 0 : k.PT.get("MIND", 0) * mind);
        u.arm = arm ? 0 : k.PT.get("ARM", 0) * might;
        u.mail = arm ? k.PT.get("MAIL", 0) * mind : 0;
        u.baseHp = (int) u.raw[2] + (int) k.PT.get("HEALTH", 0) * p.of(Attribute.VITALITY);
        u.baseMana = u.raw[3] + k.PT.get("MANA", 0) * p.of(Attribute.SPIRIT);
        u.flow = u.raw[4] + k.PT.get("FLOW", 0) * p.of(Attribute.SPIRIT);
        u.baseFlips = (int) u.raw[5] + (int) k.PT.get("FLIP", 0) * p.of(Attribute.LUCK);
        u.baseSides = (int) u.raw[6] + (int) k.PT.get("SIDE", 0) * p.of(Attribute.AGILITY);
    }

    /** Is this the name of a number a step may change: one of the hero's own stats (growth's own are its enum's)? */
    static boolean stat(String key) {
        return Param.STATS.contains(key);
    }
}
