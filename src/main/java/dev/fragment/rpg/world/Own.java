package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Archetype;
import com.hypixel.hytale.component.ComponentType;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.entity.effect.ActiveEntityEffect;
import com.hypixel.hytale.server.core.entity.effect.EffectControllerComponent;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.inventory.InventoryComponent;
import com.hypixel.hytale.server.core.inventory.ItemStack;
import com.hypixel.hytale.server.core.inventory.container.ItemContainer;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.damage.DeathComponent;
import com.hypixel.hytale.server.core.modules.entitystats.EntityStatMap;
import com.hypixel.hytale.server.core.modules.entitystats.asset.DefaultEntityStatTypes;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.npc.components.NPCComponent;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/**
 * What is a player's own, written down in words: every item in every slot, his game mode, his size, what is on him, the parts of the
 * screen he sees. Two of these compared say what a journey took from him or left on him (Trials). And who else is in a world.
 */
final class Own {
    private Own() { }

    /** What comes and goes on a player by itself: no sign of ours. */
    private static final Set<String> PASSING = Set.of("Teleport", "PendingTeleport", "KnockbackComponent", "InstanceEntityConfig", "TeleportHistory", "TeleportRecord", "ChunkUnloadingInfo");

    static Map<String, String> of(Store<EntityStore> store, Ref<EntityStore> ref) {
        Map<String, String> out = new TreeMap<>();
        Player p = store.getComponent(ref, Player.getComponentType());
        out.put("mode", String.valueOf(p.getGameMode()));
        items(out, "hotbar", store.getComponent(ref, InventoryComponent.Hotbar.getComponentType()));
        items(out, "storage", store.getComponent(ref, InventoryComponent.Storage.getComponentType()));
        items(out, "armour", store.getComponent(ref, InventoryComponent.Armor.getComponentType()));
        items(out, "utility", store.getComponent(ref, InventoryComponent.Utility.getComponentType()));
        items(out, "tools", store.getComponent(ref, InventoryComponent.Tool.getComponentType()));
        items(out, "backpack", store.getComponent(ref, InventoryComponent.Backpack.getComponentType()));
        InventoryComponent.Utility off = store.getComponent(ref, InventoryComponent.Utility.getComponentType());
        if (off != null) out.put("off hand's slot", String.valueOf(off.getActiveSlot()));
        ModelComponent m = store.getComponent(ref, ModelComponent.getComponentType());
        if (m != null && m.getModel() != null) out.put("body", m.getModel().getModelAssetId() + " x" + m.getModel().getScale());
        EffectControllerComponent fx = store.getComponent(ref, EffectControllerComponent.getComponentType());
        if (fx != null && fx.getAllActiveEntityEffects() != null) for (ActiveEntityEffect e : fx.getAllActiveEntityEffects()) out.put("effect " + e.getEntityEffectIndex(), "on");
        EntityStatMap stats = store.getComponent(ref, EntityStatMap.getComponentType());
        if (stats != null && stats.get(DefaultEntityStatTypes.getHealth()) != null) out.put("health at most", String.valueOf(stats.get(DefaultEntityStatTypes.getHealth()).getMax()));
        out.put("screens of ours", new TreeSet<>(p.getHudManager().getCustomHuds().keySet()).toString());
        out.put("parts of the screen", new TreeSet<>(p.getHudManager().getVisibleHudComponents()).toString());
        if (store.getComponent(ref, DeathComponent.getComponentType()) != null) out.put("dead", "yes");
        Archetype<EntityStore> a = store.getArchetype(ref);
        for (int i = a.getMinIndex(); i < a.length(); i++) {
            ComponentType<EntityStore, ?> t = a.get(i);
            if (t != null && !PASSING.contains(t.getTypeClass().getSimpleName())) out.put("part " + t.getTypeClass().getSimpleName(), "there");
        }
        return out;
    }

    private static void items(Map<String, String> out, String where, InventoryComponent c) {
        if (c == null || c.getInventory() == null) return;
        ItemContainer inv = c.getInventory();
        for (short i = 0; i < inv.getCapacity(); i++) {
            ItemStack s = inv.getItemStack(i);
            if (s != null && !s.isEmpty()) out.put(where + " " + (i + 1), ItemStack.CODEC.encode(s).toString());
        }
    }

    /** What is not as it was, a line each. */
    static List<String> differs(Map<String, String> was, Map<String, String> is) {
        List<String> out = new ArrayList<>();
        for (Map.Entry<String, String> e : was.entrySet()) {
            String now = is.get(e.getKey());
            if (!e.getValue().equals(now)) out.add(e.getKey() + ": was " + e.getValue() + ", is " + (now == null ? "gone" : now));
        }
        for (Map.Entry<String, String> e : is.entrySet()) if (!was.containsKey(e.getKey())) out.add(e.getKey() + ": was not there, is " + e.getValue());
        return out;
    }

    /** Everything in a world that is no player: how many of what. */
    static Map<String, Integer> others(Store<EntityStore> store) {
        return others(store, null, 0);
    }

    /** The same, only of what stands within so many blocks of a place; at null: everywhere. */
    static Map<String, Integer> others(Store<EntityStore> store, Vector3d at, double within) {
        Map<String, Integer> out = new TreeMap<>();
        store.forEachChunk((chunk, buffer) -> {
            for (int i = 0; i < chunk.size(); i++) {
                if (chunk.getComponent(i, Player.getComponentType()) != null) continue;
                NPCComponent n = chunk.getComponent(i, NPCComponent.getComponentType());
                ModelComponent m = chunk.getComponent(i, ModelComponent.getComponentType());
                TransformComponent t = at == null ? null : chunk.getComponent(i, TransformComponent.getComponentType());
                if (at != null && (t == null || t.getPosition().distance(at) > within)) continue;
                out.merge(n != null ? "creature " + n.getRoleName() : m != null && m.getModel() != null ? "thing " + m.getModel().getModelAssetId() : "other", 1, Integer::sum);
            }
        });
        return out;
    }
}
