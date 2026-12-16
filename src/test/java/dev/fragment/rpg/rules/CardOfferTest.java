package dev.fragment.rpg.rules;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashSet;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The cards' offer (the model's check_d20, "the offer"): 2,000 offers or more over every class and subclass, no dead card,
 * never one card twice, and a knot that may be taken is shown by the third offer it could be. The draws themselves
 * are held to the model by run_log_cards.txt (TablesTest).
 */
class CardOfferTest {
    @Test
    void offersHaveNoDeadCardNoTwinAndAKnotByTheThird() {
        Rules k = Rules.defaults().copy();
        k.set("CARDS", 1);
        RulesData d = RulesData.defaults();
        Cards pool = Cards.defaults();
        int offers = 0, dead = 0, twice = 0, maxWait = 0, waits = 0;
        for (int seed = 0; seed < 40; seed++) {
            Rng rng = new Rng(1000 + seed);
            for (String cls : List.of("Tank", "Warrior", "Mage", "Healer")) {
                UnitDef base = d.hero(cls);
                List<UnitDef.Style> styles = new java.util.ArrayList<>();
                styles.add(null);
                styles.addAll(base.styles);
                for (UnitDef.Style style : styles) {
                    UnitDef def = style == null ? base : base.priced(style);
                    CardRun run = new CardRun();
                    for (int lv = 2; lv < 16; lv += 2) {
                        Unit p = Unit.hero(k, def, lv - 1);
                        p.style = style;
                        List<Skill> names = def.carriedAt(lv, k.CARRY);
                        boolean could = false;
                        for (Cards.Card c : pool.cards.values()) {
                            if (!c.cls().equals(cls) || !c.knot() || run.held(0).containsKey(c.id())) continue;
                            boolean all = true;
                            for (String n : c.needs()) all &= run.held(0).getOrDefault(n, 0) != 0;
                            could |= all && CardRun.fits(k, p, c, names);
                        }
                        CardRun.Offer o = run.offer(k, pool, p, 0, lv, names, rng);
                        offers++;
                        if (o == null) continue;
                        for (String id : o.slots()) if (!CardRun.fits(k, p, pool.card(id), names)) dead++;
                        if (new HashSet<>(o.slots()).size() != o.slots().size()) twice++;
                        if (could) {
                            waits++;
                            maxWait = Math.max(maxWait, run.knotWait.getOrDefault(0, 0));
                        }
                    }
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
