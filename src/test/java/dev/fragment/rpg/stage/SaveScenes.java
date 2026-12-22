package dev.fragment.rpg.stage;

import com.google.gson.JsonObject;
import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.List;
import java.util.function.Predicate;

/**
 * A road walked question by question with the simulated player, as RunSaveTest walks it: to stop at a kind of question
 * (for a save to keep as a golden file), or to play a road read back from a file to its end. A test helper.
 */
public final class SaveScenes {
    private SaveScenes() { }

    public static Road road(Rules k, RulesData d, String kind, long seed) {
        return new Road(new Run(k, d, Parties.heroes(d, kind), Parties.allies(d, kind), new Rng(seed), 2));
    }

    /** A road that asks the run's first question, as /rpg run does with it switched on. */
    public static Road first(Rules k, RulesData d, String kind, long seed, java.util.Set<dev.fragment.rpg.rules.UnitDef.Style> unlocked) {
        return Road.first(new Run(k, d, Parties.heroes(d, kind), Parties.allies(d, kind), new Rng(seed), 2), unlocked);
    }

    /** (GROWTH) The two questions of a form: which spell, which form. */
    public static String form(Road road, SimPlayer sim) {
        var e = road.run().evolving();
        var f = sim.form(road.run(), e);
        String err = road.pick(e.spells().indexOf(f.spell()));                                                  // the spell: its forms stand after the spells
        return err != null ? err : road.pick(e.spells().size() + e.forms().get(f.spell()).indexOf(f.form()));
    }

    /** One answer to the road's question (or the fight played through), as the simulated player gives it. */
    public static void step(Road road, SimPlayer sim) {
        Run r = road.run();
        String err = switch (road.step()) {
            case DOORS -> {
                Run.Door[] two = road.doors();
                yield road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1);
            }
            case STYLE -> {
                Run.Offer o = r.offer();
                int i = o.styles().indexOf(sim.style(r, o));
                yield road.pick(i < 0 ? o.styles().size() : i);       // the last cell is Not now
            }
            case LEARN -> {
                Run.Learn l = r.learning();
                yield road.pick(l.options().indexOf(sim.leave(r, l)));
            }
            case CARDS -> road.pick(r.growthOffer() != null ? sim.card(r, r.growthOffer()) : sim.card(r, r.cardOffer()));
            case EVOLVE -> r.evolving() != null ? form(road, sim) : road.pick(sim.evolve(r, r.evolution()) ? 0 : 1);
            case FIGHT -> {
                Fight f = road.enter(null);
                for (Unit u = f.advance(); u != null; u = f.advance()) Plays.answer(f, sim, u);
                road.done(f);
                yield null;
            }
            case REST -> {
                Run.Rest rest = sim.rest(r);
                yield road.pick(rest == Run.Rest.CAMP ? 0 : rest == Run.Rest.BREATHER ? 1 : 2);
            }
            case CLASS -> road.pick(Road.CLASSES.indexOf(sim.heroClass()));
            case START -> {
                List<Road.Choice> c = road.choices();
                int i = 0;                          // the simulated player starts in the first style it may
                for (int j = 1; j < c.size(); j++) if (c.get(j).open()) {
                    i = j;
                    break;
                }
                yield road.pick(i);
            }
            case COMPANIONS -> road.pick(sim.companions());
            case DRINKS -> {
                sim.drinks(r);
                List<Road.Choice> c = road.choices();
                yield road.pick(c.size() - 1);
            }
            default -> throw new IllegalStateException("the road is over");
        };
        if (err != null) throw new IllegalStateException("the road refused the simulated player's answer: " + err);
        road.news();
    }

    /** Walks until a question that passes the test, or the end (null). */
    public static Road until(Road road, SimPlayer sim, Predicate<Road> at) {
        int steps = 0;
        while (road.step() != Road.Step.OVER) {
            if (road.step() != Road.Step.FIGHT && at.test(road)) return road;
            if (++steps > 2000) throw new IllegalStateException("the road goes round in circles");
            step(road, sim);
        }
        return null;
    }

    /** Plays a road to its end; the number of steps it took. */
    public static int playOut(Road road, SimPlayer sim) {
        int steps = 0;
        while (road.step() != Road.Step.OVER) {
            if (++steps > 2000) throw new IllegalStateException("the road goes round in circles");
            step(road, sim);
        }
        return steps;
    }

    /** A file as RunSaves writes one: the seed, the party's kind, the stage and the road. */
    public static JsonObject file(Road road, long seed, boolean coop) {
        JsonObject o = new JsonObject();
        o.addProperty("seed", Long.toString(seed));
        o.addProperty("coop", coop);
        o.addProperty("stage", road.stageNumber());
        o.add("road", road.toJson());
        return o;
    }
}
