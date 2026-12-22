package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Fight;
import dev.fragment.rpg.rules.FightLog;
import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.Skill;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.rules.sim.SimPlayer;
import dev.fragment.rpg.stage.Actions;
import dev.fragment.rpg.stage.Beat;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Plays;
import dev.fragment.rpg.stage.Road;
import dev.fragment.rpg.stage.Segment;
import dev.fragment.rpg.stage.StagePlayer;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/**
 * The Skald on the stage (R6), with SKALD on in the test's own copy of the played set: whole runs of hers (each of the
 * four companies alone, and Tank+Warrior+Skald+Healer in the Mage's seat) played by the simulated player through the road
 * and the stage player, as the world plays them (RangerPlayTest is the pattern). Nothing throws; none of her moves runs;
 * every clip and effect role she is given is one the four classes' runs already use; each of her moves is played; every
 * Refrain the rules roll is told on the stage with its two dice (the first die, "Refrain" over her, the second die, the
 * blow read on the die that stands); every Encore is told as a quick power; her pool's word moves on her plate.
 */
class SkaldPlayTest {
    static final RulesData D = RulesData.defaults();
    static final Actions A = Actions.defaults();
    static final List<String> HERS = List.of("Skald/Bear+Wolf+Owl", "Skald/Wolf+Wolf+Owl", "Skald/Bear+Wolf+Wolf", "Skald/Bear+Bear+Owl",
            "Tank+Warrior+Skald+Healer");

    static Rules on() {
        Rules k = Rules.before().copy();
        k.set("SKALD", 1);
        return k;
    }

    /** What the rules logged of hers, with the index of the segment it was told in. */
    record Logged(String what, int die, boolean stands, int seg) { }

    static final class Played {
        final List<Segment> segs = new ArrayList<>();
        final List<Logged> logged = new ArrayList<>();
        int runs, fights;
    }

    /** Whole runs of these parties through the road and the stage player; the stage is listened to through a proxy that notes her events. */
    static Played runs(Rules k, List<String> kinds, long... seeds) {
        Played out = new Played();
        for (String kind : kinds) {
            for (long seed : seeds) {
                Run r = new Run(k, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
                SimPlayer sim = new SimPlayer(k, D);
                Road road = new Road(r);
                out.runs++;
                while (road.step() != Road.Step.OVER) {
                    switch (road.step()) {
                        case DOORS -> {
                            Run.Door[] two = road.doors();
                            road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1);
                        }
                        case FIGHT -> {
                            StagePlayer stage = new StagePlayer(k, A, null);
                            FightLog log = (FightLog) Proxy.newProxyInstance(FightLog.class.getClassLoader(), new Class<?>[]{FightLog.class},
                                    (proxy, m, args) -> {
                                        switch (m.getName()) {
                                            case "refrainAgain" -> out.logged.add(new Logged("refrain", (Integer) args[1], (Boolean) args[2], out.segs.size()));
                                            case "verses" -> out.logged.add(new Logged((String) args[1], 0, false, out.segs.size()));
                                            case "verseFed" -> out.logged.add(new Logged("fed", 0, false, out.segs.size()));
                                            default -> { }
                                        }
                                        try {
                                            return m.invoke(stage, args);
                                        } catch (InvocationTargetException e) {
                                            throw e.getCause();
                                        }
                                    });
                            Fight f = road.enter(log);
                            stage.watch(f.party, f.foes);
                            out.fights++;
                            while (true) {
                                Unit u = f.advance();
                                out.segs.add(stage.take());
                                if (u == null) break;
                                Plays.answer(f, sim, u);
                            }
                            road.done(f);
                        }
                        case REST -> {
                            Run.Rest rest = sim.rest(r);
                            road.pick(rest == Run.Rest.CAMP ? 0 : rest == Run.Rest.BREATHER ? 1 : 2);
                        }
                        case DRINKS -> {
                            sim.drinks(r);
                            road.pick(road.choices().size() - 1);
                        }
                        case STYLE -> {
                            Run.Offer o = r.offer();
                            road.pick(o.styles().indexOf(sim.style(r, o)));
                        }
                        case LEARN -> {
                            Run.Learn l = r.learning();
                            road.pick(l.options().indexOf(sim.leave(r, l)));
                        }
                        case CARDS -> road.pick(sim.card(r, r.cardOffer()));
                        case EVOLVE -> road.pick(sim.evolve(r, r.evolution()) ? 0 : 1);
                        default -> { }
                    }
                }
            }
        }
        return out;
    }

    static boolean skald(Unit u) {
        return u != null && u.name.equals("Skald");
    }

    static List<Cue> in(Segment seg, Beat b) {
        List<Cue> out = new ArrayList<>();
        for (Cue c : seg.cues) if (c.at >= b.start && c.at < b.end()) out.add(c);
        return out;
    }

    static boolean word(Cue c, Unit who, String w) {
        return c.kind == Cue.Kind.NUMBER && c.what.equals("word") && c.unit == who && w.equals(c.word);
    }

    @Test
    void herWholeRunsPlayOnTheStageAsTheOthersDo() {
        Played hers = runs(on(), HERS, 1, 2);
        Played four = runs(Rules.before(), List.of("coop", "solo"), 1, 2);
        Set<String> knownClips = new TreeSet<>(), knownEffects = new TreeSet<>();
        for (Segment seg : four.segs) {
            for (Cue c : seg.cues) {
                if (c.unit == null || c.unit.side != Unit.PARTY || !c.unit.hero) continue;
                if (c.kind == Cue.Kind.CLIP) knownClips.add(c.what);
                if (c.kind == Cue.Kind.EFFECT) knownEffects.add(c.what);
            }
        }
        Map<String, Integer> moves = new TreeMap<>();
        Set<String> herClips = new TreeSet<>(), said = new TreeSet<>();
        int beats = 0, versesOn = 0, tempoOn = 0, tempoOff = 0, anthemOn = 0, anthemOff = 0;
        for (Segment seg : hers.segs) {
            for (Beat b : seg.beats) {
                if (!skald(b.unit) || b.move == null) continue;
                beats++;
                moves.merge(b.move, 1, Integer::sum);
                for (Cue c : in(seg, b)) {
                    if (!skald(c.unit)) continue;
                    assertFalse(c.kind == Cue.Kind.MOVE && c.what.equals("dash"), "her " + b.move + " runs to its target: " + b);
                    if (c.kind == Cue.Kind.CLIP) herClips.add(c.what);
                    if (c.kind == Cue.Kind.EFFECT) assertTrue(knownEffects.contains(c.what), "her " + b.move + ": the effect role " + c.what);
                }
            }
            for (Cue c : seg.cues) {
                if (c.kind == Cue.Kind.NUMBER && c.what.equals("word") && skald(c.unit)) said.add(c.word);
                if (c.kind != Cue.Kind.PLATE || c.text == null) continue;
                if (c.what.equals("keyword-on") && c.text.startsWith("verses ")) {
                    assertTrue(skald(c.unit), "a pool's word on " + c.unit.name);
                    versesOn++;
                }
                if (c.text.equals("tempo")) {
                    if (c.what.equals("keyword-on")) tempoOn++;
                    else tempoOff++;
                }
                if (c.text.equals("anthem")) {
                    if (c.what.equals("keyword-on")) anthemOn++;
                    else anthemOff++;
                }
            }
        }
        assertTrue(knownClips.containsAll(herClips), "her clips " + herClips + " beside the four classes' " + knownClips);
        for (String m : List.of("Strike", "Jeer", "War Chant", "Rousing Air", "Tempo", "Dirge", "Anthem")) {
            assertTrue(moves.containsKey(m), m + " was never played in her runs: " + moves);
        }
        assertTrue(versesOn > 100 && tempoOn > 0 && tempoOff > 0 && anthemOn > 0 && anthemOff > 0,
                "her words: Verses " + versesOn + ", tempo " + tempoOn + "/" + tempoOff + ", anthem " + anthemOn + "/" + anthemOff);

        // every Refrain the rules rolled: its move's beat shows the first die, then "Refrain" over her with the second die,
        // and the blow's words read the die that stands
        int refrains = 0, stood = 0, twoDice = 0, encores = 0, encoreBeats = 0;
        for (int i = 0; i < hers.logged.size(); i++) {
            Logged l = hers.logged.get(i);
            if (l.what().equals("Encore")) encores++;
            if (!l.what().equals("refrain")) continue;
            refrains++;
            if (l.stands()) stood++;
        }
        for (Segment seg : hers.segs) {
            for (Beat b : seg.beats) {
                if (b.name.startsWith("Encore: Skald")) encoreBeats++;
                List<Cue> cs = in(seg, b);
                List<Cue> rolls = new ArrayList<>();
                for (Cue c : cs) if (c.kind == Cue.Kind.PANEL && c.what.equals("roll")) rolls.add(c);
                if (rolls.size() < 2) continue;
                assertEquals(2, rolls.size(), b + ": a roll shown more than twice");
                Cue first = rolls.get(0), second = rolls.get(1);
                assertTrue(second.word.startsWith("Refrain "), b + ": the second die is the Refrain's: " + second.word);
                assertTrue(second.at > first.at, b + ": the Refrain's die after the first");
                Unit singer = null;
                for (Cue c : cs) if (c.kind == Cue.Kind.NUMBER && c.what.equals("word") && "Refrain".equals(c.word) && c.at == second.at) singer = c.unit;
                assertNotNull(singer, b + ": \"Refrain\" is not said as the second die shows");
                assertTrue(skald(singer), b + ": \"Refrain\" over " + singer.name);
                boolean pool = false;
                for (Cue c : cs) pool |= c.kind == Cue.Kind.PLATE && c.unit == singer && c.at == second.at && c.text != null && c.text.startsWith("verses ");
                for (Cue c : cs) pool |= c.kind == Cue.Kind.PLATE && c.unit == singer && c.at == second.at && c.what.equals("keyword-off");
                assertTrue(pool, b + ": her pool does not move as the Verse is spent");
                int die = Integer.parseInt(second.word.substring("Refrain ".length()).split(" ")[0]);
                for (Cue c : cs) {          // the blow reads one die: the first's or the Refrain's, never before the second shows
                    if (c.kind != Cue.Kind.NUMBER || c.word == null || c.unit == null || c.unit.side == Unit.PARTY) continue;
                    if (!List.of("damage", "crit", "graze", "miss").contains(c.what)) continue;
                    assertTrue(c.at > second.at, b + ": the blow lands before the Refrain's die: " + c);
                }
                if (twoDice == 0 && System.getProperty("skald.dump") != null) {      // a debug aid: the first Refrain's beat
                    System.out.println("  beat " + b);
                    for (Cue c : cs) System.out.println("    " + c + (c.word != null ? " '" + c.word + "'" : ""));
                }
                twoDice++;
                assertTrue(die >= 1 && die <= 20, second.word);
            }
        }
        assertTrue(refrains > 50, "only " + refrains + " Refrains in her runs");
        assertEquals(refrains, twoDice, "every Refrain the rules rolled is told with its two dice");
        assertEquals(encores, encoreBeats, "every Encore is told as a quick power");
        assertTrue(encores > 0, "no Encore was taken in her runs");
        assertTrue(said.contains("Refrain") && said.contains("Encore"), "said over her: " + said);
        System.out.println("SkaldPlayTest: " + hers.runs + " runs (" + hers.fights + " fights), " + beats + " of her moves " + moves
                + "; Refrains " + refrains + " (the second die stood " + stood + "), told with two dice " + twoDice + "; Encores " + encores
                + "; her pool's word on " + versesOn + ", tempo on/off " + tempoOn + "/" + tempoOff + ", anthem on/off " + anthemOn + "/" + anthemOff
                + "; said over her: " + said);
    }

    @Test
    void noneOfHerMovesRunsAndEachPlanIsASpellASongOrAnArea() {
        Rules k = on();
        Unit sk = Unit.hero(k, D.hero("Skald"), 15);
        List<Skill> all = new ArrayList<>();
        for (dev.fragment.rpg.rules.UnitDef.Learn l : sk.def.kit) all.add(l.skill);
        if (!all.contains(D.strike())) all.add(0, D.strike());
        all.add(sk.sig);
        for (Skill s : all) {
            Actions.Plan p = A.plan(k, sk, s, false, 1.0);
            String want = switch (s.name) {
                case "Strike", "Jeer", "Tempo" -> "shot";
                case "Dirge" -> "ground";
                default -> "none";
            };
            assertEquals(want, p.reach, s.name);
            if (s == sk.sig) assertTrue(p.title, "Anthem has its title");
        }
        assertEquals(7, all.size(), "her Strike, her five skills and her Signature, Anthem: " + all);
        assertEquals("arcane", A.plan(k, sk, D.strike(), false, 1.0).element, "her Strike is a spell, the Mage's bolt");
        assertEquals(1640, A.plan(k, sk, D.strike(), false, 1.0).length(), "as the Mage's");
        assertEquals("dash", A.plan(k, Unit.hero(k, D.hero("Warrior"), 15), D.strike(), false, 1.0).reach, "the Warrior's Strike still runs");
        // with her key off, the Mage's Strike is a bolt and the Tank's runs, as before (the rules' Dice.bolt is the same test)
        assertEquals("shot", A.plan(Rules.before(), Unit.hero(Rules.before(), D.hero("Mage"), 5), D.strike(), false, 1.0).reach);
        assertEquals("dash", A.plan(Rules.before(), Unit.hero(Rules.before(), D.hero("Tank"), 5), D.strike(), false, 1.0).reach);
    }

    /** She stands as the first four classes' stand-in: no model of hers exists, and no new name is used. */
    @Test
    void sheStandsAsTheStandIn() {
        Look look = Look.load();
        assertEquals(look.standIn(), look.standIn("Skald"));
        assertEquals(look.standInLook().clips(), look.standInLook("Skald").clips());
        assertEquals("Rpg_Prop_Arcane_Hit", look.lands("Skald", "Strike"), "her Strike lands as the Mage's");
    }
}
