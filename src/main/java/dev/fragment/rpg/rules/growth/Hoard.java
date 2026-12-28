package dev.fragment.rpg.rules.growth;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Json;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Supplies;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * What a band has of the {@link Treasure} and what is laid out for it: the belt of bottles, the relics, what each hero wears; the three
 * things over a chest, what a trader has beside his wares. The twin of section 6 of the reference model's {@code rules/things.py}, draw for draw.
 *
 * <p>Nothing is kept here: the potions, the other bottles and the relics are {@link Supplies}', a hero's weapon, charm and relics its seat's
 * in {@link Picks}. A run makes one over what the band has, and one over what a lost fight would bring back.
 */
public final class Hoard {
    /** One thing and whose it is or would be: a hero's seat; -1, the band's. great: the great one of what that hero wears. */
    public record One(Treasure.Item item, int seat, boolean great) {
        /** Its name as it lies there. */
        public String called() {
            return Treasure.called(item, great);
        }

        JsonObject json() {
            JsonObject o = new JsonObject();
            o.addProperty("id", item.id);
            if (seat >= 0) o.addProperty("seat", seat);
            if (great) o.addProperty("great", true);
            return o;
        }
    }

    /** How much more often a charm comes for a class it suits. */
    private static final int SUITS = 3;

    private final Treasure all;
    /** The heroes' classes, by seat. */
    private final List<String> heroes;
    private final Supplies supplies;
    private final Picks picks;

    public Hoard(Treasure all, List<String> heroes, Supplies supplies, Picks picks) {
        this.all = all;
        this.heroes = heroes;
        this.supplies = supplies;
        this.picks = picks;
    }

    // ================================================================================= what the band has

    /** The bottles on the belt: the red ones, then the others in the order they came. */
    public List<Treasure.Item> belt() {
        List<Treasure.Item> out = new ArrayList<>();
        for (int i = 0; i < supplies.potions; i++) out.add(all.red());
        for (String b : supplies.belt) out.add(all.item(b));
        return out;
    }

    public List<Treasure.Item> relics() {
        List<Treasure.Item> out = new ArrayList<>();
        for (String x : supplies.relics) out.add(all.item(x));
        return out;
    }

    /** What the hero in this seat has on: a weapon or a charm; null: nothing of the kind. */
    public One worn(int seat, Treasure.Kind kind) {
        Treasure.Item x = all.item(picks.wears(seat, kind));
        return x == null ? null : new One(x, seat, picks.great(seat, kind));
    }

    /** How many bottles the belt holds. */
    public int size() {
        return supplies.holds > 0 ? supplies.holds : all.belt;
    }

    /** How many red ones there may be, beside the others. */
    public int most() {
        return Math.max(0, size() - supplies.belt.size());
    }

    /** How many bottles more it has room for. */
    public int room() {
        return Math.max(0, most() - supplies.potions);
    }

    /** How much of a thing between fights the band's relics bring: a cooked meal feeds it so many times more. */
    public int meals() {
        int n = 0;
        for (Treasure.Item x : relics()) n += x.meals;
        return n;
    }

    /** The names of what the band has, but for red bottles: those may always come again. */
    private Set<String> has() {
        Set<String> out = new HashSet<>(supplies.belt);
        out.addAll(supplies.relics);
        for (int s = 0; s < heroes.size(); s++) {
            for (Treasure.Kind kind : new Treasure.Kind[]{Treasure.Kind.WEAPON, Treasure.Kind.CHARM}) if (picks.wears(s, kind) != null) out.add(picks.wears(s, kind));
        }
        return out;
    }

    /** What this one would take the place of, or null: what its hero wears there; of a full belt a red bottle, else the oldest. (A great one is the thing its hero has, grown.) */
    public One instead(One one) {
        return switch (one.item.kind) {
            case WEAPON, CHARM -> {
                One old = worn(one.seat, one.item.kind);
                yield old == null || old.item == one.item ? null : old;
            }
            case BOTTLE -> room() > 0 ? null : new One(supplies.potions > 0 ? all.red() : all.item(supplies.belt.get(0)), -1, false);
            case RELIC -> null;
        };
    }

    /** The thing is the band's from now on. What it takes the place of goes: that thing, or null. (Whoever wears it is dressed anew by the run.) */
    public One put(One one) {
        Treasure.Item x = one.item;
        One old = instead(one);
        switch (x.kind) {
            case WEAPON, CHARM -> picks.puts(one.seat, x, one.great);
            case RELIC -> {
                supplies.relics.add(x.id);
                for (int s = 0; s < (x.each ? heroes.size() : Math.min(1, heroes.size())); s++) picks.puts(s, x, false);
            }
            case BOTTLE -> {
                if (old != null) off(supplies, old.item);
                if (x.potion) supplies.potions++;
                else supplies.belt.add(x.id);
            }
        }
        return old;
    }

    /** (From home) A weapon or a relic that was lent is laid down again. */
    public void lays(One one) {
        if (one.item.kind == Treasure.Kind.WEAPON) {
            picks.lays(one.seat, one.item);
            return;
        }
        supplies.relics.remove(one.item.id);
        for (int s = 0; s < heroes.size(); s++) picks.lays(s, one.item);
    }

    /** One bottle less. */
    static void off(Supplies s, Treasure.Item bottle) {
        if (bottle.potion) s.potions--;
        else s.belt.remove(bottle.id);
    }

    // ================================================================================= what is laid out

    /**
     * What rises out of a chest, one thing after another. kind: fight, elite, mini, boss; land: 1 to 3; foes: the names of who was beaten there; left:
     * what the last two chests kept; again: how often what a hero wears comes back great, while somebody still has an empty place; stock: the weapons
     * and charms that are in the chests, null for all. Draws, a thing: its kind, when the chest asks for one of several; whose it is, if one wears it,
     * among those not yet named here, and of them among those who wear nothing of the kind, while there are such; which it is. A boss's own relic
     * comes without a draw; the last thing of any other chest may be a great one ({@link #greater}). holds: (from home) so many things in place of the
     * file's, 0: as many as it says.
     */
    public List<One> chest(String kind, int land, Collection<String> foes, Collection<String> left, double again, Collection<String> stock, int holds, Rng rng) {
        List<One> on = new ArrayList<>();
        List<String> slots = slots(all.chests.get(kind).slots(), holds);
        for (int i = 0; i < slots.size(); i++) {
            String slot = slots.get(i);
            One one = i == slots.size() - 1 && land > 1 && !slot.equals("relic") ? greater(slot.equals("weapon"), on, again, rng) : null;
            if (one != null) {
                on.add(one);
                continue;
            }
            if (slot.equals("relic")) {
                List<Treasure.Item> pool = without(all.of(Treasure.Kind.RELIC, null), has(), on);
                Treasure.Item mine = null;
                for (Treasure.Item x : pool) if (mine == null && foes.contains(x.boss)) mine = x;
                if (mine == null) {
                    pool = fresh(pool, left);
                    if (!pool.isEmpty()) mine = pool.get(rng.pick(pool.size()));
                }
                one = mine == null ? null : new One(mine, -1, false);
            } else {
                Treasure.Kind k = switch (slot) {
                    case "any" -> pick(rng, all.bottles, all.charms, all.weapons);
                    case "worn" -> pick(rng, 0, all.charms, all.weapons);
                    default -> Json.word(Treasure.Kind.class, slot, "slot");
                };
                one = k == Treasure.Kind.BOTTLE ? bottle(on, left, rng, true) : worn(k, on, left, stock, rng);
            }
            if (one != null) on.add(one);
        }
        return List.copyOf(on);
    }

    /** A chest's slots for so many things: one more of the first slot's kind each, or the first ones less. */
    static List<String> slots(List<String> of, int holds) {
        if (holds <= 0 || holds == of.size()) return of;
        if (holds < of.size()) return of.subList(of.size() - holds, of.size());
        List<String> out = new ArrayList<>(java.util.Collections.nCopies(holds - of.size(), of.get(0)));
        out.addAll(of);
        return out;
    }

    /** Which box this chest is: wood, iron, gold. */
    public String box(String kind) {
        return all.chests.get(kind).box();
    }

    /** How many of its things the band takes. */
    public int take(String kind) {
        return all.chests.get(kind).take();
    }

    /** What a trader has beside his own wares: two that are worn, two bottles (his potions are the red ones). */
    public List<One> stall(Collection<String> stock, Rng rng) {
        List<One> on = new ArrayList<>();
        for (int i = 0; i < 4; i++) {
            One one = i < 2 ? worn(pick(rng, 0, all.charms, all.weapons), on, List.of(), stock, rng) : bottle(on, List.of(), rng, false);
            if (one != null) on.add(one);
        }
        return on;
    }

    /** One pick among a bottle, a charm and a weapon; no bottle where it weighs nothing. */
    private static Treasure.Kind pick(Rng rng, double bottles, double charms, double weapons) {
        if (bottles <= 0) return rng.pick(new double[]{charms, weapons}, 2) == 0 ? Treasure.Kind.CHARM : Treasure.Kind.WEAPON;
        return switch (rng.pick(new double[]{bottles, charms, weapons}, 3)) {
            case 0 -> Treasure.Kind.BOTTLE;
            case 1 -> Treasure.Kind.CHARM;
            default -> Treasure.Kind.WEAPON;
        };
    }

    /**
     * The great one of what a hero wears, or null: nobody wears a thing that can still grow, or it does not come this time. (No unit is drawn for that
     * when nobody has an empty place left for what this chest may hold.) Of heroes not yet named in this chest first. weapon: weapons alone.
     */
    private One greater(boolean weapon, List<One> on, double again, Rng rng) {
        List<One> may = new ArrayList<>();
        boolean places = false;
        for (int s = 0; s < heroes.size(); s++) {
            for (Treasure.Kind kind : weapon ? List.of(Treasure.Kind.WEAPON) : List.of(Treasure.Kind.WEAPON, Treasure.Kind.CHARM)) {
                One x = worn(s, kind);
                places |= x == null;
                if (x != null && !x.great) may.add(new One(x.item, s, true));
            }
        }
        if (may.isEmpty() || places && rng.unit() >= again) return null;
        List<One> unnamed = may.stream().filter(x -> on.stream().noneMatch(o -> o.seat == x.seat)).toList();
        List<One> of = unnamed.isEmpty() ? may : unnamed;
        return of.get(rng.pick(of.size()));
    }

    /** A weapon or a charm and whose it is. on: what lies there already; not: what does not come; stock: what is in the chests, null for all. */
    private One worn(Treasure.Kind kind, List<One> on, Collection<String> not, Collection<String> stock, Rng rng) {
        List<Integer> who = new ArrayList<>(), bare = new ArrayList<>();
        for (int s = 0; s < heroes.size(); s++) {
            int seat = s;
            if (on.stream().noneMatch(o -> o.seat == seat)) who.add(s);
        }
        if (who.isEmpty()) for (int s = 0; s < heroes.size(); s++) who.add(s);
        for (int s : who) if (picks.wears(s, kind) == null) bare.add(s);
        if (!bare.isEmpty()) who = bare;
        int seat = who.get(rng.pick(who.size()));
        String cls = heroes.get(seat);
        List<Treasure.Item> pool = without(all.of(kind, kind == Treasure.Kind.WEAPON ? cls : null), has(), on);
        if (stock != null) pool.removeIf(x -> !stock.contains(x.id));
        pool = fresh(pool, not);
        if (pool.isEmpty()) return kind == Treasure.Kind.WEAPON ? worn(Treasure.Kind.CHARM, on, not, stock, rng) : null;     // its class has them all: a charm in its place
        double[] w = new double[pool.size()];
        for (int i = 0; i < w.length; i++) w[i] = pool.get(i).who.contains(cls) ? SUITS : 1;
        return new One(pool.get(rng.pick(w, w.length)), seat, false);
    }

    /** A bottle for the belt: no second of a kind but the red one, and no red one for a belt that is full. */
    private One bottle(List<One> on, Collection<String> not, Rng rng, boolean red) {
        Set<String> had = new HashSet<>(supplies.belt);
        if (!red || room() <= 0) had.add(all.red().id);
        List<Treasure.Item> pool = fresh(without(all.of(Treasure.Kind.BOTTLE, null), had, on), not);
        double[] w = new double[pool.size()];
        for (int i = 0; i < w.length; i++) w[i] = pool.get(i).often;
        return new One(pool.get(rng.pick(w, w.length)), -1, false);
    }

    private static List<Treasure.Item> without(List<Treasure.Item> of, Set<String> had, List<One> on) {
        List<Treasure.Item> out = new ArrayList<>();
        for (Treasure.Item x : of) if (!had.contains(x.id) && on.stream().noneMatch(o -> o.item == x)) out.add(x);
        return out;
    }

    /** ... without these, while something else is left. */
    private static List<Treasure.Item> fresh(List<Treasure.Item> pool, Collection<String> not) {
        List<Treasure.Item> out = new ArrayList<>();
        for (Treasure.Item x : pool) if (!not.contains(x.id)) out.add(x);
        return out.isEmpty() ? pool : out;
    }

    // ================================================================================= in a save

    public static JsonArray json(List<One> on) {
        JsonArray a = new JsonArray();
        for (One x : on) a.add(x.json());
        return a;
    }

    /** What {@link #json} wrote, for a band of so many heroes; a thing the game no longer has, or for a seat nobody sits in, is left out. */
    public static List<One> read(Treasure all, int heroes, JsonArray a) {
        List<One> out = new ArrayList<>();
        for (JsonElement e : a) {
            JsonObject o = e.getAsJsonObject();
            Treasure.Item x = all.item(Json.str(o, "id", null));
            int seat = Json.whole(o, "seat", -1);
            if (x != null && seat < heroes && (seat >= 0) == (x.kind == Treasure.Kind.WEAPON || x.kind == Treasure.Kind.CHARM)) out.add(new One(x, seat, x.grows() && Json.flag(o, "great", false)));
        }
        return out;
    }
}
