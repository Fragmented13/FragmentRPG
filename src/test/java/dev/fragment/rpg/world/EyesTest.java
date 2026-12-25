package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Moments;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.Shots;
import dev.fragment.rpg.stage.Stage;
import dev.fragment.rpg.stage.StagePlayer;
import dev.fragment.rpg.stage.Wear;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;

/**
 * Is what matters seen (Dec 24)? The fights of whole simulated journeys, with the forms and cards their bands have by then, are played on the board, and at
 * every fifth of a second it is held that nothing of ours gets in the way: no block, nothing worn and nobody beside the band stands between a scene's eye and the
 * one it shows; no body shows more states at its head, at its feet or on its side than it has room for; nobody wears anything into the scene of a victory; the
 * plates of the enemies lie over none of their heads; and no more models and nodes are there at once than his PC is known to bear.
 */
class EyesTest {
    private static final Look LOOK = Look.load();
    private static final RulesData DATA = RulesData.defaults();
    /** How many journeys, of each of these bands. */
    private static final int JOURNEYS = Integer.getInteger("eyes.journeys", 2);
    private static final List<String> BANDS = List.of("coop", "Tank+Ranger+Mage+Healer");
    /** The most models of ours at once, and their nodes: what was found in these fights (131 and 1,733), and a little over it: whatever comes to stand there is to stay under that. */
    private static final int MODELS = Integer.getInteger("eyes.models", 140), NODES = Integer.getInteger("eyes.nodes", 2000);
    /** How long after a scene's eye has set out the way to the one it shows has to be clear, ms. */
    private static final int CLEARS = 350;
    /** When the ground of a won fight has to be bare, from the beginning of its scene on, ms. */
    private static final int BARE = 900;

    private final Map<String, Integer> wrong = new TreeMap<>();
    private final Map<String, String> first = new TreeMap<>();
    private int models, nodes, looked, scenes, fights;
    private long sum;
    private int bare;
    private String dearest = "";

    private void wrong(String what, String where) {
        wrong.merge(what, 1, Integer::sum);
        first.putIfAbsent(what, where);
    }

    @Test
    void whatMattersIsSeen() {
        for (String band : BANDS) {
            for (long seed = 1; seed <= JOURNEYS; seed++) {
                Rules k = Rules.play();
                k.lay("foes");
                long s = seed;
                Reel.travel(k, seed, band, (j, nth) -> {
                    StagePlayer.Options opt = new StagePlayer.Options();
                    opt.walks = true;
                    opt.won = nth - 1;
                    StagePlayer stage = new StagePlayer(k, Actions.defaults(), opt);
                    Fight f = j.fight(stage);
                    stage.watch(f.party, f.foes);
                    play(f, stage, new SimPlayer(k, DATA), "journey " + s + " of " + band + ", fight " + nth);
                    j.fought(f);
                    return true;
                });
            }
        }
        System.out.println("EyesTest: " + fights + " fights, " + looked + " moments, " + scenes + " of them seen by a scene's own eye; at most " + models + " models and " + nodes + " nodes at once (" + dearest
                + "), " + sum / Math.max(1, looked) + " nodes on the average; " + bare + " moments of won scenes held to bare ground");
        List<String> all = new ArrayList<>();
        wrong.forEach((w, n) -> all.add(w + " (" + n + " times, first in " + first.get(w) + ")"));
        all.forEach(x -> System.out.println("  " + x));
        assertTrue(all.isEmpty(), all.size() + " things in the way:\n" + String.join("\n", all.subList(0, Math.min(12, all.size()))));
        assertTrue(models <= MODELS && nodes <= NODES, models + " models and " + nodes + " nodes at once: " + dearest);
    }

    private void play(Fight f, StagePlayer stage, SimPlayer sim, String where) {
        fights++;
        Board b = new Board(LOOK, f.party, f.foes, false);
        long[] since = {-1};
        int[] n = {0};
        while (true) {
            Unit u = f.advance();
            Segment seg = stage.take();
            boolean last = u == null;
            // (a won scene that sets the band out for its picture begins clean, "arc"; where the scenes do not have it yet there is nothing to hold them to)
            boolean clean = last && f.result.win && seg.cues.stream().anyMatch(c -> c.kind == Cue.Kind.SCENE && "arc".equals(c.what));
            b.begin(seg);
            b.to(seg.length, x -> {
                if (!x.looks) since[0] = -1;
                else if (since[0] < 0) since[0] = x.now;
                if (n[0]++ % 4 != 0) return;
                looked++;
                String at = where + " at " + String.format("%.1f s", x.now / 1000.0);
                room(x, at);
                cost(x, at);
                for (String h : x.extras.hiding(x)) wrong(h, at);
                if (since[0] < 0 || x.now - since[0] < CLEARS) return;
                scenes++;
                scene(x, at);
                if (last && f.result.win && x.about == null) for (Wear.Worn w : x.wear.worn(x.now)) if (w.who instanceof Unit) wrong("worn into the scene of a victory: " + w.look.word(), at);
                if (clean && x.about == null && x.now - since[0] >= BARE) ground(x, at);
            });
            if (last) return;
            Plays.answer(f, sim, u);
        }
    }

    /** Of what moves and states have laid on the ground nothing is left in the scene of a victory (his game, Dec 24: ice and frost stood behind the four). */
    private void ground(Board b, String at) {
        bare++;
        for (Grounds.Standing l : b.grounds.standing(b.now)) {
            if (!l.key().startsWith(Moments.OURS)) wrong("ground of the fight in the scene of a victory: " + (l.key().startsWith(Moments.KEPT) ? "kept " : "") + l.word() + (l.leaving() ? ", going" : ""), at);
        }
    }

    /** A body shows no more of its states at one place than there is room for, and at its head no more than two things in all. */
    private void room(Board b, String at) {
        Map<Object, Map<String, List<String>>> by = new IdentityHashMap<>();
        for (Wear.Worn w : b.wear.worn(b.now)) {
            if (!(w.who instanceof Unit) || b.wear.clip(w, b.now).startsWith("Off")) continue;
            List<String> of = Wear.WORST.get(w.look.at());
            Map<String, List<String>> mine = by.computeIfAbsent(w.who, x -> new HashMap<>());
            if (of != null && of.contains(w.look.word())) mine.computeIfAbsent(w.look.at(), x -> new ArrayList<>()).add(w.look.word());
            if (w.look.at().equals("head")) mine.computeIfAbsent("all at the head", x -> new ArrayList<>()).add(w.look.word());
        }
        for (Map<String, List<String>> mine : by.values()) mine.forEach((place, what) -> {
            if (what.size() > Wear.ROOM.getOrDefault(place, 2)) wrong("at one body's " + place + ": " + what, at);
        });
    }

    /** Nothing stands between a scene's eye and the head, the face and the chest of the one it shows; of the band, before nobody's head. */
    private void scene(Board b, String at) {
        double[] eye = b.seen()[0];
        List<Unit> of = b.about != null ? List.of(b.about) : b.side(Unit.PARTY);
        List<double[]> blocks = new ArrayList<>();
        for (Map.Entry<Grounds.Cell, String> e : b.grounds.at(b.now).entrySet()) {
            if (e.getKey().y() < 0 || e.getValue().isEmpty() || e.getValue().startsWith("Rubble") || e.getValue().startsWith("Plant")) continue;
            blocks.add(new double[]{e.getKey().x(), e.getKey().z(), e.getKey().y()});
        }
        for (Unit u : of) {
            double[] f = b.feet(u);
            if (f == null || b.bodies.get(u).down) continue;
            for (double share : b.about != null ? new double[]{0.92, 0.8, 0.6} : new double[]{0.92}) {
                double[] p = {f[0], f[1], f[2] + share * b.box(u).tall()};
                for (double[] c : blocks) if (Shots.crosses(eye, p, c, new double[]{c[0] + 1, c[1] + 1, c[2] + 1})) wrong("a block of the ground before the " + u.name + " in a scene", at);
            }
        }
        for (Wear.Worn w : b.wear.worn(b.now)) {
            List<String> all = Wear.WORST.get(w.look.at());
            boolean crowds = all != null && all.contains(w.look.word()) || w.look.shields();
            if (crowds && w.who instanceof Unit && !b.wear.clip(w, b.now).startsWith("Off") && !b.wear.clip(w, b.now).equals("Break")) wrong("worn while a scene looks: " + w.look.word(), at);
        }
    }

    /**
     * No enemy's head lies under the plates as a fight begins, whoever is met on ten journeys; and the eye goes no farther back for it than a seventh on the average (he
     * wants them large).
     */
    @Test
    void noHeadIsUnderThePlates() {
        Kit kit = Kit.load();
        Stage.Lens lens = LOOK.lens(Stage.Ranks.COLUMNS);
        Map<String, String> under = new TreeMap<>();
        int[] n = {0, 0};
        double[] back = {0, 0};
        String[] far = {""};
        for (String band : BANDS) for (long seed = 1; seed <= 5; seed++) {
            Rules k = Rules.play();
            k.lay("foes");
            Reel.travel(k, seed, band, (j, nth) -> {
                Fight f = j.fight(null);
                Board b = new Board(LOOK, f.party, f.foes, false);
                List<Stage.Seat> all = new ArrayList<>();
                for (Board.Body x : b.bodies.values()) all.add(x.laid);
                Stage.Corner c = BattleHud.corner(kit, Moments.starOf(f.foes) != null, f.foes.size());
                Stage.Shot was = Stage.fit(all, lens, Lineup.ASPECT, LOOK.rankNumbers(), LOOK.nearest()), now = Stage.clear(was, all, lens, LOOK.rankNumbers(), c);
                n[0]++;
                if (Stage.covers(was, all, lens, 1920, 1080, c)) {
                    n[1]++;
                    back[0] += now.back() / was.back() - 1;
                    if (now.back() / was.back() - 1 > back[1]) far[0] = f.foes.stream().map(u -> u.name).toList().toString();
                    back[1] = Math.max(back[1], now.back() / was.back() - 1);
                }
                if (Stage.covers(now, all, lens, 1920, 1080, c)) under.merge(f.foes.stream().map(u -> u.name).toList().toString(), "1", (x, y) -> x + "1");
                f.play(new SimPlayer(k, DATA));
                j.fought(f);
                return true;
            });
        }
        System.out.println("EyesTest: " + n[0] + " fights framed, " + n[1] + " with a head under the plates before; the eye goes back by " + Math.round(100 * back[0] / Math.max(1, n[1])) + "% for them, at most " + Math.round(100 * back[1]) + "% (" + far[0] + "); still under them: " + under);
        assertEquals(Map.of(), under, "an enemy's head under the plates");
        assertTrue(back[0] / Math.max(1, n[1]) < 0.15, "the eye goes too far back for it");
    }

    private void cost(Board b, String at) {
        Map<String, Object> f = FormSheetTest.frame(b, "");
        int m = 0, k = 0;
        Map<String, Integer> top = new TreeMap<>();
        for (String list : List.of("things", "hits")) for (Object o : (List<?>) f.get(list)) {
            Object name = ((Map<?, ?>) o).get(list.equals("things") ? "model" : "look");
            int c = name == null ? 0 : nodes((String) name);
            if (c == 0) continue;
            m++;
            k += c;
            top.merge((String) name, c, Integer::sum);
        }
        sum += k;
        models = Math.max(models, m);
        if (k <= nodes) return;
        nodes = k;
        List<Map.Entry<String, Integer>> es = new ArrayList<>(top.entrySet());
        es.sort((x, y) -> y.getValue() - x.getValue());
        dearest = at + ": " + es.subList(0, Math.min(4, es.size()));
    }

    // ---- how many nodes a model of ours has

    private static final Map<String, Integer> KNOWN = new HashMap<>();

    private static JsonObject read(String path) {
        try (InputStream in = EyesTest.class.getClassLoader().getResourceAsStream(path)) {
            return in == null ? null : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (IOException e) {
            throw new IllegalStateException(path, e);
        }
    }

    static int nodes(String model) {
        return KNOWN.computeIfAbsent(model, n -> {
            JsonObject a = n.startsWith("=") ? null : read("Server/Models/" + n + ".json"), m = a == null || !a.has("Model") ? null : read("Common/" + a.get("Model").getAsString());
            return m == null ? 0 : count(m.getAsJsonArray("nodes"));
        });
    }

    private static int count(JsonArray nodes) {
        int n = 0;
        if (nodes != null) for (JsonElement e : nodes) n += 1 + count(e.getAsJsonObject().getAsJsonArray("children"));
        return n;
    }

    // ---- the words

    /** Whatever hangs at a head has its place in the order of what is worst: a new one is not forgotten there. The gems a move is aimed with are none of these. */
    @Test
    void whatHangsAtAHeadHasItsPlace() {
        TreeSet<String> not = new TreeSet<>();
        for (Wear.Look l : Wear.load(false).looks().values()) if (l.at().equals("head") && !l.word().startsWith("aimed") && !Wear.WORST.get("head").contains(l.word())) not.add(l.word());
        assertEquals(new TreeSet<>(), not, "worn at a head, and in no order (Wear.WORST)");
        Map<String, Wear.Look> all = Wear.load(false).looks();
        Wear.WORST.forEach((place, words) -> words.forEach(w -> assertTrue(all.containsKey(w) && all.get(w).at().equals(place), w + " is not worn at the " + place)));
    }
}
