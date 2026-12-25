package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.stage.Pieces;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * What a hero has gained, seen on the hero (Dec 24, 2026; before it a level was a page and an evolution a card, and nothing in the world said either). A level: a ring of
 * light in the hero's own colour runs up them, one after another round the band, wherever they stand or walk, and he goes on walking. A spell that has turned into
 * another: as the page closes the camera is on that hero, what the spell was is drawn in to their hand, breaks, and the new one stands there. That takes two and a half
 * seconds, and a click ends it as it ends a scene of a fight.
 *
 * <p>What is shown, where on the body and for how long is data ({@link Pieces#grows}, rpg/pieces.json); this class only stands it and lets the journey go on after it.
 * Nothing here can hold the journey up: what cannot be shown is left out, and the step goes on at once.
 */
final class Grows {
    /** So long after one hero's ring the next one's begins, ms. */
    static final int EACH = 170;
    private final OnFoot o;
    /** What is before the lens now; null: nothing. */
    private Shown shown;

    Grows(OnFoot o) {
        this.o = o;
    }

    /** Whether the pack has what this shows (a pack of before Dec 24 has none of it). */
    private static boolean there(String what) {
        List<Pieces.Show> all = Pieces.defaults().grows(what);
        return !all.isEmpty() && all.stream().allMatch(s -> Pieces.defaults().look(s.piece()) != null);
    }

    // ================================================================================= a level

    /** A level, from so and so on (as its crest lands: OnFoot.level): his friends one after another; whoever is not on the way anywhere is glad of it. */
    void level(long from) {
        Store<EntityStore> store = o.world.getEntityStore().getStore();
        int n = o.band.members.size(), nth = 0;
        for (int i = 0; i < n; i++) {
            int seat = (o.band.mine + i) % n;
            if (seat == o.band.mine) continue;                    // he looks out of his own eyes: the rings would run up through the lens (seen on Dec 25). The crest tells him
            BattleUnit u = o.band.members.get(seat);
            String what = there("level " + u.unit.name) ? "level " + u.unit.name : "level Warrior";       // (a friend who is no hero of ours: the warm one)
            if (!u.live() || !there(what)) continue;
            long at = from + nth++ * EACH;
            for (Pieces.Show s : Pieces.defaults().grows(what)) o.runners.add(new On(store, seat, s, at + s.at(), null));
            o.runners.add(now -> {
                if (now < at) return true;
                if (o.state != OnFoot.State.FIGHT && seat < o.band.members.size() && !o.band.glad(seat)) o.band.rejoices(store, seat, Learners.JOY);
                return false;
            });
        }
    }

    // ================================================================================= a spell that is another now

    /**
     * What a hero's spells have become is shown on them, one after another, and then the journey goes on ({@code then}). False: nothing can be shown, and nothing has
     * been begun; the caller goes on by itself.
     */
    boolean forms(int seat, List<String> forms, Runnable then) {
        List<String> all = forms.stream().filter(Grows::there).toList();
        BattleUnit u = seat >= 0 && seat < o.band.members.size() ? o.band.members.get(seat) : null;
        if (all.isEmpty() || u == null || !u.live() || shown != null) return false;
        o.band.halt(o.world.getEntityStore().getStore());         // nobody sets out while they are looked at
        Vector3d eye = o.looksAt(seat);
        if (eye == null) return false;
        shown = new Shown(seat, all, eye, then);
        o.runners.add(shown);
        return true;
    }

    /** A click or a key while it is shown: it has been seen. True if there was something to end. */
    boolean seen() {
        if (shown == null) return false;
        shown.ends = 0;
        return true;
    }

    /** One hero's evolutions before the lens. */
    private final class Shown implements Runner {
        final int seat;
        final List<String> forms;
        final Vector3d eye;
        final Runnable then;
        final List<On> stood = new ArrayList<>();
        int next;
        /** When what is shown now is over; 0: at once. */
        long ends = -1;

        Shown(int seat, List<String> forms, Vector3d eye, Runnable then) {
            this.seat = seat;
            this.forms = forms;
            this.eye = eye;
            this.then = then;
        }

        @Override
        public boolean run(long now) {
            if (shown != this) {
                drop();
                return false;
            }
            for (int i = stood.size() - 1; i >= 0; i--) if (!stood.get(i).run(now)) stood.remove(i);
            if (now < ends) return true;
            Store<EntityStore> store = o.world.getEntityStore().getStore();
            if (next < forms.size() && ends != 0) {
                String form = forms.get(next++);
                drop();
                for (Pieces.Show s : Pieces.defaults().grows(form)) stood.add(new On(store, seat, s, now + s.at(), eye));
                ends = now + Pieces.defaults().closes(form);          // the picture lets go as the last thing in it has closed
                o.log("%s shows %s, %d ms", o.name(seat), form, ends - now);
                o.heard.role("evolution", Pieces.defaults().grows(form).stream().map(Pieces.Show::piece).filter(p -> p.startsWith("Gather_")).findFirst()
                        .map(p -> p.substring("Gather_".length()).toLowerCase(java.util.Locale.ROOT)).orElse(null));          // by what it gathers from: fire, ice, storm ...
                lifts(store);
                return true;
            }
            if (ends != 0) o.runners.addAll(stood);           // (what still turns in the air ends by itself, while the lens is on its way back)
            else drop();
            stood.clear();
            shown = null;
            if (seat == o.band.mine) release(store);
            o.shownOver(then);
            return false;
        }

        /** They lift their weapon to it. */
        private void lifts(Store<EntityStore> store) {
            if (seat != o.band.mine) {
                if (!o.band.glad(seat)) o.band.rejoices(store, seat, Learners.JOY);
                return;
            }
            Look.Clip joy = o.band.clip(seat, "victory");
            Ref<EntityStore> me = o.player.getReference();
            if (joy != null && me != null && me.isValid()) ClipCue.play(store, me, joy);
        }

        private void release(Store<EntityStore> store) {
            Ref<EntityStore> me = o.player.getReference();
            if (me != null && me.isValid()) ClipCue.release(store, me);
        }

        @Override
        public void drop() {
            for (On p : stood) p.drop();
            stood.clear();
        }

        @Override
        public void held(int ms) { }
    }

    // ================================================================================= one thing on one hero

    /** A piece that stands on a hero, or at their hand, and goes where they go. */
    private final class On implements Runner {
        private final Store<EntityStore> store;
        private final int seat;
        private final Pieces.Show s;
        private final long at;
        /** Where the lens is; null: his own eyes, wherever they are just then. */
        private final Vector3d eye;
        private PieceCue piece;
        private boolean stood;

        On(Store<EntityStore> store, int seat, Pieces.Show s, long at, Vector3d eye) {
            this.store = store;
            this.seat = seat;
            this.s = s;
            this.at = at;
            this.eye = eye;
        }

        @Override
        public boolean run(long now) {
            if (now < at) return true;
            BattleUnit u = seat < o.band.members.size() ? o.band.members.get(seat) : null;
            if (u == null || !u.live()) {
                drop();
                return false;
            }
            Ref<EntityStore> me = o.player.getReference();
            boolean mine = seat == o.band.mine, his = me != null && me.isValid();
            double yaw = mine && his ? OnFoot.headYaw(store, me) : o.band.yaw(seat), dx = -Math.sin(yaw), dz = -Math.cos(yaw);
            double[] on = Pieces.on(s, o.band.sits(seat) ? SITS : Look.PERSON.tall());
            Vector3d p = new Vector3d(u.pos.x + dx * on[0] + dz * on[1], u.pos.y + on[2], u.pos.z + dz * on[0] - dx * on[1]);
            Vector3d to = eye != null ? eye : mine ? new Vector3d(p).add(dx, 0, dz) : o.band.members.get(o.band.mine).pos;
            float turned = PieceCue.toward(p, to) + (float) Math.toRadians(s.turn());
            if (!stood) {
                stood = true;
                piece = PieceCue.stand(store, s.piece(), p, turned, s.size(), s.stays(), false, now);
            } else if (piece != null) piece.moves(p, turned);
            return piece != null && piece.run(now);
        }

        @Override
        public void drop() {
            if (piece != null) piece.drop();
            piece = null;
        }

        @Override
        public void held(int ms) { }
    }

    /** How tall whoever sits by the fire is. */
    private static final double SITS = 1.35;
}
