package dev.fragment.rpg.stage;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.junit.jupiter.api.Test;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** What a won fight leaves: every thing has its model, its picture, its item; the chest's rhythm; where the three stand; and which of them he means. */
class TreasureTest {
    private static final Treasure T = Treasure.defaults();
    private static final Path PACK = Path.of("assets"), ITEMS = PACK.resolve("Server/Item/Items/FragmentRPG/Hands"), KIT = PACK.resolve("Common/UI/Custom/Hud/FragmentRPG/Kit");

    private static JsonObject read(Path p) throws IOException {
        return JsonParser.parseString(Files.readString(p)).getAsJsonObject();
    }

    /** 15 weapons, three a class; 16 charms; 6 bottles; 8 relics. Each is in the pack as it floats, in the kit as a picture; what may be found again has its great version of all of it. */
    @Test
    void everyThingHasAllItNeeds() throws IOException {
        List<String> kinds = T.things().values().stream().map(Treasure.Thing::kind).toList();
        assertEquals(List.of(15, 16, 6, 8), List.of("weapon", "charm", "bottle", "relic").stream().map(k -> java.util.Collections.frequency(kinds, k)).toList());
        for (String cls : List.of("Tank", "Warrior", "Mage", "Healer", "Ranger")) assertEquals(3, T.things().values().stream().filter(t -> cls.equals(t.cls())).count(), cls);
        JsonObject kit = read(Path.of("src/main/resources/rpg/kit.json"));
        Set<Integer> pictures = new HashSet<>();
        for (Treasure.Thing t : T.things().values()) {
            assertEquals(t.kind().equals("weapon") || t.kind().equals("charm"), t.great(), t.name());
            for (boolean great : t.great() ? new boolean[]{false, true} : new boolean[]{false}) {
                String name = t.name() + (great ? ", great" : "");
                assertTrue(kit.has(t.kit(great)), name + " has no picture");
                BufferedImage im = ImageIO.read(KIT.resolve(t.kit(great) + ".png").toFile());
                assertEquals(96, im.getWidth(), name);
                assertTrue(pictures.add(Arrays.hashCode(im.getRGB(0, 0, 96, 96, null, 0, 96))), name + " has another's picture");
                Pieces.Look l = Pieces.defaults().look(t.word(great));
                assertNotNull(l, name + " is no piece");
                assertEquals(t.model(great), l.model(), name);
                JsonObject sets = read(PACK.resolve("Server/Models/" + l.model() + ".json")).getAsJsonObject("AnimationSets");
                assertEquals(Set.of("On", "Loop", "Off", "Worn", "Fires"), sets.keySet(), name);
                if (!t.kind().equals("weapon")) continue;
                for (String item : t.road() == null ? List.of(t.hand(great)) : List.of(t.hand(great), t.road(great))) {
                    JsonObject o = read(ITEMS.resolve(item + ".json"));
                    for (String part : List.of("Model", "Texture")) assertTrue(Files.exists(PACK.resolve("Common").resolve(o.get(part).getAsString())), item + ": " + o.get(part));
                    if (item.startsWith("Rpg_Hand_")) {
                        assertEquals(item.split("_")[2], o.get("PlayerAnimationsId").getAsString(), item + " is held by the clips its name says");
                        assertFalse(o.has("Parent"), item + " can do something");
                    } else assertTrue(o.has("Parent"), item + " strikes nobody");
                }
            }
        }
        assertEquals("Rpg_Hand_Shield_WallShield", T.thing("Wall Shield").hand(false));
        assertTrue(T.thing("Wall Shield").off());
        assertNull(T.thing("Wall Shield").road(), "his own sword stays in the right hand");
        assertEquals("Got_RedBottle", T.thing("Red Bottle").kit(true), "a bottle has no great version");
    }

    /** The three chests with every clip they are played by, the lights by day and by night, the three materials, the star. */
    @Test
    void theChestHasItsClips() throws IOException {
        assertEquals(Set.of("wood", "iron", "gold"), T.boxes().keySet());
        for (Treasure.Box b : T.boxes().values()) {
            JsonObject sets = read(PACK.resolve("Server/Models/" + Pieces.defaults().look(b.word()).model() + ".json")).getAsJsonObject("AnimationSets");
            assertEquals(Set.of("On", "Loop", "Off", "Opens", "Open", "Jolt_Bottle", "Jolt_Charm", "Jolt_Weapon", "Jolt_Relic"), sets.keySet(), b.word());
            for (String c : List.of("Loop", "Open")) assertTrue(sets.getAsJsonObject(c).getAsJsonArray("Animations").get(0).getAsJsonObject().get("Looping").getAsBoolean(), b.word() + ": " + c + " stops");
        }
        for (String k : Treasure.KINDS) for (boolean night : new boolean[]{false, true}) assertNotNull(Pieces.defaults().look(T.light(k, night)), k);
        for (String s : List.of("timber", "stone", "crystal")) assertNotNull(Pieces.defaults().look(T.stuff(s)), s);
        assertNotNull(Pieces.defaults().look("Chest_Star"));
    }

    /** The rhythm the references gave: under two seconds and a half until he may take, a golden chest half a second longer. */
    @Test
    void theRhythmIsKept() {
        Treasure.Rhythm wood = Treasure.rhythm("wood"), gold = Treasure.rhythm("gold");
        assertEquals(27 * 33, wood.jolts());
        assertEquals(9 * 33, wood.opens() - wood.jolts());
        assertTrue(wood.outer() < wood.best() && wood.best() < wood.may(), "the best comes last");
        assertTrue(wood.may() < 2000 && gold.may() < 2500, wood + ", " + gold);
        assertEquals(15 * 33, gold.opens() - wood.opens());
    }

    /** The best of them stands in the middle, whichever came first; the three stand apart, and none in the chest. */
    @Test
    void theBestStandsInTheMiddle() {
        assertEquals(List.of(1, 0, 2), Treasure.order(List.of("weapon", "bottle", "charm"), List.of(false, false, false)));
        assertEquals(List.of(0, 2, 1), Treasure.order(List.of("bottle", "charm", "weapon"), List.of(false, false, false)));
        assertEquals(List.of(0, 1, 2), Treasure.order(List.of("charm", "charm", "charm"), List.of(false, true, false)), "a great one before a plain one of its kind");
        assertEquals("weapon", Treasure.dearest(List.of("bottle", "weapon", "charm")));
        double[] chest = {10, 5, 20};
        List<double[]> at = new ArrayList<>();
        for (int i = 0; i < 3; i++) at.add(Treasure.place(i, 3, chest, 0, 1));              // he stands toward +z and looks along -z: his left is -x
        assertTrue(at.get(0)[0] < at.get(1)[0] && at.get(1)[0] < at.get(2)[0], "from his left to his right");
        for (int i = 0; i < 2; i++) assertTrue(Math.hypot(at.get(i)[0] - at.get(i + 1)[0], at.get(i)[2] - at.get(i + 1)[2]) >= 1.5, "a block and a half apart");
        for (double[] p : at) assertTrue(p[2] - chest[2] > 1.2, "before the chest");
        for (Treasure.Thing t : T.things().values()) assertTrue(Treasure.high(t) - t.tall() * Treasure.size(t) / 2 > 0.15, t.name() + " stands in the ground");
    }

    /** He means what he looks at; standing among them, the one beside him; looking away, none; and he does not lose it for a glance. */
    @Test
    void whichOneHeMeans() {
        double[] chest = {0, 0, 0}, eye = {0, 1.6, 7};
        List<double[]> at = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            double[] p = Treasure.place(i, 3, chest, 0, 1);
            at.add(new double[]{p[0], 1.3, p[2]});
        }
        for (int i = 0; i < 3; i++) {
            double yaw = Math.atan2(-(at.get(i)[0] - eye[0]), -(at.get(i)[2] - eye[2]));
            assertEquals(i, Treasure.means(eye, yaw, -0.05, at, -1), "looking at " + i);
            assertEquals(i, Treasure.means(eye, yaw, 0.35, at, -1), "over its head");
        }
        assertEquals(-1, Treasure.means(eye, Math.PI, 0, at, 1), "he has turned round");
        assertEquals(-1, Treasure.means(new double[]{0, 1.6, 14}, 0, 0, at, -1), "too far off");
        double between = Math.atan2(-(at.get(2)[0] * 0.52), -(at.get(2)[2] - eye[2]));
        assertEquals(1, Treasure.means(eye, between, 0, at, 1), "a glance is not enough");
        assertEquals(2, Treasure.means(eye, between * 1.6, 0, at, 1));
        List<double[]> gone = new ArrayList<>(at);
        gone.set(1, null);
        assertTrue(Treasure.means(eye, 0, 0, gone, 1) != 1, "what is taken is not meant");
    }

    @Test
    void whatFliesArrives() {
        double[] a = {0, 0, 0}, b = {3, 1, 4};
        assertEquals(0, Treasure.flight(a, b, 0, 1)[0], 1e-9);
        double[] end = Treasure.flight(a, b, 1, 1);
        for (int i = 0; i < 3; i++) assertEquals(b[i], end[i], 1e-9);
        assertTrue(Treasure.flight(a, b, 0.5, 1)[1] > 1, "over a bow");
    }
}
