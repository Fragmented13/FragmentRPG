package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.asset.type.particle.config.ParticleSystem;
import com.hypixel.hytale.server.core.universe.world.ParticleUtil;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * The boss of a land has fallen, and at the gate of the next the band has better things (heroes.json steps): they stand before him for a
 * moment, lift what they carry one after another in a light, and what it all is called is said once. Then they walk with him. A journey gone
 * on with at a gate has them already, and shows nothing.
 */
final class Arms {
    /** When the first of them lifts a weapon after he has come through the gate, how long after one the next does, and how long each holds it up, ms. */
    static final int FIRST = 1100, APART = 420, HOLDS = 2000;
    /** Where they stand: so many blocks before him along the road, so many to the right of it. */
    static final double[][] ROW = {{4.6, -2.3}, {5.2, 0}, {4.6, 2.3}, {5.8, -4.2}};
    /** How far they stand turned to their left, so that he sees the broad side of what is in their right hand; a staff less, or it stands before the face. Their heads look at him. */
    static final float TURNED = 0.65f, STAFF = 0.38f;
    /** The light a standing stone gives with its gift; it is over by itself. */
    static final String LIGHT = "Rpg_Stone_Gift";

    private Arms() { }

    /** Whoever carries something of a step, the player's own hero first: a name of the band, or the class he plays; with its seat. */
    record Bearer(int seat, String who) { }

    static List<Bearer> bearers(List<BattleUnit> members, int mine) {
        List<Bearer> out = new ArrayList<>();
        out.add(new Bearer(mine, members.get(mine).unit.name));
        for (int i = 0; i < members.size(); i++) if (i != mine && members.get(i).person != null) out.add(new Bearer(i, members.get(i).person.name()));
        return out;
    }

    /** What is said: "Better arms for the band", and what they are, his own first. Null where nobody has any. */
    static String words(Heroes heroes, List<Bearer> who, int step) {
        List<String> of = who.stream().map(b -> heroes.calls(b.who(), step)).filter(java.util.Objects::nonNull).toList();
        return of.isEmpty() ? null : String.join(", ", of);
    }

    /** Shows it; how long it takes, ms: 0 where there is nothing to show. */
    static long shows(OnFoot o) {
        List<Bearer> who = bearers(o.band.members, o.band.mine);
        String all = words(o.look.heroes, who, o.step());
        if (all == null || o.step() < 2) return 0;
        Store<EntityStore> store = o.world.getEntityStore().getStore();
        Vector3d him = new Vector3d(o.band.members.get(o.band.mine).pos);
        float way = o.realm.clearings().getFirst().yawOut();
        double fx = -Math.sin(way), fz = -Math.cos(way);
        int k = 0;
        for (Bearer b : who) {
            if (b.seat() == o.band.mine) continue;
            double[] p = ROW[Math.min(k++, ROW.length - 1)];
            Vector3d at = new Vector3d(him.x + fx * p[0] - fz * p[1], him.y, him.z + fz * p[0] + fx * p[1]);
            double y = Feet.floor(o.world, at.x, at.y, at.z, 2, 3);
            if (Double.isNaN(y)) continue;                      // no ground there: this one stays where he came in
            at.y = y;
            float turned = o.band.members.get(b.seat()).person.idle().startsWith("Staff") ? STAFF : TURNED;
            o.band.wait(store, b.seat(), new Spot("arms:" + b.seat(), at, Realm.yaw(him.x - at.x, him.z - at.z) + turned, 0, null), o.band.clip(b.seat(), "idle"));
        }
        o.say("Better arms", all);
        o.log("better arms, step %d: %s", o.step(), all);
        long from = System.currentTimeMillis() + FIRST;
        for (int i = 0; i < who.size(); i++) {
            Bearer b = who.get(i);
            long when = from + (long) i * APART;
            o.runners.add(now -> {
                if (now < when) return true;
                if (o.state == OnFoot.State.WALK) lifts(o, b.seat());
                return false;
            });
        }
        long over = from + (long) (who.size() - 1) * APART + HOLDS + 100;
        long[] last = {System.currentTimeMillis()};
        o.runners.add(now -> {
            double dt = Math.min(0.2, (now - last[0]) / 1000.0);
            last[0] = now;
            if (now < over && o.state == OnFoot.State.WALK) {
                Vector3d there = o.band.members.get(o.band.mine).pos;
                for (Bearer b : who) if (b.seat() != o.band.mine) o.band.heeds(o.world.getEntityStore().getStore(), b.seat(), there, 12, dt);
                return true;
            }
            if (o.state == OnFoot.State.WALK) for (Bearer b : who) if (b.seat() != o.band.mine) o.band.call(o.world.getEntityStore().getStore(), b.seat());
            return false;
        });
        return over - System.currentTimeMillis();
    }

    private static void lifts(OnFoot o, int seat) {
        Store<EntityStore> store = o.world.getEntityStore().getStore();
        Ref<EntityStore> me = o.player.getReference();
        if (me == null || !me.isValid() || me.getStore() != store) return;
        o.band.rejoices(store, seat, HOLDS);
        o.heard.role("find");
        try {
            if (ParticleSystem.getAssetMap().getAsset(LIGHT) != null) ParticleUtil.spawnParticleEffect(LIGHT, new Vector3d(o.band.members.get(seat).pos), List.of(me), store);
        } catch (RuntimeException e) {
            Quiet.once("the light on a better weapon", e);
        }
    }
}
