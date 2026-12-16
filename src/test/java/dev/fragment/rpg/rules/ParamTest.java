package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.lang.reflect.Field;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * One parameter lookup per unit (the model's param, ustat and sparam, commit 90e4eb1 of Dec 16). Every expected number
 * below was printed by the model itself (/home/claude/wt/m1/rules, rules_d20 at 90e4eb1, Python's repr), and Java must
 * give it to the last digit: assertEquals with no tolerance.
 */
class ParamTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();

    private static Unit hero(String name, int level) {
        return Unit.hero(K, D.hero(name), level);
    }

    private static Unit zombie() {
        return Unit.enemy(K, D.enemy("Zombie"), Run.plan(K).get(0), K.NORMAL, false, 1);
    }

    @Test
    void aUnitWithNoModifiersReadsExactlyTheRulesNumbers() throws ReflectiveOperationException {
        Unit mage = hero("Mage", 9);
        for (String key : Param.KEYS) {
            Field f = Rules.class.getField(key);
            assertEquals(f.getDouble(K), Param.param(K, mage, key), key);
            assertEquals(f.getDouble(K), Param.param(K, null, key), key + ", no unit");
        }
        for (String name : List.of("Strike", "Fireball", "Frost Bolt", "Lava Wave", "Bite", "Mend", "Bulwark", "Taunt", "Rally", "Daybreak")) {
            Skill s = D.skill(name);
            assertEquals(s.mult, Param.sparam(mage, s, "mult"), name);
            assertEquals(s.cost, Param.sparam(mage, s, "cost"), name);
            assertEquals(s.turns, Param.sparam(mage, s, "turns"), name);
            assertEquals(s.chance, Param.sparam(mage, s, "chance"), name);
            assertArrayEquals(new double[]{s.mult, 1.0}, Param.sparts(mage, s, "mult"), name);
        }
        assertEquals(0.0, Param.ustat(mage, "taken", 0.0));
        assertEquals(1.0, Param.ustat(mage, "flow", 1.0));
        assertThrows(IllegalArgumentException.class, () -> Param.param(K, mage, "RAISE"), "a held draft has no number in Java");
        assertThrows(IllegalArgumentException.class, () -> Param.param(K, mage, "BONUS"), "the die's numbers stay plain");
    }

    @Test
    void addsThenEachMulAndTheLastSetAsTheModelWorksThem() {
        Unit mage = hero("Mage", 9);
        mage.mods.addAll(List.of(Mod.add("ECHO", 0.1), Mod.mul("ECHO", 2.0), Mod.add("ECHO", 0.15)));
        assertEquals(1.5, Param.param(K, mage, "ECHO"), "(0.5 + 0.1 + 0.15) * 2");
        mage.mods.addAll(List.of(Mod.set("ECHO", 0.3), Mod.set("ECHO", 0.2)));
        assertEquals(0.2, Param.param(K, mage, "ECHO"), "the last set wins");
        assertEquals(K.ECHO, Param.param(K, hero("Mage", 9), "ECHO"), "another unit's numbers are its own");
        mage.mods.clear();
        mage.mods.addAll(List.of(Mod.mul("GRIT", 1.1), Mod.add("GRIT", 0.05), Mod.mul("GRIT", 0.9), Mod.add("GRIT", 0.01), Mod.add("ECHO", 1)));
        assertEquals(0.2574, Param.param(K, mage, "GRIT"));
        mage.mods.clear();
        mage.mods.addAll(List.of(Mod.add("VIGIL", 0.07), Mod.mul("VIGIL", 1.3)));
        assertEquals(0.8709999999999999, Param.param(K, mage, "VIGIL"));
        assertArrayEquals(new double[]{0.6699999999999999, 1.3}, Param.pparts(K, mage, "VIGIL"));
        mage.mods.clear();
        mage.mods.add(Mod.add("PAYBACK", 2));
        assertEquals(7.0, Param.param(K, mage, "PAYBACK"));
    }

    @Test
    void aSkillsFieldsBySkillKindElementAndAll() {
        Unit mage = hero("Mage", 9), z = zombie();
        Skill fireball = D.skill("Fireball"), frost = D.skill("Frost Bolt");
        assertEquals(37.696000000000005, Dice.damage(K, mage, z, fireball), "the model's damage with no modifier");
        mage.mods.add(Mod.mul("mult@element:fire", 1.10));
        assertEquals(41.46560000000001, Dice.damage(K, mage, z, fireball), "10% more on a fire spell");
        assertEquals(32.983999999999995, Dice.damage(K, mage, z, frost), "none on the others");
        mage.mods.clear();
        mage.mods.addAll(List.of(Mod.add("mult@Fireball", 0.2), Mod.mul("mult@all", 1.05), Mod.mul("mult@kind:attack", 0.97)));
        assertEquals(43.192548, Dice.damage(K, mage, z, fireball), "the stat times the base, then the muls");
        assertEquals(1.8333, Param.sparam(mage, fireball, "mult"));
        assertArrayEquals(new double[]{1.8, 1.0185}, Param.sparts(mage, fireball, "mult"));
        mage.mods.clear();
        mage.mods.addAll(List.of(Mod.add("turns@Frost Bolt", 1), Mod.add("cost@kind:attack", -2), Mod.set("chance@all", 1.0)));
        assertEquals(3.0, Param.sparam(mage, frost, "turns"));
        assertEquals(8.0, Param.sparam(mage, fireball, "cost"));
        assertEquals(1.0, Param.sparam(mage, frost, "chance"));
    }

    @Test
    void aUnitsOwnStatsAndWhatItTakes() {
        Unit wall = hero("Tank", 9), z = zombie();
        Skill bite = D.skill("Bite");
        assertEquals(13.532399999999999, Dice.damage(K, z, wall, bite));
        assertEquals(16, wall.armour);
        assertEquals(2, wall.flipsMax);
        assertEquals(144, wall.maxHp);
        wall.mods.addAll(List.of(Mod.add("taken", 0.25), Mod.add("armour", -2), Mod.set("flips", 0), Mod.mul("max_hp", 1.5)));
        wall.restat();
        assertEquals(10.149299999999998, Dice.damage(K, z, wall, bite), "a quarter less taken");
        assertEquals(14, wall.armour);
        assertEquals(0, wall.flipsMax);
        assertEquals(216, wall.maxHp);
        assertEquals(216, wall.hp, "at full, it stays full");
        wall.mods.add(Mod.mul("ward", 1.1));
        assertThrows(IllegalArgumentException.class, wall::restat, "Java keeps Ward whole");
    }

    /** The Vigil's mend takes the modifiers' mul too, in the model's order: magic * VIGIL * mul (8, printed by the model). */
    @Test
    void theVigilsMendTakesItsMulInTheModelsOrder() {
        Unit tank = hero("Tank", 1), healer = hero("Healer", 1), zombie = zombie();
        healer.mods.addAll(List.of(Mod.mul("VIGIL", 1.25), Mod.add("VIGIL", 0.03)));
        Skill bite = D.skill("Bite");
        Fight f = new Fight(K, D, List.of(tank, healer), List.of(zombie), new Loaded(1).d20(1, 1, 20).d20(16), new Supplies(1), null);
        zombie.intents.clear();
        zombie.intents.add(new Intent(bite, tank));
        int dmg = Stats.round(Dice.damage(K, zombie, tank, bite));
        tank.hp = Stats.round(K.VIGIL_AT * tank.maxHp) + dmg - 2;
        int left = tank.hp - dmg;
        f.advance();
        assertEquals(1, f.result.vigils);
        assertEquals(10.0, healer.magic);
        assertEquals(left + 8, tank.hp, "int(10.0 * 0.63 * 1.25 + 0.5)");
    }
}
