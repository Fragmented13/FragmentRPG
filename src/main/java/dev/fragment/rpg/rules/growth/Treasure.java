package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Stats;
import dev.fragment.rpg.rules.Unit;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/**
 * What a won fight leaves (Rules.THINGS; Claude's call of Dec 25, 2026, on Angel's words of that morning): weapons, charms, bottles and
 * relics. The Java twin of the reference model's {@code rules/things.py}, which is right wherever the two differ.
 *
 * <p>A thing is data: {@code rpg/things.json} ({@code rules/content/things.json}, copied by {@code export_d20.py}), said as a card is, in
 * {@link Growth}'s words: changes of the hero's own numbers or of a move's fields, and rows of "when, if, do". A weapon and a charm have two
 * steps: found once, and great, once the same is found again. The classes here know parts, never names. This one is the content; what the
 * band has and what a chest lays out for it is {@link Hoard}, what things do in a fight {@link Gear}, and the chest on the road
 * {@link dev.fragment.rpg.rules.Journey}'s.
 */
public final class Treasure {
    public static final String FILE = "rpg/things.json";

    /** The longest a text may be with its number in it, in letters, and its second look, in words. */
    public static final int SAY = 45, MORE = 28;

    /** A weapon is for its class and in its hand, a charm on whoever wears it; a bottle hangs on the band's belt; a relic is everybody's. */
    public enum Kind {
        WEAPON, CHARM, BOTTLE, RELIC;

        public final String word = name().toLowerCase(Locale.ROOT);
    }

    /** At whom a bottle goes: whoever opens it; one of their ranks; everybody at once; one of the fallen. */
    public enum Aim { SELF, ROW, ALL, FALLEN }

    /** One thing. {@link #id} is its name, on the screen too. */
    public static final class Item {
        public final String id;
        public final Kind kind;
        /** A weapon's: the class it is for, and the game's own item it is shown and held as. Null for every other kind (its model goes by its name). */
        public final String cls, item;
        /** A charm's: the classes it suits. */
        public final List<String> who;
        /** A bottle's. */
        public final Aim aim;
        /** This bottle is the potion the rules count (Supplies.potions). */
        public final boolean potion;
        /** A relic's: whose hall it lies in; whether each hero has what it does, or it is done once, by the first of the band. */
        public final String boss;
        public final boolean each;
        /** What a relic does between fights: a cooked meal feeds the band so many times more. */
        public final int meals;
        /** A weapon that lands late, or must be loaded: a free Strike of its bearer's is a plain one. */
        final boolean plain;
        final double often;
        final List<Growth.Change> mods;
        final List<JsonObject> rows;
        final List<Row.Deed> deeds;
        private final String[] say, more;
        private final List<Worth> worth = new ArrayList<>();

        Item(JsonObject o) {
            id = Json.str(o, "id", null);
            kind = Json.word(Kind.class, Json.str(o, "kind", null), "kind");
            cls = Json.str(o, "cls", null);
            item = Json.str(o, "item", null);
            who = Json.has(o, "who") ? Move.words(o.get("who")) : List.of();
            aim = Json.has(o, "aim") ? Json.word(Aim.class, Json.str(o, "aim", null), "aim") : null;
            potion = Json.whole(o, "potion", 0) != 0;
            boss = Json.str(o, "boss", null);
            each = Json.whole(o, "each", 0) != 0;
            meals = Json.whole(Growth.object(o, "road"), "meals", 0);
            plain = "plain".equals(Json.str(o, "free", null));
            often = Json.num(o, "often", 0);
            mods = Growth.changes(o);
            rows = Growth.objects(o, "rows");
            List<Row.Deed> d = new ArrayList<>();
            for (JsonObject x : Growth.objects(o, "do")) d.add(new Row.Deed(x, 1));
            deeds = List.copyOf(d);
            JsonObject great = Json.has(o, "great") ? o.getAsJsonObject("great") : o;
            say = new String[]{Json.str(o, "say", ""), Json.str(great, "say", "")};
            more = new String[]{more(o), more(great)};
            worth.add(Worth.read(o.get("w")));
            worth.add(Worth.read(great.get("w")));
        }

        private static String more(JsonObject o) {
            return String.join(" ", Json.has(o, "more") ? Move.words(o.get("more")) : List.of());
        }

        /** Is there a great one of it: a weapon or a charm, found again. */
        public boolean grows() {
            return steps(kind.word) > 1;
        }

        /** What it is worth to the simulated player in this class's hands, as it is found or great (measured: rules/tools/things_d20.py). */
        public double worth(String cls, boolean great) {
            return worth.get(great ? 1 : 0).of(cls);
        }

        @Override
        public String toString() {
            return id;
        }
    }

    /** One number for whoever has it, or one for each class. */
    private record Worth(double all, Map<String, Double> by) {
        static Worth read(JsonElement w) {
            Map<String, Double> by = new LinkedHashMap<>();
            if (w != null && w.isJsonObject()) for (Map.Entry<String, JsonElement> e : w.getAsJsonObject().entrySet()) by.put(e.getKey(), e.getValue().getAsDouble());
            return new Worth(w != null && w.isJsonPrimitive() ? w.getAsDouble() : 0, by);
        }

        double of(String cls) {
            return by.isEmpty() ? all : by.getOrDefault(cls, 0.0);
        }
    }

    /** A thing somebody has on, at its step: 1, as it is found; 2, the great one. */
    record Worn(Item item, boolean great) {
        int step() {
            return great ? 2 : 1;
        }
    }

    /** How many steps a kind of thing has. */
    static int steps(String kind) {
        return "weapon".equals(kind) || "charm".equals(kind) ? 2 : 1;
    }

    /** What rises out of a chest: which box it is, how many of its things the band takes, and what it asks for, slot by slot (a kind, "any", "worn"). */
    record Plan(String box, int take, List<String> slots) { }

    /** How many bottles the belt holds. */
    public final int belt;
    private final RulesData data;
    private final Map<String, Item> items = new LinkedHashMap<>();
    final Map<String, Plan> chests = new LinkedHashMap<>();
    /** How often each of the three a plain chest may hold comes. */
    final double bottles, charms, weapons;
    private final Item red;
    /** The order in which weapons and charms come into the chests, and how many of each a new player's hold. */
    private final List<String> weaponsIn, charmsIn;
    private final int first;

    /** The things of this jar. Fails on a file that names what the rules do not know. */
    public static Treasure defaults(RulesData data) {
        try (InputStream in = Treasure.class.getClassLoader().getResourceAsStream(FILE)) {
            if (in == null) throw new IllegalStateException(FILE + " is not in the jar");
            return new Treasure(data, JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject());
        } catch (java.io.IOException e) {
            throw new IllegalStateException("cannot read " + FILE, e);
        }
    }

    /** Takes a file of things: refuses it whole, naming everything it cannot play. */
    public Treasure(RulesData data, Reader reader) {
        this(data, JsonParser.parseReader(reader).getAsJsonObject());
    }

    Treasure(RulesData data, JsonObject file) {
        this.data = data;
        List<String> err = errors(data, file);
        if (!err.isEmpty()) throw new IllegalArgumentException(FILE + ": " + String.join("; ", err.subList(0, Math.min(40, err.size()))));
        belt = Json.whole(file, "belt", 3);
        for (Map.Entry<String, JsonElement> e : file.getAsJsonObject("chests").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            chests.put(e.getKey(), new Plan(Json.str(o, "box", null), Json.whole(o, "take", 1), Move.words(o.get("things"))));
        }
        JsonObject k = file.getAsJsonObject("kinds");
        bottles = Json.num(k, "bottle", 0);
        charms = Json.num(k, "charm", 0);
        weapons = Json.num(k, "weapon", 0);
        Item potion = null;
        for (JsonObject o : Growth.objects(file, "things")) {
            Item x = new Item(o);
            items.put(x.id, x);
            if (x.potion) potion = x;
        }
        red = potion;
        JsonObject s = file.getAsJsonObject("stock");
        first = Json.whole(s, "first", 10);
        weaponsIn = Move.words(s.get("weapon"));
        charmsIn = Move.words(s.get("charm"));
    }

    /** The thing of this name, or null. */
    public Item item(String id) {
        return id == null ? null : items.get(id);
    }

    /** The bottle that is a potion. */
    public Item red() {
        return red;
    }

    public Collection<Item> items() {
        return Collections.unmodifiableCollection(items.values());
    }

    /** Every thing of a kind, in the file's order; cls: a weapon's class, null for all. */
    public List<Item> of(Kind kind, String cls) {
        List<Item> out = new ArrayList<>();
        for (Item x : items.values()) if (x.kind == kind && (cls == null || cls.equals(x.cls))) out.add(x);
        return out;
    }

    /**
     * The weapons and charms, by name, in the chests of a player who has walked so many lands, won or lost: the first of each at the start, one of each
     * more after every land, until all are in. (Bottles and relics are always in.)
     */
    public Set<String> stock(int lands) {
        Set<String> out = new LinkedHashSet<>(weaponsIn.subList(0, Math.min(weaponsIn.size(), first + lands)));
        out.addAll(charmsIn.subList(0, Math.min(charmsIn.size(), first + lands)));
        return out;
    }

    /** What joins these next: the first weapon and the first charm in that order that are not in yet; fewer once all are. */
    public List<Item> next(Collection<String> in) {
        List<Item> out = new ArrayList<>();
        for (List<String> order : List.of(weaponsIn, charmsIn)) order.stream().filter(x -> !in.contains(x)).findFirst().ifPresent(x -> out.add(item(x)));
        return out;
    }

    // ================================================================================= what a player reads

    /** Its name as it lies there: with "Great" before it for the great one. */
    public static String called(Item x, boolean great) {
        return great ? "Great " + x.id : x.id;
    }

    /** What it does, at a glance, for this hero: its number is that hero's. */
    public String say(Rules k, Item x, boolean great, Unit u) {
        return filled(x.say[great ? 1 : 0], number(k, x, great ? 2 : 1, u));
    }

    /** ... and the second look. */
    public String more(Rules k, Item x, boolean great, Unit u) {
        return filled(x.more[great ? 1 : 0], number(k, x, great ? 2 : 1, u));
    }

    private static String filled(String text, Integer n) {
        return n == null ? text : text.replace("{n}", n.toString());
    }

    /** The number its text gives for this hero, null if it has none: of a weapon what one full blow of its Strike does; else what its first verb with a number does. */
    Integer number(Rules k, Item x, int step, Unit u) {
        double strike = (Dice.bolt(k, u) ? k.STRIKE_MAGIC * u.magic : u.power) * data.strike().mult * u.out, v = strike;
        boolean any = false;
        for (Growth.Change m : x.mods) {
            if (!m.key.equals("mult@Strike") && !m.key.equals("each@Strike")) continue;
            v *= m.at(step).getAsDouble();
            any = true;
        }
        if (any) return Stats.round(v);
        List<Row.Deed> all = new ArrayList<>();
        for (Row r : Row.at(x.id, x.rows, step)) all.addAll(r.deeds);
        all.addAll(x.deeds);
        for (Row.Deed d : all) {
            if (d.verb == Words.Verb.GULP) return Stats.round(k.POTION * u.maxHp);
            if (d.x == null) continue;
            Double of = switch (d.verb) {
                case STRIKE -> strike;
                case IGNITE -> Gear.best(u);
                case ROUSE, STORE -> null;
                default -> switch (d.of) {
                    case "best" -> Gear.best(u);
                    case "health" -> (double) u.maxHp;
                    case "flow" -> u.flow;
                    default -> null;
                };
            };
            if (of != null) return Stats.round(d.x * of);
        }
        return null;
    }

    // ================================================================================= the validator

    private static final Set<String> FIELDS = Set.of("id", "kind", "cls", "item", "who", "say", "more", "great", "mods", "rows", "free", "each", "boss", "road",
            "aim", "often", "do", "potion", "w");
    private static final Set<String> SLOTS = Set.of("weapon", "charm", "bottle", "relic", "any", "worn");
    /** What a row of START may do: a fight begins with nobody's fall. */
    private static final Set<String> AT_START = Set.of("status", "ignite", "shield", "sig", "hide", "first", "taunt", "empty");

    /** Everything in a file of things the rules cannot play (the model's things.errors). */
    public static List<String> errors(RulesData data, JsonObject file) {
        List<String> err = new ArrayList<>();
        for (Map.Entry<String, JsonElement> e : Growth.object(file, "chests").entrySet()) {
            JsonObject o = e.getValue().getAsJsonObject();
            if (!Set.of("wood", "iron", "gold").contains(Json.str(o, "box", "")) || !Json.has(o, "things") || !SLOTS.containsAll(Move.words(o.get("things")))
                    || Json.whole(o, "take", 0) < 1 || Json.whole(o, "take", 0) > Move.words(o.get("things")).size()) err.add("chest " + e);
        }
        for (String c : List.of("fight", "elite", "mini", "boss")) if (!Growth.object(file, "chests").has(c)) err.add("no chest for " + c);
        JsonObject kinds = Growth.object(file, "kinds");
        if (!kinds.keySet().equals(Set.of("bottle", "charm", "weapon")) || kinds.entrySet().stream().anyMatch(e -> e.getValue().getAsDouble() <= 0) || Json.whole(file, "belt", 0) < 1) err.add("kinds or belt");
        Set<String> seen = new HashSet<>();
        int potions = 0;
        for (JsonObject x : Growth.objects(file, "things")) {
            String id = Json.str(x, "id", null), at = "thing " + id, kind = Json.str(x, "kind", "");
            if (id == null || !seen.add(id) || data.has(id) || data.growth().card(id) != null || data.growth().form(id) != null) err.add(at + ": an id of its own");
            Set<String> odd = new TreeSet<>(x.keySet());
            odd.removeAll(FIELDS);
            if (!odd.isEmpty() || Words.find(Kind.class, kind) == null) {
                err.add(at + ": kind '" + kind + "', fields " + odd);
                continue;
            }
            texts(at, x, err);
            if (Json.has(x, "great")) texts(at + " great", x.getAsJsonObject("great"), err);
            if (steps(kind) == 2 != Json.has(x, "great")) err.add(at + ": a " + kind + "'s steps");
            boolean weapon = kind.equals("weapon"), charm = kind.equals("charm"), bottle = kind.equals("bottle"), relic = kind.equals("relic");
            if (weapon != x.has("cls") || weapon != x.has("item") || charm != x.has("who") || relic != x.has("boss") || relic != x.has("each")
                    || bottle != (x.has("aim") && x.has("often"))) err.add(at + ": a " + kind + "'s own fields");
            List<String> classes = new ArrayList<>(Json.has(x, "who") ? Move.words(x.get("who")) : List.of());
            if (weapon) classes.add(Json.str(x, "cls", ""));
            for (String c : classes) if (!hero(data, c)) err.add(at + ": class '" + c + "'");
            if (relic && dev.fragment.rpg.rules.foes.Foes.defaults().creature(Json.str(x, "boss", "")) == null) err.add(at + ": boss '" + Json.str(x, "boss", "") + "'");
            if (bottle && Words.find(Aim.class, Json.str(x, "aim", "")) == null || x.has("free") && !Json.str(x, "free", "").equals("plain")
                    || !Set.of("meals").containsAll(Growth.object(x, "road").keySet())) err.add(at + ": aim, free or road");
            if (bottle != x.has("do") || bottle && (x.has("rows") || x.has("mods")) || !(x.has("do") || x.has("rows") || x.has("mods") || x.has("road"))) {
                err.add(at + ": it does nothing, or what it does is said in the wrong place");
            }
            for (JsonObject r : Growth.objects(x, "rows")) {
                if (!Json.str(r, "when", "").equals("start")) continue;
                for (JsonObject d : Growth.objects(r, "do")) if (!AT_START.contains(Json.str(d, "verb", ""))) err.add(at + ": a fight cannot start so");
            }
            potions += Json.whole(x, "potion", 0);
        }
        if (potions != 1) err.add("one bottle is the potion");
        for (String kind : List.of("weapon", "charm")) {
            List<String> in = Json.has(file, "stock") ? new ArrayList<>(Move.words(file.getAsJsonObject("stock").get(kind))) : new ArrayList<>(), has = new ArrayList<>();
            for (JsonObject x : Growth.objects(file, "things")) if (kind.equals(Json.str(x, "kind", ""))) has.add(Json.str(x, "id", ""));
            Collections.sort(in);
            Collections.sort(has);
            if (!in.equals(has)) err.add("stock: every " + kind + " once");
        }
        JsonObject own = new JsonObject();
        own.add("things", file.get("things"));
        err.addAll(Growth.errors(data, own));
        return err;
    }

    private static void texts(String at, JsonObject x, List<String> err) {
        String say = Json.str(x, "say", ""), more = Json.has(x, "more") ? String.join(" ", Move.words(x.get("more"))) : "";
        int letters = say.replace("{n}", "88").length(), words = more.isEmpty() ? 0 : more.trim().split("\\s+").length;
        if (say.isEmpty() || letters > SAY) err.add(at + ": say is " + letters + " letters, " + SAY + " at most");
        if (words == 0 || words > MORE) err.add(at + ": more is " + words + " words, " + MORE + " at most");
        if ((say + more).contains("%") || (say + more).contains(" percent")) err.add(at + ": a percentage");
    }

    private static boolean hero(RulesData data, String cls) {
        try {
            return data.hero(cls) != null;
        } catch (IllegalArgumentException e) {
            return false;
        }
    }
}
