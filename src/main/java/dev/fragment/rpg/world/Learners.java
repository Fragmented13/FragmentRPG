package dev.fragment.rpg.world;

import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
import dev.fragment.rpg.foot.Fan;
import dev.fragment.rpg.foot.Next;
import dev.fragment.rpg.foot.Trailing;
import dev.fragment.rpg.rules.Journey;
import dev.fragment.rpg.stage.Story;
import org.joml.Vector3d;

import java.util.ArrayList;
import java.util.List;

/**
 * Whoever of the band has something to learn waits for the player, and he walks up to them (look.json walk.picks "foot"; "row" asks one page after another, as it
 * was until Dec 23: four pages, then eight, in which Angel could not take a step). The page of his own hero opens by itself, a second after his eyes are his again,
 * with all that hero has to pick. Then he is free: each of the others who still has something stands, or sits at the fire, with a mark over the head, looks at him as
 * he comes near, and F opens their page; with nobody near it opens the nearest one's. Walking on is an answer too: what is left opens one after another. Before a
 * night the fire is where they wait, his own page too.
 *
 * <p>The rules keep who still has what ({@link Journey#waiting}) and whose turn it is ({@link Journey#first}); this class only stands it. {@link OnFoot} calls it in a
 * few places. Nothing here can hold a player up: a hero who cannot be found is asked all the same.
 */
final class Learners {
    /** So near one of them F is that one's; so near they look at him. */
    static final double NEAR = 3.4, SEES = 7.5;
    /** What stands over the head of whoever waits. */
    static final String MARK = "!";
    /** So long after his eyes are his again his own page opens, ms (what is being told on the way is told to its end first, but no longer than so); and so long somebody is glad. */
    static final long OWN = 1000, TOLD = 4000, JOY = 1900;

    private final OnFoot o;
    /** Whose page is open; -1: nobody's. */
    private int open = -1;
    /** He has walked on: whoever is left is asked one after another. */
    private boolean rest;
    /** Since when he has stood in his own eyes in this step, and since when with nothing left on the screen to read; 0: not yet. */
    private long stood, since;
    /** Where he was when he became free: those who wait are round it, and he has walked on once he is well away from it. Null before that. */
    private Vector3d from;
    /** Those who were told to stay where they are. */
    private final java.util.Set<Integer> stay = new java.util.HashSet<>();

    /** Who still has something to pick, as the rules say it: asked for many times a tick, and another only after an answer ({@link #changed}). */
    private List<Integer> left;

    Learners(OnFoot o) {
        this.o = o;
    }

    private List<Integer> left() {
        if (left == null) left = o.journey.waiting();
        return left;
    }

    /** The journey has moved: a question was answered, somebody was put first, another step has come. */
    void changed() {
        left = null;
    }

    /** Whether the picks go so: by look.json's switch, and only growth's have a hero each. */
    boolean on() {
        return o.look.onFoot() && o.journey.k.grows();
    }

    /** The journey is at such a step: somebody of the band still has something to pick. (A lesson is the whole band's, and is asked at once as ever.) */
    boolean here() {
        return on() && o.journey.step() == Journey.Step.PICK && o.journey.pick() != Journey.Pick.LESSON && !left().isEmpty();
    }

    /** They wait at tonight's fire. */
    boolean night() {
        return o.journey.step() == Journey.Step.PICK && o.journey.after() == Journey.Step.NIGHT;
    }

    /** He walks about among them, and no page is open. */
    boolean free() {
        return here() && open < 0 && o.state == OnFoot.State.WALK && !o.cursor();
    }

    private int mine() {
        return o.band.mine;
    }

    // ================================================================================= the step

    /**
     * The first thing at such a step, before anything of it is stood or saved: his own hero comes first, and with that the stop is behind the band, dusk has fallen, and
     * what the next level brings is due as well. A journey come back to has all that in its save.
     */
    void begins() {
        changed();
        if (!here()) {
            over();
            return;
        }
        if (o.journey.byHero()) return;
        over();
        List<Integer> who = left();
        o.tells(o.journey.first(who.contains(mine()) ? mine() : who.getFirst()));
        changed();
    }

    /** The picks are done, or a new round of them begins: whoever stayed comes along again (at the fire they keep their seats). */
    private void over() {
        open = -1;
        rest = false;
        stood = since = 0;
        from = null;
        Store<EntityStore> store = o.world.getEntityStore().getStore();
        for (int s : stay) if (s < o.band.members.size() && !o.band.glad(s)) o.band.call(store, s);
        stay.clear();
    }

    /** What the guide is told of it. at: the clearing they wait at. */
    Next next(int at, String mark) {
        List<Integer> left = left();
        List<String> who = left.contains(mine()) ? List.of() : left.stream().map(o::name).toList();
        return Next.learn(at, who, who.isEmpty() ? null : her(left.getFirst()), night(), o.byFire(), mark);
    }

    /** How one of them is spoken of, as the story has it: "her"; null for whoever has no name there. */
    private String her(int seat) {
        Story.Hero h = Story.defaults().hero(o.name(seat));
        return h == null ? null : h.pronoun().equals("he") ? "him" : h.pronoun().equals("she") ? "her" : "them";
    }

    /** The step is stood: the bar is away, the others wait where they are; or, once he has walked on, the next of them is asked. */
    void stand(Store<EntityStore> store) {
        open = -1;
        if (rest) {
            asks(left().getFirst());
            return;
        }
        o.shut();
        stood = since = 0;
        waits(store);
    }

    /**
     * On the road each of the others who has something to show comes round before him and waits there (foot.Fan), or stays if they stand well: as the step begins, and once
     * more when his own page is closed, as he may have gone a few steps. From then on they do not stir. At the fire they have their seats.
     */
    private void waits(Store<EntityStore> store) {
        Ref<EntityStore> me = o.player.getReference();
        if (night() || from != null || me == null || !me.isValid()) return;
        Vector3d him = o.band.members.get(mine()).pos;
        List<Integer> who = left().stream().filter(s -> s != mine() && o.band.members.get(s).live()).toList();
        List<double[]> to = Fan.places(him.x, him.z, OnFoot.headYaw(store, me), who.stream().map(s -> new double[]{o.band.goes(s).x, o.band.goes(s).z}).toList(), (x, z) -> {
            double y = Feet.floor(o.world, x, him.y, z, 1.3, 2.6);
            return !Double.isNaN(y) && Feet.clear(o.world, new Vector3d(him).add(0, 0.9, 0), new Vector3d(x, y + 0.9, z));
        });
        for (int i = 0; i < who.size(); i++) {
            double x = to.get(i)[0], z = to.get(i)[1], y = Feet.floor(o.world, x, him.y, z, 3, 4);
            Vector3d p = new Vector3d(x, Double.isNaN(y) ? o.band.members.get(who.get(i)).pos.y : y, z);
            o.band.send(who.get(i), new Spot("learn:" + who.get(i), p, Battle.yawToward(p, him), 0, null), null);
            stay.add(who.get(i));
        }
    }

    // ================================================================================= every tick

    /** One tick in which he walks about, or stands a moment before his own page opens. */
    void tick(Store<EntityStore> store, long now, double dt, Vector3d at) {
        List<Integer> who = left();
        if (stood == 0) stood = since = now;
        boolean there = !night() || o.byFire();
        if (there && who.contains(mine())) {
            if (o.tablet() || (o.telling() || o.crested()) && now - stood < TOLD) since = now;
            if (o.tablet()) stood = now;
            if (now - since >= OWN) asks(mine());
            return;
        }
        if (there && from == null) {
            from = night() ? new Vector3d(o.at() == null ? at : o.at().fightAt()) : new Vector3d(at);
            o.guide.aim(from.x, from.y, from.z);
        }
        int next = there ? nearest(at) : -1;
        boolean by = next >= 0 && OnFoot.flat(o.band.members.get(next).pos, at) <= NEAR;
        List<Trailing.Point> marks = new ArrayList<>();
        List<String> names = new ArrayList<>();
        for (int s : who) {
            BattleUnit u = o.band.members.get(s);
            if (s == mine() || !u.live()) continue;
            if (there) o.band.heeds(store, s, at, SEES, dt);
            if (by && s == next) continue;                              // (the hand's plate names whoever stands before him)
            marks.add(new Trailing.Point(u.pos.x, u.pos.y, u.pos.z));
            names.add(o.name(s));
        }
        o.guide.people(marks, names);
        if (next < 0) o.hint(null, null, true);
        else o.hint(o.name(next), by ? shows(next) : "Walk up to " + (her(next) == null ? "them" : her(next)) + ", or press F from here.", true);
    }

    /** What F does before one of them: what there is to pick, in the order it comes. */
    private String shows(int seat) {
        Journey.Due d = o.journey.due(seat);
        List<String> what = new ArrayList<>();
        if (d.points() > 0) what.add(d.points() == 1 ? "an attribute" : d.points() + " points");
        if (d.forms() > 0) what.add("what a spell becomes");
        if (d.cards() > 0) what.add(d.cards() == 1 ? "a card" : d.cards() == 2 ? "two cards" : d.cards() + " cards");
        if (d.skills() > 0) what.add("a spell to let go");
        return what.isEmpty() ? "See what they have learned." : "Pick " + String.join(", then ", what) + ".";
    }

    /** The one he means: whoever stands nearest; whoever is left, if none of them is there to be seen. */
    private int nearest(Vector3d at) {
        int best = -1;
        double d = Double.MAX_VALUE;
        for (int s : left()) {
            BattleUnit u = o.band.members.get(s);
            double x = u.live() && !u.player ? u.pos.distance(at) : 1e6;
            if (best >= 0 && x >= d) continue;
            d = x;
            best = s;
        }
        return best;
    }

    /** F: his own page first of all; then the one he stands before, or the nearest one's. On the way to the fire it is still too early. */
    void use(Vector3d at) {
        if (!free()) return;
        if (night() && !o.byFire()) return;
        List<Integer> who = left();
        int s = who.contains(mine()) ? mine() : nearest(at);
        o.log("F: %s, %.1f blocks off", o.name(s), o.band.members.get(s).live() ? o.band.members.get(s).pos.distance(at) : -1);
        asks(s);
    }

    /** He goes on along the road: what is left is asked now, one after another. False: he was not free yet to do that. */
    boolean walksOn() {
        if (from == null) return false;
        o.log("walks on; still to pick: %s", left().stream().map(o::name).toList());
        rest = true;
        o.onward();
        return true;
    }

    // ================================================================================= a page

    private void asks(int seat) {
        o.tells(o.journey.first(seat));
        changed();
        o.save();                               // (cards may have been dealt: whoever comes back finds these)
        if (o.journey.step() != Journey.Step.PICK) {
            o.onward();
            return;
        }
        if (o.journey.asked() != seat) {        // nothing for them after all: whatever the rules ask is asked, so that it always goes on
            o.log("%s has nothing to pick", o.name(seat));
            o.picks(-1);
            return;
        }
        open = seat;
        o.picks(seat);
    }

    /** Whose page is open, or -1. */
    int open() {
        return open;
    }

    /** The one whose page was open has picked everything: a moment's joy, a word, and the mark is gone. form: a spell of theirs has become another. */
    void through(Store<EntityStore> store, int seat, boolean form) {
        changed();
        o.log("%s is through; still to pick: %s", o.name(seat), left().stream().map(o::name).toList());
        open = -1;
        if (seat == mine() || !o.band.members.get(seat).live()) return;
        o.band.rejoices(store, seat, JOY);
        o.ear.learned(o, seat, form);
    }

    /** Whether one of the others still has something to show him: a mark hangs over them then, in their name's place. */
    boolean waits(int seat) {
        return seat != mine() && here() && left().contains(seat);
    }

    /** What the road says of one hero, by the name he knows them by: "Tank takes Goad I" is "Nell takes Goad I". */
    String named(int seat, String line) {
        String cls = o.journey.party().get(seat).name;
        return line.startsWith(cls + " ") || line.startsWith(cls + "'s ") ? o.name(seat) + line.substring(cls.length()) : line;
    }
}
