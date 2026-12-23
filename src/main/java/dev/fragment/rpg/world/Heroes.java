package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The band's people (rpg/heroes.json): who stands in a hero's seat that no player fills. Each has a role of ours, which
 * wears the person's model and holds their weapon (tools/heroes_rpg.py makes both from the same file), a name of their own,
 * and the clips, sounds and box of their class. A class of the rules that has nobody here (the Skald) keeps the stand-in of
 * stage.json, and so does a seat whose person could not be brought in (Battle.setUp).
 */
final class Heroes {
    static final String FILE = "rpg/heroes.json";

    /**
     * One of the band: their class in the rules, name, pronoun, what they look like in words, how they are played, and the idle
     * they stand in by what their right hand holds (an item's own set: Weapon_Staff_Mithril stands as Staff:Idle).
     */
    record Person(String cls, String name, String pronoun, String words, Look.UnitLook look, String idle) { }

    private final Map<String, List<Person>> by = new LinkedHashMap<>();
    /** Who is of no class and stands in no fight (heroes.json others): the keeper of the road. */
    private final List<Person> others = new ArrayList<>();
    /** 1: the player's own character is dressed as its class for a fight (heroes.json dress). Not built: 0. */
    final int dress;

    /** What the player's own hero holds in a fight, by class: the right hand's item, then the off hand's (heroes.json hands; empty: bare hands). */
    final Map<String, List<String>> hands = new LinkedHashMap<>();

    Heroes(JsonObject o) {
        JsonObject h = o.has("hands") ? o.getAsJsonObject("hands") : new JsonObject();
        if (h.has("on") && h.get("on").getAsInt() != 0) {
            for (Map.Entry<String, JsonElement> e : h.entrySet()) {
                if (!e.getValue().isJsonArray()) continue;
                List<String> of = new ArrayList<>();
                for (JsonElement i : e.getValue().getAsJsonArray()) of.add(i.getAsString());
                hands.put(e.getKey(), List.copyOf(of));
            }
        }
        dress = o.has("dress") ? o.get("dress").getAsInt() : 0;
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("heroes").entrySet()) if (e.getValue().isJsonObject()) by.put(e.getKey(), people(e.getKey(), e.getValue().getAsJsonObject()));       // (not an "about")
        if (o.has("others")) for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("others").entrySet()) others.addAll(people(e.getKey(), e.getValue().getAsJsonObject()));
    }

    private static List<Person> people(String cls, JsonObject c) {
        Look.UnitLook of = Look.unit(c);
        List<Person> who = new ArrayList<>();
        for (JsonElement p : c.getAsJsonArray("people")) {
            JsonObject j = p.getAsJsonObject();
            String name = j.get("name").getAsString();
            who.add(new Person(cls, name, j.get("pronoun").getAsString(), j.get("words").getAsString(),
                    new Look.UnitLook(role(name), null, of.clips(), of.sounds(), of.downMs(), of.box()), j.has("right") ? idle(j.get("right").getAsString()) : null));
        }
        return List.copyOf(who);
    }

    /** The idle an item has whoever holds it stand in: its set is named after its kind, the word after the first (Weapon_Longsword_Iron, 0.8.3). */
    static String idle(String item) {
        String[] w = item.split("_");
        return (w.length > 1 ? w[1] : w[0]) + ":Idle";
    }

    /** The NPC role of a person, and the model it wears: one name for both (tools/heroes_rpg.py). */
    static String role(String name) {
        return "Rpg_Hero_" + name;
    }

    /** The classes that have people. */
    java.util.Set<String> classes() {
        return java.util.Collections.unmodifiableSet(by.keySet());
    }

    /** A class's people, in the file's order; none for a class that has nobody. */
    List<Person> of(String cls) {
        return by.getOrDefault(cls, List.of());
    }

    /** Everyone, class by class. */
    List<Person> all() {
        List<Person> out = new ArrayList<>();
        for (List<Person> l : by.values()) out.addAll(l);
        return out;
    }

    /** One of the band, or one of the others who are met in the world, by name, whatever its capitals; null for nobody. */
    Person named(String name) {
        if (name == null) return null;
        for (Person p : all()) if (p.name().equalsIgnoreCase(name)) return p;
        for (Person p : others) if (p.name().equalsIgnoreCase(name)) return p;
        return null;
    }

    /**
     * Who of a class is in the band of a run with this seed: the same person in every fight of it and when it is gone on
     * with, for a saved run keeps its seed. Null for a class that has nobody.
     */
    Person pick(String cls, long seed) {
        List<Person> of = of(cls);
        if (of.isEmpty()) return null;
        long h = (seed ^ cls.hashCode()) * 0x9E3779B97F4A7C15L;
        return of.get(Math.floorMod((int) (h >>> 33), of.size()));
    }
}
