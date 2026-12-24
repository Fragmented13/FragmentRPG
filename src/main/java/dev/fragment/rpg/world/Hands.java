package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Holder;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.component.ArchetypeChunk;
import com.hypixel.hytale.component.CommandBuffer;
import com.hypixel.hytale.component.ComponentType;
import com.hypixel.hytale.component.query.Query;
import com.hypixel.hytale.component.system.EntityEventSystem;
import com.hypixel.hytale.server.core.event.events.ecs.DropItemEvent;
import com.hypixel.hytale.server.core.asset.type.item.config.Item;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.inventory.container.ItemContainer;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.bson.BsonArray;
import org.bson.BsonDocument;
import org.bson.BsonInt32;
import org.bson.BsonNull;
import org.bson.BsonValue;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;

/**
 * The player's own hero holds the weapon of its class while a fight lasts, seen by everybody: the staff, the axe, the sword
 * and shield, the bow the band's people hold, in the step the land has them in (Heroes.step). They are items of ours
 * ({@code Rpg_Hand_*}, tools/hands_rpg.py) that can do nothing: no blow, no shot, nothing to craft or sell. One lies in every slot of the hotbar the
 * fight has emptied ({@link Hotbars} keeps the player's own on disk), so whichever key picks a skill, the weapon stays in the
 * hand; a shield takes the place of what is in the off hand, and that is kept on disk here the same way
 * ({@code <data folder>/hands/<uuid>.json}). The look of the player is their own: nothing of it is touched.
 *
 * <p>Given back always: at the fight's end, as they leave the world, at their next login after a crash. And whatever of
 * ours is still about them then is taken out of everything they carry, should they have moved it; in a fight nothing can be
 * dropped at all ({@link Keeper}).
 */
final class Hands {
    private Hands() { }

    static final String OURS = "Rpg_Hand_";
    /** ... and what is carried on the road between fights: a child of the game's own weapon, so that a first blow can be struck with it. */
    static final String ROAD = "Rpg_Road_";

    /** Is this one of the things a fight puts in a hand? */
    static boolean ours(ItemStack s) {
        return s != null && !s.isEmpty() && s.getItemId() != null && s.getItemId().startsWith(OURS);
    }

    private static Path file(UUID id) {
        return Hotbars.dir.resolve("hands").resolve(id + ".json");
    }

    /**
     * Puts the class's weapon in the hand of a player whose hotbar is kept and empty. right and left: the items' ids, left
     * null for none. False if there is nothing to hold (an item not loaded): then the hand stays empty, as it was.
     */
    static boolean arm(Store<EntityStore> store, Ref<EntityStore> ref, UUID id, String right, String left) {
        try {
            InventoryComponent.Hotbar hb = Hotbars.hotbar(store, ref);
            if (hb == null || right == null || Item.getAssetMap().getAsset(right) == null) return false;
            ItemContainer inv = hb.getInventory();
            for (short i = 0; i < inv.getCapacity(); i++) inv.setItemStackForSlot(i, new ItemStack(right));
            InventoryComponent.Utility off = left == null ? null : store.getComponent(ref, InventoryComponent.Utility.getComponentType());
            if (off == null || Item.getAssetMap().getAsset(left) == null || !keep(id, off)) return true;
            for (short i = 0; i < off.getInventory().getCapacity(); i++) off.getInventory().setItemStackForSlot(i, new ItemStack(left));
            if (off.getActiveSlot() < 0) off.setActiveSlot((byte) 0, ref, store);
            return true;
        } catch (RuntimeException e) {
            Quiet.once("putting a weapon in the hand of " + id, e);
            return false;
        }
    }

    /**
     * What the off hand's slots hold, safe on disk before anything takes their place. What is on disk already is from a fight that never
     * ended, and stays: then only an off hand with nothing of the player's in it is taken. False: it is left alone.
     */
    private static boolean keep(UUID id, InventoryComponent.Utility off) {
        ItemContainer inv = off.getInventory();
        if (Files.exists(file(id))) {
            for (short i = 0; i < inv.getCapacity(); i++) {
                ItemStack s = inv.getItemStack(i);
                if (s != null && !s.isEmpty() && !ours(s)) return false;
            }
            return true;
        }
        try {
            BsonArray arr = new BsonArray();
            for (short i = 0; i < inv.getCapacity(); i++) {
                ItemStack s = inv.getItemStack(i);
                arr.add(s == null || s.isEmpty() ? BsonNull.VALUE : ItemStack.CODEC.encode(s));
            }
            Files.createDirectories(file(id).getParent());
            Files.writeString(file(id), new BsonDocument("Off", arr).append("Slot", new BsonInt32(off.getActiveSlot())).toJson(), StandardCharsets.UTF_8);
            return true;
        } catch (Exception e) {
            Quiet.once("keeping the off hand of " + id, e);
            return false;
        }
    }

    /** Everything as it was: the off hand's own things back, nothing of ours anywhere about the player. After Hotbars has given its part back. */
    static void giveBack(Store<EntityStore> store, Ref<EntityStore> ref, UUID id) {
        if (ref == null || !ref.isValid()) return;
        InventoryComponent.Utility off = store.getComponent(ref, InventoryComponent.Utility.getComponentType());
        int slot = restore(off, id);
        if (slot >= -1 && off != null) {
            off.setActiveSlot((byte) slot, ref, store);
            Owed.given(file(id), store, ref);
        }
        for (ComponentType<EntityStore, ? extends InventoryComponent> t : InventoryComponent.EVERYTHING) sweep(store.getComponent(ref, t));
    }

    /** The same for a player on their way out of the world. */
    static void giveBack(Holder<EntityStore> holder, UUID id) {
        if (restore(holder.getComponent(InventoryComponent.Utility.getComponentType()), id) >= -1) Owed.given(file(id));
        for (ComponentType<EntityStore, ? extends InventoryComponent> t : InventoryComponent.EVERYTHING) sweep(holder.getComponent(t));
    }

    /** Puts what is on disk back; the slot that was in use, or -2 if nothing was kept. */
    private static int restore(InventoryComponent.Utility off, UUID id) {
        Path f = off == null || Hotbars.dir == null ? null : Owed.due(file(id));
        if (f == null) return -2;
        try {
            BsonDocument d = BsonDocument.parse(Files.readString(f, StandardCharsets.UTF_8));
            BsonArray arr = d.getArray("Off");
            ItemContainer inv = off.getInventory();
            inv.clear();
            for (short i = 0; i < arr.size() && i < inv.getCapacity(); i++) {
                BsonValue v = arr.get(i);
                if (v != null && !v.isNull()) inv.setItemStackForSlot(i, ItemStack.CODEC.decode(v));
            }
            return d.getInt32("Slot").getValue();
        } catch (Exception e) {
            Quiet.once("giving back the off hand of " + id, e);
            return -2;
        }
    }

    /** Takes what is ours out of a part of an inventory. */
    private static void sweep(InventoryComponent part) {
        if (part == null || part.getInventory() == null) return;
        try {
            ItemContainer inv = part.getInventory();
            for (short i = 0; i < inv.getCapacity(); i++) if (ours(inv.getItemStack(i))) inv.removeItemStackFromSlot(i);
        } catch (RuntimeException e) {
            Quiet.once("taking a fight's weapon back", e);
        }
    }

    /** In a fight nothing is dropped, and nothing of ours ever is. */
    static final class Keeper extends EntityEventSystem<EntityStore, DropItemEvent.PlayerRequest> {
        Keeper() {
            super(DropItemEvent.PlayerRequest.class);
        }

        @Override
        public void handle(int index, ArchetypeChunk<EntityStore> chunk, Store<EntityStore> store, CommandBuffer<EntityStore> buffer, DropItemEvent.PlayerRequest event) {
            PlayerRef p = chunk.getComponent(index, PlayerRef.getComponentType());
            if (p != null && Battles.get(p.getUuid()) != null) event.setCancelled(true);
        }

        @Override
        public Query<EntityStore> getQuery() {
            return PlayerRef.getComponentType();
        }
    }

    /** The idle one of ours has whoever holds it stand in: its set (PlayerAnimationsId) is the word after our own, Rpg_Hand_Staff_Flame's is Staff. */
    static String idle(String item) {
        return item.substring(OURS.length()).split("_")[0] + ":Idle";
    }

    /** The weapon and the off hand's thing of a class in a step of the band's (heroes.json steps; 0: its hands), or null for bare hands. */
    static List<String> of(Heroes band, String cls, int step) {
        List<String> bare = band.hands.get(cls), ours = bare == null ? null : band.held(cls, step);
        return ours == null ? bare : ours;
    }
}
