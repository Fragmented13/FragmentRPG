package dev.fragment.rpg.world;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** What is kept for a player on disk is owed until the game has written him down with it: at no moment is there neither (Owed). What the server does with it is held by the trials (world/Trials: crash, bag). */
class OwedTest {
    @Test
    void whatIsGivenBackIsStillThereUntilHeIsWrittenDown(@TempDir Path dir) throws Exception {
        Path f = dir.resolve("hotbar.json");
        assertNull(Owed.due(f), "nothing was kept");
        Files.writeString(f, "his own");
        assertEquals(f, Owed.due(f));
        Owed.given(f);                                  // he is on his way out; the game dies before it has written him down
        assertFalse(Files.exists(f), "the next fight must not take it for one that never ended");
        assertTrue(Owed.due(f) != null, "his next login finds it");
        assertEquals("his own", Files.readString(Owed.due(f)));
        Owed.given(f);                                  // given back again at that login
        assertEquals("his own", Files.readString(Owed.due(f)));
        Owed.forget(f);                                 // and written down
        assertNull(Owed.due(f));
    }

    @Test
    void theFightUnderWayComesBeforeTheOneBefore(@TempDir Path dir) throws Exception {
        Path f = dir.resolve("hotbar.json");
        Files.writeString(f, "before the first fight");
        Owed.given(f);
        Files.writeString(f, "before the second fight");            // begun before he was written down
        assertEquals("before the second fight", Files.readString(Owed.due(f)));
        Owed.forget(f);                                 // the first one's writing is done now: the second's file is none of its business
        assertEquals("before the second fight", Files.readString(Owed.due(f)));
        Owed.given(f);
        assertEquals("before the second fight", Files.readString(Owed.due(f)));
    }
}
