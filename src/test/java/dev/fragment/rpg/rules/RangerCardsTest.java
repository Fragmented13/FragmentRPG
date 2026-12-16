package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.fragment.rpg.rules.sim.SimPlayer;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * The Ranger's pool (C6; the model's C5 and C5b checks on loaded dice): Warning Shot (tgt_aims back), Second Shaft (edge,
 * half the cost back once a turn), Chain of Kills (KILL_FREE), Marked Prey (follow, tgt_quarry, its staggered row),
 * Heartseeker (its two rows), Pinning Rain, the number cards, the file's names, the fit and her offers. She stands in the
 * back rank behind a Tank at level 9, as in {@link RangerTest}, with CARDS on.
 */
class RangerCardsTest {
    static final RulesData D = RangerTest.D;        // the same instance: an order names the kit's own skill
    static final Cards POOL = Cards.defaults();

    static Rules on() {
        Rules k = RangerTest.on();
        k.set("CARDS", 1);
        return k;
    }

    static void hold(Unit u, Map<String, Integer> cards) {
        u.cards.clear();
        u.cards.putAll(cards);
        u.mods.clear();
        u.mods.addAll(POOL.mods(u.cards));
        u.restat();
    }

    static Skill sk(String name) {
        return D.skill(name);
    }

    /** Her side against these foes, each with too much health to die of a blow; her cards held; the Ranger acts first. */
    static RangerTest.Side side(List<String> foes, Map<String, Integer> cards, Consumer<RangerTest.Side> prep, int... faces) {
        return RangerTest.side(on(), 1, foes, x -> {
            for (Unit f : x.foes()) f.maxHp = f.hp = 10000;
            hold(x.rg(), cards);
            x.rg().mana = 20.0;
            if (prep != null) prep.accept(x);
        }, faces);
    }

    static void aimAt(Unit e, Unit who) {
        e.intents.clear();
        e.intents.add(new Intent(sk("Bite"), who));
    }

    @Test
    void herCritFaceAtLevelNineLeavesASixteenAndASeventeenAHit() {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of(), null);
        assertTrue(Dice.critFrom(s.k(), s.rg(), s.foes().get(0)) >= 18);
    }

    @Test
    void tgtAimsBackReadsTheShownMove() {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of(), null);
        Unit zc = s.foes().get(0);
        aimAt(zc, s.rg());
        assertTrue(Dice.aimsBack(s.k(), zc), "a move shown at a back-rank member");
        aimAt(zc, s.tk());
        assertFalse(Dice.aimsBack(s.k(), zc), "not one at the front");
        aimAt(zc, s.rg());
        zc.cower = 1;
        assertFalse(Dice.aimsBack(s.k(), zc), "a creature that cowers shows nothing");
    }

    static boolean warning(int rank, int face, boolean back, boolean holder) {
        RangerTest.Side s = side(List.of("Trork Chieftain"), holder ? Map.of("Warning Shot", rank) : Map.of(),
                x -> aimAt(x.foes().get(0), back ? x.rg() : x.tk()), face);
        s.f().act(Order.skill(sk("Aimed Shot"), s.foes().get(0)));
        boolean stag = s.foes().get(0).stag;
        if (stag) assertTrue(s.lines().contains("    Ranger's Warning Shot: Trork Chieftain: stagger"), s.lines().toString());
        return stag;
    }

    @Test
    void warningShotStaggersAnEnemyAimingAtTheBackRank() {
        assertTrue(warning(1, 16, true, true), "I: a 16");
        assertFalse(warning(1, 15, true, true), "I: not a 15");
        assertTrue(warning(2, 15, true, true), "II: a 15");
        assertTrue(warning(3, 14, true, true), "III: a 14");
        assertFalse(warning(3, 16, false, true), "not when it aims at the front");
        assertFalse(warning(1, 16, true, false), "not without the card");
    }

    @Test
    void theSimulatedPlayerCountsWarningShotsStagger() {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of(), x -> aimAt(x.foes().get(0), x.rg()));
        Unit zc = s.foes().get(0);
        SimPlayer sp = new SimPlayer(s.k(), D);
        double plain = sp.attackValueOf(s.rg(), zc, sk("Aimed Shot"));
        hold(s.rg(), Map.of("Warning Shot", 1));
        int need = Dice.rolled(s.k(), s.rg(), zc, sk("Aimed Shot"), false).need();
        int hits = 0;
        for (int f = 16; f <= 20; f++) if (Dice.degree(s.k(), f, f, need, false, Dice.critFrom(s.k(), s.rg(), zc)) >= Dice.HIT) hits++;
        assertEquals(hits / 20.0, sp.warningStagger(s.rg(), zc, sk("Aimed Shot")), 1e-12, "a hit on 16 to 20, one die");
        assertTrue(sp.attackValueOf(s.rg(), zc, sk("Aimed Shot")) > plain, "the shot is worth more for it");
        aimAt(zc, s.tk());
        assertEquals(0.0, sp.warningStagger(s.rg(), zc, sk("Aimed Shot")), "nothing when it aims at the front");
    }

    @Test
    void secondShaftsEdgeGivesHerNextShotTheHigherOfTwo() {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of("Second Shaft", 1), null, 20);
        s.f().act(Order.skill(sk("Aimed Shot"), s.foes().get(0)));
        assertTrue(s.rg().killdraw, "Kill Draw's own state");
        assertFalse(s.rg().killfree);
        assertTrue(s.lines().contains("    Ranger's Second Shaft: the next shot keeps the higher of two"), s.lines().toString());
        assertEquals(20.0 - 6, s.rg().mana, 1e-9, "rank I gives no mana");
        assertEquals(1, Dice.rolled(s.k(), s.rg(), s.foes().get(0), sk("Aimed Shot"), false).mode());
        assertFalse(side(List.of("Trork Chieftain"), Map.of("Second Shaft", 1), null, 16).said("Second Shaft"));
        RangerTest.Side none = side(List.of("Trork Chieftain"), Map.of(), null, 20);
        none.f().act(Order.skill(sk("Aimed Shot"), none.foes().get(0)));
        assertFalse(none.rg().killdraw, "without the card a crit gives nothing");
    }

    @Test
    void secondShaftTwoGivesHalfThePaidShotsCostOnceATurn() {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of("Second Shaft", 2), null, 20);
        s.f().act(Order.skill(sk("Aimed Shot"), s.foes().get(0)));
        assertEquals(20.0 - 6 + 3, s.rg().mana, 1e-9);
        RangerTest.Side r = side(List.of("Trork Chieftain", "Trork Chieftain", "Trork Chieftain"), Map.of("Second Shaft", 2), null, 20);
        r.f().act(Order.skill(sk("Arrow Rain"), null));
        assertEquals(20.0 - 12 + 6, r.rg().mana, 1e-9, "once a turn: Arrow Rain's crit on three gives it once");
    }

    @Test
    void chainOfKillsMakesTheShotAfterAKillDrawFree() {
        RangerTest.Side s = side(List.of("Ghoul", "Ghoul"), Map.of("Chain of Kills", 1), null, 18, 3);
        Unit rg = s.rg();
        rg.killdraw = rg.killfree = true;
        assertEquals(1.0, Param.param(s.k(), rg, "KILL_FREE"));
        assertEquals(0.0, Dice.costOf(s.k(), rg, sk("Aimed Shot")));
        rg.killfree = false;
        assertEquals(6.0, Dice.costOf(s.k(), rg, sk("Aimed Shot")), "a die an edge set does not make it free");
        hold(rg, Map.of());
        rg.killfree = true;
        assertEquals(6.0, Dice.costOf(s.k(), rg, sk("Aimed Shot")), "without the card it costs what it costs");
        hold(rg, Map.of("Chain of Kills", 1));
        Unit z1 = s.foes().get(0);
        z1.hp = 1;
        rg.mana = 0.0;
        assertEquals(null, s.f().problem(Order.skill(sk("Aimed Shot"), z1)), "with no mana the free shot may be ordered");
        s.f().act(Order.skill(sk("Aimed Shot"), z1));
        assertEquals(0, z1.hp);
        assertEquals(0.0, rg.mana, 1e-9, "a free shot that kills gives back what it cost: nothing");
        assertTrue(rg.killdraw && rg.killfree, "and the next waits free again");
    }

    static boolean prey(boolean quarry, boolean byHer, boolean stag, boolean holder) {
        RangerTest.Side s = RangerTest.side(on(), 0, List.of("Trork Chieftain"), x -> {
            Unit zc = x.foes().get(0);
            zc.maxHp = 1000;
            zc.hp = 205;
            zc.stag = stag;
            if (quarry) {
                zc.quarry = 3;
                zc.quarryBy = byHer ? x.rg().slot : x.tk().slot;
            }
            hold(x.rg(), holder ? Map.of("Marked Prey", 1) : Map.of());
        }, 18, 12);
        s.f().act(Order.skill(D.strike(), s.foes().get(0)));        // the Tank's blow leaves it under a fifth: her Follow Shot
        assertTrue(s.said("Ranger: Follow Shot"), s.lines().toString());
        for (String l : s.lines()) if (l.startsWith("  Ranger Strike ")) return l.contains("crit (painted)");
        throw new AssertionError(s.lines().toString());
    }

    /** Her plain Strike (not a Follow Shot) at the Chieftain, with Marked Prey: never a painted crit. */
    static boolean plainShot(boolean quarry, boolean stag) {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of("Marked Prey", 1), x -> {
            Unit zc = x.foes().get(0);
            zc.stag = stag;
            if (quarry) {
                zc.quarry = 3;
                zc.quarryBy = x.rg().slot;
            }
        }, 12);
        s.f().act(Order.skill(D.strike(), s.foes().get(0)));
        return s.lines().get(0).contains("crit (painted)");
    }

    @Test
    void markedPreyMakesHerFollowShotACritOnHerQuarry() {
        assertTrue(prey(true, true, false, true), "on her Quarry");
        assertFalse(plainShot(true, false), "not a plain shot");
        assertFalse(prey(true, false, false, true), "not a Quarry another laid");
        assertFalse(prey(true, true, false, false), "not without the card");
    }

    @Test
    void markedPreyMakesHerFollowShotACritOnAStaggeredEnemy() {
        assertTrue(prey(false, true, true, true), "on a staggered enemy, no Quarry needed");
        assertFalse(plainShot(false, true), "not a plain shot");
        assertFalse(prey(false, true, true, false), "not without the card");
        assertFalse(prey(false, true, false, true), "not on an enemy neither staggered nor her Quarry");
    }

    static boolean heart(int face, boolean stag, String aim) {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of(), x -> {
            Unit rg = x.rg(), zc = x.foes().get(0);
            zc.stag = stag;
            if (aim != null) aimAt(zc, aim.equals("back") ? rg : x.tk());
            else zc.intents.clear();
            List<Skill> kit = new ArrayList<>(rg.kit);
            kit.replaceAll(k -> k.name.equals("Aimed Shot") ? k.evolved("Heartseeker", POOL.evo("Heartseeker").fields()) : k);
            rg.kit = List.copyOf(kit);
        }, face);
        Skill hs = s.rg().kit.stream().filter(k -> k.name.equals("Aimed Shot")).findFirst().orElseThrow();
        s.f().act(Order.skill(hs, s.foes().get(0)));
        return s.lines().get(0).contains("crit (painted)");
    }

    @Test
    void heartseekerCritsASeventeenOnAStaggeredEnemy() {
        assertTrue(heart(17, true, null));
        assertFalse(heart(16, true, null), "not a 16");
        assertFalse(heart(17, false, null), "not a 17 on an enemy that is neither");
    }

    @Test
    void heartseekerCritsASeventeenOnAnEnemyAimingAtTheBackRank() {
        assertTrue(heart(17, false, "back"));
        assertFalse(heart(16, false, "back"), "not a 16");
        assertFalse(heart(17, false, "front"), "not a 17 on one aiming at the front");
    }

    @Test
    void pinningRainStaggersEachEnemyItHitsOnFifteenOrMore() {
        for (int face : new int[]{15, 14}) {
            RangerTest.Side s = side(List.of("Ghoul", "Ghoul"), Map.of("Pinning Rain", 1), null, face);
            s.f().act(Order.skill(sk("Arrow Rain"), null));
            for (Unit g : s.foes()) assertEquals(face == 15, g.stag, face + ": " + s.lines());
        }
    }

    @Test
    void theNumberCardsMoveTheirNumbers() {
        RangerTest.Side s = side(List.of("Trork Chieftain"), Map.of(), null);
        Unit rg = s.rg(), zc = s.foes().get(0);
        int pin = Dice.rolled(s.k(), rg, zc, sk("Pinning Shot"), false).rneed();
        double mana = rg.maxMana, uses = Param.param(s.k(), rg, "POWER_USES");
        hold(rg, Map.of("Keen Fletching", 3, "Barbed Heads", 2, "Deep Quiver", 2, "Swift Nock", 2, "Steadier", 2));
        assertEquals(sk("Aimed Shot").mult * 1.3, Param.sparam(rg, sk("Aimed Shot"), "mult"), 1e-9);
        assertEquals(pin - 3, Dice.rolled(s.k(), rg, zc, sk("Pinning Shot"), false).rneed());
        assertEquals(0.0, Param.sparam(rg, sk("Pinning Shot"), "graze_kw"));
        assertEquals(mana * 1.2, rg.maxMana, 1e-9);
        assertEquals(0.3, Param.param(s.k(), rg, "FOLLOW_AT"), 1e-9);
        assertEquals(uses + 2, Param.param(s.k(), rg, "POWER_USES"), 1e-9);
        hold(rg, Map.of("Barbed Heads", 3));
        assertEquals(pin - 4, Dice.rolled(s.k(), rg, zc, sk("Pinning Shot"), false).rneed());
        assertEquals(1.0, Param.sparam(rg, sk("Pinning Shot"), "graze_kw"), "at III its Stagger lands on a graze too");
    }

    @Test
    void theFileNamesHerPiecesAndRefusesATgtAimsOtherThanBack() {
        assertEquals("Ranger", POOL.card("Warning Shot").cls());
        assertEquals("back", POOL.card("Warning Shot").paints().get(0).tgtAims());
        assertTrue(POOL.card("Second Shaft").paints().get(0).has("edge"));
        assertTrue(POOL.card("Marked Prey").paints().get(0).follow() && POOL.card("Marked Prey").paints().get(0).tgtQuarry());
        JsonObject bad = JsonParser.parseString("{\"cards\": [{\"id\": \"T\", \"cls\": \"Ranger\", \"kind\": \"up\", \"cap\": 1, \"mods\": [],"
                + " \"paints\": [{\"on\": \"own\", \"faces\": [1, 20], \"when\": \"hit\", \"if\": {\"tgt_aims\": \"front\"},"
                + " \"do\": [{\"verb\": \"crit\"}]}]}], \"evolutions\": []}").getAsJsonObject();
        IllegalArgumentException e = assertThrows(IllegalArgumentException.class, () -> Cards.read(bad, D));
        assertTrue(e.getMessage().contains("tgt_aims"), e.getMessage());
    }

    @Test
    void markedPreyFitsAtEveryLevelFromThreeWithOrWithoutQuarry() {
        Rules k = on();
        UnitDef def = D.hero("Ranger");
        for (int lv = 3; lv < 16; lv++) {
            assertTrue(CardRun.fits(k, Unit.hero(k, def, lv), POOL.card("Marked Prey"), def.carriedAt(lv, k.CARRY)), "level " + lv);
        }
    }

    @Test
    void herOffersShowHerCardsAloneNoneDeadNoneTwiceAKnotByTheThird() {
        Rules k = on();
        UnitDef def = D.hero("Ranger");
        int offers = 0, dead = 0, twice = 0, maxWait = 0, waits = 0;
        for (int seed = 0; seed < 300; seed++) {
            Rng rng = new Rng(5000 + seed);
            CardRun run = new CardRun();
            for (int lv = 2; lv < 16; lv += 2) {
                Unit p = Unit.hero(k, def, lv - 1);
                List<Skill> names = def.carriedAt(lv, k.CARRY);
                boolean could = false;
                for (Cards.Card c : POOL.cards.values()) {
                    if (!c.cls().equals("Ranger") || !c.knot() || run.held(0).containsKey(c.id())) continue;
                    boolean all = true;
                    for (String n : c.needs()) all &= run.held(0).getOrDefault(n, 0) != 0;
                    could |= all && CardRun.fits(k, p, c, names);
                }
                CardRun.Offer o = run.offer(k, POOL, p, 0, lv, names, rng);
                offers++;
                if (o == null) continue;
                for (String id : o.slots()) {
                    assertEquals("Ranger", POOL.card(id).cls());
                    if (!CardRun.fits(k, p, POOL.card(id), names)) dead++;
                }
                if (new HashSet<>(o.slots()).size() != o.slots().size()) twice++;
                if (could) {
                    waits++;
                    maxWait = Math.max(maxWait, run.knotWait.getOrDefault(0, 0));
                }
            }
        }
        assertTrue(offers >= 2000, offers + " offers");
        assertEquals(0, dead, "no dead card");
        assertEquals(0, twice, "never one card twice");
        assertTrue(waits > 100, waits + " offers where a knot could be taken");
        assertEquals(2, maxWait, "a knot is shown by the third offer it could be");
    }
}
