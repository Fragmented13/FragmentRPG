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
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;

/** A band that waits looks alive: nobody stands as another does, and one after another they stir (stage.Idles, Bodies.stand). */
class IdlesTest {
    private static final Rules K = Rules.before();
    private static final RulesData D = RulesData.defaults();
    private static final Clips C = Clips.defaults();

    private static Unit hero(String cls) {
        return Unit.hero(K, D.hero(cls), 5);
    }

    @Test
    void whoWouldStandAsAnotherTakesAStanceOfItsOwn() {
        Unit tank = hero("Tank"), warrior = hero("Warrior"), mage = hero("Mage"), healer = hero("Healer");
        List<String> may = List.of("Longsword:Idle", "Spear:Idle");
        Map<Unit, String> idles = new LinkedHashMap<>();
        idles.put(tank, "Sword:Idle");
        idles.put(warrior, "Battleaxe:Idle");
        idles.put(mage, "Staff:Idle");
        idles.put(healer, "Staff:Idle");
        assertEquals(Map.of(healer, "Longsword:Idle"), Idles.apart(idles, Set.of(mage), Map.of(healer, may)));
        assertEquals(Map.of(mage, "Longsword:Idle"), Idles.apart(idles, Set.of(healer), Map.of(mage, may)), "the player's own hero stands as its weapon has it");
        idles.put(warrior, "Longsword:Idle");
        assertEquals(Map.of(healer, "Spear:Idle"), Idles.apart(idles, Set.of(mage), Map.of(healer, may)), "a longsword is there already");
        idles.put(warrior, "Battleaxe:Idle");
        assertEquals(Map.of(healer, "Longsword:Idle"), Idles.apart(idles, Set.of(mage), Map.of(healer, List.of("Spear:Idle", "Longsword:Idle"))), "a spear's idle is the battleaxe's: one nobody has comes first");
        idles.put(warrior, "Staff:Idle");
        assertEquals(Map.of(), Idles.apart(idles, Set.of(mage, warrior), Map.of(healer, List.of("Staff:Idle"))), "the same with the same in the hand is no way out");
        idles.put(warrior, "Battleaxe:Idle");
        idles.put(warrior, "Longsword:Idle");
        assertEquals(Map.of(healer, "Longsword:Idle"), Idles.apart(idles, Set.of(mage), Map.of(healer, List.of("Longsword:Idle"))), "a staff held so beside a longsword is no twin of it");
        assertEquals(Map.of(), Idles.apart(Map.of(), Set.of(), Map.of()));
    }

    /** One at a time, a while after the player began to think, seldom, never what a neighbour did last, never the same one twice running. */
    @Test
    void oneAfterAnotherAndNeverAsItsNeighbour() {
        Unit a = hero("Tank"), b = hero("Warrior"), c = hero("Healer"), far = hero("Ranger");
        Map<Unit, List<Clips.Clip>> may = new IdentityHashMap<>();
        for (Unit u : List.of(a, b, c, far)) may.put(u, C.choice(u, "stir"));
        for (List<Clips.Clip> l : may.values()) assertTrue(l.size() >= 2, "each has two things to do, so that a neighbour's leaves it one");
        List<Idles.Body> all = List.of(new Idles.Body(a, -3.2, -0.9, may.get(a)), new Idles.Body(b, -3.8, 0.9, may.get(b)), new Idles.Body(c, -5.6, 0.9, may.get(c)), new Idles.Body(far, -12, 0.9, may.get(far)));
        Random r = new Random(7);
        Idles idles = new Idles(r::nextInt);
        assertNull(idles.next(0, all), "nobody has begun to think");
        idles.begins(1000);
        Map<Unit, String> last = new IdentityHashMap<>();
        Unit before = null;
        long busy = 0, first = -1;
        int n = 0, same = 0;
        for (long now = 1000; now < 600_000; now += 33) {
            Idles.Stir s = idles.next(now, all);
            if (s == null) continue;
            if (first < 0) first = now;
            assertTrue(now >= busy, "two at once at " + now);
            assertTrue(n == 0 || now - busy >= Idles.REST, "at " + now + ": " + (now - busy) + " ms after the last");
            assertNotEquals(before, s.who(), "the same one twice running");
            for (Unit u : List.of(a, b, c)) if (u != s.who() && s.who() != far && s.clip().name().equals(last.get(u))) same++;
            last.put(s.who(), s.clip().name());
            before = s.who();
            busy = now + s.ms();
            assertTrue(s.ms() >= 300 && s.ms() <= 3000, s.clip() + " for " + s.ms());
            n++;
        }
        assertTrue(first >= 1000 + Idles.FIRST && first <= 1000 + Idles.FIRST + Idles.MORE + 40, "the first at " + first);
        assertEquals(0, same, "a neighbour's last thing was done again");
        assertTrue(n > 60 && n < 180, n + " in ten minutes");
        assertNull(new Idles(x -> 0).next(5000, List.of()));
    }

    // ---- the stance in a fight's own cues

    private static List<Segment> fight(int stage, long seed, Map<String, String> stands) {
        String kind = "Tank+Warrior+Mage+Healer";
        dev.fragment.rpg.rules.Stage st = Run.plan(K).get(stage - 1);
        Rng rng = new Rng(seed);
        List<UnitDef> heroes = Parties.heroes(D, kind), allies = Parties.allies(D, kind);
        List<Unit> party = Run.party(K, heroes, allies, st.level);
        Run.stand(K, party);
        StagePlayer player = new StagePlayer(K, Actions.defaults(), null);
        Fight f = new Fight(K, D, party, Run.encounter(K, D, st, rng, 4), rng, new Supplies(2), player);
        player.watch(f.party, f.foes);
        Map<Unit, String> own = new HashMap<>();
        for (Unit u : party) if (stands.containsKey(u.name)) own.put(u, stands.get(u.name));
        player.stand(own);
        SimPlayer sim = new SimPlayer(K, D);
        List<Segment> out = new ArrayList<>();
        Set<Unit> stood = new HashSet<>();
        while (true) {
            Unit u = f.advance();
            out.add(player.take());
            for (Unit s : own.keySet()) {                // while the player thinks what is still open is taken up, once
                String loop = player.takesUp(s, 5000);
                if (loop != null) assertEquals(own.get(s), loop);
                assertNull(player.takesUp(s, 5000), "told once");
                if (player.stance(s) != null) {
                    assertTrue(player.rests(s, 5000), s.name + " stands in its stance and does nothing");
                    stood.add(s);
                } else {
                    assertTrue(s.hp <= 0 || s.guard || s.cower > 0, s.name + " has a stance and no other pose, and does not stand in it");
                }
            }
            if (u == null) {
                assertEquals(own.keySet(), stood);
                return out;
            }
            Plays.answer(f, sim, u);
        }
    }

    /**
     * A stance costs nothing: not one segment is longer for it and every other cue is the same. It is taken up after the first
     * second and after everything the body does, and the legs are let go while the body runs.
     */
    @Test
    void aStanceIsHeldBetweenEverythingElseAndCostsNothing() {
        int taken = 0, runs = 0;
        for (int stage : new int[]{1, 5, 9, 14}) {
            for (long seed = 1; seed <= 4; seed++) {
                List<Segment> plain = fight(stage, seed, Map.of()), own = fight(stage, seed, Map.of("Healer", "Longsword:Idle", "Warrior", "Spear:Idle"));
                assertEquals(plain.size(), own.size());
                for (int i = 0; i < plain.size(); i++) {
                    String where = "stage " + stage + ", seed " + seed + ", segment " + i;
                    assertEquals(plain.get(i).length, own.get(i).length, where + " is longer for a stance");
                    List<String> a = plain.get(i).lines(), b = new ArrayList<>();
                    String loop = null;
                    for (Cue c : own.get(i).cues) {
                        boolean mine = c.unit != null && (c.unit.name.equals("Healer") || c.unit.name.equals("Warrior")) && c.kind == Cue.Kind.CLIP;
                        if (c.kind == Cue.Kind.CLIP && c.what.equals("stand")) {
                            assertTrue(i > 0 || c.at >= Actions.defaults().small("fresh", 1), where + ": " + c + " in the first second");
                            taken++;
                        } else if (!(mine && (c.what.equals("run") || c.what.equals("ease")))) {
                            b.add(c.toString());
                        }
                        if (c.unit != null && c.unit.name.equals("Warrior")) {
                            if (c.kind == Cue.Kind.CLIP) loop = c.what.equals("stand") ? c.text : null;
                            if (c.kind == Cue.Kind.MOVE && c.what.equals("home")) {
                                Cue next = null;
                                for (Cue d : own.get(i).cues) if (next == null && d.kind == Cue.Kind.CLIP && d.unit == c.unit && d.at >= c.at) next = d;
                                if (loop != null) assertTrue(next != null && next.what.equals("run") && next.at == c.at, where + ": it slides home in its stance: " + next);
                                for (Cue d : own.get(i).cues) assertFalse(d.kind == Cue.Kind.CLIP && d.unit == c.unit && d.what.equals("stand") && d.at >= c.at && d.at < c.at + c.lasts, where + ": " + d + " on its way home");
                                runs++;
                            }
                        }
                    }
                    a.removeIf(x -> x.matches(" *\\d+ CLIP (run|ease) (Healer|Warrior).*"));
                    java.util.Collections.sort(a);
                    java.util.Collections.sort(b);
                    assertEquals(a, b, where);
                }
            }
        }
        assertTrue(taken > 100 && runs > 20, taken + " times taken up, " + runs + " runs home");
        assertNotNull(C.measured("Longsword:Idle"));
        assertTrue(C.measured("Spear:Idle").loops());
    }
}
