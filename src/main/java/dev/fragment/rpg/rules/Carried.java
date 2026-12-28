package dev.fragment.rpg.rules;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.growth.Hoard;
import dev.fragment.rpg.rules.growth.Picks;
import dev.fragment.rpg.rules.growth.Treasure;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * What one journey carries from home, asked by {@link Journey} at every place where it matters (the model's rules/base.py, class Carried, whose
 * calls have the same names and stand in the same places): its {@link HomePack}, and the stuff it brings back. Without a pack each answer is what
 * the road does by itself, and nothing here draws a die but the burden that makes an elite of one enemy in every pack.
 */
final class Carried {
    /** The things a chest holds without a forge or a burden. */
    static final int CHEST = 3;
    /** The day whose camp a cold night takes. */
    private static final int COLD = 2;

    private final Journey j;
    private final BaseData d = BaseData.defaults();
    /** Null: this journey set off with nothing from home. */
    private HomePack pack;
    /** Timber, stone, crystal, as they were picked up on this journey: a lost fight takes none back. */
    private final int[] stuff = new int[3];
    /** What the band has eaten and still has something of. */
    private List<String> eaten = List.of();
    /** (THINGS) The relics on the band and the weapons in its hands, by seat, that came out of the pack. */
    private List<String> lent = List.of();
    private Map<Integer, String> given = Map.of();
    /** (THINGS) So many lands fell since the pack was taken. */
    private int since;

    Carried(Journey j, HomePack pack) {
        this.j = j;
        this.pack = pack;
    }

    HomePack pack() {
        return pack;
    }

    private int open(String what) {
        return pack == null ? 0 : pack.open(what);
    }

    boolean burden(String id) {
        return pack != null && pack.burdens().contains(id);
    }

    // ================================================================================= setting out

    /** The band is made and stands at the journey's gate: what it takes along is on it before the first level is asked for. */
    void begins() {
        if (pack == null) return;
        List<String> why = pack.problems(j.k, j.data, j.run().heroes, true);
        if (!why.isEmpty()) throw new IllegalArgumentException("this band cannot set off so: " + String.join("; ", why));
        Picks g = j.run().growth();
        if (g != null) pack.first().forEach(g::beginsWith);
        if (g != null && pack.form() != null) g.evolved(pack.form().seat(), pack.form().spell(), pack.form().form());
        fills();
        if (pack.first().isEmpty() && pack.form() == null && pack.meals().isEmpty() && pack.weapons().isEmpty() && pack.relics().isEmpty()) return;
        dress();
        for (Unit u : j.party()) {                  // it was made a moment ago: whole, whatever its numbers are now
            u.hp = u.maxHp;
            u.flips = u.flipsMax;
        }
    }

    /** At home, on the way out: the pack is filled anew, or another is taken (null: the same). A first spell and a form are a journey's start's. */
    void again(HomePack other) {
        if (other != null) {
            HomePack p = pack == null ? other.withFirst(Map.of()).withForm(null) : other.withFirst(pack.first()).withForm(pack.form());
            List<String> why = p.problems(j.k, j.data, j.run().heroes, false);
            if (!why.isEmpty()) throw new IllegalArgumentException("this band cannot set out so: " + String.join("; ", why));
            pack = p;
            since = 0;
        }
        if (pack == null) return;
        fills();
        dress();
        for (Unit u : j.party()) u.hp = u.maxHp;    // everybody has slept at home
    }

    /** Food and bottles up to what the pack holds, the cards of a level-up, the burden the fights read, the meals. */
    private void fills() {
        Supplies s = j.run().supplies;
        if (open("food") > 0) s.food = Math.max(s.food, Math.min(j.k.FOOD_MAX, (int) j.n("FOOD_START") + open("food")));
        if (j.k.things()) puts();
        else s.potions = Math.max(s.potions, Math.min(j.k.POTIONS_MAX, pack.bottles().size()));
        stocks();
        BaseData.Burden late = burden("late") ? d.burdens.get("late") : null;
        s.lateRound = late == null ? 0 : late.round();
        s.lateCome = late == null ? 0 : late.come();
        if (j.run().growth() != null) j.run().growth().offers(open("offer"));
        lays(pack.meals());
    }

    /** (THINGS) The chests hold what a player finds in them who has walked so many lands: those the pack was made after, and those that fell since. */
    private void stocks() {
        if (j.k.things() && pack != null && pack.lands() >= 0) j.stock(j.data.treasure().stock(pack.lands() + since));
    }

    /**
     * (THINGS) What is packed is on the band: the belt filled up to it, as far as there is room; each weapon in its hero's hand, but for one the same pack gave
     * before (what was found since stays in the hand); the relics. What the last pack gave and this one does not is laid down.
     */
    private void puts() {
        Hoard h = j.run().hoard();
        Treasure all = j.data.treasure();
        List<String> on = j.run().supplies.relics;
        j.run().supplies.holds = open("belt");
        bottles(pack.bottles().size());
        given.forEach((seat, w) -> {
            Hoard.One has = h.worn(seat, Treasure.Kind.WEAPON);
            if (!w.equals(pack.weapons().get(seat)) && has != null && has.item().id.equals(w) && !has.great()) h.lays(has);
        });
        new TreeMap<>(pack.weapons()).forEach((seat, w) -> {
            Hoard.One has = h.worn(seat, Treasure.Kind.WEAPON);
            if (!w.equals(given.get(seat)) && (has == null || !has.item().id.equals(w))) h.put(new Hoard.One(all.item(w), seat, false));
        });
        given = pack.weapons();
        for (String x : lent) if (!pack.relics().contains(x)) h.lays(new Hoard.One(all.item(x), -1, false));
        List<String> was = lent;
        lent = pack.relics().stream().filter(x -> was.contains(x) || !on.contains(x)).toList();
        for (String x : lent) if (!on.contains(x)) h.put(new Hoard.One(all.item(x), -1, false));
    }

    /** So many at the most of the pack's bottles that are not on the belt are hung there, in the pack's order, while there is room. */
    private void bottles(int most) {
        Hoard h = j.run().hoard();
        for (int i = 0; i < pack.bottles().size() && most > 0 && h.room() > 0; i++) {
            String b = pack.bottles().get(i);
            if (h.belt().stream().filter(x -> x.id.equals(b)).count() >= pack.bottles().subList(0, i + 1).stream().filter(b::equals).count()) continue;
            h.put(new Hoard.One(j.data.treasure().item(b), -1, false));
            most--;
        }
    }

    /** The level of a stop, for the band: never under the one it began at. */
    int level(int lv) {
        return Math.max(lv, open("level"));
    }

    // ================================================================================= the meals

    /** What these meals give in the land the band stands in is put on every hero, in place of what it had eaten. */
    private void lays(List<String> meals) {
        eaten = meals.isEmpty() ? List.of() : d.meals.keySet().stream().filter(meals::contains).toList();
        List<JsonObject> worn = new ArrayList<>();
        for (String m : eaten) if (d.meals.get(m).worn()) worn.add(d.meals.get(m).dish(j.land()));
        if (j.run().growth() != null) j.run().growth().band(worn);
    }

    /** The heroes' numbers read again, each one's health within its most. */
    private void dress() {
        Picks g = j.run().growth();
        if (g != null) for (int s = 0; s < j.run().heroes.size(); s++) g.dress(j.party().get(s), s);
    }

    /** A land's boss is down: the chests hold more from now on. home: the band goes home, and its meals are over; else they serve in the next land too, with its numbers. */
    void land(boolean home) {
        since++;
        stocks();
        if (eaten.isEmpty()) return;
        lays(home ? List.of() : pack.meals());
        dress();
    }

    /** What every fight starts with for whoever stands: a shield, mana. */
    List<Opening.Start> starts() {
        List<Opening.Start> out = new ArrayList<>();
        for (String m : eaten) {
            BaseData.Meal x = d.meals.get(m);
            if (x.start() == null) continue;
            int n = x.n(j.land());
            for (int s = 0; s < j.party().size(); s++) {
                Unit u = j.party().get(s);
                if (u.hp <= 0 || u.maxMana <= 0) continue;
                out.add(x.start().equals("shield") ? new Opening.Start(Opening.What.SHIELD, s, n) : new Opening.Start(Opening.What.MANA, s, n / (double) u.maxMana));
            }
        }
        return out;
    }

    List<String> eaten() {
        return eaten;
    }

    /** Does whoever has a task at night sleep as well? */
    boolean works() {
        for (String m : eaten) if (d.meals.get(m).works()) return true;
        return false;
    }

    // ================================================================================= the road

    /** What stands at a stop: the fight the lighthouse turns is what the pack says. */
    String stop(int at, String kind) {
        return pack != null && pack.turn() != null && at % j.book.stops.size() == d.turned ? pack.turn() : kind;
    }

    boolean shown() {
        return open("shown") > 0;
    }

    boolean watches() {
        return open("watch") > 0;
    }

    /** A bottle is filled again as the fire is lit: the first of those taken along that is not on the belt. */
    void refills() {
        Supplies s = j.run().supplies;
        if (open("refill") > 0 && j.k.things()) bottles(open("refill"));
        else if (open("refill") > 0 && s.potions < Math.min(j.k.POTIONS_MAX, pack.bottles().size())) s.potions++;
    }

    // ================================================================================= the burdens

    /** A pack as it is made, before the road's dice are spent on it. */
    void packMade(List<Unit> foes) {
        if (!burden("elites")) return;
        for (Unit f : foes) if (f.affix != null) return;
        Run.affix(j.k, foes, j.rng, 0);
    }

    /** An enemy as it is made: a mini-boss or a boss acts twice a round from the first on. */
    void angers(Unit u) {
        if (u.big && burden("bosses")) u.enrage = 1.0;
    }

    Met met(Met how) {
        return how == Met.SEEN && burden("haste") ? Met.CAUGHT : how;
    }

    /** The health of one who fell, after a won fight. */
    int getsUp(Unit u) {
        return burden("falls") ? 1 : Stats.round(j.k.GETUP * u.maxHp);
    }

    boolean campGone(int day) {
        return day == COLD && burden("night");
    }

    /** Dice to turn over do not come back to everybody at a fire. */
    boolean keepsFlips() {
        return burden("dice");
    }

    /** How many things a chest holds; 0: as many as the treasure's file says. */
    int chest() {
        return pack == null ? 0 : (open("chest") > 0 ? open("chest") : CHEST) - (burden("chests") ? 1 : 0);
    }

    // ================================================================================= what it brings home

    /** What a won fight's chest holds of its land's stuff, by the fight's kind; more: what the winner finds there besides. Null: nobody counts it. */
    Word pays(Journey.Kind kind, int more) {
        if (pack == null) return null;
        int n = d.brings.get(kind.word) + more;
        for (String b : pack.burdens()) n += d.burdens.get(b).pays();
        return Word.of(d.stuff.get(j.land() - 1).id(), n);
    }

    void brings(Journey.Kind kind, int more) {
        if (pack != null) stuff[j.land() - 1] += pays(kind, more).n();
    }

    /** How much of the land's stuff lies in this thing of a place (by its number there). */
    int find(String place, int thing) {
        return pack == null ? 0 : d.finds.get(place)[thing];
    }

    void finds(String place, int thing) {
        stuff[j.land() - 1] += find(place, thing);
    }

    /** What the journey has picked up so far, by kind. */
    int[] stuff() {
        return stuff.clone();
    }

    /** What the whole journey has brought: at the least "least" of the first land's. */
    int[] home() {
        int[] out = stuff.clone();
        out[0] = Math.max(d.least, out[0]);
        return out;
    }

    // ================================================================================= kept

    JsonObject toJson() {
        if (pack == null) return null;
        JsonObject o = new JsonObject();
        o.add("pack", pack.toJson());
        JsonArray a = new JsonArray();
        for (int n : stuff) a.add(n);
        o.add("stuff", a);
        if (!eaten.isEmpty()) o.add("eaten", HomePack.words(eaten));
        if (!lent.isEmpty()) o.add("lent", HomePack.words(lent));
        if (!given.isEmpty()) o.add("given", HomePack.bySeat(given));
        if (since > 0) o.addProperty("since", since);
        return o;
    }

    /** What was carried when the journey was saved; its growth and its supplies are in the run's own save. */
    void read(JsonObject o) {
        pack = HomePack.read(o.getAsJsonObject("pack"));
        int[] s = Json.wholes(o.get("stuff"), "stuff");
        System.arraycopy(s, 0, stuff, 0, Math.min(s.length, stuff.length));
        eaten = RoadBook.strings(o, "eaten").stream().filter(d.meals::containsKey).toList();
        lent = RoadBook.strings(o, "lent").stream().filter(j.run().supplies.relics::contains).toList();
        given = HomePack.seats(o, "given");
        since = Json.whole(o, "since", 0);
        if (j.k.things()) j.run().supplies.holds = open("belt");
        if (burden("late")) {
            j.run().supplies.lateRound = d.burdens.get("late").round();
            j.run().supplies.lateCome = d.burdens.get("late").come();
        }
    }
}
