package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Foes;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** What a player reads of the lands' creatures and of a deep wound: it fits its place, and with today's enemies nothing of it is sent. */
class FoesHudTest {
    private final FoeScenes s = new FoeScenes();

    @Test
    void everyCreaturesCardFits() {
        int cards = 0;
        for (Foes.Creature c : s.k.foes().creatures()) {
            int land = 1;
            for (Foes.Room r : s.k.foes().rooms()) if (r.foes().contains(c.name())) land = r.land();
            Unit e = s.fought(land, List.of(c.name())).foes().get(0).unit;
            assertNotNull(e, c.name());
            BattleHud.Card card = s.deck.foeCard(e, "Barnaby");
            int w = s.kit.places.at("RpgCardS0").w(), say = Lines.of(s.kit.places, card.say(), BattleHud.SAY_PX, w, BattleHud.BRIGHT, BattleHud.tints(BattleHud.RED)).size();
            assertTrue(say <= 2, c.name() + ": " + say + " lines: " + card.say());
            assertTrue(card.more().size() >= 2, c.name() + " does not say how it is played: " + card.more());
            int small = 0;
            for (String m : card.more()) small += s.kit.places.wrap(m, BattleHud.MORE_PX, (int) (s.kit.places.at("RpgMoreL0").w() / 1.04)).size();
            assertTrue(small <= BattleHud.MORE, c.name() + ": " + small + " lines of small print");
            cards++;
        }
        assertEquals(36, cards);
    }

    /** Every word a trick can have stands whole on the look at its creature; what counts something down is a picture and a number on the mark, and the two agree. */
    @Test
    void aTricksWordFitsTheLook() {
        int room = s.kit.places.at("RpgLookTrick").w();
        for (String w : List.of("Gone in 2 turns", "Hatches in 3 turns", "Holds: Skeleton Archer", "Under: Barnaby", "Sword: 5 hits left", "In your back row", "Under the ground", "Throws goblins", "Knows: lightning")) assertTrue(BattleHud.roomy(s.kit, w, BattleHud.TINY) <= room, w);
        Object[][] all = {{"Door: 3 hits", "Door", 3}, {"Door: 1 hit", "Door", 1}, {"Gone in 2 turns", "Boot", 2}, {"Gone next turn", "Boot", 1}, {"Hatches in 3 turns", "Egg", 3}, {"Hatches now", "Egg", 1}, {"Spores: 2 turns", "Puff", 2}};
        for (Object[] a : all) {
            assertArrayEquals(new Object[]{a[1], a[2]}, Marks.counted((String) a[0]), (String) a[0]);
            for (String tone : List.of("Pale", "Off")) assertTrue(s.kit.has("Count_" + a[1] + tone), a[1] + tone);
        }
        for (String w : List.of("Unarmed", "Holds: Barnaby", "Heat 2 of 3", "Sword: 5 hits left", "")) assertEquals(null, Marks.counted(w), w);
    }

    /** Whom a trick has taken hold of wears its picture beside their plate: until Dec 25 it stood in words on the enemy's. */
    @Test
    void whoIsTiedOrStaredAtWearsIt() {
        FoeScenes.Fought f = s.fought(1, List.of("Spider", "Root Spirit"));
        BattleUnit u = f.party().get(1);
        assertFalse(Statuses.of(s.kit, u).stream().anyMatch(x -> x.piece().equals("St_Tied")));
        u.unit.tied = f.foes().get(0).unit;
        f.foes().get(0).unit.tk.who = u.unit;
        assertEquals("St_Tied", Statuses.of(s.kit, u).get(0).piece());
        for (String piece : List.of("St_Tied", "St_Stared", "St_Spores")) assertTrue(s.kit.has(piece), piece);
        for (String word : Statuses.CALLED.keySet()) assertNotNull(s.kit.status(word), word + " has a word and no picture");
    }

    @Test
    void aMembersCardSaysWhatIsOnIt() {
        FoeScenes.Fought f = s.fought(1, List.of("Spider", "Root Spirit"));
        BattleUnit u = f.party().get(1);
        assertTrue(s.deck.mateCard(u, 0).say().startsWith("Nothing"), s.deck.mateCard(u, 0).say());
        assertEquals("The enemies aim 24 damage at " + u.shown() + ".", s.deck.mateCard(u, 24).say());
        u.marks.add("wound 12");
        u.marks.add("chill");
        u.unit.tied = f.foes().get(0).unit;
        f.foes().get(0).unit.tk.who = u.unit;
        String say = String.join(" ", s.deck.mateCard(u, 0).more());
        assertTrue(say.startsWith("Deep wound: 12 health") && say.contains("Spider") && say.contains("Chilled"), say);
        assertEquals(12, u.wound());
        // and an enemy out of reach says which trick is the reason
        assertEquals("Tied up by the Spider", s.deck.outOfReach(u.unit, u.unit.kit.get(0), f.foes().get(1).unit));
    }
}
