package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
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
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** The moments round a fight (rpg/moments.json): their data, and what the stage writes of them over whole fights. */
class MomentsTest {
    private static final Moments M = Moments.defaults();
    private static final Actions A = Actions.defaults();
    private static final RulesData D = RulesData.defaults();

    private record Played(Fight fight, List<Segment> segments) { }

    private static Played fight(int stageNo, long seed, boolean reduced) {
        Rules k = Rules.play().copy();
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(stageNo - 1);
        Rng rng = new Rng(seed);
        String kind = "Tank+Warrior+Mage+Healer";
        List<UnitDef> heroes = Parties.heroes(D, kind), allies = Parties.allies(D, kind);
        List<Unit> party = Run.party(k, heroes, allies, st.level);
        Run.stand(k, party);
        StagePlayer.Options opt = new StagePlayer.Options();
        opt.reduced = reduced;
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

    private static List<Beat> scenes(Played p, String name) {
        List<Beat> out = new ArrayList<>();
        for (Segment s : p.segments) for (Beat b : s.beats) if (b.name.startsWith(StagePlayer.SCENE + name)) out.add(b);
        return out;
    }

    @Test
    void everySceneEndsAsItBegan() {
        for (Moments.Scene s : M.scenes().values()) {
            int light = -1, back = -1, away = -1, shown = -1, shot = -1, overview = -1;
            for (Moments.Beat b : s.beats()) {
                assertTrue(b.at() + (b.does().equals("title") || b.does().equals("band") ? 0 : b.ms()) <= s.length() + 1000, s.name() + ": " + b.does() + " at " + b.at() + " outlasts it");
                switch (b.does()) {
                    case "light" -> light = b.at();
                    case "light-back" -> back = b.at();
                    case "panels" -> {
                        if (b.says().get("show").getAsBoolean()) shown = b.at();
                        else away = b.at();
                    }
                    case "shot" -> {
                        shot = b.at();
                        assertNotNull(M.shot(b.str("shot")), s.name() + " has no shot " + b.str("shot"));
                    }
                    case "overview" -> overview = b.at();
                    default -> { }
                }
            }
            if (away >= 0) assertTrue(shown > away, s.name() + ": the panels stay away");
            if (s.name().equals("lost")) continue;                       // dark to its end: the fight gives everything back
            if (shot >= 0) assertTrue(overview > shot, s.name() + ": the camera stays there");
            if (light >= 0 && s.name().startsWith("enters")) assertTrue(back > light, s.name() + ": the light stays low");
        }
        for (String moment : new String[]{"enters", "second", "falls"}) {
            assertTrue(M.scene(moment + "-mini").length() < M.scene(moment + "-boss").length(), moment + ": a mini-boss's is the shorter");
        }
        for (Map.Entry<String, Moments.Star> e : M.stars().entrySet()) {
            assertNotNull(e.getValue().line(), e.getKey());
            assertTrue(e.getValue().line().length() <= 52, e.getKey() + ": a line under a name is one line");
        }
        for (UnitDef d : D.enemies()) if (d.role != UnitDef.Role.NORMAL) assertTrue(M.stars().containsKey(d.name), d.name + " has no line of its own");
    }

    /** A boss comes in before the first round, once; at half its health it gets its second wind, once, after the blow; it falls slowly. */
    @Test
    void aBossHasItsThreeMoments() {
        Map<String, Integer> seen = new HashMap<>();
        for (int stage = 1; stage <= 27; stage++) {
            for (long seed = 1; seed <= 3; seed++) {
                Played p = fight(stage, seed, false);
                String where = "stage " + stage + ", seed " + seed;
                List<Unit> stars = p.fight.foes.stream().filter(Moments::star).toList();
                List<Beat> first = p.segments.get(0).beats;
                assertTrue(first.get(0).name.startsWith(StagePlayer.SCENE + (stars.isEmpty() ? "opens" : "enters")), where + " begins with " + first.get(0));
                assertEquals(stars.isEmpty() ? 0 : 1, scenes(p, "enters").size(), where);
                assertEquals(1, scenes(p, stars.isEmpty() ? "opens" : "enters").size(), where);
                for (Unit s : stars) {
                    int second = (int) scenes(p, "second").stream().filter(b -> b.unit == s).count();
                    assertTrue(second <= 1, where + ": " + second + " second winds");
                    seen.merge(s.name + (second == 1 ? " has a second wind" : " has none"), 1, Integer::sum);
                    if (s.hp > 0) continue;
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
                    assertNotNull(down, where + ": the " + s.name + " does not fall");
                    for (Cue c : last.cues) {
                        if (c.kind == Cue.Kind.SCENE && c.what.equals("slow") && c.unit == s) slow = c;
                        if (c.kind == Cue.Kind.HOLD && c.at <= down.at && c.at >= down.at - Actions.ANSWER_BY) hold = c;
                    }
                    assertNotNull(slow, where + ": it falls at the ordinary pace");
                    if (hold != null && !Double.isNaN(hold.to)) {
                        assertTrue(slow.at >= hold.at + A.stopAfter + hold.to, where + ": time runs slowly before it has stopped");
                        seen.merge("the longest stop", hold.to == A.last.stop() ? 1 : 0, Integer::sum);
                    }
                    int quiet = slow.at + M.of(s, "falls").length();
                    for (Beat b : last.beats) assertFalse(b.action && b.start > down.at && b.start < quiet, where + ": " + b + " begins before the fall is over at " + quiet);
                }
                String end = p.segments.get(p.segments.size() - 1).beats.get(p.segments.get(p.segments.size() - 1).beats.size() - 1).name;
                assertEquals(StagePlayer.SCENE + (p.fight.result.win ? stars.isEmpty() ? "won" : "won-boss" : "lost"), end, where);
                seen.merge(end, 1, Integer::sum);
            }
        }
        for (String want : List.of("Aberrant Brute has a second wind", "Trork Chieftain has a second wind", "the longest stop", StagePlayer.SCENE + "won", StagePlayer.SCENE + "won-boss")) {
            assertTrue(seen.getOrDefault(want, 0) > 0, "never seen: " + want + " in " + seen);
        }
    }

    /** With motion reduced nothing shakes, creeps, circles or slows, and the sky does not run. */
    @Test
    void theCalmSettingKeepsThemStill() {
        for (int stage : new int[]{5, 9, 18, 27}) {
            for (Segment seg : fight(stage, 2, true).segments) {
                for (Cue c : seg.cues) {
                    if (c.kind == Cue.Kind.SCENE) assertFalse(Set.of("creep", "orbit", "slow").contains(c.what), c + " with motion reduced");
                    if (c.kind == Cue.Kind.SCENE && c.what.startsWith("light")) assertEquals(0, c.lasts, c + " with motion reduced");
                }
            }
        }
    }

    /** /rpg check 25: each moment is a segment of its own, for either boss. */
    @Test
    void theReelPlaysEachMomentAlone() {
        Rules k = Rules.play();
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(12);
        for (String boss : List.of(Unit.BRUTE, Unit.CHIEFTAIN)) {
            List<Unit> party = List.of(Unit.hero(k, D.hero("Mage"), 9), Unit.ally(k, D.ally("Bear"), 9));
            List<Unit> foes = List.of(Unit.enemy(k, D.enemy(boss), st, k.NORMAL, false, 1), Unit.enemy(k, D.enemy("Zombie"), st, k.NORMAL, false, 1));
            StagePlayer stage = new StagePlayer(k, A, null);
            stage.watch(party, foes);
            List<Segment> reel = stage.reel(List.of("enters", "second", "falls", "won"));
            assertEquals(4, reel.size(), boss);
            Set<String> roles = new HashSet<>();
            int ms = 0;
            for (Segment s : reel) {
                ms += s.length;
                for (Cue c : s.cues) if (c.unit == foes.get(0) && c.kind == Cue.Kind.CLIP) roles.add(c.what);
            }
            assertTrue(roles.containsAll(List.of("enters", "second", "down")), boss + ": " + roles);
            System.out.println("Moments of the " + boss + ": " + ms + " ms");
            stage = new StagePlayer(k, A, null);
            stage.watch(party, foes);
            assertEquals(1, stage.reel(List.of("lost", "no such moment")).size());
        }
        assertNull(M.of(Unit.enemy(k, D.enemy("Zombie"), st, k.NORMAL, false, 1), "enters"), "an ordinary enemy has no moment");
    }
}
