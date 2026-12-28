package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.math.vector.Rotation3f;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.modules.entity.DespawnComponent;
import com.hypixel.hytale.server.core.modules.entity.component.ActiveAnimationComponent;
import com.hypixel.hytale.server.core.modules.entity.component.EntityScaleComponent;
import com.hypixel.hytale.server.core.modules.entity.component.HeadRotation;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.modules.time.TimeResource;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.rules.Word;
import dev.fragment.rpg.rules.growth.Hoard;
import dev.fragment.rpg.stage.Coffer;
import dev.fragment.rpg.stage.Offer;
import dev.fragment.rpg.stage.Opening;
import dev.fragment.rpg.stage.Pieces;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * A chest and what comes out of it as it stands in the world (Dec 25, 2026). What stands where at an instant, when he may take and what he means is worked out by {@link Opening}; this puts a display entity of
 * the pack's models there for each thing it names, moves it, changes its clip and its size, and takes it away when it is named no more. What it is to be heard, and what becomes of a thing, goes to whoever asked
 * for the chest (the road, or a check).
 */
final class Chest implements Runner {
    /** Whose chest it is: who hears it, where the heroes are, and who is told what became of a thing. */
    interface Host {
        void hears(Opening.Sound s);

        /** Where a thing for this seat flies: that hero's chest (-1: the player's own). */
        double[] hero(int seat);

        /** A thing was taken (arrives: it has reached whom it is for). */
        void became(Offer.Prize p, boolean arrives);
    }

    /** One entity that stands. */
    private static final class Stood {
        final Ref<EntityStore> ref;
        final String word;
        String clip;
        long since, renew;
        double x, y, z, yaw, size;

        Stood(Ref<EntityStore> ref, Opening.Body b, long now) {
            this.ref = ref;
            word = b.word();
            clip = b.clip();
            since = b.since();
            x = b.x();
            y = b.y();
            z = b.z();
            yaw = b.yaw();
            size = b.size();
            renew = now + 5000;
        }
    }

    private final Store<EntityStore> store;
    private final Ref<EntityStore> me;
    private final Host host;
    final Opening opening;
    /** The middle of its foot. */
    final Vector3d at;
    private final Map<String, Stood> stood = new HashMap<>();
    private final Set<String> refused = new HashSet<>();
    private boolean gone;

    private Chest(Store<EntityStore> store, Ref<EntityStore> me, Host host, Opening opening, Vector3d at) {
        this.store = store;
        this.me = me;
        this.host = host;
        this.opening = opening;
        this.at = new Vector3d(at);
    }

    /** Stands one, shut: which box, where its foot is, the way its front looks. falls: it drops out of the light. */
    static Chest stand(Store<EntityStore> store, Ref<EntityStore> me, Host host, String box, Vector3d at, double yaw, boolean night, boolean falls, long now) {
        Opening o = new Opening(box, new double[]{at.x, at.y, at.z}, yaw, night);
        o.stands(now, falls);
        return new Chest(store, me, host, o, at);
    }

    /** Whether the pack has what this shows. */
    static boolean there() {
        return Pieces.defaults().look("Chest_Wood") != null && !Coffer.defaults().things().isEmpty();
    }

    /** The fight is won: it opens before him. */
    void won(Offer offer, long now) {
        Opening.He he = he(store, me);
        if (he != null) opening.won(offer, he, now);
    }

    /** Where a player is and looks; null if they are not there. */
    static Opening.He he(Store<EntityStore> store, Ref<EntityStore> me) {
        if (me == null || !me.isValid() || me.getStore() != store) return null;
        TransformComponent tc = store.getComponent(me, TransformComponent.getComponentType());
        if (tc == null) return null;
        Vector3d p = tc.getPosition();
        HeadRotation h = store.getComponent(me, HeadRotation.getComponentType());
        double yaw = h != null ? h.getRotation().yaw() : tc.getRotation().yaw(), pitch = h != null ? h.getRotation().pitch() : 0;
        return new Opening.He(new double[]{p.x, p.y, p.z}, new double[]{p.x, p.y + 1.6, p.z}, yaw, pitch);
    }

    @Override
    public boolean run(long now) {
        if (gone) return false;
        Opening.He he = he(store, me);
        if (he == null) return true;
        List<Opening.Body> all = opening.tick(now, he, host::hero);
        Set<String> names = new HashSet<>();
        for (Opening.Body b : all) {
            names.add(b.id());
            stands(b, now);
        }
        for (Iterator<Map.Entry<String, Stood>> i = stood.entrySet().iterator(); i.hasNext(); ) {
            Map.Entry<String, Stood> e = i.next();
            if (names.contains(e.getKey())) continue;
            takeAway(e.getValue());
            i.remove();
        }
        for (Opening.Sound s : opening.heard()) host.hears(s);
        for (Opening.News n : opening.news()) host.became(n.prize(), n.arrives());
        if (!opening.over(now)) return true;
        drop();
        return false;
    }

    private void stands(Opening.Body b, long now) {
        Stood s = stood.get(b.id());
        if (s != null && !s.word.equals(b.word())) {
            takeAway(s);
            s = null;
        }
        if (s == null || !s.ref.isValid()) {
            if (refused.contains(b.id())) return;
            Pieces.Look look = Pieces.defaults().look(b.word());
            Ref<EntityStore> ref = null;
            try {
                if (look != null) ref = WornCue.stand(store, look.model(), b.clip(), new WornCue.Placed(new Vector3d(b.x(), b.y() + Prop.LIFT, b.z()), (float) b.yaw(), b.size()));
            } catch (RuntimeException e) {
                Quiet.once("standing " + b.word(), e);
            }
            if (ref == null) {
                refused.add(b.id());                                    // (its ground does not live, or the pack has none: nothing is stood in its place)
                return;
            }
            stood.put(b.id(), new Stood(ref, b, now));
            return;
        }
        TransformComponent tc = null;
        if (Math.abs(b.x() - s.x) + Math.abs(b.y() - s.y) + Math.abs(b.z() - s.z) > 0.004) {
            tc = store.getComponent(s.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setPosition(new Vector3d(b.x(), b.y() + Prop.LIFT, b.z()));
            s.x = b.x();
            s.y = b.y();
            s.z = b.z();
        }
        if (Math.abs(Math.IEEEremainder(b.yaw() - s.yaw, 2 * Math.PI)) > 0.03) {
            if (tc == null) tc = store.getComponent(s.ref, TransformComponent.getComponentType());
            if (tc != null) tc.setRotation(new Rotation3f(0f, (float) b.yaw(), 0f));
            s.yaw = b.yaw();
        }
        if (Math.abs(b.size() - s.size) > 0.012) {
            EntityScaleComponent c = store.getComponent(s.ref, EntityScaleComponent.getComponentType());
            if (c != null) c.setScale((float) b.size());
            else store.putComponent(s.ref, EntityScaleComponent.getComponentType(), new EntityScaleComponent((float) b.size()));
            s.size = b.size();
        }
        if (!b.clip().equals(s.clip) || b.since() != s.since && !b.clip().equals("Loop")) {
            s.clip = b.clip();
            s.since = b.since();
            ActiveAnimationComponent playing = store.getComponent(s.ref, ActiveAnimationComponent.getComponentType());
            if (playing != null) playing.setPlayingAnimation(AnimationSlot.Status, s.clip);             // for whoever sees it from now on
            AnimationUtils.playAnimation(s.ref, AnimationSlot.Status, null, s.clip, true, store);       // and for whoever sees it already
        }
        if (now > s.renew) {                                            // (should nobody run it any more it goes by itself)
            s.renew = now + 5000;
            DespawnComponent d = store.getComponent(s.ref, DespawnComponent.getComponentType());
            if (d != null) d.setDespawn(DespawnComponent.despawnInSeconds(store.getResource(TimeResource.getResourceType()), 20f).getDespawn());
        }
    }

    private void takeAway(Stood s) {
        if (s.ref.isValid()) store.removeEntity(s.ref, RemoveReason.REMOVE);
    }

    /** How many entities of it stand. */
    int bodies() {
        return stood.size();
    }

    /** What did not come to stand, by name: a check tells it. */
    Set<String> refused() {
        return Set.copyOf(refused);
    }

    @Override
    public void drop() {
        gone = true;
        for (Stood s : stood.values()) takeAway(s);
        stood.clear();
    }

    // ================================================================================= what the journey's chest offers

    /** The rules' chest as the stage takes it. Taking and leaving go to the journey; told: what each of them said (chart, chat, the band's plates). paid: whether what it holds has been seen before (a journey come back to). */
    static Offer of(Journey j, Map<String, Integer> stuff, boolean paid, java.util.function.Consumer<Journey.Told> told) {
        Journey.Chest first = j.chest();
        int gold = 0, food = 0, potions = 0, dice = 0;
        boolean find = false;
        for (Word w : first.holds()) {
            switch (w.d()) {
                case "gold" -> gold += w.n();
                case "food" -> food += w.n();
                case "potion" -> potions += Math.max(1, w.n());
                case "dice", "redraw" -> dice += Math.max(1, w.n());
                case "find" -> find = true;
                default -> { }
            }
        }
        String what = stuff.isEmpty() ? null : stuff.keySet().iterator().next();
        Offer.Holds holds = paid ? new Offer.Holds(0, 0, 0, 0, false, null, 0) : new Offer.Holds(gold, food, potions, dice, find, what, what == null ? 0 : stuff.get(what));
        return new Offer() {
            private List<Offer.Prize> on = prizes(first);
            private int take = first.take();

            @Override
            public String box() {
                return first.box();
            }

            @Override
            public int take() {
                return take;
            }

            @Override
            public int stars() {
                return paid ? 0 : first.stars();
            }

            @Override
            public Offer.Holds holds() {
                return holds;
            }

            @Override
            public List<Offer.Prize> on() {
                return on;
            }

            @Override
            public String take(int i) {
                Journey.Chest now = j.chest();
                if (now == null || i < 0 || i >= now.on().size()) return "it is gone";
                try {
                    told.accept(j.takeThing(i));
                } catch (RuntimeException e) {
                    Quiet.once("taking a thing out of a chest", e);
                    return e.getMessage() == null ? "it cannot be taken now" : e.getMessage();
                }
                // the others keep what they are: one that was there before is the same thing still
                List<Offer.Prize> left = new ArrayList<>(on);
                left.remove(i);
                on = List.copyOf(left);
                now = j.chest();
                take = now == null ? 0 : now.take();
                return null;
            }

            @Override
            public int leave() {
                if (j.chest() == null) return 0;
                int before = j.purse().gold();
                try {
                    told.accept(j.goWithout());
                } catch (RuntimeException e) {
                    Quiet.once("leaving a chest", e);
                    return 0;
                }
                return Math.max(0, j.purse().gold() - before);
            }
        };
    }

    private static List<Offer.Prize> prizes(Journey.Chest c) {
        List<Offer.Prize> out = new ArrayList<>();
        for (Journey.Prize p : c.on()) {
            Hoard.One old = p.old();
            out.add(new Offer.Prize(p.thing().id, p.great(), p.seat(), old == null ? null : old.item().id, old != null && old.great(), p.say()));
        }
        return List.copyOf(out);
    }
}
