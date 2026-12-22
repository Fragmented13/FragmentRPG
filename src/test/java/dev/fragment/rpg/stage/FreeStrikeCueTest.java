package dev.fragment.rpg.stage;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Roll;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * (R4) A card's free Strike (the paint verb "strike": Reaping Arc today) plays on the stage as an action of its own once
 * the move that queued it is whole, as Payback's Strike and the Ranger's Follow Shot do: who struck, the die, hit or
 * miss and the damage, inside its own beat, through the striker's own Strike plan, with the card said over the striker.
 * Before 0.5.x nothing of it was played: the damage showed at the next sync of the plates.
 *
 * <p>Whole runs of the set the game plays (Rules.before(), cards on), the four first classes together and each alone with
 * three companions, and the Ranger's companies (her key is on in the played set), by the simulated player through the
 * road and the stage player. A listener between the fight and the stage notes every free Strike the rules log and the
 * blow it led to; every one must be found again on the stage, in order, with that blow's number and health bar inside
 * its beat.
 */
class FreeStrikeCueTest {
    static final RulesData D = RulesData.defaults();
    static final Actions A = Actions.defaults();
    static final List<String> FOUR = List.of("coop", "solo", "Tank/Bear+Wolf+Owl", "Warrior/Bear+Wolf+Owl", "Mage/Bear+Wolf+Owl",
            "Healer/Bear+Wolf+Owl", "Tank+Warrior/Bear+Owl", "Warrior+Mage+Healer/Bear");
    static final List<String> HERS = List.of("Ranger/Bear+Wolf+Owl", "Ranger/Wolf+Wolf+Owl", "Tank+Warrior+Ranger+Healer");

    /** A free Strike as the rules told it: who, which card, and the blow it led to (target, number, health left). */
    static final class Free {
        Unit striker, target;
        String card, skill;
        boolean miss, told;
        int damage = -1, hpAfter;
    }

    /** What whole runs gave: the free Strikes logged, and every segment the stage made of them. */
    static final class Played {
        final List<Free> logged = new ArrayList<>();
        final List<Segment> segments = new ArrayList<>();
    }

    /** The stage player behind a listener that notes each free Strike and the first blow of its striker after it. */
    static FightLog noting(StagePlayer stage, Played out) {
        Free[] open = {null};
        return (FightLog) Proxy.newProxyInstance(FightLog.class.getClassLoader(), new Class<?>[]{FightLog.class}, (proxy, m, args) -> {
            String n = m.getName();
            if (n.equals("freeStrike")) {
                Free f = new Free();
                f.striker = (Unit) args[0];
                f.card = args.length > 1 ? (String) args[1] : null;
                out.logged.add(f);
                open[0] = f;
            } else if (open[0] != null && (n.equals("hit") || n.equals("miss")) && args[0] instanceof Roll r && r.free
                    && r.actor == open[0].striker) {
                Free f = open[0];
                Roll.Reading rd = (Roll.Reading) args[1];
                f.target = rd.target;
                f.skill = r.skill.name;
                f.miss = n.equals("miss");
                f.damage = f.miss ? 0 : (Integer) args[2];
                f.hpAfter = rd.target.hp;
                open[0] = null;
            }
            try {
                return m.invoke(stage, args);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        });
    }

    static Played runs(Rules k, List<String> kinds, long... seeds) {
        Played out = new Played();
        for (String kind : kinds) {
            for (long seed : seeds) {
                Road road = new Road(new Run(k, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2));
                SimPlayer sim = new SimPlayer(k, D);
                int steps = 0;
                while (road.step() != Road.Step.OVER && ++steps < 4000) {
                    if (road.step() != Road.Step.FIGHT) {
                        SaveScenes.step(road, sim);
                        continue;
                    }
                    StagePlayer stage = new StagePlayer(k, A, null);
                    Fight f = road.enter(noting(stage, out));
                    stage.watch(f.party, f.foes);
                    while (true) {
                        Unit u = f.advance();
                        out.segments.add(stage.take());
                        if (u == null) break;
                        Plays.answer(f, sim, u);
                    }
                    road.done(f);
                }
            }
        }
        return out;
    }

    static List<Cue> in(Segment seg, Beat b) {
        List<Cue> out = new ArrayList<>();
        for (Cue c : seg.cues) if (c.at >= b.start && c.at < b.end()) out.add(c);
        return out;
    }

    /** Every free Strike logged is played, in order, each in a beat of its own with its blow inside it. */
    static int check(Rules k, Played p, String what) {
        List<Segment> segOf = new ArrayList<>();
        List<Beat> beats = new ArrayList<>();
        for (Segment seg : p.segments) {
            for (Beat b : seg.beats) {
                if (!b.name.startsWith(StagePlayer.FREE_STRIKE + ": ")) continue;
                beats.add(b);
                segOf.add(seg);
            }
        }
        assertEquals(p.logged.size(), beats.size(), what + ": free Strikes logged by the rules against those the stage played");
        for (int i = 0; i < beats.size(); i++) {
            Free f = p.logged.get(i);
            Beat b = beats.get(i);
            String at = what + ", free Strike " + (i + 1) + " (" + b + ")";
            assertNotNull(f.target, at + ": the rules logged no blow after it");
            assertNotNull(f.card, at + ": the log does not say which card queued it");
            assertEquals(f.striker, b.unit, at + ": who struck");
            assertEquals(f.skill, b.move, at + ": the striker's own Strike");
            assertEquals(StagePlayer.FREE_STRIKE + ": " + f.striker.name, b.name, at);
            boolean roll = false, number = false, bar = f.miss, said = false, travel = false, away = false;
            Actions.Plan plan = A.plan(k, f.striker, skill(f.striker, f.skill), false, 1.0);
            for (Cue c : in(segOf.get(i), b)) {
                roll |= c.kind == Cue.Kind.PANEL && c.what.equals("roll") && c.unit == f.striker && c.word != null;
                away |= c.at == b.start && c.kind == Cue.Kind.PANEL && c.what.equals("skillbar-away") && c.unit == f.striker;
                if (c.unit == f.target && c.kind == Cue.Kind.NUMBER) {
                    if (f.miss) number |= c.what.equals("miss");
                    else number |= List.of("damage", "crit", "graze").contains(c.what) && (int) c.to == f.damage;
                }
                if (!f.miss && c.unit == f.target && c.kind == Cue.Kind.PLATE && c.what.equals("hp") && (int) c.to == f.hpAfter) bar = true;
                said |= c.kind == Cue.Kind.NUMBER && c.what.equals("word") && c.unit == f.striker
                        && (f.striker.name + "'s " + f.card).equals(c.word);
                if (plan.reach.equals("dash")) travel |= c.kind == Cue.Kind.MOVE && c.what.equals("dash") && c.unit == f.striker;
                else travel |= c.kind == Cue.Kind.EFFECT && c.what.equals("travel") && c.unit == f.striker;
            }
            assertTrue(roll, at + ": the die is not shown");
            // BarTest's rule 5: in the striker's own turn, it clears the screen as any move of the party does (no exemption)
            if (f.striker.side == Unit.PARTY) assertTrue(away, at + ": the skill bar stays up");
            assertTrue(number, at + ": " + (f.miss ? "the miss" : "the " + f.damage) + " on " + f.target.name + " is not shown inside it");
            assertTrue(bar, at + ": " + f.target.name + "'s bar does not fall to " + f.hpAfter + " inside it");
            assertTrue(said, at + ": \"" + f.striker.name + "'s " + f.card + "\" is not said over the striker");
            assertTrue(travel, at + ": it does not go by the striker's own Strike plan (" + plan.reach + ")");
            f.told = true;
        }
        return beats.size();
    }

    static Skill skill(Unit u, String name) {
        return name.equals(D.strike().name) ? D.strike() : D.skill(name);
    }

    /**
     * Reaping Arc is a knot of two other Warrior cards, so few runs see it: seeds are played in order, every party of
     * FOUR on each, until WANT free Strikes were logged (or the seeds run out, which fails).
     */
    static final int WANT = 12, SEEDS = 80;

    @Test
    void everyFreeStrikeOfTheFourClassesIsPlayedAsAnActionOfItsOwn() {
        Played p = new Played();
        long seed = 0;
        while (p.logged.size() < WANT && seed < SEEDS) {
            Played one = runs(Rules.before(), FOUR, ++seed);
            p.logged.addAll(one.logged);
            p.segments.addAll(one.segments);
        }
        int n = check(Rules.before(), p, "the four classes");
        assertTrue(n >= WANT, "only " + n + " free Strikes in seeds 1 to " + seed + ": too few were checked");
        System.out.println("FreeStrikeCueTest: the four classes, seeds 1 to " + seed + ", " + n + " free Strikes logged and played");
    }

    @Test
    void theRangersCompaniesToo() {
        Played p = runs(Rules.before(), HERS, 1, 2);
        int n = check(Rules.before(), p, "the Ranger's companies");
        System.out.println("FreeStrikeCueTest: the Ranger's companies, " + n + " free Strikes logged and played");
    }
}
