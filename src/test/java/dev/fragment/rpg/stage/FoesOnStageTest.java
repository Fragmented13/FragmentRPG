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
        k.set("MINIBOSS.hp", 2.25);         // longer fights than the game's (Dec 23), so that more come in and somebody leaves
        k.set("BOSS.hp", 3.6);
        Actions actions = Actions.defaults();
        TreeMap<String, Integer> cues = new TreeMap<>();
        int came = 0, left = 0, wounds = 0, words = 0, nets = 0;
        String net = null;
        TreeMap<String, Integer> late = new TreeMap<>();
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
                    int before = stage.nets();
                    Segment seg = stage.take();
                    if (stage.nets() > before) late.merge(stage.netted.replaceAll("[0-9.]+", "#").trim(), 1, Integer::sum);
                    for (Cue c : seg.cues) {
                        cues.merge(c.kind + " " + c.what, 1, Integer::sum);
                        if (c.kind == Cue.Kind.MARK && c.what.equals("threat") && c.unit.side == c.other.side) cues.merge("MARK own", 1, Integer::sum);
                        if (c.kind == Cue.Kind.MOVE && c.what.equals("arrive")) {
                            seen.add(c.unit);
                            came++;
                        }
                        if (c.kind == Cue.Kind.PLATE && c.what.equals("show")) plates.add(c.unit);
                        if (c.kind == Cue.Kind.MOVE && c.what.equals("leave")) left++;
                    }
                    for (Unit e : f.foes) if (e.hp > 0) assertTrue(seen.contains(e) && plates.contains(e), where + e.name + " stands there and is not seen");
                    if (u == null) break;
                    // what a plate says of a deep wound and of a trick is what the rules have, whenever an order is asked for
                    for (Unit p : f.party) if (p.hp > 0) {
                        assertEquals(p.wound > 0 ? StagePlayer.WOUND + p.wound : null, word(stage, p, w -> w.startsWith(StagePlayer.WOUND)), where + p.name);
                        wounds += p.wound > 0 ? 1 : 0;
                    }
                    for (Unit e : f.foes) if (e.hp > 0) {
                        String w = dev.fragment.rpg.rules.foes.Tricks.word(e);
                        assertEquals(w, word(stage, e, x -> Character.isUpperCase(x.charAt(0))), where + e.name);
                        words += w != null ? 1 : 0;
                    }
                    Plays.answer(f, player, u);
                }
                nets += stage.nets();
                if (stage.netted != null) net = where + stage.netted;
            }
        }
        assertTrue(came > 30 && left > 0, came + " came in, " + left + " left");
        assertTrue(wounds > 200 && words > 500, wounds + " wounds, " + words + " words");
        assertTrue(cues.getOrDefault("MARK own", 0) > 5, "a Great Mace marks those beside it: " + cues);
        assertTrue(nets < 40, nets + " plates were put right late, the last: " + net + " " + late);
        assertTrue(cues.getOrDefault("NUMBER word", 0) > 500, cues.toString());
        assertEquals(42, k.foes().rooms().size());
    }

    private static String word(StagePlayer stage, Unit u, java.util.function.Predicate<String> of) {
        for (String w : stage.see(u).words) if (of.test(w)) return w;
        return null;
    }
}
