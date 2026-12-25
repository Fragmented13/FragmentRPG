package dev.fragment.rpg.world;

import com.hypixel.hytale.server.core.ui.builder.UICommandBuilder;
import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** The great moments ({@link Moment}): each has its crest, is drawn from what the markup and the kit have, and leaves nothing behind. */
class MomentTest {
    private final Kit kit = Kit.load();

    private List<Moment.Show> all() {
        List<Moment.Show> l = new ArrayList<>();
        for (String s : List.of("Victory", "Defeat", "Carried back", "The road ends here", "The road is yours", "Carried home")) l.add(Moment.of(kit, s, "To the fire"));
        // the lands as they are called on the road
        for (String land : List.of("The Waking Wood", "The Golden Reach", "The Standing Cold")) l.add(Moment.of(kit, land, "The road runs into the trees."));
        for (int n = 2; n <= 15; n++) l.add(Moment.level(kit, n));
        return l;
    }

    @Test
    void everyGreatMomentHasItsCrest() {
        for (Moment.Show s : all()) assertNotNull(s);
        assertNull(Moment.of(kit, "Somewhere else", null));
        assertNull(Moment.level(kit, 1), "nobody reaches level 1");
        assertTrue(Moment.of(kit, "Defeat", null).broken() && Moment.of(kit, "Carried back", null).broken());
        assertTrue(!Moment.of(kit, "Victory", null).broken() && !Moment.of(kit, "The Waking Wood", null).broken());
    }

    @Test
    void theyAreDrawnFromWhatTheMarkupAndTheKitHave() throws Exception {
        Set<String> ids = new HashSet<>(UiCommands.ids(BattleHud.FILES));
        int n = 0;
        for (Moment.Show s : all()) for (boolean calm : new boolean[]{false, true}) for (long t = -45; t <= Moment.LONG + 45; t += 45) {
            UICommandBuilder cmd = new UICommandBuilder();
            Moment.draw(cmd, kit, s, t, Moment.LONG, calm);
            n += UiCommands.check(kit, cmd, ids, s.crest() + " at " + t);
        }
        assertTrue(n > 10000, "only " + n + " commands");
    }

    /** Its clock sends a step only when something moves, and the last thing it sends takes all of it away; a newer moment does so at once. */
    @Test
    void itsClockIsQuietWhileItStandsAndLeavesNothingBehind() {
        for (Moment.Show s : all()) {
            List<String> sent = new ArrayList<>();
            boolean[] still = {true};
            Runner r = Moment.play(kit, s, 1000, Moment.LONG, false, cmd -> sent.add(last(cmd)), () -> still[0]);
            long now = 1000;
            while (r.run(now)) now += 33;
            assertTrue(now >= 1000 + Moment.LONG && now < 1000 + Moment.LONG + 40, "it stands " + (now - 1000));
            assertTrue(sent.size() >= 14 && sent.size() < 40, s.crest() + " sends " + sent.size() + " steps");
            assertEquals("#RpgMoment.Visible", sent.getLast());
            sent.clear();
            r = Moment.play(kit, s, 1000, Moment.LONG, false, cmd -> sent.add(last(cmd)), () -> still[0]);
            assertTrue(r.run(1300));
            still[0] = false;
            assertTrue(!r.run(1333));
            assertEquals("#RpgMoment.Visible", sent.getLast());
        }
    }

    private static String last(UICommandBuilder cmd) {
        return cmd.getCommands()[cmd.getCommands().length - 1].selector;
    }

    /** The level's crest hangs over the tablet that says what else there was, and does not lie on its words. */
    @Test
    void aLevelStandsOverItsTablet() {
        Moment.Show s = Moment.level(kit, 7);
        double[] tablet = kit.places.real("RpgTellAll"), who = kit.places.real("RpgTellWho");
        double foot = (s.top() + s.h()) * Zoom.MOMENT;
        assertTrue(foot <= tablet[1] + 4, "the crest ends at " + foot + ", the tablet begins at " + tablet[1]);
        assertTrue(foot < who[1]);
    }
}
