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

    /** The plate's cue of a shield: from so much to so much. */
    private static Cue plate(double from, double to) {
        return new Cue(0, Cue.Kind.PLATE, "shield", null, null, 0, from, to, null, null);
    }

    /** A blow on a shield, as a fight tells it: the EFFECT says that it was met, the PLATE in the same instant what is left. */
    private static void blow(Wear w, Object who, double from, double to, long now) {
        w.struck(who, now);
        w.plate(who, plate(from, to), "Bite", now);
    }

    @Test
    void aShieldIsWholeThenCrackedThenOnePlateAndBursts() {
        Wear w = Wear.load(false);
        Object tank = new Object();
        w.plate(tank, plate(0, 90), "Ward", 1000);
        Wear.Worn it = w.worn(1000).get(0);
        Wear.Look l = it.look;
        assertTrue(l.word().equals("ward") && l.shields() && l.steps() == 3);
        assertEquals("On", w.clip(it, 1000));
        assertEquals("Loop3", w.clip(it, 1000 + l.on()), "whole");
        // a light blow: it answers, and is whole still
        blow(w, tank, 90, 70, 3000);
        assertEquals("Hit3", w.clip(it, 3000));
        assertEquals(3000, w.began(it, 3100));
        assertEquals("Loop3", w.clip(it, 3000 + l.hit()));
        assertEquals(3000 + l.hit(), w.began(it, 9000), "it goes round from there");
        // under two thirds it is cracked, under one third one plate is left
        blow(w, tank, 70, 45, 4000);
        assertEquals("Hit2", w.clip(it, 4001));
        assertEquals("Loop2", w.clip(it, 4000 + l.hit()));
        blow(w, tank, 45, 20, 5000);
        assertEquals("Fall1", w.clip(it, 5001), "two of its three plates fall");
        assertEquals("Loop1", w.clip(it, 5000 + l.fall()));
        blow(w, tank, 20, 10, 6000);
        assertEquals("Hit1", w.clip(it, 6001), "the last one holds");
        // time stands still for the player as a blow lands: what plays then plays that much longer
        w.held(200, 6050);
        assertEquals("Hit1", w.clip(it, 6000 + l.hit() + 199));
        assertEquals("Loop1", w.clip(it, 6000 + l.hit() + 200));
        // more of it than it ever held: it comes again, whole
        w.plate(tank, plate(10, 120), "Ward", 7000);
        assertTrue(w.clip(it, 7000).equals("On") && w.clip(it, 7000 + l.on()).equals("Loop3") && w.worn(7000).size() == 1);
        // the blow it does not hold bursts it
        blow(w, tank, 120, 0, 8000);
        assertEquals("Break", w.clip(it, 8001));
        assertEquals(1, w.worn(8000 + l.bursts() - 1).size());
        assertTrue(w.worn(8000 + l.bursts()).isEmpty() && w.keys(tank).isEmpty(), "nothing is left of it");
        // one whose time is over folds up; with one plate left it is that plate which goes
        w.plate(tank, plate(0, 60), "Bulwark", 9000);
        it = w.worn(9000).get(0);
        assertEquals("iron", it.look.word(), "the Tank's own is of iron");
        w.plate(tank, plate(60, 0), null, 9900);
        assertEquals("Off", w.clip(it, 9901));
        assertTrue(w.worn(9900 + l.off()).isEmpty());
        w.plate(tank, plate(0, 60), "Earth Armor", 11000);
        it = w.worn(11000).get(0);
        assertEquals("rock", it.look.word());
        blow(w, tank, 60, 5, 12000);
        blow(w, tank, 5, 0, 13000);
        assertEquals("Break1", w.clip(it, 13001));
        for (String word : w.looks().keySet()) if (w.looks().get(word).shields()) assertEquals(3, w.looks().get(word).steps(), word);
    }

    @Test
    void aFormsOwnShieldAnswersToo() {
        Wear w = Wear.load(false);
        Object mage = new Object();
        // the plate's cue has OWN in its asset: the row's hold puts on the slabs, the plain ward stays away
        w.plate(mage, new Cue(0, Cue.Kind.PLATE, "shield", null, null, 0, 0, 80, null, Cue.OWN), "Landslide", 0);
        assertTrue(w.worn(0).isEmpty(), "the form shows it itself");
        assertTrue(w.cue(mage, Cue.worn(0, null, "shield Landslide", "slabs", 1), 0));
        Wear.Worn it = w.worn(0).get(0);
        assertEquals("Loop3", w.clip(it, 5000), "whole, however many the hold counts");
        w.struck(mage, 6000);
        w.plate(mage, new Cue(0, Cue.Kind.PLATE, "shield", null, null, 0, 80, 40, null, Cue.OWN), "Bite", 6000);
        assertTrue(w.clip(it, 6001).equals("Hit2") && w.clip(it, 6000 + it.look.hit()).equals("Loop2"));
        w.struck(mage, 7000);
        w.plate(mage, new Cue(0, Cue.Kind.PLATE, "shield", null, null, 0, 40, 0, null, Cue.OWN), "Bite", 7000);
        assertEquals("Break", w.clip(it, 7001));
        // Soak says first what the shield gave, and the blow that took it in the same instant after that
        w.plate(mage, plate(0, 160), "Ward", 9000);
        it = w.worn(9000).get(0);
        w.plate(mage, plate(160, 90), "Bite", 10000);
        w.struck(mage, 10000);
        w.plate(mage, plate(90, 90), "Bite", 10000);
        assertTrue(w.clip(it, 10001).equals("Hit2") && w.clip(it, 10000 + it.look.hit()).equals("Loop2"));
        w.plate(mage, plate(90, 0), "Bite", 11000);
        w.struck(mage, 11000);
        assertEquals("Break", w.clip(it, 11001));
        w.plate(mage, plate(0, 160), "Ward", 13000);
        it = w.worn(13000).get(0);
        w.plate(mage, plate(160, 0), null, 14000);
        w.struck(mage, 14900);
        assertEquals("Off", w.clip(it, 14001), "its time was over: no blow took it");
    }

    @Test
    void theCalmShieldShowsWhatIsLeftAndNothingBursts() {
        Wear w = Wear.load(true);
        Object tank = new Object();
        w.plate(tank, plate(0, 90), "Ward", 1000);
        Wear.Worn it = w.worn(1000).get(0);
        assertEquals("Loop3", w.clip(it, 1000));
        blow(w, tank, 90, 40, 2000);
        assertEquals("Loop2", w.clip(it, 2000));
        blow(w, tank, 40, 10, 3000);
        assertEquals("Loop1", w.clip(it, 3000));
        blow(w, tank, 10, 0, 4000);
        assertEquals("Off1", w.clip(it, 4000));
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
                    w.worn(now);                                    // (who has to make room begins to fold as it is asked; a while later it has)
                    int worn = w.worn(now + 20000).size() + plates.keySet().stream().mapToInt(x -> w.folded(x).size()).sum();
                    assertEquals(plates.values().stream().mapToInt(Set::size).sum(), worn, "what has gone is forgotten; what makes room is on the plate alone");
                    if (u == null) break;
                    Plays.answer(fight, player, u);
                }
            }
        }
        System.out.println("worn in the rules' fights: " + seen);
        for (String word : List.of("burn", "chill", "stagger", "shield")) assertTrue(seen.getOrDefault(word, 0) > 4, word + " is worn in these fights: " + seen);
    }
}
