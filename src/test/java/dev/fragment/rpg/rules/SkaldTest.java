package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.sim.SimPlayer;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * The Skald (S2) on loaded dice, as the model's check_d20 has her (S1): her key, her numbers, Refrain (1 and 4 short,
 * 5 short, a hit, no Verse, never a crit, once a roll, the rider, the draw's place), the pool, War Chant, Anthem, Encore,
 * Tempo, and the simulated player's readings. She stands in the back rank behind a Tank at level 9. These play S1's rules
 * (the model's SET=skald1: REFRAIN 1, VERSE_ON_HIT 0, CHANT_VERSES 2, SKALD_SPELL 0); the tests after them, S3's second
 * rule under the defaults (REFRAIN 2): a Verse rolls a failed party roll again, one test a rule.
 */
class SkaldTest {
    static final RulesData D = RangerTest.D;

    /** S1's Skald (the model's SET=skald1; its Jeer 1.1 and Dirge 0.8 are skill numbers these tests do not read). */
    static Rules on() {
        Rules k = s3();
        k.set("REFRAIN_GRAZE", 2);
        k.set("REFRAIN", 1);
        k.set("VERSE_ON_HIT", 0);
        k.set("CHANT_VERSES", 2);
        k.set("SKALD_SPELL", 0);
        return k;
    }

    /** S3's: the defaults with her key, and S3's firing rule and kit (REFRAIN_GRAZE 2, JEER_FIRST 0). */
    static Rules s3() {
        Rules k = s4();
        k.set("REFRAIN_GRAZE", 2);
        k.set("JEER_FIRST", 0);
        return k;
    }

    /** S4's: the defaults with her key. */
    static Rules s4() {
        Rules k = Rules.defaults().copy();
        k.set("SKALD", 1);
        return k;
    }

    record Side(Rules k, Fight f, Unit tk, Unit sk, List<Unit> foes, List<String> lines) { }

    /** The dice a test loads after the order rolls: d20s, then d4s (each kind drawn from its own queue). */
    record Dice2(int[] d20, int[] d4) { }

    static Dice2 dice(int[] d20, int... d4) {
        return new Dice2(d20, d4);
    }

    static int[] d20(int... f) {
        return f;
    }

    /** A fight of a Tank and the Skald against Chieftains of large health; first: whose turn comes first (0 Tank, 1 Skald). */
    static Side side(int first, int foes, int verses, Consumer<Side> prep, Dice2 dice) {
        return side(on(), first, foes, verses, prep, dice);
    }

    static Side side(Rules k, int first, int foes, int verses, Consumer<Side> prep, Dice2 dice) {
        Unit tk = Unit.hero(k, D.hero("Tank"), 9), sk = Unit.hero(k, D.hero("Skald"), 9);
        Stage st = Run.plan(k).get(0);
        List<Unit> fs = new ArrayList<>();
        for (int i = 0; i < foes; i++) fs.add(Unit.enemy(k, D.enemy("Trork Chieftain"), st, k.NORMAL, false, i + 1));
        int[] init = new int[2 + foes];
        java.util.Arrays.fill(init, 1);
        init[first] = 20;
        List<String> lines = new ArrayList<>();
        Fight f = new Fight(k, D, List.of(tk, sk), fs, new Loaded(1).d20(init).d20(dice.d20()).d4(dice.d4()), new Supplies(0),
                new TextLog(lines::add));
        assertSame(first == 0 ? tk : sk, f.advance());
        tk.flips = sk.flips = 0;
        tk.sides = sk.sides = 0;
        sk.mana = 40.0;
        sk.verses = verses;
        for (Unit z : fs) z.maxHp = z.hp = 10000;
        Side s = new Side(k, f, tk, sk, fs, lines);
        if (prep != null) prep.accept(s);
        lines.clear();
        return s;
    }

    static String tankLine(Side s) {
        for (String l : s.lines()) if (l.startsWith("  Tank ")) return l;
        throw new AssertionError(s.lines().toString());
    }

    static Side tank(int verses, Consumer<Side> prep, Dice2 dice) {
        Side s = side(0, 1, verses, prep, dice);
        s.f().act(Order.skill(D.strike(), s.foes().get(0)));
        return s;
    }

    /** (S3) The Tank's Strike under S3's rules (need 10 on the die against the Chieftain's Armour 15). */
    static Side tank3(int verses, Consumer<Side> prep, Dice2 dice) {
        return tank3(verses, prep, dice, D.strike());
    }

    static Side tank3(int verses, Consumer<Side> prep, Dice2 dice, Skill skill) {
        Side s = side(s3(), 0, 1, verses, x -> {
            x.foes().get(0).armour = 15;
            if (prep != null) prep.accept(x);
        }, dice);
        s.f().act(Order.skill(skill, s.foes().get(0)));
        return s;
    }

    /** (S3) The Skald's own move under S3's rules, on foes of Ward 15 (need 10). */
    static Side hers(int foes, int verses, Consumer<Side> prep, Dice2 dice, String skill) {
        Side s = side(s3(), 1, foes, verses, x -> {
            for (Unit z : x.foes()) z.ward = 15;
            if (prep != null) prep.accept(x);
        }, dice);
        s.f().act(Order.skill(skill.equals("Strike") ? D.strike() : D.skill(skill), s.foes().get(0)));
        return s;
    }

    static List<String> herLines(Side s, String skill) {
        return s.lines().stream().filter(l -> l.startsWith("  Skald " + skill + " ")).toList();
    }

    static long refrains(Side s) {
        return s.lines().stream().filter(l -> l.contains("Refrain")).count();
    }

    @Test
    void withoutHerKeyThereIsNoSkald() {
        assertThrows(IllegalArgumentException.class, () -> Unit.hero(Rules.defaults(), D.hero("Skald"), 5), "SKALD=0 refuses her");
        assertTrue(D.heroes().stream().noneMatch(h -> h.name.equals("Skald")), "nor is she among the classes offered");
        assertEquals(0, Rules.defaults().SKALD);
        assertEquals(0, Rules.before().SKALD);
    }

    @Test
    void herNumbers() {
        Rules k = on();
        Unit sk = Unit.hero(k, D.hero("Skald"), 9);
        assertEquals(12, sk.armour);
        assertEquals(15, sk.ward);
        assertEquals(UnitDef.Rank.BACK, sk.rank);
        assertEquals(5, sk.speed);
        assertEquals(UnitDef.Power.ENCORE, sk.classPower);
        assertEquals(UnitDef.Reaction.REFRAIN, sk.reaction);
        assertEquals("Anthem", sk.sig.name);
        assertEquals(List.of("Strike", "War Chant", "Dirge", "Rousing Air", "Tempo"), sk.kit.stream().map(x -> x.name).toList(), "at 9 Jeer is let go");
        assertEquals(Dice.Reach.SPELL, Dice.reach(k, sk, D.strike()), "her Strike is the Mage's: a spell at 9");
        assertEquals(Dice.Reach.MELEE, Dice.reach(k, Unit.hero(k, D.hero("Skald"), 1), D.strike()), "a blow at 1");
    }

    @Test
    void refrainLiftsARollOneShortWithADieOfOne() {
        Side s = tank(1, null, dice(d20(9), 1));
        assertTrue(tankLine(s).contains("rolls 9, a Verse +1, needs 10: hit"), s.lines().toString());
        assertEquals(0, s.sk().verses);
        assertTrue(s.lines().contains("    Skald's Refrain: a d4 of 1, a hit (0 Verses left)"), s.lines().toString());
    }

    @Test
    void refrainAtFourShort() {
        assertTrue(tankLine(tank(1, null, dice(d20(6), 4))).contains(": hit for"));
        Side s = tank(1, null, dice(d20(6), 3));
        assertTrue(tankLine(s).contains(": graze for"), s.lines().toString());
        assertEquals(0, s.sk().verses, "the Verse is spent");
    }

    @Test
    void fiveShortOrAHitSpendsNothing() {
        Side s = tank(1, null, dice(d20(5)));
        assertTrue(tankLine(s).endsWith("a miss"), s.lines().toString());
        assertEquals(1, s.sk().verses);
        Side h = tank(1, null, dice(d20(12)));
        assertTrue(tankLine(h).contains(": hit for"));
        assertEquals(1, h.sk().verses);
        Side none = tank(0, null, dice(d20(9), 4));
        assertTrue(tankLine(none).contains(": graze for"), "no Verse left");
        assertFalse(none.lines().stream().anyMatch(l -> l.contains("Refrain")));
    }

    @Test
    void aVerseNeverMakesACrit() {
        int cf = Dice.critFrom(on(), Unit.hero(on(), D.hero("Tank"), 9));
        Side s = tank(1, x -> x.foes().get(0).armour = cf + 2 + (int) x.k().BONUS, dice(d20(cf), 4));
        assertTrue(tankLine(s).contains(": hit for"), s.lines().toString());
    }

    @Test
    void onceARollForEveryTargetShort() {
        Side s = side(1, 2, 1, x -> {
            for (Unit z : x.foes()) z.ward = 15;
        }, dice(d20(9), 2));
        s.f().act(Order.skill(D.skill("Dirge"), s.foes().get(0)));
        long hits = s.lines().stream().filter(l -> l.startsWith("  Skald Dirge") && l.contains(": hit for")).count();
        assertEquals(2, hits, s.lines().toString());
        assertEquals(1, s.lines().stream().filter(l -> l.contains("Refrain")).count());
        assertEquals(0, s.sk().verses);
    }

    @Test
    void aRiderStillReadsTheDieAlone() {
        Side lands = side(0, 1, 1, x -> {
            x.foes().get(0).armour = 25;
            x.foes().get(0).ward = 5;
        }, dice(d20(18), 2));
        lands.f().act(Order.skill(D.skill("Shield Bash"), lands.foes().get(0)));
        assertTrue(tankLine(lands).contains(": hit for"), lands.lines().toString());
        assertTrue(lands.foes().get(0).stag, "the die alone meets Ward 5: its Stagger lands");
        Side not = side(0, 1, 1, x -> x.foes().get(0).ward = 15, dice(d20(9), 1));
        not.f().act(Order.skill(D.skill("Shield Bash"), not.foes().get(0)));
        assertTrue(tankLine(not).contains(": hit for"), not.lines().toString());
        assertFalse(not.foes().get(0).stag, "a 9 does not meet Ward 15");
    }

    @Test
    void theDrawComesAfterTheRollsBuffetD4() {
        Side s = tank(1, x -> x.foes().get(0).buffet = 2, dice(d20(5), 1, 3));
        assertTrue(tankLine(s).contains(": graze for"), s.lines().toString());
        assertTrue(s.lines().contains("    Skald's Refrain: a d4 of 3, still short (0 Verses left)"), s.lines().toString());
    }

    @Test
    void thePoolStartsAtVerseStart() {
        Rules k = on();
        Unit sk = Unit.hero(k, D.hero("Skald"), 9), tk = Unit.hero(k, D.hero("Tank"), 9);
        sk.reset(k);
        tk.reset(k);
        assertEquals(1, sk.verses);
        assertEquals(0, tk.verses);
    }

    @Test
    void warChantAddsTwoNeverPastThree() {
        Side a = side(1, 1, 0, null, dice(d20()));
        a.f().act(Order.skill(D.skill("War Chant"), null));
        assertEquals(2, a.sk().verses);
        assertTrue(a.lines().contains("  Skald War Chant (2 Verses)"), a.lines().toString());
        Side b = side(1, 1, 2, null, dice(d20()));
        b.f().act(Order.skill(D.skill("War Chant"), null));
        assertEquals(3, b.sk().verses);
    }

    @Test
    void anthemGivesEachAllyTwoDiceAndFillsThePool() {
        Side s = side(1, 1, 0, x -> x.sk().sigc = 100, dice(d20()));
        s.f().act(Order.skill(D.skill("Anthem"), null));
        assertTrue(s.tk().anthem && s.sk().anthem);
        assertEquals(3, s.sk().verses);
        assertEquals(1, Dice.rolled(s.k(), s.tk(), s.foes().get(0), D.strike(), false).mode());
    }

    @Test
    void anthemsTwoDiceAreSpentByOneRoll() {
        Side s = tank(1, x -> x.tk().anthem = true, dice(d20(12, 3)));
        assertTrue(tankLine(s).contains("rolls 12/3"), s.lines().toString());
        assertFalse(s.tk().anthem);
    }

    @Test
    void encoreFillsThePool() {
        Side s = side(1, 1, 0, null, dice(d20()));
        int uses = s.sk().uses;
        assertTrue(s.f().canPower());
        assertTrue(s.f().power());
        assertEquals(3, s.sk().verses);
        assertEquals(uses - 1, s.sk().uses);
        assertTrue(s.lines().contains("  Skald: Encore (3 Verses)"), s.lines().toString());
    }

    @Test
    void tempoFreesTheAllysNextSkillUpToTwenty() {
        Rules k = on();
        Unit mg = Unit.hero(k, D.hero("Mage"), 9);
        Skill fb = D.skill("Frost Bolt");
        mg.tempo = true;
        assertEquals(0.0, Dice.costOf(k, mg, fb));
        assertFalse(Dice.tempoFrees(k, mg, D.strike()), "a Strike does not use it");
        mg.mods.add(new Mod("cost@Frost Bolt", Mod.Op.SET, 22));
        assertEquals(22.0, Dice.costOf(k, mg, fb), "a costlier one is not free");
        Side s = side(1, 1, 1, null, dice(d20()));
        s.f().act(Order.skill(D.skill("Tempo"), s.tk()));
        assertTrue(s.tk().tempo);
        assertTrue(s.lines().contains("  Skald Tempo on Tank"), s.lines().toString());
    }

    @Test
    void aFreeSkillSpendsTheTempoAPaidOneLeavesIt() {
        for (double cost : new double[]{0, 22}) {
            Rules k = on();
            Unit mg = Unit.hero(k, D.hero("Mage"), 9);
            Stage st = Run.plan(k).get(0);
            Unit z = Unit.enemy(k, D.enemy("Trork Chieftain"), st, k.NORMAL, false, 1);
            Fight f = new Fight(k, D, List.of(mg), List.of(z), new Loaded(1).d20(20, 1, 10), new Supplies(0), new TextLog(x -> { }));
            assertSame(mg, f.advance());
            z.maxHp = z.hp = 10000;
            mg.mana = 50.0;
            mg.tempo = true;
            if (cost != 0) mg.mods.add(new Mod("cost@Frost Bolt", Mod.Op.SET, cost));
            f.act(Order.skill(D.skill("Frost Bolt"), z));
            if (cost == 0) {
                assertEquals(50.0, mg.mana, 1e-9, "free");
                assertFalse(mg.tempo, "and spent");
            } else {
                assertEquals(28.0, mg.mana, 1e-9, "paid");
                assertTrue(mg.tempo, "and the Tempo waits");
            }
        }
    }

    @Test
    void theSimulatedPlayersReadingOfAVerse() {
        Side s = side(1, 1, 0, null, dice(d20()));
        Unit tk = s.tk(), z = s.foes().get(0);
        Dice.Terms t = Dice.rolled(s.k(), tk, z, D.strike(), false);
        double want = 0.0;
        for (int f = 2; f <= 19; f++) {
            int sh = t.need() - f;
            if (sh >= 1 && sh <= 4) want += (5 - sh) / 4.0;
        }
        assertEquals(want / 20.0, Dice.refrainChance(s.k(), tk, z, D.strike()), 1e-12);
        SimPlayer sp = new SimPlayer(s.k(), D);
        double one = sp.verseValue(s.sk(), s.f().party, s.f().foes, 1);
        assertTrue(one > 0.0);
        assertTrue(sp.verseValue(s.sk(), s.f().party, s.f().foes, 2) >= one);
        assertEquals(0.0, sp.verseValue(s.sk(), s.f().party, s.f().foes, 0));
        assertFalse(Dice.encorePays(s.sk(), s.foes()), "one normal foe: no Encore");
        s.foes().get(0).big = true;
        assertTrue(Dice.encorePays(s.sk(), s.foes()), "a big one: Encore");
        s.sk().verses = 1;
        assertFalse(Dice.encorePays(s.sk(), s.foes()), "not while a Verse is left");
    }

    // ---- S3: a Verse rolls a failed party roll again (REFRAIN 2), one test a rule; the model's checks under the same names

    @Test
    void s3Defaults() {
        Rules k = Rules.defaults();
        assertEquals(2, k.REFRAIN);
        assertEquals(1.0, k.VERSE_ON_HIT);
        assertEquals(3.0, k.CHANT_VERSES);
        assertEquals(1, k.SKALD_SPELL);
    }

    @Test
    void aMissRolledAgainIntoAHit() {
        Side s = tank3(1, null, dice(d20(3, 14)));
        assertTrue(tankLine(s).contains("rolls 3, a Verse rolls a 14, needs 10: hit"), s.lines().toString());
        assertTrue(s.lines().contains("    Skald's Refrain: a second die, 14, it stands (0 Verses left)"), s.lines().toString());
        assertEquals(0, s.sk().verses);
        assertEquals(1, s.f().result.verses);
        assertEquals(1, s.f().result.verseHits);
        assertEquals(1, s.f().result.verseTurned[Dice.MISS][Dice.HIT]);
    }

    @Test
    void aGrazeRolledAgainIntoACrit() {
        Side s = tank3(1, null, dice(d20(8, 20)));
        assertTrue(tankLine(s).contains(": crit for"), s.lines().toString());
        assertEquals(1, s.f().result.verseTurned[Dice.GRAZE][Dice.CRIT]);
    }

    @Test
    void aWorseSecondDieLeavesTheFirst() {
        Side s = tank3(1, null, dice(d20(8, 5)));
        assertTrue(tankLine(s).contains(": graze for"), s.lines().toString());
        assertTrue(s.lines().contains("    Skald's Refrain: a second die, 5, the first stands (0 Verses left)"), s.lines().toString());
        assertEquals(0, s.sk().verses, "the Verse is spent");
    }

    @Test
    void aHitOrNoVerseDrawsNothing() {
        Side h = tank3(1, null, dice(d20(12)));
        assertTrue(tankLine(h).contains(": hit for"));
        assertEquals(1, h.sk().verses);
        assertEquals(0, refrains(h));
        Side none = tank3(0, null, dice(d20(3)));
        assertTrue(tankLine(none).endsWith("a miss"), none.lines().toString());
        assertEquals(0, refrains(none));
    }

    @Test
    void onceARoll() {
        Side s = tank3(2, null, dice(d20(3, 4)));
        assertTrue(tankLine(s).endsWith("a miss"), s.lines().toString());
        assertEquals(1, s.sk().verses, "one Verse of two spent");
        assertEquals(1, refrains(s));
    }

    @Test
    void oneNewDieForEveryTarget() {
        Side both = hers(2, 1, null, dice(d20(3, 15)), "Dirge");          // a 3 grazes both (a spell); the 15 hits both
        assertEquals(2, herLines(both, "Dirge").stream().filter(l -> l.contains(": hit for")).count(), both.lines().toString());
        assertEquals(1, refrains(both));
        Consumer<Side> mixed = x -> {
            x.foes().get(0).ward = 5;               // need 0: the 3 hits it
            x.foes().get(1).ward = 25;              // need 20: the 3 grazes it
        };
        Side crit = hers(2, 1, mixed, dice(d20(3, 20)), "Dirge");
        assertEquals(2, herLines(crit, "Dirge").stream().filter(l -> l.contains(": crit for")).count(),
                "the new die counts for both, the one that hit too: " + crit.lines());
        Side worse = hers(2, 1, mixed, dice(d20(3, 2)), "Dirge");
        List<String> w = herLines(worse, "Dirge");
        assertTrue(w.get(0).contains(": hit for") && w.get(1).contains(": graze for"), worse.lines().toString());
    }

    @Test
    void aRiderReadsTheDieThatStands() {
        Side s = tank3(1, x -> {
            x.foes().get(0).armour = 20;
            x.foes().get(0).ward = 15;
        }, dice(d20(9, 16)), D.skill("Shield Bash"));
        assertTrue(tankLine(s).contains(": hit for"), s.lines().toString());
        assertTrue(s.foes().get(0).stag, "the 16 that stands meets Ward 15: its Stagger lands");
    }

    @Test
    void theNewDieComesAfterTheBuffetD4() {
        Side s = tank3(1, x -> x.foes().get(0).buffet = 2, dice(d20(5, 15), 1));
        assertTrue(tankLine(s).contains("rolls 5, a Verse rolls a 15 +1, needs 10: hit"), s.lines().toString());
    }

    @Test
    void neverOnAHealAShieldOrAnEnemysRoll() {
        Side heal = side(s3(), 1, 1, 1, null, dice(d20()));
        heal.f().act(Order.skill(D.skill("Rousing Air"), null));
        assertEquals(1, heal.sk().verses);
        assertEquals(0, refrains(heal));
        Side shield = side(s3(), 0, 1, 1, null, dice(d20()));
        shield.f().act(Order.skill(D.skill("Bulwark"), null));
        assertTrue(shield.tk().shield > 0);
        assertEquals(1, shield.sk().verses);
        Rules k = s3();
        Unit tk = Unit.hero(k, D.hero("Tank"), 9), sk = Unit.hero(k, D.hero("Skald"), 9);
        Unit z = Unit.enemy(k, D.enemy("Trork Chieftain"), Run.plan(k).get(0), k.NORMAL, false, 1);
        List<String> lines = new ArrayList<>();
        Fight f = new Fight(k, D, List.of(tk, sk), List.of(z), new Loaded(1).d20(1, 1, 20, 1), new Supplies(0), new TextLog(lines::add));
        Unit next = f.advance();                    // the Chieftain acts first and misses (a natural 1): no Verse, no die
        assertTrue(next == tk || next == sk);
        assertTrue(lines.stream().anyMatch(l -> l.startsWith("  Trork Chieftain") && l.contains("a miss")), lines.toString());
        assertEquals(1, sk.verses);
        assertTrue(lines.stream().noneMatch(l -> l.contains("Refrain")));
    }

    @Test
    void herStrikeIsAlwaysASpell() {
        Rules k = s3(), k1 = on();
        Unit one = Unit.hero(k, D.hero("Skald"), 1);
        assertEquals(Dice.Reach.SPELL, Dice.reach(k, one, D.strike()));
        assertEquals(Dice.Reach.MELEE, Dice.reach(k1, one, D.strike()), "S1: a blow at level 1");
        Unit z = Unit.enemy(k, D.enemy("Trork Chieftain"), Run.plan(k).get(0), k.NORMAL, false, 1);
        assertEquals(k.STRIKE_MAGIC * one.magic / one.power, Dice.damage(k, one, z, D.strike()) / Dice.damage(k1, one, z, D.strike()), 1e-9);
    }

    @Test
    void herHitsFeedThePoolUpToItsMost() {
        Side hit = hers(1, 1, null, dice(d20(14)), "Strike");
        assertEquals(2, hit.sk().verses);
        assertTrue(hit.lines().contains("    Skald: a Verse for the hit (2 Verses)"), hit.lines().toString());
        assertEquals(3, hers(1, 2, null, dice(d20(20)), "Strike").sk().verses, "a crit too");
        Side full = hers(1, 3, null, dice(d20(14)), "Strike");
        assertEquals(3, full.sk().verses, "never past VERSE_MAX");
        assertTrue(full.lines().stream().noneMatch(l -> l.contains("for the hit")));
        assertEquals(0, hers(1, 1, null, dice(d20(3, 2)), "Strike").sk().verses, "a graze adds none");
        assertEquals(1, hers(1, 1, null, dice(d20(3, 16)), "Strike").sk().verses, "a hit her own Refrain made: spent, then fed");
        assertEquals(2, hers(2, 1, null, dice(d20(14)), "Dirge").sk().verses, "once a move");
        Side off = hers(1, 1, x -> x.k().set("VERSE_ON_HIT", 0), dice(d20(14)), "Strike");
        assertEquals(1, off.sk().verses, "VERSE_ON_HIT 0: none");
    }

    @Test
    void warChantAddsThree() {
        Side a = side(s3(), 1, 1, 0, null, dice(d20()));
        a.f().act(Order.skill(D.skill("War Chant"), null));
        assertEquals(3, a.sk().verses);
        assertTrue(a.lines().contains("  Skald War Chant (3 Verses)"), a.lines().toString());
        Side b = side(s3(), 1, 1, 2, null, dice(d20()));
        b.f().act(Order.skill(D.skill("War Chant"), null));
        assertEquals(3, b.sk().verses);
    }

    @Test
    void theOddsOfARollAVerseAnswers() {
        Rules k = s3();
        double[] c = Dice.againChances(k, 10, Dice.NO_RIDER, 0, 0, false, 20);
        assertEquals(11 / 20.0 + 9 / 20.0 * 11 / 20.0, c[0] + c[1], 1e-12);
        assertEquals(1 / 20.0 + 9 / 20.0 / 20.0, c[0], 1e-12);
        assertEquals(5 / 20.0 * 5 / 20.0, c[3], 1e-12);
    }

    @Test
    void theSimulatedPlayersPriceOfAVerse() {
        Side s = side(s3(), 1, 1, 0, null, dice(d20()));
        Rules k = s.k();
        Unit tk = s.tk(), z = s.foes().get(0);
        z.armour = 15;
        SimPlayer sp = new SimPlayer(k, D);
        double[] co = Dice.odds(k, tk, z, D.strike(), false), ca = Dice.oddsAgain(k, tk, z, D.strike());
        double full = Dice.damage(k, tk, z, D.strike());
        double want = full * ((ca[0] * Dice.critMean(k, tk, ca) + ca[1] + ca[2] * k.GRAZE_DMG) - (co[0] * Dice.critMean(k, tk, co) + co[1] + co[2] * k.GRAZE_DMG));
        double[] gq = sp.verseGain(tk, z, D.strike());
        assertEquals(want, gq[0], 1e-9);
        assertEquals(co[2] + co[3], gq[1], 1e-12);
        double g = gq[0], q = gq[1];
        assertEquals(g + (1 - q) * g / q, sp.verseValue(s.sk(), s.f().party, s.f().foes, 1), 1e-9, "one roll, none held");
        s.sk().verses = 1;
        assertEquals(g / q, sp.verseValue(s.sk(), s.f().party, s.f().foes, 1), 1e-9, "one held: the new one is kept");
        s.sk().verses = 0;
        assertEquals(g + ((1 - q) + 1.0) * g / q, sp.verseValue(s.sk(), s.f().party, s.f().foes, 2), 1e-9, "two new");
        z.big = true;
        double turn = sp.attackValueOf(s.sk(), z, D.strike());
        assertEquals(sp.verseValue(s.sk(), s.f().party, s.f().foes, 3) >= turn, sp.encorePays(s.sk(), s.f().foes, s.f().party));
        s.sk().verses = 3;
        assertFalse(sp.encorePays(s.sk(), s.f().foes, s.f().party), "never at a full pool");
    }

    @Test
    void theSimulatedPlayersPriceOfATempo() {
        Rules k = s3();
        Unit mg = Unit.hero(k, D.hero("Mage"), 9), sk = Unit.hero(k, D.hero("Skald"), 9);
        Unit z = Unit.enemy(k, D.enemy("Trork Chieftain"), Run.plan(k).get(0), k.NORMAL, false, 1);
        Fight f = new Fight(k, D, List.of(mg, sk), List.of(z), new Loaded(1).d20(1, 20, 1), new Supplies(0), new TextLog(x -> { }));
        assertSame(sk, f.advance());
        z.maxHp = z.hp = 10000;
        mg.mana = 0.0;
        SimPlayer sp = new SimPlayer(k, D);
        double plain = sp.worthOf(f, mg);
        mg.tempo = true;
        double freed = sp.worthOf(f, mg);
        mg.tempo = false;
        assertSame(mg, sp.tempoValue(f, sk), "on the Mage with no mana");
        assertEquals(freed - plain, sp.worth(), 1e-9);
        assertTrue(sp.worth() > 0);
        mg.mana = mg.maxMana;
        assertEquals(null, sp.tempoValue(f, sk), "nothing on one who can pay for her best skill");
        assertEquals(0.0, sp.worth());
    }

    // ---- S4: her kit, Jeer 1.4, Dirge 1.0, and a Verse answers a miss first (REFRAIN_GRAZE); the model's checks

    /** (S4) The Tank's Strike under k (need 10 on the die against the Chieftain's Armour 15). */
    static Side tank4(Rules k, int verses, Dice2 dice) {
        Side s = side(k, 0, 1, verses, x -> x.foes().get(0).armour = 15, dice);
        s.f().act(Order.skill(D.strike(), s.foes().get(0)));
        return s;
    }

    static List<String> names(Unit u) {
        return u.kit.stream().map(x -> x.name).toList();
    }

    @Test
    void s4Defaults() {
        Rules k = Rules.defaults();
        assertEquals(1, k.REFRAIN_GRAZE);
        assertEquals(1, k.JEER_FIRST);
        assertEquals(1.4, D.skill("Jeer").mult);
        assertEquals(1.0, D.skill("Dirge").mult);
    }

    @Test
    void jeerFirstAndWarChantLetGo() {
        Rules k = s4();
        assertEquals(List.of("Strike", "Jeer"), names(Unit.hero(k, D.hero("Skald"), 1)));
        assertEquals(List.of("Strike", "Jeer", "War Chant"), names(Unit.hero(k, D.hero("Skald"), 3)));
        assertEquals(List.of("Strike", "Jeer", "Dirge", "Rousing Air", "Tempo"), names(Unit.hero(k, D.hero("Skald"), 9)), "at 9 War Chant is let go");
        k.set("JEER_FIRST", 0);
        assertEquals(List.of("Strike", "War Chant"), names(Unit.hero(k, D.hero("Skald"), 1)));
        assertEquals(List.of("Strike", "War Chant", "Jeer"), names(Unit.hero(k, D.hero("Skald"), 3)));
        assertEquals(List.of("Strike", "War Chant", "Dirge", "Rousing Air", "Tempo"), names(Unit.hero(k, D.hero("Skald"), 9)), "S1's: Jeer let go");
        assertEquals(List.of("Strike", "Jeer", "Dirge", "Rousing Air", "Tempo"),
                D.hero("Skald").carriedAt(9, s4().CARRY).stream().map(x -> x.name).toList(), "the class as the data has it");
    }

    @Test
    void aMissIsAnsweredBelowAFullPool() {
        Side s = tank4(s4(), 1, dice(d20(3, 14)));
        assertTrue(tankLine(s).contains("rolls 3, a Verse rolls a 14, needs 10: hit"), s.lines().toString());
        assertEquals(0, s.sk().verses);
        assertTrue(s.lines().contains("    Skald's Refrain: a second die, 14, it stands (0 Verses left)"), s.lines().toString());
    }

    @Test
    void aGrazeWaitsForAFullPool() {
        Side two = tank4(s4(), 2, dice(d20(8, 20)));
        assertTrue(tankLine(two).contains(": graze for"), two.lines().toString());
        assertEquals(2, two.sk().verses);
        assertEquals(0, refrains(two), "two of three: no die drawn");
        Side three = tank4(s4(), 3, dice(d20(8, 20)));
        assertTrue(tankLine(three).contains(": crit for"), three.lines().toString());
        assertEquals(2, three.sk().verses);
        assertTrue(three.lines().contains("    Skald's Refrain: a second die, 20, it stands (2 Verses left)"), three.lines().toString());
    }

    @Test
    void aRollThatOnlyGrazesSeveralWaitsForAFullPool() {
        Side two = side(s4(), 1, 2, 2, x -> {
            for (Unit z : x.foes()) z.ward = 15;
        }, dice(d20(3, 15)));                   // her Dirge: a 3 grazes both (a spell never misses)
        two.f().act(Order.skill(D.skill("Dirge"), two.foes().get(0)));
        assertEquals(2, herLines(two, "Dirge").stream().filter(l -> l.contains(": graze for")).count(), two.lines().toString());
        assertEquals(0, refrains(two));
        assertEquals(2, two.sk().verses);
        Side three = side(s4(), 1, 2, 3, x -> {
            for (Unit z : x.foes()) z.ward = 15;
        }, dice(d20(3, 15)));
        three.f().act(Order.skill(D.skill("Dirge"), three.foes().get(0)));
        assertEquals(2, herLines(three, "Dirge").stream().filter(l -> l.contains(": hit for")).count(), three.lines().toString());
        assertEquals(1, refrains(three), "one Verse, one die, read by both");
        assertEquals(3, three.sk().verses, "spent, then fed by her hit");
    }

    @Test
    void refrainGrazeTwoAndZero() {
        Rules two = s4();
        two.set("REFRAIN_GRAZE", 2);
        Side s = tank4(two, 1, dice(d20(8, 20)));
        assertTrue(tankLine(s).contains(": crit for"), "2 (S3): a graze with one Verse is rolled again");
        assertEquals(0, s.sk().verses);
        Rules zero = s4();
        zero.set("REFRAIN_GRAZE", 0);
        Side g = tank4(zero, 3, dice(d20(8, 20)));
        assertTrue(tankLine(g).contains(": graze for"), "0: never a graze, even with the pool full");
        assertEquals(3, g.sk().verses);
        assertEquals(0, refrains(g));
        Side m = tank4(zero, 3, dice(d20(3, 14)));
        assertTrue(tankLine(m).contains(": hit for"), "0: a miss still is");
        assertEquals(2, m.sk().verses);
    }

    @Test
    void theOddsOfARollAVerseAnswersIfItMisses() {
        double[] c = Dice.againChances(s4(), 10, Dice.NO_RIDER, 0, 0, false, 20, Dice.MISS);
        assertEquals(11 / 20.0 + 5 / 20.0 * 11 / 20.0, c[0] + c[1], 1e-12);
        assertEquals(4 / 20.0 + 5 / 20.0 * 4 / 20.0, c[2], 1e-12);
        assertEquals(5 / 20.0 * 5 / 20.0, c[3], 1e-12);
    }

    @Test
    void theSimulatedPlayersPriceUnderRefrainGraze() {
        Side s = side(s4(), 1, 1, 0, null, dice(d20()));
        Rules k = s.k();
        Unit tk = s.tk(), z = s.foes().get(0);
        z.armour = 15;
        SimPlayer sp = new SimPlayer(k, D);
        double[] co = Dice.odds(k, tk, z, D.strike(), false);
        double gm = sp.verseGain(tk, z, D.strike(), Dice.MISS), g = sp.verseGain(tk, z, D.strike())[0];
        double m = co[3], q = co[2] + co[3];
        assertEquals(m * gm + (1 - m) * gm / m, sp.verseValue(s.sk(), s.f().party, s.f().foes, 1), 1e-9, "one roll, none held");
        s.sk().verses = 2;
        assertEquals((q * g - m * gm) + ((3 - q) - (2 - m)) * gm / m, sp.verseValue(s.sk(), s.f().party, s.f().foes, 1), 1e-9,
                "the third fills the pool: a miss or a graze");
        s.sk().verses = 0;
        k.set("REFRAIN_GRAZE", 0);
        assertEquals(m * gm + (3 - m) * gm / m, sp.verseValue(s.sk(), s.f().party, s.f().foes, 3), 1e-9, "0: a miss alone");
        k.set("REFRAIN_GRAZE", 2);
        assertEquals(g + (1 - q) * g / q, sp.verseValue(s.sk(), s.f().party, s.f().foes, 1), 1e-9, "2: S3's price");
    }
}
