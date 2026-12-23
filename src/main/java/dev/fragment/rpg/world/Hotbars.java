package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.inventory.container.ItemContainer;
import com.hypixel.hytale.server.core.modules.entity.component.PreventInventoryAccess;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.bson.BsonArray;
import org.bson.BsonDocument;
import org.bson.BsonNull;
import org.bson.BsonValue;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * A fight empties the player's hotbar, so the keys 1 to 9 choose skills and nothing is in their hands for the battle
 * camera to see. Their own hotbar is kept on disk while the fight lasts ({@code <data folder>/hotbars/<uuid>.json}) and
 * given back when it ends, when they leave the world ({@link PlayerGuard}), or at their next login after a crash. The
 * lane engine's Hotbars, for 0.7.7's hotbar component.
 */
final class Hotbars {
    private Hotbars() { }

    static Path dir;

    private static Path file(UUID id) {
        return dir.resolve("hotbars").resolve(id + ".json");
    }

    static InventoryComponent.Hotbar hotbar(Store<EntityStore> store, Ref<EntityStore> ref) {
        return ref == null || !ref.isValid() ? null : store.getComponent(ref, InventoryComponent.Hotbar.getComponentType());
    }

    /**
     * The hotbar slot the player has selected (0 to 8), or -1. Read through the player's Inventory, as the lane engine
     * reads its seed picker in the same game (Player inherits LivingEntity.getInventory() in 0.7.7); the Hotbar
     * component is the fallback. In the first play session the component's slot never changed in check 7 while the
     * keys were pressed; check 7 now logs both, to learn which one moves.
     */
    static int activeSlot(Store<EntityStore> store, Ref<EntityStore> ref) {
        if (ref == null || !ref.isValid()) return -1;
        Player p = store.getComponent(ref, Player.getComponentType());
        if (p != null && p.getInventory() != null) return p.getInventory().getActiveHotbarSlot();
        InventoryComponent.Hotbar hb = hotbar(store, ref);
        return hb == null ? -1 : hb.getActiveSlot();
    }

    /** The slot as the Hotbar component has it, or -1 (check 7 compares the two). */
    static int componentSlot(Store<EntityStore> store, Ref<EntityStore> ref) {
        InventoryComponent.Hotbar hb = hotbar(store, ref);
        return hb == null ? -1 : hb.getActiveSlot();
    }

    /**
     * Keeps the player's hotbar on disk and empties it. A hotbar still on disk means a fight never ended: the one in
     * their hands is not theirs, and the one on disk is kept. The slot in the player's hand is left where it is: until
     * 0.1.8 the first slot was made the active one here, by the component and by a SetActiveSlot packet, and the
     * client kept its own all the same. With the third slot in hand before a fight the bar showed Strike and key 3 did
     * nothing, twice over, until another key was pressed (Dec 4): the client sends a slot only when it changes. So the
     * server no longer says anything about the slot, the bar raises the one the client has, and Input asks for a key
     * before it takes a click on a cell that was only inherited.
     */
    static boolean take(Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef player) {
        InventoryComponent.Hotbar hb = hotbar(store, ref);
        if (hb == null) return false;
        ItemContainer inv = hb.getInventory();
        if (load(player.getUuid()) == null) {
            ItemStack[] saved = new ItemStack[inv.getCapacity()];
            for (short i = 0; i < saved.length; i++) saved[i] = inv.getItemStack(i);
            if (!save(player.getUuid(), saved)) return false;     // never empty a hotbar that is not safe on disk
        }
        inv.clear();
        // his bag is shut for as long: what he moved into a hotbar that is not his would be gone with it (the game's own lock, 0.8.3: its
        // server refuses every move of an item, its client does not open the page; it is never saved with him)
        if (RpgPlugin.get().look().walk("bag")) store.putComponent(ref, PreventInventoryAccess.getComponentType(), PreventInventoryAccess.INSTANCE);
        return true;
    }

    /** Gives the hotbar on disk back, and the bag with it. False if there was none. */
    static boolean giveBack(Store<EntityStore> store, Ref<EntityStore> ref, UUID id) {
        if (ref == null || !ref.isValid()) return false;
        store.tryRemoveComponent(ref, PreventInventoryAccess.getComponentType());
        Path f = Owed.due(file(id));
        ItemStack[] saved = f == null ? null : read(f);
        if (saved == null) return false;
        InventoryComponent.Hotbar hb = hotbar(store, ref);
        if (hb == null) return false;
        fill(hb, saved, store.getComponent(ref, InventoryComponent.Storage.getComponentType()));
        Owed.given(file(id), store, ref);
        return true;
    }

    /** The same for a player on their way out of the world, before the game writes them down. */
    static boolean giveBack(Holder<EntityStore> holder, UUID id) {
        holder.tryRemoveComponent(PreventInventoryAccess.getComponentType());
        InventoryComponent.Hotbar hb = holder.getComponent(InventoryComponent.Hotbar.getComponentType());
        ItemStack[] saved = load(id);
        if (hb == null || saved == null) return false;
        fill(hb, saved, holder.getComponent(InventoryComponent.Storage.getComponentType()));
        Owed.given(file(id));
        return true;
    }

    /** The saved hotbar in its slots again. What lies there meanwhile that is neither ours nor the saved one (something was given to him) goes into the bag. */
    private static void fill(InventoryComponent.Hotbar hb, ItemStack[] saved, InventoryComponent.Storage bag) {
        ItemContainer inv = hb.getInventory();
        List<ItemStack> more = new ArrayList<>();
        for (short i = 0; i < inv.getCapacity(); i++) {
            ItemStack s = inv.getItemStack(i);
            if (s != null && !s.isEmpty() && !Hands.ours(s) && !OnFoot.carries(s) && !java.util.Arrays.asList(saved).contains(s)) more.add(s);        // (after a crash his last writing down may still have his own there)
        }
        inv.clear();
        for (short i = 0; i < saved.length && i < inv.getCapacity(); i++) {
            if (saved[i] != null && !saved[i].isEmpty()) inv.setItemStackForSlot(i, saved[i]);
        }
        for (ItemStack s : more) {
            ItemStack rest = bag == null ? s : bag.getInventory().addItemStack(s).getRemainder();
            if (rest != null && !rest.isEmpty()) rest = inv.addItemStack(rest).getRemainder();
            if (rest != null && !rest.isEmpty()) Quiet.note("no room for " + rest.getItemId() + " that was given to a player in the middle of a fight");
        }
    }

    static boolean save(UUID id, ItemStack[] items) {
        try {
            BsonArray arr = new BsonArray();
            for (ItemStack s : items) arr.add(s == null || s.isEmpty() ? BsonNull.VALUE : ItemStack.CODEC.encode(s));
            Path f = file(id);
            Files.createDirectories(f.getParent());
            Path tmp = f.resolveSibling(f.getFileName() + ".tmp");             // whole or not at all: a game that dies in the middle leaves no half of it
            Files.writeString(tmp, new BsonDocument("Hotbar", arr).toJson(), StandardCharsets.UTF_8);
            Files.move(tmp, f, java.nio.file.StandardCopyOption.REPLACE_EXISTING, java.nio.file.StandardCopyOption.ATOMIC_MOVE);
            return true;
        } catch (Exception e) {
            Quiet.once("saving the hotbar of " + id, e);
            return false;
        }
    }

    static ItemStack[] load(UUID id) {
        return Files.exists(file(id)) ? read(file(id)) : null;
    }

    private static ItemStack[] read(Path f) {
        try {
            BsonArray arr = BsonDocument.parse(Files.readString(f, StandardCharsets.UTF_8)).getArray("Hotbar");
            ItemStack[] out = new ItemStack[arr.size()];
            for (int i = 0; i < out.length; i++) {
                BsonValue v = arr.get(i);
                out[i] = v == null || v.isNull() ? null : ItemStack.CODEC.decode(v);
            }
            return out;
        } catch (Exception e) {
            Quiet.once("reading " + f, e);
            return null;
        }
    }
}
