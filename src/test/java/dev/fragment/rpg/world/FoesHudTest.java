package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.rules.foes.Foes;
import dev.fragment.rpg.stage.Words;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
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
            String[] half = Words.halves(card.say());
            int w = s.kit.places.at("RpgCardS0").w();
            int say = Lines.of(s.kit.places, half[0], BattleHud.SAY_PX, w, BattleHud.BRIGHT, BattleHud.tints(BattleHud.RED)).size();
            int why = Lines.of(s.kit.places, half[1], BattleHud.WHY_PX, w, BattleHud.CALM, BattleHud.tints(BattleHud.RED)).size();
            assertTrue(say <= BattleHud.SAYS && why <= BattleHud.WHYS, c.name() + ": " + say + " and " + why + " lines: " + card.say());
            assertTrue(!half[1].isEmpty(), c.name() + " does not say what it does: " + card.say());
            String read = Words.plain(card.say());
            assertTrue(read.length() <= 92, c.name() + "'s card has " + read.length() + " letters: " + read);         // (what comes next, 26 or so; what it does and what to do, 51)
            assertTrue(read.contains(s.deck.does(e)) || !e.intents.isEmpty() && e.intents.stream().anyMatch(i -> i.told), c.name() + ": " + read);
            assertTrue(card.more().stream().anyMatch(m -> m.length() > 60), c.name() + ": the whole of it is not in the small print: " + card.more());
            int small = 0;
            for (String m : card.more()) small += s.kit.places.wrap(m, BattleHud.MORE_PX, (int) (s.kit.places.at("RpgMoreL0").w() / 1.04)).size();
            assertTrue(small <= BattleHud.MORE, c.name() + ": " + small + " lines of small print");
            cards++;
        }
        assertEquals(36, cards);
    }

    @Test
    void aTricksWordFitsItsRowAndTheRowsLieUnderOneAnother() {
        int room = s.kit.places.at("RpgF0Trick").w();
        for (String w : List.of("Gone in 2 turns", "Hatches in 3 turns", "Holds: Skeleton Archer", "Under: Barnaby", "Sword: 5 hits left", "In your back row", "Under the ground", "Throws goblins", "Knows: lightning")) {
            assertTrue(BattleHud.roomy(s.kit, w, 17) <= room, w);
        }
        List<BattleHud.Foe> five = new ArrayList<>();
        for (int i = 0; i < 6; i++) five.add(new BattleHud.Foe("Goblin " + i, 40, 40, 40, false, List.of(), 0, i != 3, i % 2 == 0 ? "Door: 3 hits" : ""));
        int[][] at = BattleHud.foeRects(s.kit, five);
        int foot = 0;
        int[] all = s.kit.places.screen("RpgFoes");
        for (int i = 0; i < at.length; i++) {
            if (i == 3) {
                assertEquals(null, at[i]);
                continue;
            }
            assertTrue(at[i][1] >= foot, "row " + i + " lies on the one before");
            assertEquals(s.kit.places.at("RpgF0").h() + (i % 2 == 0 ? BattleHud.TRICK_H : 0), at[i][3]);
            foot = at[i][1] + at[i][3];
        }
        assertTrue(foot <= all[1] + all[3], "the column is longer than its place: " + foot);
    }

    /** With no trick and no boss among them each row lies where the markup has it, and is as large. */
    @Test
    void todaysEnemiesAreDrawnAsEver() {
        List<BattleHud.Foe> l = List.of(new BattleHud.Foe("Wolf", 30, 40, 30, false, List.of(), 0, true), new BattleHud.Foe("Zombie", 30, 40, 30, true, List.of(), 0, true));
        UICommandBuilder cmd = new UICommandBuilder();
        BattleHud.foes(cmd, s.kit, l);
        int laid = 0;
        for (var c : cmd.getCommands()) {
            if (c.selector == null || !c.selector.matches("#RpgF[01]\\.Anchor")) continue;
            Places.At at = s.kit.places.at(c.selector.substring(1, 6));
            var a = com.google.gson.JsonParser.parseString(c.data).getAsJsonObject().getAsJsonObject("0");
            assertEquals(at.left() + " " + at.top() + " " + at.w() + " " + at.h(), a.get("Left").getAsInt() + " " + a.get("Top").getAsInt() + " " + a.get("Width").getAsInt() + " " + a.get("Height").getAsInt());
            laid++;
        }
        assertEquals(2, laid);
        for (int i = 0; i < 2; i++) assertArrayEquals(s.kit.places.screen("RpgF" + i), BattleHud.foeRects(s.kit, l)[i]);
    }

    @Test
    void aMembersCardSaysWhatIsOnIt() {
        FoeScenes.Fought f = s.fought(1, List.of("Spider", "Root Spirit"));
        BattleUnit u = f.party().get(1);
        assertTrue(s.deck.mateCard(u, 0).say().startsWith("Nothing"), s.deck.mateCard(u, 0).say());
        u.marks.add("wound 12");
        u.marks.add("chill");
        u.unit.tied = f.foes().get(0).unit;
        f.foes().get(0).unit.tk.who = u.unit;
        String say = s.deck.mateCard(u, 0).say();
        assertTrue(say.startsWith("Deep wound: 12 health") && say.contains("Spider") && say.contains("Chilled"), say);
        assertEquals(12, u.wound());
        // and an enemy out of reach says which trick is the reason
        assertEquals("Tied to the Spider.", s.deck.outOfReach(u.unit, u.unit.kit.get(0), f.foes().get(1).unit));
    }
}
