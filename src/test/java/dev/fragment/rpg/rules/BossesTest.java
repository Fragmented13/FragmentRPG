package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.sim.SimPlayer;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Enemies that ask for an answer (the model's B1, ported in B2) on loaded dice, one test a piece as the model's
 * check_d20 has them ("enemies that ask for an answer"): an Omen's pips, its break by pips and by a Stagger, a broken
 * Omen's turn, Earthsplitter on the front rank as one roll, GUARD_SIDE against it, Bloat and Burst, Bloodrage, STAND 16,
 * NUMB_ANY and Rend's weight, the witch's Chant, and the simulated player's three answers. Every key is off by default.
 */
class BossesTest {
    static final RulesData D = RulesData.defaults();
    static final List<String> LINES = new ArrayList<>();

    static Rules with(String... kv) {
        Rules k = Rules.defaults().copy();
        for (String x : kv) k.set(x.substring(0, x.indexOf('=')), Double.parseDouble(x.substring(x.indexOf('=') + 1)));
        return k;
    }

    static Unit hero(Rules k, String n) {
        return Unit.hero(k, D.hero(n), 9);
    }

    /** As the model's foe(name, st1, 4, kind): stage 1, four heroes' worth; the Chieftain a boss, the Brute a mini-boss. */
    static Unit foe(Rules k, String n, Stage st) {
        Rules.EnemyKind kind = n.equals(Unit.CHIEFTAIN) ? k.BOSS : n.equals(Unit.BRUTE) ? k.MINIBOSS : k.NORMAL;
        return Unit.enemy(k, D.enemy(n), st, kind, kind != k.NORMAL, 4);
    }

    static Unit foe(Rules k, String n) {
        return foe(k, n, Run.plan(k).get(0));
    }

    /** A fight of these sides (the model's side(): no flips, no sidesteps, no wild swings); the d20s are loaded after it is made. */
    static Fight side(Rules k, List<Unit> party, List<Unit> foes, int... d20) {
        Loaded dice = new Loaded(1);
        Fight f = new Fight(k, D, party, foes, dice, new Supplies(1), new TextLog(LINES::add));
        dice.d20(d20);
        LINES.clear();
        for (Unit p : party) {
            p.sides = 0;
            p.flips = 0;
        }
        for (Unit e : foes) {
            e.wild = false;
            e.intents.clear();
        }
        return f;
    }

    static boolean said(String what) {
        return LINES.stream().anyMatch(l -> l.contains(what));
    }

    static final String EARTH = "EARTHSPLIT=1";

    /** A Chieftain winding up Earthsplitter with these pips, against these classes at level 9 (the model's chief()). */
    record Chief(Rules k, Fight f, List<Unit> party, Unit z, Intent it) { }

    static Chief chief(Rules k, int pips, List<String> classes, int... d20) {
        List<Unit> party = new ArrayList<>();
        for (String c : classes) party.add(hero(k, c));
        Unit z = foe(k, Unit.CHIEFTAIN);
        Fight f = side(k, party, List.of(z), d20);
        Intent it = Intent.omen(D.skill(Intent.EARTHSPLITTER), null, pips);
        z.intents.add(it);
        return new Chief(k, f, party, z, it);
    }

    @Test
    void everyKeyIsOffInTheModelAndThePlayedSetTurnsOnFive() {
        Rules d = Rules.defaults(), p = Rules.before();
        assertEquals(List.of(0, 0, 0, 0, 0, 0, 11), List.of(d.OMEN, d.BLOAT, d.EARTHSPLIT, d.NUMB_ANY, d.CHIEF_WILD, d.AURA, d.STAND));
        assertFalse(d.omens());
        // since 0.4.0 the played set has the Omen, Bloat at 3, Earthsplitter, the sure Numb and Bloodrage, with an Omen
        // that only grazes a Guard; the witch's told Chant and the Zombie's harder stand stay off
        assertEquals(List.of(1, 3, 1, 1, 2, 0, 11, 1), List.of(p.OMEN, p.BLOAT, p.EARTHSPLIT, p.NUMB_ANY, p.CHIEF_WILD, p.AURA, p.STAND, p.OMEN_GUARD));
        assertTrue(p.omens());
        Skill es = D.skill(Intent.EARTHSPLITTER), b = D.skill(Intent.BURST);
        assertEquals(List.of(true, 1, 3, true, 1, 2), List.of(es.omen, es.wind, es.brace, b.omen, b.wind, b.brace), "B3: Burst's brace is 2");
        assertEquals(Skill.Area.FRONT, es.area);
        assertEquals(Skill.Kind.CHANT, D.skill(Intent.CHANT).kind);
    }

    @Test
    void aHitTakesAPipACritTwoAGrazeNone() {
        int[][] want = {{15, 2}, {20, 1}, {7, 3}};
        for (int[] w : want) {
            Chief c = chief(with(EARTH), 3, List.of("Warrior"), w[0]);
            c.f.attackNow(c.party.get(0), List.of(c.z), D.strike());
            assertEquals(w[1], c.it.pips, "a " + w[0] + ": " + LINES);
        }
    }

    @Test
    void allPipsGoneItBreaksAndOnItsTurnItDoesNothing() {
        Chief c = chief(with(EARTH), 1, List.of("Warrior"), 15);
        c.f.attackNow(c.party.get(0), List.of(c.z), D.strike());
        assertTrue(c.it.broken);
        assertEquals(2, c.z.buffet, "the creature is Buffeted for its next turn");
        assertTrue(LINES.contains("    Trork Chieftain's Earthsplitter is broken"), LINES.toString());
        int hp0 = c.party.get(0).hp;
        LINES.clear();
        c.f.enemyNow(c.z);
        assertEquals("  Trork Chieftain's Earthsplitter breaks: nothing", LINES.get(0));
        assertEquals(hp0, c.party.get(0).hp);
        assertEquals(1, c.f.result.omenPips);
        assertEquals(1, c.f.result.omenFizzles);
    }

    @Test
    void aStaggerLandingOnItBreaksItPipsLeftOrNot() {
        Chief c = chief(with(EARTH), 3, List.of("Tank"), 18);
        c.f.attackNow(c.party.get(0), List.of(c.z), D.skill("Shield Bash"));
        assertTrue(c.z.stag, LINES.toString());
        assertTrue(c.it.broken);
        assertEquals(2, c.it.pips);
        assertEquals(1, c.f.result.omenStaggers);
    }

    @Test
    void earthsplitterLandsOnTheFrontRankAsOneRollNeverAMiss() {
        Chief c = chief(with(EARTH), 3, List.of("Tank", "Warrior", "Mage"), 1);
        c.f.enemyNow(c.z);
        List<String> hits = LINES.stream().filter(l -> l.startsWith("  Trork Chieftain Earthsplitter ")).toList();
        List<String> who = new ArrayList<>(), rolls = new ArrayList<>();
        for (String l : hits) {
            who.add(l.split(" ")[5].replace(":", ""));
            rolls.add(l.split(": rolls ")[1].split(",")[0]);
        }
        assertEquals(List.of("Tank", "Warrior"), who, LINES.toString());
        assertEquals(1, rolls.stream().distinct().count(), "one roll, read by each target");
        assertFalse(said("a miss"), "a natural 1 still grazes: an Omen is a spell");
        assertEquals(1, c.f.result.omenLanded);
    }

    @Test
    void guardSideReadsAnOmensBlowAsAnyBlow() {
        Rules k = with(EARTH, "GUARD_SIDE=1");
        Chief c = chief(k, 3, List.of("Warrior"), 15);
        Unit wr = c.party.get(0);
        wr.guard = true;
        wr.maxHp = 30;
        wr.hp = 30;
        c.f.enemyNow(c.z);
        assertTrue(said("guarded: a graze"), LINES.toString());
        assertEquals(1, c.f.result.omenGuarded);
    }

    @Test
    void bloatMakesBurstHisNextShowingAWholeRoundAhead() {
        Rules k = with("BLOAT=3");
        Unit bru = foe(k, Unit.BRUTE), wr = hero(k, "Warrior"), mg = hero(k, "Mage");
        Fight f = side(k, List.of(wr, mg), List.of(bru), 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15);
        bru.intents.add(new Intent(D.skill("Heavy Swing"), wr));
        f.attackNow(mg, List.of(bru), D.skill("Fireball"));
        f.attackNow(mg, List.of(bru), D.skill("Fireball"));
        assertEquals(0, bru.bloat, "spells add no pip");
        f.attackNow(wr, List.of(bru), D.strike());
        f.attackNow(wr, List.of(bru), D.strike());
        assertEquals(2, bru.bloat, "blade hits add one each");
        f.attackNow(wr, List.of(bru), D.strike());
        assertEquals(List.of("Heavy Swing", 0, true), List.of(bru.intents.get(0).skill.name, bru.bloat, bru.burstDue),
                "B4: at three the move he shows stays, the pips clear, and Burst is due");
        assertNull(Intent.omenOf(bru));
        assertTrue(LINES.contains("    Aberrant Brute bloats: Burst is coming"), LINES.toString());
        f.attackNow(wr, List.of(bru), D.strike());
        assertEquals(0, bru.bloat, "no pip while Burst is due");
        Rng rng = new Rng(5);
        Intent burst = Intent.choose(k, D, bru, bru.opp, bru.team, rng);
        assertEquals(List.of("Burst", 2, 2, 1, false, true), List.of(burst.skill.name, burst.brace, burst.pips, burst.wind, bru.burstDue, burst.winding()),
                "his next showing is Burst, an Omen of wind 1 and brace 2");
        assertEquals(new Rng(5).state(), rng.state(), "with no draw from the dice");
        bru.intents.clear();
        bru.intents.add(burst);
        f.attackNow(wr, List.of(bru), D.strike());
        assertEquals(0, bru.bloat, "no pip while Burst is shown");
        burst.pips = 2;
        LINES.clear();
        f.enemyNow(bru);
        List<String> who = LINES.stream().filter(l -> l.startsWith("  Aberrant Brute Burst ")).map(l -> l.split(" ")[5].replace(":", "")).sorted().toList();
        assertEquals(List.of("Mage", "Warrior"), who, "Burst lands on the whole party: " + LINES);
        bru.hp = bru.maxHp;
        f.attackNow(wr, List.of(bru), D.strike());
        assertEquals(1, bru.bloat, "once it has landed the pips count again");
    }

    @Test
    void burstIsBrokenByTwoHitsOnTheBrute() {
        Rules k = with("BLOAT=3");
        Unit bru = foe(k, Unit.BRUTE), wr = hero(k, "Warrior");
        Fight f = side(k, List.of(wr), List.of(bru), 15, 15);
        bru.burstDue = true;
        Intent burst = Intent.choose(k, D, bru, bru.opp, bru.team, new Rng(5));
        bru.intents.add(burst);
        f.attackNow(wr, List.of(bru), D.strike());
        assertEquals(1, burst.pips, "a hit takes one of its two pips");
        f.attackNow(wr, List.of(bru), D.strike());
        assertTrue(burst.broken, "two break it: " + LINES);
        assertEquals(1, f.result.omenPips);
    }

    @Test
    void anOmenFromTheFrontRankRollsOneDie() {
        Rules k = with("BLOAT=3", EARTH);
        Unit bru = foe(k, Unit.BRUTE), zc = foe(k, Unit.CHIEFTAIN), wr = hero(k, "Warrior");
        side(k, List.of(wr), List.of(bru, zc));
        assertTrue(Dice.inFront(bru));
        assertEquals(List.of(0, 0, -1), List.of(Dice.rolled(k, bru, wr, D.skill(Intent.BURST), false).mode(),
                Dice.rolled(k, zc, wr, D.skill(Intent.EARTHSPLITTER), false).mode(), Dice.rolled(k, bru, wr, D.skill("Shot"), false).mode()),
                "B3: Burst and Earthsplitter roll one die; a Shot from the front still the lower of two");
    }

    @Test
    void bloodrageIsWildOnlyUnderHisEnrageShare() {
        Rules k = with("CHIEF_WILD=2");
        Unit wr = hero(k, "Warrior"), zc = foe(k, Unit.CHIEFTAIN);
        side(k, List.of(wr), List.of(zc));
        Skill crush = D.skill("Crush");
        assertEquals(List.of(0, 0), List.of(Dice.rolled(k, zc, wr, crush, false).mode(), Dice.rolled(k, wr, zc, D.strike(), false).mode()));
        zc.hp = (int) (zc.maxHp * zc.enrage);
        assertEquals(List.of(1, 1), List.of(Dice.rolled(k, zc, wr, crush, false).mode(), Dice.rolled(k, wr, zc, D.strike(), false).mode()),
                "both ways, at his enrage share");
        wr.guard = true;
        assertEquals(0, Dice.rolled(k, zc, wr, crush, false).mode(), "Guard cancels his edge");
        assertEquals(-1, Dice.rolled(Rules.defaults(), zc, wr, crush, false).mode(), "CHIEF_WILD=0 keeps him calm");
    }

    @Test
    void stand16() {
        Rules k = with("STAND=16");
        Unit zb = foe(k, "Zombie");
        assertFalse(Dice.staysDown(k, zb, D.strike(), Dice.HIT, 15));
        assertTrue(Dice.staysDown(k, zb, D.strike(), Dice.HIT, 16));
    }

    @Test
    void numbAnyNumbsOnAnyHitAndRendWeighsTwoOfFour() {
        for (int on = 0; on <= 1; on++) {
            Rules k = with("NUMB_ANY=" + on);
            Unit gh = foe(k, Unit.GHOUL), wr = hero(k, "Warrior");
            Fight f = side(k, List.of(wr), List.of(gh), 10);
            f.attackNow(gh, List.of(wr), D.skill("Rend"));
            assertEquals(on, wr.numb, "a 10, under the Ward: " + LINES);
        }
        assertEquals(0.5, rendShare(with("NUMB_ANY=1")), 0.04);
        assertEquals(1.0 / 3, rendShare(Rules.defaults()), 0.04);
    }

    static double rendShare(Rules k) {
        Unit g = foe(k, Unit.GHOUL), wr = hero(k, "Warrior");
        side(k, List.of(wr), List.of(g));
        int n = 0;
        for (int sd = 0; sd < 2000; sd++) if (Intent.choose(k, D, g, g.opp, List.of(g), new Rng(sd)).skill.rend) n++;
        return n / 2000.0;
    }

    @Test
    void theChantGivesHerSideAD4ForOneRoundAndAStaggerCancelsIt() {
        Rules k = with("AURA=2");
        Stage st12 = Run.plan(k).get(11);
        assertEquals(12, st12.stage);
        Unit wi = foe(k, Unit.WITCH, st12), zo = foe(k, "Zombie"), wr = hero(k, "Warrior");
        Fight f = side(k, List.of(wr), List.of(wi, zo));
        wi.intents.add(new Intent(D.skill(Intent.CHANT), null));
        f.enemyNow(wi);
        assertEquals(List.of(1, true, false, false), List.of(wi.chantLeft, Dice.chanted(zo), Dice.chanted(wi), wi.aura));
        assertEquals(1, Dice.rolled(k, zo, wr, D.skill("Bite"), false).small(), "a d4 on her side's rolls");
        f.upkeepNow(wi);
        assertFalse(Dice.chanted(zo), "for one round");
        wi.intents.clear();
        wi.intents.add(new Intent(D.skill(Intent.CHANT), null));
        wi.stag = true;
        LINES.clear();
        f.enemyNow(wi);
        assertEquals(List.of("  Trork Doctor Witch's Chant is cancelled", 0, false), List.of(LINES.get(0), wi.chantLeft, wi.stag));
        wi.chantLeft = 1;
        wi.hp = 0;
        assertFalse(Dice.chanted(zo), "a fallen witch chants for nobody");
    }

    @Test
    void theChantDrawsItsD4AfterTheChillD4() {
        Rules k = with("AURA=2");
        Unit wi = foe(k, Unit.WITCH, Run.plan(k).get(11)), zo = foe(k, "Zombie"), wr = hero(k, "Warrior");
        Loaded dice = new Loaded(1);
        Fight f = new Fight(k, D, List.of(wr), List.of(wi, zo), dice, new Supplies(1), new TextLog(LINES::add));
        for (Unit e : List.of(wi, zo)) e.wild = false;
        wr.sides = 0;
        wi.chantLeft = 1;
        zo.chill = 1;
        dice.d20(10).d4(4, 1);          // the Chill's d4 (4 off), then the chant's (1 on)
        LINES.clear();
        f.attackNow(zo, List.of(wr), D.skill("Bite"));
        assertTrue(LINES.get(0).startsWith("  Zombie Bite Warrior: rolls 10 -3,"), LINES.toString());
        assertEquals(2, Dice.rolled(k, zo, wr, D.skill("Bite"), false).small(), "with a Chill: a d4 on and a d4 off");
        wr.buffet = 1;
        assertEquals(4, Dice.rolled(k, zo, wr, D.skill("Bite"), false).small(), "with a Buffet too: two on and one off");
        zo.chill = 0;
        assertEquals(3, Dice.rolled(k, zo, wr, D.skill("Bite"), false).small(), "a Buffet's and a chant's d4 on");
    }

    // ---- the simulated player's answer

    @Test
    void firstAStaggerItCanPayForOnTheWindingCreature() {
        Chief c = chief(with(EARTH), 3, List.of("Warrior"));
        Unit wr = c.party.get(0);
        wr.mana = 40.0;
        SimPlayer.Choice ch = new SimPlayer(c.k, D).choose(c.f, wr);
        assertEquals("Shatter", ch.order.skill.name);
        assertSame(c.z, ch.order.target);
    }

    @Test
    void secondABlowWhenThePipsLeftCanBeTakenBeforeItLands() {
        Chief c = chief(with(EARTH), 1, List.of("Warrior", "Warrior", "Warrior"));
        int[] o = {10, 9, 8};
        for (int i = 0; i < 3; i++) {
            c.party.get(i).mana = 0.0;
            c.party.get(i).order = o[i];
        }
        c.z.order = 1;
        SimPlayer.Choice ch = new SimPlayer(c.k, D).choose(c.f, c.party.get(0));
        assertEquals(Order.Kind.SKILL, ch.order.kind);
        assertSame(c.z, ch.order.target);
    }

    @Test
    void noForcedGuardTheOrdinaryChoiceGuardsWhenTheGrazeSavesHim() {
        Chief c = chief(with(EARTH), 3, List.of("Warrior"));
        Unit wr = c.party.get(0);
        wr.mana = 0.0;
        wr.hp = 40;
        SimPlayer.Choice ch = new SimPlayer(c.k, D).choose(c.f, wr);
        assertEquals(Order.Kind.SKILL, ch.order.kind, "B4: at 40 health no Guard is forced on him");
        wr.hp = 25;
        double full = Dice.expect(c.k, c.z, wr, D.skill(Intent.EARTHSPLITTER), false), guarded = Dice.expect(c.k, c.z, wr, D.skill(Intent.EARTHSPLITTER), true);
        assertTrue(full >= wr.hp && guarded < wr.hp, full + " " + guarded);
        ch = new SimPlayer(c.k, D).choose(c.f, wr);
        assertEquals(Order.Kind.GUARD, ch.order.kind, "the Omen would put him down and its graze leaves him standing: he Guards");
    }

    @Test
    void anOmenOnlyGrazesAMemberWhoGuards() {
        for (int face : new int[]{15, 20}) {
            for (int og = 1; og >= 0; og--) {
                Rules k = with(EARTH, "OMEN_GUARD=" + og);
                Chief c = chief(k, 3, List.of("Warrior"), face, face);
                Unit wr = c.party.get(0);
                wr.guard = true;
                wr.maxHp = 400;
                wr.hp = 400;
                c.f.enemyNow(c.z);
                String got = LINES.stream().filter(l -> l.startsWith("  Trork Chieftain Earthsplitter Warrior")).findFirst().orElseThrow();
                int graze = Math.max(1, Stats.round(Dice.damage(k, c.z, wr, D.skill(Intent.EARTHSPLITTER)) * k.GRAZE_DMG));
                if (og == 1) {
                    assertTrue(got.endsWith("guarded: a graze for " + graze + " (" + wr.hp + " left)"), got);
                    assertFalse(wr.guardSided, "his Guard's own sidestep is unspent");
                    assertEquals(1, c.f.result.omenGuarded);
                } else {
                    assertTrue(got.contains(face == 20 ? ": crit for" : ": hit for"), "OMEN_GUARD=0: as any blow (B3): " + got);
                }
            }
        }
    }

    @Test
    void expectForAnOmenOnAGuardIsItsGrazeSummedOverTheFaces() {
        Chief c = chief(with(EARTH), 3, List.of("Warrior"));
        Unit wr = c.party.get(0);
        wr.guard = true;
        Skill es = D.skill(Intent.EARTHSPLITTER);
        Dice.Terms t = Dice.rolled(c.k, c.z, wr, es, false);
        double tot = 0, n = 0;
        for (int a = 1; a <= 20; a++) {
            for (int b = 1; b <= (t.mode() == 0 ? 1 : 20); b++) {
                int kept = t.mode() == 0 ? a : t.mode() > 0 ? Math.max(a, b) : Math.min(a, b);
                int deg = Dice.degree(c.k, kept, kept, t.need() + t.off(), t.spell(), Dice.critFrom(c.k, c.z, wr));
                tot += deg > Dice.MISS ? Dice.damage(c.k, c.z, wr, es) * c.k.GRAZE_DMG : 0.0;
                n++;
            }
        }
        assertEquals(tot / n, Dice.expect(c.k, c.z, wr, es, false), 1e-9);
    }

    @Test
    void theAnswerNeverOutranksSavingAMember() {
        Chief c = chief(with(EARTH), 1, List.of("Warrior", "Healer"));
        Unit wr = c.party.get(0), hl = c.party.get(1);
        wr.order = 9;
        hl.order = 10;
        c.z.order = 1;
        hl.mana = 40.0;
        wr.mana = 0.0;
        wr.hp = 5;
        SimPlayer.Choice ch = new SimPlayer(c.k, D).choose(c.f, hl);
        assertEquals(List.of(Skill.Kind.SHIELD, wr), List.of(ch.order.skill.kind, ch.order.target), "a shield on the Warrior about to fall");
        wr.shield = 1.0;
        ch = new SimPlayer(c.k, D).choose(c.f, hl);
        assertEquals(List.of(Skill.Kind.HEAL, wr), List.of(ch.order.skill.kind, ch.order.target), "with one on him already, she mends him");
        wr.hp = wr.maxHp;
        wr.shield = 0.0;
        ch = new SimPlayer(c.k, D).choose(c.f, hl);
        assertSame(c.z, ch.order.target, "with nobody to save, she answers the Omen");
    }

    @Test
    void aBrokenOmenIsNoThreatToTheSimulatedPlayer() {
        Chief c = chief(with(EARTH), 3, List.of("Warrior"));
        assertEquals(List.of(c.it), Intent.live(c.z));
        c.it.broken = true;
        assertEquals(List.of(), Intent.live(c.z));
        assertEquals(null, Intent.omenOf(c.z));
    }
}
