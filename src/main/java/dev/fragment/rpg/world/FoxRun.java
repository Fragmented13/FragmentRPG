package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.ColorLight;
import com.hypixel.hytale.server.core.asset.type.model.config.Model;
import com.hypixel.hytale.server.core.asset.type.model.config.ModelAsset;
import com.hypixel.hytale.server.core.modules.entity.DespawnComponent;
import com.hypixel.hytale.server.core.modules.entity.component.DynamicLight;
import com.hypixel.hytale.server.core.modules.entity.component.Intangible;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.time.TimeResource;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Chase;
import dev.fragment.rpg.foot.Trailing;
import dev.fragment.rpg.rules.Journey;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * The Lantern Fox as it is played (foot.Chase has the rules of it): the game's own fox, held as the band's bodies are and moved here a
 * little every tick along the way that was drawn for it ("run:1:01" and on), with a small lantern of ours on its tail that lights the
 * ground it runs over. It leaves small lights behind it, so that who lost sight of it finds its way. At the end it slips into a den; the
 * wolves whose den it is stand there then, and whoever wants what lies there goes in to them.
 */
final class FoxRun extends PlaceGame {
    /** The role whose body it is (the game's own, read in creatures.json), its lantern, and the clips it has. */
    static final String ROLE = "Fox", LAMP = "Rpg_Worn_Lantern";
    static final String CRUMB = "Rpg_Fox_Crumb", GONE = "Rpg_Fox_Gone", GIFT = "Rpg_Fox_Gift", DIG = "SFX_Rpg_Fox_Dig", OFF = "SFX_Rpg_Fox_Gone", BARK = "SFX_Fox_Alerted";
    /** The lantern hangs so far behind its middle and so high over the ground it stands on, blocks; its light. */
    private static final double TAIL = 1.05, HANGS = 0.25, SIZE = 0.8;
    private static final ColorLight LIGHT = new ColorLight((byte) 9, (byte) 15, (byte) 11, (byte) 5);
    /** A small light every so many blocks. */
    private static final double EACH = 1.9;

    final Chase chase;
    private final Spot den;
    private Ref<EntityStore> body, lamp;
    private float yaw;
    private int gait = -1, told = -1;
    private double left;
    private long standNext, clock, calls;
    private int tried;
    /** It stands: its body and its lantern, or, where the game would not give it a body, its light alone. */
    private boolean stands;
    private boolean gone, lair;

    FoxRun(OnFoot o, Store<EntityStore> store, Site site, Site raw) {
        super(o, site, raw);
        chase = new Chase(legs(o, site));
        den = site.things().get("den");
    }

    /** Its way, leg by leg, as it was drawn; on bare ground, or in the small plan, four quarters of a ring round the stop's middle. */
    static List<List<Trailing.Point>> legs(OnFoot o, Site site) {
        Map<Integer, TreeMap<String, Trailing.Point>> all = new TreeMap<>();
        for (Map.Entry<String, Spot> e : site.things().entrySet()) {
            String[] w = e.getKey().split(":");
            if (!w[0].equals("run") || w.length < 3) continue;
            Vector3d at = e.getValue().at();
            all.computeIfAbsent(Integer.parseInt(w[1]), q -> new TreeMap<>()).put(w[2], new Trailing.Point(at.x, at.y, at.z));
        }
        List<List<Trailing.Point>> out = new ArrayList<>();
        for (TreeMap<String, Trailing.Point> l : all.values()) if (l.size() > 1) out.add(List.copyOf(l.values()));
        if (out.size() == 4) return out;
        out.clear();
        Vector3d m = site.fightAt();
        for (int l = 0; l < 4; l++) {
            List<Trailing.Point> way = new ArrayList<>();
            for (int k = 0; k <= 8; k++) {
                double a = Math.PI * (0.75 + l * 0.42 + k * 0.045), r = 6.5 + 2.5 * Math.sin(k * 0.9 + l);
                double x = m.x + r * Math.cos(a), z = m.z - r * Math.sin(a), y = Feet.floor(o.world, x, m.y, z, 2, 3);
                way.add(new Trailing.Point(x, Double.isNaN(y) ? m.y : y, z));
            }
            out.add(way);
        }
        return out;
    }

    @Override
    void step(Store<EntityStore> store, Journey.Place p) {
        int open = 0;
        while (open < p.things().size() && p.things().get(open).open()) open++;
        if (told < 0) {
            chase.at(open);                         // (a journey that was left here goes on where it was)
            bandWaits();
        }
        told = open;
        if (p.meter() >= p.meterMax()) vanish(store, null);
    }

    @Override
    void tick(Store<EntityStore> store, Ref<EntityStore> me, Journey.Place p, long now, double dt, Vector3d at) {
        if (gone) return;
        if (!stands) {
            if (now < standNext) return;
            standNext = now + 1000;
            stand(store);
            if (!stands) return;
        }
        Chase.State was = chase.state();
        Chase.Said said = chase.tick(dt, at.x, at.y, at.z);
        yaw = Band.turn(yaw, Realm.yaw(chase.dx, chase.dz), (float) (11 * dt));
        gait(store, chase.state() == Chase.State.RUNS ? 2 : chase.state() == Chase.State.TROTS ? 1 : 0);
        place(store, now);
        if (chase.state() == Chase.State.RUNS && chase.run - left > EACH) {
            left = chase.run;
            shows(store, me, CRUMB, chase.x, chase.y + 0.35, chase.z);
        } else if (chase.state() == Chase.State.SITS && now >= calls) {           // the light on its tail is seen from the road, by day too
            calls = now + 2600;
            Vector3d l = hangs();
            shows(store, me, CRUMB, l.x, chase.y + 1.0, l.z);
        }
        switch (said) {
            case OFF -> {
                left = chase.run;
                clip(store, null);
                sounds(store, me, BARK, chase.x, chase.y + 0.6, chase.z, 0.8f);
                o.log("the fox runs, leg %d", chase.leg() + 1);
            }
            case LOOKS -> clip(store, "TiltHead");
            case DIGS -> {
                clip(store, "Dig");
                sounds(store, me, DIG, chase.x, chase.y + 0.3, chase.z, 1f);
            }
            case GIVES -> {
                clip(store, null);
                shows(store, me, GIFT, chase.x + 0.4 * Math.signum(chase.dx), chase.y + 0.1, chase.z + 0.4 * Math.signum(chase.dz));
                o.log("the fox has dug something up (%s)", p.things().get(told).id());
                o.takes(p.things().get(told).id());
            }
            case IN -> {
                shows(store, me, GONE, chase.x, chase.y + 0.5, chase.z);
                o.log("the fox is in the den");
                take(store);
                gone = lair = true;
                o.lair(p);
            }
            case GONE -> {
                sounds(store, me, OFF, chase.x, chase.y + 0.5, chase.z, 1f);
                vanish(store, me);
                o.log("the fox is gone, %.0f blocks off", chase.off(at.x, at.z));
                o.slips();
            }
            default -> {
                if (was == Chase.State.TROTS && chase.state() == Chase.State.SITS) clip(store, "TiltHead");
            }
        }
    }

    // ---- its body

    private void stand(Store<EntityStore> store) {
        yaw = Realm.yaw(chase.dx, chase.dz);
        try {
            body = Battle.spawnAs(store, ROLE, null, new Vector3d(chase.x, chase.y, chase.z), new Rotation3f(0f, yaw, 0f));
        } catch (RuntimeException e) {
            Quiet.once("spawning the fox", e);
            body = null;
        }
        if (body == null && ++tried < 4) return;                    // the ground there may not live yet
        if (body == null) Quiet.note("no " + ROLE + " could be stood: its light runs alone");
        else {
            Battle.hold(store, body);
            store.putComponent(body, Intangible.getComponentType(), Intangible.INSTANCE);
        }
        stands = true;
        ModelAsset a = ModelAsset.getAssetMap().getAsset(LAMP);
        if (a == null) Quiet.note("no model named " + LAMP + ": the fox's tail carries a light and no lantern");
        else lamp = WornCue.stand(store, Model.createScaledModel(a, (float) SIZE), "Loop", hangs(), new Rotation3f(0f, yaw, 0f));
        if (lamp != null || body != null) store.putComponent(lamp != null ? lamp : body, DynamicLight.getComponentType(), new DynamicLight(LIGHT));
        gait = -1;
        o.log("the fox sits before leg %d", chase.leg() + 1);
    }

    private Vector3d hangs() {
        double fx = -Math.sin(yaw), fz = -Math.cos(yaw);
        return new Vector3d(chase.x - fx * TAIL, chase.y + HANGS, chase.z - fz * TAIL);
    }

    private void place(Store<EntityStore> store, long now) {
        if (body != null && body.isValid()) {
            TransformComponent t = store.getComponent(body, TransformComponent.getComponentType());
            if (t != null) t.setPosition(new Vector3d(chase.x, chase.y, chase.z));
            Battle.turn(store, body, yaw);
        }
        if (lamp == null || !lamp.isValid()) return;
        TransformComponent l = store.getComponent(lamp, TransformComponent.getComponentType());
        if (l != null) l.setPosition(hangs());
        if (now < clock) return;
        clock = now + 5000;                         // it goes by itself should nobody move it any more
        DespawnComponent d = store.getComponent(lamp, DespawnComponent.getComponentType());
        if (d != null) d.setDespawn(DespawnComponent.despawnInSeconds(store.getResource(TimeResource.getResourceType()), 20f).getDespawn());
    }

    private void gait(Store<EntityStore> store, int g) {
        if (gait == g) return;
        gait = g;
        Band.gait(store, body, g);
    }

    /** One of its own clips, or (null) none any more. */
    private void clip(Store<EntityStore> store, String set) {
        if (body == null || !body.isValid()) return;
        if (set == null) ClipCue.release(store, body);
        else ClipCue.play(store, body, new Look.Clip(null, set));
    }

    private void vanish(Store<EntityStore> store, Ref<EntityStore> me) {
        if (me != null) shows(store, me, GONE, chase.x, chase.y + 0.5, chase.z);
        take(store);
        gone = true;
    }

    private void take(Store<EntityStore> store) {
        for (Ref<EntityStore> r : new Ref[]{body, lamp}) {
            if (r == null || !r.isValid()) continue;
            try {
                store.removeEntity(r, RemoveReason.REMOVE);
            } catch (RuntimeException e) {
                Quiet.once("taking the fox away", e);
            }
        }
        body = lamp = null;
    }

    // ---- what is said

    @Override
    String line(Journey.Place p) {
        if (p.meter() >= p.meterMax()) return null;
        if (lair) return "Go into the den, or walk on.";
        return switch (chase.state()) {
            case SITS -> told == 0 ? "A light among the roots. Walk up to it." : p.ask();
            case RUNS -> "Keep up with the light!";
            case LOOKS -> "It looks for you. Hurry! " + (int) Math.ceil(chase.patience());
            case DIGS -> "It digs something up for you.";
            case TROTS -> p.ask();
            default -> null;
        };
    }

    @Override
    String status(Journey.Place p) {
        return p.meter() >= p.meterMax() ? null : "Shown " + told + " of " + p.things().size();
    }

    @Override
    String[] hint(Journey.Place p, Vector3d at) {
        if (gone || told >= p.things().size() || chase.state() != Chase.State.SITS || chase.off(at.x, at.z) > 11) return null;
        return new String[]{"The fox", told == p.things().size() - 1 ? "It runs to its den now. Somebody else lives there." : p.things().get(told).touch()};
    }

    /** The den, once the fox is in it and he has seen whose it is. */
    @Override
    boolean may(Journey.Thing t) {
        return lair && t.may();
    }

    @Override
    Vector3d goes(Journey.Place p, Vector3d at, boolean well) {
        if (lair) return den == null ? null : den.at();
        if (gone || !well && told > 0 && chase.state() != Chase.State.SITS) return null;       // who plays it badly stands still once it runs the second time
        return switch (chase.state()) {
            case DIGS, TROTS -> null;
            default -> new Vector3d(chase.x, chase.y, chase.z);
        };
    }

    @Override
    void remove(Store<EntityStore> store) {
        take(store);
        gone = true;
        o.band.call(store);
    }
}
