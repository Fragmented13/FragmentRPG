package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * The Ranger (R2) on loaded dice, as the model's check_d20 has her (commit 5fd68be, "the Ranger's checks on loaded
 * dice"): her key, her arrow Strike, COVER, Kill Draw, Steady, Follow Shot, Quarry, the line and Skyfall. She stands
 * in the back rank behind a Tank, at level 9.
 */
class RangerTest {
    static final RulesData D = RulesData.defaults();

    static Rules on() {
        Rules k = Rules.defaults().copy();
        k.set("RANGER", 1);
        return k;
    }

    /** A fight of a Tank and the Ranger against these foes; first is the seat whose turn comes first (0 Tank, 1 Ranger). */
    record Side(Rules k, Fight f, Unit tk, Unit rg, List<Unit> foes, List<String> lines) {
        boolean said(String what) {
            return lines.stream().anyMatch(l -> l.contains(what));
        }
    }

    static Side side(Rules k, int first, List<String> foeNames, Consumer<Side> prep, int... faces) {
        Unit tk = Unit.hero(k, D.hero("Tank"), 9), rg = Unit.hero(k, D.hero("Ranger"), 9);
        Stage st = Run.plan(k).get(0);
        List<Unit> foes = new ArrayList<>();
        for (int i = 0; i < foeNames.size(); i++) {
            String n = foeNames.get(i);
            foes.add(Unit.enemy(k, D.enemy(n), st, k.NORMAL, false, i + 1));        // as the model's foe(): plain mods, not big
        }
        int[] init = new int[2 + foes.size()];
        java.util.Arrays.fill(init, 1);
        init[first] = 20;
        List<String> lines = new ArrayList<>();
        Fight f = new Fight(k, D, List.of(tk, rg), foes, new Loaded(1).d20(init).d20(faces), new Supplies(1), new TextLog(lines::add));
        Side s = new Side(k, f, tk, rg, foes, lines);
        assertSame(first == 0 ? tk : rg, f.advance());
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
        tk.flips = rg.flips = 0;
        rg.mana = 40.0;
        if (prep != null) prep.accept(s);
        lines.clear();
        return s;
    }

    /** A foe just over a fifth of a large health, so the Tank's blow leaves it standing under a fifth. */
    static void hurt(Unit z) {
        z.maxHp = 400;
        z.hp = 90;
    }

    static Skill sk(String name) {
        return D.skill(name);
    }

    @Test
    void withoutHerKeyThereIsNoRanger() {
        assertThrows(IllegalArgumentException.class, () -> Unit.hero(Rules.defaults(), D.hero("Ranger"), 5), "RANGER=0 refuses her");
        assertTrue(D.heroes().stream().noneMatch(h -> h.name.equals("Ranger")), "nor is she among the classes offered");
        assertEquals(0, Rules.defaults().RANGER);
        assertEquals(1, Rules.before().RANGER, "the played set offers her since 0.5.0");
    }

    @Test
    void herStrikeIsAnArrowAndHerArrowsIgnoreCover() {
        Side s = side(on(), 1, List.of("Zombie", "Skeleton Archer"), null);
        Unit zf = s.foes.get(0), zb = s.foes.get(1);
        assertEquals(Dice.Reach.ARROW, Dice.reach(s.k, s.rg, D.strike()));
        assertTrue(Dice.cands(s.k, s.rg, D.strike(), s.foes).contains(zb), "it reaches the back rank");
        assertEquals(zb.armour - s.k.BONUS, Dice.rolled(s.k, s.rg, zb, sk("Aimed Shot"), false).need(),
                "the archer behind its front is read against its Armour alone");
        assertEquals(s.rg.armour + s.k.COVER - s.k.BONUS, Dice.rolled(s.k, zb, s.rg, sk("Shot"), false).need(),
                "an enemy's arrow at our back rank still meets COVER");
        assertTrue(zf.hp > 0);
    }

    @Test
    void killDrawGivesTheCostBackAndHerNextShotTheHigherOfTwo() {
        Side s = side(on(), 1, List.of("Zombie", "Zombie"), x -> {
            x.foes.get(0).hp = 1;
            x.rg.mana = 20.0;
        }, 15);
        Unit z1 = s.foes.get(0), z2 = s.foes.get(1);
        s.f.act(Order.skill(sk("Aimed Shot"), z1));
        assertEquals(0, z1.hp);
        assertEquals(20.0 - 6 + 6, s.rg.mana, 1e-9, "the shot's cost back");  // act() pays it, Kill Draw gives it back
        assertTrue(s.lines.contains("    Ranger's Kill Draw: 6 mana back"), s.lines.toString());
        assertTrue(s.rg.killdraw);
        assertEquals(1, Dice.rolled(s.k, s.rg, z2, sk("Aimed Shot"), false).mode(), "her next shot keeps the higher of two");
        s.rg.rank = UnitDef.Rank.FRONT;
        assertEquals(0, Dice.rolled(s.k, s.rg, z2, sk("Aimed Shot"), false).mode(), "cancelled by shooting from the front rank");
    }

    @Test
    void killDrawIsSpentByTheNextShotWhichDrawsTwoDice() {
        Side s = side(on(), 1, List.of("Zombie", "Zombie"), x -> x.rg.killdraw = true, 3, 12);
        s.f.act(Order.skill(D.strike(), s.foes.get(1)));
        assertFalse(s.rg.killdraw);
        assertTrue(s.lines.get(0).startsWith("  Ranger Strike Zombie: rolls 3/12"), s.lines.toString());
    }

    @Test
    void steadyIsTakenWhereItChangesTheRollAndDoesNotStack() {
        Side s = side(on(), 1, List.of("Trork Chieftain"), null);
        Unit zc = s.foes.get(0);
        assertTrue(Dice.steadyPays(s.k, s.rg, sk("Aimed Shot"), zc), "on a paid shot");
        assertFalse(Dice.steadyPays(s.k, s.rg, D.strike(), zc), "not on a plain Strike");
        s.rg.steadied = true;
        assertEquals(1, Dice.rolled(s.k, s.rg, zc, sk("Aimed Shot"), false).mode(), "this turn's shot keeps the higher of two");
        s.rg.killdraw = true;
        assertEquals(1, Dice.rolled(s.k, s.rg, zc, sk("Aimed Shot"), false).mode(), "no stacking with Kill Draw's");
    }

    @Test
    void steadyIsQuickSpendsAUseAndEndsWithHerTurn() {
        Side s = side(on(), 1, List.of("Trork Chieftain"), null, 4, 17);
        int uses = s.rg.uses;
        s.f.act(Order.skill(sk("Aimed Shot"), s.foes.get(0)).steadied());
        assertEquals(List.of("  Ranger: Steady"), s.lines.subList(0, 1), s.lines.toString());
        assertTrue(s.lines.get(1).startsWith("  Ranger Aimed Shot Trork Chieftain: rolls 4/17"), s.lines.toString());
        assertEquals(uses - 1, s.rg.uses);
        assertEquals(1, s.f.result.steadies);
        assertFalse(s.rg.steadied, "it lasts this turn's shot");
    }

    @Test
    void followShotAnswersABlowThatLeavesAFoeUnderAFifthOnceARound() {
        Side s = side(on(), 0, List.of("Trork Warrior", "Trork Warrior"), x -> hurt(x.foes.get(0)), 18, 16);
        Unit z1 = s.foes.get(0);
        s.f.act(Order.skill(D.strike(), z1));
        assertTrue(z1.hp > 0 && z1.hp < s.k.FOLLOW_AT * z1.maxHp, s.lines.toString());
        assertEquals(1, s.lines.stream().filter(l -> l.equals("  Ranger: Follow Shot")).count(), s.lines.toString());
        assertTrue(s.lines.stream().anyMatch(l -> l.startsWith("  Ranger Strike Trork Warrior")), s.lines.toString());
        assertTrue(s.rg.followed);
        assertEquals(1, s.f.result.follows);
        Side again = side(on(), 0, List.of("Trork Warrior", "Trork Warrior"), x -> {
            hurt(x.foes.get(1));
            x.rg.followed = true;
        }, 18);
        again.f.act(Order.skill(D.strike(), again.foes.get(1)));
        assertFalse(again.said("Follow Shot"), "once a round");
    }

    @Test
    void aFollowShotsFlipEndsTheTurnOfTheMemberWhoseMoveItWas() {
        Side s = side(on(), 0, List.of("Trork Warrior", "Trork Warrior"), x -> {
            hurt(x.foes.get(0));
            x.rg.flips = 1;
        }, 18, 16);
        int tank = s.tk.sigc, ranger = s.rg.sigc;
        s.f.act(Order.skill(D.strike(), s.foes.get(0)));
        assertEquals(Fight.Ask.FLIP, s.f.asks(), "her Follow Shot waits on her flip");
        s.f.flip(-1);
        assertEquals(Math.min(100, tank + s.k.SIG_PER_ACTION), s.tk.sigc, "the Tank's move ends");
        assertEquals(ranger, s.rg.sigc, "and the Ranger took no action of her own");
    }

    @Test
    void quarryLowersThePartysCritFaceNeverBelowSixteen() {
        Side s = side(on(), 1, List.of("Trork Chieftain"), null);
        Unit zc = s.foes.get(0);
        int own = Dice.critFrom(s.k, s.rg, zc);
        zc.quarry = 3;
        assertEquals(Math.max(16, own - (int) s.k.QUARRY_FACES), Dice.critFrom(s.k, s.rg, zc));
        assertEquals(Math.max(16, Dice.critFrom(s.k, s.tk) - (int) s.k.QUARRY_FACES), Dice.critFrom(s.k, s.tk, zc), "the whole party's");
    }

    @Test
    void theLineIsAFrontTargetAndTheFirstLivingOneBehindIt() {
        Side s = side(on(), 1, List.of("Zombie", "Skeleton Archer", "Ghoul"), null);
        Unit zf = s.foes.get(0), zb = s.foes.get(1);
        assertEquals(List.of(zb), Dice.behind(zf));
        assertEquals(List.of(), Dice.behind(zb));
    }

    @Test
    void skyfallIsOneRollReadByEachFoe() {
        Side s = side(on(), 1, List.of("Zombie", "Ghoul", "Skeleton Archer"), x -> x.rg.sigc = 100, 12);
        s.f.act(Order.skill(sk("Skyfall"), s.foes.get(0)));
        List<String> rolls = new ArrayList<>();
        for (String l : s.lines) if (l.startsWith("  Ranger Skyfall ")) rolls.add(l.split("rolls ")[1].split(",")[0]);
        assertEquals(3, rolls.size(), s.lines.toString());
        assertEquals(1, new java.util.HashSet<>(rolls).size(), rolls.toString());
    }
}
