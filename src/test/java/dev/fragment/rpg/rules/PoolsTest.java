package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The rest of the pools (C3, ported in C4) on loaded dice, one check a piece as the model's check_d20 has them ("C3"):
 * step_count, STEP_SHIELD, covered and turn_on_holder, ANCHOR, ONRUSH_SIDE, Second Sight, Thread Turner, the verbs
 * afterglow and spread, mark and tgt_marked, rest_best_side, cleanse and overheal, share_shield.
 */
class PoolsTest {
    static final Rules K = Rules.defaults().copy();
    static final RulesData D = RulesData.defaults();

    static {
        K.set("CARDS", 1);
    }

    static final Stage ST = Run.plan(K).get(0);

    static Unit hero(String n) {
        return Unit.hero(K, D.hero(n), 9);
    }

    static Unit foe(String n) {
        boolean big = n.equals("Trork Chieftain");
        return Unit.enemy(K, D.enemy(n), ST, big ? K.BOSS : K.NORMAL, big, 4);
    }

    /** A fight of these sides on these d20s; the party's flips and sidesteps none, the enemies not wild. */
    static Fight side(List<Unit> party, List<Unit> foes, int... d20) {
        Loaded dice = new Loaded(1);
        Fight f = new Fight(K, D, party, foes, dice, new Supplies(1), new TextLog(LINES::add));
        dice.d20(d20);                  // after the fight is made: what it draws as it starts is not these
        LINES.clear();
        for (Unit p : party) {
            p.sides = 0;
            p.flips = 0;
        }
        for (Unit e : foes) e.wild = false;
        return f;
    }

    static final List<String> LINES = new ArrayList<>();

    static boolean said(String what) {
        return LINES.stream().anyMatch(l -> l.contains(what));
    }

    /** A test card "T" of the class with these rows. */
    static Cards card(String cls, String... rows) {
        return Cards.read(JsonParser.parseString("{\"cards\": [{\"id\": \"T\", \"cls\": \"" + cls + "\", \"kind\": \"up\", \"tag\": \"x\", \"cap\": 1, "
                + "\"mods\": [], \"paints\": [" + String.join(", ", rows) + "]}], \"evolutions\": []}").getAsJsonObject(), D);
    }

    @Test
    void stepCountAndShieldWall() {
        Unit tk = hero("Tank"), wr = hero("Warrior"), zt = foe("Trork Warrior");
        Fight f = side(List.of(tk, wr), List.of(zt), 10, 10, 10, 10);
        tk.mods.add(new Mod("step_count", Mod.Op.ADD, 1));
        List<Object> cov = new ArrayList<>();
        cov.add(Dice.stepsIn(K, zt, wr));
        f.attackNow(zt, List.of(wr), D.skill("Bite"));
        cov.add(Dice.stepsIn(K, zt, wr));
        f.attackNow(zt, List.of(wr), D.skill("Bite"));
        cov.add(Dice.stepsIn(K, zt, wr));
        assertEquals(java.util.Arrays.asList(tk, tk, null), cov, "Step In covers the round's first two attacks, then none");

        tk = hero("Tank");
        wr = hero("Warrior");
        zt = foe("Trork Warrior");
        f = side(List.of(tk, wr), List.of(zt), 2, 2);
        tk.mods.add(new Mod("STEP_SHIELD", Mod.Op.SET, 0.1));
        f.attackNow(zt, List.of(wr), D.skill("Bite"));
        assertTrue(LINES.contains("    Tank's Shield Wall: Warrior is shielded"), LINES.toString());
        assertEquals(0.1 * tk.maxHp, wr.shield, 1e-9);
        assertEquals(1, wr.shieldT);
    }

    @Test
    void aCoveredAttackTurnsOnTheHolder() {
        Unit tk = hero("Tank"), wr = hero("Warrior"), zt = foe("Trork Warrior");
        Fight f = side(List.of(tk, wr), List.of(zt), 5, 5);
        f.pool(card("Tank", "{\"on\": \"foe_any\", \"faces\": [1, 10], \"when\": \"any\", \"if\": {\"covered\": true}, \"do\": [{\"verb\": \"turn_on_holder\"}]}"));
        tk.cards.put("T", 1);
        f.attackNow(zt, List.of(wr), D.skill("Bite"));
        assertTrue(said("attack turns on Tank"), LINES.toString());
        assertTrue(LINES.stream().anyMatch(l -> l.startsWith("  Trork Warrior Bite Tank")), LINES.toString());
    }

    @Test
    void anchor() {
        Unit tk = hero("Tank"), wr = hero("Warrior"), mg = hero("Mage"), zt = foe("Trork Warrior");
        side(List.of(tk, wr, mg), List.of(zt));
        double plain = Dice.damage(K, zt, wr, D.skill("Bite"));
        tk.mods.add(new Mod("ANCHOR", Mod.Op.ADD, 0.2));
        tk.guard = true;
        wr.hp = wr.maxHp / 2;
        assertSame(wr, Dice.beside(tk));
        assertEquals(0.8, Dice.damage(K, zt, wr, D.skill("Bite")) / plain, 1e-9);
        tk.guard = false;
        assertEquals(1.0, Dice.damage(K, zt, wr, D.skill("Bite")) / plain, 1e-9);
    }

    @Test
    void onrushGivesASidestepBack() {
        Unit wr = hero("Warrior"), z = foe("Zombie");
        Fight f = new Fight(K, D, List.of(wr), List.of(z), new Loaded(1).d20(20, 1), new Supplies(1), FightLog.NONE);
        wr.mods.add(new Mod("ONRUSH_SIDE", Mod.Op.SET, 1));
        assertSame(wr, f.advance());
        assertEquals(Fight.Ask.ONRUSH, f.asks());
        wr.sides = 0;
        f.onrush(true);
        assertEquals(1, wr.sides);
    }

    @Test
    void secondSight() {
        Unit hl = hero("Healer"), br = Unit.ally(K, D.ally("Bear"), 9), zb = foe("Trork Warrior");
        Fight f = side(List.of(hl, br), List.of(zb), 2);
        hl.flips = 2;
        zb.hp = 1;
        hl.mods.add(new Mod("ALLY_FLIPS", Mod.Op.ADD, 1));
        hl.mods.add(new Mod("ALLY_FLIP_D4", Mod.Op.ADD, 1));
        f.attackNow(br, List.of(zb), D.strike());
        assertEquals(Fight.Ask.FLIP, f.asks());
        assertEquals(Fight.Turning.ALLY, f.turning());
        assertSame(hl, f.waiting());
        f.flip(f.turnDie());
        assertEquals(List.of(1, 1, 0), List.of(hl.flips, hl.allyFlipsUsed, zb.hp));
        assertTrue(br.d4Owed, "ALLY_FLIP_D4: a d4 on its next roll");
        assertTrue(LINES.contains("    Healer's Second Sight: Bear's 2 becomes a 19"), LINES.toString());
        assertTrue(said("rolls 19, Healer flips a 2"), LINES.toString());

        hl = hero("Healer");
        br = Unit.ally(K, D.ally("Bear"), 9);
        zb = foe("Trork Warrior");
        f = side(List.of(hl, br), List.of(zb), 2);
        hl.flips = 2;
        zb.hp = 1;
        f.attackNow(br, List.of(zb), D.strike());
        assertEquals(Fight.Ask.NONE, f.asks(), "a Healer without the card turns nothing");
        assertEquals(2, hl.flips);
    }

    @Test
    void threadTurner() {
        Unit hl = hero("Healer"), wr = hero("Warrior"), zt = foe("Trork Chieftain");
        Fight f = side(List.of(hl, wr), List.of(zt), 17, 17);
        hl.flips = 1;
        hl.mods.add(new Mod("FOE_FLIP", Mod.Op.SET, 1));
        wr.hp = 30;
        f.attackNow(zt, List.of(wr), D.skill("Crush"));
        assertEquals(Fight.Turning.FOE, f.turning(), LINES.toString());
        f.flip(f.turnDie());
        assertEquals(0, hl.flips);
        assertEquals(30, wr.hp, "the turned die misses");
        assertTrue(LINES.contains("    Healer's Thread Turner: Trork Chieftain's 17 becomes a 4"), LINES.toString());
        assertTrue(LINES.stream().anyMatch(l -> l.contains("Crush Warrior") && l.endsWith("a miss")), LINES.toString());
    }

    /** The model's turned() (TT, Dec 17): the Chieftain's Crush on the Warrior, the Healer's Thread Turner, the Tank's cover or none. */
    static List<String> turned(boolean covered, int... dice) {
        Unit tk = hero("Tank"), wr = hero("Warrior"), hl = hero("Healer"), zt = foe("Trork Chieftain");
        Fight f = side(List.of(tk, wr, hl), List.of(zt), dice);
        for (Unit p : List.of(tk, wr, hl)) p.steppers = covered ? List.of(tk) : List.of();
        hl.flips = 1;
        hl.mods.add(new Mod("FOE_FLIP", Mod.Op.SET, 1));
        wr.hp = 10;
        f.attackNow(zt, List.of(wr), D.skill("Crush"));
        if (f.asks() == Fight.Ask.FLIP) f.flip(f.turnDie());
        List<String> out = new ArrayList<>();
        for (String l : LINES) if (l.contains("Thread Turner") || l.contains("Crush Warrior")) out.add(l);
        return out;
    }

    @Test
    void threadTurnerReadsTheTurnedRollWithItsOwnTerms() {
        List<String> c = turned(true, 20, 17);
        assertEquals("    Healer's Thread Turner: Trork Chieftain's 17 becomes a 4", c.get(0));
        assertTrue(c.get(1).contains(": rolls 20/4,") && c.get(1).endsWith("a miss"), "a covered 20/17 turned still reads the lower die: " + c);
        List<String> u = turned(false, 17);
        assertEquals("    Healer's Thread Turner: Trork Chieftain's 17 becomes a 4", u.get(0));
        assertTrue(u.get(1).contains(": rolls 4,") && u.get(1).endsWith("a miss"), "an uncovered 17 turned reads 4: " + u);
    }

    @Test
    void theVerbAfterglowAndSpreadOnIt() {
        Unit tk = hero("Tank"), mg = hero("Mage"), z = foe("Zombie"), z2 = foe("Zombie");
        Fight f = side(List.of(tk, mg), List.of(z, z2), 15);
        f.pool(card("Mage", "{\"on\": \"own\", \"faces\": [15, 20], \"when\": \"hit\", \"if\": {\"skill\": [\"Strike\"]}, \"do\": [{\"verb\": \"afterglow\"}]}"));
        mg.cards.put("T", 1);
        f.attackNow(mg, List.of(z), D.strike());
        assertTrue(LINES.stream().anyMatch(l -> l.contains("Afterglow,") && l.contains("more on")), LINES.toString());
        f = side(List.of(tk = hero("Tank"), mg = hero("Mage")), List.of(z = foe("Zombie"), z2 = foe("Zombie")), 14);
        f.pool(card("Mage", "{\"on\": \"own\", \"faces\": [15, 20], \"when\": \"hit\", \"if\": {\"skill\": [\"Strike\"]}, \"do\": [{\"verb\": \"afterglow\"}]}"));
        mg.cards.put("T", 1);
        f.attackNow(mg, List.of(z), D.strike());
        assertFalse(said("Afterglow"), "not below its faces");

        String glow = "{\"on\": \"own\", \"faces\": [1, 20], \"when\": \"hit\", \"if\": {\"skill\": [\"Strike\"]}, \"do\": [{\"verb\": \"afterglow\"}]}";
        String spread = "{\"on\": \"own\", \"faces\": [1, 20], \"when\": \"hit\", \"if\": {\"afterglow\": true, \"tgt_status\": [\"burn\"]}, \"do\": [{\"verb\": \"spread\", \"s\": [\"burn\"]}]}";
        f = side(List.of(tk = hero("Tank"), mg = hero("Mage")), List.of(z = foe("Zombie"), z2 = foe("Zombie")), 15);
        f.pool(card("Mage", glow, spread));
        mg.cards.put("T", 1);
        z.burnT = 2;
        z.burnD = 10.0;
        f.attackNow(mg, List.of(z), D.strike());
        assertEquals(List.of(2, 10.0, 2), List.of(z2.burnT, z2.burnD, z.burnT), LINES.toString());
        f = side(List.of(tk = hero("Tank"), mg = hero("Mage")), List.of(z = foe("Zombie"), z2 = foe("Zombie")), 15);
        f.pool(card("Mage", spread));
        mg.cards.put("T", 1);
        z.burnT = 2;
        z.burnD = 10.0;
        f.attackNow(mg, List.of(z), D.strike());
        assertEquals(0, z2.burnT, "not on a blow that is no Afterglow");
    }

    @Test
    void grudge() {
        String mark = "{\"on\": \"foe_any\", \"faces\": [15, 20], \"when\": \"hit\", \"if\": {\"at\": \"self\"}, \"do\": [{\"verb\": \"mark\"}]}";
        String more = "{\"on\": \"own\", \"faces\": [1, 20], \"when\": \"hit\", \"if\": {\"tgt_marked\": true}, \"do\": [{\"verb\": \"more\", \"x\": 0.3}, {\"verb\": \"unmark\"}]}";
        Unit wr = hero("Warrior"), zt = foe("Trork Warrior");
        Fight f = side(List.of(wr), List.of(zt), 16, 15);
        f.pool(card("Warrior", mark, more));
        wr.cards.put("T", 1);
        f.attackNow(zt, List.of(wr), D.skill("Bite"));
        assertTrue(zt.marks.contains(wr.slot), "an enemy that hits him on 16 is marked: " + LINES);
        LINES.clear();
        f.attackNow(wr, List.of(zt), D.strike());
        int dealt = dealt(LINES);
        assertFalse(zt.marks.contains(wr.slot), "his next hit spends it");
        Unit wr2 = hero("Warrior"), zt2 = foe("Trork Warrior");
        Fight g = side(List.of(wr2), List.of(zt2), 15);
        g.attackNow(wr2, List.of(zt2), D.strike());
        assertEquals(Math.max(1, Stats.round(dealt(LINES) * 1.3)), dealt);

        wr = hero("Warrior");
        zt = foe("Trork Warrior");
        f = side(List.of(wr), List.of(zt), 14);
        f.pool(card("Warrior", mark, more));
        wr.cards.put("T", 1);
        f.attackNow(zt, List.of(wr), D.skill("Bite"));
        assertFalse(zt.marks.contains(wr.slot), "a hit on 14 marks nothing");
    }

    static int dealt(List<String> lines) {
        for (String l : lines) if (l.contains(" for ")) return Integer.parseInt(l.split(" for ")[1].split(" ")[0]);
        throw new AssertionError(lines.toString());
    }

    @Test
    void restBestSide() {
        Unit wr = hero("Warrior"), za = foe("Zombie"), zb = foe("Zombie");
        Fight f = side(List.of(wr), List.of(za, zb), 3);
        Skill cleave = D.skill("Cleave").evolved("Whirling Edge", Cards.defaults().evo("Whirling Edge").fields());
        Roll r = f.attackNow(wr, List.of(za, zb), cleave);
        assertEquals(List.of(3, 18), List.of(r.readings.get(0).kept, r.readings.get(1).kept));
        assertTrue(said("reads a 18"), LINES.toString());
    }

    @Test
    void greenMendAndKeepwall() {
        Unit hl = hero("Healer"), wr = hero("Warrior"), z = foe("Zombie");
        Fight f = side(List.of(hl, wr), List.of(z));
        Skill green = D.skill("Mend").evolved("Green Mend", Cards.defaults().evo("Green Mend").fields());
        hl.kit = List.of(D.strike(), green);
        hl.mana = hl.maxMana;
        wr.hp = wr.maxHp - 1;
        wr.burnT = 2;
        wr.chill = 2;
        f.actAs(hl, Order.skill(green, wr));
        assertEquals(List.of(0, 0, wr.maxHp), List.of(wr.burnT, wr.chill, wr.hp));
        assertEquals(0.1 * wr.maxHp, wr.shield, 1e-6);

        Unit tk = hero("Tank"), w2 = hero("Warrior"), mg = hero("Mage");
        f = side(List.of(tk, w2, mg), List.of(foe("Zombie")));
        Skill keep = D.skill("Bulwark").evolved("Keepwall", Cards.defaults().evo("Keepwall").fields());
        tk.kit = List.of(D.strike(), keep);
        tk.mana = tk.maxMana;
        w2.hp = w2.maxHp / 2;
        f.actAs(tk, Order.skill(keep, null));
        assertEquals(tk.shield * 0.5, w2.shield, 1e-6);
        assertNull(null);
    }
}
