package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.HomePlan;
import dev.fragment.rpg.rules.RulesData;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * A fight in the ring at home, against whomever he names: nothing is won, nothing is lost and nobody is hurt by it. The band he walks with leaves its places for it and
 * comes back to them from the ring; he stands at the ring's edge again when it is over. The fight itself is the same as any (Battle.practice): it only has a middle given.
 */
final class HomePractice {
    private HomePractice() { }

    /** What is wrong with these names, or null: one to four, each an enemy of the rules or the dummy. */
    static String wrong(List<String> foes) {
        if (foes.size() > 4) return "Four at the most.";
        for (String f : foes) {
            if (f.equals(Dummy.NAME)) continue;
            try {
                RulesData.defaults().enemy(f);
            } catch (RuntimeException e) {
                return "Nobody is called " + f + ": a name as the cards have it (Wolf, Trork Warrior), or " + Dummy.NAME + ".";
            }
        }
        return null;
    }

    /** Starts one. foes: names as the rules have them, one to four; empty: a dummy that takes every blow and gives none. Null if it plays, or why it cannot. */
    static String start(Home home, PlayerRef player, List<String> foes) {
        HomePlan.Spot s = home.plan.spot("ring");
        Ref<EntityStore> ref = player.getReference();
        if (ref == null || !ref.isValid() || Homes.of(ref.getStore().getExternalData().getWorld()) != home) return "The ring is at home: /rpg home.";
        if (home.building()) return "Something is being put up: a moment.";
        Store<EntityStore> store = ref.getStore();
        Vector3d middle = new Vector3d(s.x(), s.y() + HomeBlocks.GROUND, s.z());
        float yaw = Realm.yaw(s.lookX() - s.x(), s.lookZ() - s.z());
        List<String> gone = new ArrayList<>(), against = foes.isEmpty() ? List.of(Dummy.NAME) : foes;
        long seed = Journeys.seedWith(RpgPlugin.get().look().heroes, home.sits());                 // (those who walk with him are drawn by a seed, as on a journey)
        String why = Battle.practice(RpgPlugin.get(), store, ref, player, home.world, seed, middle, yaw, against, gone);
        if (why != null) return why;
        home.lends(gone);
        RpgPlugin.get().info("home: %s practises in the ring against %s; %s left their places for it", player.getUsername(), String.join(", ", against), String.join(", ", gone));
        return null;
    }

    /** Where he stands when it is over: at the ring's edge, before the yard, his eyes on it; and the band goes back to what it was at. */
    static void over(World world, PlayerRef player) {
        Home home = Homes.of(world);
        if (home == null) return;
        HomePlan.Spot s = home.plan.spot("ring");
        Ref<EntityStore> ref = player.getReference();
        if (ref != null && ref.isValid() && ref.getStore() == home.world.getEntityStore().getStore()) {
            Battle.placeFacing(ref.getStore(), ref, new Vector3d(s.x() - 6.2, s.y() + HomeBlocks.GROUND, s.z()), Realm.yaw(1, 0));
        }
        home.back(new Vector3d(s.x() - 3, s.y() + HomeBlocks.GROUND, s.z()));
    }
}
