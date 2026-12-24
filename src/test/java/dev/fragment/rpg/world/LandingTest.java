package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Stage;
import dev.fragment.rpg.rules.Supplies;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.UnitDef;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;

import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import org.junit.jupiter.api.Test;

/**
 * Where every hit of the rules' fights lands, as the world side will pick it (0.1.17): whole fights are played by the
 * simulator's player with the stage player listening, and each "land" cue is given to look.json as a fight gives it,
 * with the action it belongs to. A hit always knows whose blow it is; a wolf's Bite lands as the bite, its other
 * blows and a bear's as the claw swipe, ice as the ice impact, a Trork's Bite as the plain blow it was; nothing lands
 * as nothing or as a trial.
 */
class LandingTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final Actions A = Actions.defaults();
    private static final int[] STAGES = {1, 5, 9, 14, 18, 23, 27};

    @Test
    void everyHitOfTheRulesFightsLandsAsItsUnitsOrItsElements() {
        Look look = Look.load();
        Map<String, Integer> seen = new TreeMap<>();
        int hits = 0;
        for (String kind : Parties.names()) {
            for (int stageNo : STAGES) {
                for (long seed = 1; seed <= 4; seed++) {
                    Stage st = Run.plan(K).get(stageNo - 1);
                    Rng rng = new Rng(seed);
                    List<UnitDef> heroes = Parties.heroes(D, kind), allies = Parties.allies(D, kind);
                    List<Unit> party = Run.party(K, heroes, allies, st.level);
                    StagePlayer stage = new StagePlayer(K, A, null);
                    Fight fight = new Fight(K, D, party, Run.encounter(K, D, st, rng, heroes.size()), rng, new Supplies(4), stage);
                    stage.watch(fight.party, fight.foes);
                    SimPlayer player = new SimPlayer(K, D);
                    while (true) {
                        Unit u = fight.advance();
                        Segment seg = stage.take();
                        for (Cue c : seg.cues) {
                            if (c.kind != Cue.Kind.EFFECT || !c.what.equals("land")) continue;
                            Beat act = seg.action(c.at);
                            assertNotNull(act, "a hit that belongs to no action: " + c);
                            assertNotNull(act.move, "an action with no move: " + act);
                            boolean foe = c.unit.side != act.unit.side;
                            String id = look.landing(c.asset, act, c.text, !foe);
                            assertNotNull(id, act.unit.name + "'s " + act.move + " (" + c.text + ") lands as nothing");
                            assertFalse(id.startsWith("Rpg_Trial_"), act + " lands as a trial");
                            Prop.Def prop = Prop.def(id);
                            boolean claws = (act.unit.name.equals("Wolf") || act.unit.name.equals("Bear")) && c.unit.side != act.unit.side;
                            if (claws && act.unit.name.equals("Wolf") && act.move.equals("Bite")) {
                                assertEquals("Rpg_Prop_Bite", id, "a wolf's Bite is a bite (Angel, Dec 5)");
                            } else if (claws) {
                                assertEquals("Rpg_Prop_Claw_Swipe", id, act.unit.name + "'s " + act.move);
                            } else {
                                assertFalse(id.equals("Rpg_Prop_Claw_Swipe"), act.unit.name + "'s " + act.move + " is no claw");
                                if (foe && "ice".equals(c.text)) assertEquals("Rpg_Prop_Ice_Impact", id, act.unit.name + "'s " + act.move);
                            }
                            // the four hits of Dec 6, in the fight since 0.1.27
                            if (foe && "fire".equals(c.text)) assertEquals("Rpg_Prop_Fire_Burst", id, act.unit.name + "'s " + act.move);
                            if ((act.unit.name.equals("Trork Warrior") || act.unit.name.equals("Trork Chieftain")) && foe && "plain".equals(c.text)) assertEquals(act.move.equals("Sweep") ? "Rpg_Prop_Blade_Slash" : "Rpg_Prop_Axe_Chop", id, act.unit.name + "'s " + act.move);
                            if (act.move.equals("Shot")) assertEquals("Rpg_Prop_Arrow_Hit", id, act.unit.name + "'s Shot");
                            if (act.move.equals("Strike") && "arcane".equals(c.text)) assertEquals(act.unit.name.equals("Healer") ? "Rpg_Prop_Light_Touch" : "Rpg_Prop_Arcane_Hit", id, act.unit.name + "'s Strike");
                            // Dec 21: every blow is a picture of ours; what lands on its own side is never a blow's
                            if (foe) assertNotNull(prop, act.unit.name + "'s " + act.move + " (" + c.text + ") still lands as the game's " + id);
                            else assertTrue(id.equals(Look.NOTHING) || prop != null && prop.round() > 0, act.unit.name + "'s " + act.move + " lands on its own side as a blow's picture: " + id);
                            seen.merge((prop != null ? "prop " : "particles ") + id + " <- " + act.unit.name + ": " + act.move, 1, Integer::sum);
                            hits++;
                        }
                        if (u == null) break;
                        dev.fragment.rpg.stage.Plays.answer(fight, player, u);
                    }
                }
            }
        }
        int props = 0, claws = 0, ice = 0, bites = 0;
        Map<String, Integer> byProp = new TreeMap<>();
        for (Map.Entry<String, Integer> e : seen.entrySet()) {
            if (e.getKey().startsWith("prop ")) {
                props += e.getValue();
                byProp.merge(e.getKey().substring("prop ".length(), e.getKey().indexOf(" <- ")), e.getValue(), Integer::sum);
            }
            if (e.getKey().contains("Rpg_Prop_Bite")) bites += e.getValue();
            if (e.getKey().contains("Rpg_Prop_Claw_Swipe")) claws += e.getValue();
            if (e.getKey().contains("Rpg_Prop_Ice_Impact")) ice += e.getValue();
        }
        System.out.println("props in the rules' fights: " + byProp);
        StringBuilder byMove = new StringBuilder();
        for (Map.Entry<String, Integer> e : seen.entrySet()) {
            if (e.getKey().startsWith("prop ")) byMove.append(byMove.length() == 0 ? "" : ", ").append(e.getKey().substring(e.getKey().indexOf("<- ") + 3)).append(' ').append(e.getValue());
        }
        System.out.println("landings in the rules' fights: " + hits + " hits, " + props + " as props (" + claws + " claw swipes, " + bites + " bites, " + ice + " ice impacts): " + byMove);
        // what still lands as one of the game's particle systems, most first: the hits with no drawing of ours yet
        Map<String, Integer> bySystem = new TreeMap<>();
        Map<String, StringBuilder> who = new TreeMap<>();
        for (Map.Entry<String, Integer> e : seen.entrySet()) {
            if (!e.getKey().startsWith("particles ")) continue;
            String id = e.getKey().substring("particles ".length(), e.getKey().indexOf(" <- "));
            bySystem.merge(id, e.getValue(), Integer::sum);
            who.computeIfAbsent(id, k -> new StringBuilder()).append(who.get(id).length() == 0 ? "" : ", ").append(e.getKey().substring(e.getKey().indexOf("<- ") + 3)).append(' ').append(e.getValue());
        }
        bySystem.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue())
                .forEach(e -> System.out.println("  still the game's " + e.getKey() + ": " + e.getValue() + " (" + who.get(e.getKey()) + ")"));
        // the d20 encounters have fewer wolves among the enemies than v0.3's had (19 bites where v0.3 had over 20)
        assertTrue(claws > 50 && ice > 20 && bites > 10, "wolves bite and claw and ice lands in these fights: " + claws + " claws, " + bites + " bites, " + ice + " ice");
    }
}
