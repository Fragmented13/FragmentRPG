package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.particle.config.ParticleSystem;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.ParticleUtil;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.home.BasePlan;
import dev.fragment.rpg.home.HomePlan;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * A place of the base goes up in front of whoever is there. Home puts its blocks down layer by layer, the lowest first, the old ones gone as the new ones come
 * ({@link Home#become}); this is what goes with it: whoever stands where a wall will be steps out before it, dust flies where a layer is laid, a hammer falls on
 * wood and on stone, and something rings when it stands.
 */
final class HomeBuild {
    static final String DUST = "Rpg_Base_Dust";
    /** So long between two blows, ms. */
    private static final long BLOWS = 330;

    /** The ground a place takes, its level before and after together: x and z from, to; how high it reaches; in front of it one looks at it. */
    private record Plot(BasePlan.Place place, int x0, int z0, int x1, int z1, int top, HomePlan.Spot stand, List<HomePlan.Cell> cells) {
        boolean holds(double x, double z, double by) {
            return x > x0 - by && x < x1 + 1 + by && z > z0 - by && z < z1 + 1 + by;
        }
    }

    private final Home home;
    private final List<Plot> plots = new ArrayList<>();

    /** The levels are set in the home's own base here: what follows lays them. */
    HomeBuild(Home home, Map<String, Integer> levels) {
        this.home = home;
        levels.forEach((key, n) -> {
            BasePlan.Place p = home.plan.base().place(key);
            if (p == null || home.stage() < p.since()) {
                home.base.set(key, n);
                return;
            }
            BasePlan.Level was = p.at(home.base.level(key));
            home.base.set(key, n);
            BasePlan.Level now = p.at(home.base.level(key));
            if (was == now) return;
            int x0 = 999, z0 = 999, x1 = -999, z1 = -999, top = 0;
            List<HomePlan.Cell> all = new ArrayList<>();
            for (Map.Entry<HomePlan.Cell, HomePlan.Block> e : now.blocks().entrySet()) {
                HomePlan.Cell c = e.getKey();
                if (e.getValue().equals(was.blocks().get(c)) || e.getValue().nothing()) continue;
                x0 = Math.min(x0, c.x());
                x1 = Math.max(x1, c.x());
                z0 = Math.min(z0, c.z());
                z1 = Math.max(z1, c.z());
                top = Math.max(top, c.y());
                all.add(c);
            }
            if (!all.isEmpty()) plots.add(new Plot(p, x0, z0, x1, z1, top, now.stand(), all));
        });
    }

    /** Whoever stands where it goes up steps out before it and looks on; a player too, or he would stand in a wall. */
    void aside() {
        Store<EntityStore> store = home.world.getEntityStore().getStore();
        long now = System.currentTimeMillis();
        boolean any = false;
        for (Plot p : plots) {
            double fx = p.stand.x() - p.stand.lookX(), fz = p.stand.z() - p.stand.lookZ(), l = Math.max(1e-6, Math.hypot(fx, fz));
            fx /= l;
            fz /= l;
            int k = 0;
            for (HomePeople.Body b : home.people.all()) {
                boolean keeps = b.is.who().equals(p.place.keeper());
                if (!keeps && !p.holds(b.at.x, b.at.z, 0.4) || b.walks()) continue;
                double side = (k % 2 == 0 ? 1 : -1) * (1.4 + 1.1 * (k / 2)), out = 1.6 + 0.5 * k;
                k++;
                home.day.sent(b.is.who(), new BasePlan.Work(p.stand.x() + fx * out - fz * side, p.stand.y(), p.stand.z() + fz * out + fx * side, p.stand.lookX(), p.stand.lookZ(), "watch"), now);
                any = true;
            }
            for (PlayerRef r : home.world.getPlayerRefs()) {
                Ref<EntityStore> ref = r.getReference();
                TransformComponent tc = ref == null || !ref.isValid() || ref.getStore() != store ? null : store.getComponent(ref, TransformComponent.getComponentType());
                if (tc == null || !p.holds(tc.getPosition().x, tc.getPosition().z, 0.3) || tc.getPosition().y > HomeBlocks.GROUND + p.top + 2) continue;
                Battle.placeFacing(store, ref, new Vector3d(p.stand.x() + fx * 4, p.stand.y() + HomeBlocks.GROUND, p.stand.z() + fz * 4), Realm.yaw(-fx, -fz));
            }
        }
        if (any) home.go(store);
    }

    /** Dust and blows for as long as it takes, ms; then it stands, and that is heard. */
    void shows(long lasts) {
        for (Plot p : plots) {
            int bottom = p.cells.stream().mapToInt(HomePlan.Cell::y).min().orElse(0);
            for (long at = 0; at < lasts; at += BLOWS) {
                double share = (double) at / Math.max(1, lasts);
                int level = bottom + (int) Math.round(share * (p.top - bottom)), n = (int) (at / BLOWS);
                List<HomePlan.Cell> layer = p.cells.stream().filter(c -> c.y() == level).toList();
                if (layer.isEmpty()) continue;
                HomePlan.Cell a = layer.get(Math.floorMod(n * 7919, layer.size())), b = layer.get(Math.floorMod(n * 104729 + 13, layer.size()));
                home.later(at, () -> {
                    puff(a);
                    if (n % 2 == 0) puff(b);
                    home.hears((ears, ref) -> ears.at(home.world.getEntityStore().getStore(), ref, n % 3 == 2 ? "SFX_Rpg_Stuff_Stone" : n % 3 == 1 ? "SFX_Rpg_Hit_Chop_Light" : "SFX_Rpg_Stuff_Wood", spot(a), 1.1));
                });
            }
        }
        home.later(lasts + 150, () -> home.hears((ears, ref) -> ears.role("level")));
    }

    private static Vector3d spot(HomePlan.Cell c) {
        return new Vector3d(c.x() + 0.5, c.y() + HomeBlocks.GROUND + 0.5, c.z() + 0.5);
    }

    private void puff(HomePlan.Cell c) {
        try {
            if (ParticleSystem.getAssetMap().getAsset(DUST) == null) {
                Quiet.note("no particle system named " + DUST + ": nothing flies where the base is built");
                return;
            }
            List<Ref<EntityStore>> to = new ArrayList<>();
            home.hears((ears, ref) -> to.add(ref));
            if (!to.isEmpty()) ParticleUtil.spawnParticleEffect(DUST, spot(c), to, home.world.getEntityStore().getStore());
        } catch (RuntimeException e) {
            Quiet.once("the dust of the base", e);
        }
    }
}
