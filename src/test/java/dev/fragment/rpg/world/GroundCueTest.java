package dev.fragment.rpg.world;

import dev.fragment.rpg.rules.Unit;
import dev.fragment.rpg.stage.Cue;
import dev.fragment.rpg.stage.Grounds;
import dev.fragment.rpg.stage.Stage;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Where a GROUND cue lays its look, and that the class that shows the ground never writes the world. */
class GroundCueTest {
    private static final Stage.Seat HERO = new Stage.Seat(-4, 0.5, new Stage.Size(0.23, 0.20, 0.39, 1.89), false);
    private static final Stage.Seat WOLF = new Stage.Seat(4, -1.2, new Stage.Size(1.50, 1.69, 0.49, 1.76), true), OTHER = new Stage.Seat(4, 1.2, WOLF.size(), true);
    private static final List<Stage.Seat> RANK = List.of(WOLF, OTHER);

    @Test
    void aLookLiesWhereItsCueSays() {
        Grounds.Place spot = GroundCue.place("spot", WOLF, null, RANK, RANK);
        assertEquals(4.095, spot.f(), 1e-9, "under the middle of its body, not under its feet");
        assertEquals(-1.2, spot.r(), 1e-9);
        assertEquals(1.595 + 1.1, GroundCue.place("around", WOLF, null, RANK, RANK).along(), 1e-9, "a ring clear of its nose and its tail");
        assertEquals(0, GroundCue.place("rank", WOLF, null, RANK, RANK).r(), 1e-9);
        // before a rank: across the lane, on the side the other rank stands on
        Grounds.Place before = GroundCue.place("before", WOLF, null, RANK, RANK), mine = GroundCue.place("before", HERO, null, List.of(HERO), List.of(HERO));
        assertTrue(before.f() < WOLF.f0() && before.f() == before.toF() && before.r() < -1.2 && before.toR() > 1.2, "before the wolves: " + before);
        assertTrue(mine.f() > HERO.f1(), "before the hero: " + mine);
        Grounds.Place line = GroundCue.place("line", HERO, WOLF, RANK, RANK);
        assertTrue(line.f() < -3.9 && line.toF() > 4 && line.r() == 0.5 && line.toR() == -1.2);
        assertNull(GroundCue.place("line", HERO, null, RANK, RANK), "a line to nobody");
    }

    @Test
    void theCuesSayWhatTheGroundNeeds() {
        Unit nobody = null;
        Cue lay = Cue.lay(480, "meteor", "crater", "spot", nobody, null, 0), wall = Cue.lay(0, "w", "wall", "before", nobody, null, 3);
        assertTrue(lay.kind == Cue.Kind.GROUND && lay.what.equals("lay") && lay.text.equals("crater") && lay.asset.equals("meteor") && lay.word.equals("spot") && Double.isNaN(lay.to));
        assertEquals(3, wall.to, 0);
        assertEquals("rows", Cue.rows(0, "w", 2).what);
        assertEquals("lift", Cue.rows(0, "w", 0).what);
        assertFalse(lay.motion(), "a player with motion reduced sees the same ground");
    }

    @Test
    void theWorldIsNeverWritten() throws IOException {
        String source = Files.readString(Path.of("src/main/java/dev/fragment/rpg/world/GroundCue.java"));
        for (String word : List.of("setBlock(", "BlockOperations", "placeBlock", "breakBlock", "markNeedsSaving")) assertFalse(source.contains(word), "GroundCue calls " + word);
    }
}
