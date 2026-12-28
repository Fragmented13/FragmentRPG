package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.growth.Treasure;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * What a band sets out with from home (the model's pack, rules/base.py): what the places have opened, and what was chosen of it at the table by
 * the gate. Chosen things are named by their ids; heroes by their seats in the band.
 *
 * @param open     the switches the places have turned on ({@link BaseData#opened})
 * @param first    a hero's first spell, where another than its class's (a journey's start alone)
 * @param form     the spell that starts evolved, or null (a journey's start alone)
 * @param meals    what is eaten before setting out: it lasts until the band is home again
 * @param turn     what the lighthouse turns one fight of the land into, or null
 * @param bottles  bottles taken along, by id
 * @param weapons  a weapon a hero starts with, by seat
 * @param relics   relics taken along
 * @param lands    so many lands were walked, won or lost, when it was packed: what is in the chests ({@link dev.fragment.rpg.rules.growth.Treasure#stock}); -1: everything
 * @param burdens  burdens taken up
 */
public record HomePack(Map<String, Integer> open, Map<Integer, String> first, Evolved form, List<String> meals, String turn, List<String> bottles, Map<Integer, String> weapons,
                   List<String> relics, int lands, List<String> burdens) {
    /** A spell of the hero in a seat, in the form it has from the start. */
    public record Evolved(int seat, String spell, String form) { }

    /** A bottle that is a potion, as long as the belt knows no others. */
    public static final String RED = "Red Bottle";

    /** Nothing chosen and nothing opened: a journey with it is a journey without. */
    public static final HomePack EMPTY = new HomePack(Map.of(), Map.of(), null, List.of(), null, List.of(), Map.of(), List.of(), -1, List.of());

    public HomePack {
        open = Map.copyOf(open);
        first = Map.copyOf(first);
        weapons = Map.copyOf(weapons);
        meals = List.copyOf(meals);
        bottles = List.copyOf(bottles);
        relics = List.copyOf(relics);
        burdens = List.copyOf(burdens);
    }

    public int open(String what) {
        return open.getOrDefault(what, 0);
    }

    public HomePack opened(Map<String, Integer> now) {
        return new HomePack(now, first, form, meals, turn, bottles, weapons, relics, lands, burdens);
    }

    public HomePack withFirst(Map<Integer, String> now) {
        return new HomePack(open, now, form, meals, turn, bottles, weapons, relics, lands, burdens);
    }

    public HomePack withForm(Evolved now) {
        return new HomePack(open, first, now, meals, turn, bottles, weapons, relics, lands, burdens);
    }

    public HomePack withMeals(List<String> now) {
        return new HomePack(open, first, form, now, turn, bottles, weapons, relics, lands, burdens);
    }

    public HomePack withTurn(String now) {
        return new HomePack(open, first, form, meals, now, bottles, weapons, relics, lands, burdens);
    }

    public HomePack withBottles(List<String> now) {
        return new HomePack(open, first, form, meals, turn, now, weapons, relics, lands, burdens);
    }

    public HomePack withWeapons(Map<Integer, String> now) {
        return new HomePack(open, first, form, meals, turn, bottles, now, relics, lands, burdens);
    }

    public HomePack withRelics(List<String> now) {
        return new HomePack(open, first, form, meals, turn, bottles, weapons, now, lands, burdens);
    }

    public HomePack withBurdens(List<String> now) {
        return new HomePack(open, first, form, meals, turn, bottles, weapons, relics, lands, now);
    }

    public HomePack withLands(int now) {
        return new HomePack(open, first, form, meals, turn, bottles, weapons, relics, now, burdens);
    }

    // ---- kept

    public JsonObject toJson() {
        JsonObject o = new JsonObject();
        JsonObject switches = new JsonObject();
        new TreeMap<>(open).forEach(switches::addProperty);
        o.add("open", switches);
        if (!first.isEmpty()) o.add("first", bySeat(first));
        if (form != null) {
            JsonObject f = new JsonObject();
            f.addProperty("seat", form.seat);
            f.addProperty("spell", form.spell);
            f.addProperty("form", form.form);
            o.add("form", f);
        }
        if (!meals.isEmpty()) o.add("meals", words(meals));
        if (turn != null) o.addProperty("turn", turn);
        if (!bottles.isEmpty()) o.add("bottles", words(bottles));
        if (!weapons.isEmpty()) o.add("weapons", bySeat(weapons));
        if (!relics.isEmpty()) o.add("relics", words(relics));
        if (lands >= 0) o.addProperty("lands", lands);
        if (!burdens.isEmpty()) o.add("burdens", words(burdens));
        return o;
    }

    public static HomePack read(JsonObject o) {
        Map<String, Integer> open = new LinkedHashMap<>();
        if (Json.has(o, "open")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("open").entrySet()) open.put(e.getKey(), e.getValue().getAsInt());
        Evolved f = null;
        if (Json.has(o, "form")) {
            JsonObject x = o.getAsJsonObject("form");
            f = new Evolved(Json.whole(x, "seat", 0), Json.str(x, "spell", ""), Json.str(x, "form", ""));
        }
        return new HomePack(open, seats(o, "first"), f, RoadBook.strings(o, "meals"), Json.str(o, "turn", null), RoadBook.strings(o, "bottles"), seats(o, "weapons"),
                RoadBook.strings(o, "relics"), Json.whole(o, "lands", -1), RoadBook.strings(o, "burdens"));
    }

    static JsonObject bySeat(Map<Integer, String> m) {
        JsonObject o = new JsonObject();
        new TreeMap<>(m).forEach((s, x) -> o.addProperty(Integer.toString(s), x));
        return o;
    }

    static Map<Integer, String> seats(JsonObject o, String key) {
        Map<Integer, String> out = new TreeMap<>();
        if (Json.has(o, key)) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject(key).entrySet()) out.put(Integer.parseInt(e.getKey()), e.getValue().getAsString());
        return out;
    }

    static JsonArray words(List<String> list) {
        JsonArray a = new JsonArray();
        list.forEach(a::add);
        return a;
    }

    // ---- in words, for a tester and the simulator (the model's base.words)

    private static final Map<String, Integer> HALF = Map.of("yard", 1, "forge", 2, "library", 2, "kitchen", 2, "still", 1, "hall", 1, "ship", 2, "light", 1);
    private static final List<String> WORDS = List.of("base", "meals", "turn", "burdens", "bottles", "weapons", "relics", "lands", "first", "form");

    /** Is this word of a command one of a pack's? */
    public static boolean word(String s) {
        int eq = s.indexOf('=');
        return eq > 0 && WORDS.contains(s.substring(0, eq));
    }

    /** The levels a word names: none, half, all, or yard:3,forge:1 and so on. */
    public static Map<String, Integer> levels(String v) {
        Map<String, Integer> out = new LinkedHashMap<>();
        if (v.equals("all")) BaseData.defaults().places.keySet().forEach(x -> out.put(x, 3));
        else if (v.equals("half")) out.putAll(HALF);
        else if (!v.equals("none")) for (String x : v.split(",")) out.put(x.substring(0, x.indexOf(':')), Integer.parseInt(x.substring(x.indexOf(':') + 1)));
        return out;
    }

    /**
     * The pack these words name: base=none, half, all, or yard:3,forge:1 and so on; meals=soup+tea; turn=shrine; burdens=haste+dice; bottles=2 (red ones)
     * or Red_Bottle+Firepot; weapons=Tank:Heavy_Mace,Mage:Quick_Wand; relics=Feast_Bell; lands=4; first=Mage:Frost_Bolt; form=Mage:Fireball:Fire_Hawk. Null
     * when there is none.
     *
     * @param heroes the band's classes, by their seats
     */
    public static HomePack words(List<String> said, List<String> heroes) {
        if (said.stream().noneMatch(HomePack::word)) return null;
        HomePack p = EMPTY;
        for (String s : said) {
            if (!word(s)) continue;
            String v = s.substring(s.indexOf('=') + 1);
            List<String> each = Arrays.stream(v.split("\\+")).filter(x -> !x.isEmpty()).toList();
            switch (s.substring(0, s.indexOf('='))) {
                case "base" -> p = p.opened(BaseData.defaults().opened(levels(v)));
                case "meals" -> p = p.withMeals(each);
                case "turn" -> p = p.withTurn(v);
                case "burdens" -> p = p.withBurdens(each);
                case "bottles" -> p = p.withBottles(v.chars().allMatch(Character::isDigit) ? java.util.Collections.nCopies(Integer.parseInt(v), RED) : spoken(each));
                case "relics" -> p = p.withRelics(spoken(each));
                case "lands" -> p = p.withLands(Integer.parseInt(v));
                case "first" -> p = p.withFirst(seated(v, heroes));
                case "weapons" -> p = p.withWeapons(seated(v, heroes));
                default -> {
                    String[] x = v.replace('_', ' ').split(":");
                    p = p.withForm(new Evolved(seat(heroes, x[0]), x[1], x[2]));
                }
            }
        }
        return p;
    }

    private static List<String> spoken(List<String> words) {
        return words.stream().map(x -> x.replace('_', ' ')).toList();
    }

    private static Map<Integer, String> seated(String v, List<String> heroes) {
        Map<Integer, String> m = new TreeMap<>();
        for (String x : v.split(",")) m.put(seat(heroes, x.substring(0, x.indexOf(':'))), x.substring(x.indexOf(':') + 1).replace('_', ' '));
        return m;
    }

    private static int seat(List<String> heroes, String cls) {
        int s = heroes.indexOf(cls);
        if (s < 0) throw new IllegalArgumentException("nobody of this band is a " + cls);
        return s;
    }

    /** Why this band cannot set out with it: what is not opened, not known, or no spell of the hero's; empty: it can. begins: a journey's start, where first spells and a form count. */
    public List<String> problems(Rules k, RulesData data, List<UnitDef> heroes, boolean begins) {
        List<String> out = new ArrayList<>();
        BaseData d = BaseData.defaults();
        if (begins && !first.isEmpty() && open("first") == 0) out.add("nobody chooses a first spell without a library");
        if (begins) first.forEach((s, n) -> {
            if (s >= heroes.size() || heroes.get(s).kit.stream().noneMatch(l -> l.skill.name.equals(n) && !l.skill.strike)) out.add("seat " + s + " cannot begin with " + n);
        });
        if (begins && form != null) {
            if (open("form") == 0) out.add("no spell starts evolved yet");
            var f = data.growth().form(form.form);
            if (form.seat >= heroes.size() || f == null || !f.base.equals(form.spell) || !startsWith(heroes.get(form.seat), first.get(form.seat)).contains(form.spell)) {
                out.add("seat " + form.seat + " cannot start with " + form.spell + " as " + form.form);
            }
        }
        for (String m : meals) if (!d.meals.containsKey(m) || d.meals.get(m).of() > open("meals")) out.add("there is no " + m + " yet");
        if (meals.size() > open("eats") || new HashSet<>(meals).size() < meals.size()) out.add(meals.size() + " meals are too many");
        if (turn != null && (open("turn") == 0 || d.turns.stream().noneMatch(t -> t.id().equals(turn)))) out.add("no fight is turned into " + turn);
        if (bottles.size() > open("bottles")) out.add(bottles.size() + " bottles are too many");
        if (weapons.size() > open("weapons") || !k.things() && !weapons.isEmpty()) out.add(weapons.size() + " weapons are too many");
        if (relics.size() > open("relics") || !k.things() && !relics.isEmpty()) out.add(relics.size() + " relics are too many");
        if (k.things()) {
            Treasure all = data.treasure();
            weapons.forEach((s, w) -> {
                if (s >= heroes.size() || all.item(w) == null || !heroes.get(s).name.equals(all.item(w).cls)) out.add("seat " + s + " cannot hold " + w);
            });
            for (String b : bottles) if (all.item(b) == null || all.item(b).kind != Treasure.Kind.BOTTLE) out.add("no bottle is " + b);
            for (String r : relics) if (all.item(r) == null || all.item(r).kind != Treasure.Kind.RELIC) out.add("no relic is " + r);
        }
        for (String b : burdens) if (!d.burdens.containsKey(b)) out.add("no burden is " + b);
        return out;
    }

    /** The spells a hero can have evolved from the start: the first it learns, and its Signature. */
    public static List<String> startsWith(UnitDef hero, String first) {
        if (first == null) for (UnitDef.Learn l : hero.kit) if (l.level == 1 && !l.skill.strike) first = l.skill.name;
        return first == null ? List.of(hero.sig.name) : List.of(first, hero.sig.name);
    }
}
