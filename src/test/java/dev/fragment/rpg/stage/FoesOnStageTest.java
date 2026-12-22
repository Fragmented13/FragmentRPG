package dev.fragment.rpg.stage;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.rules.growth.Grown;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import org.junit.jupiter.api.Test;

import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Set;
import java.util.TreeMap;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * The new enemies of the three lands on the stage: every room, three seeds each, with the numbers the game plays them by. Whoever joins a fight,
 * hatches or is called back comes in with a body and a plate before anyone is asked for the next order, and whoever runs off is taken away.
 */
class FoesOnStageTest {
    @Test
    void whoeverComesInIsSeen() {
        RulesData d = RulesData.defaults();
        Rules k = Rules.play();
        k.lay("foes");
        Actions actions = Actions.defaults();
        TreeMap<String, Integer> cues = new TreeMap<>();
        int came = 0, left = 0;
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
                Set<Unit> seen = Collections.newSetFromMap(new IdentityHashMap<>()), plates = Collections.newSetFromMap(new IdentityHashMap<>());
                seen.addAll(f.foes);
                plates.addAll(f.foes);
                SimPlayer player = new SimPlayer(k, d);
                while (true) {
                    Unit u = f.advance();
                    for (Cue c : stage.take().cues) {
                        cues.merge(c.kind + " " + c.what, 1, Integer::sum);
                        if (c.kind == Cue.Kind.MOVE && c.what.equals("arrive")) {
                            seen.add(c.unit);
                            came++;
                        }
                        if (c.kind == Cue.Kind.PLATE && c.what.equals("show")) plates.add(c.unit);
                        if (c.kind == Cue.Kind.MOVE && c.what.equals("leave")) left++;
                    }
                    for (Unit e : f.foes) if (e.hp > 0) assertTrue(seen.contains(e) && plates.contains(e), where + e.name + " stands there and is not seen");
                    if (u == null) break;
                    Plays.answer(f, player, u);
                }
            }
        }
        assertTrue(came > 40 && left > 0, came + " came in, " + left + " left");
        assertTrue(cues.getOrDefault("NUMBER word", 0) > 500, cues.toString());
        assertEquals(k.foes().rooms().size() * 3, 126);
    }
}
