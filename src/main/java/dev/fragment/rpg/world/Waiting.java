package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.ModelComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ProjectilePassthrough;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Encounter;
import dev.fragment.rpg.foot.Notice;
import dev.fragment.rpg.rules.Met;
import dev.fragment.rpg.rules.Unit;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The enemies of the stop in sight: the very units that will fight, standing where the site puts them and doing what the
 * journey says. They notice the player by distance, angle, sight and his step (foot.Notice), show it over their heads, and
 * say how they were met (foot.Encounter). The same bodies go into the fight.
 */
final class Waiting {
    /** Whose a waiting body is, for a blow that lands on it (FirstStrike). */
    static final Map<Ref<EntityStore>, OnFoot> BODIES = new ConcurrentHashMap<>();

    /** The clip a body lies or sits in while it waits, best first, by its model's own animation sets (read in 0.8.3's models; they loop). */
    private static final Map<Notice.Doing, List<String>> POSES = Map.of(
            Notice.Doing.ASLEEP, List.of("Sleep", "Laydown"),
            Notice.Doing.EATING, List.of("Eat", "SitGround", "Crouch", "Sit"),
            Notice.Doing.SHARPENING, List.of("SitGround2", "SitGround", "Crouch", "Sit"),
            Notice.Doing.WATCHING, List.of(), Notice.Doing.BIG, List.of());
    /** What one on its feet does now and then, and for how long, ms: it looks about, yawns, sniffs the air. */
    private static final Map<String, Integer> STIRS = new java.util.LinkedHashMap<>();
    /** What it does when it is sure: the first its model has. */
    private static final List<String> STARTS = List.of("Alerted", "Threaten", "Taunt");

    static {
        STIRS.put("Search", 2600);
        STIRS.put("IdleYawn", 2800);
        STIRS.put("SniffAir", 1300);
        STIRS.put("IdlePassive", 2600);
    }

    private final OnFoot o;
    final Notice.Doing doing;
    final List<BattleUnit> foes = new ArrayList<>();
    private final Notice notice = new Notice();
    final Encounter met;
    private final boolean unseen;
    private String sign = "";

    private Waiting(OnFoot o, Notice.Doing doing, List<Met> may, boolean unseen) {
        this.o = o;
        this.doing = doing;
        this.unseen = unseen;
        met = new Encounter(may, unseen);
    }

    /** Stands the units at the site's places. One that cannot be brought in is left to the fight, which tries again. */
    static Waiting stand(OnFoot o, Store<EntityStore> store, List<Unit> units, Site site, String doing, List<Met> may, boolean unseen) {
        Waiting w = new Waiting(o, Notice.Doing.of(doing), may, unseen);
        for (int i = 0; i < units.size(); i++) {
            Spot s = i < site.foes().size() ? site.foes().get(i) : new Spot("foe" + i, new Vector3d(site.fightAt()), (float) (site.fightYaw() + Math.PI), 0, null);
            Look.UnitLook l = o.look.unit(units.get(i).name);
            if (l == null) {
                Quiet.note("clips.json has no look for " + units.get(i).name);
                continue;
            }
            BattleUnit u = new BattleUnit(units.get(i), false, l, s.at(), s.yaw());
            if (!Battle.bringIn(store, u)) continue;
            store.tryRemoveComponent(u.ref, Intangible.getComponentType());                 // a blow must find it
            store.tryRemoveComponent(u.ref, ProjectilePassthrough.getComponentType());      // and an arrow
            BODIES.put(u.ref, o);
            w.foes.add(u);
            w.idle(store, u);
        }
        w.say(store, w.sign());
        return w;
    }

    private String sign() {
        String s = notice.sign();
        return s.isEmpty() && doing == Notice.Doing.ASLEEP ? "z z z" : s;
    }

    private static boolean has(Store<EntityStore> store, BattleUnit u, String set) {
        ModelComponent m = store.getComponent(u.ref, ModelComponent.getComponentType());
        return m != null && m.getModel() != null && m.getModel().getAnimationSetMap() != null && m.getModel().getAnimationSetMap().containsKey(set);
    }

    private static boolean plays(Store<EntityStore> store, BattleUnit u, List<String> sets) {
        for (String set : sets) if (has(store, u, set)) return ClipCue.play(store, u.ref, new Look.Clip(null, set));
        return false;
    }

    /** What it does until it is met: it lies or sits in its pose; one on its feet looks about by turns, never all at once. */
    private void idle(Store<EntityStore> store, BattleUnit u) {
        long first = System.currentTimeMillis() + Battle.SETTLE_MS + 60;
        float home = u.yaw;
        o.runners.add(new Runner() {
            long at = first, until = -1;
            boolean posed;

            @Override
            public boolean run(long now) {
                if (!u.live() || !foes.contains(u) || notice.sure()) return false;
                if (now < at) {
                    if (until >= 0 && now >= until) {
                        until = -1;
                        Battle.settle(store, u.ref);
                    }
                    return true;
                }
                if (!posed) {
                    posed = true;
                    Battle.settle(store, u.ref);
                    if (plays(store, u, POSES.get(doing))) return false;
                }
                at = now + 3200 + (long) (Math.random() * 5200);
                if (notice.level() > 0.04) return true;                 // it has pricked up its ears: it looks where it looks
                u.yaw = Math.random() < 0.5 ? home : home + (float) ((Math.random() - 0.5) * (doing == Notice.Doing.WATCHING ? 1.9 : 0.8));
                Battle.turn(store, u.ref, u.yaw);
                List<String> can = new ArrayList<>();
                for (String set : STIRS.keySet()) if (has(store, u, set)) can.add(set);
                if (can.isEmpty() || Math.random() < 0.4) return true;
                String set = can.get((int) (Math.random() * can.size()));
                ClipCue.play(store, u.ref, new Look.Clip(null, set));
                until = now + STIRS.get(set);
                return true;
            }
        });
    }

    private void say(Store<EntityStore> store, String s) {
        sign = s;
        for (BattleUnit u : foes) if (u.live()) store.ensureAndGetComponent(u.ref, Nameplate.getComponentType()).setText(s);
    }

    /** One tick: null while nothing is decided, else how the fight begins. past: how far the player is beyond them on the road. */
    Met tick(Store<EntityStore> store, double dt, Vector3d player, boolean crouched, boolean sprinting, boolean moving, double past) {
        double near = Double.MAX_VALUE, rate = 0;
        boolean seen = false;
        Vector3d his = new Vector3d(player).add(0, crouched ? 1.0 : 1.5, 0);
        for (BattleUnit u : foes) {
            double dx = player.x - u.pos.x, dz = player.z - u.pos.z, d = Math.hypot(dx, dz);
            near = Math.min(near, d);
            if (unseen || d > doing.far * 1.8) continue;
            double ahead = (-Math.sin(u.yaw) * dx - Math.cos(u.yaw) * dz) / Math.max(d, 1e-6);
            boolean clear = Feet.clear(o.world, new Vector3d(u.pos).add(0, 1.5, 0), his);
            rate = Math.max(rate, Notice.rate(doing, d, ahead, clear, crouched, sprinting, moving));
            seen |= clear && d < 18;
        }
        boolean was = notice.sure();
        if (!unseen && !was) notice.tick(rate, dt);
        if (notice.sure() && !was) wake(store, player);
        String s = sign();
        if (!s.equals(sign)) say(store, s);
        return foes.isEmpty() ? null : met.tick(notice.sure(), near, seen, past, dt);
    }

    /** They know: what they did stops, and they turn to him. */
    void wake(Store<EntityStore> store, Vector3d player) {
        notice.startle();
        for (BattleUnit u : foes) {
            if (!u.live()) continue;
            Battle.settle(store, u.ref);
            u.yaw = Battle.yawToward(u.pos, player);
            Battle.turn(store, u.ref, u.yaw);
            plays(store, u, doing == Notice.Doing.ASLEEP ? List.of("WakeAlerted", "Alerted") : STARTS);
        }
        say(store, "!");
        SoundCue.sound(o.player, o.look.sound("miss", null), 0.9f, 0.7f);
    }

    /** The nearest of them within reach of a hand, or -1. */
    int within(Vector3d player, double reach) {
        int best = -1;
        double d = reach;
        for (int i = 0; i < foes.size(); i++) {
            double x = foes.get(i).pos.distance(player);
            if (x < d) {
                d = x;
                best = i;
            }
        }
        return best;
    }

    /** Which of the rules' units a body is, by its place in the pack; -1 for none of these. */
    int index(Ref<EntityStore> body, List<Unit> units) {
        for (BattleUnit u : foes) if (body.equals(u.ref)) return units.indexOf(u.unit);
        return -1;
    }

    BattleUnit of(Unit u) {
        for (BattleUnit b : foes) if (b.unit == u) return b;
        return null;
    }

    /** They go into a fight: no longer waiting, still standing. */
    void release(Store<EntityStore> store) {
        for (BattleUnit u : foes) {
            if (u.ref == null) continue;
            BODIES.remove(u.ref);
            if (u.live()) AnimationUtils.stopAnimation(u.ref, AnimationSlot.Action, true, store);
        }
    }

    void remove(Store<EntityStore> store) {
        for (BattleUnit u : foes) {
            if (u.ref != null) BODIES.remove(u.ref);
            if (!u.live()) continue;
            try {
                store.removeEntity(u.ref, RemoveReason.REMOVE);
            } catch (RuntimeException e) {
                Quiet.once("taking a waiting enemy away", e);
            }
            u.ref = null;
        }
        foes.clear();
    }
}
