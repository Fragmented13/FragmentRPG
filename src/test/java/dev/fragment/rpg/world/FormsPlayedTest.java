package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.growth.Scenes;
import dev.fragment.rpg.stage.EvolvedTest;
import dev.fragment.rpg.stage.Extras;
import dev.fragment.rpg.stage.Segment;

import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import org.junit.jupiter.api.Test;

/**
 * Every scene of the model's checks played on a board with no game ({@link Board}): what flies, stands, hangs and lies there is
 * known to whoever shows it, a body goes its way and never jumps, nothing is under the ground that does not sink, there are never more
 * things in the air than a client is asked to draw, and when the fight is over every body stands in its seat at its own size and nothing
 * is left.
 */
class FormsPlayedTest {
    /** The furthest a body goes in one tick, blocks: a run across the lane in 260 ms sets out with 3.2. */
    private static final double FASTEST = 3.5;
    /** How many display entities a moment of a form may have beside the bodies. */
    private static final int MOST = 60;

    @Test
    void everySceneIsPlayedAndLeavesNothing() {
        Look look = Look.load();
        List<String> wrong = new ArrayList<>();
        Map<String, Integer> busiest = new TreeMap<>();
        int scenes = 0, most = 0;
        for (Scenes.One o : Scenes.all()) {
            scenes++;
            Board[] board = {null};
            Fight[] fight = {null};
            String[] at = {""};
            Map<Unit, double[]> was = new IdentityHashMap<>();
            int[] many = {0};
            try {
                EvolvedTest.play(o, null, f -> {
                    fight[0] = f;
                    board[0] = new Board(look, f.party, f.foes, false);
                }, (step, seg) -> {
                    at[0] = step;
                    board[0].begin(seg);
                    board[0].to(seg.length + (step.equals("end") ? 5000 : 0), b -> {
                        for (Board.Body x : b.bodies.values()) {
                            if (x.gone) continue;
                            double[] now = {x.f, x.r, x.u}, before = was.put(x.unit, now);
                            if (before != null) {
                                double far = Math.sqrt(Math.pow(now[0] - before[0], 2) + Math.pow(now[1] - before[1], 2) + Math.pow(now[2] - before[2], 2));
                                assertTrue(far <= FASTEST, "the " + x.unit.name + " jumps " + String.format("%.1f", far) + " blocks in a tick");
                            }
                            assertTrue(x.u > -3, "the " + x.unit.name + " is far under the ground");
                        }
                        int n = b.extras.shown(b.now, b).size() + b.motes.at(b.now, b::middleOf).size() + b.wear.worn(b.now).size();
                        many[0] = Math.max(many[0], n);
                    });
                });
                assertEquals(List.of(), board[0].left(), "what is left after the end");
            } catch (AssertionError | RuntimeException e) {
                wrong.add(o + " " + o.forms() + o.cards() + ", " + at[0] + ": " + e + (e instanceof RuntimeException ? " at " + java.util.Arrays.toString(java.util.Arrays.copyOf(e.getStackTrace(), 4)) : ""));
            }
            busiest.merge(o.forms().toString(), many[0], Math::max);
            most = Math.max(most, many[0]);
        }
        List<String> top = new ArrayList<>();
        int least = Math.max(30, most - 12);
        busiest.forEach((k, v) -> {
            if (v >= least) top.add(k + " " + v);
        });
        System.out.println("FormsPlayedTest: " + scenes + " scenes on the board, " + wrong.size() + " wrong; at the most " + most + " things at once " + top);
        assertTrue(wrong.isEmpty(), wrong.size() + " scenes: " + String.join("\n", wrong.subList(0, Math.min(Integer.getInteger("evolved.show", 8), wrong.size()))));
        assertTrue(most <= MOST, "too many things at once: " + top);
    }

    /** The film of /rpg check 26 on the bodies the battle makes for it: every take finds its bodies, and nobody jumps or sinks. */
    @Test
    void everyTakeOfTheFilmPlaysOnTheBodiesMadeForIt() {
        Look look = Look.load();
        dev.fragment.rpg.rules.Rules k = dev.fragment.rpg.rules.Rules.play();
        k.set("GROWTH", 2);
        dev.fragment.rpg.rules.RulesData data = dev.fragment.rpg.rules.RulesData.defaults();
        int cues = 0;
        for (dev.fragment.rpg.stage.Takes.Take t : dev.fragment.rpg.stage.Takes.load().all()) {
            List<Unit> party = Battle.castOf(k, data, t, false), foes = Battle.castOf(k, data, t, true);
            assertEquals(t.party(), party.stream().map(u -> u.name).toList());
            for (Unit u : party) assertTrue(u.hp > 0 && u.hp <= u.maxHp, t.form());
            Fight f = new Fight(k, data, party, foes, new dev.fragment.rpg.rules.Rng(7), new dev.fragment.rpg.rules.Supplies(2), new dev.fragment.rpg.rules.FightLog() { });
            assertEquals(Fight.Ask.NONE, f.asks(), "a fight that was never begun asks for nothing: the film plays on");
            f.close();
            Board b = new Board(look, party, foes, false);
            for (Segment s : t.segments(party, foes, false)) {
                b.begin(s);
                b.to(s.length + 200, x -> {
                    for (Board.Body y : x.bodies.values()) assertTrue(y.gone || y.u > -3 && Math.abs(y.f) < 40 && Math.abs(y.r) < 40, t.form() + ": the " + y.unit.name + " is at " + y.f + " " + y.r + " " + y.u);
                });
                cues += s.cues.size();
            }
        }
        assertTrue(cues > 5000, cues + " cues");
    }
}
