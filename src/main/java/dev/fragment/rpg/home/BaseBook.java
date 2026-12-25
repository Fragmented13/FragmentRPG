package dev.fragment.rpg.home;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.BaseData;
import dev.fragment.rpg.rules.HomePack;

import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

/**
 * What a player's base is worth: the stores, the levels of its places, everything found and beaten so far, the pack of last time, Amos's deeds, the ship's
 * errands and the hall's gifts. It is a part of {@link HomeBook} and is kept in the same file; nothing in it can be lost, and no price rises with what was
 * bought. Plain rules with no game in them: whoever shows it asks, and does one thing with one call.
 */
public final class BaseBook implements Base {
    /** The kinds {@link #found} knows. A spell is written "Mage: Frost Bolt", a form by its name. */
    public static final List<String> KINDS = List.of("weapon", "charm", "bottle", "relic", "boss", "foe", "spell", "form");
    /** Of these a new one is a new entry in the hall's book. */
    private static final List<String> ENTRIES = List.of("foe", "boss", "weapon", "charm", "bottle", "relic");

    private final BaseData d = BaseData.defaults();
    private final int[] stuff = new int[d.stuff.size()];
    private final Map<String, Integer> levels = new LinkedHashMap<>();
    private final Map<String, Set<String>> found = new LinkedHashMap<>();
    private HomePack pack = HomePack.EMPTY;
    /** Lands walked to their end, won or lost; journeys won; the last homecoming that was laid down (a journey's number and its land). */
    private int lands, won;
    private long run;
    private int land;
    /** The deeds that are done, by id; how far each open one is. */
    private final Set<String> done = new LinkedHashSet<>();
    private final Map<String, Integer> far = new TreeMap<>();
    /** What each boat is out for, by kind of stuff; "": whatever it finds. */
    private final List<String> boats = new ArrayList<>();
    /** So many gifts were handed over; what each hero wears of them, by class and kind. */
    private int gifts;
    private final Map<String, Map<String, String>> wears = new TreeMap<>();
    /** What was looked at since it was new: a place with its level ("forge:2"), a station. */
    private final Set<String> looked = new LinkedHashSet<>();
    /** Home's stages that have come in by now (home.json's keys). Not kept: whoever reads the book says it. */
    private Set<String> moored = Set.of();

    // ================================================================================= the stores

    /** Timber, stone, crystal. */
    public int[] stores() {
        return stuff.clone();
    }

    /** More of it, or less; never under nothing. */
    public void add(int[] more) {
        for (int i = 0; i < stuff.length; i++) stuff[i] = Math.max(0, stuff[i] + more[i]);
        for (int x : more) if (x > 0) looked.remove("board");
    }

    /** Pockets' stall: so many of one kind ({@link BaseData#swap}) for one of another. False: there are not enough. */
    public boolean swap(int from, int to) {
        if (from == to || stuff[from] < d.swap) return false;
        stuff[from] -= d.swap;
        stuff[to]++;
        looked.remove("board");
        return true;
    }

    // ================================================================================= the places

    /** What of home has come in on the water by now ({@link HomePlan#stages}' keys): the ship and the lighthouse have their plots with it. */
    public void moored(Collection<String> stages) {
        moored = Set.copyOf(stages);
    }

    /** Is its plot there? */
    public boolean here(String place) {
        BaseData.Place p = d.places.get(place);
        if (p != null) return p.moors() == null || moored.contains(p.moors());
        return !place.equals("stall") || moored.contains("village");
    }

    @Override
    public int level(String place) {
        BaseData.Place p = d.places.get(place);
        return p == null ? 0 : Math.max(p.stands(), levels.getOrDefault(place, 0));
    }

    /** The level that can be built there next; null at the top. */
    public BaseData.Level next(String place) {
        BaseData.Place p = d.places.get(place);
        return p == null || level(place) >= p.levels().size() ? null : p.levels().get(level(place));
    }

    /** How much of each kind is still missing for the next level there; all 0: it can be paid. Null at the top. */
    public int[] missing(String place) {
        BaseData.Level l = next(place);
        if (l == null) return null;
        int[] out = new int[stuff.length];
        for (int i = 0; i < out.length; i++) out[i] = Math.max(0, l.price()[i] - stuff[i]);
        return out;
    }

    public boolean can(String place) {
        int[] m = here(place) ? missing(place) : null;
        if (m == null) return false;
        for (int x : m) if (x > 0) return false;
        return true;
    }

    /** The places of which the next level can be built now, in the board's order. */
    public List<String> buildable() {
        return PLACES.stream().filter(this::can).toList();
    }

    /** Pays for a place's next level, and it stands. The level it has now. */
    public int build(String place) {
        if (!can(place)) throw new IllegalArgumentException(place + " cannot be built now");
        int[] price = next(place).price();
        for (int i = 0; i < stuff.length; i++) stuff[i] -= price[i];
        levels.put(place, level(place) + 1);
        while (boats.size() < open("boats")) boats.add("");
        return level(place);
    }

    /** For a tester: a place at a level, unpaid. */
    public void set(String place, int level) {
        if (!d.places.containsKey(place)) throw new IllegalArgumentException("no place is called " + place);
        levels.put(place, Math.max(0, Math.min(TOP, level)));
        while (boats.size() > open("boats")) boats.removeLast();
        while (boats.size() < open("boats")) boats.add("");
    }

    /** What the places have opened. */
    public Map<String, Integer> opened() {
        Map<String, Integer> now = new LinkedHashMap<>();
        for (String p : d.places.keySet()) now.put(p, level(p));
        return d.opened(now);
    }

    public int open(String what) {
        return opened().getOrDefault(what, 0);
    }

    /** Does everything stand? */
    public boolean whole() {
        return PLACES.stream().allMatch(p -> level(p) >= TOP);
    }

    // ================================================================================= what was found

    @Override
    public List<String> found(String kind) {
        return List.copyOf(found.getOrDefault(kind, Set.of()));
    }

    /** Something was found, beaten or learned. True: for the first time. */
    public boolean finds(String kind, String name) {
        if (!KINDS.contains(kind)) throw new IllegalArgumentException("nothing of the kind " + kind + " is found");
        return found.computeIfAbsent(kind, k -> new LinkedHashSet<>()).add(name);
    }

    // ================================================================================= coming home

    /**
     * What came home with him, for the one picture he sees of it: the stuff of the road, what the boats brought, what is in the book for the first time ("weapon:
     * Long Spear"). laid: false, this homecoming was laid down before and nothing was added.
     */
    public record Came(boolean laid, int[] road, int[] boats, List<String> first) { }

    /**
     * He is home: after a land's boss, or because the journey is over. The stuff goes into the stores, the boats are back and sail again for the same, whatever was
     * found is written down.
     *
     * @param run    the journey's own number; with the land it says which homecoming this is: a second call for the same does nothing
     * @param land   the land he comes from, 1 to 3
     * @param over   the journey is over; won: and it was won
     * @param road   the stuff of this land's road, by kind
     * @param finds  what was found on it, by kind ({@link #KINDS})
     */
    public Came comes(long run, int land, boolean over, boolean won, int[] road, Map<String, ? extends Collection<String>> finds) {
        if (run != 0 && run == this.run && land <= this.land) return new Came(false, new int[stuff.length], new int[stuff.length], List.of());
        this.run = run;
        this.land = land;
        lands++;
        if (over && won) this.won++;
        List<String> first = new ArrayList<>();
        for (String k : KINDS) if (finds.containsKey(k)) for (String n : finds.get(k)) if (finds(k, n)) first.add(k + ":" + n);
        int[] by = new int[stuff.length];
        for (int i = 0; i < boats.size(); i++) {
            BaseData.Boat b = null;
            for (BaseData.Boat x : d.boats) if (x.id().equals(boats.get(i))) b = x;
            if (b == null) b = d.boats.get(Math.floorMod(lands + i, d.boats.size()));          // nobody said what: one kind after the other
            by[d.boats.indexOf(b)] += b.n();
        }
        add(road);
        add(by);
        return new Came(true, road.clone(), by, List.copyOf(first));
    }

    /** How many lands were walked to their end, won or lost: so many things more are in the chests' stock. */
    public int lands() {
        return lands;
    }

    /** Burdens lie on the table once a journey was won. */
    public boolean burdens() {
        return won > 0;
    }

    // ================================================================================= the pack

    /** The pack of last time, with what the places open now; what of it cannot be taken any more is left out. */
    public HomePack pack() {
        return fits(pack);
    }

    /** What of a pack can be taken as things stand: the places' switches are laid into it, and anything too much falls out. */
    public HomePack fits(HomePack p) {
        Map<String, Integer> o = opened();
        List<String> meals = p.meals().stream().filter(m -> d.meals.containsKey(m) && d.meals.get(m).of() <= o.getOrDefault("meals", 0)).distinct().toList();
        Map<Integer, String> weapons = new TreeMap<>();
        new TreeMap<>(p.weapons()).forEach((s, w) -> {
            if (weapons.size() < o.getOrDefault("weapons", 0) && found("weapon").contains(w)) weapons.put(s, w);
        });
        return new HomePack(o, o.containsKey("first") ? p.first() : Map.of(), o.containsKey("form") ? p.form() : null, most(meals, o.getOrDefault("eats", 0)),
                o.containsKey("turn") ? p.turn() : null, most(p.bottles(), o.getOrDefault("bottles", 0)), weapons,
                most(p.relics().stream().filter(found("relic")::contains).distinct().toList(), o.getOrDefault("relics", 0)),
                burdens() ? p.burdens().stream().filter(d.burdens::containsKey).distinct().toList() : List.of());
    }

    private static List<String> most(List<String> all, int n) {
        return all.subList(0, Math.min(all.size(), n));
    }

    /** What he goes out with: it lies there again next time. */
    public void packs(HomePack p) {
        pack = fits(p);
    }

    // ================================================================================= Amos's deeds

    public List<BaseData.Deed> deeds() {
        return d.deeds;
    }

    public boolean done(BaseData.Deed x) {
        return done.contains(x.id());
    }

    /** Can it be done now: one of the four in the middle, or beside one that is done? */
    public boolean open(BaseData.Deed x) {
        if (done(x)) return false;
        int r = x.at() / BaseData.ROW, c = x.at() % BaseData.ROW, mid = BaseData.ROW / 2;
        if ((r == mid || r == mid - 1) && (c == mid || c == mid - 1)) return true;
        for (BaseData.Deed o : d.deeds) if (done(o) && o.beside(x)) return true;
        return false;
    }

    /** How far he is with it, up to what it asks. */
    public int far(BaseData.Deed x) {
        return done(x) ? x.n() : Math.min(x.n(), far.getOrDefault(x.id(), 0));
    }

    /**
     * Something was counted ({@link Tally}): of one fight that is over, or of the road. Only what is open counts. Every deed that is done with it is paid into the
     * stores at once; they are given back. What they open begins with the next count.
     */
    public List<BaseData.Deed> counts(Map<String, Integer> what) {
        List<BaseData.Deed> now = new ArrayList<>();
        for (BaseData.Deed x : d.deeds) {
            Integer n = what.get(x.what());
            if (n == null || n <= 0 || !open(x) || x.in().equals("won") && !what.containsKey("won")) continue;
            int had = far.getOrDefault(x.id(), 0), has = x.in().equals("all") ? had + n : Math.max(had, n);
            far.put(x.id(), has);
            if (has >= x.n()) now.add(x);
        }
        for (BaseData.Deed x : now) {
            done.add(x.id());
            far.remove(x.id());
            add(x.pays());
        }
        if (!now.isEmpty()) looked.remove("list");
        return now;
    }

    // ================================================================================= the ship

    /** What each boat is out for, by kind of stuff; "": whatever it finds. */
    public List<String> boats() {
        return List.copyOf(boats);
    }

    /** A boat is told what to look for, from now on. */
    public void sends(int boat, String what) {
        if (open("sent") == 0 || boat < 0 || boat >= boats.size()) throw new IllegalArgumentException("nobody can be sent for " + what);
        if (d.boats.stream().noneMatch(b -> b.id().equals(what))) throw new IllegalArgumentException("no boat brings " + what);
        boats.set(boat, what);
    }

    // ================================================================================= the hall's gifts

    /** How many things stand in the hall's book. */
    public int entries() {
        int n = 0;
        for (String k : ENTRIES) n += found(k).size();
        return n;
    }

    /** How many gifts wait in the hall: one for every five entries, while it stands and has any left. */
    public int waiting() {
        return open("book") == 0 ? 0 : Math.max(0, Math.min(d.gifts.size(), entries() / d.every) - gifts);
    }

    /** The next gift is handed over; null: none waits. */
    public BaseData.Gift gives() {
        if (waiting() == 0) return null;
        looked.remove("mirror");
        return d.gifts.get(gifts++);
    }

    /** The gifts he has, the first first. */
    public List<BaseData.Gift> gifts() {
        return d.gifts.subList(0, Math.min(gifts, d.gifts.size()));
    }

    /** The mirror: what one of the band wears of the cloaks, hats and dyes he has; null takes it off. */
    public void wears(String cls, String kind, String name) {
        if (name != null && gifts().stream().noneMatch(g -> g.kind().equals(kind) && g.name().equals(name))) throw new IllegalArgumentException("there is no " + kind + " " + name);
        Map<String, String> w = wears.computeIfAbsent(cls, c -> new TreeMap<>());
        if (name == null) w.remove(kind);
        else w.put(kind, name);
    }

    public Map<String, String> wears(String cls) {
        return Map.copyOf(wears.getOrDefault(cls, Map.of()));
    }

    // ================================================================================= the gold arrow

    /**
     * What has something to do for him that he has not looked at yet: the board, when something can be built; a place whose new level opened a page; the hall, when a
     * gift waits; the mirror, when a new thing hangs there; the list, when a deed was done; the table, when a place has opened a slot of the pack. Points to place
     * are the heroes' own book's.
     */
    @Override
    public boolean news(String what) {
        if (!here(what)) return false;
        return switch (what) {
            case "board" -> !looked.contains("board") && !buildable().isEmpty();
            case "table" -> slots() > 0 && !looked.contains("table:" + slots());
            case "list" -> !done.isEmpty() && !looked.contains("list");
            case "mirror" -> gifts().stream().anyMatch(g -> g.kind().equals("cloak") || g.kind().equals("hat") || g.kind().equals("dye")) && !looked.contains("mirror");
            case "stall" -> !looked.contains("stall");
            case "hall" -> waiting() > 0 || fresh(what);
            default -> PLACES.contains(what) && fresh(what);
        };
    }

    /** A place built higher than it was from the start whose page he has not opened since. */
    private boolean fresh(String place) {
        return level(place) > d.places.get(place).stands() && !looked.contains(place + ":" + level(place));
    }

    /** How many kinds of things the places have opened for the pack. */
    private int slots() {
        Map<String, Integer> o = opened();
        return (int) List.of("weapons", "first", "form", "meals", "bottles", "relics", "turn").stream().filter(o::containsKey).count() + (burdens() ? 1 : 0);
    }

    /** He has opened its page. */
    public void looks(String what) {
        looked.add(PLACES.contains(what) ? what + ":" + level(what) : what.equals("table") ? "table:" + slots() : what);
    }

    // ================================================================================= kept

    public JsonObject write() {
        JsonObject o = new JsonObject();
        o.add("stores", wholes(stuff));
        o.add("places", numbers(levels));
        JsonObject f = new JsonObject();
        found.forEach((k, v) -> {
            if (!v.isEmpty()) f.add(k, words(v));
        });
        o.add("found", f);
        JsonObject p = pack.toJson();
        p.remove("open");                                         // the places say that themselves
        if (p.size() > 0) o.add("pack", p);
        o.addProperty("lands", lands);
        o.addProperty("won", won);
        if (run != 0) {
            o.addProperty("run", run);
            o.addProperty("land", land);
        }
        if (!done.isEmpty()) o.add("done", words(done));
        if (!far.isEmpty()) o.add("far", numbers(far));
        if (!boats.isEmpty()) o.add("boats", words(boats));
        if (gifts > 0) o.addProperty("gifts", gifts);
        if (!wears.isEmpty()) {
            JsonObject w = new JsonObject();
            wears.forEach((c, m) -> {
                JsonObject x = new JsonObject();
                m.forEach(x::addProperty);
                if (x.size() > 0) w.add(c, x);
            });
            o.add("wears", w);
        }
        if (!looked.isEmpty()) o.add("looked", words(looked));
        return o;
    }

    /** What the game no longer knows (a place, a deed, a gift) is passed over. */
    public static BaseBook read(JsonObject o) {
        BaseBook b = new BaseBook();
        if (o.has("stores")) {
            JsonArray a = o.getAsJsonArray("stores");
            for (int i = 0; i < Math.min(a.size(), b.stuff.length); i++) b.stuff[i] = Math.max(0, a.get(i).getAsInt());
        }
        if (o.has("places")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("places").entrySet()) {
            if (b.d.places.containsKey(e.getKey())) b.levels.put(e.getKey(), Math.max(0, Math.min(TOP, e.getValue().getAsInt())));
        }
        if (o.has("found")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("found").entrySet()) {
            if (KINDS.contains(e.getKey())) for (JsonElement x : e.getValue().getAsJsonArray()) b.finds(e.getKey(), x.getAsString());
        }
        if (o.has("pack")) b.pack = HomePack.read(o.getAsJsonObject("pack"));
        b.lands = whole(o, "lands");
        b.won = whole(o, "won");
        b.run = o.has("run") ? o.get("run").getAsLong() : 0;
        b.land = whole(o, "land");
        Set<String> known = new LinkedHashSet<>();
        for (BaseData.Deed x : b.d.deeds) known.add(x.id());
        if (o.has("done")) for (JsonElement x : o.getAsJsonArray("done")) if (known.contains(x.getAsString())) b.done.add(x.getAsString());
        if (o.has("far")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("far").entrySet()) if (known.contains(e.getKey())) b.far.put(e.getKey(), e.getValue().getAsInt());
        if (o.has("boats")) for (JsonElement x : o.getAsJsonArray("boats")) if (b.boats.size() < b.open("boats")) b.boats.add(x.getAsString());
        while (b.boats.size() < b.open("boats")) b.boats.add("");
        b.gifts = Math.max(0, Math.min(b.d.gifts.size(), whole(o, "gifts")));
        if (o.has("wears")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("wears").entrySet()) {
            for (Map.Entry<String, JsonElement> x : e.getValue().getAsJsonObject().entrySet()) {
                if (b.gifts().stream().anyMatch(g -> g.kind().equals(x.getKey()) && g.name().equals(x.getValue().getAsString()))) b.wears(e.getKey(), x.getKey(), x.getValue().getAsString());
            }
        }
        if (o.has("looked")) for (JsonElement x : o.getAsJsonArray("looked")) b.looked.add(x.getAsString());
        return b;
    }

    private static int whole(JsonObject o, String key) {
        return o.has(key) ? o.get(key).getAsInt() : 0;
    }

    private static JsonArray wholes(int[] xs) {
        JsonArray a = new JsonArray();
        for (int x : xs) a.add(x);
        return a;
    }

    private static JsonArray words(Collection<String> xs) {
        JsonArray a = new JsonArray();
        xs.forEach(a::add);
        return a;
    }

    private static JsonObject numbers(Map<String, Integer> m) {
        JsonObject o = new JsonObject();
        m.forEach(o::addProperty);
        return o;
    }
}
