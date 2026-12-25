package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.BiConsumer;

/**
 * How fighters move, held over whole fights: a blow's contact falls on its hit, no clip in a creature's first second, a
 * wound-up blow is worn by the body from the round it is shown until it lands or breaks, and no second has more than three
 * white flashes in it.
 */
class ClipsTest {
    private static final Clips C = Clips.defaults();
    private static final Actions A = Actions.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final List<String> KINDS = List.of("Mage/Bear+Wolf+Owl", "Tank+Warrior+Mage+Healer", "Warrior/Bear+Wolf+Owl", "Tank+Warrior+Ranger+Healer");

    /** One fight at a stage under the played rules, every segment handed on with the segments before it. */
    private static List<Segment> fight(String kind, int stageNo, long seed, double speed) {
        Rules k = Rules.before().copy();
        if (kind.contains("Ranger")) k.set("RANGER", 1);
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(stageNo - 1);
        Rng rng = new Rng(seed);
        List<Unit> party = Run.party(k, Parties.heroes(D, kind), Parties.allies(D, kind), st.level);
        Run.stand(k, party);
        for (Unit p : party) p.sigc = 80;
        StagePlayer.Options opt = new StagePlayer.Options();
        opt.speed = speed;
        StagePlayer stage = new StagePlayer(k, A, opt);
        Fight f = new Fight(k, D, party, Run.encounter(k, D, st, rng, Run.scale(k, Parties.heroes(D, kind), Parties.allies(D, kind))), rng, new Supplies(2), stage);
        stage.watch(f.party, f.foes);
        SimPlayer player = new SimPlayer(k, D);
        List<Segment> out = new ArrayList<>();
        while (true) {
            Unit u = f.advance();
            out.add(stage.take());
            if (u == null) return out;
            Plays.answer(f, player, u);
        }
    }

    private static void every(double speed, BiConsumer<String, List<Segment>> check) {
        for (String kind : KINDS) {
            for (int stage : new int[]{1, 5, 9, 13, 14, 18, 23, 27}) {
                for (long seed = 1; seed <= 5; seed++) check.accept(kind + ", stage " + stage + ", seed " + seed + ", speed " + speed, fight(kind, stage, seed, speed));
            }
        }
    }

    @Test
    void everyClipNamedIsMeasured() {
        List<String> units = new ArrayList<>(C.units());
        units.addAll(C.heroes());
        units.add("player");
        int n = 0;
        for (String u : units) {
            for (Map.Entry<String, List<String>> e : C.all(u).entrySet()) {
                for (String clip : e.getValue()) {
                    Clips.Clip m = C.measured(C.key(u, clip));
                    assertNotNull(m, u + "'s " + e.getKey() + ", " + clip + ": not in clip_times.json (run tools/clip_times.py)");
                    assertTrue(m.ms() > 0, clip);
                    String role = e.getKey().substring(e.getKey().lastIndexOf('.') + 1);
                    if (role.equals("attack") || role.equals("release")) assertTrue(m.contact() > 0 && m.contact() < m.ms(), u + "'s " + e.getKey() + ", " + clip + " has no contact");
                    if (role.equals("told") || role.equals("broken")) assertTrue(m.loops(), u + "'s " + role + " has to loop: a clip played once gives the body back");
                    if (role.startsWith("hurt") || role.equals("break") || role.equals("rise")) assertTrue(!m.loops(), u + "'s " + role + " never ends");
                    n++;
                }
            }
        }
        assertTrue(n > 150, "only " + n + " clips");
        for (String boss : List.of("Aberrant Brute", "Trork Chieftain")) assertTrue(C.all(boss).keySet().containsAll(List.of("told", "break", "broken", "rise")), boss);
    }

    /** The clip that strikes is at its contact when the first hit lands; one that lets a bolt go, as the bolt leaves. At every speed. */
    @Test
    void contactMeetsTheHit() {
        Map<String, String> seen = new TreeMap<>();
        for (double speed : new double[]{1, 1.5, 2}) {
            every(speed, (where, segments) -> {
                for (Segment seg : segments) {
                    for (Beat b : seg.beats) {
                        if (b.move == null || b.move.equals("Guard")) continue;
                        Cue wind = null, strike = null;
                        int hit = -1, leaves = -1, slowed = 0;
                        for (Cue c : seg.cues) {
                            if (c.at < b.start || c.at >= b.end()) continue;
                            if (hit < 0 && c.kind == Cue.Kind.HOLD && c.what.equals("slows")) {       // time runs slower before the last blow of a boss: so much of the clip's own time it takes
                                slowed = (int) Math.round(c.lasts * (1 - c.to));
                                continue;
                            }
                            boolean own = c.unit == b.unit;
                            if (own && c.kind == Cue.Kind.CLIP && wind == null && (c.what.equals("windup") || c.what.equals("cast"))) wind = c;
                            if (own && c.kind == Cue.Kind.CLIP && strike == null && (c.what.equals("attack") || c.what.equals("release"))) strike = c;
                            if (hit < 0 && c.kind == Cue.Kind.HOLD) hit = c.at;
                            if (hit < 0 && c.kind == Cue.Kind.NUMBER && c.what.equals("miss")) hit = c.at;
                            if (own && leaves < 0 && c.kind == Cue.Kind.SOUND) leaves = c.at;
                        }
                        String what = where + ": " + b;
                        assertNotNull(wind, what);
                        assertNotNull(strike, what);
                        int moment = strike.what.equals("attack") ? hit : wind.at + wind.lasts;     // a wind-up lasts until the move leaves
                        if (strike.text == null || moment < 0) continue;
                        Clips.Clip k = C.named(b.unit, strike.text);
                        if (strike.what.equals("attack")) moment -= slowed;
                        assertEquals(moment, strike.at + k.contact(), 1, what + ": " + strike.text + " strikes " + (strike.at + k.contact() - moment) + " ms off its moment");
                        assertTrue(strike.at >= wind.at, what + ": it strikes before it winds up");
                        if (speed == 1) seen.putIfAbsent(b.unit.name + " | " + b.move, String.format("%s | wind-up at %d: %s | starts %d, contact %d of %d | lands %d",
                                strike.text, wind.at - b.start, wind.text == null || wind.text.isEmpty() ? "(its own)" : wind.text, strike.at - b.start, k.contact(), k.ms(), moment - b.start));
                    }
                }
            });
        }
        assertTrue(seen.size() > 40, "only " + seen.size() + " moves: " + seen.keySet());
        seen.forEach((k, v) -> System.out.println("CLIPS " + k + " | " + v));
    }

    @Test
    void noClipInACreaturesFirstSecond() {
        int fresh = A.small("fresh", 1);
        int[] arrivals = {0};
        every(2, (where, segments) -> {
            Map<Unit, Integer> born = new IdentityHashMap<>();
            for (Cue c : segments.get(0).cues) {
                if (c.kind == Cue.Kind.CLIP) assertTrue(c.at >= fresh, where + ": " + c + " in the fight's first second");
            }
            for (Segment seg : segments) {
                born.clear();
                for (Cue c : seg.cues) {
                    if (c.kind == Cue.Kind.MOVE && c.what.equals("arrive")) {
                        born.put(c.unit, c.at);
                        arrivals[0]++;
                    }
                    if (c.kind == Cue.Kind.CLIP && born.containsKey(c.unit)) assertTrue(c.at >= born.get(c.unit) + fresh, where + ": " + c + ", it came in at " + born.get(c.unit));
                }
            }
        });
        System.out.println("ClipsTest: " + arrivals[0] + " creatures came in mid-fight");
    }

    /** No more than three white flashes in any second: hits of one tick flash as one. Segments are apart by the player's choice. */
    @Test
    void noSecondHasMoreThanThreeWhiteFlashes() {
        int[] most = {0};
        every(2, (where, segments) -> {
            for (Segment seg : segments) {
                List<Integer> at = new ArrayList<>();
                for (Cue c : seg.cues) {
                    if (c.kind == Cue.Kind.TINT && !Double.isNaN(c.to) && c.to > 0 && (at.isEmpty() || c.at - at.get(at.size() - 1) > Actions.TICK)) at.add(c.at);
                }
                for (int i = 0; i < at.size(); i++) {
                    int n = 1;
                    while (i + n < at.size() && at.get(i + n) - at.get(i) <= 1000) n++;
                    most[0] = Math.max(most[0], n);
                    assertTrue(n <= 3, where + ": " + n + " white flashes in the second from " + at.get(i) + " in " + at);
                }
            }
        });
        assertEquals(3, most[0], "a wave flashes three times");
    }

    /** A blow wound up is held by the body until it lands or breaks; broken, it falls, stays down, and gets up on its turn. */
    @Test
    void theBodyWearsWhatItsPlateSays() {
        Map<String, Integer> seen = new HashMap<>();
        every(1, (where, segments) -> {
            Map<Unit, String> pose = new IdentityHashMap<>();
            Map<Unit, Integer> threats = new IdentityHashMap<>();
            for (Segment seg : segments) {
                Map<Unit, String> says = new IdentityHashMap<>();
                for (Cue c : seg.cues) {
                    if (c.kind == Cue.Kind.CLIP && c.unit.side == Unit.ENEMIES) {
                        seen.merge(c.unit.name + " " + c.what, 1, Integer::sum);
                        if (!c.what.equals("hurt") && !c.what.equals("hurt-burn")) pose.put(c.unit, c.what);
                        else if (pose.get(c.unit) != null && c.text != null && !c.text.isEmpty()) pose.merge(c.unit, "+", (a, x) -> a.equals("told") || a.equals("broken") ? "hit while " + a : a);
                    }
                    if (c.kind == Cue.Kind.MARK && (c.what.equals("threat") || c.what.equals("safe"))) threats.merge(c.unit, c.what.equals("threat") ? 1 : -1, Integer::sum);
                    if (c.kind == Cue.Kind.PLATE && c.text != null && c.what.equals("keyword-on") && (c.text.startsWith("winds up") || c.text.equals("broken"))) says.put(c.unit, c.text.equals("broken") ? "broken" : "told");
                }
                for (Map.Entry<Unit, String> e : says.entrySet()) {
                    Unit u = e.getKey();
                    if (u.hp <= 0 || u.name.equals("Trork Doctor Witch")) continue;
                    boolean still = false;      // does the plate still say it as the segment ends?
                    for (Cue c : seg.cues) {
                        if (c.unit != u || c.kind != Cue.Kind.PLATE || c.text == null) continue;
                        boolean same = e.getValue().equals("broken") ? c.text.equals("broken") : c.text.startsWith("winds up");
                        if (same && c.what.equals("keyword-on")) still = true;
                        if (same && c.what.equals("keyword-off")) still = false;
                    }
                    if (still) assertEquals(e.getValue(), pose.get(u), where + ": the plate of the " + u.name + " says it, its body does not");
                }
                for (int n : threats.values()) assertTrue(n >= 0, where + ": a mark taken away that was not there");
            }
            for (Map.Entry<Unit, Integer> e : threats.entrySet()) if (e.getKey().hp <= 0) assertEquals(0, e.getValue(), where + ": the fallen " + e.getKey().name + " is still marked");
        });
        for (String want : List.of("Aberrant Brute told", "Aberrant Brute broken", "Aberrant Brute rise", "Trork Chieftain told", "Trork Chieftain broken", "Trork Chieftain rise")) {
            assertTrue(seen.getOrDefault(want, 0) > 0, "never seen: " + want + " in " + new TreeMap<>(seen));
        }
    }
}
