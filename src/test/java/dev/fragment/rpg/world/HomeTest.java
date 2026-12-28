package dev.fragment.rpg.world;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.home.Base;
import dev.fragment.rpg.home.BasePlan;
import dev.fragment.rpg.home.HomeBook;
import dev.fragment.rpg.home.HomeDay;
import dev.fragment.rpg.home.HomeScene;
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
    private static final Pattern OPEN = Pattern.compile("^(Empty|water)$|Plant|Grass_|Flower|Torch|Candle|Lamp|Lantern|Rubble|Deco|Fire|Smoke|Vine|Bush|Banner|Fence|Sign|Fragment_Rpg_(Gl|Board|Smoke)|Food|_Flap|_Door|Rope|Pillar_Base|Cloth_Roof|Painting");
    private static final List<List<String>> BANDS = List.of(List.of(), List.of("Otto", "Hester", "Quince", "Cobb"), List.of("Nell", "Barnaby", "Yarrow", "Linnet"), List.of("Kit", "Amos", "Otto", "Cobb"), List.of("Otto", "Hester", "Cobb"));

    /** The base with every place at one level. */
    private static Base all(int level) {
        Base.Shown b = new Base.Shown(null);
        for (String p : Base.PLACES) b.set(p, level);
        for (String s : List.of("timber", "stone", "crystal")) b.heap(s, level * 15);
        return b;
    }

    /** Everything of ours at a stage, the game's own prefabs left out: a cell that was cleared is not in it. Every place is a plot. */
    private static Map<HomePlan.Cell, HomePlan.Block> cells(int stage) {
        return cells(stage, all(0));
    }

    private static Map<HomePlan.Cell, HomePlan.Block> cells(int stage, Base base) {
        Map<HomePlan.Cell, HomePlan.Block> all = new HashMap<>();
        for (HomePlan.Piece p : PLAN.pieces()) {
            HomePlan.Cell at = p.where(stage, 0);
            if (at != null) p.cells().forEach((c, b) -> all.put(new HomePlan.Cell(c.x() + at.x(), c.y() + at.y(), c.z() + at.z()), b));
        }
        all.putAll(PLAN.own(stage));
        all.putAll(PLAN.base().blocks(stage, base));
        all.values().removeIf(HomePlan.Block::nothing);
        return all;
    }

    private static boolean solid(Map<HomePlan.Cell, HomePlan.Block> all, int x, int y, int z) {
        HomePlan.Block b = all.get(new HomePlan.Cell(x, y, z));
        return b != null && (!OPEN.matcher(b.name()).find() || b.name().startsWith("Soil_") || b.name().endsWith("_Full"));
    }

    /** Whoever sits on a bench is where the bench is. */
    private static final Set<String> SEATED = Set.of("perch", "eat");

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

    // ---- the base

    @Test
    void theEightPlacesAndTheFiveStationsAreTheOnesTheBookKnows() {
        BasePlan b = PLAN.base();
        assertEquals(Base.PLACES, b.places().stream().map(BasePlan.Place::key).toList());
        assertEquals(Base.STATIONS, b.stations(5).stream().map(BasePlan.Station::key).toList());
        assertEquals(List.of("yard", "forge", "library", "kitchen", "still", "hall"), b.places(1).stream().map(BasePlan.Place::key).toList(), "the harbour comes with the ship, the chart room with the lighthouse");
        assertEquals(8, b.places().stream().map(BasePlan.Place::keeper).distinct().count(), "nobody keeps two");
        for (BasePlan.Place p : b.places()) {
            assertEquals(Base.TOP + 1, p.levels().size(), p.key());
            assertTrue(PLAN.everybody().contains(p.keeper()), p.keeper());
            assertEquals(p.at(p.least()), p.at(0), "it never falls below its least");
        }
        for (BasePlan.Store s : b.stores()) {
            assertTrue(s.of(0).isEmpty(), "nothing lies there that was not brought home");
            for (int i = 1; i < s.from().size(); i++) assertTrue(s.of(s.from().get(i)).size() > s.of(s.from().get(i - 1)).size() || !s.of(s.from().get(i)).equals(s.of(s.from().get(i - 1))), s.kind() + " " + i);
        }
    }

    /** Whatever stands at whatever level: he gets to everything one touches and to everybody's spot, and nobody stands in a wall. */
    @Test
    void everyStationAndEverySpotIsWalkedToAtEveryLevel() {
        List<String> out = new ArrayList<>();
        for (int s : new int[]{1, 3, 5}) for (int n = 0; n <= Base.TOP; n++) {
            Base base = all(n);
            Map<HomePlan.Cell, HomePlan.Block> all = cells(s, base);
            Set<HomePlan.Cell> seen = walked(all);
            String at = "stage " + s + ", all at " + n + ": ";
            for (BasePlan.Place p : PLAN.base().places(s)) {
                BasePlan.Level l = p.at(n);
                if (!near(seen, l.stand().x(), l.stand().y(), l.stand().z(), 1)) out.add(at + "nobody gets to the thing one touches of " + p.key());
                assertTrue(Math.hypot(l.stand().x() - l.touch().x(), l.stand().z() - l.touch().z()) < 3, p.key() + " is out of reach");
                assertTrue(l.arrow().y() - l.touch().y() > 1.2 && l.arrow().y() - l.touch().y() < 3.2, p.key() + ": the arrow hangs over the thing");
                l.goals().forEach((k, g) -> {
                    if (!near(seen, g.x(), g.y(), g.z(), 1)) out.add(at + "nobody gets to " + k + " in " + p.key());
                });
                assertFalse(l.works().isEmpty(), p.key() + " " + n + " has no work");
                List<BasePlan.Work> spots = new ArrayList<>(l.works());
                spots.addAll(l.used());
                for (BasePlan.Work w : spots) {
                    assertNotNull(PLAN.does(w.does()), "nobody knows how to " + w.does());
                    if (!near(seen, w.x(), w.y(), w.z(), 2)) out.add(at + "nobody gets to where one does " + w.does() + " in " + p.key());
                }
            }
            for (BasePlan.Station t : PLAN.base().stations(s)) if (!near(seen, t.stand().x(), t.stand().y(), t.stand().z(), 1)) out.add(at + "nobody gets to the " + t.key());
            for (BasePlan.Work w : PLAN.base().about(s)) if (!near(seen, w.x(), w.y(), w.z(), 2)) out.add(at + "nobody gets to where one does " + w.does());
        }
        assertTrue(out.isEmpty(), () -> String.join("\n", out));
    }

    /** Every doing has motions that are there: a hero's own by role, or a clip of a set of the pack's; and what is held is a thing of the pack's. */
    @Test
    void whatTheyDoHasItsMotionAndItsTool() throws IOException {
        Map<String, Set<String>> sets = new HashMap<>();
        for (String s : List.of("Rpg_Base", "Rpg_Folk")) sets.put(s, JsonParser.parseString(Files.readString(Fixtures.root().resolve("assets/Server/Item/Animations/FragmentRPG/" + s + ".json"))).getAsJsonObject().getAsJsonObject("Animations").keySet());
        Set<String> held = new HashSet<>();
        try (var in = Files.walk(Fixtures.root().resolve("assets/Server/Item/Items/FragmentRPG"))) {
            in.forEach(f -> held.add(f.getFileName().toString().replace(".json", "")));
        }
        Heroes heroes = Look.load().heroes;
        for (String name : PLAN.doings()) {
            HomePlan.Doing d = PLAN.does(name);
            assertTrue(Set.of("", "own").contains(d.holds()) || held.contains(d.holds()), name + " holds " + d.holds());
            for (String c : d.clips()) {
                int k = c.indexOf(':');
                if (k > 0) assertTrue(sets.get(c.substring(0, k)).contains(c.substring(k + 1)), name + ": " + c);
            }
            assertTrue(PLAN.everybody().stream().allMatch(who -> d.clips().getFirst().contains(":") || heroes.named(who).look().clips().containsKey(d.clips().getFirst()) || !d.clips().getFirst().equals("sit") && heroes.named(who).look().clips().containsKey("watch")), name);
        }
    }

    /** The day at home: hours of it, at every level: each at one thing, no two at one spot, the keepers mostly at work, and nobody at one thing for ever. */
    @Test
    void nobodyIsTwiceNorTwoAtOneSpotAndEverybodyGetsAbout() {
        for (int n = 0; n <= Base.TOP; n++) {
            HomeDay day = new HomeDay(PLAN, 7 + n);
            long t = 1_000_000;
            day.begin(5, all(n), List.of("Otto", "Hester", "Cobb"), List.of(), null, false, t);
            assertEquals(Set.of("Otto", "Hester", "Cobb"), Set.copyOf(day.people().stream().filter(p -> p.does().equals("sit")).map(HomePlan.Person::who).toList()), "those who walked with him sit at the fire as he comes in");
            Map<String, Set<String>> did = new HashMap<>();
            int turns = 0, kept = 0;
            for (int i = 0; i < 4000; i++) {
                t += 1000;
                String who = day.turn(t, Set.of());
                if (who == null) continue;
                turns++;
                List<HomePlan.Person> all = day.people();
                assertEquals(11, all.stream().map(HomePlan.Person::who).distinct().count());
                assertEquals(11, all.size());
                for (HomePlan.Person a : all) {
                    did.computeIfAbsent(a.who(), k -> new HashSet<>()).add(a.does() + " " + a.x() + " " + a.z());
                    for (HomePlan.Person b : all) if (!a.who().equals(b.who())) assertTrue(Math.hypot(a.x() - b.x(), a.z() - b.z()) > 0.85 || Math.abs(a.y() - b.y()) > 1.4, a.who() + " and " + b.who() + " at one spot: " + a.does());
                }
                BasePlan.Place p = PLAN.base().kept(who);
                if (p != null && p.at(n).works().stream().anyMatch(w -> w.x() == day.of(who).x() && w.z() == day.of(who).z())) kept++;
            }
            assertTrue(turns > 150, "somebody gets up every quarter of a minute or so: " + turns + " in 4000 s");
            assertTrue(kept > turns / 9, "a keeper goes to work more often than anywhere else: " + kept + " of " + turns);
            did.forEach((who, what) -> assertTrue(what.size() >= (who.equals("Tally") ? 1 : 3), who + " did only " + what));
        }
        HomeDay day = new HomeDay(PLAN, 3);
        day.begin(5, all(1), List.of("Nell"), List.of("Quince"), "Quince", false, 0);
        for (int i = 0; i < 300; i++) day.turn(i * 20_000L, Set.of());
        assertTrue(Math.hypot(day.of("Quince").x() - PLAN.spot("shelf:owner").x(), day.of("Quince").z() - PLAN.spot("shelf:owner").z()) < 0.1, "whoever has just got something back stays by the shelf until it was listened to");
        assertTrue(day.calls(PLAN.base().place("forge"), 9_000_000) || PLAN.base().place("forge").at(1).works().stream().anyMatch(w -> w.x() == day.of("Hester").x()), "she comes to her anvil when he does");
    }

    // ---- the silent scenes

    /**
     * Every scene: about five seconds; everybody in it lives there by then, stands on the lawn and in nothing, runs no faster than one can and jumps from no place to another; no
     * two in one spot; every motion, thing, model and sound is in the pack.
     */
    @Test
    void theScenesCanBePlayed() throws IOException {
        List<HomeScene> all = HomeScene.load();
        assertTrue(all.size() >= 24, "about two dozen: " + all.size());
        assertEquals(all.size(), all.stream().map(HomeScene::key).distinct().count());
        Path assets = Fixtures.root().resolve("assets");
        Set<String> clips = new HashSet<>();
        for (String s : List.of("Rpg_Base", "Rpg_Folk")) JsonParser.parseString(Files.readString(assets.resolve("Server/Item/Animations/FragmentRPG/" + s + ".json"))).getAsJsonObject().getAsJsonObject("Animations").keySet().forEach(c -> clips.add(s + ":" + c));
        Set<String> files = new HashSet<>();
        try (var in = Files.walk(assets.resolve("Server"))) {
            in.filter(f -> f.toString().endsWith(".json")).forEach(f -> files.add(f.getFileName().toString().replace(".json", "")));
        }
        Heroes heroes = Look.load().heroes;
        List<String> out = new ArrayList<>();
        for (HomeScene s : all) {
            assertTrue(s.ms() >= 4800 && s.ms() <= 6800, s.key() + " takes " + s.ms() + " ms");
            Map<HomePlan.Cell, HomePlan.Block> ground = cells(s.since(), all(1));
            Set<String> lives = Set.copyOf(PLAN.people(s.since(), List.of("nobody")).stream().map(HomePlan.Person::who).toList());
            for (String who : s.cast().keySet()) {
                if (!lives.contains(who)) out.add(s.key() + ": " + who + " does not live there at stage " + s.since());
                HomeScene.At was = null;
                for (int t = 0; t <= s.ms(); t += 50) {
                    HomeScene.At a = s.at(who, t, 0.5, -10);
                    if (!a.clip().isEmpty() && !clips.contains(a.clip()) && !heroes.named(who).look().clips().containsKey(a.clip())) out.add(s.key() + ": nobody has the motion " + a.clip());
                    if (!a.holds().equals("own") && !a.holds().isEmpty() && !files.contains(a.holds())) out.add(s.key() + ": nothing is called " + a.holds());
                    int x = (int) Math.floor(a.x()), z = (int) Math.floor(a.z());
                    if (a.up() < 0.05 && (!solid(ground, x, 0, z) || solid(ground, x, 1, z) || solid(ground, x, 2, z))) out.add(s.key() + ": " + who + " is in something at " + t + " ms: " + a.x() + " " + a.z());
                    if (was != null) {
                        double v = Math.hypot(a.x() - was.x(), a.z() - was.z()) / 0.05;
                        if (v > 6.5 && a.up() < 0.5 && was.up() < 0.5) out.add(s.key() + ": " + who + " goes " + Math.round(v) + " blocks a second at " + t + " ms");
                    }
                    was = a;
                    for (String other : s.cast().keySet()) {
                        if (other.compareTo(who) <= 0) continue;
                        HomeScene.At b = s.at(other, t, 0.5, -10);
                        if (Math.hypot(a.x() - b.x(), a.z() - b.z()) < 0.5 && Math.abs(a.up() - b.up()) < 0.6) out.add(s.key() + ": " + who + " and " + other + " in one spot at " + t + " ms");
                    }
                }
            }
            for (HomeScene.Piece p : s.pieces()) {
                if (!files.contains(p.model())) out.add(s.key() + ": no model " + p.model());
                else if (!clipsOf(assets, p.model()).contains(p.clip())) out.add(s.key() + ": " + p.model() + " has no clip " + p.clip());
                if (p.on() != null) assertTrue(s.cast().containsKey(p.on()), s.key());
            }
            for (HomeScene.Sound q : s.sounds()) if (!files.contains(q.sound())) out.add(s.key() + ": no sound " + q.sound());
        }
        assertTrue(out.isEmpty(), () -> String.join("\n", out.stream().distinct().limit(40).toList()));
    }

    private static Set<String> clipsOf(Path assets, String model) throws IOException {
        try (var in = Files.walk(assets.resolve("Server/Models"))) {
            Path f = in.filter(p -> p.getFileName().toString().equals(model + ".json")).findFirst().orElseThrow();
            return JsonParser.parseString(Files.readString(f)).getAsJsonObject().getAsJsonObject("AnimationSets").keySet();
        }
    }

    /** None twice before he has seen every one that can come; and what comes fits the day. */
    @Test
    void noSceneComesTwiceBeforeAllWereSeen() {
        List<HomeScene> all = HomeScene.load();
        java.util.Random dice = new java.util.Random(5);
        for (int stage : new int[]{1, 3, 5}) for (String after : List.of("won", "lost", "any")) {
            List<String> seen = new ArrayList<>();
            int can = (int) all.stream().filter(s -> s.fits(after, stage)).count();
            assertTrue(can >= 8, after + " at stage " + stage + ": " + can);
            for (int i = 0; i < can; i++) {
                HomeScene s = HomeScene.next(all, after, stage, seen, dice);
                assertTrue(s.fits(after, stage));
                assertFalse(seen.contains(s.key()), s.key() + " comes again after " + i + " of " + can);
                seen.add(s.key());
            }
            assertFalse(HomeScene.next(all, after, stage, seen, dice).key().equals(seen.getLast()), "the last one does not come twice running");
        }
        assertEquals("first", HomeScene.next(all, "first", 1, List.of(), dice).key());
        assertTrue(all.stream().filter(s -> s.when().contains("won")).count() >= 8 && all.stream().filter(s -> s.when().contains("lost")).count() >= 8);
    }

    @Test
    void theScenesAreWhatTheirScriptWrites() throws Exception {
        for (String script : List.of("tools/home_scenes.py", "tools/base_assets.py")) {
            Process p;
            try {
                p = new ProcessBuilder("python3", script, "check").directory(Fixtures.root().toFile()).redirectErrorStream(true).start();
            } catch (IOException e) {
                assumeTrue(false, "no python3 on the path");
                return;
            }
            p.getOutputStream().close();
            String said = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
            assertTrue(p.waitFor(180, TimeUnit.SECONDS));
            assertEquals(0, p.exitValue(), said);
        }
    }

    /** Up in eight seconds at the most, the lowest first; and the whole is not much more than the island was. */
    @Test
    void aLevelGoesUpInEightSecondsAndTheIslandStaysWithinItsMeasure() {
        for (BasePlan.Place p : PLAN.base().places()) for (int n = 1; n <= Base.TOP; n++) {
            Set<Integer> high = new HashSet<>();
            Map<HomePlan.Cell, HomePlan.Block> was = p.at(n - 1).blocks(), now = p.at(n).blocks();
            now.forEach((c, b) -> {
                if (!b.equals(was.get(c))) high.add(c.y());
            });
            was.keySet().forEach(c -> {
                if (!now.containsKey(c)) high.add(c.y());
            });
            int layers = Math.min(Home.LAYERS, high.size());
            assertTrue(layers * Math.min(400, Home.MOORS_MS / Math.max(1, layers)) <= Home.MOORS_MS, p.key() + " " + n);
        }
        int most = cells(5, all(Base.TOP)).size();
        assertTrue(most < 56_203, "1.6 times what the fullest stage was before the base: " + most);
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
                if (!SEATED.contains(p.does()) && (solid(all, x, y, z) || solid(all, x, y + 1, z))) out.add("stage " + s + ": " + p.who() + " stands in something");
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
                if (!SEATED.contains(p.does()) && (solid(then, x, y, z) || solid(then, x, y + 1, z))) out.add("stage " + s + ": " + p.who() + " is in something");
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
        for (int s = 1; s <= 5; s++) for (int n = 0; n <= Base.TOP; n++) for (HomePlan.Block b : cells(s, all(n)).values()) if (b.name().startsWith("Fragment_Rpg_")) assertTrue(files.containsKey(b.name()), b.name());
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
        for (int s = 1; s <= 5; s++) for (int n = 0; n <= Base.TOP; n++) for (HomePlan.Block k : cells(s, all(n)).values()) names.add(k.name());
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
        for (int s = 1; s <= 5; s++) for (HomePlan.Cell c : cells(s, all(Base.TOP)).keySet()) {
            assertTrue(c.y() + HomeBlocks.GROUND > 40 && c.y() + HomeBlocks.GROUND < 260, "too deep or too high: " + c);
            assertTrue(Math.abs(c.x()) < 120 && Math.abs(c.z()) < 120, "too far out: " + c);
        }
    }
}
