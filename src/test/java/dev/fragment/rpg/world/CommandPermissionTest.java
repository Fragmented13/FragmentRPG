package dev.fragment.rpg.world;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.hypixel.hytale.server.core.command.system.AbstractCommand;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

/**
 * Which /rpg subcommands need fragment.rpg.admin (the review of Dec 16, F5), read off the command objects the game
 * itself would register: the testers' tools and what changes the server for everyone are gated, with every usage
 * variant; what a player needs to play stays open. That an operator passes is not tested here (no server): the game's
 * default group hytale:Admin holds "*" (read from HytalePermissionsProvider, 0.8.1; tech notes).
 */
class CommandPermissionTest {
    private static final Set<String> ADMIN = Set.of("win", "skip", "check", "stage", "look", "rules");
    private static final Set<String> OPEN = Set.of("fight", "run", "stop", "speed", "calm", "quiet", "walk", "journey", "map", "voice", "home");

    @Test
    void theTestersToolsNeedThePermissionAndPlayStaysOpen() {
        RpgCommand rpg = new RpgCommand(null);
        Map<String, AbstractCommand> subs = rpg.getSubCommands();
        Set<String> all = new TreeSet<>();
        all.addAll(ADMIN);
        all.addAll(OPEN);
        assertEquals(all, new TreeSet<>(subs.keySet()), "every subcommand is sorted into one of the two lists");
        for (String name : ADMIN) {
            AbstractCommand c = subs.get(name);
            assertEquals(RpgCommand.ADMIN, c.getPermission(), name);
            assertEquals(List.of(RpgCommand.ADMIN_GROUP), c.getPermissionGroups(), name + ": its group");
            for (AbstractCommand v : c.getVariantCommands()) assertEquals(RpgCommand.ADMIN, v.getPermission(), name + ", a form with words");
        }
        for (String name : OPEN) {
            AbstractCommand c = subs.get(name);
            assertNull(c.getPermission(), name + " is open");
            for (AbstractCommand v : c.getVariantCommands()) assertNull(v.getPermission(), name + ", a form with words, is open");
        }
        assertTrue(subs.get("check").getVariantCommands().size() > 0, "the control: variants are seen");
    }
}
