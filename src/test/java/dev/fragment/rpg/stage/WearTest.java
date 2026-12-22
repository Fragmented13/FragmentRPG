package dev.fragment.rpg.stage;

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

import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Who wears what, and since when (Dec 21): one thing's life, its counts, where it sits, and whole fights told by their cues. */
class WearTest {
    private static final Stage.Size WOLF = new Stage.Size(1.50, 1.69, 0.49, 1.76), HERO = new Stage.Size(0.23, 0.20, 0.39, 1.89), OGRE = new Stage.Size(0.4, 0.3, 0.6, 3.0);

    @Test
    void aThingComesIsWornAndGoes() {
        Wear w = Wear.load(false);
        Object wolf = new Object();
        assertTrue(w.on(wolf, "burn", "burn", 1, 1000));
        Wear.Worn it = w.worn(1000).get(0);
        int on = it.look.on(), off = it.look.off();
        assertEquals("On", w.clip(it, 1000));
        assertEquals("On", w.clip(it, 1000 + on - 1));
        assertEquals("Loop", w.clip(it, 1000 + on));
        assertEquals(1000 + on, w.began(it, 90000), "it goes round from there");
        // laid again: its large moment again, and it is still one thing
        w.on(wolf, "burn", "burn", 1, 5000);
        assertEquals(1, w.worn(5000).size());
        assertEquals("On", w.clip(it, 5001));
        assertEquals(1000, it.since, "worn since it first came");
        w.off(wolf, "burn", 8000);
        assertTrue(it.leaving() && w.clip(it, 8001).equals("Off") && w.keys(wolf).isEmpty());
        assertEquals(1, w.worn(8000 + off - 1).size());
        assertTrue(w.worn(8000 + off).isEmpty(), "nothing is left of it");
        // one that goes and comes back at once is a new one
        w.on(wolf, "burn", "burn", 1, 9000);
        w.off(wolf, "burn", 9500);
        w.on(wolf, "burn", "burn", 1, 9600);
        assertEquals(1, w.worn(9600).size());
        assertEquals("On", w.clip(w.worn(9600).get(0), 9600));
        assertFalse(w.on(wolf, "x", "no such thing", 1, 0));
        w.clear();
        assertTrue(w.worn(9601).isEmpty() && w.keys(wolf).isEmpty(), "a stopped fight");
    }

    @Test
    void aCountPicksItsOwnLoopAndNothingLeftIsGone() {
        Wear w = Wear.load(false);
        Object wolf = new Object();
        Wear.Look target = w.looks().get("target"), pins = w.looks().get("pins");
        assertEquals(3, target.steps());
        w.on(wolf, "t", "target", 3, 0);
        Wear.Worn it = w.worn(0).get(0);
        assertEquals("Loop3", w.clip(it, 9000));
        w.count(wolf, "t", 2, 9000);
        assertEquals("Loop2", w.clip(it, 9000));
        w.count(wolf, "t", 0, 9500);
        assertEquals("Off", w.clip(it, 9500));
        w.on(wolf, "p", "pins", 99, 0);
        assertEquals(pins.steps(), w.worn(9500 + target.off()).get(0).count(), "no more arrows than there are drawn");
        // told by cues
        assertTrue(w.cue(wolf, Cue.worn(0, null, "fuse", "charge", 1), 20000) && w.keys(wolf).contains("fuse"));
        w.cue(wolf, Cue.count(0, null, "fuse", 3), 21000);
        assertEquals("Loop3", w.clip(w.worn(21000).stream().filter(x -> x.key.equals("fuse")).findFirst().orElseThrow(), 30000));
        w.cue(wolf, Cue.count(0, null, "fuse", 0), 31000);
        assertFalse(w.keys(wolf).contains("fuse"));
    }

    @Test
    void theCalmVersionShowsTheSameAndBurstsNothingOn() {
        Wear w = Wear.load(true);
        Object wolf = new Object();
        w.on(wolf, "burn", "burn", 1, 1000);
        assertEquals("Loop", w.clip(w.worn(1000).get(0), 1000));
        assertEquals(1000, w.began(w.worn(1000).get(0), 1500));
    }

    @Test
    void itSitsAtTheFeetAtTheHeadOrOnTheNearSide() {
        Wear w = Wear.load(false);
        Wear.Anchor feet = w.anchor(w.looks().get("burn"), "Wolf", WOLF), head = w.anchor(w.looks().get("stagger"), "Wolf", WOLF);
        assertEquals(-0.095, feet.ahead(), 1e-9, "round the middle of its body, not its feet");
        assertEquals(1.0, feet.scale(), 1e-9);
        assertEquals("Rpg_Worn_Burn_Beast", w.looks().get("burn").model(WOLF));
        assertEquals("Rpg_Worn_Burn", w.looks().get("burn").model(HERO));
        assertTrue(head.ahead() > 0.9 && head.up() > 1.0 && head.up() < 1.5, "at the wolf's own head: " + head);
        Wear.Anchor other = w.anchor(w.looks().get("stagger"), "somebody new", OGRE);
        assertTrue(other.up() > 2.3 && other.up() < 3.0 && other.scale() == 1.5, "worked out from its box: " + other);
        assertNull(w.anchor(w.looks().get("charge"), "Wolf", WOLF), "on the near side: a hit's place");
    }

    /** Whole fights: whatever a plate says that can be worn is worn, by whoever stands, and by nobody else. */
    @Test
    void inWholeFightsWhatIsWornIsWhatThePlatesSay() {
        Rules k = Rules.defaults();
        RulesData d = RulesData.defaults();
        Map<String, Integer> seen = new TreeMap<>();
        for (String kind : Parties.names()) {
            for (int stageNo : new int[]{1, 9, 18, 27}) {
                dev.fragment.rpg.rules.Stage st = Run.plan(k).get(stageNo - 1);
                Rng rng = new Rng(stageNo);
                List<UnitDef> heroes = Parties.heroes(d, kind), allies = Parties.allies(d, kind);
                List<Unit> party = Run.party(k, heroes, allies, st.level);
                StagePlayer stage = new StagePlayer(k, Actions.defaults(), null);
                Fight fight = new Fight(k, d, party, Run.encounter(k, d, st, rng, heroes.size()), rng, new Supplies(4), stage);
                stage.watch(fight.party, fight.foes);
                SimPlayer player = new SimPlayer(k, d);
                Wear w = Wear.load(false);
                Map<Unit, Set<String>> plates = new IdentityHashMap<>();
                long now = 0;
                while (true) {
                    Unit u = fight.advance();
                    Segment seg = stage.take();
                    for (Cue c : seg.cues) {
                        if (c.unit == null || c.kind != Cue.Kind.PLATE) continue;
                        Set<String> words = plates.computeIfAbsent(c.unit, x -> new HashSet<>());
                        if (c.what.equals("keyword-on") || c.what.equals("keyword-again")) {
                            if (w.of(c.text) != null) {
                                words.add(c.text);
                                seen.merge(c.text, 1, Integer::sum);
                            }
                        } else if (c.what.equals("keyword-off")) words.remove(c.text);
                        else if (c.what.equals("shield")) {
                            if (c.to > 0) {
                                words.add("shield");
                                seen.merge("shield", 1, Integer::sum);
                            } else words.remove("shield");
                        }
                        Beat act = seg.action(c.at);
                        w.plate(c.unit, c, act == null ? null : act.move, now + c.at);
                    }
                    now += 60000;
                    for (Map.Entry<Unit, Set<String>> e : plates.entrySet()) {
                        assertEquals(e.getValue(), new HashSet<>(w.keys(e.getKey())), e.getKey().name + " at stage " + stageNo);
                        if (e.getKey().hp <= 0 && e.getKey().side == Unit.ENEMIES) assertEquals(Set.of(), Set.copyOf(w.keys(e.getKey())).stream().filter(x -> !x.equals("shield")).collect(java.util.stream.Collectors.toSet()), "the fallen wear no status");
                    }
                    int worn = w.worn(now).size();
                    assertEquals(plates.values().stream().mapToInt(Set::size).sum(), worn, "what has gone is forgotten");
                    if (u == null) break;
                    Plays.answer(fight, player, u);
                }
            }
        }
        System.out.println("worn in the rules' fights: " + seen);
        for (String word : List.of("burn", "chill", "stagger", "shield")) assertTrue(seen.getOrDefault(word, 0) > 4, word + " is worn in these fights: " + seen);
    }
}
