package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Scenes;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.function.BiConsumer;
import org.junit.jupiter.api.Test;

/**
 * What growth tells, played (Dec 22): every scene of the model's own checks (410: each form, each step of each card, each pair
 * and trophy) and whole fights by lot go through the stage player, and the cue lists that come out are held to what a move of a
 * fight has to be: nothing throws, nothing is silent, no move is longer than it may be, a plate's number moves with the hit,
 * no second has more than three white flashes, and whatever was laid, put on or stood up is gone when its time is, or the
 * fight's.
 */
public class EvolvedTest {
    static final Actions A = Actions.defaults();
    /** Whole fights by lot. */
    private static final int FIGHTS = Integer.getInteger("evolved.fights", 200);

    /** A stage player that is not there yet: a fight begins to tell before whoever listens knows it. */
    static final class Later {
        StagePlayer stage;
        final FightLog log = (FightLog) Proxy.newProxyInstance(FightLog.class.getClassLoader(), new Class<?>[]{FightLog.class}, (p, m, args) -> {
            if (stage == null || m.getDeclaringClass() == Object.class) return null;
            try {
                return m.invoke(stage, args);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        });

        void watch(Fight f, StagePlayer.Options opt) {
            watch(f, opt, Clips.defaults());
        }

        void watch(Fight f, StagePlayer.Options opt, Clips clips) {
            stage = new StagePlayer(f.k, A, clips, opt);
            stage.watch(f.party, f.foes);
        }
    }

    /** What is up at a moment, by the cues alone: whoever plays them has this before them. */
    static final class Up {
        final Map<String, Cue> stands = new LinkedHashMap<>();

        void play(Segment seg) {
            for (Cue c : seg.cues) {
                String key = c.kind + " " + c.asset + (c.kind == Cue.Kind.WORN ? " " + System.identityHashCode(c.unit) : "");
                // what a boss's scene lays goes with the scene, and what is kept goes with the fight: SceneCue lifts both (MomentsTest)
                if (c.kind == Cue.Kind.GROUND && c.asset != null && (c.asset.startsWith(Moments.OURS) || c.asset.startsWith(Moments.KEPT))) continue;
                switch (c.kind) {
                    case GROUND, WORN, GUEST, LINK, BODY -> {
                        switch (c.what) {
                            case "lay", "on", "comes", "grow", "tint" -> stands.put(key, c);
                            case "lift", "off", "goes" -> stands.remove(key);
                            default -> { }
                        }
                    }
                    case SKY -> {
                        if (c.what.equals("hour")) stands.put("SKY", c);
                        else if (c.what.equals("back")) stands.remove("SKY");
                    }
                    case MOVE -> {
                        String up = "MOVE " + System.identityHashCode(c.unit);
                        if (c.what.equals("lifted")) stands.put(up, c);
                        else if (c.what.equals("drops")) stands.remove(up);
                    }
                    default -> { }
                }
            }
        }
    }

    /** How long after a segment's start the next turn may begin: its last move's settle runs under the next one's opening. */
    static int next(Segment seg) {
        Beat last = seg.beats.isEmpty() ? null : seg.beats.get(0);
        for (Beat b : seg.beats) if (last == null || b.end() > last.end()) last = b;
        return last != null && last.settleAt >= 0 ? Math.max(last.settleAt, last.end() - A.turnLead) : seg.length;
    }

    static boolean number(Cue c) {
        return c.kind == Cue.Kind.NUMBER && (c.what.equals("damage") || c.what.equals("crit") || c.what.equals("graze") || c.what.equals("struck") && !"Waits".equals(c.word) || c.what.equals("burn"));
    }

    /** What every segment has to be, whoever tells it. */
    static void sound(Segment seg, String where) {
        List<Integer> flashes = new ArrayList<>();
        for (Cue c : seg.cues) {
            assertTrue(c.at >= 0 && c.at <= seg.length, where + ": " + c + " is outside of its segment of " + seg.length);
            if (number(c)) {
                boolean moves = false;
                for (Cue d : seg.cues) moves |= d.kind == Cue.Kind.PLATE && d.what.equals("hp") && d.unit == c.unit && d.at == c.at;
                assertTrue(moves, where + ": the plate of the " + c.unit.name + " does not move as " + c);
            }
            if (c.kind == Cue.Kind.TINT && !Double.isNaN(c.to) && !flashes.contains(c.at)) flashes.add(c.at);
        }
        for (int from : flashes) {
            int n = 0;
            for (int f : flashes) if (f >= from && f < from + 1000) n++;
            assertTrue(n <= 3, where + ": " + n + " white flashes in the second from " + from + ": " + flashes);
        }
    }

    /** Plates end where the rules are: the last health a plate was told. open: a move the fight has stopped in is told once it is whole. */
    static void plates(Map<Unit, Double> told, Segment seg, Fight f, boolean open, String where) {
        for (Cue c : seg.cues) if (c.kind == Cue.Kind.PLATE && c.what.equals("hp")) told.put(c.unit, c.to);
        if (!open) for (Unit u : Scenes.everybody(f)) if (told.containsKey(u) && u.hp > 0) assertEquals(u.hp, told.get(u), 0.5, where + ": the health on the plate of the " + u.name);
    }

    /** Plays a scene; heard: told each step's name and what it plays. */
    static StagePlayer play(Scenes.One o, StagePlayer.Options opt, BiConsumer<String, Segment> heard) {
        return play(o, opt, f -> { }, heard);
    }

    /** ... made: told the fight before its first step. */
    public static StagePlayer play(Scenes.One o, StagePlayer.Options opt, java.util.function.Consumer<Fight> made, BiConsumer<String, Segment> heard) {
        return play(o, opt, Clips.defaults(), made, heard);
    }

    /** ... with clips of its own (the ones of a hero whose weapon the player holds). */
    static StagePlayer play(Scenes.One o, StagePlayer.Options opt, Clips clips, java.util.function.Consumer<Fight> made, BiConsumer<String, Segment> heard) {
        Later l = new Later();
        String[] step = {null};
        o.play(l.log, x -> {
            made.accept(x);
            l.watch(x, opt, clips);
        }, s -> {
            if (step[0] != null) {
                l.stage.evolved.whole();                    // in a fight the next turn says so
                heard.accept(step[0], l.stage.take());
            }
            step[0] = s;
        }, () -> l.stage.seen());
        l.stage.ended(true);
        heard.accept("end", l.stage.take());
        return l.stage;
    }

    @Test
    void everySceneOfTheModelPlays() {
        TreeSet<String> silent = new TreeSet<>();
        Map<String, Integer> longest = new TreeMap<>();
        List<String> wrong = new ArrayList<>();
        int scenes = 0, cues = 0;
        for (Scenes.One o : Scenes.all()) {
            scenes++;
            Up up = new Up();
            int[] n = {0};
            try {
                StagePlayer stage = play(o, null, (step, seg) -> {
                    String where = o + ", " + step;
                    sound(seg, where);
                    up.play(seg);
                    n[0] += seg.cues.size();
                    if (step.startsWith("cast ")) {
                        assertTrue(!seg.cues.isEmpty(), where + ": nothing comes of it");
                        longest.merge(o.forms() + " " + step, next(seg), Math::max);
                    }
                });
                silent.addAll(stage.evolved.silent);
                assertEquals(Map.of(), up.stands, o + ": what still stands after the end");
                assertEquals(0, stage.evolved.nets, o + ": something stood or went and nobody told: " + stage.evolved.netted);
            } catch (AssertionError | RuntimeException e) {
                wrong.add(o + " " + o.forms() + o.cards() + ": " + e + (e instanceof RuntimeException ? " at " + java.util.Arrays.toString(java.util.Arrays.copyOf(e.getStackTrace(), 5)) : ""));
            }
            cues += n[0];
        }
        System.out.println("EvolvedTest: " + scenes + " scenes, " + cues + " cues, " + wrong.size() + " wrong; silent: " + silent);
        List<String> over = new ArrayList<>();
        for (Map.Entry<String, Integer> e : longest.entrySet()) {
            boolean sig = e.getKey().matches(".*(Inferno|Execute|Revival|Bastion|Skyfall)$");
            if (e.getValue() > (sig ? Evolved.SIGNATURE : Evolved.CAP)) over.add(e.getKey() + " " + e.getValue());
        }
        assertTrue(wrong.isEmpty(), wrong.size() + " scenes: " + String.join("\n", wrong.subList(0, Math.min(Integer.getInteger("evolved.show", 8), wrong.size()))));
        assertTrue(over.isEmpty(), "longer than a move may be: " + over);
        assertEquals(new TreeSet<>(), silent, "kinds of events nothing is seen or heard of");
    }

    /** Damage that lands from a roll, not what a state does later: what the bar of a hit is held to. */
    private static boolean blow(Cue c) {
        return c.kind == Cue.Kind.NUMBER && (c.what.equals("damage") || c.what.equals("crit") || c.what.equals("graze"));
    }

    private static boolean near(Segment seg, Cue hit, int before, int after, java.util.function.Predicate<Cue> what) {
        for (Cue c : seg.cues) if (c.at >= hit.at - before && c.at <= hit.at + after && what.test(c)) return true;
        return false;
    }

    /**
     * The Motion tab's bar, for every cast of a form (its own numbers are BarTest's): a wind-up that can be seen, and with every blow in one
     * instant its picture, its colour, a sound, a shake of the camera and the plate.
     */
    @Test
    void everyCastOfAFormIsHeldToTheBar() {
        List<String> wrong = new ArrayList<>();
        int casts = 0, blows = 0;
        for (Scenes.One o : Scenes.all()) {
            if (o.forms().isEmpty()) continue;
            int[] n = {0, 0};
            play(o, null, (step, seg) -> {
                if (!step.startsWith("cast ")) return;
                n[0]++;
                Cue first = null;
                for (Cue c : seg.cues) {
                    if (!blow(c)) continue;
                    if (first == null) first = c;
                    n[1]++;
                    String where = o + " " + o.forms() + ", " + step + ": " + c;
                    if (!near(seg, c, 0, 0, d -> d.kind == Cue.Kind.PLATE && d.what.equals("hp") && d.unit == c.unit)) wrong.add(where + " has no plate");
                    if (!near(seg, c, 30, 30, d -> d.kind == Cue.Kind.EFFECT && d.unit == c.unit && !d.what.equals("travel"))) wrong.add(where + " has no picture");
                    if (!near(seg, c, 30, 30, d -> d.kind == Cue.Kind.TINT && d.unit == c.unit)) wrong.add(where + " has no colour");
                    if (!near(seg, c, 60, 60, d -> d.kind == Cue.Kind.SOUND)) wrong.add(where + " has no sound");
                    if (!near(seg, c, 60, 30, d -> d.kind == Cue.Kind.CAMERA && d.what.equals("jolt"))) wrong.add(where + " does not shake");
                }
                if (first != null) {
                    Cue f = first;
                    if (f.at < 300) wrong.add(o + " " + o.forms() + ", " + step + ": its first blow lands after " + f.at + " ms");
                    if (!near(seg, f, f.at, 0, d -> d.kind == Cue.Kind.CLIP || d.kind == Cue.Kind.EFFECT && d.what.equals("gather"))) wrong.add(o + " " + o.forms() + ", " + step + ": nobody winds up");
                }
            });
            casts += n[0];
            blows += n[1];
        }
        System.out.println("EvolvedTest: " + casts + " casts of the forms, " + blows + " blows held to the bar, " + wrong.size() + " wrong");
        assertTrue(wrong.isEmpty(), wrong.size() + ": " + String.join("\n", wrong.subList(0, Math.min(Integer.getInteger("evolved.show", 8), wrong.size()))));
    }

    /** With motion reduced: no flash of colour, no shake, no beat of dark; and every number and plate as it is without. */
    @Test
    void theCalmVersionTellsTheSame() {
        StagePlayer.Options calm = new StagePlayer.Options();
        calm.reduced = true;
        List<String> wrong = new ArrayList<>();
        for (Scenes.One o : Scenes.all()) {
            if (o.forms().isEmpty()) continue;
            List<String> loud = new ArrayList<>(), quiet = new ArrayList<>();
            play(o, null, (step, seg) -> told(seg, loud));
            play(o, calm, (step, seg) -> {
                told(seg, quiet);
                for (Cue c : seg.cues) if (c.motion() || c.kind == Cue.Kind.SKY && c.what.equals("beat")) wrong.add(o + ", " + step + ": " + c);
            });
            if (!loud.equals(quiet)) wrong.add(o + " " + o.forms() + " tells other numbers when it is calm: " + loud + " / " + quiet);
        }
        assertTrue(wrong.isEmpty(), wrong.size() + ": " + String.join("\n", wrong.subList(0, Math.min(8, wrong.size()))));
    }

    private static void told(Segment seg, List<String> out) {
        for (Cue c : seg.cues) if (number(c) || c.kind == Cue.Kind.PLATE && c.what.equals("hp")) out.add(c.kind + " " + c.what + " " + c.unit.name + " " + c.to);
    }

    @Test
    void wholeFightsByLotPlay() {
        TreeSet<String> silent = new TreeSet<>();
        List<String> wrong = new ArrayList<>();
        int segments = 0, longest = 0;
        for (long seed = 1; seed <= FIGHTS; seed++) {
            Later l = new Later();
            Fight f = Scenes.rolled(seed, l.log);
            l.watch(f, null);
            Up up = new Up();
            Map<Unit, Double> hp = new java.util.IdentityHashMap<>();
            int[] n = {0, 0};
            String where = "seed " + seed;
            try {
                Scenes.step(f, seed, () -> {
                    Segment seg = l.stage.take();
                    sound(seg, where + ", segment " + n[0]);
                    up.play(seg);
                    plates(hp, seg, f, l.stage.act != null || l.stage.evolved.midway(), where + ", segment " + n[0]);
                    assertEquals(0, l.stage.nets(), where + ", segment " + n[0] + ": a plate that nobody told: " + l.stage.netted);
                    assertEquals(0, l.stage.evolved.nets, where + ", segment " + n[0] + ": something stood or went and nobody told: " + l.stage.evolved.netted);
                    n[0]++;
                    for (Beat b : seg.beats) {
                        if (b.unit == null || b.unit.side != Unit.PARTY || !b.action) continue;
                        boolean arrives = false;            // what a splitting elite leaves needs its second before anything is asked of it
                        for (Cue c : seg.cues) arrives |= (c.kind == Cue.Kind.MOVE && c.what.equals("arrive") || c.kind == Cue.Kind.SCENE) && c.at >= b.start && c.at < b.end();      // so has a boss's moment
                        if (arrives) continue;
                        n[1] = Math.max(n[1], b.length);
                        boolean sig = b.unit.sig != null && b.move.equals(b.unit.sig.name);
                        assertTrue(Math.max(b.settleAt - b.start, b.length - A.turnLead) <= (sig ? Evolved.SIGNATURE : Evolved.CAP), where + ", segment " + n[0] + ": " + b + " is longer than a move may be");
                    }
                });
                silent.addAll(l.stage.evolved.silent);
                assertEquals(Map.of(), up.stands, where + ": what still stands after the end");
            } catch (AssertionError | RuntimeException e) {
                wrong.add(where + ": " + e + (e instanceof RuntimeException ? " at " + java.util.Arrays.toString(java.util.Arrays.copyOf(e.getStackTrace(), 6)) : ""));
            } finally {
                f.close();
            }
            segments += n[0];
            longest = Math.max(longest, n[1]);
        }
        System.out.println("EvolvedTest: " + FIGHTS + " fights by lot, " + segments + " segments, " + wrong.size() + " wrong, a member's longest move " + longest + " ms; silent: " + silent);
        assertTrue(wrong.isEmpty(), wrong.size() + " fights: " + String.join("\n", wrong.subList(0, Math.min(Integer.getInteger("evolved.show", 8), wrong.size()))));
        assertEquals(new TreeSet<>(), silent, "kinds of events nothing is seen or heard of");
    }
}
