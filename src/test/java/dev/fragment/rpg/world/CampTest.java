package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

import static org.junit.jupiter.api.Assertions.*;

/** What makes a camp the band's own: a sign for every kind of stop, a corner for each of the four, a trophy of everything that was beaten. */
class CampTest {
    private static boolean inThePack(String block) {
        return Files.exists(Path.of("assets/Server/Item/Items/FragmentRPG/Camp", block + ".json")) && Files.exists(Path.of("assets/Common/Blocks/FragmentRPG/Camp", block.substring("Fragment_Rpg_".length()) + ".blockymodel"));
    }

    private static void creatures(JsonElement e, Set<String> to) {
        if (e.isJsonArray()) for (JsonElement x : e.getAsJsonArray()) creatures(x, to);
        if (!e.isJsonObject()) return;
        var o = e.getAsJsonObject();
        if (o.has("name") && o.get("name").isJsonPrimitive() && (o.has("armour") || o.has("ward"))) to.add(o.get("name").getAsString());
        for (var x : o.entrySet()) creatures(x.getValue(), to);
    }

    private static Set<String> all() throws IOException {
        Set<String> out = new TreeSet<>();
        for (String f : List.of("creatures", "foes")) creatures(JsonParser.parseString(Files.readString(Path.of("src/main/resources/rpg/" + f + ".json"))), out);
        assertTrue(out.size() > 30, "the creatures were read: " + out);
        return out;
    }

    @Test
    void everyKindOfStopHasASign() {
        for (String kind : List.of("fight", "elite", "mini", "boss", "event", "trader", "shrine", "place", "camp")) assertTrue(Camp.way(kind) != null && inThePack(Camp.way(kind)), kind + ": " + Camp.way(kind));
    }

    @Test
    void whateverIsBeatenLeavesATrophy() throws IOException {
        for (String c : all()) {
            List<String> left = Camp.trophies(List.of(c), 9);
            assertEquals(1, left.size(), c + " leaves " + left);
            assertTrue(inThePack(left.getFirst()), left.getFirst());
        }
    }

    @Test
    void whereThereIsNoRoomTheGreatOnesStay() throws IOException {
        List<String> beaten = new ArrayList<>(List.of("Trork Chieftain"));          // the first boss, and then everything else
        for (String c : all()) if (!beaten.contains(c)) beaten.add(c);
        String his = Camp.trophies(List.of("Trork Chieftain"), 9).getFirst();
        List<String> hang = Camp.trophies(beaten, 7);
        assertEquals(7, hang.size());
        assertTrue(hang.contains(his), his + " hangs among " + hang);
        assertEquals(List.of(), Camp.trophies(List.of(), 7), "nothing beaten, nothing hangs");
    }

    @Test
    void everyDrawnCampHasACornerForEachOfTheFour() {
        for (String land : List.of("woods", "steppe", "stones")) {
            Set<String> spots = PlacePlan.get("camp." + land).spots.keySet();
            for (int n = 1; n <= 4; n++) for (String s : List.of("roll:", "own:", "bed:")) assertTrue(spots.contains(s + n), land + " has no " + s + n);
            assertTrue(spots.stream().filter(s -> s.startsWith("trophy:")).count() >= 5, land + " has room for few trophies");
        }
    }
}
