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
 * Tempo, and the simulated player's readings. She stands in the back rank behind a Tank at level 9.
 */
class SkaldTest {
    static final RulesData D = RangerTest.D;

    static Rules on() {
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
        Rules k = on();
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

    @Test
    void withoutHerKeyThereIsNoSkald() {
        assertThrows(IllegalArgumentException.class, () -> Unit.hero(Rules.defaults(), D.hero("Skald"), 5), "SKALD=0 refuses her");
        assertTrue(D.heroes().stream().noneMatch(h -> h.name.equals("Skald")), "nor is she among the classes offered");
        assertEquals(0, Rules.defaults().SKALD);
        assertEquals(0, Rules.play().SKALD);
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
}
