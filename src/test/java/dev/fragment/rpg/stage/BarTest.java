package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Order;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * The bar of the design doc's Motion tab, as checks on what the stage player writes: "a strike, a skill or an enemy
 * move counts as built when it has all six". Whole fights are played by the simulator's player with the stage player
 * listening, and every cue list of every action has to keep the bar. A new skill whose timings break it fails here,
 * before anyone has to look at it in the game.
 */
class BarTest {
    private static final Rules K = Rules.defaults();
    /** (R3) The rules with the Ranger on, for the parties she is in; a copy, the shipped rules untouched. */
    private static final Rules KR = Rules.defaults().copy();

    static {
        KR.set("RANGER", 1);
    }

    /** (R6) The rules with the Skald on, for the parties she is in; a copy. */
    private static final Rules KS = Rules.defaults().copy();

    static {
        KS.set("SKALD", 1);
    }

    /** The parties every fight is played with: the model's four, and (R3) the Ranger alone with three and in a party of four. */
    private static final List<String> KINDS = new ArrayList<>(Parties.names());

    static {
        KINDS.add("Ranger/Bear+Wolf+Owl");
        KINDS.add("Tank+Warrior+Ranger+Healer");
        KINDS.add("Skald/Bear+Wolf+Owl");       // (R6) and the Skald alone with three and in the Mage's seat
        KINDS.add("Tank+Warrior+Skald+Healer");
    }

    /** The rules a party plays under: KR when the Ranger is in it. */
    private static Rules rules(String kind) {
        return kind.contains("Ranger") ? KR : kind.contains("Skald") ? KS : K;
    }
    private static final RulesData D = RulesData.defaults();
    private static final Actions A = Actions.defaults();

    /** A fight played to its end, with everything the stage was given to play. */
    private static final class Played {
        final List<Segment> segments = new ArrayList<>();
        Fight fight;
    }

    private static final int[] STAGES = {1, 5, 9, 14, 18, 23, 27};

    /** Plays one fight. After every segment the check is run, with the fight standing where the player would be asked. */
    private static Played play(String kind, int stageNo, long seed, StagePlayer.Options opt, Consumer<Played> afterEach) {
        Rules K = rules(kind);
        Stage st = Run.plan(K).get(stageNo - 1);
        Rng rng = new Rng(seed);
        List<UnitDef> heroes = Parties.heroes(D, kind), allies = Parties.allies(D, kind);
        List<Unit> party = Run.party(K, heroes, allies, st.level);
        for (Unit p : party) p.sigc = 80;       // so that Signatures are played, and played again
        StagePlayer stage = new StagePlayer(K, A, opt);
        Played out = new Played();
        out.fight = new Fight(K, D, party, Run.encounter(K, D, st, rng, heroes.size()), rng, new Supplies(4), stage);
        stage.watch(out.fight.party, out.fight.foes);
        SimPlayer player = new SimPlayer(K, D);
        while (true) {
            Unit u = out.fight.advance();
            out.segments.add(stage.take());
            if (afterEach != null) afterEach.accept(out);
            if (u == null) break;
            Plays.answer(out.fight, player, u);
        }
        return out;
    }

    private static void everyFight(StagePlayer.Options opt, Consumer<Played> check) {
        for (String kind : KINDS) {
            for (int stage : STAGES) {
                for (long seed = 1; seed <= 6; seed++) {
                    try {
                        check.accept(play(kind, stage, seed, opt, null));
                    } catch (AssertionError e) {
                        throw new AssertionError(kind + ", stage " + stage + ", seed " + seed + ": " + e.getMessage(), e);
                    }
                }
            }
        }
    }

    private static boolean has(Segment seg, int at, Cue.Kind kind, String what, Unit unit) {
        for (Cue c : seg.cues) if (c.at == at && c.kind == kind && (what == null || c.what.equals(what)) && (unit == null || c.unit == unit)) return true;
        return false;
    }

    /** A roll's hit: a graze, a hit or a crit (not a blow that is no roll's hit: an Afterglow, a vengeful elite's). */
    private static boolean isHit(Cue c) {
        return c.kind == Cue.Kind.NUMBER && (c.what.equals("damage") || c.what.equals("crit") || c.what.equals("graze"));
    }

    /** A move's beat: not a Guard, and not a class power's quick beat (Grit, Draw Deep, an Onrush declared), which has no move. */
    private static boolean isAction(Beat b) {
        return b.move != null && !b.move.equals("Guard");
    }

    private static List<Cue> in(Segment seg, Beat b) {
        List<Cue> out = new ArrayList<>();
        for (Cue c : seg.cues) if (c.at >= b.start && c.at < b.end()) out.add(c);
        return out;
    }

    // ---- 1. A wind-up you can read: for at least 0.3 s the unit and its effect show what is coming

    @Test
    void everyActionHasAWindUpOfAtLeastThreeTenths() {
        for (double speed : new double[]{1.0, 1.5, 2.0}) {
            StagePlayer.Options opt = new StagePlayer.Options();
            opt.speed = speed;
            everyFight(opt, p -> {
                for (Segment seg : p.segments) {
                    for (Beat b : seg.beats) {
                        if (!isAction(b)) continue;
                        Cue wind = null, gather = null;
                        for (Cue c : in(seg, b)) {
                            if (wind == null && c.kind == Cue.Kind.CLIP && (c.what.equals("windup") || c.what.equals("cast"))) wind = c;
                            if (gather == null && c.kind == Cue.Kind.EFFECT && c.what.equals("gather")) gather = c;
                        }
                        assertNotNull(wind, b + ": no wind-up clip");
                        assertNotNull(gather, b + ": no gather effect");
                        assertTrue(wind.lasts >= 300, b + " at speed " + speed + ": a wind-up of " + wind.lasts + " ms");
                        assertEquals(wind.at, gather.at, b + ": the unit and its effect start together");
                        for (Cue c : in(seg, b)) if (isHit(c)) assertTrue(c.at >= wind.at + wind.lasts, b + ": a hit before the wind-up is over");
                    }
                }
            });
        }
    }

    /** A life ends here: a member lies down, an enemy is struck dead (a boss lies down only in the scene of its fall). */
    private static boolean ends(Cue c) {
        return c.kind == Cue.Kind.CLIP && c.what.equals("down") || c.kind == Cue.Kind.EFFECT && c.what.equals("kill");
    }

    // ---- 2. A hit that lands in one instant: the hold, the tint, the knock-back, the number, the sound and the jolt together

    @Test
    void everyHitLandsInOneInstant() {
        everyFight(null, p -> {
            for (Segment seg : p.segments) {
                for (Cue c : seg.cues) {
                    if (!isHit(c)) continue;
                    String where = "the hit on " + c.unit.name + " at " + c.at;
                    assertTrue(has(seg, c.at, Cue.Kind.TINT, null, c.unit), where + ": no tint");
                    assertTrue(has(seg, c.at, Cue.Kind.CAMERA, "jolt", c.unit), where + ": no jolt");
                    assertTrue(has(seg, c.at, Cue.Kind.SOUND, "hit", null), where + ": no sound");
                    assertTrue(has(seg, c.at, Cue.Kind.EFFECT, "land", c.unit), where + ": no effect");
                    assertTrue(has(seg, c.at, Cue.Kind.PLATE, "hp", c.unit), where + ": the bar does not drop");
                    boolean after = false;      // the knock-back, or the fall, as the hold ends
                    for (Cue d : seg.cues) {
                        if (d.unit != c.unit || d.at < c.at || d.at > c.at + 200) continue;
                        after |= d.kind == Cue.Kind.MOVE && d.what.equals("knockback") || ends(d);
                    }
                    assertTrue(after, where + ": neither knocked back nor down");
                }
                for (Beat b : seg.beats) {      // the first hit that lands and the last one hold
                    if (!isAction(b)) continue;
                    int first = -1, last = -1;
                    for (Cue c : in(seg, b)) {
                        if (!isHit(c)) continue;
                        if (first < 0) first = c.at;
                        last = c.at;
                    }
                    if (first < 0) continue;
                    assertTrue(has(seg, first, Cue.Kind.HOLD, "hit", null), b + ": the first hit does not hold");
                    assertTrue(has(seg, last, Cue.Kind.HOLD, "hit", null), b + ": the last hit does not hold");
                }
                for (Cue h : seg.cues) {        // and nothing lands while everyone is frozen
                    if (h.kind != Cue.Kind.HOLD) continue;
                    for (Cue c : seg.cues) {
                        assertFalse(isHit(c) && c.at > h.at && c.at < h.at + h.lasts, "a hit at " + c.at + " inside the hold at " + h.at);
                    }
                }
            }
        });
    }

    // ---- A hit by weight (the Motion tab): light or heavy by the move, a critical by the roll, a kill by the outcome

    /**
     * Every hit of every fight has the camera thrown as hard and for as long as its weight says, the weight's layers
     * under its sound, its unit shoved as far as the weight says or fallen, and its unit's answer no later than a
     * fifth of a second after the hit and not past the next hit. All four weights turn up in the fights played.
     */
    @Test
    void everyHitHasItsWeight() {
        Map<String, Integer> seen = new HashMap<>();
        everyFight(null, p -> {
            for (Segment seg : p.segments) {
                for (Beat b : seg.beats) {
                    if (!isAction(b)) continue;
                    Skill s = D.skill(b.move);
                    assertNotNull(s, b + ": the rules have no move named " + b.move);
                    List<Cue> cues = in(seg, b);
                    for (Cue c : cues) {
                        if (!isHit(c)) continue;
                        String where = b + ", the hit on " + c.unit.name + " at " + c.at;
                        Cue jolt = null, shove = null, down = null, hurt = null;
                        int next = Integer.MAX_VALUE;
                        for (Cue d : cues) {
                            if (isHit(d) && d.at > c.at) next = Math.min(next, d.at);
                            if (d.unit != c.unit || d.at < c.at || d.at > c.at + Actions.ANSWER_BY) continue;
                            if (d.kind == Cue.Kind.CAMERA && d.what.equals("jolt") && d.at == c.at) jolt = d;
                            if (d.kind == Cue.Kind.MOVE && d.what.equals("knockback") && shove == null) shove = d;
                            if (ends(d) && down == null) down = d;
                            if (d.kind == Cue.Kind.CLIP && d.what.equals("hurt") && hurt == null) hurt = d;
                        }
                        boolean fell = down != null, crit = c.what.equals("crit");
                        boolean star = Moments.star(c.unit);        // the blow a boss falls to is the last, and heavier than a kill
                        Actions.Weight w = A.weight(s.mult, crit, fell, star);
                        assertEquals(fell ? star ? A.last : A.kill : crit ? A.crit : s.mult >= A.heavyFrom ? A.heavy : A.light, w);
                        seen.merge(w.name(), 1, Integer::sum);
                        assertNotNull(jolt, where + ": no jolt");
                        assertEquals(w.jolt(), jolt.to, 1e-9, where + ": how hard the camera is thrown (" + w.name() + ")");
                        assertEquals(w.shake(), jolt.lasts, where + ": how long it swings (" + w.name() + ")");
                        // the layers are an instant's: hits that land together (an Explosion's) share them
                        if (w != A.light) assertTrue(has(seg, c.at, Cue.Kind.SOUND, "hit-heavy", null), where + ": no thud under a " + w.name() + " hit");
                        else if (alone(cues, c)) assertFalse(has(seg, c.at, Cue.Kind.SOUND, "hit-heavy", null), where + ": a thud under a light hit");
                        if (crit) assertTrue(has(seg, c.at, Cue.Kind.SOUND, "hit-crit", null), where + ": a critical has no crack");
                        if (fell) assertTrue(has(seg, c.at, Cue.Kind.SOUND, "hit-kill", null), where + ": a kill has no boom");
                        Cue answer = fell ? down : shove;
                        assertNotNull(answer, where + ": neither shoved nor down");
                        if (!fell) {
                            assertEquals(w.shove(), shove.to, 1e-9, where + ": how far it is shoved (" + w.name() + ")");
                            assertNotNull(hurt, where + ": no hurt clip");
                            assertEquals(shove.at, hurt.at, where + ": the hurt clip and the shove come together");
                        }
                        assertTrue(answer.at - c.at <= Actions.ANSWER_BY, where + ": answered " + (answer.at - c.at) + " ms after the hit");
                        assertTrue(answer.at <= next, where + ": answered after the next hit landed");
                    }
                }
            }
        });
        for (String name : new String[]{"light", "heavy", "crit", "kill"}) {
            assertTrue(seen.getOrDefault(name, 0) > 20, "only " + seen.getOrDefault(name, 0) + " hits of weight " + name + " in the fights played: " + seen);
        }
        // the weights are told apart by size: each is thrown harder and swings longer than the one before
        Actions.Weight[] order = {A.light, A.heavy, A.crit, A.kill};
        for (int i = 1; i < order.length; i++) {
            assertTrue(order[i].jolt() >= order[i - 1].jolt() * 1.3, order[i].name() + " is not thrown a third harder than " + order[i - 1].name());
            assertTrue(order[i].shake() > order[i - 1].shake(), order[i].name() + " does not swing longer than " + order[i - 1].name());
            assertTrue(order[i].late() >= order[i - 1].late());
        }
        assertTrue(A.light.shove() < A.heavy.shove() && A.heavy.shove() < A.crit.shove(), "a heavier hit shoves further");
        assertTrue(A.flash > 0 && A.flash * 2 < A.tint, "the flash is the short part of the tint: " + A.flash + " of " + A.tint + " ms");
        System.out.println("hits by weight in the fights played: " + seen);
    }

    // ---- 2c. The hold is a real stop (0.1.25): time stops for the heaviest hit of an instant, a tick after it, and
    //          never into the next hit; the flash and the colour last as much longer

    @Test
    void timeStopsOnAHitWithWeightAndNeverIntoTheNextHit() {
        Map<Integer, Integer> seen = new HashMap<>();
        everyFight(null, p -> {
            for (Segment seg : p.segments) {
                for (Beat b : seg.beats) {
                    if (!isAction(b)) continue;
                    Skill s = D.skill(b.move);
                    List<Cue> cues = in(seg, b);
                    for (Cue c : cues) {
                        if (!isHit(c)) continue;
                        String where = b + ", the hit on " + c.unit.name + " at " + c.at;
                        // the instant's heaviest stop, as the weights give it, and the next hit of the move
                        int next = Integer.MAX_VALUE, most = 0;
                        boolean boss = false;       // a boss falls in this instant: its last blow may stop time for longer
                        for (Cue d : cues) if (isHit(d) && d.at > c.at) next = Math.min(next, d.at);
                        int room = next == Integer.MAX_VALUE ? next : next - c.at;
                        for (Cue d : cues) {
                            if (!isHit(d) || d.at != c.at) continue;
                            boolean fell = false;
                            for (Cue e : cues) {
                                if (e.unit == d.unit && ends(e) && e.at >= d.at && e.at <= d.at + Actions.ANSWER_BY) fell = true;
                            }
                            most = Math.max(most, A.stop(A.weight(s.mult, d.what.equals("crit"), fell, Moments.star(d.unit)), room));
                            boss |= fell && Moments.star(d.unit);
                        }
                        Cue hold = null, tint = null;
                        for (Cue d : cues) {
                            if (d.at != c.at) continue;
                            if (d.kind == Cue.Kind.HOLD) hold = d;
                            if (d.kind == Cue.Kind.TINT && d.unit == c.unit) tint = d;
                        }
                        int stop = hold == null || Double.isNaN(hold.to) ? 0 : (int) hold.to;
                        assertEquals(most, stop, where + ": for how long time stops");
                        seen.merge(stop, 1, Integer::sum);
                        if (stop == 0) continue;
                        assertTrue(stop >= 2 * Actions.TICK && stop <= (boss ? A.last.stop() : 133), where + ": a stop of " + stop + " ms");
                        assertTrue(c.at + A.stopAfter + stop + Actions.TICK <= next, where + ": time is still stopped a tick before the next hit at " + next);
                        assertNotNull(tint, where + ": no flash");
                        assertEquals(A.tint + stop, tint.lasts, where + ": the colour lasts as much longer as the stop");
                        assertEquals(A.flash + stop, tint.to, 1e-9, where + ": the flash lasts as much longer as the stop");
                    }
                }
            }
        });
        // the ladder: none on a light hit, then longer by weight, each a whole number of ticks or near it
        assertEquals(0, A.light.stop(), "a light hit stops nothing");
        assertTrue(A.heavy.stop() >= 2 * Actions.TICK && A.heavy.stop() < A.crit.stop() && A.crit.stop() < A.kill.stop(), "a heavier hit stops time longer");
        assertTrue(A.kill.stop() <= 133, "no stop is longer than four ticks");
        assertEquals(Actions.TICK, A.stopAfter, "a stop begins a tick after its hit");
        // a hit with room: its own stop; one with the next hit close: cut to whole ticks, or dropped
        assertEquals(66, A.stop(A.heavy, Integer.MAX_VALUE));
        assertEquals(133, A.stop(A.kill, 200), "a kill 200 ms before the next hit keeps its stop (it ends at 166, a tick before)");
        assertEquals(99, A.stop(A.kill, 180), "cut to three ticks");
        assertEquals(66, A.stop(A.crit, 140));
        assertEquals(0, A.stop(A.crit, 120), "under two ticks is no stop");
        assertEquals(0, A.stop(A.light, Integer.MAX_VALUE));
        for (int stop : new int[]{0, 66, 100, 133}) assertTrue(seen.getOrDefault(stop, 0) > 20, "only " + seen.getOrDefault(stop, 0) + " hits with a stop of " + stop + ": " + seen);
        System.out.println("stops in the fights played, ms -> hits: " + new java.util.TreeMap<>(seen));
    }

    @Test
    void withMotionReducedTheStopStays() {
        StagePlayer.Options calm = new StagePlayer.Options();
        calm.reduced = true;
        int[] stops = new int[1];
        everyFight(calm, p -> {
            for (Segment seg : p.segments) {
                for (Cue c : seg.cues) {
                    assertFalse(c.kind == Cue.Kind.TINT, "a tint with motion reduced");
                    if (c.kind == Cue.Kind.HOLD && !Double.isNaN(c.to) && c.to > 0) stops[0]++;
                }
            }
        });
        assertTrue(stops[0] > 100, "with motion reduced a hit with weight still stops time: " + stops[0]);
    }

    /** True if no other hit lands in the same instant. */
    private static boolean alone(List<Cue> cues, Cue hit) {
        for (Cue d : cues) if (d != hit && isHit(d) && d.at == hit.at) return false;
        return true;
    }

    // ---- 3. Something left behind: the keyword shows on the unit and on the ground, not only on a plate

    @Test
    void aKeywordStaysOnTheUnitAndOnTheGround() {
        int[] seen = new int[1];
        everyFight(null, p -> {
            for (Segment seg : p.segments) {
                for (Cue c : seg.cues) {
                    if (c.kind != Cue.Kind.PLATE || !c.what.equals("keyword-on")) continue;
                    if (!List.of("burn", "chill", "buffet", "stagger").contains(c.text)) continue;
                    seen[0]++;
                    boolean onUnit = false, onGround = false;
                    for (Cue d : seg.cues) {
                        if (d.at != c.at || d.unit != c.unit || d.kind != Cue.Kind.EFFECT || !c.text.equals(d.text)) continue;
                        onUnit |= d.what.equals("stay-unit");
                        onGround |= d.what.equals("stay-ground");
                    }
                    assertTrue(onUnit && onGround, c.text + " on " + c.unit.name + " at " + c.at + " shows only on the plate");
                }
            }
        });
        assertTrue(seen[0] > 200, "only " + seen[0] + " keywords landed in all these fights");
    }

    // ---- 4. A length inside its budget

    @Test
    void everyLengthIsInsideTheTabsBudget() {
        Map<String, Integer> kit = new HashMap<>();     // "The mage's kit", the Length column
        kit.put("Fireball", 2000);
        kit.put("Explosion", 2400);
        kit.put("Frost Bolt", 2000);
        kit.put("Lava Wave", 2700);
        kit.put("Earth Armor", 1800);
        kit.put("Black Hole", 3000);
        List<Unit> units = new ArrayList<>();
        for (UnitDef d : D.heroes()) units.add(Unit.hero(K, d, 15));
        for (UnitDef d : D.allies()) units.add(Unit.ally(K, d, 15));
        Unit ranger = Unit.hero(KR, D.hero("Ranger"), 15);         // (R3) and every skill she may learn, carried or not
        units.add(ranger);
        Unit skald = Unit.hero(KS, D.hero("Skald"), 15);           // (R6) and hers, carried or not (War Chant is let go at 9)
        units.add(skald);
        int checked = 0;
        for (Unit u : units) {
            List<Skill> skills = new ArrayList<>(u.kit);
            if (u == ranger || u == skald) for (UnitDef.Learn l : u.def.kit) if (!skills.contains(l.skill)) skills.add(l.skill);
            if (u.sig != null) skills.add(u.sig);
            for (Skill s : skills) {
                Rules ku = u == ranger ? KR : u == skald ? KS : K;
                Actions.Plan p = A.plan(ku, u, s, false, 1.0);
                if (u == skald) assertTrue(!p.reach.equals("dash"), "the Skald's " + s.name + " runs");
                if (u == ranger) assertTrue(!p.reach.equals("dash"), "the Ranger's " + s.name + " runs");
                String what = u.name + "'s " + s.name + " (" + p.length() + " ms)";
                if (s == u.sig) {               // up to 5.5 s the first time in a fight, 3 s after
                    assertTrue(p.length() <= 5500, what);
                    assertTrue(p.title, what + " has no title");
                    assertTrue(A.plan(ku, u, s, true, 1.0).length() <= 3000, what + " again");
                } else if (s.strike) {          // 1.64 s as a caster's bolt (a flight of 0.36 s, Dec 9); 1.78 s when the striker runs in
                    assertEquals(p.reach.equals("dash") ? 1780 : 1640, p.length(), what);
                    assertEquals(p.reach.equals("dash") ? 500 : 360, p.travel, what + ": a run is never a blink, nor is a bolt");
                } else if (kit.containsKey(s.name)) {
                    assertEquals(kit.get(s.name).intValue(), p.length(), what);
                } else if (s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE) {
                    assertTrue(p.length() >= 2000 && p.length() <= 2400, what + ": a skill on one target is 2.0 to 2.4 s");
                } else {
                    assertTrue(p.length() <= 2700, what + ": no skill outlasts the one on every enemy, 2.7 s");
                }
                shape(p, what);
                checked++;
            }
        }
        assertEquals(5500, A.plan(K, Unit.hero(K, D.hero("Mage"), 15), D.skill("Inferno"), false, 1.0).length());
        assertEquals(3000, A.plan(K, Unit.hero(K, D.hero("Mage"), 15), D.skill("Inferno"), true, 1.0).length());
        for (UnitDef d : D.enemies()) {         // an enemy move: 2.5 s
            Unit e = Unit.enemy(K, d, Plays.stageAt(K, 15), K.NORMAL, false, 4);
            for (UnitDef.Move m : d.ai) {
                Actions.Plan p = A.plan(K, e, m.skill, false, 1.0);
                String what = d.name + "'s " + m.skill.name + " (" + p.length() + " ms)";
                assertTrue(p.length() <= 2500, what);
                assertTrue(p.announce >= 300, what + ": its shown move has to fire first");
                shape(p, what);
                checked++;
            }
        }
        assertTrue(checked > 45, "only " + checked + " skills checked");
    }

    /** What every plan has to be, whatever the skill: a readable wind-up, and hits that fit their window and their holds. */
    /**
     * (R6) A move a Refrain answers grows by one short beat (actions.json small.refrain) and stays inside the tab's budget:
     * a Signature 5.5 s, an attack on one enemy 2.4 s, any other 2.7 s, or its own plan where that is longer; the beat
     * comes out of the settle where it would pass. Over every fight of the Skald's two parties.
     */
    @Test
    void aRefrainAddsOneShortBeatInsideTheBudget() {
        int[] seen = {0};
        int beat = A.small("refrain", 1.0);
        assertTrue(beat >= 300 && beat <= 500, "a short beat: " + beat);
        for (String kind : List.of("Skald/Bear+Wolf+Owl", "Tank+Warrior+Skald+Healer")) {
            for (int stage : STAGES) {
                for (long seed = 1; seed <= 6; seed++) {
                    Played p = play(kind, stage, seed, null, null);
                    for (Segment seg : p.segments) {
                        for (Beat b : seg.beats) {
                            boolean fell = false;       // the blow a boss falls to lasts as long as its fall
                            for (Cue c : in(seg, b)) fell |= ends(c) && Moments.star(c.unit);
                            if (fell) continue;
                            int rolls = 0;
                            for (Cue c : in(seg, b)) if (c.kind == Cue.Kind.PANEL && c.what.equals("roll")) rolls++;
                            if (rolls < 2) continue;
                            Skill s = null;
                            for (Skill k : b.unit.kit) if (k.name.equals(b.move)) s = k;
                            if (b.unit.sig != null && b.unit.sig.name.equals(b.move)) s = b.unit.sig;
                            if (s == null && b.move.equals("Strike")) s = D.strike();
                            if (s == null) continue;        // an enemy's (no Refrain answers one) or a move by another name
                            Actions.Plan plan = A.plan(KS, b.unit, s, false, 1.0);
                            boolean sig = s == b.unit.sig;
                            int cap = Math.max(sig ? 5500 : s.kind == Skill.Kind.ATTACK && s.target == Skill.Target.ONE ? 2400 : 2700, plan.length());
                            String what = kind + ", stage " + stage + ", seed " + seed + ": " + b + " (plan " + plan.length() + ")";
                            assertTrue(b.length <= cap, what + ": past its budget of " + cap);
                            assertTrue(b.length <= plan.length() + beat, what + ": more than one beat longer than its plan");
                            seen[0]++;
                        }
                    }
                }
            }
        }
        assertTrue(seen[0] > 50, "only " + seen[0] + " Refrains in these fights");
        System.out.println("BarTest: " + seen[0] + " moves a Refrain answered, each inside its budget");
    }

    private static void shape(Actions.Plan p, String what) {
        assertTrue(p.windup >= 300, what + ": wind-up " + p.windup);
        for (int n = 1; n <= 6; n++) {
            assertTrue(p.spread(n - 1) + (n == 1 ? p.holdFirst() : p.holdLast()) <= p.hits, what + ": hit " + n + " ends after the hits' window");
            if (n == 1) continue;
            int gap = p.spread(n - 1) - p.spread(n - 2);
            assertTrue(gap >= 0, what + ": hits out of order");
            if (n == 2) assertTrue(gap == 0 || gap >= p.holdFirst(), what + ": the second hit lands inside the first one's hold");
        }
    }

    // ---- 5. Nothing over the unit acting or its targets while it plays

    @Test
    void thePartysActionsClearTheScreenAndPutItBack() {
        everyFight(null, p -> {
            for (Segment seg : p.segments) {
                for (Beat b : seg.beats) {
                    if (!isAction(b)) continue;
                    List<Cue> cues = in(seg, b);
                    Unit actor = null;
                    for (Cue c : cues) if (c.at == b.start && c.kind == Cue.Kind.PANEL && (c.what.equals("skill-name") || c.what.equals("title"))) actor = c.unit;
                    assertNotNull(actor, b + ": no skill name");
                    if (actor.side != Unit.PARTY || b.name.startsWith("Payback: ")) continue;       // a Payback comes in an enemy's turn
                    if (b.name.startsWith("Follow Shot: ")) continue;       // (R3) an answer inside another's move, as a Payback is
                    assertTrue(has(seg, b.start, Cue.Kind.PANEL, "skillbar-away", actor), b + ": the skill bar stays up");
                    boolean last = false;           // a boss falls: the plates are away as long as its scene is, and the won scene may follow at once
                    for (Cue c : cues) last |= ends(c) && Moments.star(c.unit);
                    if (last) continue;
                    for (Cue c : cues) {
                        if (c.at != b.start || c.kind != Cue.Kind.PLATE || !c.what.equals("hide")) continue;
                        boolean back = false, touched = false;
                        for (Cue d : cues) {
                            if (d.unit != c.unit) continue;
                            back |= d.kind == Cue.Kind.PLATE && d.what.equals("show") && d.at > b.start;
                            touched |= d.kind == Cue.Kind.NUMBER || d.kind == Cue.Kind.TINT;
                        }
                        assertTrue(back, b + ": " + c.unit.name + "'s plate never returns");
                        assertFalse(touched, b + ": " + c.unit.name + " is part of the action and its plate was hidden");
                    }
                }
            }
        });
    }

    // ---- 6. A calm version: with motion reduced the jolt and the tint go, and the holds stay

    @Test
    void reducedMotionDropsTheJoltAndTheTintAndKeepsTheHolds() {
        StagePlayer.Options calm = new StagePlayer.Options();
        calm.reduced = true;
        for (long seed = 1; seed <= 8; seed++) {
            Played full = play("coop", 9, seed, null, null), reduced = play("coop", 9, seed, calm, null);
            List<String> holdsFull = new ArrayList<>(), holdsReduced = new ArrayList<>();
            assertEquals(full.segments.size(), reduced.segments.size());
            for (int i = 0; i < full.segments.size(); i++) {
                assertEquals(full.segments.get(i).length, reduced.segments.get(i).length, "the timing is the same");
                for (Cue c : full.segments.get(i).cues) if (c.kind == Cue.Kind.HOLD && !c.what.equals("slows")) holdsFull.add(i + " " + c);        // (time that slows before a boss's last blow is motion)
                for (Cue c : reduced.segments.get(i).cues) {
                    if (c.kind == Cue.Kind.HOLD) holdsReduced.add(i + " " + c);
                    assertFalse(c.kind == Cue.Kind.TINT, "a tint with motion reduced: " + c);
                    assertFalse(c.kind == Cue.Kind.CAMERA && c.what.equals("jolt"), "a jolt with motion reduced: " + c);
                }
            }
            assertEquals(holdsFull, holdsReduced);
            assertFalse(holdsFull.isEmpty());
        }
    }

    // ---- "Fast mode halves the wind-up and the settle. It never shortens the hit."

    @Test
    void fastModeNeverShortensAHit() {
        StagePlayer.Options fast = new StagePlayer.Options();
        fast.speed = 2.0;
        int shorter = 0, actions = 0;
        for (long seed = 1; seed <= 8; seed++) {
            Played slow = play("solo", 18, seed, null, null), quick = play("solo", 18, seed, fast, null);
            assertEquals(slow.segments.size(), quick.segments.size(), "speed changes how a fight plays, never how it goes");
            for (int i = 0; i < slow.segments.size(); i++) {
                Segment a = slow.segments.get(i), b = quick.segments.get(i);
                assertEquals(a.beats.size(), b.beats.size());
                for (int j = 0; j < a.beats.size(); j++) {
                    Beat x = a.beats.get(j), y = b.beats.get(j);
                    assertEquals(x.name, y.name);
                    if (!isAction(x)) continue;
                    actions++;
                    assertTrue(y.length <= x.length, x.name);
                    if (y.length < x.length) shorter++;
                    assertEquals(hitShape(a, x), hitShape(b, y), x.name + ": the travel, the hits and their holds must not change");
                }
            }
        }
        assertTrue(shorter > actions * 9 / 10, "fast mode shortened only " + shorter + " of " + actions + " actions");
    }

    /** From the start of the travel to the last hit: every move, hold and number, at its time after the travel began. */
    private static List<String> hitShape(Segment seg, Beat b) {
        int travel = -1;
        List<String> out = new ArrayList<>();
        for (Cue c : in(seg, b)) {
            if (travel < 0 && c.kind == Cue.Kind.CLIP && (c.what.equals("attack") || c.what.equals("release"))) travel = c.at;
            if (travel < 0) continue;
            if (c.kind == Cue.Kind.HOLD || isHit(c) || c.kind == Cue.Kind.MOVE && c.what.equals("dash")) {
                out.add((c.at - travel) + " " + c.kind + " " + c.what + " " + c.lasts);
            }
        }
        return out;
    }

    // ---- The picture on screen is the rules' state whenever the player is asked to choose

    @Test
    void whatTheScreenShowsIsWhatTheRulesSay() {
        for (String kind : KINDS) {
            for (int stage : STAGES) {
                for (long seed = 1; seed <= 6; seed++) {
                    Map<Unit, Integer> hp = new IdentityHashMap<>(), mana = new IdentityHashMap<>(), sig = new IdentityHashMap<>();
                    Map<Unit, Map<String, Boolean>> flags = new IdentityHashMap<>();
                    int[] done = {0};
                    String where = kind + ", stage " + stage + ", seed " + seed;
                    Played p = play(kind, stage, seed, null, sofar -> {
                        List<Unit> all = new ArrayList<>(sofar.fight.party);
                        all.addAll(sofar.fight.foes);
                        Segment seg = sofar.segments.get(sofar.segments.size() - 1);
                        if (done[0]++ == 0) {       // the first segment only opens the fight: nothing has changed before it
                            for (Unit u : all) {
                                hp.put(u, u.maxHp);
                                flags.put(u, new HashMap<>());
                            }
                            for (Unit u : sofar.fight.party) {
                                mana.put(u, (int) Math.floor(u.maxMana * K.START_MANA));
                                sig.put(u, 80);
                            }
                        }
                        int last = 0;
                        for (Cue c : seg.cues) {
                            assertTrue(c.at >= last && c.at <= seg.length, where + ": cues out of order or past the end: " + c);
                            last = c.at;
                            if (c.kind == Cue.Kind.PLATE && c.what.equals("hp")) {
                                assertEquals(hp.get(c.unit).intValue(), (int) c.from, where + ": " + c.unit.name + "'s bar jumps: " + c);
                                hp.put(c.unit, (int) c.to);
                            } else if (c.kind == Cue.Kind.PANEL && c.what.equals("mana")) {
                                assertEquals(mana.get(c.unit).intValue(), (int) c.from, where + ": " + c.unit.name + "'s mana jumps: " + c);
                                mana.put(c.unit, (int) c.to);
                            } else if (c.kind == Cue.Kind.PANEL && c.what.equals("signature")) {
                                assertEquals(sig.get(c.unit).intValue(), (int) c.from, where + ": " + c.unit.name + "'s Signature jumps: " + c);
                                sig.put(c.unit, (int) c.to);
                            } else if (c.kind == Cue.Kind.PLATE && (c.what.equals("keyword-on") || c.what.equals("keyword-off"))) {
                                boolean on = c.what.equals("keyword-on");
                                Boolean was = flags.get(c.unit).put(c.text, on);
                                assertTrue(was == null ? on : was != on, where + ": " + c.text + " on " + c.unit.name + " twice: " + c);
                            }
                        }
                        for (Unit u : all) {
                            assertEquals(u.hp, hp.get(u).intValue(), where + ": " + u.name + "'s health on screen");
                            Map<String, Boolean> f = flags.get(u);
                            if (u.hp <= 0) {        // what was on it went off as it fell (0.1.37: a fallen Tank kept NUMB)
                                // (R3) unless a flip is asked first: the fall is told once the move is whole, after the answer
                                // (a Follow Shot's flip, after the blow that killed, as a Payback's would)
                                if (sofar.fight.asks() != Fight.Ask.FLIP) assertFalse(f.containsValue(true), where + ": " + u.name + " lies down with " + f);
                                continue;
                            }
                            assertEquals(u.burnT > 0, f.getOrDefault("burn", false), where + ": Burn on " + u.name);
                            assertEquals(u.chill > 0, f.getOrDefault("chill", false), where + ": Chill on " + u.name);
                            assertEquals(u.buffet > 0, f.getOrDefault("buffet", false), where + ": Buffet on " + u.name);
                            assertEquals(u.stag, f.getOrDefault("stagger", false), where + ": Stagger on " + u.name);
                            assertEquals(u.guard, f.getOrDefault("guard", false), where + ": Guard on " + u.name);
                            assertEquals(u.coverT > 0, f.getOrDefault("cover", false), where + ": cover on " + u.name);
                            assertEquals(u.taunt > 0, f.getOrDefault("taunt", false), where + ": Taunt on " + u.name);
                            assertEquals(u.rally > 0, f.getOrDefault("rally", false), where + ": Rally on " + u.name);
                        }
                        // a roll that waits for a flip: its action plays once the answer is in, and the mana or the
                        // charge it spent shows with it
                        boolean flip = sofar.fight.asks() == Fight.Ask.FLIP;
                        for (Unit u : sofar.fight.party) {
                            if (flip) break;
                            assertEquals((int) Math.floor(u.mana), mana.get(u).intValue(), where + ": " + u.name + "'s mana on screen");
                            assertEquals(Math.max(0, u.sigc), sig.get(u).intValue(), where + ": " + u.name + "'s Signature on screen");
                        }
                        Unit waiting = sofar.fight.waiting();
                        boolean opens = false;      // the segment opens the waiting member's turn (not an Onrush's second action)
                        for (Beat b : seg.beats) opens |= waiting != null && b.unit == waiting && b.name.startsWith("turn ");
                        if (flip) {
                            assertTrue(waiting != null && sofar.fight.roll() != null, where + ": a flip with no roll");
                        } else if (waiting != null && !opens) {
                            // the same turn goes on: an Onrush declared or not, or its second action. The bar is up
                            // already, or comes back up in the world (PanelCue.barUp), not by a cue of the stage
                        } else if (waiting != null) {      // the member who must choose has its ring and its bar
                            boolean ring = false, bar = false;
                            for (Cue c : seg.cues) {
                                ring |= c.kind == Cue.Kind.MARK && c.what.equals("ring") && c.unit == waiting;
                                bar |= c.kind == Cue.Kind.PANEL && c.what.equals("skillbar-up") && c.unit == waiting;
                            }
                            assertTrue(ring && bar, where + ": " + waiting.name + " must choose without a ring or a bar");
                        } else {
                            assertTrue(seg.beat("end") != null, where + ": the fight ended without an end");
                        }
                    });
                    assertTrue(p.fight.over());
                }
            }
        }
    }

    // ---- The stage only plays what the rules decided

    @Test
    void listeningChangesNoFight() {
        List<String> want = dev.fragment.rpg.rules.sim.Fixtures.lines("rules", "traces", "d20", "run_lines.txt");      // the model's own runs
        SimPlayer player = new SimPlayer(K, D);
        Rng rng = new Rng(77);
        for (int i = 0; i < 40; i++) {
            String[] f = want.get(i).split(" ");
            assertEquals("coop", f[0]);
            Run run = new Run(K, D, Parties.heroes(D, "coop"), Parties.allies(D, "coop"), rng, 2);
            while (!run.over()) {           // Run.play, with a stage player listening to every fight
                StagePlayer stage = new StagePlayer(K, A, null);
                run.arrive();
                run.settle(player);
                Run.Door[] two = run.doors();
                Fight fight = run.enter(two == null ? Run.Door.PLAIN : player.door(run, two[0], two[1]), stage);
                stage.watch(fight.party, fight.foes);
                fight.play(player);
                assertTrue(stage.take().length > 0);
                run.done(fight);
                run.settle(player);
                if (run.resting()) {
                    run.rest(run.feast() ? Run.Rest.CAMP : player.rest(run));
                    run.settle(player);
                    player.drinks(run);
                    run.walk();
                }
            }
            assertEquals(Integer.parseInt(f[2]), run.cleared(), "run " + (i + 1) + ": stages cleared");
            assertEquals(Double.parseDouble(f[5]), run.minutes(), 0.0, "run " + (i + 1) + ": minutes");
        }
    }

    // ---- Signature: up to 5.5 s the first time in a fight, 3 s after

    @Test
    void aSignaturePlaysShorterTheSecondTime() {
        Unit mage = Unit.hero(K, D.hero("Mage"), 7);
        mage.hp = 100000;
        List<Unit> foes = new ArrayList<>();
        for (int i = 0; i < 3; i++) {
            Unit z = Unit.enemy(K, D.enemy("Zombie"), Plays.stageAt(K, 1), K.NORMAL, false, 1);
            z.hp = 100000;
            foes.add(z);
        }
        StagePlayer stage = new StagePlayer(K, A, null);
        Fight f = new Fight(K, D, List.of(mage), foes, new Rng(3), new Supplies(), stage);
        stage.watch(f.party, f.foes);
        int[] lengths = new int[2];
        for (int i = 0; i < 2; i++) {
            assertEquals(mage, f.advance());
            stage.take();
            mage.sigc = 100;
            f.act(Order.skill(mage.sig, null));
            f.advance();
            while (f.asks() == Fight.Ask.FLIP) {        // her dice stay as they lie
                f.flip(-1);
                f.advance();
            }
            Segment seg = stage.take();
            Beat b = seg.beat("Inferno: Mage");
            assertNotNull(b);
            lengths[i] = b.length;
            assertTrue(has(seg, b.start, Cue.Kind.PANEL, "title", mage), "its name as a title");
            assertTrue(has(seg, b.start, Cue.Kind.CAMERA, "pull", mage), "the camera pulls back");
            f.act(Order.guard());       // the turn the second advance() stopped at
        }
        assertEquals(5500, lengths[0]);
        assertEquals(3000, lengths[1]);
    }
}
