package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.RemoveReason;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.AnimationSlot;
import com.hypixel.hytale.protocol.MovementStates;
import com.hypixel.hytale.server.core.entity.AnimationUtils;
import com.hypixel.hytale.server.core.entity.movement.MovementStatesComponent;
import com.hypixel.hytale.server.core.entity.nameplate.Nameplate;
import com.hypixel.hytale.server.core.modules.entity.component.HeadRotation;
import com.hypixel.hytale.server.core.modules.entity.component.TransformComponent;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import com.hypixel.hytale.math.vector.Rotation3f;
import dev.fragment.rpg.foot.Room;
import dev.fragment.rpg.foot.Route;
import dev.fragment.rpg.foot.Trailing;
import dev.fragment.rpg.rules.Unit;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * The band on the road: the player's own character in its seat and a body for every other hero, the same body for walking and
 * for fighting. They are held (Frozen) all the time and moved here a little every tick, as a fight moves its own: ahead of him
 * toward what waits, where they stand and look back until he comes (foot.Leading); along the steps he left, strung out one
 * behind the other, when he is to go first; or to a place each was sent to.
 */
final class Band {
    /** Each follower's place on the march: how far behind along the way, how far to its right. */
    static final double[][] PLACES = {{2.1, -1.0}, {3.3, 1.1}, {4.7, -0.7}, {5.9, 0.9}};

    /** One of the band on its feet. */
    private static final class Walker {
        final Trailing.Follower feet;
        /** Where it was sent (a station, a seat by the fire), and what it does there; null: it follows. */
        Spot sent;
        Look.Clip there;
        boolean arrived;
        float yaw;
        int gait = -1;
        long lookNext;
        /** Where their head is turned while they wait for him, and until when they are glad of something. */
        float head;
        long glad;
        /** Whether it stands before his eyes, and where it goes then. */
        final Room room;

        Walker(int seat, Vector3d at, float yaw) {
            room = new Room(seat);
            feet = new Trailing.Follower(at.x, at.y, at.z);
            this.yaw = yaw;
        }
    }

    private final OnFoot o;
    final List<BattleUnit> members = new ArrayList<>();
    private final List<Walker> walkers = new ArrayList<>();
    private final Trailing trail = new Trailing();
    /** The seat the player walks as. */
    int mine;

    Band(OnFoot o) {
        this.o = o;
    }

    /** Brings the others in round a point. False if one could not be: then those who came are to be taken away again (remove). */
    boolean stand(Store<EntityStore> store, Vector3d at, float yaw) {
        List<Unit> party = o.journey.party();
        mine = Battle.playerSeat(party);
        trail.clear();
        members.clear();
        walkers.clear();
        int k = 0;
        for (int i = 0; i < party.size(); i++) {
            BattleUnit u = Battle.member(o.look, party.get(i), i == mine, o.seed, o.step(), at, yaw);
            if (u == null) return false;
            Vector3d p = new Vector3d(at);
            if (i == mine) {
                u.ref = o.player.getReference();
            } else {
                double side = k % 2 == 0 ? -1.6 : 1.6, back = 1.2 + k * 0.8;
                double fx = -Math.sin(yaw), fz = -Math.cos(yaw);
                p.set(at.x - fx * back - fz * side, at.y, at.z - fz * back + fx * side);
                k++;
                double y = Feet.floor(o.world, p.x, at.y, p.z, 2, 3);
                if (Double.isNaN(y)) p.set(at);
                else p.y = y;
                u.pos.set(p);
                u.seat.set(p);
                if (!Battle.bringInOr(o.look, store, u)) return false;
            }
            u.pos.set(p);
            members.add(u);
            walkers.add(new Walker(i, p, yaw));
            lies(store, i);
        }
        return true;
    }

    /** The rules may have made new units (a level, a night, a lost fight): each body takes its new one, and stands or lies as that does. */
    void bind(Store<EntityStore> store) {
        List<Unit> party = o.journey.party();
        for (int i = 0; i < members.size() && i < party.size(); i++) {
            BattleUnit old = members.get(i);
            if (old.unit != party.get(i)) {
                BattleUnit u = old.as(party.get(i));
                members.set(i, u);
            }
            BattleUnit u = members.get(i);
            u.shownHp = u.unit.hp;
            u.lossShown = u.unit.hp;
            u.lossNow = u.unit.hp;
            u.shownShield = 0;
            u.marks.clear();
            lies(store, i);
        }
    }

    /** Nobody walks about dead: on the road the fallen are helped up (the rules do it after a won fight); one still at 0 limps along standing. */
    private void lies(Store<EntityStore> store, int i) {
        BattleUnit u = members.get(i);
        u.down = false;
        Ref<EntityStore> ref = u.player ? o.player.getReference() : u.ref;
        if (ref == null || !ref.isValid()) return;
        Walker w = i < walkers.size() ? walkers.get(i) : null;
        if (w == null || w.sent == null && w.glad == 0) ClipCue.release(store, ref);        // (who sits by the fire, or is glad, goes on with it)
        if (u.sign == null) u.sign = u.shown();
    }

    /** After a fight: its bodies, where they stand now, and the trail begins anew. */
    void back(Store<EntityStore> store, List<BattleUnit> party) {
        for (int i = 0; i < members.size() && i < party.size(); i++) {
            BattleUnit u = party.get(i);
            members.set(i, u);
            Walker w = walkers.get(i);
            w.feet.x = u.pos.x;
            w.feet.y = u.pos.y;
            w.feet.z = u.pos.z;
            w.feet.speed = 0;
            w.feet.walking = false;
            w.gait = -1;
            w.yaw = u.yaw;
        }
        trail.clear();
        bind(store);
    }

    /** Sends one to a place, to do something there until it is called back. */
    void send(int seat, Spot to, Look.Clip there) {
        if (seat == mine || to == null) return;
        halts = false;
        Walker w = walkers.get(seat);
        if (w.sent != null && w.sent.at().distance(to.at()) < 0.1) return;
        w.sent = to;
        w.there = there;
        w.arrived = false;
        ClipCue.release(o.world.getEntityStore().getStore(), members.get(seat).ref);
    }

    /** Everyone follows again. */
    void call(Store<EntityStore> store) {
        for (int i = 0; i < walkers.size(); i++) {
            Walker w = walkers.get(i);
            if (w.sent == null) continue;
            w.sent = null;
            w.there = null;
            w.arrived = false;
            w.glad = 0;
            if (i != mine && members.get(i).live()) ClipCue.release(store, members.get(i).ref);
        }
    }

    // ---- for whoever speaks, and for the meeting at the gate (Voices)

    /** Whoever says something while they stand about turns to the player and speaks with their hands, for so long. One who walks, sits or does something goes on with it. */
    void speaks(Store<EntityStore> store, int seat, long now, int ms) {
        if (seat < 0 || seat == mine || seat >= members.size() || !members.get(seat).live()) return;
        Walker w = walkers.get(seat);
        Look.Clip hands = clip(seat, "talk");
        if (w.feet.walking || w.sent != null || hands == null) return;
        Vector3d me = members.get(mine).pos;
        w.yaw = Realm.yaw(me.x - w.feet.x, me.z - w.feet.z);
        w.lookNext = now + ms;
        move(store, seat, w);
        ClipCue.play(store, members.get(seat).ref, hands);
        o.runners.add(t -> {
            if (t < now + ms) return true;
            if (seat < members.size() && members.get(seat).live() && walkers.get(seat).sent == null) ClipCue.release(store, members.get(seat).ref);
            return false;
        });
    }

    /** One stands at a place at once, doing something there, until called. */
    void wait(Store<EntityStore> store, int seat, Spot at, Look.Clip there) {
        if (seat == mine) return;
        halts = false;
        Walker w = walkers.get(seat);
        w.feet.x = at.at().x;
        w.feet.y = at.at().y;
        w.feet.z = at.at().z;
        w.feet.speed = 0;
        w.feet.walking = false;
        w.yaw = at.yaw();
        w.sent = at;
        w.there = there;
        w.arrived = false;
        move(store, seat, w);
    }

    /** One who waits somewhere turns there, and does this instead (null: nothing). */
    void turn(Store<EntityStore> store, int seat, float yaw, Look.Clip does) {
        if (seat == mine || !members.get(seat).live()) return;
        Walker w = walkers.get(seat);
        w.yaw = yaw;
        w.arrived = true;
        ClipCue.release(store, members.get(seat).ref);
        move(store, seat, w);
        if (does != null) ClipCue.play(store, members.get(seat).ref, does);
    }

    // ---- whoever has something to learn waits for him (Learners)

    /** How far a head turns on its shoulders, and how fast a body and a head turn, radians a second: as the folk's do. */
    private static final double NECK = 1.15, TURNS = 4.2, HEAD = 6;

    /** One who waits looks at whoever comes near: they turn to him if they stand; who sits looks round. */
    void heeds(Store<EntityStore> store, int seat, Vector3d him, double sees, double dt) {
        BattleUnit u = members.get(seat);
        Walker w = walkers.get(seat);
        if (seat == mine || !u.live() || w.feet.walking || w.sent != null && !w.arrived) return;
        double dx = him.x - w.feet.x, dz = him.z - w.feet.z, off = Math.hypot(dx, dz);
        boolean near = off < sees && off > 0.4, sits = w.there != null;
        float at = Realm.yaw(dx, dz), yaw = w.yaw, head = w.head;
        if (near && !sits) w.yaw = turn(w.yaw, at, (float) (TURNS * dt));
        double side = Math.atan2(Math.sin(at - w.yaw), Math.cos(at - w.yaw));
        double want = near && Math.abs(side) < 2.1 ? w.yaw + Math.max(-NECK, Math.min(NECK, side)) : w.yaw;
        w.head = turn(w.head, (float) want, (float) (HEAD * dt));
        if (Math.abs(w.yaw - yaw) < 1e-4 && Math.abs(w.head - head) < 1e-4) return;
        TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
        if (tc != null) tc.setRotation(new Rotation3f(0f, w.yaw, 0f));
        HeadRotation h = store.getComponent(u.ref, HeadRotation.getComponentType());
        if (h != null) h.setRotation(new Rotation3f(0f, w.head, 0f));
    }

    /** Which way one of them looks, there where they are on the way to ({@link #goes}); and whether that is a seat of theirs, or something else they do. */
    float yaw(int seat) {
        Walker w = walkers.get(seat);
        return w.sent != null && !w.arrived ? w.sent.yaw() : w.yaw;
    }

    boolean sits(int seat) {
        Walker w = walkers.get(seat);
        return w.sent != null && w.there != null;
    }

    /** Somebody is glad of what they have learned, for so long; then they sit on where they sat, or come along with him again. */
    void rejoices(Store<EntityStore> store, int seat, long ms) {
        BattleUnit u = members.get(seat);
        Walker w = walkers.get(seat);
        Look.Clip joy = clip(seat, "victory", "talk");
        if (seat == mine || !u.live() || w.feet.walking || joy == null) return;
        long until = w.glad = System.currentTimeMillis() + ms;
        ClipCue.play(store, u.ref, joy);
        o.runners.add(now -> {
            if (now < until) return true;
            BattleUnit v = seat < members.size() ? members.get(seat) : null;
            Walker x = v == null ? null : walkers.get(seat);
            if (x == null || x.glad != until) return false;
            x.glad = 0;
            if (!v.live()) return false;
            if (x.sent != null && x.there != null) ClipCue.play(store, v.ref, x.there);
            else call(store, seat);
            return false;
        });
    }

    /** A fight is won: the others go on cheering for so long, or until they set out after him, and let go of it then. */
    void cheersOn(Store<EntityStore> store, long ms) {
        long until = System.currentTimeMillis() + ms;
        for (int i = 0; i < walkers.size(); i++) {
            if (i == mine) continue;
            int seat = i;
            walkers.get(i).glad = until;
            o.runners.add(now -> {
                Walker w = seat < walkers.size() ? walkers.get(seat) : null;
                if (w == null || w.glad != until) return false;
                if (now < until && !w.feet.walking) return true;
                w.glad = 0;
                if (members.get(seat).live() && w.sent == null) ClipCue.release(store, members.get(seat).ref);
                return false;
            });
        }
    }

    /** Somebody has been carried here: they stay low on the ground, and get up so long from now, or as soon as he sets out; then they come along again. */
    void getsUp(Store<EntityStore> store, int seat, Spot at, long after) {
        if (seat == mine || !members.get(seat).live()) return;
        Look.Clip low = clip(seat, "low"), up = clip(seat, "up");
        wait(store, seat, at, low);
        turn(store, seat, at.yaw(), low);
        Walker w = walkers.get(seat);
        Vector3d him = new Vector3d(members.get(mine).pos);
        long[] rises = {System.currentTimeMillis() + after, 0};
        o.runners.add(now -> {
            if (seat >= walkers.size() || walkers.get(seat) != w || w.sent != at) return false;         // (sent somewhere else meanwhile)
            if (rises[1] == 0) {
                if (now < rises[0] && members.get(mine).pos.distance(him) < SETS_OUT) return true;
                rises[1] = now + RISES;
                if (up != null && members.get(seat).live()) ClipCue.play(store, members.get(seat).ref, up);
                return true;
            }
            if (now < rises[1]) return true;
            call(store, seat);
            return false;
        });
    }

    /** How long getting up takes (clip_times.json HeroRise, 1176 ms), and how far he goes before nobody stays behind for him. */
    private static final long RISES = 1150;
    private static final double SETS_OUT = 3.5;

    /** Whether somebody is glad of something just now. */
    boolean glad(int seat) {
        return walkers.get(seat).glad != 0;
    }

    /** One follows again. */
    void call(Store<EntityStore> store, int seat) {
        if (seat == mine) return;
        Walker w = walkers.get(seat);
        w.sent = null;
        w.there = null;
        w.arrived = false;
        if (members.get(seat).live()) ClipCue.release(store, members.get(seat).ref);
    }

    /** Where one of them is on the way to while he is asked something: the place it was sent to, or its own behind him. */
    Vector3d goes(int seat) {
        Walker w = walkers.get(seat);
        if (w.sent != null) return new Vector3d(w.sent.at());
        double[] p = PLACES[Math.min(seat < mine ? seat : seat - 1, PLACES.length - 1)];
        Trailing.Point to = trail.place(p[0], p[1]);
        if (to == null || Math.hypot(to.x() - w.feet.x, to.z() - w.feet.z) <= Trailing.SET_OUT && !w.feet.walking) return new Vector3d(w.feet.x, w.feet.y, w.feet.z);
        return new Vector3d(to.x(), to.y(), to.z());
    }

    /** The player stands here now, on the ground or in the air. */
    void lead(Vector3d at, boolean ground) {
        BattleUnit me = members.get(mine);
        me.pos.set(at);
        Walker w = walkers.get(mine);
        w.feet.x = at.x;
        w.feet.y = at.y;
        w.feet.z = at.z;
        if (ground || trail.empty()) trail.lead(at.x, at.y, at.z);
    }

    /** Puts everyone round the player at once (he was taken somewhere). */
    void gather(Store<EntityStore> store, Vector3d at, float yaw) {
        halts = false;
        trail.clear();
        trail.lead(at.x, at.y, at.z);
        int k = 0;
        for (int i = 0; i < members.size(); i++) {
            if (i == mine) continue;
            Walker w = walkers.get(i);
            double side = k % 2 == 0 ? -1.6 : 1.6, back = 1.2 + k * 0.8, fx = -Math.sin(yaw), fz = -Math.cos(yaw);
            k++;
            w.feet.x = at.x - fx * back - fz * side;
            w.feet.z = at.z - fz * back + fx * side;
            double y = Feet.floor(o.world, w.feet.x, at.y, w.feet.z, 2, 3);
            w.feet.y = Double.isNaN(y) ? at.y : y;
            w.yaw = yaw;
            w.feet.speed = 0;
            w.feet.walking = false;
            move(store, i, w);
        }
    }

    /** How long a call stands over the head of whoever calls, ms. */
    private static final long CALL = 4200;

    /** The nearest of the others says something: it turns to him and beckons (what it says is the voice's to show). Its seat, or -1 for nobody. */
    int calls(Store<EntityStore> store, String text, long now) {
        int best = -1;
        double d = Double.MAX_VALUE;
        Vector3d me = members.get(mine).pos;
        for (int i = 0; i < members.size(); i++) {
            double x = members.get(i).pos.distance(me);
            if (i == mine || !members.get(i).live() || x >= d) continue;
            d = x;
            best = i;
        }
        if (best < 0) return -1;
        BattleUnit u = members.get(best);
        Walker w = walkers.get(best);
        Look.Clip beckons = clip(best, "wave", "talk");
        boolean stands = !w.feet.walking && w.sent == null;
        if (stands) {
            w.yaw = Realm.yaw(me.x - w.feet.x, me.z - w.feet.z);
            w.lookNext = now + CALL;
            move(store, best, w);
            if (beckons != null) ClipCue.play(store, u.ref, beckons);
        }
        int seat = best;
        o.runners.add(t -> {
            if (t < now + CALL) return true;
            BattleUnit v = seat < members.size() ? members.get(seat) : null;
            if (v == null || !v.live()) return false;
            if (stands && beckons != null && walkers.get(seat).sent == null) ClipCue.release(store, v.ref);
            return false;
        });
        return best;
    }

    /** While something is shown on one of them nobody sets out, until the lens is in his eyes again: they walked out of the picture, and past the lens (seen Dec 24). */
    private boolean halts;

    /** Everyone stays where they stand now, until the picture that begins has let go, or until somebody is sent somewhere. */
    void halt(Store<EntityStore> store) {
        halts = true;
        for (int i = 0; i < members.size(); i++) {
            Walker w = walkers.get(i);
            if (i == mine || !members.get(i).live() || w.sent != null || !w.feet.walking && w.gait <= 0) continue;
            w.feet.speed = 0;
            w.feet.walking = false;
            gait(store, members.get(i), w, 0);
            move(store, i, w);
        }
    }

    void tick(Store<EntityStore> store, long now, double dt) {
        if (halts && o.away()) return;
        halts = false;
        int k = 0;
        boolean ahead = o.state == OnFoot.State.WALK && o.lead.leads(o.guide);
        Ref<EntityStore> his = o.player.getReference();
        boolean eyes = o.state == OnFoot.State.WALK && !o.cursor() && his != null && his.isValid();         // he looks with his own
        double yaw = eyes ? OnFoot.headYaw(store, his) : 0, lx = -Math.sin(yaw), lz = -Math.cos(yaw);
        Vector3d him = members.get(mine).pos;
        for (int i = 0; i < members.size(); i++) {
            if (i == mine) continue;
            int place = k;
            double[] p = PLACES[Math.min(k++, PLACES.length - 1)];
            BattleUnit u = members.get(i);
            Walker w = walkers.get(i);
            if (!u.live()) continue;
            Route.Pose goes = ahead && w.sent == null ? o.lead.place(o.guide, place) : null;
            Trailing.Point to = w.sent != null ? new Trailing.Point(w.sent.at().x, w.sent.at().y, w.sent.at().z)
                    : goes != null ? new Trailing.Point(goes.x(), goes.y(), goes.z()) : trail.place(p[0], p[1]);
            if (to == null) to = Trailing.close(w.feet, him.x, him.y, him.z, place);
            if (w.sent != null || !eyes) w.room.clear();
            else {
                double[] aside = w.room.tick(dt, him.x, him.z, lx, lz, w.feet.x, w.feet.z, to.x(), to.z(), (ax, az) -> !Double.isNaN(Feet.floor(o.world, ax, w.feet.y, az, 1.3, 1.6)));
                if (aside != null) to = new Trailing.Point(aside[0], w.feet.y, aside[1]);
            }
            double x = w.feet.x, z = w.feet.z;
            boolean on = w.feet.toward(to, dt);
            if (on) {
                double y = Feet.floor(o.world, w.feet.x, w.feet.y, w.feet.z, 1.3, 2.6);
                if (Double.isNaN(y)) y = to.y();
                w.feet.y += Math.max(-9 * dt, Math.min(9 * dt, y - w.feet.y));
                float want = Realm.yaw(w.feet.x - x, w.feet.z - z);
                w.yaw = turn(w.yaw, want, (float) (9 * dt));
                gait(store, u, w, w.feet.speed > Trailing.RUN ? 2 : 1);
                move(store, i, w);
                w.arrived = false;
                continue;
            }
            if (w.gait != 0) {
                gait(store, u, w, 0);
                double y = Feet.floor(o.world, w.feet.x, w.feet.y, w.feet.z, 1.3, 2.6);
                if (!Double.isNaN(y)) w.feet.y = y;
                move(store, i, w);
                w.lookNext = now + (goes != null ? 250 + 300L * place : 1500 + (long) (Math.random() * 2500));
            }
            if (w.sent != null) {
                if (!w.arrived) {
                    w.arrived = true;
                    w.yaw = w.sent.yaw();
                    move(store, i, w);
                    if (w.there != null) ClipCue.play(store, u.ref, w.there);
                }
            } else if (now > w.lookNext) {              // a halt: they look about, or at whoever leads
                w.lookNext = now + 2200 + (long) (Math.random() * 4200);
                Vector3d me = members.get(mine).pos;
                float at = Realm.yaw(me.x - w.feet.x, me.z - w.feet.z);
                // who went ahead looks back for him, and now and then on to where they are going
                if (goes != null) w.yaw = Math.random() < 0.75 ? at : Realm.yaw(goes.dx(), goes.dz());
                else w.yaw = Math.random() < 0.45 ? at : at + (float) ((Math.random() - 0.5) * 2.6);
                move(store, i, w);
            }
        }
    }

    private void move(Store<EntityStore> store, int i, Walker w) {
        BattleUnit u = members.get(i);
        u.pos.set(w.feet.x, w.feet.y, w.feet.z);
        TransformComponent tc = store.getComponent(u.ref, TransformComponent.getComponentType());
        if (tc == null) return;
        tc.setPosition(new Vector3d(u.pos));
        Battle.turn(store, u.ref, w.yaw);
        w.head = w.yaw;
    }

    /** 0 stands, 1 walks, 2 runs. */
    private static void gait(Store<EntityStore> store, BattleUnit u, Walker w, int g) {
        if (w.gait == g) return;
        w.gait = g;
        gait(store, u.ref, g);
    }

    static void gait(Store<EntityStore> store, Ref<EntityStore> ref, int g) {
        if (ref == null || !ref.isValid()) return;
        MovementStatesComponent m = store.getComponent(ref, MovementStatesComponent.getComponentType());
        if (m == null) return;
        MovementStates s = new MovementStates();
        s.onGround = true;
        s.idle = g == 0;
        s.horizontalIdle = g == 0;
        s.walking = g == 1;
        s.running = g == 2;
        m.setMovementStates(s);
    }

    /** A yaw brought nearer another by at most so much, the short way round. */
    static float turn(float from, float to, float most) {
        double d = Math.atan2(Math.sin(to - from), Math.cos(to - from));
        return (float) (from + Math.max(-most, Math.min(most, d)));
    }

    void remove(Store<EntityStore> store) {
        for (BattleUnit u : members) {
            if (u.player || !u.live()) continue;
            try {
                store.removeEntity(u.ref, RemoveReason.REMOVE);
            } catch (RuntimeException e) {
                Quiet.once("taking the band away", e);
            }
            u.ref = null;
        }
    }

    /** What one of them does at a place, by its own clips (heroes.json), or nothing. */
    Look.Clip clip(int seat, String... names) {
        for (String n : names) {
            Look.Clip c = members.get(seat).look.clips().get(n);
            if (c != null) return c;
        }
        return null;
    }
}
