package dev.fragment.rpg.world;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.joml.Vector3d;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * What makes a camp the band's own (rpg/camp.json, written with the models by design/render/camp6.py): each of them has a corner, with a bed in
 * the colours of their class and what they carry on its stand; and what they have beaten hangs on the camp's board from the night after it fell.
 * A drawn camp says where all that goes (tools/places, spots "roll:n", "own:n" and "trophy:n"). Plain: it only says which blocks go where.
 */
final class Camp {
    private Camp() { }

    /** One block of a camp's: where, and how it is turned (0 its front to the south, 1 east, 2 north, 3 west). */
    record Put(int x, int y, int z, String block, int turn) { }

    private static final Map<String, String> WAYS = new LinkedHashMap<>(), BEDS = new LinkedHashMap<>(), OWN = new LinkedHashMap<>();
    /** Block by block, whose it was. */
    private static final Map<String, List<String>> TROPHIES = new LinkedHashMap<>();
    private static final List<String> GREAT = new ArrayList<>();

    static {
        try (InputStream in = Camp.class.getResourceAsStream("/rpg/camp.json")) {
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            words(o.getAsJsonObject("ways"), WAYS);
            words(o.getAsJsonObject("beds"), BEDS);
            words(o.getAsJsonObject("own"), OWN);
            for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("trophies").entrySet()) {
                List<String> of = new ArrayList<>();
                for (JsonElement c : e.getValue().getAsJsonArray()) of.add(c.getAsString());
                TROPHIES.put(e.getKey(), of);
            }
            for (JsonElement e : o.getAsJsonArray("great")) GREAT.add(e.getAsString());
        } catch (Exception e) {
            throw new IllegalStateException("rpg/camp.json cannot be read", e);
        }
    }

    private static void words(JsonObject o, Map<String, String> to) {
        for (Map.Entry<String, JsonElement> e : o.entrySet()) to.put(e.getKey(), e.getValue().getAsString());
    }

    /** Off by hand, with everything else of the camp's that was drawn on Dec 24 (-Dfragment.rpg.camp=false): then a camp is what it was before. */
    static volatile boolean on = !"false".equals(System.getProperty("fragment.rpg.camp"));

    /** Is a spot of a drawn camp a room for something of the band's (Site.rooms), and no place to go to? */
    static boolean room(String spot) {
        return spot.startsWith("roll:") || spot.startsWith("own:") || spot.startsWith("trophy:");
    }

    /** The sign over a way to a stop of this kind, in small letters; null for none. */
    static String way(String kind) {
        return !on ? null : kind.equals("mini") ? WAYS.get("boss") : WAYS.get(kind);
    }

    /** Which trophies hang for what was beaten, creature by creature in the order they fell: each once, the latest last; more than there is room for lose the earliest, the great ones never. */
    static List<String> trophies(List<String> beaten, int room) {
        Set<String> all = new LinkedHashSet<>();
        for (String c : beaten) for (Map.Entry<String, List<String>> e : TROPHIES.entrySet()) if (e.getValue().contains(c)) all.add(e.getKey());
        List<String> out = new ArrayList<>(all);
        for (int i = 0; out.size() > room && i < out.size(); ) {
            if (GREAT.contains(out.get(i))) i++;
            else out.remove(i);
        }
        while (out.size() > room) out.removeFirst();
        return out;
    }

    /** What goes up in a camp once it stands. classes: the band's, by seat; beaten: every creature that has fallen, in order. */
    static List<Put> furnish(Site site, List<String> classes, List<String> beaten) {
        List<Put> out = new ArrayList<>();
        if (!on) return out;
        for (int i = 0; i < classes.size(); i++) {
            put(out, site.rooms().get("roll:" + (i + 1)), BEDS.get(classes.get(i)));
            put(out, site.rooms().get("own:" + (i + 1)), OWN.get(classes.get(i)));
        }
        List<Spot> places = site.rooms().entrySet().stream().filter(e -> e.getKey().startsWith("trophy:")).map(Map.Entry::getValue).toList();      // in the order they were drawn
        List<String> hang = trophies(beaten, places.size());
        // the great ones have the first places, before one's eyes
        List<String> order = new ArrayList<>(hang.stream().filter(GREAT::contains).toList());
        for (int i = hang.size() - 1; i >= 0; i--) if (!GREAT.contains(hang.get(i))) order.add(hang.get(i));
        for (int i = 0; i < order.size(); i++) put(out, places.get(i), order.get(i));
        return out;
    }

    /** What a journey may have beaten by the camp at a clearing of a land, for a walk that has none behind it. */
    static List<String> example(int land, int clearing) {
        List<List<String>> all = List.of(List.of("Wolf", "Trork Warrior", "Zombie", "Aberrant Brute", "Spider", "Mosshorn", "Root Spirit", "Trork Chieftain"),
                List.of("Goblin Scrapper", "Goblin Lobber", "Goblin Miner", "Firesteel Golem", "Magma Toad", "Feastmaster"), List.of("Void Larva", "Void Eye", "Void Spectre", "Voidtaken Bear", "Void Fiend"));
        List<String> out = new ArrayList<>();
        for (int l = 1; l <= Math.min(land, all.size()); l++) out.addAll(all.get(l - 1).subList(0, l < land ? all.get(l - 1).size() : Math.min(all.get(l - 1).size() - 1, clearing / 2 + 1)));
        return out;
    }

    private static void put(List<Put> out, Spot s, String block) {
        if (s == null || block == null) return;
        Vector3d at = s.at();
        // a block's front looks where the spot does: yaw 0 looks north, and a quarter turn takes the south to the east
        out.add(new Put((int) Math.floor(at.x), (int) Math.floor(at.y + 0.01), (int) Math.floor(at.z), block, Math.floorMod((int) Math.round(s.yaw() / (Math.PI / 2)) + 2, 4)));
    }
}
