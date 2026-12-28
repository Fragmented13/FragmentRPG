package dev.fragment.rpg.rules.growth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Fixtures;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * What a won fight leaves (Rules.THINGS): the file is refused whole when the rules cannot play it, and every chest, every stall, every
 * exchange and every text is the model's, draw for draw ({@code rules/tools/things_offers_d20.py} writes them down).
 */
class TreasureTest {
    private static final RulesData D = RulesData.defaults();
    private static final Treasure ALL = D.treasure();
    private static final List<JsonObject> LINES = new ArrayList<>();

    static {
        for (String line : Fixtures.lines("rules", "results", "d20", "things_offers.jsonl")) LINES.add(JsonParser.parseString(line).getAsJsonObject());
    }

    /** The rules with the treasure in them. */
    static Rules rules() {
        Rules k = Rules.play();
        k.set("THINGS", 1);
        assertTrue(k.things());
        return k;
    }

    // ================================================================================= the content

    @Test
    void theThingsAreThere() {
        assertEquals(15, ALL.of(Treasure.Kind.WEAPON, null).size());
        for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger")) assertEquals(3, ALL.of(Treasure.Kind.WEAPON, cls).size(), cls);
        assertEquals(16, ALL.of(Treasure.Kind.CHARM, null).size());
        assertEquals(6, ALL.of(Treasure.Kind.BOTTLE, null).size());
        assertEquals(8, ALL.of(Treasure.Kind.RELIC, null).size());
        assertEquals(3, ALL.belt);
        assertTrue(ALL.red().potion);
        for (Treasure.Item x : ALL.items()) {
            assertEquals(x.kind == Treasure.Kind.WEAPON || x.kind == Treasure.Kind.CHARM, x.grows(), x.id);
            for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger")) assertTrue(x.worth(cls, false) >= 0, x.id);
        }
    }

    /** A new player's chests hold ten weapons, two a class, and ten charms; a land walked brings one of each, until all are in. */
    @Test
    void theStockGrows() {
        Set<String> first = ALL.stock(0);
        assertEquals(20, first.size());
        for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger")) {
            assertEquals(2, ALL.of(Treasure.Kind.WEAPON, cls).stream().filter(x -> first.contains(x.id)).count(), cls);
        }
        for (int lands = 0; lands < 8; lands++) {
            Set<String> now = new HashSet<>(ALL.stock(lands));
            List<Treasure.Item> next = ALL.next(now);
            next.forEach(x -> now.add(x.id));
            assertEquals(ALL.stock(lands + 1), now, "after " + lands + " lands");
            assertEquals((lands < 5 ? 1 : 0) + (lands < 6 ? 1 : 0), next.size());
        }
        assertEquals(31, ALL.stock(6).size());
    }

    /** The file with one thing changed. */
    private static List<String> errorsWith(Consumer<JsonObject> change) {
        JsonObject file = JsonParser.parseString(String.join("\n", Fixtures.lines("src", "main", "resources", "rpg", "things.json"))).getAsJsonObject();
        change.accept(file);
        return Treasure.errors(D, file);
    }

    private static JsonObject thing(JsonObject file, String id) {
        for (JsonElement e : file.getAsJsonArray("things")) if (e.getAsJsonObject().get("id").getAsString().equals(id)) return e.getAsJsonObject();
        throw new AssertionError(id);
    }

    @Test
    void aFileTheRulesCannotPlayIsRefused() {
        assertEquals(List.of(), errorsWith(f -> { }));
        List<Consumer<JsonObject>> bad = List.of(
                f -> thing(f, "Battleaxe").addProperty("say", "x".repeat(46)),
                f -> thing(f, "Battleaxe").getAsJsonObject("great").addProperty("say", "x".repeat(46)),
                f -> thing(f, "Battleaxe").addProperty("say", "12% more damage."),
                f -> thing(f, "Battleaxe").remove("great"),
                f -> thing(f, "Battleaxe").addProperty("cls", "Baker"),
                f -> thing(f, "Battleaxe").addProperty("id", "Fireball"),
                f -> thing(f, "Battleaxe").addProperty("id", "Hymn Book"),
                f -> thing(f, "Battleaxe").addProperty("colour", "red"),
                f -> thing(f, "Battleaxe").addProperty("kind", "hat"),
                f -> f.addProperty("belt", 0),
                f -> f.getAsJsonObject("kinds").addProperty("weapon", 0),
                f -> f.getAsJsonObject("chests").remove("mini"),
                f -> f.getAsJsonObject("chests").getAsJsonObject("elite").addProperty("take", 4),
                f -> f.getAsJsonObject("chests").getAsJsonObject("elite").addProperty("box", "tin"),
                f -> f.getAsJsonObject("stock").getAsJsonArray("weapon").remove(0));
        for (int i = 0; i < bad.size(); i++) assertFalse(errorsWith(bad.get(i)).isEmpty(), "change " + i + " is not seen");
        assertThrows(IllegalArgumentException.class, () -> new Treasure(D, new java.io.StringReader("{\"things\": []}")));
    }

    // ================================================================================= the model's own

    private static List<String> words(JsonElement a) {
        List<String> out = new ArrayList<>();
        for (JsonElement e : a.getAsJsonArray()) out.add(e.getAsString());
        return out;
    }

    /** A band that has what the model's had. */
    private record Band(Supplies s, Picks p, Hoard h, int seats) {
        static Band of(JsonObject doc) {
            List<String> heroes = words(doc.get("heroes"));
            Rules k = rules();
            Supplies s = new Supplies(0);
            Picks p = new Picks(k, D.growth(), new Rng(1), List::of);
            JsonObject has = doc.getAsJsonObject("has");
            s.potions = has.get("potions").getAsInt();
            s.belt.addAll(words(has.get("belt")));
            s.relics.addAll(words(has.get("relics")));
            for (Map.Entry<String, JsonElement> e : has.getAsJsonObject("worn").entrySet()) {
                int seat = Integer.parseInt(e.getKey());
                JsonObject g = e.getValue().getAsJsonObject();
                List<String> great = words(g.get("great"));
                for (String kind : List.of("weapon", "charm")) {
                    if (g.get(kind).isJsonNull()) continue;
                    Treasure.Item x = ALL.item(g.get(kind).getAsString());
                    p.puts(seat, x, false);
                    if (great.contains(kind)) p.puts(seat, x, true);
                }
                for (String r : words(g.get("relics"))) p.puts(seat, ALL.item(r), false);
            }
            return new Band(s, p, new Hoard(ALL, heroes, s, p), heroes.size());
        }

        /** What it has, in the model's words. */
        String has() {
            JsonObject o = new JsonObject();
            o.addProperty("potions", s.potions);
            o.add("belt", strings(s.belt));
            o.add("relics", strings(s.relics));
            JsonObject worn = new JsonObject();
            for (int seat = 0; seat < seats; seat++) {
                JsonObject g = new JsonObject();
                List<String> great = new ArrayList<>();
                for (Treasure.Kind kind : List.of(Treasure.Kind.WEAPON, Treasure.Kind.CHARM)) {
                    g.addProperty(kind.word, p.wears(seat, kind));
                    if (p.great(seat, kind)) great.add(kind.word);
                }
                great.sort(null);
                g.add("great", strings(great));
                g.add("relics", strings(p.relics(seat)));
                worn.add(String.valueOf(seat), g);
            }
            o.add("worn", worn);
            return new com.google.gson.GsonBuilder().serializeNulls().create().toJson(o);
        }

        private static JsonArray strings(List<String> list) {
            JsonArray a = new JsonArray();
            list.forEach(a::add);
            return a;
        }
    }

    private static String text(JsonElement e) {
        return new com.google.gson.GsonBuilder().serializeNulls().create().toJson(e);
    }

    /** Every chest and every stall of the fixture: the same things for the same heroes on the same draws, and the same band after taking some. */
    @Test
    void everyChestAndStallIsTheModels() {
        int n = 0, great = 0;
        for (JsonObject doc : LINES) {
            if (!doc.has("deal")) continue;
            n++;
            String at = "line " + n + " (" + doc.get("deal").getAsString() + " for " + doc.get("heroes") + ")", kind = doc.get("deal").getAsString();
            Band b = Band.of(doc);
            assertEquals(text(doc.get("has")), b.has(), at);
            Set<String> stock = doc.get("lands").isJsonNull() ? null : ALL.stock(doc.get("lands").getAsInt());
            Rng rng = new Rng(doc.get("seed").getAsLong());
            List<Hoard.One> on = new ArrayList<>(kind.equals("stall") ? b.h.stall(stock, rng)
                    : b.h.chest(kind, doc.get("land").getAsInt(), words(doc.get("foes")), words(doc.get("left")), rules().RD.get("GREAT", -1), stock, 0, rng));
            JsonArray said = new JsonArray();
            for (Hoard.One x : on) {
                JsonArray a = new JsonArray();
                a.add(x.item().id);
                a.add(x.seat());
                a.add(x.great() ? 1 : 0);
                said.add(a);
                if (x.great()) great++;
            }
            assertEquals(text(doc.get("on")), text(said), at);
            assertEquals(doc.get("after").getAsString(), Long.toUnsignedString(rng.state()), at + ": the draws");
            for (JsonElement e : doc.getAsJsonArray("takes")) {
                JsonObject t = e.getAsJsonObject();
                Hoard.One x = on.remove(t.get("i").getAsInt()), would = b.h.instead(x), old = b.h.put(x);
                assertEquals(would, old, at);
                assertEquals(t.get("old").isJsonNull() ? null : t.get("old").getAsString(), old == null ? null : old.item().id, at);
                assertEquals(text(t.get("has")), b.has(), at + ", after the " + x.called());
                if (x.seat() >= 0) assertEquals(x, b.h.worn(x.seat(), x.item().kind), at);
            }
            assertEquals(on, Hoard.read(ALL, b.seats, Hoard.json(on)), at + ": in a save");
        }
        assertEquals(300, n);
        assertTrue(great > 20, "great ones among them: " + great);
    }

    /** What every thing says to a hero of each class at three levels, both steps, its numbers that hero's. */
    @Test
    void everyTextIsTheModels() {
        int n = 0;
        for (JsonObject doc : LINES) {
            if (!doc.has("texts")) continue;
            Rules k = rules();
            Unit u = Unit.hero(k, D.hero(doc.get("texts").getAsString()), doc.get("level").getAsInt());
            Grown.put(k, D.growth(), u, null);
            for (Map.Entry<String, JsonElement> e : doc.getAsJsonObject("says").entrySet()) {
                Treasure.Item x = ALL.item(e.getKey());
                assertNotNull(x, e.getKey());
                JsonArray steps = e.getValue().getAsJsonArray();
                assertEquals(x.grows() ? 2 : 1, steps.size(), x.id);
                for (int s = 0; s < steps.size(); s++) {
                    JsonArray t = steps.get(s).getAsJsonArray();
                    assertEquals(t.get(0).getAsString(), ALL.say(k, x, s > 0, u), x.id);
                    assertEquals(t.get(1).getAsString(), ALL.more(k, x, s > 0, u), x.id);
                    assertTrue(t.get(0).getAsString().length() <= Treasure.SAY && !(t.get(0).getAsString() + t.get(1).getAsString()).contains("{"), t.toString());
                    n++;
                }
            }
        }
        assertEquals(15 * (45 * 2 - 14 - 2 * 12), n);       // fifteen heroes; weapons and charms at two steps; a hero reads its own class's three weapons alone
        assertNull(ALL.item("No such thing"));
    }
}
