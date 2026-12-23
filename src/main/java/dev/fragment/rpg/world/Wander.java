package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Transform;
import com.hypixel.hytale.protocol.ChangeVelocityType;
import com.hypixel.hytale.protocol.VelocityThresholdStyle;
import com.hypixel.hytale.protocol.packets.interface_.EventTitleStyle;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.entity.knockback.KnockbackComponent;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.entity.teleport.Teleport;
import com.hypixel.hytale.server.core.modules.splitvelocity.VelocityConfig;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.server.core.util.EventTitleUtil;
import org.joml.Vector3d;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * An eye on whoever walks a land: turned round where the land ends, called back from far off the road, set back on firm
 * ground after a fall out of it; and a line in the log at every clearing, so that a walk can be read afterwards. Five
 * looks a second, on the land's own thread. Nobody in a fight is touched.
 */
final class Wander {
    private Wander() { }

    /** Off the road by this much one is told; by FAR one stands on the road again. */
    static final double TOLD = 32, FAR = 46;
    /** Below the road by this much and still falling: that is no hill any more. */
    static final double DEEP = 12;
    private static final long EVERY = 200;

    private static final class Walk {
        final long began = System.currentTimeMillis();
        long toldAt, pushedAt;
        int clearing = -1;
        double walked, strayed;
        boolean far;
        Vector3d last;
        /** Firm ground, a few steps from any end of the land. */
        Vector3d safe;
    }

    private static final Map<UUID, Walk> WALKS = new ConcurrentHashMap<>();
    private static final Map<String, AtomicBoolean> BUSY = new ConcurrentHashMap<>();
    private static long next;

    static void begin(PlayerRef p) {
        WALKS.put(p.getUuid(), new Walk());
    }

    /** From the plugin's ticker: a look at every land with somebody in it. */
    static void tickAll() {
        long now = System.currentTimeMillis();
        if (now < next) return;
        next = now + EVERY;
        for (Realm r : Realm.all()) {
            World w = r.world();
            if (!w.isAlive() || w.getPlayerCount() == 0) continue;
            AtomicBoolean busy = BUSY.computeIfAbsent(w.getName(), k -> new AtomicBoolean());
            if (!busy.compareAndSet(false, true)) continue;          // the last look still waits for the land's thread
            w.execute(() -> {
                try {
                    for (PlayerRef p : w.getPlayerRefs()) look(r, p, now);
                } catch (RuntimeException e) {
                    Quiet.once("a look at a walk", e);
                } finally {
                    busy.set(false);
                }
            });
        }
        if (Realm.all().isEmpty()) BUSY.clear();
    }

    private static void look(Realm r, PlayerRef p, long now) {
        Ref<EntityStore> ref = p.getReference();
        Walk k = WALKS.get(p.getUuid());
        if (k == null || ref == null || !ref.isValid() || Battles.get(p.getUuid()) != null) return;
        Store<EntityStore> store = ref.getStore();
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (tc == null) return;
        Vector3d at = new Vector3d(tc.getPosition()), from = thrown(p.getUuid(), at, now);
        if (from != null) {
            turn(store, ref, from, null);
            k.last = null;
            return;
        }
        int x = (int) Math.floor(at.x), z = (int) Math.floor(at.z), under = under(r, x, (int) Math.floor(at.y + 0.1), z), brink = r.trail.map.brink(x, z);
        double away = r.corridor.away(at.x, at.z);
        int[] back = r.corridor.back(at.x, at.z);
        if (k.last != null) k.walked += Math.min(12, Math.hypot(at.x - k.last.x, at.z - k.last.z));
        Vector3d went = k.last == null ? new Vector3d() : new Vector3d(at.x - k.last.x, 0, at.z - k.last.z);
        k.last = at;
        k.strayed = Math.max(k.strayed, away);
        enter(r, p, k, at, now);
        if (under < 0 || at.y < back[1] - DEEP && under > 4) {               // nothing below, or a long way to fall
            if (k.safe != null && at.y > k.safe.y - 3 && under >= 0) return;
            RpgPlugin.get().info("walk: %s fell at %.0f %.0f %.0f, %.0f blocks from the road, and stands on firm ground again", p.getUsername(), at.x, at.y, at.z, away);
            turn(store, ref, k.safe != null ? k.safe : new Vector3d(back[0] + 0.5, back[1] + 1, back[2] + 0.5), back);
            tell(p, k, now, "The land ends there.", "The road goes on behind you.");
            return;
        }
        if (away > FAR) {
            RpgPlugin.get().info("walk: %s was %.0f blocks from the road at %.0f %.0f %.0f and is back on it", p.getUsername(), away, at.x, at.y, at.z);
            k.safe = new Vector3d(back[0] + 0.5, back[1] + 1, back[2] + 0.5);
            turn(store, ref, k.safe, null);
            tell(p, k, 0, "You find the road again.", null);
            k.far = false;
            return;
        }
        if (away > TOLD && !k.far) {
            k.far = true;
            tell(p, k, now, "The lanterns are far behind you.", "The road lies to the " + wind(back[0] - at.x, back[2] - at.z) + ".");
        } else if (away < TOLD - 8) {
            k.far = false;
        }
        if (brink <= 3 || end(r, x, z, at, went)) {                         // a soft hand back from the edge
            if (now - k.pushedAt > 450) {
                double dx = back[0] + 0.5 - at.x, dz = back[2] + 0.5 - at.z, l = Math.max(1e-6, Math.hypot(dx, dz));
                push(store, ref, dx / l * 6, 3.2, dz / l * 6);
                k.pushedAt = now;
                tell(p, k, now, "The land ends here.", null);
            }
        } else if (under <= 1 && brink > 5) {
            k.safe = at;
        }
    }

    /** Beyond what was read of the land: does it end two or three steps on, the way one is going? */
    private static boolean end(Realm r, int x, int z, Vector3d at, Vector3d went) {
        if (r.trail.map.in(x, z) || went.length() < 0.2) return false;
        went.normalize();
        for (int k = 2; k <= 3; k++) if (under(r, (int) Math.floor(at.x + went.x * k), (int) Math.floor(at.y + 2), (int) Math.floor(at.z + went.z * k)) < 0) return true;
        return false;
    }

    /** Blocks of air between a foot at y and the first solid thing below it; -1 where there is none down to the bottom; 0 where that cannot be told, as not all of it is loaded. */
    private static int under(Realm r, int x, int y, int z) {
        Cells c = new Cells(r.world());
        boolean all = true;
        for (int k = Math.min(y - 1, 319); k >= 0; k--) {
            int id = c.id(x, k, z);
            if (id < 0) {
                k = (k >> 5) << 5;
                all = false;
                continue;
            }
            if (Ground.solid(id) || c.wet(x, k, z)) return y - 1 - k;
        }
        return all ? -1 : 0;
    }

    /** One line a clearing: when, how far walked, how far off the road on the way. */
    private static void enter(Realm r, PlayerRef p, Walk k, Vector3d at, long now) {
        int c = r.corridor.clearing(at.x, at.z);
        if (c < 0 || c == k.clearing) return;
        RpgPlugin.get().info("walk: %s comes into clearing %d of %s after %.0f s, %.0f blocks walked, never more than %.0f from the road since the last", p.getUsername(), c, r.def.name(),
                (now - k.began) / 1000.0, k.walked, k.strayed);
        k.clearing = c;
        k.strayed = 0;
        dev.fragment.rpg.world.Walk.entered(r, c);
    }

    /** He stands here now, looking this way. */
    static void stand(Store<EntityStore> store, Ref<EntityStore> ref, Vector3d to, float yaw) {
        store.putComponent(ref, Teleport.getComponentType(), Teleport.createForPlayer(new Transform(to.x, to.y, to.z, 0f, yaw, 0f)));
    }

    private static void turn(Store<EntityStore> store, Ref<EntityStore> ref, Vector3d to, int[] look) {
        float yaw = look == null || Math.hypot(look[0] + 0.5 - to.x, look[2] + 0.5 - to.z) < 1 ? (float) (-Math.PI / 2) : Realm.yaw(look[0] + 0.5 - to.x, look[2] + 0.5 - to.z);
        store.putComponent(ref, Teleport.getComponentType(), Teleport.createForPlayer(new Transform(to.x, to.y, to.z, 0f, yaw, 0f)));
    }

    /**
     * How a shove dies away: the numbers the game's own blows carry (Assets, Common_Melee_Damage, 0.8.3). Sent without them, a hand of six
     * blocks a second threw Angel sixty blocks in less than half a second, off the Singing Stones and past every camp's fire (Dec 23).
     */
    private static final VelocityConfig DIES = new VelocityConfig();

    static {
        DIES.setAirResistance(0.97f);
        DIES.setAirResistanceMax(0.96f);
        DIES.setGroundResistance(0.94f);
        DIES.setGroundResistanceMax(0.3f);
        DIES.setThreshold(3f);
        DIES.setStyle(VelocityThresholdStyle.Exp);
    }

    /** Who was shoved, from where and when; and whether anybody is shoved at all: never again once a shove has thrown somebody. */
    private record Shove(Vector3d from, long at) { }

    private static final Map<UUID, Shove> SHOVED = new ConcurrentHashMap<>();
    private static volatile boolean shoves = true;
    /** In so many milliseconds a shove and his own legs together take nobody farther than this. */
    private static final long SHOVE = 900;
    private static final double THROWN = 12;

    /** A soft hand: he is set going this way at these speeds (the walk's own shut road uses it too). */
    static void push(Store<EntityStore> store, Ref<EntityStore> ref, double vx, double vy, double vz) {
        if (!shoves) return;
        PlayerRef p = store.getComponent(ref, PlayerRef.getComponentType());
        TransformComponent tc = store.getComponent(ref, TransformComponent.getComponentType());
        if (p != null && tc != null) SHOVED.put(p.getUuid(), new Shove(new Vector3d(tc.getPosition()), System.currentTimeMillis()));
        KnockbackComponent k = store.ensureAndGetComponent(ref, KnockbackComponent.getComponentType());
        k.setVelocity(new Vector3d(vx, vy, vz));
        k.setVelocityType(ChangeVelocityType.Set);
        k.setVelocityConfig(DIES);
        k.setDuration(0);
        k.setTimer(0);
    }

    /**
     * Where he stood before a shove that has thrown him farther than a hand may, or null: he is put back there, and from then on nobody is
     * shoved any more (the road's end still sets back by itself).
     */
    static Vector3d thrown(UUID id, Vector3d at, long now) {
        Shove s = SHOVED.get(id);
        if (s == null) return null;
        if (Math.hypot(at.x - s.from.x, at.z - s.from.z) > THROWN && now - s.at <= SHOVE) {
            SHOVED.remove(id);
            shoves = false;
            RpgPlugin.get().info("walk: a shove threw somebody %.0f blocks in %d ms: he is put back, and nobody is shoved any more", Math.hypot(at.x - s.from.x, at.z - s.from.z), now - s.at);
            return s.from;
        }
        if (now - s.at > SHOVE) SHOVED.remove(id);
        return null;
    }

    private static void tell(PlayerRef p, Walk k, long now, String line, String more) {
        if (now > 0 && now - k.toldAt < 6000) return;
        k.toldAt = System.currentTimeMillis();
        OnFoot o = Journeys.get(p.getUuid());
        if (o != null) {                                    // on a journey the road has a line of its own for it: a title lay right over that one (Dec 23)
            o.say(line, more);
            return;
        }
        EventTitleUtil.showEventTitleToPlayer(p, Message.raw(line), more == null ? Message.empty() : Message.raw(more), EventTitleStyle.Default, null, 2.5f, 0.4f, 0.8f);
    }

    static String wind(double dx, double dz) {
        String[] w = {"east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"};
        return w[Math.floorMod((int) Math.round(Math.atan2(dz, dx) / (Math.PI / 4)), 8)];
    }
}
