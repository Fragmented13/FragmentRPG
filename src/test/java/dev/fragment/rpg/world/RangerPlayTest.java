package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Dice;
import dev.fragment.rpg.rules.Fight;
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

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/**
 * The Ranger on the stage (R3), with RANGER on in the test's own copy of the played set: whole runs of hers (each of the
 * four companies alone, and Tank+Warrior+Ranger+Healer) played by the simulated player through the road and the stage
 * player, as the world plays them. Nothing throws; none of her moves runs; every clip, effect and landing she is given
 * is one the four classes' runs already use or one the look data names; Piercing Shot is one flight that hits two;
 * Follow Shot, Kill Draw, Steady and Quarry are told.
 */
class RangerPlayTest {
    static final RulesData D = RulesData.defaults();
    static final Actions A = Actions.defaults();
    static final Look LOOK = Look.load();
    static final List<String> HERS = List.of("Ranger/Bear+Wolf+Owl", "Ranger/Wolf+Wolf+Owl", "Ranger/Bear+Wolf+Wolf", "Ranger/Bear+Bear+Owl",
            "Tank+Warrior+Ranger+Healer");

    static Rules on() {
        Rules k = Rules.before().copy();
        k.set("RANGER", 1);
        return k;
    }

    /** Every segment of whole runs of these parties, on these seeds, through the road and the stage player. */
    static List<Segment> runs(Rules k, List<String> kinds, long... seeds) {
        List<Segment> out = new ArrayList<>();
        for (String kind : kinds) {
            for (long seed : seeds) {
                Run r = new Run(k, D, Parties.heroes(D, kind), Parties.allies(D, kind), new Rng(seed), 2);
                SimPlayer sim = new SimPlayer(k, D);
                Road road = new Road(r);
                while (road.step() != Road.Step.OVER) {
                    switch (road.step()) {
                        case DOORS -> {
                            Run.Door[] two = road.doors();
                            road.pick(two == null || sim.door(r, two[0], two[1]) == two[0] ? 0 : 1);
                        }
                        case FIGHT -> {
                            StagePlayer stage = new StagePlayer(k, A, null);
                            Fight f = road.enter(stage);
                            stage.watch(f.party, f.foes);
                            while (true) {
                                Unit u = f.advance();
                                out.add(stage.take());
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

    static boolean ranger(Unit u) {
        return u != null && u.name.equals("Ranger");
    }

    static List<Cue> in(Segment seg, Beat b) {
        List<Cue> out = new ArrayList<>();
        for (Cue c : seg.cues) if (c.at >= b.start && c.at < b.end()) out.add(c);
        return out;
    }

    @Test
    void herWholeRunsPlayOnTheStageAsTheOthersDo() {
        List<Segment> hers = runs(on(), HERS, 1, 2);
        List<Segment> four = runs(Rules.before(), List.of("coop", "solo"), 1, 2);
        Set<String> knownClips = new TreeSet<>(), knownEffects = new TreeSet<>();
        for (Segment seg : four) {
            for (Cue c : seg.cues) {
                if (c.unit == null || c.unit.side != Unit.PARTY || !c.unit.hero) continue;
                if (c.kind == Cue.Kind.CLIP) knownClips.add(c.what);
                if (c.kind == Cue.Kind.EFFECT) knownEffects.add(c.what);
            }
        }
        Set<String> moves = new TreeSet<>(), herClips = new TreeSet<>(), said = new TreeSet<>();
        int piercing = 0, follow = 0, killDraw = 0, quarryOn = 0, quarryOff = 0, steady = 0, beats = 0;
        for (Segment seg : hers) {
            for (Beat b : seg.beats) {
                if (!ranger(b.unit) || b.move == null) continue;
                beats++;
                moves.add(b.move);
                List<Cue> cs = in(seg, b);
                for (Cue c : cs) {
                    if (!ranger(c.unit)) continue;
                    assertFalse(c.kind == Cue.Kind.MOVE && c.what.equals("dash"), "her " + b.move + " runs to its target: " + b);
                    if (c.kind == Cue.Kind.CLIP) herClips.add(c.what);
                    if (c.kind == Cue.Kind.EFFECT) assertTrue(knownEffects.contains(c.what), "her " + b.move + ": the effect role " + c.what);
                    if (c.kind == Cue.Kind.EFFECT && c.what.equals("travel") && c.other != null) {
                        assertEquals("plain", c.text, b.move + " flies as the plain element");
                        assertEquals("Arrow_Crude", LOOK.flight("plain"), "the plain element flies the game's arrow");
                    }
                }
                if (b.move.equals("Piercing Shot")) {
                    Set<Unit> struck = new java.util.HashSet<>();
                    int flights = 0;
                    Unit flewTo = null;
                    for (Cue c : cs) {
                        if (c.kind == Cue.Kind.NUMBER && List.of("damage", "crit", "graze", "miss").contains(c.what)) struck.add(c.unit);
                        if (c.kind == Cue.Kind.EFFECT && c.what.equals("travel") && ranger(c.unit)) {
                            flights++;
                            flewTo = c.other;
                        }
                    }
                    assertEquals(1, flights, "one flight: " + b);
                    assertNotNull(flewTo, "at its first target");
                    if (struck.size() == 2) piercing++;
                }
            }
            for (Beat b : seg.beats) if (b.name.startsWith("Follow Shot: Ranger")) follow++;
            for (Cue c : seg.cues) {
                String w = c.word != null ? c.word : c.text;
                if (c.kind == Cue.Kind.NUMBER && c.what.equals("word") && ranger(c.unit)) said.add(w);
                if (c.kind == Cue.Kind.NUMBER && c.what.equals("word") && ranger(c.unit) && "Kill Draw".equals(w)) killDraw++;
                if (c.kind == Cue.Kind.NUMBER && c.what.equals("word") && ranger(c.unit) && "Steady".equals(w)) steady++;
                if (c.kind == Cue.Kind.PLATE && "quarry".equals(c.text) && c.what.equals("keyword-on")) quarryOn++;
                if (c.kind == Cue.Kind.PLATE && "quarry".equals(c.text) && c.what.equals("keyword-off")) quarryOff++;
            }
        }
        assertTrue(knownClips.containsAll(herClips), "her clips " + herClips + " beside the four classes' " + knownClips);
        for (String m : List.of("Strike", "Aimed Shot", "Pinning Shot", "Arrow Rain", "Piercing Shot", "Skyfall")) {
            assertTrue(moves.contains(m), m + " was never played in her runs: " + moves);
        }       // Quarry: the simulated player lets it go at the bar's limit, so it has a fight of its own (quarryIsToldOnAndOff)
        for (String m : List.of("Strike", "Aimed Shot", "Pinning Shot", "Piercing Shot", "Arrow Rain", "Skyfall")) {
            assertEquals("Rpg_Prop_Arrow_Hit", LOOK.lands("Ranger", m), m + " lands as the arrow's hit");
            assertNotNull(Prop.def("Rpg_Prop_Arrow_Hit"), "the arrow's hit is a prop of props.json");
        }
        assertTrue(piercing > 0, "no Piercing Shot struck two");
        assertTrue(follow > 0, "no Follow Shot was told");
        assertTrue(killDraw > 0, "Kill Draw was never said");
        assertTrue(steady > 0, "Steady was never said");
        System.out.println("RangerPlayTest: " + beats + " of her moves, Piercing Shots that struck two " + piercing + ", Follow Shots " + follow
                + ", Kill Draws " + killDraw + ", Steadies " + steady + ", Quarry on " + quarryOn + " / off " + quarryOff + "; said over her: " + said);
    }

    @Test
    void noneOfHerMovesRunsAndEachPlanIsAShotAWardOrAnArea() {
        Rules k = on();
        Unit rg = Unit.hero(k, D.hero("Ranger"), 15);
        List<Skill> all = new ArrayList<>();
        for (dev.fragment.rpg.rules.UnitDef.Learn l : rg.def.kit) all.add(l.skill);
        all.add(rg.sig);
        assertEquals(7, all.size(), "her Strike, her five skills and her Signature, Skyfall: " + all);
        for (Skill s : all) {
            Actions.Plan p = A.plan(k, rg, s, false, 1.0);
            String want = switch (s.name) {
                case "Strike", "Aimed Shot", "Pinning Shot", "Piercing Shot", "Quarry", "Steady" -> "shot";
                default -> "ground";
            };
            assertEquals(want, p.reach, s.name);
            assertFalse(p.reach.equals("dash"), s.name + " runs");
            assertEquals("plain", p.element, s.name);
        }
        assertEquals("dash", A.plan(k, Unit.hero(k, D.hero("Warrior"), 15), D.strike(), false, 1.0).reach, "the Warrior's Strike still runs");
    }

    @Test
    void sheStandsAsTheArcherAndEveryOtherClassAsTheStandIn() {
        assertEquals("Skeleton_Archer", LOOK.standIn("Ranger"));
        assertEquals("Skeleton_Archer", LOOK.unit("Skeleton Archer").role(), "his role is the one the enemies already use");
        assertEquals(LOOK.standIn(), LOOK.standIn("Tank"));
        assertEquals(LOOK.standIn(), LOOK.standInLook().role());
        assertEquals("Skeleton_Archer", LOOK.standInLook("Ranger").role());
        assertEquals(LOOK.standInLook().clips(), LOOK.standInLook("Ranger").clips(), "the stand-in's clips, box and sounds, as before");
    }

    /** Quarry in a fight of its own: thrown at the enemy as a ward is (no run), its word on that plate, then off when it ends. */
    @Test
    void quarryIsToldOnAndOff() {
        Rules k = on();
        dev.fragment.rpg.rules.Stage st = Run.plan(k).get(13);
        Rng rng = new Rng(5);
        List<Unit> party = Run.party(k, Parties.heroes(D, "Ranger/Bear+Wolf+Owl"), Parties.allies(D, "Ranger/Bear+Wolf+Owl"), st.level);
        Unit rg = party.get(0);
        Skill quarry = D.skill("Quarry");
        if (!rg.kit.contains(quarry)) {         // she may have let it go at the bar's limit: carry it for this fight
            List<Skill> kit = new ArrayList<>(rg.kit);
            kit.add(quarry);
            rg.kit = kit;
        }
        StagePlayer stage = new StagePlayer(k, A, null);
        Fight f = new Fight(k, D, party, Run.encounter(k, D, st, rng, 1), rng, new dev.fragment.rpg.rules.Supplies(2), stage);
        stage.watch(f.party, f.foes);
        SimPlayer sim = new SimPlayer(k, D);
        List<Cue> all = new ArrayList<>();
        boolean thrown = false;
        Unit marked = null;
        while (true) {
            Unit u = f.advance();
            Segment seg = stage.take();
            all.addAll(seg.cues);
            for (Cue c : seg.cues) assertFalse(ranger(c.unit) && c.kind == Cue.Kind.MOVE && c.what.equals("dash"), "Quarry runs");
            if (u == null) break;
            if (!thrown && u == rg && f.asks() == Fight.Ask.ORDER && rg.mana >= quarry.cost) {
                marked = Dice.living(f.foes).get(0);
                f.act(dev.fragment.rpg.rules.Order.skill(quarry, marked));
                thrown = true;
                continue;
            }
            Plays.answer(f, sim, u);
        }
        assertTrue(thrown, "she never had the mana for Quarry");
        boolean on = false, off = false, flew = false;
        for (Cue c : all) {
            if (c.kind == Cue.Kind.PLATE && "quarry".equals(c.text) && c.unit == marked) {
                on |= c.what.equals("keyword-on");
                off |= c.what.equals("keyword-off");
            }
            flew |= c.kind == Cue.Kind.EFFECT && c.what.equals("travel") && ranger(c.unit) && c.other == marked;
        }
        assertTrue(on, "Quarry's word goes on " + marked.name + "'s plate");
        assertTrue(off, "and off when the mark ends or it falls");
        assertTrue(flew, "the mark flies at it");
    }
}
