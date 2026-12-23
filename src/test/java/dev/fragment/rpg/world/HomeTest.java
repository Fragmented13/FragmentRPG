package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomePlan;
import dev.fragment.rpg.rules.sim.Fixtures;
import dev.fragment.rpg.stage.Story;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

/** Home, the Near End, on paper: the record of runs it grows by, and its five stages as tools/home.py drew them. How it stands in a world is HomeCheck's (tools/boot/boot_here.py home). */
class HomeTest {
    private static final HomePlan PLAN = HomePlan.load();
    /** What has no body that would stop a foot, by its name: the same guess the boot here makes of the game's blocks. */
    private static final Pattern OPEN = Pattern.compile("^(Empty|water)$|Plant|Grass_|Flower|Torch|Candle|Lamp|Lantern|Rubble|Deco|Fire|Smoke|Vine|Bush|Banner|Fence|Sign|Fragment_Rpg_Gl|Food|_Flap");
    private static final List<List<String>> BANDS = List.of(List.of(), List.of("Otto", "Hester", "Quince", "Cobb"), List.of("Nell", "Barnaby", "Yarrow", "Linnet"), List.of("Kit", "Amos", "Otto", "Cobb"), List.of("Otto", "Hester", "Cobb"));

    /** Everything of ours at a stage, the game's own prefabs left out: a cell that was cleared is not in it. */
    private static Map<HomePlan.Cell, HomePlan.Block> cells(int stage) {
        Map<HomePlan.Cell, HomePlan.Block> all = new HashMap<>();
        for (HomePlan.Piece p : PLAN.pieces()) {
            HomePlan.Cell at = p.where(stage, 0);
            if (at != null) p.cells().forEach((c, b) -> all.put(new HomePlan.Cell(c.x() + at.x(), c.y() + at.y(), c.z() + at.z()), b));
        }
        all.putAll(PLAN.own(stage));
        all.values().removeIf(HomePlan.Block::nothing);
        return all;
    }

    private static boolean solid(Map<HomePlan.Cell, HomePlan.Block> all, int x, int y, int z) {
        HomePlan.Block b = all.get(new HomePlan.Cell(x, y, z));
        return b != null && (!OPEN.matcher(b.name()).find() || b.name().startsWith("Soil_") || b.name().endsWith("_Full"));
    }

    /** Where feet get to from the gate, a block up or two down at a time. */
    private static Set<HomePlan.Cell> walked(Map<HomePlan.Cell, HomePlan.Block> all) {
        HomePlan.Spot s = PLAN.spot("arrive");
        HomePlan.Cell a = new HomePlan.Cell((int) Math.floor(s.x()), (int) s.y(), (int) Math.floor(s.z()));
        Set<HomePlan.Cell> seen = new HashSet<>(Set.of(a));
        ArrayDeque<HomePlan.Cell> open = new ArrayDeque<>(seen);
        while (!open.isEmpty()) {
            HomePlan.Cell p = open.poll();
            for (int[] d : new int[][]{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) for (int up = 1; up >= -2; up--) {
                int x = p.x() + d[0], y = p.y() + up, z = p.z() + d[1];
                if (solid(all, x, y, z) || solid(all, x, y + 1, z) || !solid(all, x, y - 1, z) || up == 1 && solid(all, p.x(), p.y() + 2, p.z())) continue;
                HomePlan.Cell n = new HomePlan.Cell(x, y, z);
                if (seen.add(n)) open.add(n);
                break;
            }
        }
        return seen;
    }

    private static boolean near(Set<HomePlan.Cell> seen, double x, double y, double z, int reach) {
        for (int dx = -reach; dx <= reach; dx++) for (int dz = -reach; dz <= reach; dz++) for (int dy = -1; dy <= 1; dy++) {
            if (seen.contains(new HomePlan.Cell((int) Math.floor(x) + dx, (int) Math.floor(y) + dy, (int) Math.floor(z) + dz))) return true;
        }
        return false;
    }

    // ---- the record

    @Test
    void aLostRunIsAStepAWonOneTwoAndNoneCountsTwice() {
        HomeBook b = new HomeBook();
        assertTrue(b.add(new HomeBook.Walked(false, false, "", List.of("Otto", "Hester"), 7, 11)));
        assertFalse(b.add(new HomeBook.Walked(false, false, "", List.of("Otto", "Hester"), 7, 11)), "the same run again");
        assertTrue(b.add(new HomeBook.Walked(true, true, "Otto", List.of("Otto", "Kit"), 30, 12)));
        assertEquals(3, b.steps());
        assertEquals(1, b.steps(1));
        assertEquals(1, b.won());
        assertEquals(List.of("Otto", "Kit"), b.band());
        assertEquals(0, b.seen());
        b.seeAll();
        HomeBook r = HomeBook.read(JsonParser.parseString(b.write().toString()).getAsJsonObject());
        assertEquals(b.runs(), r.runs(), "written down and read back");
        assertEquals(2, r.seen());
        assertEquals(List.of("Otto"), r.brought());
        assertEquals(new HomeBook().runs(), HomeBook.read(JsonParser.parseString("{}").getAsJsonObject()).runs(), "an empty file is a home on its first day");
    }

    @Test
    void aWonRunBringsTheThingOfSomebodyWhoWalkedUntilTheShelfIsFull() {
        HomeBook b = new HomeBook();
        List<String> all = PLAN.everybody();
        assertEquals("Nell", b.brings(List.of("Nell", "Kit"), all));
        for (int i = 0; i < all.size(); i++) {
            String who = b.brings(List.of("Nell", "Kit"), all);
            assertFalse(who.isEmpty());
            assertFalse(b.brought().contains(who), who + " twice");
            b.add(new HomeBook.Walked(true, false, who));
        }
        assertEquals("Kit", b.runs().get(1).brought());
        assertEquals("Tally", b.runs().getLast().brought(), "his name comes last");
        assertEquals("", b.brings(List.of("Nell", "Kit"), all), "the shelf is full");
    }

    @Test
    void theStagesComeByTheirSteps() {
        assertEquals(5, PLAN.stages().size());
        assertEquals(List.of(0, 2, 5, 10, 16), PLAN.stages().stream().map(HomePlan.Stage::steps).toList());
        assertEquals(1, PLAN.reached(0));
        assertEquals(2, PLAN.left(0));
        assertEquals(1, PLAN.reached(1));
        assertEquals(1, PLAN.left(1));
        assertEquals(2, PLAN.reached(2));
        assertEquals(3, PLAN.left(2));
        assertEquals(5, PLAN.reached(99));
        assertEquals(0, PLAN.left(99));
        for (int s = 1; s < 5; s++) {
            int next = s + 1, left = 1;
            List<HomePlan.Piece> comes = PLAN.pieces().stream().filter(p -> p.drift() != null && p.from() == next).toList();
            assertEquals(1, comes.size(), "one large thing moors at stage " + next);
            HomePlan.Cell far = comes.getFirst().where(s, 3), near = comes.getFirst().where(s, left), there = comes.getFirst().where(next, 0);
            assertNotNull(near, "it is seen before it comes");
            assertTrue(away(far, there) > away(near, there) && away(near, there) > 9, "and nearer with each run");
            assertNull(comes.getFirst().where(s - 1, left), "but not two stages before");
        }
    }

    private static double away(HomePlan.Cell a, HomePlan.Cell b) {
        return Math.hypot(a.x() - b.x(), a.z() - b.z());
    }

    @Test
    void whoIsAskedAlongWalksAndNobodyElseOfTheirSeat() {
        Heroes heroes = Look.load().heroes;
        for (String who : PLAN.everybody()) {
            Heroes.Person p = heroes.named(who);
            assertNotNull(p, who + " has no body");
            boolean seat = Journeys.BAND.contains(p.cls()) && !p.cls().equals(Journeys.PLAYS);
            HomePlan.Person at = person(5, List.of(), who);
            assertEquals(seat, HomePeople.line(at, "asked") != null, who + " says they come along, and has" + (seat ? "" : " no") + " seat");
            assertNotNull(HomePeople.line(at, "stays"), who);
        }
        for (List<String> asked : List.of(List.of("Nell"), List.of("Otto", "Hester"), List.of("Nell", "Barnaby", "Linnet"), List.of("Cobb", "Hester", "Nell"))) {
            for (int i = 0; i < 20; i++) {
                long seed = Journeys.seedWith(heroes, asked);
                for (String who : asked) assertEquals(who, heroes.pick(heroes.named(who).cls(), seed).name(), "on the journey of seed " + seed);
            }
        }
        HomeBook b = new HomeBook();
        b.ask("Otto", true, List.of());
        b.ask("Hester", true, List.of());
        b.ask("Nell", true, List.of("Otto"));
        assertEquals(List.of("Hester", "Nell"), HomeBook.read(b.write()).asked(), "one for a seat, kept with the record");
        b.ask("Hester", false, List.of("Hester"));
        assertEquals(List.of("Nell"), b.asked());
    }

    // ---- the place

    @Test
    void thePlanIsWhatItsScriptWrites() throws Exception {
        Process p;
        try {
            p = new ProcessBuilder("python3", "tools/home.py", "check").directory(Fixtures.root().toFile()).redirectErrorStream(true).start();
        } catch (IOException e) {
            assumeTrue(false, "no python3 on the path");
            return;
        }
        p.getOutputStream().close();
        String out = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        assertTrue(p.waitFor(180, TimeUnit.SECONDS));
        assertEquals(0, p.exitValue(), out);
    }

    @Test
    void whoeverWalkedLastSitsAtTheFireAndNobodyIsThereTwice() {
        for (int s = 1; s <= 5; s++) for (List<String> band : BANDS) {
            List<HomePlan.Person> all = PLAN.people(s, band);
            assertEquals(all.size(), all.stream().map(HomePlan.Person::who).distinct().count(), "nobody twice at stage " + s);
            List<String> sit = all.stream().filter(p -> p.does().equals("sit")).map(HomePlan.Person::who).toList();
            assertEquals(Set.copyOf(band.isEmpty() ? PLAN.band() : band), Set.copyOf(sit), "stage " + s);
            assertTrue(all.stream().anyMatch(p -> p.who().equals("Tally") && !p.does().equals("sit")), "Tally keeps the gate");
            for (HomePlan.Person p : all) assertTrue(p.lines().size() >= 3, p.who() + " has something to say");
        }
        assertEquals(11, PLAN.people(5, List.of()).size(), "in the end everybody is home");
        Set<String> names = new HashSet<>(PLAN.everybody());
        for (HomePlan.Person p : PLAN.people(5, List.of())) assertTrue(names.remove(p.who()), p.who());
        assertTrue(names.isEmpty(), names::toString);
    }

    @Test
    void everybodyStandsOnGroundAndEverythingCanBeWalkedTo() {
        List<String> out = new ArrayList<>();
        for (int s = 1; s <= 5; s++) {
            Map<HomePlan.Cell, HomePlan.Block> all = cells(s);
            Set<HomePlan.Cell> seen = walked(all);
            for (List<String> band : BANDS) for (HomePlan.Person p : PLAN.people(s, band)) {
                int x = (int) Math.floor(p.x()), y = (int) Math.floor(p.y()), z = (int) Math.floor(p.z());
                if (!solid(all, x, y - 1, z)) out.add("stage " + s + ": " + p.who() + " stands over nothing");
                if (solid(all, x, y, z) || solid(all, x, y + 1, z)) out.add("stage " + s + ": " + p.who() + " stands in something");
                if (!near(seen, p.x(), p.y(), p.z(), 2)) out.add("stage " + s + ": nobody gets to " + p.who());
            }
            for (Map.Entry<String, HomePlan.Goal> g : PLAN.goals(s).entrySet()) if (!near(seen, g.getValue().x(), g.getValue().y(), g.getValue().z(), 1)) out.add("stage " + s + ": nobody gets to the " + g.getKey());
            HomePlan.Spot gate = PLAN.spot("gate");
            if (!near(seen, gate.x(), gate.y(), gate.z() - 8, 1)) out.add("stage " + s + ": nobody gets out through the gate");
            for (int n = 2; n <= 5; n++) {
                HomePlan.Spot a = PLAN.maybe("arrive:" + n);
                assertNotNull(a, "one looks at what comes in");
                if (!near(seen, a.x(), a.y(), a.z(), 0)) out.add("stage " + s + ": nobody can stand where one comes in to see stage " + n);
            }
        }
        assertTrue(PLAN.goals(5).size() >= 16);
        assertTrue(out.isEmpty(), () -> String.join("\n", out));
    }

    @Test
    void whatIsFoundChangesItsOwnersPlaceAndEverybodyIsStillWithinReach() {
        List<String> out = new ArrayList<>(), all = PLAN.everybody();
        for (int s = 1; s <= 5; s++) {
            Map<HomePlan.Cell, HomePlan.Block> now = cells(s), then = new HashMap<>(now);
            then.putAll(PLAN.found(s, all));
            Set<HomePlan.Cell> seen = walked(then);
            for (HomePlan.Person p : PLAN.people(s, List.of("Kit", "Amos"), all, null)) {
                int x = (int) Math.floor(p.x()), y = (int) Math.floor(p.y()), z = (int) Math.floor(p.z());
                if (!solid(then, x, y - 1, z)) out.add("stage " + s + ": " + p.who() + " is over nothing");
                if (solid(then, x, y, z) || solid(then, x, y + 1, z)) out.add("stage " + s + ": " + p.who() + " is in something");
                if (!near(seen, p.x(), p.y(), p.z(), 2)) out.add("stage " + s + ": nobody gets to " + p.who());
            }
            PLAN.goals(s).forEach((k, g) -> {
                if (!near(seen, g.x(), g.y(), g.z(), 1)) out.add("nobody gets to the " + k + " any more");
            });
        }
        for (String who : all) {
            HomePlan.Person before = person(5, List.of(), who), after = person(5, List.of(who), who);
            assertFalse(before.lines().equals(after.lines()), who + " says what they always said");
            Map<HomePlan.Cell, HomePlan.Block> put = PLAN.found(5, List.of(who));
            boolean seen = put.entrySet().stream().anyMatch(e -> !e.getValue().equals(cells(5).get(e.getKey())));
            assertTrue(seen || !after.does().equals(before.does()) || !after.plate().equals(before.plate()), "nothing is to be seen of " + who + "'s");
            for (String other : all) if (!other.equals(who)) assertEquals(person(5, List.of(), other), person(5, List.of(who), other), other + " has nothing to do with it");
        }
        assertEquals("Ned", person(1, List.of("Tally"), "Tally").plate());
        assertTrue(out.isEmpty(), () -> String.join("\n", out));
    }

    private static HomePlan.Person person(int stage, List<String> brought, String who) {
        return PLAN.people(stage, List.of("Nobody"), brought, null).stream().filter(p -> p.who().equals(who)).findFirst().orElseThrow();
    }

    @Test
    void whoeverGetsTheirThingBackStandsAtTheShelfWithTheKeeperAndTheStoryHasTheirScene() {
        for (String who : PLAN.everybody()) {
            List<HomePlan.Person> all = PLAN.people(1, List.of("Nell", "Kit", "Amos", "Yarrow"), List.of(who), who);
            List<HomePlan.Person> there = all.stream().filter(p -> Math.hypot(p.x() - PLAN.spot("shelf:owner").x(), p.z() - PLAN.spot("shelf:owner").z()) < 2).toList();
            assertTrue(there.stream().anyMatch(p -> p.who().equals(who)), who + " is not at the shelf");
            assertTrue(there.stream().anyMatch(p -> p.who().equals(HomePlan.KEEPER)), "the keeper is not at the shelf for " + who);
            assertEquals(all.size(), all.stream().map(HomePlan.Person::who).distinct().count());
            Story.Talk t = Story.defaults().talks().stream().filter(x -> x.id().equals("found_" + who.toLowerCase(java.util.Locale.ROOT))).findFirst().orElse(null);
            assertNotNull(t, "the story has no scene for " + who);
            for (Story.Speech l : t.lines()) assertTrue(l.who().equals("you") || PLAN.everybody().contains(l.who()), l.who());
        }
        HomeBook b = new HomeBook();
        assertNull(b.waits());
        b.add(new HomeBook.Walked(true, false, "Otto"));
        b.add(new HomeBook.Walked(false, false, ""));
        assertEquals("Otto", b.waits(), "it waits until it is listened to");
        b.hears("Otto");
        assertNull(b.waits());
        assertNull(HomeBook.read(b.write()).waits(), "and is not said again after a restart");
    }

    @Test
    void whatTheySayIsShortEnoughToReadStanding() {
        for (int s = 1; s <= 5; s++) for (List<String> brought : List.of(List.<String>of(), PLAN.everybody())) for (HomePlan.Person p : PLAN.people(s, List.of(), brought, null)) {
            assertTrue(p.lines().stream().filter(l -> l.when().isEmpty()).count() >= 2, p.who() + " has too little to say");
            for (HomePlan.Line l : p.lines()) {
                assertTrue(l.text().length() <= 60, p.who() + ": " + l.text());
                assertTrue(Set.of("", "won", "lost", "grown", "first", "asked", "stays").contains(l.when()), p.who() + ": " + l.when());
            }
        }
    }

    @Test
    void theStonesLieInTheGroundFromTheFireToTheGateAndOnOutAlongTheRoad() {
        List<HomePlan.Stone> path = PLAN.path();
        assertTrue(path.size() >= 60, "room for many runs: " + path.size());
        assertEquals(path.size(), path.stream().map(HomePlan.Stone::at).distinct().count());
        assertTrue(Math.hypot(path.getFirst().at().x() - PLAN.spot("fire").x(), path.getFirst().at().z() - PLAN.spot("fire").z()) < 4.5, "the first lies at the fire");
        for (int s = 1; s <= 5; s++) {
            Map<HomePlan.Cell, HomePlan.Block> all = cells(s);
            for (HomePlan.Stone p : path) {
                HomePlan.Cell c = p.at();
                assertNotNull(all.get(c), "stage " + s + ": a stone at " + c + " would lie on nothing");
                assertEquals(p.step(), all.get(c).name().endsWith("_Stairs"), "a stair where there is a stair: " + c);
                assertFalse(solid(all, c.x(), c.y() + 1, c.z()), "something stands on the stone at " + c);
            }
        }
        assertEquals("Rock_Slate_Brick_Smooth", HomeBlocks.stone(new HomeBook.Walked(false, false, ""), false));
        assertEquals("Rock_Marble_Brick_Stairs", HomeBlocks.stone(new HomeBook.Walked(true, false, ""), true));
        assertEquals("Rock_Gold_Brick_Smooth", HomeBlocks.stone(new HomeBook.Walked(true, true, ""), false));
    }

    @Test
    void theShelfHasAnEmptyPlaceForEverybodysThing() {
        assertEquals(11, PLAN.shelf().size());
        assertEquals(11, PLAN.everybody().size());
        Set<String> empty = new HashSet<>();
        for (int s = 1; s <= 5; s++) for (String who : PLAN.everybody()) {
            HomePlan.Cell c = PLAN.place(who);
            assertNotNull(PLAN.thing(who), who);
            assertTrue(solid(cells(s), c.x(), c.y() - 1, c.z()), "a board under " + who + "'s");
            assertTrue(solid(cells(s), c.x(), c.y(), c.z() + 1), "a wall behind it");
            empty.add(PLAN.own(s).get(c).name());
        }
        assertEquals(1, empty.size(), "every empty place looks the same: " + empty);
    }

    /** The things are blocks of ours: each has its file, its model and its picture in the pack, and a name; and so has whatever else of ours stands at home. */
    @Test
    void whatIsOursAtHomeIsInThePack() throws IOException {
        Path items = Fixtures.root().resolve("assets/Server/Item/Items/FragmentRPG"), common = Fixtures.root().resolve("assets/Common");
        Map<String, Path> files = new HashMap<>();
        try (var in = Files.walk(items)) {
            in.filter(f -> f.toString().endsWith(".json")).forEach(f -> files.put(f.getFileName().toString().replace(".json", ""), f));
        }
        for (int s = 1; s <= 5; s++) for (HomePlan.Block b : cells(s).values()) if (b.name().startsWith("Fragment_Rpg_")) assertTrue(files.containsKey(b.name()), b.name());
        String lang = Files.readString(Fixtures.root().resolve("assets/Server/Languages/en-US/fragmentrpg.lang"));
        for (String who : PLAN.everybody()) {
            String name = PLAN.thing(who).name();
            assertEquals("Fragment_Rpg_Lost_" + who, name);
            assertEquals(2, PLAN.thing(who).rotation(), "it looks at whoever stands before the shelf");
            assertTrue(lang.contains("\nitems." + name + ".name = "), name + " has no name");
            JsonObject t = JsonParser.parseString(Files.readString(files.get(name))).getAsJsonObject().getAsJsonObject("BlockType");
            JsonObject model = JsonParser.parseString(Files.readString(common.resolve(t.get("CustomModel").getAsString()))).getAsJsonObject();
            assertEquals(1, model.getAsJsonArray("nodes").size());
            java.awt.image.BufferedImage p = javax.imageio.ImageIO.read(common.resolve(t.getAsJsonArray("CustomModelTexture").get(0).getAsJsonObject().get("Texture").getAsString()).toFile());
            assertTrue(p.getWidth() % 32 == 0 && p.getHeight() % 32 == 0, name + ": " + p.getWidth() + " by " + p.getHeight());
            assertEquals(1, inside(model.getAsJsonArray("nodes").get(0).getAsJsonObject(), p.getWidth(), p.getHeight()), name + " takes texels from outside its picture");
        }
    }

    /** 1 if every face of a node and of all below it lies on the picture. */
    private static int inside(JsonObject node, int wide, int high) {
        JsonObject shape = node.getAsJsonObject("shape");
        if (!shape.get("type").getAsString().equals("none")) {
            JsonObject size = shape.getAsJsonObject("settings").getAsJsonObject("size");
            int x = size.get("x").getAsInt(), y = size.get("y").getAsInt(), z = size.has("z") ? size.get("z").getAsInt() : 0;
            for (Map.Entry<String, com.google.gson.JsonElement> f : shape.getAsJsonObject("textureLayout").entrySet()) {
                JsonObject o = f.getValue().getAsJsonObject().getAsJsonObject("offset");
                int w = Set.of("left", "right").contains(f.getKey()) ? z : x, h = Set.of("top", "bottom").contains(f.getKey()) ? z : y;
                if (o.get("x").getAsInt() < 0 || o.get("y").getAsInt() < 0 || o.get("x").getAsInt() + w > wide || o.get("y").getAsInt() + h > high) return 0;
            }
        }
        if (node.has("children")) for (com.google.gson.JsonElement c : node.getAsJsonArray("children")) if (inside(c.getAsJsonObject(), wide, high) == 0) return 0;
        return 1;
    }

    @Test
    void theLampTurnsInItsOwnPlace() {
        assertNull(PLAN.lamp(2));
        HomePlan.Lamp l = PLAN.lamp(3);
        assertNotNull(l);
        assertEquals(8, l.round().size());
        for (int s = 3; s <= 5; s++) for (List<HomePlan.Cell> column : l.round()) for (HomePlan.Cell c : column) {
            assertEquals(l.dark(), cells(s).get(c).name(), "the drum is shut until it turns");
        }
        for (int i = 0; i < 8; i++) assertEquals(1, Math.abs(l.round().get(i).getFirst().x() - l.round().get((i + 1) % 8).getFirst().x()) + Math.abs(l.round().get(i).getFirst().z() - l.round().get((i + 1) % 8).getFirst().z()), "side by side");
    }

    @Test
    void everyNameIsTheGames() {
        assumeTrue(Kept.folder() != null && Kept.drawn() != null, "the game's names are not kept here");
        Kept b = Paper.of(Paper.kept().getFirst()).b;
        Set<String> names = new HashSet<>(), wrong = new HashSet<>();
        for (int s = 1; s <= 5; s++) for (HomePlan.Block k : cells(s).values()) names.add(k.name());
        for (String who : PLAN.everybody()) names.add(PLAN.thing(who).name());
        for (HomePlan.Block k : PLAN.found(5, PLAN.everybody()).values()) names.add(k.name());
        names.addAll(List.of(PLAN.lamp(3).lit(), PLAN.lamp(3).dark()));
        for (boolean won : new boolean[]{true, false}) for (boolean step : new boolean[]{true, false}) names.add(HomeBlocks.stone(new HomeBook.Walked(won, false, ""), step));
        for (boolean step : new boolean[]{true, false}) names.add(HomeBlocks.stone(new HomeBook.Walked(true, true, ""), step));
        for (String n : names) if (!n.equals("water") && !n.startsWith("Fragment_Rpg_") && b.index(n) < 0) wrong.add(n);
        assertTrue(wrong.isEmpty(), wrong::toString);
    }

    @Test
    void itFitsIntoAWorld() {
        for (int s = 1; s <= 5; s++) for (HomePlan.Cell c : cells(s).keySet()) {
            assertTrue(c.y() + HomeBlocks.GROUND > 40 && c.y() + HomeBlocks.GROUND < 260, "too deep or too high: " + c);
            assertTrue(Math.abs(c.x()) < 120 && Math.abs(c.z()) < 120, "too far out: " + c);
        }
    }
}
