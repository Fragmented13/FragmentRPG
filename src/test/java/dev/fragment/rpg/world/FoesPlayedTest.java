package dev.fragment.rpg.world;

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
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The new enemies' fights played on a board with no game ({@link Board}): who leaps among the band stands there until it is thrown out, who is
 * pulled forward stands in front till he may go back, a thrown goblin comes home, whoever joins is in its own seat. Nobody jumps, and whenever an
 * order is asked for every body stands where the rules have it.
 */
class FoesPlayedTest {
    @Test
    void everybodyStandsWhereTheRulesHaveIt() {
        Look look = Look.load();
        RulesData d = RulesData.defaults();
        Rules k = Rules.play();
        k.lay("foes");
        Actions actions = Actions.defaults();
        Map<String, Integer> seen = new TreeMap<>(), wrong = new TreeMap<>();
        for (Foes.Room r : k.foes().rooms()) {
            for (long seed = 1; seed <= 3; seed++) {
                dev.fragment.rpg.rules.Stage st = null;
                for (dev.fragment.rpg.rules.Stage s : Run.plan(k)) {
                    if (s.act == r.land() && s.pos == (r.day().equals("mini") ? k.MINI_AT : r.day().equals("boss") ? k.BOSS_AT : 2 * Integer.parseInt(r.day()) - 1 + (r.day().equals("3") ? 1 : 0))) st = s;
                }
                String where = "room " + r.id() + ", seed " + seed + ": ";
                List<Unit> party = Run.party(k, Parties.heroes(d, "coop"), Parties.allies(d, "coop"), st.level);
                for (Unit p : party) if (p.hero) Grown.put(k, d.growth(), p, null);
                StagePlayer stage = new StagePlayer(k, actions, new StagePlayer.Options());
                Fight f = new Fight(k, d, party, Foes.stand(k, d, r.foes(), st, 4), new Rng(seed), new Supplies(3), stage);
                stage.watch(f.party, f.foes);
                Board b = new Board(look, f.party, f.foes, false);
                SimPlayer player = new SimPlayer(k, d);
                Map<Unit, double[]> was = new IdentityHashMap<>();
                while (true) {
                    Unit u = f.advance();
                    Segment seg = stage.take();
                    for (Cue c : seg.cues) if (c.kind == Cue.Kind.MOVE) {
                        seen.merge(c.what, 1, Integer::sum);
                        if (c.what.equals("arrive")) was.remove(c.unit);
                    }
                    b.begin(seg);
                    b.to(seg.length + 1500, x -> {
                        for (Board.Body y : x.bodies.values()) {
                            if (y.gone) continue;
                            double[] now = {y.f, y.r, y.u}, before = was.put(y.unit, now);
                            if (before == null || y.u < -0.5 || before[2] < -0.5) continue;
                            double far = Math.sqrt(Math.pow(now[0] - before[0], 2) + Math.pow(now[1] - before[1], 2) + Math.pow(now[2] - before[2], 2));
                            // a run sets out with a third of its way in the first tick; one of a blade that whirls from one to the next is a blink
                            double most = !y.sliding || y.from == null ? 3.5 : y.ms < 150 ? 99 : Math.max(3.5, 0.4 * Math.hypot(y.to[0] - y.from[0], y.to[1] - y.from[1]));
                            if (far > most) wrong.merge(where + y.unit.name + " jumps " + Math.round(far * 10) / 10.0 + " on its way " + (y.way == null ? "run" : y.way.way) + " in " + y.ms, 1, Integer::sum);
                        }
                    });
                    if (u == null) break;
                    for (Board.Body y : b.bodies.values()) {
                        if (y.down || y.gone || y.unit.hp <= 0) continue;
                        boolean among = y.unit.at == UnitDef.Rank.AMONG, pulled = y.unit.side == Unit.PARTY && y.unit.pulled;
                        double edge = 0;
                        for (Unit p : f.party) edge = Math.max(edge, b.bodies.get(p).laid.outer());
                        if (among && y.f > -edge) wrong.merge(where + y.unit.name + " is among the band and stands at " + Math.round(y.f), 1, Integer::sum);
                        if (!among && y.unit.side == Unit.ENEMIES && y.f < 0) wrong.merge(where + y.unit.name + " is not among the band and stands at " + Math.round(y.f), 1, Integer::sum);
                        if (pulled && y.f < y.laid.f() + 0.3) wrong.merge(where + y.unit.name + " was pulled and stands at " + y.f + ", seat " + y.laid.f(), 1, Integer::sum);
                        if (!among && !pulled && Math.hypot(y.f - y.laid.f(), y.r - y.laid.r()) > 0.05) {
                            wrong.merge(where + y.unit.name + " is not in its seat: " + Math.round(10 * (y.f - y.laid.f())) / 10.0 + " off, way " + (y.way == null ? null : y.way.way), 1, Integer::sum);
                        }
                    }
                    Plays.answer(f, player, u);
                }
            }
        }
        System.out.println("FoesPlayedTest: " + seen);
        assertTrue(wrong.isEmpty(), wrong.size() + ": " + String.join(" | ", new ArrayList<>(wrong.keySet()).subList(0, Math.min(12, wrong.size()))));
        for (String way : List.of("among", "thrown", "pulled", "steps", "aloft", "tossed", "crosses")) assertTrue(seen.getOrDefault(way, 0) > 0, "nobody went " + way + ": " + seen);
    }
}
