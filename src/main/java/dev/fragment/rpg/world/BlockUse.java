package dev.fragment.rpg.world;

import com.hypixel.hytale.protocol.InteractionType;
import com.hypixel.hytale.server.core.asset.type.blocktype.config.BlockType;
import com.hypixel.hytale.server.core.modules.interaction.interaction.config.Interaction;
import com.hypixel.hytale.server.core.modules.interaction.interaction.config.RootInteraction;
import com.hypixel.hytale.server.core.modules.interaction.interaction.config.client.ChangeStateInteraction;
import com.hypixel.hytale.server.core.universe.world.World;
import org.joml.Vector3i;

import java.util.Set;

/**
 * What the game itself may do with a block where nothing is kept (on a journey, at home): one sits on a chair and opens a door, and on a
 * journey one puts a lamp out or lights it. A chest, a bench, a bed and a page of the game's own are not for there: the camp's furnace
 * opened the game's window with his own things in it, over the fire (Angel's play of Dec 23).
 */
final class BlockUse {
    private static final Set<String> LEFT = Set.of("Block_Seat", "Door", "Door_Horizontal");

    private BlockUse() { }

    /** Whether F on this block is left to the game; lamps: those too. */
    static boolean leaves(World world, Vector3i at, boolean lamps) {
        int id = new Cells(world).id(at.x, at.y, at.z);
        BlockType t = id <= 0 ? null : BlockType.getAssetMap().getAsset(id);
        String use = t == null ? null : t.getInteractions().get(InteractionType.Use);
        return use == null || LEFT.contains(use) || lamps && turns(use);
    }

    /** Whether all a use does is to turn the block from one state into another: a lamp, a candle. */
    private static boolean turns(String use) {
        RootInteraction r = RootInteraction.getAssetMap().getAsset(use);
        if (r == null || r.getInteractionIds() == null || r.getInteractionIds().length == 0) return false;
        for (String i : r.getInteractionIds()) if (!(Interaction.getAssetMap().getAsset(i) instanceof ChangeStateInteraction)) return false;
        return true;
    }
}
