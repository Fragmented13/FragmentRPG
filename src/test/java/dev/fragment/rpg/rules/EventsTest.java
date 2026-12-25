package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;

import java.util.List;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/** The journey's content: the events and the road's book load whole, and the checker finds each thing the rules cannot play. */
class EventsTest {
    private static final RulesData D = RulesData.defaults();

    /** The errors of the events file after one change to its first event. */
    private static List<String> broken(Consumer<JsonObject> change) {
        JsonObject o = RoadBook.json(Events.FILE).deepCopy();
        change.accept(o.getAsJsonArray("events").get(0).getAsJsonObject());
        return Events.errors(o, D);
    }

    private static JsonObject answer(JsonObject e, int i) {
        return e.getAsJsonArray("answers").get(i).getAsJsonObject();
    }

    private static void finds(String what, List<String> errors) {
        assertTrue(errors.stream().anyMatch(x -> x.contains(what)), "'" + what + "' in " + errors);
    }

    @Test
    void everyEventCanBePlayed() {
        assertEquals(List.of(), Events.errors(RoadBook.json(Events.FILE), D));
        assertEquals(15, Events.defaults().all.size());
    }

    @Test
    void theCheckerFindsWhatCannotBePlayed() {
        finds("word 'treasure'", broken(e -> answer(e, 0).getAsJsonArray("hit").get(0).getAsJsonObject().addProperty("do", "treasure")));
        finds("a miss must cost", broken(e -> answer(e, 0).add("miss", new JsonArray())));
        finds("no graze", broken(e -> answer(e, 0).remove("graze")));
        finds("no answer without a roll", broken(e -> e.getAsJsonArray("answers").remove(2)));
        finds("text is one or two lines", broken(e -> e.getAsJsonArray("text").add("x".repeat(Events.LINE + 1))));
        finds("text is longer than 70", broken(e -> e.add("text", com.google.gson.JsonParser.parseString("[\"" + "x".repeat(40) + "\", \"" + "y".repeat(40) + "\"]"))));
        finds("text is at most 22 characters", broken(e -> answer(e, 0).addProperty("text", "x".repeat(Events.ANSWER + 1))));
        finds("fits 'Crusader'", broken(e -> answer(e, 0).getAsJsonObject("check").getAsJsonArray("fits").add("Crusader")));
        finds("gold takes n", broken(e -> answer(e, 0).getAsJsonArray("hit").get(0).getAsJsonObject().addProperty("who", "each")));
        finds("dc", broken(e -> answer(e, 0).getAsJsonObject("check").addProperty("dc", 40)));
        finds("Warrior fits 2 events", broken(e -> answer(e, 0).getAsJsonObject("check").add("fits", new JsonArray())));
    }

    @Test
    void theRoadsBookIsWhatTheRulesNeed() {
        RoadBook b = RoadBook.defaults();
        assertEquals(3, b.lands.size());
        assertEquals("boss", b.stops.get(b.stops.size() - 1).stop());
        assertEquals(List.of("fight", "elite", "place", "event", "trader", "shrine"), List.copyOf(b.ways.keySet()));
        assertEquals(List.of("gold", "food", "potion", "lesson"), List.copyOf(b.pays.keySet()));
        assertEquals(6, b.stations.size());
        for (RoadBook.Place p : b.places.values()) {
            for (String f : p.foes()) assertTrue(D.enemy(f) != null, f);
            assertTrue(p.line().length() <= Events.SAID && p.ask().length() <= Events.ASK, p.id());
        }
        assertEquals("gold 30+hurt 10% roller", Word.told(Events.defaults().event("cart").answers().get(0).outcomes().get(1)));
    }
}
