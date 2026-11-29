package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * Prompt P1, test a: the formulas against the tables of the design doc's Rules v0 tab (docs/design/rules-v0.md). Every
 * expected number here is typed from the tab, not read from rules.json, so a data file that drifts from the tab fails.
 */
class FormulasTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final double EPS = 1e-9;

    private static int sum(int[] a) {
        int t = 0;
        for (int x : a) t += x;
        return t;
    }

    private static Unit hero(String name, int level) {
        return Unit.hero(K, D.hero(name), level);
    }

    private static Unit zombie() {
        return Unit.enemy(K, D.enemy("Zombie"), 1, K.NORMAL, 1, 1);
    }

    private static List<String> names(List<Skill> skills) {
        List<String> out = new ArrayList<>();
        for (Skill s : skills) out.add(s.name);
        return out;
    }

    // ---- "Units and stats"

    @Test
    void pointsAtALevel() {
        for (int level : new int[]{1, 2, 5, 10, 15}) {
            int after = level - 1;
            assertEquals(22 + 2 * after + after, sum(hero("Mage", level).attrs), "hero, level " + level);
            assertEquals(21 + 2 * after + after, sum(Unit.ally(K, D.ally("Bear"), level).attrs), "ally, level " + level);
            assertEquals(18 + 3 * after, sum(Unit.enemy(K, D.enemy("Zombie"), level, K.NORMAL, 1, 1).attrs), "enemy, level " + level);
        }
    }

    @Test
    void pointsAreSharedByWeightThenByLargestRemainder() {
        assertArrayEquals(new int[]{1, 7, 3, 3, 6, 2}, hero("Mage", 1).attrs);
        // 34 points on the Warrior's weights: whole parts 10, 1, 6, 7, 3, 4, and one each to Might .82, Vitality .73, Luck .64
        assertArrayEquals(new int[]{11, 1, 6, 8, 3, 5}, Stats.alloc(34, new int[]{7, 1, 4, 5, 2, 3}));
        assertArrayEquals(new int[]{5, 0, 2, 7, 2, 2}, zombie().attrs);
        // a tie goes to the earlier attribute
        assertArrayEquals(new int[]{1, 1, 1, 1, 0, 0}, Stats.alloc(4, new int[]{1, 1, 1, 1, 1, 1}));
        assertArrayEquals(new int[]{2, 1, 1, 1, 1, 1}, Stats.alloc(7, new int[]{1, 1, 1, 1, 1, 1}));
    }

    @Test
    void statsFromAttributes() {
        Unit m = hero("Mage", 1);                           // Might 1, Mind 7, Agility 3, Vitality 3, Spirit 6, Luck 2
        assertEquals(30 + 6 * 3, m.maxHp);
        assertEquals(4 + 1, m.power, EPS);
        assertEquals(4 + 7, m.magic, EPS);
        assertEquals(2 + 3, m.speed, EPS);
        assertEquals(0.01 * 3, m.evasion, EPS);
        assertEquals(0.75 * 3, m.guardStat, EPS);
        assertEquals(0.75 * 6, m.ward, EPS);
        assertEquals(8 * 6, m.maxMana, EPS);
        assertEquals(3 + 0.5 * 6, m.flow, EPS);
        assertEquals(0.03 + 0.01 * 2, m.crit, EPS);
        assertEquals(1.50 + 0.02 * 1, m.critPow, EPS);
        assertEquals(7, m.potency);
        assertEquals(1.0, m.accuracy, EPS);
        assertEquals(0.0, m.pierce, EPS);
        assertEquals(0.0, m.init, EPS);
        assertEquals(m.maxHp, m.hp);
        assertEquals(0, m.sigc);
        assertEquals(0.25 * 48, m.mana, EPS);               // every fight starts with a quarter of the mana pool

        Unit t = hero("Tank", 12);                          // 55 points: 10, 3, 5, 22, 10, 5
        assertArrayEquals(new int[]{10, 3, 5, 22, 10, 5}, t.attrs);
        assertEquals(162, t.maxHp);
        assertEquals(16.5, t.guardStat, EPS);
        assertEquals(80, t.maxMana, EPS);
    }

    @Test
    void traits() {
        Unit w = hero("Warrior", 5);                        // a hero: one every 2 levels, 6% more dealt and 4% less taken
        assertEquals(1 + 0.06 * 2, w.out, EPS);
        assertEquals(1 - 0.04 * 2, w.inn, EPS);
        Unit b = Unit.ally(K, D.ally("Bear"), 4);           // an ally: one every 3 levels
        assertEquals(1.06, b.out, EPS);
        assertEquals(0.96, b.inn, EPS);
        assertEquals(1.0, hero("Mage", 1).out, EPS);
        assertEquals(1.0, zombie().out, EPS);               // enemies have none
        assertEquals(1.0, Unit.enemy(K, D.enemy("Zombie"), 15, K.NORMAL, 3, 4).inn, EPS);
    }

    @Test
    void resolveAndThreatAreSetByTheClass() {
        String[] names = {"Mage", "Warrior", "Healer", "Tank"};
        int[] resolve = {2, 4, 4, 6};
        double[] threat = {1, 2, 1, 3};
        for (int i = 0; i < 4; i++) {
            Unit u = hero(names[i], 1);
            assertEquals(resolve[i], u.resolve, names[i]);
            assertEquals(threat[i], u.threat, EPS, names[i]);
        }
    }

    // ---- "The kits used in the test"

    @Test
    void weightsOfTheFourClasses() {
        assertArrayEquals(new int[]{1, 7, 3, 3, 6, 2}, D.hero("Mage").w);
        assertArrayEquals(new int[]{7, 1, 4, 5, 2, 3}, D.hero("Warrior").w);
        assertArrayEquals(new int[]{1, 6, 3, 4, 7, 1}, D.hero("Healer").w);
        assertArrayEquals(new int[]{4, 1, 2, 9, 4, 2}, D.hero("Tank").w);
    }

    @Test
    void skillsArriveAtTheirLevels() {
        assertEquals(List.of("Strike", "Fireball"), names(hero("Mage", 1).kit));
        assertEquals(List.of("Strike", "Fireball", "Frost Bolt"), names(hero("Mage", 3).kit));
        assertEquals(List.of("Strike", "Frost Bolt", "Explosion"), names(hero("Mage", 5).kit));      // Explosion in place of Fireball
        assertEquals(List.of("Strike", "Frost Bolt", "Explosion", "Lava Wave", "Earth Armor", "Black Hole"), names(hero("Mage", 11).kit));
        assertEquals(List.of("Strike", "Heavy Blow", "Cleave", "Shatter", "Rally", "Sunder"), names(hero("Warrior", 9).kit));
        assertEquals(List.of("Strike", "Mend", "Smite", "Circle", "Ward", "Sanctuary"), names(hero("Healer", 9).kit));
        assertEquals(List.of("Strike", "Shield Bash", "Taunt", "Bulwark", "Slam", "Hold the Line"), names(hero("Tank", 9).kit));
        assertEquals(List.of("Strike", "Shield Bash", "Taunt"), names(hero("Tank", 4).kit));
        assertEquals("Inferno", hero("Mage", 1).sig.name);
        assertEquals("Execute", hero("Warrior", 1).sig.name);
        assertEquals("Revival", hero("Healer", 1).sig.name);
        assertEquals("Bastion", hero("Tank", 1).sig.name);
        assertNull(Unit.ally(K, D.ally("Bear"), 1).sig);
        // "the bear taunts at level 2, the owl heals everyone at level 4"
        assertEquals(List.of("Strike", "Maul", "Roar"), names(Unit.ally(K, D.ally("Bear"), 2).kit));
        assertEquals(List.of("Strike", "Soothe", "Circle"), names(Unit.ally(K, D.ally("Owl"), 4).kit));
    }

    @Test
    void theMagesSpells() {
        Object[][] table = {                // spell, mana, Magic x, on every enemy, keyword, chance, turns
                {"Fireball", 10, 1.6, false, Skill.Keyword.BURN, 0.35, 2},
                {"Frost Bolt", 12, 1.4, false, Skill.Keyword.CHILL, 0.70, 2},
                {"Explosion", 16, 0.8, true, Skill.Keyword.BURN, 0.45, 2},
                {"Lava Wave", 22, 0.7, true, Skill.Keyword.BURN, 1.0, 3},
                {"Black Hole", 30, 1.2, true, Skill.Keyword.BUFFET, 0.80, 2},
                {"Inferno", 0, 1.6, true, Skill.Keyword.BURN, 1.0, 2},
        };
        for (Object[] row : table) {
            Skill s = D.skill((String) row[0]);
            assertEquals(row[1], s.cost, s.name);
            assertEquals((double) row[2], s.mult, EPS, s.name);
            assertTrue(s.magic, s.name);
            assertEquals(Skill.Kind.ATTACK, s.kind, s.name);
            assertEquals((boolean) row[3] ? Skill.Target.ALL : Skill.Target.ONE, s.target, s.name);
            assertEquals(row[4], s.kw, s.name);
            assertEquals((double) row[5], s.chance, EPS, s.name);
            assertEquals(row[6], s.turns, s.name);
        }
        assertEquals(Skill.Keyword.BURN, D.skill("Black Hole").payoff);     // pays off on Burn
        Skill armor = D.skill("Earth Armor");                               // a shield of Magic x 2.0 on one ally for 3 turns
        assertEquals(14, armor.cost);
        assertEquals(Skill.Kind.SHIELD, armor.kind);
        assertEquals(2.0, armor.mult, EPS);
        assertEquals(Skill.Target.ALLY, armor.target);
        assertEquals(3, armor.turns);
        // the numbers the tab gives for v0.1 and v0.2: Cleave 0.9, Slam 0.6 with Stagger 20%, Mend 1.2, Circle 0.6, Soothe 1.0
        assertEquals(0.9, D.skill("Cleave").mult, EPS);
        assertEquals(0.6, D.skill("Slam").mult, EPS);
        assertEquals(Skill.Keyword.STAGGER, D.skill("Slam").kw);
        assertEquals(0.2, D.skill("Slam").chance, EPS);
        assertEquals(1.2, D.skill("Mend").mult, EPS);
        assertEquals(0.6, D.skill("Circle").mult, EPS);
        assertEquals(1.0, D.skill("Soothe").mult, EPS);
    }

    // ---- "An attack"

    @Test
    void hitChanceIsAccuracyLessEvasionNeverUnder55() {
        Unit m = hero("Mage", 1), z = zombie();
        assertEquals(1.0 - 0.02, Stats.hitChance(K, m, z), EPS);            // the Zombie's Agility is 2
        m.accuracy = 0.5;
        assertEquals(0.55, Stats.hitChance(K, m, z), EPS);
        m.accuracy = 2.0;
        assertEquals(1.0, Stats.hitChance(K, m, z), EPS);
    }

    @Test
    void damageIsRawLessDefenceAndNeverUnderAFifth() {
        Unit w = hero("Warrior", 5), z = zombie();                          // Power 15, two traits; the Zombie's Guard is 0.75 x 7
        Skill heavy = D.skill("Heavy Blow");                                // Power x 1.8, pays off on Buffet
        assertEquals((15 * 1.8 - 5.25) * 1.12, Stats.baseDamage(K, w, z, heavy), EPS);
        z.buffet = 2;                                                       // Guard halved, and the pay-off
        assertEquals((15 * 1.8 - 5.25 / 2) * 1.25 * 1.12, Stats.baseDamage(K, w, z, heavy), EPS);
        z.buffet = 0;
        w.rally = 2;
        assertEquals((15 * 1.8 * 1.2 - 5.25) * 1.12, Stats.baseDamage(K, w, z, heavy), EPS);
        w.rally = 0;
        w.chill = 1;
        assertEquals((15 * 1.8 - 5.25) * 1.12 * 0.85, Stats.baseDamage(K, w, z, heavy), EPS);
        w.chill = 0;
        z.guard = true;
        assertEquals((15 * 1.8 - 5.25) * 1.12 * 0.5, Stats.baseDamage(K, w, z, heavy), EPS);
        z.guard = false;
        z.cover = 0.25;
        z.coverT = 1;
        assertEquals((15 * 1.8 - 5.25) * 1.12 * 0.75, Stats.baseDamage(K, w, z, heavy), EPS);
        z.coverT = 0;
        w.pierce = 2.0;
        assertEquals((15 * 1.8 - (5.25 - 2.0)) * 1.12, Stats.baseDamage(K, w, z, heavy), EPS);
        w.pierce = 0.0;

        Unit weak = hero("Tank", 1), wall = hero("Tank", 12);               // Power 8 against a Guard of 16.5, six traits on the target
        assertEquals(0.2 * 8 * (1 - 0.04 * 6), Stats.baseDamage(K, weak, wall, D.strike()), EPS);
    }

    @Test
    void aCastersStrikeIsABolt() {
        Unit m = hero("Mage", 1), z = zombie();                             // Magic 11 x 0.6 beats Power 5, so it meets Ward (0.75 x 2)
        assertEquals(11 * 0.6 - 1.5, Stats.baseDamage(K, m, z, D.strike()), EPS);
        Unit w = hero("Warrior", 1);                                        // Power 11 beats Magic 5 x 0.6: Power against Guard
        assertEquals(11 - 5.25, Stats.baseDamage(K, w, z, D.strike()), EPS);
        assertEquals(1.0 - 0.02, Stats.hitChance(K, m, z), EPS);
        assertEquals(0.98 * (11 * 1.6 - 1.5) * (1 + 0.05 * (1.52 - 1)), Stats.expect(K, m, z, D.skill("Fireball")), EPS);
    }

    @Test
    void keywordChanceGrowsWithPotencyOverResolve() {
        Unit m = hero("Mage", 1), z = zombie();                             // Potency 7 over Resolve 3
        assertEquals(0.35 + 0.02 * (7 - 3), Stats.kwChance(K, m, z, D.skill("Fireball")), EPS);
        assertEquals(1.0, Stats.kwChance(K, hero("Mage", 7), z, D.skill("Lava Wave")), EPS);       // never over 100%
        Unit boss = Unit.enemy(K, D.enemy("Trork Chieftain"), 15, K.BOSS, 3, 4);                    // Resolve 4 + 6
        Unit t = hero("Tank", 7);
        assertTrue(0.2 + 0.02 * (t.potency - 10) < 0.05);
        assertEquals(0.05, Stats.kwChance(K, t, boss, D.skill("Slam")), EPS);                       // never under 5%
    }

    @Test
    void rounding() {
        assertEquals(3, Stats.round(2.5));
        assertEquals(2, Stats.round(2.49));
        assertEquals(0, Stats.round(0.0));
        assertEquals(58, zombie().maxHp);                   // (30 + 6 x 7) x 0.8 = 57.6
    }

    // ---- "Enemies"

    @Test
    void enemyKinds() {
        Unit z = zombie();                                  // normal: health x 0.8, damage x 1.48
        assertEquals(Stats.round((30 + 6 * 7) * 0.8), z.maxHp);
        assertEquals((4 + 5) * 1.48, z.power, EPS);
        assertEquals(4 * 1.48, z.magic, EPS);               // the damage multiplier applies to Power and Magic
        assertEquals(3, z.resolve);
        assertEquals(1, z.acts());

        Unit mini = Unit.enemy(K, D.enemy("Aberrant Brute"), 3, K.MINIBOSS, 1, 1);      // x 2.25, x 1.48, Resolve +4
        assertEquals(Stats.round((30 + 6 * mini.attrs[Stats.VITALITY]) * 2.25), mini.maxHp);
        assertEquals((4 + mini.attrs[Stats.MIGHT]) * 1.48, mini.power, EPS);
        assertEquals(4 + 4, mini.resolve);
        assertEquals(1, mini.acts());

        Unit boss = Unit.enemy(K, D.enemy("Trork Chieftain"), 5, K.BOSS, 1, 1);         // x 3.6, x 1.52, Resolve +6
        assertEquals(Stats.round((30 + 6 * boss.attrs[Stats.VITALITY]) * 3.6), boss.maxHp);
        assertEquals((4 + boss.attrs[Stats.MIGHT]) * 1.52, boss.power, EPS);
        assertEquals(4 + 6, boss.resolve);
        assertEquals(1, boss.acts());
        boss.hp = boss.maxHp / 2;                           // acts twice a round at half health or less
        assertEquals(2, boss.acts());
        boss.hp = boss.maxHp / 2 + 1;
        assertEquals(1, boss.acts());
    }

    @Test
    void enemiesGrowWithTheActTheHeroesAndTheTier() {
        // 60 points at level 15: Might 24, Vitality 21. Act 3 adds 12%; three more heroes add 18% health and 36% damage
        Unit boss = Unit.enemy(K, D.enemy("Trork Chieftain"), 15, K.BOSS, 3, 4);
        assertArrayEquals(new int[]{24, 0, 9, 21, 3, 3}, boss.attrs);
        assertEquals(Stats.round((30 + 6 * 21) * 3.6 * 1.12 * 1.18), boss.maxHp);
        assertEquals(742, boss.maxHp);
        assertEquals((4 + 24) * 1.52 * 1.12 * 1.36, boss.power, EPS);
        Rules tier2 = K.copy();
        tier2.TIER = 2;                                     // each tier adds 3% to damage, and nothing to health
        Unit harder = Unit.enemy(tier2, D.enemy("Trork Chieftain"), 15, tier2.BOSS, 3, 4);
        assertEquals(boss.power * 1.06, harder.power, EPS);
        assertEquals(boss.maxHp, harder.maxHp);
        assertEquals(0, K.TIER);                            // changing the copy left the base game alone
    }

    @Test
    void anEnemyMoveListFollowsItsConditions() {
        UnitDef witch = D.enemy("Trork Doctor Witch");
        assertTrue(witch.heals);
        assertEquals(UnitDef.When.HURT, witch.ai.get(1).when);              // a heal only while an ally is under 70% health
        assertEquals(0.7, K.HURT_BELOW, EPS);
        assertEquals(UnitDef.When.ONCE, D.enemy("Wolf").ai.get(1).when);    // the Howl, once a fight
        assertTrue(D.skill("Shot").aimWeak);
        assertFalse(D.skill("Bite").aimWeak);
    }

    // ---- "The run"

    @Test
    void theRunsShape() {
        List<Stage> plan = Run.plan(K);
        assertEquals(27, plan.size());
        int[] levels = {1, 1, 2, 2, 3, 3, 4, 4, 5};         // the level rises after stages 2, 4, 6 and 8, and again after the boss
        for (Stage st : plan) {
            assertEquals((st.stage - 1) / 9 + 1, st.act);
            assertEquals((st.stage - 1) % 9 + 1, st.pos);
            assertEquals(5 * (st.act - 1) + levels[st.pos - 1], st.level, "stage " + st.stage);
            assertEquals(st.pos == 9 ? Stage.Kind.BOSS : st.pos == 5 ? Stage.Kind.MINI : Stage.Kind.NORMAL, st.kind, "stage " + st.stage);
            assertEquals(st.pos != 1 && st.pos != 3 && st.pos != 7, st.camp, "stage " + st.stage);     // an event follows stages 1, 3 and 7
        }
        assertEquals(5, plan.get(8).level);                 // the bosses are met at levels 5, 10 and 15
        assertEquals(10, plan.get(17).level);
        assertEquals(15, plan.get(26).level);
    }

    @Test
    void whoIsMetWhere() {
        Rng rng = new Rng(3);
        List<Stage> plan = Run.plan(K);
        assertEquals(3, Run.encounter(K, D, plan.get(0), rng, 1).size());           // three to a fight in act 1
        assertEquals(4, Run.encounter(K, D, plan.get(9), rng, 1).size());           // four in acts 2 and 3
        assertEquals(4, Run.encounter(K, D, plan.get(25), rng, 1).size());
        List<Unit> mini = Run.encounter(K, D, plan.get(4), rng, 1);                 // two normal enemies beside it
        assertEquals(3, mini.size());
        assertEquals("Aberrant Brute", mini.get(0).name);
        List<Unit> boss = Run.encounter(K, D, plan.get(8), rng, 1);
        assertEquals(3, boss.size());
        assertEquals("Trork Chieftain", boss.get(0).name);
        assertEquals(plan.get(8).level, boss.get(1).level);                         // the enemies' level is the party's
        assertEquals(List.of("Zombie", "Ghoul", "Wolf", "Skeleton Archer", "Trork Warrior"), poolNames(3));
        assertEquals(List.of("Zombie", "Ghoul", "Wolf", "Skeleton Archer", "Trork Warrior", "Trork Doctor Witch"), poolNames(4));
    }

    private static List<String> poolNames(int stage) {
        List<String> out = new ArrayList<>();
        for (UnitDef d : D.pool(stage)) out.add(d.name);
        return out;
    }

    @Test
    void timeForTheEstimate() {
        Fight.Result r = new Fight.Result();                // 10 seconds a party action, 4 a repeated order, 3.5 an enemy action
        r.partyActions = 6;
        r.repeats = 2;
        r.enemyActions = 4;
        assertEquals((4 * 10 + 2 * 4 + 4 * 3.5) / 60, r.minutes(K), EPS);
        assertEquals(90 / 60.0, K.MIN_CAMP, EPS);           // 90 seconds a camp, 30 an event, 20 a level-up
        assertEquals(30 / 60.0, K.MIN_EVENT, EPS);
        assertEquals(20 / 60.0, K.MIN_LEVELUP, 0.01);
    }
}
