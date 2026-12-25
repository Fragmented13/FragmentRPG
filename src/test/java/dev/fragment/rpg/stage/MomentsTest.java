package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.growth.Grown;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Predicate;

/**
 * The moments round a fight (rpg/moments.json): their data, what the stage writes of them over whole fights, and what a scene
 * may never do: keep the player for longer than it says, leave anything of his behind, come twice in a run, hide who acts next.
 */
class MomentsTest {
    private static final Moments M = Moments.defaults();
    private static final Actions A = Actions.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final int TICK = 33;

    /** The sounds the scenes name: each was read in Assets.zip 0.8.3 on Dec 21 and measured (swarm folder, sound/events_measured.json); none of them loops. */
    private static final Set<String> READ = Set.of("SFX_Eye_Void_Alerted", "SFX_Gobliterator_Arena_Horn_Local", "SFX_Golem_Earth_Slam_Impact", "SFX_Gobliterator_Intro_Impact_Local", "SFX_Ability_Ground_Slam_Spike_Erupt",
            "SFX_Bear_Voidtaken_Growl", "SFX_Goblin_Mace_Club_Slam_Impact", "SFX_Goblin_Feastmaster_Vomit_Splash", "SFX_Trork_Chieftain_Alerted", "SFX_Hedera_Scream", "SFX_Golem_Firesteel_Alerted_01",
            "SFX_Goblin_Feastmaster_VO_Rally", "SFX_Goblin_Feastmaster_Slam", "SFX_Bear_Voidtaken_Roar", "SFX_Golem_Earth_Wake", "SFX_Trork_Chieftain_Death", "SFX_Goblin_Feastmaster_VO_Death", "SFX_Eye_Void_Death");

    private record Played(Fight fight, List<Segment> segments) { }

    private static StagePlayer.Options options(boolean reduced, Set<String> seen) {
        StagePlayer.Options o = new StagePlayer.Options();
        o.reduced = reduced;
        o.seen = seen;
        return o;
    }

    private static Played fight(int stageNo, long seed, StagePlayer.Options opt) {
        Rules k = Rules.before().copy();
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(stageNo - 1);
        Rng rng = new Rng(seed);
        String kind = "Tank+Warrior+Mage+Healer";
        List<UnitDef> heroes = Parties.heroes(D, kind), allies = Parties.allies(D, kind);
        List<Unit> party = Run.party(k, heroes, allies, st.level);
        Run.stand(k, party);
        StagePlayer stage = new StagePlayer(k, A, opt);
        Fight f = new Fight(k, D, party, Run.encounter(k, D, st, rng, Run.scale(k, heroes, allies)), rng, new Supplies(2), stage);
        stage.watch(f.party, f.foes);
        SimPlayer player = new SimPlayer(k, D);
        List<Segment> out = new ArrayList<>();
        while (true) {
            Unit u = f.advance();
            out.add(stage.take());
            if (u == null) return new Played(f, out);
            Plays.answer(f, player, u);
        }
    }

    private static final List<String> EVERY = List.of("opens", Moments.ENTERS, Moments.TOLD, Moments.HALF, Moments.FALLS, "won", "lost");

    /** Every moment of a boss's fight as a segment of its own, before the whole band, with company of its own. */
    private static List<Segment> reel(String boss, boolean reduced, List<String> which) {
        Rules k = Rules.before();
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(12);
        List<Unit> party = new ArrayList<>(), foes = new ArrayList<>();
        for (String h : List.of("Tank", "Warrior", "Mage", "Healer")) party.add(Unit.hero(k, D.hero(h), 9));
        for (String e : List.of(boss, "Trork Warrior", "Trork Doctor Witch")) foes.add(Unit.enemy(k, D.enemy(e), st, k.NORMAL, false, 1));
        StagePlayer stage = new StagePlayer(k, A, options(reduced, Set.of()));
        stage.watch(party, foes);
        return stage.reel(which);
    }

    /** All of them there are: both bosses, and what any other boss and mini-boss would have, by the general scenes. */
    private static List<Segment> all(boolean reduced) {
        List<Segment> out = new ArrayList<>();
        for (String boss : List.of(Unit.BRUTE, Unit.CHIEFTAIN)) for (String m : EVERY) out.addAll(reel(boss, reduced, List.of(m)));
        return out;
    }

    // ---- the file

    @Test
    void theFileIsWhole() {
        Set<String> looks = Grounds.load().looks().keySet(), used = new HashSet<>();
        for (Moments.Scene s : M.scenes().values()) {
            assertTrue(s.length() > 0 && s.length() <= Held.LONGEST - 1500, s.name() + " is " + s.length() + " ms long");
            for (Moments.Beat b : s.beats()) {
                String where = s.name() + ", " + b.does() + " at " + b.at();
                assertTrue(b.at() < s.length(), where + ": after it is over");
                switch (b.does()) {
                    case "shot" -> assertNotNull(M.shot(b.str("shot")), where + ": no shot " + b.str("shot"));
                    case "lay" -> assertTrue(looks.contains(b.str("look")), where + ": the ground has no look " + b.str("look"));
                    case "comes" -> {
                        assertTrue(b.str("leaves") == null || looks.contains(b.str("leaves")), where + ": the ground has no look " + b.str("leaves"));
                        assertEquals(b.many("steps"), b.many("loud"), where);
                        assertEquals(b.many("steps"), b.many("jolt"), where);
                    }
                    case "sound" -> assertNotNull(M.sound(null, b.str("as")) != null ? "" : M.stars().values().stream().anyMatch(x -> x.sounds().containsKey(b.str("as"))) ? "" : null, where + ": no sound " + b.str("as"));
                    default -> { }
                }
            }
        }
        for (String m : List.of(Moments.ENTERS, Moments.FALLS)) assertTrue(M.scene(m + "-mini").length() < M.scene(m + "-boss").length(), m + ": a mini-boss's is the shorter");
        for (Map.Entry<String, Moments.Star> e : M.stars().entrySet()) {
            for (String sc : e.getValue().scenes().values()) assertNotNull(M.scene(sc), e.getKey() + " has no scene " + sc);
            for (String s : e.getValue().sounds().values()) assertTrue(READ.contains(s), e.getKey() + ": " + s + " is not on the list of sounds that were read");
            assertNotNull(e.getValue().lines().get(Moments.ENTERS), e.getKey() + " comes in without a word");
            for (String l : e.getValue().lines().values()) {
                String read = Moments.plain(l).replaceAll("\\{[a-z]+}", "2");
                assertTrue(read.length() <= 34 && read.endsWith("."), e.getKey() + ": \"" + read + "\" has " + read.length() + " letters, 34 at the most: it stands for two seconds");
            }
            used.addAll(e.getValue().scenes().values());
        }
        for (String as : List.of("horn", "step", "blow", "crack")) assertTrue(READ.contains(M.sound(null, as)), as);
        for (UnitDef d : D.enemies()) if (d.role != UnitDef.Role.NORMAL) assertTrue(M.stars().get(d.name).scenes().keySet().containsAll(List.of(Moments.ENTERS, Moments.FALLS)), d.name + " comes in as anybody does");
        assertTrue(used.containsAll(List.of("brute-comes", "chieftain-comes")));
    }

    // ---- what a scene may never do

    /** A segment on a clock as the fight plays it (world.Battle.tick), some of its cues lost; what the clock had to give back. */
    private static final class Clock {
        final Held held = new Held();
        final Segment seg;
        final Predicate<Cue> lost;
        final List<String> late = new ArrayList<>();
        private final CueSchedule cues;
        private final Map<Held.Thing, Integer> ends = new HashMap<>();
        private final Set<Beat> begun = new HashSet<>();

        Clock(Segment seg, Predicate<Cue> lost) {
            this.seg = seg;
            this.lost = lost;
            cues = new CueSchedule(seg);
        }

        void tick(int t) {
            for (Map.Entry<Held.Thing, Integer> e : List.copyOf(ends.entrySet())) {        // what runs comes to its end and says so
                if (t < e.getValue()) continue;
                held.back(e.getKey());
                ends.remove(e.getKey());
            }
            for (Beat b : seg.beats) if (b.scene() && t >= b.start && begun.add(b)) held.window(b.end());
            for (Cue c : cues.due(t)) {
                if (lost.test(c)) continue;
                held.cue(c, t);
                if (!c.scene) continue;
                switch (c.what) {
                    case "light-back" -> ends.put(Held.Thing.SKY, t + c.lasts);
                    case "slow" -> ends.put(Held.Thing.TIME, t + c.lasts);
                    case "comes" -> ends.put(Held.Thing.BODY, t + c.lasts);
                    default -> { }
                }
            }
            for (Held.Thing x : held.due(t)) {
                ends.remove(x);
                if (x != Held.Thing.TITLE) late.add(x + " at " + t);                       // a title runs out by itself
            }
        }
    }

    /**
     * Every scene is over when its length is up. By itself it has given back all it took by then; and should any one of its cues
     * be lost, or all of them from some moment on, the clock gives the rest back within two ticks. The fight goes on at that
     * very moment: no beat after a scene waits for it.
     */
    @Test
    void aSceneIsOverWhenItsTimeIsUp() {
        int tried = 0;
        for (Segment seg : all(false)) {
            for (Beat s : seg.beats) {
                if (!s.scene()) continue;
                Clock whole = new Clock(seg, c -> false);
                for (int t = 0; t <= s.end() + 3 * TICK; t += TICK) whole.tick(t);
                assertEquals(List.of(), whole.late, s + ": the clock had to give back what its own last beats should have");
                assertTrue(whole.held.none(), s + " is over and something is still out");
                List<Predicate<Cue>> ways = new ArrayList<>();
                for (Cue c : seg.cues) if (c.scene) ways.add(x -> x == c);
                for (int from = s.start; from <= s.end(); from += 5 * TICK) {
                    int after = from;
                    ways.add(x -> x.scene && x.at >= after);
                }
                for (Predicate<Cue> lost : ways) {
                    Clock k = new Clock(seg, lost);
                    for (int t = 0; t < s.end() + Held.GRACE + 2 * TICK; t += TICK) k.tick(t);
                    assertTrue(k.held.none(), s + ": with a cue lost something is still out after its end");
                    tried++;
                }
            }
        }
        assertTrue(tried > 350, "only " + tried + " ways were tried");
        for (int stage : new int[]{1, 5, 9, 27}) {
            for (Segment seg : fight(stage, 2, options(false, Set.of())).segments) {
                for (Beat s : seg.beats) {
                    if (!s.scene()) continue;
                    int next = Integer.MAX_VALUE;
                    for (Beat b : seg.beats) if (b.start >= s.end() && b != s) next = Math.min(next, b.start);
                    if (next != Integer.MAX_VALUE) assertTrue(next - s.end() <= A.small("end", 1), s + " is over and the fight goes on only at " + next);
                    Moments.Scene file = M.scene(s.name.substring(StagePlayer.SCENE.length()).split(" ")[0]);
                    boolean won = false;            // (a fall that wins the fight hands its last picture to the won scene)
                    for (Beat b : seg.beats) won |= b.start == s.end() && b.name.startsWith(StagePlayer.SCENE + "won") && s.once != null && s.once.endsWith("/" + Moments.FALLS);
                    assertEquals(won ? file.on() : file.length(), s.length, s + " lasts as long as the file says");
                }
            }
        }
    }

    /**
     * Whoever leaves, dies or is stopped in the middle of a scene, at any moment of it, gets back everything that is out at that
     * moment, told by the cues alone: the sky, the camera, time, the title, the panels, the ground, the boss's place.
     */
    @Test
    void whoLeavesInTheMiddleHasEverythingBack() {
        Set<Held.Thing> ever = EnumSet.noneOf(Held.Thing.class);
        for (Segment seg : all(false)) {
            int end = 0;
            for (Beat s : seg.beats) if (s.scene()) end = Math.max(end, s.end());
            for (int leaves = 0; leaves <= end + TICK; leaves += TICK) {
                Clock k = new Clock(seg, c -> false);
                for (int t = 0; t <= leaves; t += TICK) k.tick(t);
                Set<Held.Thing> out = out(seg, leaves / TICK * TICK), given = EnumSet.noneOf(Held.Thing.class);
                given.addAll(k.held.all());
                assertTrue(given.containsAll(out), seg.beats + ", left at " + leaves + ": " + out + " were out, and " + given + " given back");
                assertTrue(k.held.none());
                assertEquals(List.of(), k.held.due(leaves + 60000), "nothing is given back twice");
                ever.addAll(out);
            }
        }
        assertEquals(EnumSet.allOf(Held.Thing.class), ever, "a scene that takes each of them was tried");
    }

    /** What the cues played until a moment have taken and not given back, worked out without Held. */
    private static Set<Held.Thing> out(Segment seg, int t) {
        Set<Held.Thing> out = EnumSet.noneOf(Held.Thing.class);
        for (Cue c : seg.cues) {
            if (c.at > t) break;
            boolean on = t < c.at + c.lasts;
            if (c.kind == Cue.Kind.CAMERA && !c.what.equals("jolt")) out.remove(Held.Thing.CAMERA);
            if (!c.scene) continue;
            if (c.kind == Cue.Kind.GROUND && c.what.equals("lay") && !Moments.kept(c.asset)) out.add(Held.Thing.GROUND);
            if (c.kind == Cue.Kind.MOVE && on) out.add(Held.Thing.BODY);
            if (c.kind != Cue.Kind.SCENE) continue;
            switch (c.what) {
                case "light" -> out.add(Held.Thing.SKY);
                case "light-back" -> {
                    if (t >= c.at + c.lasts) out.remove(Held.Thing.SKY);
                }
                case "shot", "creep", "orbit" -> out.add(Held.Thing.CAMERA);
                case "overview" -> out.remove(Held.Thing.CAMERA);
                case "slow" -> {
                    if (on) out.add(Held.Thing.TIME);
                }
                case "title" -> {
                    if (on) out.add(Held.Thing.TITLE);
                }
                case "panels" -> {
                    if (c.to > 0) out.remove(Held.Thing.PANELS);
                    else out.add(Held.Thing.PANELS);
                }
                case "step" -> out.add(Held.Thing.GROUND);
                case "lift" -> out.remove(Held.Thing.GROUND);
                default -> { }
            }
        }
        return out;
    }

    /** Fought again after a loss a boss comes in as anybody does: no moment of the same boss is shown twice in a run, and the next run has them all again. */
    @Test
    void noBossComesTwiceInARun() {
        for (int stage : new int[]{5, 9}) {
            Set<String> run = new LinkedHashSet<>();
            Map<String, Integer> times = new HashMap<>();
            String first = null;
            for (long seed = 1; seed <= 8; seed++) {
                Played p = fight(stage, seed, options(false, run));
                List<String> now = new ArrayList<>();
                for (Segment s : p.segments) for (Beat b : s.beats) if (b.once != null) now.add(b.once);
                assertEquals(now.size(), new HashSet<>(now).size(), "in one fight: " + now);
                now.forEach(x -> times.merge(x, 1, Integer::sum));
                run.addAll(now);                                            // as the world tells the profile when each is over
                String opens = p.segments.get(0).beats.get(0).name;
                if (first == null) {
                    first = opens;
                    assertTrue(opens.contains("-comes"), opens);
                } else {
                    assertEquals(StagePlayer.SCENE + "opens", opens, "the boss comes in again in fight " + seed);
                }
            }
            for (Map.Entry<String, Integer> e : times.entrySet()) assertEquals(1, e.getValue(), e.getKey() + " was shown " + e.getValue() + " times in a run");
            assertTrue(times.size() >= 3, "a run sees a boss come, do its thing and fall: " + times.keySet());
            assertEquals(first, fight(stage, 1, options(false, Set.of())).segments.get(0).beats.get(0).name, "the next run has it again");
        }
    }

    /** Whoever acts next is seen: when a round or a turn opens, a move is made or the fight asks for an order, no scene has the panels, the camera, the title or time. */
    @Test
    void whoActsNextIsNeverHidden() {
        int turns = 0;
        Set<Held.Thing> hides = EnumSet.of(Held.Thing.PANELS, Held.Thing.CAMERA, Held.Thing.TITLE, Held.Thing.TIME, Held.Thing.SKY, Held.Thing.BODY);
        for (int stage = 1; stage <= 27; stage++) {
            for (long seed = 1; seed <= 2; seed++) {
                for (Segment seg : fight(stage, seed, options(false, Set.of())).segments) {
                    Clock k = new Clock(seg, c -> false);
                    int t = 0;
                    List<Beat> beats = new ArrayList<>(seg.beats);
                    beats.sort(java.util.Comparator.comparingInt(b -> b.start));
                    for (Beat b : beats) {
                        if (b.scene() || b.name.equals("end")) continue;
                        while (t <= b.start) {
                            k.tick(t);
                            t += TICK;
                        }
                        for (Held.Thing x : hides) assertFalse(k.held.has(x), "stage " + stage + ", seed " + seed + ": " + b + " begins and a scene has " + x);
                        turns++;
                    }
                    while (t <= seg.length + TICK) {
                        k.tick(t);
                        t += TICK;
                    }
                    for (Held.Thing x : hides) assertFalse(k.held.has(x), "stage " + stage + ", seed " + seed + ": the fight asks for an order and a scene has " + x);
                }
            }
        }
        assertTrue(turns > 2000, "only " + turns);
        // and no title stands where the rail is while the rail is there
        for (Segment seg : all(false)) {
            for (Cue c : seg.cues) {
                if (c.kind != Cue.Kind.SCENE || !c.what.equals("title")) continue;
                int from = c.at, to = c.at + c.lasts + Held.TITLE_OUT;
                double shown = 1;
                for (Cue p : seg.cues) {
                    if (p.kind != Cue.Kind.SCENE || !p.what.equals("panels")) continue;
                    if (p.at <= from) shown = p.to;
                    else assertTrue(p.at >= to || p.to == 0, seg.beats + ": the panels are back at " + p.at + " while the title stands till " + to);
                }
                assertEquals(0, shown, seg.beats + ": the title stands on the turn rail");
            }
        }
    }

    /** The calm version: nothing shakes, creeps, circles, slows, flashes, and the sky stays; every word, clip, sound, place and time is the same. */
    @Test
    void theCalmVersionTellsTheSame() {
        List<Segment> full = all(false), calm = all(true);
        assertEquals(full.size(), calm.size());
        Set<String> gone = new HashSet<>();
        for (int i = 0; i < full.size(); i++) {
            List<String> a = new ArrayList<>(), b = new ArrayList<>();
            for (Cue c : full.get(i).cues) {
                if (motion(c)) gone.add(c.what);
                else a.add(calmly(c, full.get(i)));
            }
            for (Cue c : calm.get(i).cues) {
                assertFalse(motion(c) && !(c.kind == Cue.Kind.CAMERA && !c.scene), c + " with motion reduced");
                if (!motion(c)) b.add(c.toString());
            }
            java.util.Collections.sort(a);              // each has its moment in it; of two at one moment either may be first
            java.util.Collections.sort(b);
            assertEquals(a, b, full.get(i).beats.toString());
            assertEquals(full.get(i).length, calm.get(i).length);
        }
        assertEquals(Set.of("jolt", "light", "light-back", "creep", "orbit", "slow", "plain"), gone);
    }

    /**
     * Where a cue is in the calm version. Time does not run slowly there: what has a clock of its own (a clip, a thing a scene stands) and begins while it would run slowly
     * begins later by what that would have taken from it, so that it still meets its sounds.
     */
    private static String calmly(Cue c, Segment in) {
        double late = 0;
        boolean own = c.scene && c.what.equals("piece");
        for (Beat b : in.beats) own |= b.scene() && c.scene && c.kind == Cue.Kind.CLIP && b.unit == c.unit && c.at >= b.start && c.at < b.end();
        for (Cue s : in.cues) if (own && s.scene && s.what.equals("slow") && c.at >= s.at && c.at < s.at + s.lasts) late += (s.at + s.lasts - c.at) * (1 - s.to);
        String line = c.toString();
        return late == 0 ? line : String.format("%5d", c.at + (int) Math.round(late)) + line.substring(Math.max(5, String.valueOf(c.at).length()));
    }

    /** What only moves the picture: a player with motion reduced does without. */
    private static boolean motion(Cue c) {
        return c.motion() || c.kind == Cue.Kind.SCENE && Set.of("light", "light-back", "creep", "orbit", "slow").contains(c.what);
    }

    // ---- what a boss's fight has of them

    /** A boss comes in before the first round; it has its moment in the middle after the move that brought it on; it falls slowly, and nothing goes on before that is over. */
    @Test
    void aBossHasItsMoments() {
        Map<String, Integer> seen = new HashMap<>();
        for (int stage = 1; stage <= 27; stage++) {
            for (long seed = 1; seed <= 3; seed++) {
                Played p = fight(stage, seed, options(false, Set.of()));
                String where = "stage " + stage + ", seed " + seed;
                List<Unit> stars = p.fight.foes.stream().filter(Moments::star).toList();
                Beat first = p.segments.get(0).beats.get(0);
                assertEquals(StagePlayer.SCENE + (stars.isEmpty() ? "opens" : (stars.get(0).name.equals(Unit.BRUTE) ? "brute" : "chieftain") + "-comes " + stars.get(0).name), first.name, where);
                for (Segment seg : p.segments) {
                    for (Beat b : seg.beats) if (b.scene() && b.once != null) seen.merge(b.once, 1, Integer::sum);
                }
                for (Unit s : stars) {
                    Segment last = null;
                    Cue slow = null, down = null, hold = null;
                    for (Segment seg : p.segments) {
                        for (Cue c : seg.cues) {
                            if (c.kind == Cue.Kind.CLIP && c.what.equals("down") && c.unit == s) {
                                down = c;
                                last = seg;
                            }
                        }
                    }
                    if (s.hp > 0) {
                        assertNull(down, where);
                        continue;
                    }
                    assertNotNull(down, where + ": the " + s.name + " does not fall");
                    Beat fall = null;
                    for (Beat b : last.beats) if (Moments.key(s, Moments.FALLS).equals(b.once)) fall = b;
                    assertNotNull(fall, where + ": its fall is no scene");
                    for (Cue c : last.cues) {
                        if (c.scene && c.what.equals("slow") && c.at >= fall.start && c.at < fall.end()) slow = c;
                        if (c.kind == Cue.Kind.HOLD && c.what.equals("hit") && c.at < fall.start && c.at + A.stopAfter + (Double.isNaN(c.to) ? 0 : c.to) + Actions.TICK >= fall.start) hold = c;
                    }
                    assertNotNull(slow, where + ": it falls at the ordinary pace");
                    if (hold != null && !Double.isNaN(hold.to)) {
                        assertTrue(slow.at >= hold.at + A.stopAfter + hold.to, where + ": time runs slowly before it has stopped");
                        seen.merge("the longest stop", hold.to == A.last.stop() ? 1 : 0, Integer::sum);
                    }
                    for (Beat b : last.beats) assertFalse(!b.scene() && !b.name.equals("end") && b.start > down.at && b.start < fall.end(), where + ": " + b + " begins before " + fall + " is over");
                    assertTrue(last.length >= fall.end(), where);
                    for (Cue c : last.cues) assertFalse(c.kind == Cue.Kind.CAMERA && !c.what.equals("jolt") && c.at >= fall.start && c.at < fall.end(), where + ": " + c + " takes the camera from " + fall);
                }
                // where its fall wins the fight the won scene takes over from its last picture: the panels stay away, and the camera where it is
                for (Segment seg : p.segments) for (Beat fall : seg.beats) for (Beat won : seg.beats) {
                    if (fall.once == null || !fall.once.endsWith("/" + Moments.FALLS) || !won.name.startsWith(StagePlayer.SCENE + "won")) continue;
                    boolean last = true;
                    for (Cue c : seg.cues) last &= !(c.kind == Cue.Kind.CLIP && c.what.equals("down") && c.at > fall.end());
                    if (!last || won.start > fall.end() + 200) continue;             // (another fell after it)
                    assertEquals(fall.end(), won.start, where + ": something between " + fall + " and " + won);
                    for (Cue c : seg.cues) {
                        if (c.at < fall.start || c.at > won.start + 66) continue;
                        assertFalse(c.kind == Cue.Kind.SCENE && (c.what.equals("overview") || c.what.equals("panels") && c.to > 0) || c.kind == Cue.Kind.CAMERA && !c.what.equals("jolt"), where + ": " + c + " between " + fall + " and " + won);
                    }
                    seen.merge("a won scene after a fall", 1, Integer::sum);
                }
                Segment end = p.segments.get(p.segments.size() - 1);
                String closes = null;
                for (Beat b : end.beats) if (b.scene() && b.once == null) closes = b.name;
                String want = StagePlayer.SCENE + (p.fight.result.win ? M.won(Moments.starOf(p.fight.foes), 0).name() : "lost");
                assertTrue(closes != null && closes.startsWith(want), where + ": " + closes);
                seen.merge(want, 1, Integer::sum);
            }
        }
        for (String want : List.of("Aberrant Brute/enters", "Aberrant Brute/told", "Aberrant Brute/falls", "Trork Chieftain/enters", "Trork Chieftain/half", "Trork Chieftain/falls",
                "the longest stop", "a won scene after a fall", StagePlayer.SCENE + "won-standard", StagePlayer.SCENE + "won-mini", StagePlayer.SCENE + "won-boss")) {
            assertTrue(seen.getOrDefault(want, 0) > 0, "never seen: " + want + " in " + seen);
        }
    }

    /**
     * However a boss falls as the last of them, alone or its whole company with it, by a blow or by a tester's word (/rpg win), its fall is told first and the won scene
     * goes on from its last picture: nothing is given back between the two, by a cue or by the clock.
     */
    @Test
    void theWonSceneFollowsTheFallHoweverItFell() {
        for (Rules r : List.of(Rules.before(), lands())) for (String boss : List.of(Unit.BRUTE, Unit.CHIEFTAIN, "Great Void Eye")) for (int company : new int[]{0, 2}) for (int after : new int[]{0, 2, 5}) {
            Segment seg = lastOf(r.copy(), boss, company, after, 7);
            assertTrue(followed(seg, boss + " with " + company + " after " + after), "no fall: " + seg.beats);
        }
        int fell = 0;
        for (String boss : List.of(Unit.BRUTE, Unit.CHIEFTAIN, "Hedera", "Firesteel Golem", "Feastmaster", "Voidtaken Bear", "Great Void Eye")) for (int company : new int[]{0, 2}) for (int seed = 1; seed <= 3; seed++) {
            Segment seg = lastOf(lands(), boss, company, 100000, seed);
            if (followed(seg, boss + " with " + company + ", " + seed)) fell++;
        }
        assertTrue(fell > 8, "only " + fell + " bosses fell last in the fights played");
        System.out.println("bosses that fell as the last of them in fights played by lot: " + fell + " of 42");
    }

    /**
     * The boss falls, all of its company with it, and out of one of them comes another: the fight goes on, and the fall's own last beats give the picture back, not the
     * clock (a boot of Dec 24: the Voidtaken Bear with a Voidtaken Goblin, out of which a larva comes).
     */
    @Test
    void aFallThatDidNotWinAfterAllGivesThePictureBack() {
        int went = 0;
        for (int seed = 1; seed <= 4; seed++) for (int after : new int[]{0, 3}) {
            Segment seg = lastOf(lands(), "Voidtaken Bear", List.of("Voidtaken Goblin", "Void Larva"), after, seed);
            for (Beat fall : seg.beats) {
                if (!fall.scene() || fall.once == null || !fall.once.endsWith("/" + Moments.FALLS)) continue;
                boolean on = false;
                for (Cue c : seg.cues) on |= c.kind == Cue.Kind.MOVE && c.what.equals("arrive");
                if (!on) continue;
                Clock k = new Clock(seg, c -> false);
                for (int t = 0; t <= fall.end() + 4 * TICK; t += TICK) k.tick(t);
                assertEquals(List.of(), k.late, seg.beats.toString());
                assertFalse(k.held.has(Held.Thing.CAMERA) || k.held.has(Held.Thing.PANELS) || k.held.has(Held.Thing.SKY), seg.beats + ": something is still out");
                went++;
            }
        }
        assertTrue(went > 0, "no such fight");
    }

    /** Does the won scene of this segment follow a boss's fall, and on its last picture? False: no boss falls in it as the last of them, or it is lost. */
    private static boolean followed(Segment seg, String who) {
        Beat fall = null, won = null;
        for (Beat b : seg.beats) {
            if (b.scene() && b.once != null && b.once.endsWith("/" + Moments.FALLS)) fall = b;
            if (b.name.startsWith(StagePlayer.SCENE + "won")) won = b;
        }
        if (fall == null || won == null) return false;
        String where = who + ": " + seg.beats;
        if (fall.length == M.scene(fall.name.substring(StagePlayer.SCENE.length()).split(" ")[0]).length()) return false;       // (others still stood: the fight went on, with the picture given back)
        assertEquals(fall.end(), won.start, where);
        Clock k = new Clock(seg, c -> false);
        for (int t = 0; t <= won.start + 2 * TICK; t += TICK) k.tick(t);
        assertEquals(List.of(), k.late, where);
        assertTrue(k.held.has(Held.Thing.CAMERA) && k.held.has(Held.Thing.PANELS), where);
        for (Cue c : seg.cues) {
            if (c.at < fall.start || c.at > won.start + 66) continue;
            assertFalse(c.kind == Cue.Kind.SCENE && (c.what.equals("overview") || c.what.equals("panels") && c.to > 0) || c.kind == Cue.Kind.CAMERA && !c.what.equals("jolt"), where + ": " + c);
        }
        return true;
    }

    /** The last of a boss's fight; after so many orders /rpg win ends it: they all are at 0, and whoever's turn it is guards. */
    private static Segment lastOf(Rules k, String boss, int company, int after, long seed) {
        return lastOf(k, boss, List.of("Trork Warrior", "Trork Doctor Witch").subList(0, company), after, seed);
    }

    private static Segment lastOf(Rules k, String boss, List<String> company, int after, long seed) {
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(12);
        String kind = "Tank+Warrior+Mage+Healer";
        List<Unit> party = Run.party(k, Parties.heroes(D, kind), Parties.allies(D, kind), 9), foes = new ArrayList<>();
        Run.stand(k, party);
        if (k.grows()) for (Unit p : party) if (p.hero) Grown.put(k, D.growth(), p, null);
        foes.add(Unit.enemy(k, D.enemy(boss), st, k.NORMAL, false, 1));
        for (String e : company) foes.add(Unit.enemy(k, D.enemy(e), st, k.NORMAL, false, 1));
        StagePlayer stage = new StagePlayer(k, A, options(false, Set.of()));
        Fight f = new Fight(k, D, party, foes, new Rng(seed), new Supplies(2), stage);
        stage.watch(f.party, f.foes);
        SimPlayer player = new SimPlayer(k, D);
        int orders = 0;
        while (true) {
            Unit u = f.advance();
            Segment seg = stage.take();
            if (u == null) return seg;
            if (orders++ < after || f.asks() != Fight.Ask.ORDER) {
                Plays.answer(f, player, u);
                continue;
            }
            for (Unit e : f.foes) {
                e.affix = null;
                e.hp = 0;
            }
            f.act(dev.fragment.rpg.rules.Order.guard());
            f.advance();
            return stage.take();
        }
    }

    /** A fight is won in three sizes, and no two fights running end the same way; a small one is over in two seconds, and then he walks. */
    @Test
    void noTwoFightsRunningAreWonTheSameWay() {
        assertEquals(Set.of("fight", "mini", "boss"), M.wins().keySet());
        for (List<String> of : M.wins().values()) for (String sc : of) assertNotNull(M.scene(sc), "no scene " + sc);
        for (int n = 0; n < 12; n++) assertNotEquals(M.won(null, n).name(), M.won(null, n + 1).name(), "the " + n + "th and the next");
        for (String sc : M.wins().get("fight")) assertTrue(M.scene(sc).length() <= 2000, sc + " is " + M.scene(sc).length() + " ms long");
        int fight = M.scene(M.wins().get("fight").getFirst()).length(), mini = M.scene(M.wins().get("mini").getFirst()).length(), boss = M.scene(M.wins().get("boss").getFirst()).length();
        assertTrue(fight < mini && mini < boss, fight + ", " + mini + ", " + boss);
        for (Map.Entry<String, Moments.Star> e : M.stars().entrySet()) assertNotNull(Pieces.defaults().look("Trophy_" + e.getValue().trophy()), e.getKey() + " leaves no trophy");
    }

    /** On the road a won fight is over with its last scene, and nothing of it is due later; elsewhere the bodies are let go of what they cheer with, as ever. */
    @Test
    void onTheRoadAWonFightEndsWithItsScene() {
        int won = 0;
        for (long seed = 1; seed <= 12; seed++) {
            StagePlayer.Options opt = options(false, Set.of());
            opt.walks = true;
            Played p = fight(2, seed, opt);
            if (!p.fight.result.win) continue;
            Segment end = p.segments.getLast();
            Beat sc = null;
            for (Beat b : end.beats) if (b.scene() && b.name.startsWith(StagePlayer.SCENE + "won")) sc = b;
            assertNotNull(sc, "seed " + seed);
            assertTrue(end.length <= sc.end() + 100, "seed " + seed + ": the scene is over at " + sc.end() + ", the segment at " + end.length);
            assertTrue(sc.end() - sc.start <= 2000, "seed " + seed);
            for (Cue c : end.cues) assertTrue(c.at <= end.length, c.toString());
            won++;
        }
        assertTrue(won > 3, "only " + won);
    }

    /**
     * The line under a boss's name says what the rules say: how many sword hits fill the Brute, how many stop him, and from when on either has two moves a
     * turn (at half its health before Dec 23, a boss alone; under two thirds since, the mini-boss as well).
     */
    @Test
    void theLinesSayTheRulesNumbers() {
        Rules k = Rules.before();
        int lines = 0;
        for (long seed = 1; seed <= 6; seed++) {
            for (int stage : new int[]{5, 9, 14}) {
                for (Segment seg : fight(stage, seed, options(false, Set.of())).segments) {
                    for (Cue c : seg.cues) {
                        if (c.kind != Cue.Kind.SCENE || !c.what.equals("title")) continue;
                        assertNotNull(c.text, c + ": a name without a word");
                        assertFalse(c.text.contains("{"), c.text);
                        if (c.unit.name.equals(Unit.BRUTE)) {
                            String said = Moments.plain(c.text);
                            assertTrue(said.startsWith(k.BLOAT + " sword hits") || said.matches("He bursts next\\. [1-9] hits stop it\\."), said);
                        }
                        lines++;
                    }
                }
            }
        }
        assertTrue(lines > 12, "only " + lines);
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(8);
        Unit chief = Unit.enemy(k, D.enemy(Unit.CHIEFTAIN), st, k.BOSS, true, 4);
        assertEquals(1, chief.acts());
        chief.hp = chief.maxHp / 2;
        assertEquals(2, chief.acts(), "He attacks twice a turn now");
        Unit brute = Unit.enemy(k, D.enemy(Unit.BRUTE), st, k.MINIBOSS, true, 4);
        brute.hp = brute.maxHp / 2;
        assertEquals(1, brute.acts(), "nothing changed for a mini-boss at half its health before Dec 23");
        for (Rules now : List.of(k, Rules.play())) {
            for (String boss : List.of(Unit.BRUTE, Unit.CHIEFTAIN)) {
                Unit big = Unit.enemy(now, D.enemy(boss), st, boss.equals(Unit.BRUTE) ? now.MINIBOSS : now.BOSS, true, 4);
                int from = rages(now, big);         // the most health it has when the scene is played, by the stage
                assertEquals(big.enrage > 0 ? (int) (big.enrage * big.maxHp) : 0, from, boss + ": the scene comes when the rules make it act twice, or never");
                big.hp = Math.max(1, from);
                assertEquals(from > 0 ? 2 : 1, big.acts(), boss + " attacks twice a turn now");
                big.hp = from + 1;
                assertEquals(1, big.acts(), boss + " does not yet");
            }
        }
        k = k.copy();
        k.set("BLOAT", 0.0);                    // where no sword hit fills him, nobody says so
        StagePlayer stage = new StagePlayer(k, A, options(false, Set.of()));
        stage.watch(List.of(Unit.hero(k, D.hero("Mage"), 9)), List.of(brute));
        for (Cue c : stage.reel(List.of(Moments.ENTERS)).get(0).cues) if (c.kind == Cue.Kind.SCENE && c.what.equals("title")) assertNull(c.text);
    }

    /** The most health at which a big one's turn (He attacks twice a turn now) is played, its burns told point by point; 0: it never is. */
    private static int rages(Rules k, Unit big) {
        int was = big.hp;
        try {
            for (big.hp = big.maxHp - 1; big.hp > 0; big.hp--) {
                StagePlayer stage = new StagePlayer(k, A, options(false, Set.of()));
                Unit mage = Unit.hero(k, D.hero("Mage"), 9);
                stage.watch(List.of(mage), List.of(big));
                stage.turn(big, true);
                stage.burn(big, 1);
                stage.turn(mage, true);
                stage.turn(big, true);
                for (Beat b : stage.take().beats) if (b.scene() && Moments.key(big, Moments.HALF).equals(b.once)) return big.hp;
            }
            return 0;
        } finally {
            big.hp = was;
        }
    }

    /** /rpg check 25: each moment is a segment of its own, for either boss. */
    @Test
    void theReelPlaysEachMomentAlone() {
        for (String boss : List.of(Unit.BRUTE, Unit.CHIEFTAIN)) {
            List<Segment> reel = reel(boss, false, List.of(Moments.ENTERS, Moments.TOLD, Moments.HALF, Moments.FALLS, "won"));
            assertEquals(boss.equals(Unit.BRUTE) ? 5 : 4, reel.size(), boss + ": it comes, has its moment (the Brute two: he fills, and he rages), falls, and the band has won");
            Set<String> roles = new HashSet<>();
            int ms = 0;
            for (Segment s : reel) {
                ms += s.length;
                for (Cue c : s.cues) if (c.unit != null && c.unit.name.equals(boss) && c.kind == Cue.Kind.CLIP) roles.add(c.what);
            }
            assertTrue(roles.containsAll(List.of("enters", "down")), boss + ": " + roles);
            System.out.println("Moments of the " + boss + ": " + ms + " ms");
            assertEquals(1, reel(boss, false, List.of("lost", "no such moment")).size());
        }
        Rules k = Rules.before();
        assertNull(M.of(Unit.enemy(k, D.enemy("Zombie"), Run.plan(k).get(12), k.NORMAL, false, 1), Moments.ENTERS), "an ordinary enemy has no moment");
    }

    /** The blow of a scene comes when the scene says: the axe is down as the ground splits, the belly gives as the splash sounds, in either version. */
    @Test
    void theBlowAndItsMomentMeet() {
        Clips clips = Clips.defaults();
        for (boolean calm : new boolean[]{false, true}) {
            for (Map.Entry<String, String> e : Map.of(Unit.CHIEFTAIN, "blow", Unit.BRUTE, "blow").entrySet()) {
                Segment seg = reel(e.getKey(), calm, List.of(Moments.ENTERS)).get(0);
                Cue clip = null, blow = null, lay = null;
                for (Cue c : seg.cues) {
                    if (c.kind == Cue.Kind.CLIP && c.what.equals("enters")) clip = c;
                    if (c.kind == Cue.Kind.SOUND && c.what.equals(e.getValue())) blow = c;
                    if (c.kind == Cue.Kind.GROUND && c.what.equals("lay") && lay == null) lay = c;
                }
                assertNotNull(clip, e.getKey());
                Clips.Clip k = clips.named(clip.unit, clip.text);
                assertTrue(k.contact() > 0, clip.text + " has no blow");
                assertEquals(blow.at, clip.at + k.contact(), e.getKey() + ": the clip's blow and its sound");
                assertEquals(blow.at, lay.at, e.getKey() + ": the blow and what it does to the ground");
                assertTrue(clip.at >= A.small("fresh", 1), e.getKey() + ": no clip shows in a creature's first second");
            }
        }
    }

    /** The sky runs to dusk in the evening and to dawn in the morning, never through a whole night and back. */
    @Test
    void theSkyTakesTheShortWay() {
        assertEquals(18.7, Moments.hour(18.7, 12.5), 1e-9);
        assertEquals(18.7, Moments.hour(18.7, 21), 1e-9);
        assertEquals(5.3, Moments.hour(18.7, 5.8), 1e-9, "a boss at dawn: the sun goes back to the rim it has just come over");
        assertEquals(5.3, Moments.hour(18.7, 2), 1e-9);
        for (double now = 0; now < 24; now += 0.25) {
            double way = Math.abs(Moments.way(now, Moments.hour(18.7, now)));
            assertTrue(way <= 6.8, "from " + now + " it runs " + way + " hours");
        }
        assertEquals(-2, Moments.way(1, 23), 1e-9);
        assertEquals(2, Moments.way(23, 1), 1e-9);
    }

    /** Several things slow time at once and end in any order: the slowest holds, and when the last is over it runs. */
    @Test
    void timeRunsAgainWhateverEndsFirst() {
        Pace p = new Pace();
        Object stop = new Object(), fall = new Object();
        assertEquals(0.02, p.ask(stop, 0.02));
        assertEquals(0.02, p.ask(fall, 0.35), "the fall begins a tick before the stop is over");
        assertEquals(0.35, p.done(stop), "and is not run over by its end");
        assertEquals(1, p.done(fall));
        assertEquals(1, p.done(stop), "over twice is over");
        p.ask(stop, 0.02);
        p.clear();
        assertEquals(1, p.speed());
    }

    /** A click cuts a scene short: what somebody was to say after it comes as much sooner, and the quiet kept for the scene is over. */
    @Test
    void whatWaitsForACutSceneIsSaidSooner() {
        Saying says = new Saying();
        says.lay(List.of(said(Voice.Kind.HUSH, "", 1000, 5400), said(Voice.Kind.KEEPER, "after the scene", 6700, 1500), said(Voice.Kind.HUSH, "", 9000, 3000)));
        says.sooner(2000, 4400);
        assertNull(says.at(2200), "it still waits its moment after the scene");
        assertEquals("after the scene", says.at(2400).text(), "300 ms after the cut, as it was to come 300 ms after the scene");
        says.lay(said(Voice.Kind.KEEPER, "over the told blow", 5000, 900));
        assertNull(says.at(5100), "a told blow later in the same moves keeps its quiet, sooner too");
        says.lay(said(Voice.Kind.KEEPER, "after it", 7700, 900));
        assertEquals("after it", says.at(7800).text());
    }

    private static Voice.Said said(Voice.Kind kind, String text, long at, int ms) {
        return new Voice.Said(kind, null, null, text, null, ms, "test", at);
    }

    // ---- whom he meets for the first time

    private static Rules lands() {
        Rules k = Rules.play();
        k.lay("foes");
        return k;
    }

    /** What a room of the lands opens with, for a player who has met these; null: for one of whom nothing is known. */
    private static Played room(Rules k, Foes.Room r, Set<String> met, boolean calm) {
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(Math.min(Run.plan(k).size(), 9 * r.land()) - 1);
        List<Unit> party = Run.party(k, Parties.heroes(D, "coop"), Parties.allies(D, "coop"), st.level);
        for (Unit p : party) if (p.hero) Grown.put(k, D.growth(), p, null);
        StagePlayer.Options o = options(calm, Set.of());
        o.met = met;
        StagePlayer stage = new StagePlayer(k, A, o);
        Fight f = new Fight(k, D, party, Foes.stand(k, D, r.foes(), st, 4), new Rng(3), new Supplies(3), stage);
        stage.watch(f.party, f.foes);
        f.advance();
        return new Played(f, List.of(stage.take()));
    }

    private static List<Beat> meetings(Segment seg) {
        List<Beat> out = new ArrayList<>();
        for (Beat b : seg.beats) if (b.once != null && b.once.endsWith("/" + Moments.MEETS)) out.add(b);
        return out;
    }

    /** Every ordinary enemy there is has a line for the first time he meets one, short enough to be read while it stands, and none is written for nobody. */
    @Test
    void everyStrangerHasALine() {
        Set<String> want = new java.util.TreeSet<>();
        for (Foes.Creature c : lands().foes().creatures()) if (!M.stars().containsKey(c.name())) want.add(c.name());
        for (UnitDef d : D.enemies()) if (d.role == UnitDef.Role.NORMAL) want.add(d.name);
        assertEquals(want, new java.util.TreeSet<>(M.meets().keySet()));
        for (Map.Entry<String, String> e : M.meets().entrySet()) {
            String l = Moments.plain(e.getValue());
            java.util.regex.Matcher two = java.util.regex.Pattern.compile("([^*]+[.]) [*]([^*]+[.])[*]").matcher(e.getValue());
            assertTrue(two.matches(), e.getKey() + ": what it does, then what to do about it between two stars: " + e.getValue());
            assertTrue(two.group(1).length() <= 26 && two.group(2).length() <= 24, e.getKey() + ": " + two.group(1).length() + " and " + two.group(2).length() + " letters, 26 and 24 at the most (Angel, Dec 25)");
            assertTrue(l.endsWith(".") && !l.contains("{"), e.getKey() + ": " + l);
            String card = lands().foes().creature(e.getKey()).text().replace("twice", "2 hits");
            for (String n : List.of("one hit", "twice", "5 hits", "double damage", "arrows", "critical hit", "guards", "front row", "back row")) {
                if (l.toLowerCase().contains(n)) assertTrue(card.toLowerCase().contains(n), e.getKey() + ": its card does not say \"" + n + "\": " + card);
            }
            for (String n : l.replaceAll("[^0-9 ]", "").trim().split(" +")) assertTrue(card.contains(n), e.getKey() + ": its card has no " + n + ": " + card);
        }
    }

    /**
     * An enemy of a kind he has never met is shown to him before the first round: two kinds a fight at the most, one after the other with the panels away all the
     * while, each with its name and its line; all is given back when the last is over, whatever is lost of it on the way. Nobody is shown twice.
     */
    @Test
    void whoHeHasNeverMetIsShownToHim() {
        Rules k = lands();
        int shown = 0, pairs = 0;
        for (Foes.Room r : k.foes().rooms()) {
            Played p = room(k, r, Set.of(), false);
            Segment seg = p.segments.get(0);
            List<Beat> all = meetings(seg);
            Set<String> kinds = new LinkedHashSet<>();
            for (Unit e : p.fight.foes) if (!Moments.star(e)) kinds.add(e.def.name);
            List<String> who = new ArrayList<>();
            for (Beat b : all) who.add(b.unit.def.name);
            assertEquals(List.copyOf(kinds).subList(0, Math.min(Moments.MEET_MOST, kinds.size())), who, r.id());
            shown += all.size();
            if (all.isEmpty()) continue;
            Beat first = all.get(0), last = all.get(all.size() - 1);
            for (Cue c : seg.cues) {
                if (c.kind == Cue.Kind.PANEL && c.what.equals("strip")) assertTrue(c.at >= last.end(), r.id() + ": the round begins under it");
                if (c.kind == Cue.Kind.SCENE && c.what.equals("title") && c.at >= first.start) {
                    assertEquals(M.meets().get(c.unit.def.name), c.text);
                    assertTrue(c.to > 0, "the game's smaller title: the large one is a boss's");
                }
            }
            for (Beat b : all) {
                boolean gathers = false;
                for (Cue c : seg.cues) gathers |= c.kind == Cue.Kind.CLIP && c.what.equals("windup") && c.unit == b.unit && c.at >= b.start && c.at < b.end();
                assertTrue(gathers, r.id() + ": the " + b.unit.name + " stands there and does nothing");
            }
            Clock whole = new Clock(seg, c -> false);
            for (int t = 0; t <= last.end() + 3 * TICK; t += TICK) {
                whole.tick(t);
                if (t >= first.start + TICK && t < last.start + 3000) assertTrue(whole.held.has(Held.Thing.PANELS) && whole.held.has(Held.Thing.CAMERA), r.id() + ": the picture goes back between two of them, at " + t);
            }
            assertEquals(List.of(), whole.late, r.id());
            assertTrue(whole.held.none(), r.id() + ": something is still out");
            if (all.size() > 1 && pairs++ < 3) for (Cue c : seg.cues) {
                if (!c.scene) continue;
                Clock one = new Clock(seg, x -> x == c), from = new Clock(seg, x -> x.scene && x.at >= c.at);
                for (int t = 0; t < last.end() + Held.GRACE + 2 * TICK; t += TICK) {
                    one.tick(t);
                    from.tick(t);
                }
                assertTrue(one.held.none() && from.held.none(), r.id() + ": without " + c + " something is still out after its end");
            }
            assertEquals(List.of(), meetings(room(k, r, M.meets().keySet(), false).segments.get(0)), r.id() + ": he knows them");
            assertEquals(List.of(), meetings(room(k, r, null, false).segments.get(0)), r.id() + ": nobody is shown where nobody asked who is known");
            assertEquals(all.size(), meetings(room(k, r, Set.of(), true).segments.get(0)).size(), "with motion reduced he is told the same");
        }
        assertTrue(shown > 50 && pairs > 20, shown + " shown, " + pairs + " times two");
    }
}
