package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dev.fragment.rpg.rules.Rng;
import dev.fragment.rpg.rules.Rules;
import dev.fragment.rpg.rules.RulesData;
import dev.fragment.rpg.rules.Run;
import dev.fragment.rpg.rules.sim.Parties;
import dev.fragment.rpg.stage.Road;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

/** A player's saved run on disk: written whole, read back as it was, set aside when unreadable, gone when deleted. */
class RunSavesTest {
    @TempDir
    Path dir;

    @Test
    void aRunIsWrittenReadBackAndDeleted() throws Exception {
        Path was = Hotbars.dir;
        Hotbars.dir = dir;
        try {
            Rules k = Rules.defaults();
            RulesData d = RulesData.defaults();
            UUID who = UUID.randomUUID();
            assertEquals(0, RunSaves.stage(who));
            assertNull(RunSaves.read(null, who));
            Road road = new Road(new Run(k, d, Parties.heroes(d, "coop"), Parties.allies(d, "coop"), new Rng(3), 2));
            RunSaves.write(null, who, road, 3L, true);
            assertEquals(1, RunSaves.stage(who));
            RunSaves.Saved s = RunSaves.read(null, who);
            assertNotNull(s);
            assertEquals(3L, s.seed());
            assertTrue(s.coop());
            assertEquals(road.toJson(), s.road().toJson());
            assertFalse(Files.exists(dir.resolve("runs").resolve(who + ".json.tmp")), "no half-written file is left");
            RunSaves.delete(null, who);
            assertEquals(0, RunSaves.stage(who));
            // a file that cannot be read is set aside, and the player is told there is none
            Files.createDirectories(dir.resolve("runs"));
            Files.writeString(dir.resolve("runs").resolve(who + ".json"), "{\"stage\": 4, \"road\": {}}", StandardCharsets.UTF_8);
            assertNull(RunSaves.readQuietly(who));
            assertTrue(Files.exists(dir.resolve("runs").resolve(who + ".json.bad")));
            assertEquals(0, RunSaves.stage(who));
        } finally {
            Hotbars.dir = was;
        }
    }
}
