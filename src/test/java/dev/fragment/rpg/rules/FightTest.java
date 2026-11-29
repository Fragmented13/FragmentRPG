package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The fight as the game will drive it: step by step, with orders from outside. What the reference model cannot show,
 * because its player never gives an order that is not allowed.
 */
class FightTest {
    private static final Rules K = Rules.defaults();
    private static final RulesData D = RulesData.defaults();
    private static final double EPS = 1e-9;

    private static List<Unit> heroes(int level) {
        return Run.party(K, List.of(D.hero("Tank"), D.hero("Warrior"), D.hero("Mage"), D.hero("Healer")), List.of(), level);
    }

    /** A Skeleton Archer (Speed 10), a Trork Chieftain and a Trork Warrior (Speed 7 each), all level 5. */
    private static List<Unit> foes() {
        List<Unit> out = new ArrayList<>();
        out.add(Unit.enemy(K, D.enemy("Skeleton Archer"), 5, K.NORMAL, 1, 4));
        out.add(Unit.enemy(K, D.enemy("Trork Chieftain"), 5, K.BOSS, 1, 4));
        out.add(Unit.enemy(K, D.enemy("Trork Warrior"), 5, K.NORMAL, 1, 4));
        return out;
    }

    private static List<String> names(List<Unit> units) {
        List<String> out = new ArrayList<>();
        for (Unit u : units) out.add(u.name);
        return out;
    }

    @Test
    void orderIsBySpeedThenThePartyThenTheSeat() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), new Supplies(), null);
        // Speeds: Tank 5, Warrior 8, Mage 7, Healer 7; ties go to the party, then to the earlier seat
        assertEquals(List.of("Skeleton Archer", "Warrior", "Mage", "Healer", "Trork Chieftain", "Trork Warrior", "Tank"), names(f.order()));
        f.party.get(1).chill = 2;           // a Chilled unit counts 70% of its Speed: 5.6
        assertEquals(List.of("Skeleton Archer", "Mage", "Healer", "Trork Chieftain", "Trork Warrior", "Warrior", "Tank"), names(f.order()));
    }

    @Test
    void slotsGoToThePartyFirst() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), null, null);
        for (int i = 0; i < 4; i++) assertEquals(i, f.party.get(i).slot);
        for (int i = 0; i < 3; i++) assertEquals(4 + i, f.foes.get(i).slot);
    }

    @Test
    void theFightWaitsForEachPartyMember() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), new Supplies(), null);
        assertNull(f.waiting());
        Unit u = f.advance();
        assertNotNull(u);
        assertEquals("Warrior", u.name);    // the Archer has acted; the Warrior is the fastest of the party
        assertSame(u, f.advance());         // asking again changes nothing
        assertSame(u, f.waiting());
        assertEquals(1, f.round());
        assertEquals(1, f.result.partyActions);
        assertEquals(1, f.result.enemyActions);
        for (Unit e : f.foes) assertEquals(1, e.intents.size(), e.name + " shows its next move");
        f.act(Order.guard());
        assertTrue(u.guard);
        assertEquals("Mage", f.advance().name);
    }

    @Test
    void anOrderThatIsNotAllowedIsRefused() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), new Supplies(), null);
        assertEquals("nobody is waiting for an order", f.problem(Order.guard()));
        Unit w = f.advance();
        Unit archer = f.foes.get(0), tank = f.party.get(0);
        assertNull(f.problem(Order.guard()));
        assertNull(f.problem(Order.skill(D.strike(), archer)));
        assertNotNull(f.problem(Order.skill(D.skill("Fireball"), archer)), "a skill the Warrior does not know");
        assertNotNull(f.problem(Order.skill(D.strike(), null)), "no target");
        assertNotNull(f.problem(Order.skill(D.strike(), tank)), "a Strike on a party member");
        assertNotNull(f.problem(Order.skill(D.skill("Cleave"), archer)), "a target for a skill that hits everyone");
        assertNull(f.problem(Order.skill(D.skill("Cleave"), null)));
        assertNotNull(f.problem(Order.skill(w.sig, archer)), "the Signature before it is charged");
        w.sigc = 100;
        assertNull(f.problem(Order.skill(w.sig, archer)));
        w.mana = 5;
        assertNotNull(f.problem(Order.skill(D.skill("Heavy Blow"), archer)), "6 mana with 5 in hand");
        archer.hp = 0;
        assertNotNull(f.problem(Order.skill(D.strike(), archer)), "an enemy that has fallen");
        assertThrows(IllegalArgumentException.class, () -> f.act(Order.skill(D.strike(), archer)));
        assertSame(w, f.waiting(), "a refused order leaves the member waiting");
    }

    @Test
    void theQuickPotionIsOnceATurnAndKeepsTheAction() {
        Supplies bag = new Supplies(2);
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), bag, null);
        assertFalse(f.sip(), "nobody is waiting yet");
        Unit w = f.advance();
        w.hp = 10;
        assertTrue(f.sip());
        assertEquals(10 + Stats.round(0.4 * w.maxHp), w.hp);       // 40% of your health back
        assertEquals(1, bag.potions);
        assertFalse(f.sip(), "at most one a turn");
        assertSame(w, f.waiting(), "it does not use the action");
        f.act(Order.guard());
        Unit next = f.advance();
        next.hp = next.maxHp;
        assertTrue(f.sip());
        assertEquals(next.maxHp, next.hp, "never over full health");
        assertEquals(0, bag.potions);
        f.act(Order.guard());
        f.advance();
        assertFalse(f.sip(), "nothing left to drink");
    }

    @Test
    void aStrikeAndAGuardBringOneMoreFlow() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), null, null);
        Unit w = f.advance();               // Warrior: 24 mana, Flow 4.5. It starts on a quarter, and its turn brought one Flow
        assertEquals(24 * 0.25 + 4.5, w.mana, EPS);
        f.act(Order.skill(D.strike(), f.foes.get(1)));
        assertEquals(24 * 0.25 + 4.5 + 4.5, w.mana, EPS);
        assertEquals(20, w.sigc);           // 20 charge for each action
        Unit m = f.advance();               // Mage: 72 mana, Flow 7.5
        f.act(Order.guard());
        assertEquals(72 * 0.25 + 7.5 + 7.5, m.mana, EPS);
        Unit h = f.advance();               // Healer: 88 mana, Flow 8.5; Smite costs 8 and brings nothing
        f.act(Order.skill(D.skill("Smite"), f.foes.get(1)));
        assertEquals(88 * 0.25 + 8.5 - 8, h.mana, EPS);
    }

    @Test
    void theSignatureSpendsItsChargeAndThatActionChargesNothing() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), null, null);
        Unit w = f.advance();
        w.sigc = 100;
        f.act(Order.skill(w.sig, f.foes.get(1)));           // Execute
        assertEquals(0, w.sigc);
    }

    @Test
    void aRepeatIsTheSameOrderOnTheSameTarget() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(4), null, null);
        Unit boss = f.foes.get(1), trork = f.foes.get(2), warrior = f.party.get(1);
        for (Unit p : f.party) p.hp = 100000;               // nobody falls, so the order of turns holds: Warrior, Mage, Healer, Tank
        assertNull(f.lastOrder(warrior));
        int turn = 0;
        for (Unit u = f.advance(); turn < 3; u = f.advance()) {
            if (u == warrior) {
                f.act(Order.skill(D.strike(), turn < 2 ? boss : trork));        // the boss, the boss again, then the Trork Warrior
                turn++;
            } else {
                f.act(Order.guard());
            }
        }
        // round 2 repeats round 1 for all four; the Warrior's third Strike has a new target
        assertEquals(4, f.result.repeats);
        assertSame(D.strike(), f.lastOrder(warrior).skill);
        assertSame(trork, f.lastOrder(warrior).target);
        assertTrue(f.lastOrder(warrior).same(Order.skill(D.strike(), trork)));
        assertFalse(f.lastOrder(warrior).same(Order.skill(D.strike(), boss)));
        assertFalse(Order.guard().same(null));
    }

    @Test
    void aTauntPullsEveryShownSingleTargetMoveOntoTheTaunter() {
        Fight f = new Fight(K, heroes(5), foes(), new Rng(2), null, null);
        Unit tank = f.party.get(0);
        for (Unit u = f.advance(); u != null; u = f.advance()) {
            if (u == tank) {
                f.act(Order.skill(D.skill("Taunt"), null));
                break;
            }
            f.act(Order.guard());
        }
        assertEquals(2, tank.taunt);
        for (Unit e : f.foes) {
            for (Intent it : e.intents) {
                if (it.skill.kind == Skill.Kind.ATTACK && it.skill.target == Skill.Target.ONE) assertSame(tank, it.target, e.name + "'s " + it.skill.name);
            }
        }
    }

    @Test
    void theFightEndsTheMomentOneSideHasNobodyStanding() {
        Fight won = new Fight(K, heroes(5), foes(), new Rng(1), null, null);
        Unit u = won.advance();
        for (Unit e : won.foes) if (e != won.foes.get(1)) e.hp = 0;
        won.foes.get(1).hp = 1;
        won.foes.get(1).shield = 0;
        u.accuracy = 9;                     // cannot miss
        won.act(Order.skill(D.strike(), won.foes.get(1)));
        assertTrue(won.over());
        assertTrue(won.result.win);
        assertNull(won.advance());

        Fight lost = new Fight(K, heroes(5), foes(), new Rng(1), null, null);
        for (Unit p : lost.party) p.hp = 0;
        assertNull(lost.advance());
        assertTrue(lost.over());
        assertFalse(lost.result.win);
    }

    @Test
    void thirtyRoundsWithoutAnEndCountAsLost() {
        List<Unit> party = heroes(5);
        Fight f = new Fight(K, party, foes(), new Rng(1), null, null);
        for (Unit p : f.party) p.hp = 10_000_000;           // nobody falls, and nobody attacks
        Fight.Result r = f.play(new Player() {
            @Override
            public boolean sip(Fight fight, Unit member) {
                return false;
            }

            @Override
            public Order order(Fight fight, Unit member) {
                return Order.guard();
            }
        });
        assertEquals(30, r.rounds);
        assertFalse(r.win);
        assertEquals(30 * 4, r.partyActions);
    }

    @Test
    void theTextLogHasTheModelsLines() {
        List<String> heard = new ArrayList<>();
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), new Supplies(1), new TextLog(heard::add));
        Unit w = f.advance();
        assertEquals("round 1", heard.get(0));
        assertTrue(heard.get(1).startsWith("  Skeleton Archer "), heard.get(1));
        int before = heard.size();
        w.hp = 1;
        f.sip();
        f.act(Order.guard());
        assertEquals("  Warrior drinks a potion (" + w.hp + ")", heard.get(before));
        assertEquals("  Warrior guards", heard.get(before + 1));
    }

    /** Every event as a short line, for the tests of what the stage will be told. */
    private static FightLog recorder(List<String> ev) {
        return new FightLog() {
            @Override
            public void round(int number) {
                ev.add("round " + number);
            }

            @Override
            public void shows(Unit enemy, Intent intent) {
                ev.add("shows " + enemy.name + ": " + intent.skill.name + (intent.target == null ? "" : " at " + intent.target.name));
            }

            @Override
            public void turn(Unit unit, boolean first) {
                ev.add("turn " + unit.name + (first ? "" : " again"));
            }

            @Override
            public void burn(Unit unit, int damage) {
                ev.add("burn " + unit.name + " " + damage);
            }

            @Override
            public void guard(Unit member) {
                ev.add("guard " + member.name);
            }

            @Override
            public void action(Unit actor, Skill skill, Unit target) {
                ev.add("action " + actor.name + ": " + skill.name + (target == null ? "" : " at " + target.name));
            }

            @Override
            public void miss(Unit attacker, Skill skill, Unit target) {
                ev.add("miss " + target.name);
            }

            @Override
            public void hit(Unit attacker, Skill skill, Unit target, int damage, double soaked, boolean crit) {
                ev.add("hit " + target.name + " " + damage + " soaked " + soaked);
            }

            @Override
            public void keyword(Unit target, Skill.Keyword keyword, boolean applied) {
                ev.add("keyword " + target.name + " " + keyword.word);
            }

            @Override
            public void fell(Unit unit) {
                ev.add("fell " + unit.name);
            }

            @Override
            public void stoodUp(Unit member) {
                ev.add("stood up " + member.name);
            }

            @Override
            public void ended(boolean win) {
                ev.add("ended " + (win ? "won" : "lost"));
            }
        };
    }

    @Test
    void theListenerIsToldWhoActsOnWhomBeforeTheResult() {
        List<String> ev = new ArrayList<>();
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), null, recorder(ev));
        Unit w = f.advance();
        assertEquals("round 1", ev.get(0));
        assertTrue(ev.get(1).startsWith("shows Skeleton Archer: Shot at "), ev.get(1));      // each enemy shows its move as the round starts
        assertTrue(ev.get(2).startsWith("shows Trork Chieftain: "), ev.get(2));
        assertTrue(ev.get(3).startsWith("shows Trork Warrior: "), ev.get(3));
        assertEquals("turn Skeleton Archer", ev.get(4));
        assertEquals("action" + ev.get(1).substring("shows".length()), ev.get(5), "it does what it showed");
        assertTrue(ev.get(6).startsWith("hit ") || ev.get(6).startsWith("miss "), ev.get(6));
        assertTrue(ev.get(ev.size() - 2).startsWith("shows Skeleton Archer: "), "then it shows its next move");
        assertEquals("turn Warrior", ev.get(ev.size() - 1));

        ev.clear();
        Unit boss = f.foes.get(1);
        f.foes.get(0).hp = 0;
        f.foes.get(2).hp = 0;
        boss.hp = 1;
        boss.shield = 3;                    // a shield soaks damage before health: this hit has to get through it
        w.accuracy = 9;
        f.act(Order.skill(D.strike(), boss));
        assertEquals("action Warrior: Strike at Trork Chieftain", ev.get(0));
        assertTrue(ev.get(1).startsWith("hit Trork Chieftain ") && ev.get(1).endsWith(" soaked 3.0"), ev.get(1));
        assertEquals(List.of("fell Trork Chieftain", "ended won"), ev.subList(2, ev.size()));
    }

    @Test
    void aTauntAndABurnAndTheRevivalAreTold() {
        List<String> ev = new ArrayList<>();
        Fight f = new Fight(K, heroes(5), foes(), new Rng(2), null, recorder(ev));
        Unit tank = f.party.get(0), healer = f.party.get(3), mage = f.party.get(2);
        for (Unit p : f.party) p.hp = 100000;
        for (Unit e : f.foes) e.hp = 100000;
        for (Unit u = f.advance(); u != tank; u = f.advance()) f.act(Order.guard());
        ev.clear();
        f.act(Order.skill(D.skill("Taunt"), null));
        assertEquals("action Tank: Taunt", ev.get(0));
        for (Unit e : f.foes) {             // a shown move that was aimed at someone else is shown again, at the taunter
            for (Intent it : e.intents) if (it.target != null) assertSame(tank, it.target);
        }
        for (String line : ev.subList(1, ev.size())) {
            if (line.startsWith("shows ")) assertTrue(line.endsWith(" at Tank"), line);
        }

        // round 2: a Burn of 9 on the Archer ticks as its turn starts; then the Healer's Revival
        Unit archer = f.foes.get(0);
        archer.burnT = 1;
        archer.burnD = 9.4;
        archer.hp = 9;
        mage.hp = 0;
        healer.sigc = 100;
        ev.clear();
        for (Unit u = f.advance(); u != healer; u = f.advance()) f.act(Order.guard());
        assertTrue(ev.contains("burn Skeleton Archer 9"), ev.toString());
        assertEquals("fell Skeleton Archer", ev.get(ev.indexOf("burn Skeleton Archer 9") + 1));
        ev.clear();
        f.act(Order.skill(healer.sig, null));
        assertEquals(List.of("action Healer: Revival", "stood up Mage"), ev.subList(0, 2));
        assertEquals(Stats.round(0.3 * mage.maxHp) + Stats.round(healer.magic * 1.6), mage.hp);    // up at 30%, then the heal
    }

    @Test
    void theEndIsToldOnce() {
        List<String> ev = new ArrayList<>();
        Fight f = new Fight(K, heroes(5), foes(), new Rng(1), null, recorder(ev));
        for (Unit p : f.party) p.hp = 10_000_000;
        f.play(new Player() {
            @Override
            public boolean sip(Fight fight, Unit member) {
                return false;
            }

            @Override
            public Order order(Fight fight, Unit member) {
                return Order.guard();
            }
        });
        assertEquals(1, ev.stream().filter(e -> e.startsWith("ended")).count());
        assertEquals("ended lost", ev.get(ev.size() - 1));
        assertNull(f.advance());
        assertEquals(1, ev.stream().filter(e -> e.startsWith("ended")).count());
    }
}
