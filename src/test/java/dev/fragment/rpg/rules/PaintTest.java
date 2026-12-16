package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

/**
 * Paint on loaded dice: one test a verb and a condition, and the stacking rule, as the model's check_d20 ("paint on
 * loaded dice") has them, each with a test card "T" of its own (not in the file). A hero behind a Tank strikes a big
 * enemy with its die loaded to a face; Fight reads the card's rows where the model does.
 */
class PaintTest {
    private static final Rules K = Rules.defaults().copy();
    private static final RulesData D = RulesData.defaults();

    static {
        K.set("CARDS", 1);
    }

    private static String row(String verbs, String faces, String when, String cond) {
        return "{\"on\": \"own\", \"faces\": " + faces + ", \"when\": \"" + when + "\"" + (cond == null ? "" : ", \"if\": " + cond)
                + ", \"do\": " + verbs + "}";
    }

    private static String row(String verbs) {
        return row(verbs, "[1, 20]", "hit", null);
    }

    private static Cards pool(String cls, String... rows) {
        String json = "{\"cards\": [{\"id\": \"T\", \"cls\": \"" + cls + "\", \"kind\": \"up\", \"tag\": \"x\", \"cap\": 1, \"mods\": [], \"paints\": ["
                + String.join(", ", rows) + "]}], \"evolutions\": []}";
        return Cards.read(JsonParser.parseString(json).getAsJsonObject(), D);
    }

    /** What one blow left: the holder, the Tank, the target, the enemy beside it, the log. */
    record Blow(Unit a, Unit t, Unit z, Unit z2, List<String> lines) {
        int dealt() {
            for (String l : lines) if (l.startsWith("  " + a.name + " ") && l.contains(" for ")) return Integer.parseInt(l.split(" for ")[1].split(" ")[0]);
            throw new AssertionError("no blow in " + lines);
        }

        long fired() {
            return lines.stream().filter(l -> l.contains("'s T:")).count();
        }
    }

    private static Blow blow(String cls, Cards pool, String skill, int face, Consumer<Blow> prep, boolean holder, String foe) {
        Unit t = Unit.hero(K, D.hero("Tank"), 9), a = Unit.hero(K, D.hero(cls), 9);
        Stage st = Run.plan(K).get(0);
        boolean big = foe.equals("Trork Chieftain");
        Unit z = Unit.enemy(K, D.enemy(foe), st, big ? K.BOSS : K.NORMAL, big, 1), z2 = Unit.enemy(K, D.enemy("Zombie"), st, K.NORMAL, false, 1);
        List<String> lines = new ArrayList<>();
        // the holder first (20), then the others: the order's dice, then the blow's die
        Fight f = new Fight(K, D, List.of(t, a), List.of(z, z2), new Loaded(1).d20(1, 20, 1, 1).d20(face), new Supplies(1), new TextLog(lines::add));
        f.pool(pool);
        a.flips = 0;
        a.mana = 30.0;
        a.sides = 0;
        if (holder) a.cards.put("T", 1);
        if (!a.kit.contains(D.skill(skill))) a.kit = List.of(D.strike(), D.skill(skill));     // on its bar, whatever it let go
        Blow b = new Blow(a, t, z, z2, lines);
        if (prep != null) prep.accept(b);
        assertSame(a, f.advance());
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(false);
        lines.clear();
        f.act(Order.skill(D.skill(skill), z));
        return b;
    }

    private static Blow blow(String cls, Cards pool, String skill, int face) {
        return blow(cls, pool, skill, face, null, true, "Trork Chieftain");
    }

    private static Blow warrior(String... rows) {
        return blow("Warrior", pool("Warrior", rows), "Strike", 15);
    }

    private static final int PLAIN = blow("Warrior", pool("Warrior"), "Strike", 15).dealt();

    @Test
    void moreAndItsStacking() {
        assertEquals(Math.max(1, Stats.round(PLAIN * 1.5)), warrior(row("[{\"verb\": \"more\", \"x\": 0.5}]")).dealt());
        assertEquals(Math.max(1, Stats.round(PLAIN * 1.5)), warrior(row("[{\"verb\": \"more\", \"x\": 0.3}]"), row("[{\"verb\": \"more\", \"x\": 0.5}]")).dealt(),
                "two more on one target keep the larger, never the sum");
    }

    @Test
    void critReadsAHitAsACrit() {
        Blow b = warrior(row("[{\"verb\": \"crit\"}]"));
        assertTrue(b.lines.get(0).contains("crit (painted)"), b.lines.get(0));
        assertEquals(Math.max(1, Stats.round(Dice.damage(K, b.a, b.z, D.strike()) * Dice.critMult(K, b.a, 15))), b.dealt());
    }

    @Test
    void statusOnTheTargetOrBesideIt() {
        assertEquals(2, warrior(row("[{\"verb\": \"status\", \"s\": \"chill\", \"turns\": 2}]")).z.chill);
        Blow b = warrior(row("[{\"verb\": \"status\", \"s\": \"burn\", \"turns\": 2, \"who\": \"beside\"}]"));
        assertEquals(0, b.z.burnT);
        assertEquals(2, b.z2.burnT, "who beside: the enemy next to it in its rank");
    }

    private static void burning(Blow b) {
        b.z.burnT = 2;
        b.z.burnD = 10.0;
    }

    @Test
    void tickAndEnd() {
        Blow b = blow("Warrior", pool("Warrior", row("[{\"verb\": \"tick\"}]")), "Strike", 15, PaintTest::burning, true, "Trork Chieftain");
        assertEquals(1, b.z.burnT);
        assertEquals(PLAIN + 10, b.z.maxHp - b.z.hp, "one Burn now, a turn shorter");
        b = blow("Warrior", pool("Warrior", row("[{\"verb\": \"end\", \"s\": [\"burn\", \"chill\"]}]")), "Strike", 15, x -> {
            burning(x);
            x.z.chill = 2;
        }, true, "Trork Chieftain");
        assertEquals(0, b.z.burnT);
        assertEquals(0, b.z.chill);
    }

    @Test
    void goadAndSkip() {
        Blow b = blow("Tank", pool("Tank", row("[{\"verb\": \"goad\", \"turns\": 1}]")), "Strike", 15,
                x -> x.z.intents.add(new Intent(D.skill("Crush"), x.t)), true, "Trork Chieftain");
        assertSame(b.a, b.z.goadBy);
        assertEquals(1, b.z.goadN);
        assertSame(b.a, b.z.intents.get(0).target, "its shown attack says so");
        assertEquals(1, warrior(row("[{\"verb\": \"skip\", \"turns\": 1}]")).z.skip);
    }

    @Test
    void mendD4AndMana() {
        Blow b = blow("Warrior", pool("Warrior", row("[{\"verb\": \"mend\", \"who\": \"most_hurt\", \"of\": \"dmg\", \"x\": 0.5}]")), "Strike", 15,
                x -> x.t.hp = 10, true, "Trork Chieftain");
        assertEquals(10 + Stats.round(PLAIN * 0.5), b.t.hp);
        b = blow("Warrior", pool("Warrior", row("[{\"verb\": \"d4\", \"who\": \"most_hurt\"}]")), "Strike", 15, x -> x.t.hp = 10, true, "Trork Chieftain");
        assertTrue(b.t.d4Owed);
        b = blow("Mage", pool("Mage", row("[{\"verb\": \"mana\", \"of\": \"max\", \"x\": 0.1}]")), "Fireball", 15);
        double cost = D.skill("Fireball").cost;
        assertEquals(Math.min(b.a.maxMana, Math.min(b.a.maxMana, 30.0 + b.a.flow) - cost + 0.1 * b.a.maxMana), b.a.mana, 1e-9, "its turn's Flow, the cost, then a tenth of its mana");
    }

    @Test
    void aD4OwedIsDrawnWithTheRollItSitsOnOnce() {
        Unit t = Unit.hero(K, D.hero("Tank"), 9), z = Unit.enemy(K, D.enemy("Zombie"), Run.plan(K).get(0), K.NORMAL, false, 1);
        List<String> lines = new ArrayList<>();
        Fight f = new Fight(K, D, List.of(t), List.of(z), new Loaded(1).d20(20, 1).d20(12).d4(3), new Supplies(1), new TextLog(lines::add));
        t.flips = 0;
        t.d4Owed = true;
        assertSame(t, f.advance());
        lines.clear();
        f.act(Order.skill(D.strike(), z));
        assertTrue(lines.get(0).contains("rolls 12 +3"), lines.get(0));
        assertFalse(t.d4Owed);
    }

    @Test
    void strikeOnAKill() {
        Blow b = blow("Warrior", pool("Warrior", row("[{\"verb\": \"strike\", \"at\": \"another\"}]", "[1, 20]", "kill", null)), "Strike", 15,
                x -> x.z.hp = 1, true, "Trork Chieftain");
        assertTrue(b.lines.stream().anyMatch(l -> l.equals("  Warrior: a free Strike")), b.lines.toString());
        assertTrue(b.lines.stream().anyMatch(l -> l.startsWith("  Warrior Strike Zombie")), "at another enemy");
    }

    @Test
    void loseActionOnAChilledEnemysLowDie() {
        for (int[] c : new int[][]{{1, 2, 1}, {0, 2, 0}, {1, 3, 0}}) {
            boolean chilled = c[0] == 1;
            Unit m = Unit.hero(K, D.hero("Mage"), 9), t = Unit.hero(K, D.hero("Tank"), 9);
            Unit z = Unit.enemy(K, D.enemy("Trork Warrior"), Run.plan(K).get(0), K.NORMAL, false, 1);
            List<String> lines = new ArrayList<>();
            Fight f = new Fight(K, D, List.of(t, m), List.of(z), new Loaded(1).d20(1, 1, 20).d20(c[1]).d4(1), new Supplies(1), new TextLog(lines::add));
            f.pool(pool("Mage", "{\"on\": \"foe_any\", \"faces\": [1, 2], \"when\": \"any\", \"if\": {\"att_status\": \"chill\"}, \"do\": [{\"verb\": \"lose_action\"}]}"));
            m.cards.put("T", 1);
            t.sides = 0;
            z.wild = false;
            if (chilled) z.chill = 2;
            z.intents.clear();
            z.intents.add(new Intent(D.skill("Bite"), t));
            f.advance();
            boolean lost = lines.stream().anyMatch(l -> l.contains("'s T: Trork Warrior loses its action"));
            assertEquals(c[2] == 1, lost, "chilled " + chilled + ", die " + c[1] + ": " + lines);
        }
    }

    @Test
    void theConditions() {
        String skip = "[{\"verb\": \"skip\"}]";
        assertEquals(1, blow("Warrior", pool("Warrior", row(skip, "[16, 20]", "hit", null)), "Strike", 16).fired(), "faces: 16 fires");
        assertEquals(0, blow("Warrior", pool("Warrior", row(skip, "[16, 20]", "hit", null)), "Strike", 15).fired(), "15 does not");
        assertEquals(0, warrior(row(skip, "[1, 20]", "crit", null)).fired(), "when crit: not on a hit");
        assertEquals(1, warrior(row(skip, "[1, 20]", "hit", "{\"skill\": [\"Strike\"]}")).fired(), "skill");
        assertEquals(0, warrior(row(skip, "[1, 20]", "hit", "{\"skill\": [\"Heavy Blow\"]}")).fired(), "skill");
        assertEquals(1, blow("Mage", pool("Mage", row(skip, "[1, 20]", "hit", "{\"reach\": \"spell\"}")), "Fireball", 15).fired(), "reach");
        assertEquals(0, warrior(row(skip, "[1, 20]", "hit", "{\"reach\": \"spell\"}")).fired(), "reach");
        assertEquals(1, blow("Mage", pool("Mage", row(skip, "[1, 20]", "hit", "{\"element\": \"fire\"}")), "Fireball", 15).fired(), "element");
        assertEquals(0, blow("Mage", pool("Mage", row(skip, "[1, 20]", "hit", "{\"element\": \"fire\"}")), "Frost Bolt", 15).fired(), "element");
        assertEquals(0, warrior(row(skip, "[1, 20]", "hit", "{\"target\": \"all\"}")).fired(), "target");
        Cards burn = pool("Mage", row(skip, "[1, 20]", "hit", "{\"tgt_status\": [\"burn\"]}"));
        assertEquals(1, blow("Mage", burn, "Fireball", 15, PaintTest::burning, true, "Trork Chieftain").fired(), "tgt_status: burning before");
        assertEquals(0, blow("Mage", burn, "Fireball", 15).fired(), "tgt_status: not burnt by this blow's own rider");
        Cards undead = pool("Warrior", row(skip, "[1, 20]", "hit", "{\"tgt_kind\": \"undead\"}"));
        assertEquals(1, blow("Warrior", undead, "Strike", 15, null, true, "Zombie").fired(), "tgt_kind");
        assertEquals(0, blow("Warrior", undead, "Strike", 15).fired(), "tgt_kind");
        assertEquals(0, blow("Warrior", pool("Warrior", row("[{\"verb\": \"mana\", \"of\": \"max\", \"x\": 0.1}]", "[1, 20]", "kill", "{\"afterglow\": true}")),
                "Strike", 15, x -> x.z.hp = 1, true, "Trork Chieftain").fired(), "afterglow: not on the blow itself");
        assertEquals(0, blow("Warrior", pool("Warrior", row(skip)), "Strike", 15, null, false, "Trork Chieftain").z.skip, "no card held: nothing fires");
    }

    @Test
    void onceAFight() {
        Cards once = pool("Warrior", row("[{\"verb\": \"skip\"}]", "[1, 20]", "hit", "{\"once\": \"fight\"}"));
        Unit t = Unit.hero(K, D.hero("Tank"), 9), a = Unit.hero(K, D.hero("Warrior"), 9);
        Stage st = Run.plan(K).get(0);
        Unit z = Unit.enemy(K, D.enemy("Trork Chieftain"), st, K.BOSS, true, 1);
        List<String> lines = new ArrayList<>();
        Fight f = new Fight(K, D, List.of(t, a), List.of(z), new Loaded(1).d20(1, 20, 1).d20(15).d20(15), new Supplies(1), new TextLog(lines::add));
        f.pool(once);
        a.flips = 0;
        a.cards.put("T", 1);
        f.advance();
        if (f.asks() == Fight.Ask.ONRUSH) f.onrush(true);
        f.act(Order.skill(D.strike(), z));
        f.act(Order.skill(D.strike(), z));          // the Onrush's second action: the same fight
        assertEquals(1, lines.stream().filter(l -> l.contains("'s T:")).count(), lines.toString());
    }

    /** The file itself: every name known, and one the rules do not know refuses it (the model's card_errors). */
    @Test
    void theCardFile() {
        Cards c = Cards.defaults();
        assertEquals(50, c.cards.size());           // (C6) the Ranger's ten and two since C5
        assertEquals(10, c.evos.size());
        JsonObject bad = JsonParser.parseString("{\"cards\": [{\"id\": \"T\", \"cls\": \"Mage\", \"kind\": \"up\", \"cap\": 1, \"mods\": [{\"key\": \"mult@colour:red\", \"mul\": [1.1]}], \"paints\": []}], \"evolutions\": []}").getAsJsonObject();
        try {
            Cards.read(bad, D);
            throw new AssertionError("a key the rules do not know was taken");
        } catch (IllegalArgumentException e) {
            assertTrue(e.getMessage().contains("colour"), e.getMessage());
        }
    }
}
